"""Construire les tables du benchmark conditionnel sur archive révisée."""

import argparse
import csv
import hashlib
import io
import json
import math
import platform
import statistics
import zoneinfo
from collections import Counter
from contextlib import ExitStack
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from importlib.metadata import distributions
from importlib.resources import files
from pathlib import Path

from src.preparer_electricite import sha256

HOUR = timedelta(hours=1)
DAY = 24 * HOUR
INPUTS = {
    "raw": ("data/raw/odre_f6gejuyq/observations.json",
            "65f6a751d0e02d1a11c6d5e85dc620734b04ffc19f2c2ed3acc110e828125cf3"),
    "grid": ("data/processed/electricite_30min_phase1.jsonl",
             "50a3e89a7f9bbd5325ad1e4f557e6a3081ad7d5a429d6f9143f255b8f1172762"),
    "A": ("data/processed/electricite_horaire_hypothese_debut.csv",
          "9208e6f00e0b1e9a5fc0ed69bcd69af023d54195defb3299656730c2100f3fb2"),
    "B": ("data/processed/electricite_horaire_hypothese_fin.csv",
          "8c26a057d265e9ca627d4157e166aaf26b1a99f36b987521d1342218edf920b5"),
}
CONVENTIONS = {"A": "experimental_start_label", "B": "experimental_end_label"}
BLOCKS = {"train": (2012, 2023), "validation_2023": (2023, 2024),
          "validation_2024": (2024, 2025), "test_2025": (2025, 2026),
          "complement_2026": (2026, 2027)}
MINIMAL = ("persistence_mw", "lag_target_24h_mw", "lag_target_168h_mw")
LAGS = (1, 3, 6)
WINDOWS = (24, 168)
EXTENDED = tuple(f"lag_cutoff_{lag}h_mw" for lag in LAGS) + tuple(
    f"{stat}_cutoff_{width}h_mw" for width in WINDOWS for stat in ("mean", "std")
)
KEY = ("origin_utc", "horizon")
MASKS = ("target_strict", "minimal_ready", "extended_ready")


@dataclass(frozen=True)
class Hour:
    power: float | None
    strict: bool
    reasons: tuple[str, ...] = ()


def parse_utc(value):
    stamp = datetime.fromisoformat(value)
    if stamp.utcoffset() != timedelta(0) or stamp != stamp.replace(minute=0, second=0, microsecond=0):
        raise ValueError(f"Heure UTC entière attendue : {value}")
    return stamp.astimezone(UTC)


def read_series(path, convention):
    hours = {}
    with path.open(encoding="utf-8", newline="") as stream:
        previous = None
        for row in csv.DictReader(stream):
            start = parse_utc(row["hour_start_utc"])
            if (parse_utc(row["hour_end_utc"]) != start + HOUR
                    or previous is not None and start != previous + HOUR
                    or row["timestamp_convention"] != convention):
                raise ValueError(f"Support, cadence, unicité ou scénario incohérent : {path}, {start}")
            power = json.loads(row["electricity_mw"])
            strict = json.loads(row["target_eligible_strict"])
            computable = json.loads(row["power_computable"])
            strict_power = json.loads(row["strict_electricity_mw"])
            reasons = tuple(sorted({r["code"] for r in json.loads(row["quality_reasons"])
                                    if r["scope"] != "information"}))
            if (type(strict) is not bool or type(computable) is not bool
                    or computable != (power is not None)
                    or power is not None and (type(power) not in (int, float) or not math.isfinite(power))
                    or strict != (computable and not reasons)
                    or strict_power != (power if strict else None)):
                raise ValueError(f"Qualité horaire incohérente : {path}, {start}")
            hours[start] = Hour(power, strict, reasons)
            previous = start
    if not hours:
        raise ValueError(f"Série horaire vide : {path}")
    return hours


def target_start(origin, horizon):
    if origin.utcoffset() != timedelta(0) or origin.time() != datetime.min.time() or not 1 <= horizon <= 24:
        raise ValueError("Origine à minuit UTC et horizon compris entre 1 et 24 requis.")
    return origin + (horizon - 1) * HOUR


def origins(block_start, block_end, archive_end):
    origin = block_start
    while origin < min(block_end, archive_end):
        yield origin, origin + DAY <= min(block_end, archive_end)
        origin += DAY


def historical_power(series, start, cutoff):
    """Refuser toute lecture d'un support qui se termine après le seuil."""
    if start + HOUR > cutoff:
        raise ValueError("Support historique achevé après le seuil d'accès.")
    hour = series.get(start)
    if hour is None:
        return None, "outside_archive"
    if hour.power is None:
        return None, "power_unavailable"
    return hour.power, None


def reference(series, start, cutoff):
    if start + HOUR > cutoff:
        return None, "access_delay"
    return historical_power(series, start, cutoff)


def origin_history(series, origin, cutoff):
    boundary = cutoff.replace(minute=0, second=0, microsecond=0)
    recent = {}
    for lag in range(1, max(WINDOWS) + 1):
        recent[lag] = historical_power(series, boundary - lag * HOUR, cutoff)
    persistence = (None, "no_power_within_24h")
    age = None
    for lag, (power, reason) in recent.items():
        end = boundary - (lag - 1) * HOUR
        if origin - end > DAY:
            break
        if reason is None:
            persistence = (power, None)
            age = int((origin - end).total_seconds() // 60)
            break
    result = {"persistence_mw": persistence}
    for lag in LAGS:
        result[f"lag_cutoff_{lag}h_mw"] = recent[lag]
    for width in WINDOWS:
        window = [recent[lag] for lag in range(1, width + 1)]
        problems = sorted({reason for _, reason in window if reason})
        powers = [value for value, _ in window]
        for name, statistic in (("mean", statistics.fmean), ("std", statistics.pstdev)):
            result[f"{name}_cutoff_{width}h_mw"] = (
                (None, "+".join(problems)) if problems else (statistic(powers), None)
            )
    return result, age


def calendar(start, zone):
    local = start.astimezone(zone)
    weekday = local.weekday()
    month = local.month
    season = ("winter", "spring", "summer", "autumn")[(month % 12) // 3]
    features = {"hour_utc": start.hour, "hour_local": local.hour, "weekday_local": weekday,
                "month_local": month, "weekend_local": int(weekday >= 5),
                "offset_minutes": int(local.utcoffset().total_seconds() // 60)}
    for name, value, period in (("hour_utc", start.hour, 24), ("hour_local", local.hour, 24),
                                ("weekday", weekday, 7), ("month", month - 1, 12)):
        angle = math.tau * value / period
        features.update({f"{name}_sin": math.sin(angle), f"{name}_cos": math.cos(angle)})
    features.update({f"season_{name}": int(season == name)
                     for name in ("winter", "spring", "summer", "autumn")})
    return features, local, season


def window_masks(rows, complete):
    strict = complete and all(row["strict"] for row in rows)
    minimal = strict and all(not row["missing"].keys() & set(MINIMAL) for row in rows)
    extended = minimal and all(not row["missing"] for row in rows)
    return dict(zip(MASKS, (strict, minimal, extended)))


def output_writer(stack, path, header):
    stream = stack.enter_context(path.open("x", encoding="utf-8", newline=""))
    writer = csv.DictWriter(stream, fieldnames=header, lineterminator="\n")
    writer.writeheader()
    return writer


def build_tables(series, zone, delay_minutes, output, blocks=BLOCKS):
    if type(delay_minutes) is not int or delay_minutes < 0:
        raise ValueError("Le délai doit être un nombre entier de minutes positif ou nul.")
    if series["A"].keys() != series["B"].keys():
        raise ValueError("Les supports A/B doivent coïncider.")
    archive_end = max(series["A"]) + HOUR
    counts = {}
    exclusions = Counter()
    calendar_fields = tuple(calendar(archive_end, zone)[0])
    with ExitStack() as stack:
        features = {}
        targets = {}
        audit = {}
        for scenario in CONVENTIONS:
            features[scenario] = output_writer(stack, output / f"features_{scenario}.csv",
                                               (*KEY, *calendar_fields, *MINIMAL, *EXTENDED))
            targets[scenario] = output_writer(stack, output / f"targets_{scenario}.csv", (*KEY, "target_mw"))
            audit[scenario] = output_writer(stack, output / f"audit_{scenario}.csv", (
                *KEY, "scenario", "block", "target_start_utc", "target_end_utc", "target_start_local",
                "season_local", "utc_day_transition", "target_strict", "common_target_strict",
                "target_reasons", "history_reasons", "access_cutoff_utc", "persistence_age_minutes"))
        windows = output_writer(stack, output / "windows.csv", (
            "origin_utc", "block", "complete", *(f"{scope}_{name}" for scope in ("A", "B", "common")
                                                 for name in MASKS)))
        for block, (first, last) in blocks.items():
            summary = Counter()
            counts[block] = summary
            start = datetime(first, 1, 1, tzinfo=UTC)
            end = datetime(last, 1, 1, tzinfo=UTC)
            for origin, complete in origins(start, end, archive_end):
                summary.update({"candidate_origins": 1, "complete_origins": int(complete)})
                cutoff = origin - timedelta(minutes=delay_minutes)
                transition = (origin.astimezone(zone).utcoffset()
                              != (origin + DAY).astimezone(zone).utcoffset())
                rows = {scenario: [] for scenario in CONVENTIONS}
                for scenario in CONVENTIONS:
                    history, age = origin_history(series[scenario], origin, cutoff)
                    for horizon in range(1, 25):
                        hour_start = target_start(origin, horizon)
                        hour = series[scenario].get(hour_start)
                        strict = hour is not None and hour.strict and hour_start + HOUR <= end
                        reasons = hour.reasons if hour else ("outside_archive",)
                        if not complete:
                            reasons += ("incomplete_window",)
                        values = dict(history)
                        for lag in (24, 168):
                            values[f"lag_target_{lag}h_mw"] = reference(
                                series[scenario], hour_start - lag * HOUR, cutoff)
                        missing = {name: reason for name, (_, reason) in values.items() if reason}
                        rows[scenario].append({"strict": strict, "missing": missing})
                        date_features, local, season = calendar(hour_start, zone)
                        key = {"origin_utc": origin.isoformat(), "horizon": horizon}
                        if complete:
                            summary[f"{scenario}_strict_hours"] += int(strict)
                            features[scenario].writerow(key | date_features | {
                                name: value for name, (value, _) in values.items()})
                            targets[scenario].writerow(key | {"target_mw": hour.power if strict else None})
                        peer = "B" if scenario == "A" else "A"
                        other = series[peer].get(hour_start)
                        audit[scenario].writerow(key | {
                            "scenario": scenario, "block": block, "target_start_utc": hour_start.isoformat(),
                            "target_end_utc": (hour_start + HOUR).isoformat(),
                            "target_start_local": local.isoformat(), "season_local": season,
                            "utc_day_transition": int(transition), "target_strict": int(strict),
                            "common_target_strict": int(strict and other is not None and other.strict),
                            "target_reasons": json.dumps(reasons), "history_reasons": json.dumps(missing),
                            "access_cutoff_utc": cutoff.isoformat(), "persistence_age_minutes": age,
                        })
                        dimensions = (block, origin.year, season, horizon, int(transition), scenario)
                        exclusions.update((*dimensions, "target", reason) for reason in reasons)
                        exclusions.update((*dimensions, name, cause) for name, reasons in missing.items()
                                          for cause in reasons.split("+"))
                masks = {scenario: window_masks(rows[scenario], complete) for scenario in CONVENTIONS}
                masks["common"] = {name: all(masks[s][name] for s in CONVENTIONS) for name in MASKS}
                flat = {f"{scope}_{name}": int(value) for scope, mask in masks.items()
                        for name, value in mask.items()}
                summary.update(flat)
                windows.writerow({"origin_utc": origin.isoformat(), "block": block,
                                  "complete": int(complete)} | flat)
        exclusion_writer = csv.writer(stack.enter_context(
            (output / "exclusions.csv").open("x", encoding="utf-8", newline="")), lineterminator="\n")
        exclusion_writer.writerow(("block", "year_utc", "season_local", "horizon", "utc_day_transition",
                                   "scenario", "field", "reason", "count"))
        exclusion_writer.writerows((*key, count) for key, count in sorted(exclusions.items()))
    return counts


def paris_timezone():
    key = "Europe/Paris"
    for directory in zoneinfo.TZPATH:
        path = Path(directory) / key
        if path.is_file():
            content = path.read_bytes()
            break
    else:
        content = files("tzdata.zoneinfo.Europe").joinpath("Paris").read_bytes()
    return zoneinfo.ZoneInfo.from_file(io.BytesIO(content), key=key), hashlib.sha256(content).hexdigest()


def verify_inputs(inputs):
    for path, digest in inputs.values():
        if sha256(Path(path)) != digest:
            raise ValueError(f"Empreinte de référence non conforme : {path}")


def run(output, delay_minutes, inputs=INPUTS):
    verify_inputs(inputs)
    series = {s: read_series(Path(inputs[s][0]), convention) for s, convention in CONVENTIONS.items()}
    zone, zone_digest = paris_timezone()
    output.mkdir(exist_ok=False)
    counts = build_tables(series, zone, delay_minutes, output)
    manifest = {
        "schema_version": 1,
        "experiment": "conditional_retrospective_revised_archive",
        "source": "ODRÉ — Consommation quotidienne brute, électricité RTE, Licence Ouverte 2.0",
        "inputs": {name: {"path": str(path), "sha256": digest} for name, (path, digest) in inputs.items()},
        "outputs": {path.name: {"sha256": sha256(path), "bytes": path.stat().st_size}
                    for path in sorted(output.glob("*.csv"))},
        "code_sha256": sha256(Path(__file__)),
        "python": platform.python_version(),
        "packages": dict(sorted((d.metadata["Name"], d.version) for d in distributions())),
        "timezone": {"key": zone.key, "tzif_sha256": zone_digest},
        "parameters": {
            "issue_utc": "00:00", "horizons": list(range(1, 25)), "target_unit": "MW",
            "scenarios": CONVENTIONS, "blocks_utc_year_bounds": BLOCKS,
            "folds": [{"train": ["train"], "validation": "validation_2023"},
                      {"train": ["train", "validation_2023"], "validation": "validation_2024"}],
            "delay_minutes": delay_minutes, "historical_end_rule": "end <= origin - delay",
            "archive_access": "revised_values_assumed_accessible; no publication reconstruction",
            "historical_quality": "computable", "target_quality": "strict",
            "persistence_max_age_hours_from_origin": 24, "target_lags_hours": [24, 168],
            "cutoff_lags_hours": LAGS, "cutoff_windows_hours": WINDOWS, "std_ddof": 0,
            "missing_policy": "empty CSV cells; no imputation; full windows for rolling statistics",
            "minimal_columns": MINIMAL, "additional_columns": EXTENDED,
            "common_masks": "intersection of scenario window masks",
        },
        "counts": counts,
    }
    verify_inputs(inputs)
    temporary = output / "manifest.tmp"
    temporary.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temporary.rename(output / "manifest.json")
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True, help="Nouveau dossier mission_012_* dans data/processed.")
    parser.add_argument("--delay-minutes", type=int, default=0, help="Délai hypothétique en minutes.")
    args = parser.parse_args()
    output = args.output.resolve()
    if (output.parent != Path("data/processed").resolve()
            or not output.name.startswith("mission_012_") or args.delay_minutes < 0):
        parser.error("Dossier data/processed/mission_012_* et délai positif ou nul requis.")
    try:
        manifest = run(output, args.delay_minutes)
    except (OSError, ValueError) as error:
        parser.exit(1, f"Construction interrompue : {error}\n")
    print(json.dumps(manifest["counts"], indent=2))


if __name__ == "__main__":
    main()
