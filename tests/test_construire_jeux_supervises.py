import csv
import json
import tempfile
import unittest
from datetime import UTC, datetime, timedelta
from pathlib import Path
from unittest.mock import patch

from src.construire_jeux_supervises import (
    CONVENTIONS, DAY, HOUR, Hour, build_tables, calendar, historical_power,
    origin_history, origins, paris_timezone, parse_utc, read_series, reference,
    run, target_start, window_masks,
)
from src.preparer_electricite import sha256


ORIGIN = datetime(2025, 1, 1, tzinfo=UTC)


def csv_rows(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


class SupervisedTests(unittest.TestCase):
    def test_target_support_and_utc(self):
        self.assertEqual(target_start(ORIGIN, 1), ORIGIN)
        self.assertEqual(target_start(ORIGIN, 24) + HOUR, ORIGIN + DAY)
        for horizon in (0, 25):
            with self.assertRaises(ValueError):
                target_start(ORIGIN, horizon)
        for value in ("2025-01-01T00:00", "2025-01-01T00:00+01:00", "2025-01-01T00:01Z"):
            with self.assertRaises(ValueError):
                parse_utc(value)

    def test_all_target_hours_must_fit_the_block_and_archive(self):
        self.assertEqual(list(origins(ORIGIN - DAY, ORIGIN, ORIGIN + DAY)),
                         [(ORIGIN - DAY, True)])
        self.assertEqual(list(origins(ORIGIN, ORIGIN + DAY, ORIGIN + 21 * HOUR)), [(ORIGIN, False)])
        self.assertEqual(list(origins(ORIGIN, ORIGIN + HOUR, ORIGIN + DAY)), [(ORIGIN, False)])

    def test_dst_local_hours_keep_utc_identity(self):
        zone, _ = paris_timezone()
        for month, day, expected_hours, expected_offsets in (
            (3, 30, (1, 3), (60, 120)), (10, 26, (2, 2), (120, 60)),
        ):
            start = datetime(2025, month, day, tzinfo=UTC)
            a, b = [calendar(start + i * HOUR, zone)[0] for i in range(2)]
            self.assertEqual((a["hour_local"], b["hour_local"]), expected_hours)
            self.assertEqual((a["offset_minutes"], b["offset_minutes"]), expected_offsets)
            self.assertEqual((a["hour_utc"], b["hour_utc"]), (0, 1))

    def test_temporal_guard_rejects_target_and_positive_delay(self):
        class NoRead(dict):
            def get(self, key):
                raise AssertionError("Une valeur interdite ne doit jamais être lue.")

        with self.assertRaisesRegex(ValueError, "après le seuil"):
            historical_power(NoRead(), target_start(ORIGIN, 1), ORIGIN)
        last_daily = target_start(ORIGIN, 24) - DAY
        series = {last_daily: Hour(37, True)}
        self.assertEqual(reference(series, last_daily, ORIGIN), (37, None))
        delayed = ORIGIN - timedelta(minutes=1)
        self.assertEqual(reference(NoRead(), last_daily, delayed), (None, "access_delay"))
        with self.assertRaises(ValueError):
            historical_power(NoRead(), last_daily, delayed)

    def test_retards_and_rolling_are_backward_and_require_all_components(self):
        series = {ORIGIN - lag * HOUR: Hour(lag, True) for lag in range(1, 169)}
        series[ORIGIN] = Hour(100000, True)
        values, age = origin_history(series, ORIGIN, ORIGIN)
        self.assertEqual(age, 0)
        self.assertEqual(values["lag_cutoff_3h_mw"], (3, None))
        self.assertEqual(values["mean_cutoff_24h_mw"], (12.5, None))
        self.assertAlmostEqual(values["std_cutoff_24h_mw"][0], (575 / 12) ** 0.5)
        self.assertEqual(values["mean_cutoff_168h_mw"], (84.5, None))
        series[ORIGIN - HOUR] = Hour(None, False)
        series[ORIGIN - 2 * HOUR] = Hour(2, False, ("missing_rte_status",))
        values, age = origin_history(series, ORIGIN, ORIGIN)
        self.assertEqual(age, 60)
        self.assertEqual(values["persistence_mw"], (2, None))
        self.assertEqual(values["mean_cutoff_24h_mw"], (None, "power_unavailable"))
        delayed, age = origin_history(series, ORIGIN, ORIGIN - timedelta(minutes=1))
        self.assertEqual(age, 60)
        self.assertEqual(delayed["lag_cutoff_1h_mw"], (2, None))
        self.assertEqual(origin_history({ORIGIN - 26 * HOUR: Hour(1, True)}, ORIGIN, ORIGIN)[1], None)

    def test_quality_and_history_masks(self):
        rows = [{"strict": True, "missing": {}} for _ in range(24)]
        rows[0]["missing"]["mean_cutoff_168h_mw"] = "outside_archive"
        self.assertEqual(window_masks(rows, True),
                         {"target_strict": True, "minimal_ready": True, "extended_ready": False})
        rows[23]["missing"]["lag_target_24h_mw"] = "access_delay"
        self.assertFalse(window_masks(rows, True)["minimal_ready"])
        rows[0]["strict"] = False
        self.assertFalse(window_masks(rows, True)["target_strict"])

    def test_persistence_includes_age_of_exactly_24_hours(self):
        support = ORIGIN - 25 * HOUR
        series = {support: Hour(37, True)}
        history, age = origin_history(series, ORIGIN, ORIGIN - timedelta(minutes=1))
        self.assertEqual(history["persistence_mw"], (37, None))
        self.assertEqual(age, 24 * 60)

    def test_end_to_end_positive_delay_blocks_last_daily_reference(self):
        cutoff = ORIGIN - timedelta(minutes=1)
        forbidden_start = ORIGIN - HOUR

        class GuardedSeries(dict):
            def __getitem__(self, start):
                if start == forbidden_start:
                    raise AssertionError("Le support quotidien de H+24 ne doit pas être lu.")
                return super().__getitem__(start)

            def get(self, start, default=None):
                return self[start] if start in self else default

        def guarded_historical_power(series, start, threshold):
            self.assertEqual(threshold, cutoff)
            self.assertLessEqual(start + HOUR, cutoff)
            return historical_power(series, start, threshold)

        series = {
            scenario: GuardedSeries({
                ORIGIN + index * HOUR: Hour(power, True) for index in range(-169, 24)
            })
            for scenario, power in (("A", 10), ("B", 20))
        }
        zone, _ = paris_timezone()
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            with patch("src.construire_jeux_supervises.historical_power",
                       side_effect=guarded_historical_power) as historical_reads:
                build_tables(series, zone, 1, output, {"test": (2025, 2026)})
            self.assertGreater(historical_reads.call_count, 0)

            expected_keys = [(ORIGIN.isoformat(), str(k)) for k in range(1, 25)]
            for scenario in CONVENTIONS:
                features = csv_rows(output / f"features_{scenario}.csv")
                targets = csv_rows(output / f"targets_{scenario}.csv")
                audit = csv_rows(output / f"audit_{scenario}.csv")
                for rows in (features, targets, audit):
                    self.assertEqual([(row["origin_utc"], row["horizon"]) for row in rows],
                                     expected_keys)
                self.assertTrue(all(row["lag_target_24h_mw"] for row in features[:-1]))
                self.assertEqual(features[-1]["lag_target_24h_mw"], "")
                self.assertTrue(features[-1]["lag_target_168h_mw"])
                self.assertEqual(json.loads(audit[-1]["history_reasons"]),
                                 {"lag_target_24h_mw": "access_delay"})
                self.assertEqual(audit[-1]["access_cutoff_utc"], cutoff.isoformat())
            window, = csv_rows(output / "windows.csv")
            self.assertEqual(window["origin_utc"], ORIGIN.isoformat())
            self.assertEqual(window["common_target_strict"], "1")
            self.assertEqual(window["common_minimal_ready"], "0")

    def test_symmetry_complete_rows_and_metadata_separation(self):
        zone, _ = paris_timezone()
        a = {ORIGIN + i * HOUR: Hour(10, True) for i in range(-168, 45)}
        b = {stamp: Hour(20, True) for stamp in a}
        b[ORIGIN] = Hour(20, False, ("missing_rte_status",))
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)
            left = path / "left"
            right = path / "right"
            left.mkdir()
            right.mkdir()
            blocks = {"test": (2025, 2026)}
            counts = build_tables({"A": a, "B": b}, zone, 0, left, blocks)["test"]
            swapped = build_tables({"A": b, "B": a}, zone, 0, right, blocks)["test"]
            self.assertEqual(counts["A_target_strict"], swapped["B_target_strict"])
            self.assertEqual(counts["common_target_strict"], 0)
            self.assertEqual(counts["complete_origins"], 1)
            self.assertEqual(counts["candidate_origins"], 2)
            self.assertEqual(sha256(left / "features_A.csv"), sha256(right / "features_B.csv"))
            features = csv_rows(left / "features_A.csv")
            targets = csv_rows(left / "targets_B.csv")
            self.assertEqual([int(row["horizon"]) for row in features], list(range(1, 25)))
            self.assertEqual(targets[0]["target_mw"], "")
            self.assertNotIn("target_mw", features[0])
            self.assertNotIn("target_strict", features[0])
            self.assertEqual(len(csv_rows(left / "audit_B.csv")), 48)
            with self.assertRaisesRegex(ValueError, "coïncider"):
                build_tables({"A": a, "B": {}}, zone, 0, left, blocks)

    def test_end_to_end_reproducibility_and_corrupted_input(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            inputs = {}
            origin = datetime(2012, 1, 1, tzinfo=UTC)
            for scenario, convention in CONVENTIONS.items():
                path = root / f"{scenario}.csv"
                rows = [{"hour_start_utc": (origin + h * HOUR).isoformat(),
                         "hour_end_utc": (origin + (h + 1) * HOUR).isoformat(),
                         "timestamp_convention": convention, "electricity_mw": 15,
                         "power_computable": "true", "target_eligible_strict": "true",
                         "strict_electricity_mw": 15, "quality_reasons": "[]"} for h in range(-168, 24)]
                with path.open("w", encoding="utf-8", newline="") as stream:
                    writer = csv.DictWriter(stream, fieldnames=rows[0])
                    writer.writeheader()
                    writer.writerows(rows)
                inputs[scenario] = (path, sha256(path))
            first = run(root / "first", 0, inputs)
            second = run(root / "second", 0, inputs)
            self.assertEqual(first["outputs"], second["outputs"])
            self.assertEqual(json.loads(json.dumps(first)),
                             json.loads((root / "second" / "manifest.json").read_text(encoding="utf-8")))
            with self.assertRaises(FileExistsError):
                run(root / "first", 0, inputs)
            path = inputs["B"][0]
            with path.open("a", encoding="utf-8") as stream:
                writer = csv.DictWriter(stream, fieldnames=rows[0], lineterminator="\n")
                writer.writerow(rows[-1])
            with self.assertRaisesRegex(ValueError, "unicité"):
                read_series(path, CONVENTIONS["B"])
            with self.assertRaisesRegex(ValueError, "Empreinte"):
                run(root / "invalid", 0, inputs)
            self.assertFalse((root / "invalid").exists())
