# Construction des jeux supervisés — Mission 012

14 décembre 2026. Première construction pour le benchmark national à 24 heures.

## Protocole et règles de disponibilité

Le benchmark national porte sur une archive révisée. À chaque origine quotidienne `t` à 00:00 UTC, la cible H+k correspond à l'intervalle `[t+(k−1) h, t+k h)` pour `k = 1,…,24`. Les puissances expérimentales sont exprimées en MW et les scénarios A et B sont conservés séparément. Le statut strict hérité de la Mission 008 sert à qualifier les cibles rétrospectivement. La convention physique des observations RTE/ODRÉ demeure ouverte.

Les blocs semi-ouverts en UTC sont 2012–2022 pour l'entraînement initial, 2023 et 2024 pour deux validations successives à entraînement croissant, 2025 pour le test rétrospectif et la portion disponible de 2026 pour le complément. Le premier pli s'entraîne sur 2012–2022 et le second sur 2012–2023. Un éventuel ajustement final utilisera 2012–2024. Chaque fenêtre retenue doit entrer entièrement dans son bloc et dans les bornes de l'archive.

Une valeur historique est utilisable sous l'hypothèse que sa version révisée est accessible dès lors que la fin de son support satisfait `fin ≤ t − L`, avec `L` entier en minutes et positif ou nul. Le benchmark principal fixe `L = 0`. L'instant réel de publication et les révisions disponibles à l'époque restent inconnus. Le délai constitue un paramètre de sensibilité. Les références à la veille et à la semaine précédente emploient des durées fixes de 24 h et 168 h UTC. À H+24, la référence quotidienne se termine exactement à `t` et devient indisponible dès que `L > 0`.

Le calendrier et l'horizon sont déterministes à l'origine. Les références historiques utilisent la puissance horaire expérimentale calculable du scénario considéré, même lorsque son statut final est inconnu. Le statut final, les flags et les motifs de qualité restent réservés à l'audit. Les valeurs absentes ou ambiguës restent manquantes. La persistance recherche la dernière heure calculable achevée au plus tard au seuil et dont la fin remonte au maximum à 24 h avant l'origine. Cette limite couvre un cycle quotidien et borne l'effet des lacunes. Les références quotidienne et hebdomadaire restent attachées à leur support exact.

Le panel minimal prévoit les références de persistance, quotidienne et hebdomadaire et les méthodes candidates utilisant le calendrier et ces trois entrées historiques. Le panel complémentaire ajoute les première, troisième et sixième heures achevées au seuil ainsi que les moyennes et écarts-types de population sur les 24 et 168 dernières heures achevées au seuil. Ces durées représentent la dynamique intra-journalière et les cycles quotidien et hebdomadaire. En notant `c = floor_heure_UTC(t − L)`, la j-ième heure commence à `c−j h` et une fenêtre de longueur `w` couvre `[c−w h,c)`. Une composante indisponible rend la statistique entière manquante. Les deux panels exigent 24 cibles strictes dans chaque scénario et toutes leurs entrées dans les deux scénarios. Le masque complémentaire s'ajoute au masque minimal sans en réduire les effectifs.

## Représentation

Le format long fournit une ligne par couple origine–horizon pour chaque scénario. Une méthode tabulaire peut utiliser l'horizon comme variable, et un pivot sur les horizons ordonnés de 1 à 24 reconstitue un vecteur par origine. Le format à 24 cibles par origine conviendrait à une méthode multi-sortie, mais répéterait les variables calendaires et historiques propres à chaque horizon sous forme de colonnes. Les clés permettent de relier les tables explicatives, les cibles et les métadonnées sans introduire les masques ou les raisons d'exclusion dans les entrées d'un modèle.

- `features_A.csv` et `features_B.csv` portent la clé `(origin_utc, horizon)`, le calendrier et les variables historiques. L'origine identifie la ligne. L'horizon peut aussi servir de variable explicative. Le calendrier contient les heures UTC et locale, le décalage UTC en minutes, le jour local (lundi = 0), le mois local (janvier = 1), le week-end et quatre indicatrices de saison météorologique. Les cycles utilisent `sin(2πx/P)` et `cos(2πx/P)` pour les heures, le jour de semaine et le mois, avec périodes 24, 7 et 12 et indices à partir de zéro. Les jours de semaine décrivent le calendrier hebdomadaire. Les jours fériés et vacances restent hors périmètre.
- `targets_A.csv` et `targets_B.csv` conservent la même clé et la cible stricte en MW. Une cellule vide représente une cible ou une entrée indisponible. Les fenêtres complètes demeurent dans les CSV même si elles contiennent des cellules manquantes. La sélection du panel passe par les masques.
- `audit_A.csv` et `audit_B.csv` portent les supports UTC, l'heure locale avec son décalage, le bloc, les indicateurs de qualité, le seuil d'accès, l'âge de la persistance en minutes et les motifs. Les deux occurrences locales d'automne gardent des instants UTC distincts. La dernière fenêtre incomplète figure dans l'audit et dans `windows.csv` uniquement.
- `windows.csv` contient une ligne par origine candidate, avec les masques strict, minimal et complémentaire propres à chaque scénario et leurs intersections A/B.
- `exclusions.csv` dénombre les motifs par bloc, année UTC de l'origine, saison locale de la cible, horizon, scénario et présence d'un changement d'offset pendant la fenêtre UTC. Plusieurs motifs peuvent toucher le même couple origine–horizon.

### Listes d’autorisation des prédicteurs

| Panel | 19 prédicteurs déterministes | Prédicteurs historiques |
|---|---|---|
| Minimal — 22 prédicteurs | `horizon`, `hour_utc`, `hour_local`, `weekday_local`, `month_local`, `weekend_local`, `offset_minutes`, `hour_utc_sin`, `hour_utc_cos`, `hour_local_sin`, `hour_local_cos`, `weekday_sin`, `weekday_cos`, `month_sin`, `month_cos`, `season_winter`, `season_spring`, `season_summer`, `season_autumn` | `persistence_mw`, `lag_target_24h_mw`, `lag_target_168h_mw` |
| Complémentaire — 29 prédicteurs | `horizon`, `hour_utc`, `hour_local`, `weekday_local`, `month_local`, `weekend_local`, `offset_minutes`, `hour_utc_sin`, `hour_utc_cos`, `hour_local_sin`, `hour_local_cos`, `weekday_sin`, `weekday_cos`, `month_sin`, `month_cos`, `season_winter`, `season_spring`, `season_summer`, `season_autumn` | `persistence_mw`, `lag_target_24h_mw`, `lag_target_168h_mw`, `lag_cutoff_1h_mw`, `lag_cutoff_3h_mw`, `lag_cutoff_6h_mw`, `mean_cutoff_24h_mw`, `std_cutoff_24h_mw`, `mean_cutoff_168h_mw`, `std_cutoff_168h_mw` |

Les futurs modèles devront sélectionner leurs colonnes à partir de la liste d’autorisation explicite du panel retenu. `origin_utc` sert aux jointures, au découpage chronologique et à la traçabilité. Cette colonne est exclue des prédicteurs. `horizon` complète la clé de jointure et constitue aussi un prédicteur autorisé. Les matrices prédictives excluent les cibles, les statuts finaux, les masques de qualité, les motifs d’exclusion et toutes les autres métadonnées d’audit.

## Effectifs obtenus à délai nul

Chaque cellule A/B présente les effectifs par scénario dans cet ordre. Une origine admissible contribue 24 couples origine–horizon.

| Bloc UTC | Origines candidates / complètes | Cibles horaires strictes A / B sur fenêtres complètes | Origines strictes A / B | Panel minimal A / B | Panel complémentaire A / B | Masques communs strict / minimal / complémentaire |
|---|---:|---:|---:|---:|---:|---:|
| 2012–2022 | 4 018 / 4 018 | 96 406 / 96 381 | 3 992 / 3 978 | 3 934 / 3 909 | 3 816 / 3 802 | 3 978 / 3 909 / 3 802 |
| 2023 | 365 / 365 | 8 756 / 8 754 | 361 / 360 | 353 / 351 | 339 / 338 | 360 / 351 / 338 |
| 2024 | 366 / 366 | 8 782 / 8 780 | 364 / 363 | 360 / 358 | 350 / 349 | 363 / 358 / 349 |
| 2025 | 365 / 365 | 8 758 / 8 756 | 363 / 362 | 359 / 357 | 349 / 348 | 362 / 357 / 348 |
| Partie disponible de 2026 | 273 / 272 | 5 829 / 5 827 | 241 / 241 | 239 / 239 | 234 / 234 | 241 / 239 / 234 |

Les 5 386 origines complètes produisent 129 264 lignes explicatives et autant de lignes de cibles par scénario. Sur ces origines, 82 échouent au masque strict commun. Sur les 5 304 qui le franchissent, 90 échouent au panel minimal, puis 143 des 5 214 restantes échouent aux exigences supplémentaires du panel complémentaire. Les deux panels communs comprennent respectivement 125 136 et 121 704 couples par scénario. Le 30 septembre 2026 est la seule origine incomplète, avec 21 supports observés sur 24. Les trois derniers supports attendus sont hors archive. Le strict en 2026 est notamment affecté par les statuts RTE manquants de septembre.

Sur l'ensemble des couples audités, le motif « statut RTE manquant » touche 719 cibles A et 720 cibles B. Les composantes absentes touchent 17 cibles A et 31 cibles B, les ambiguïtés 18 et 22, et les discordances calendaires 15 et 30. Quatre cibles B portent le motif de statuts mixtes. Les motifs peuvent se cumuler. Pour chaque scénario, les retards à 24 h et 168 h sont hors archive sur respectivement 23 et 167 couples de début de série. À l'intérieur de l'archive, chaque retard est indisponible sur 35 couples A et 53 couples B. La persistance est définie sur l'ensemble des couples audités à délai nul.

## Reproduction et intégrité

Depuis la racine du dépôt, avec un nom de sortie neuf pour chaque reproduction :

```powershell
.\.venv\Scripts\python.exe -B -m src.construire_jeux_supervises --output data/processed/mission_012_l0 --delay-minutes 0
.\.venv\Scripts\python.exe -B -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -B scripts/check_documentation.py --include-untracked
```

Le dossier de sortie est ignoré par Git. Une exécution interrompue sans `manifest.json` est incomplète. Le générateur réserve un nouveau dossier et publie le manifeste après la fermeture des tables et le second contrôle des empreintes. Le manifeste enregistre les SHA-256 des fichiers d'entrée, des tables produites et du générateur, les paramètres, les blocs et les plis, la version de Python, les distributions installées et l'empreinte du fichier de fuseau effectivement chargé pour Europe/Paris. Seuls les deux CSV A/B alimentent la construction. Le brut et la grille sont contrôlés pour la traçabilité.

Les valeurs d'origine proviennent du jeu ODRÉ « Consommation quotidienne brute », électricité RTE, Licence Ouverte 2.0. Les préparations en amont et les hypothèses A/B sont documentées dans la [Mission 008](preparation_horaire_experimentale.md). Le [protocole 011](011_protocole_prevision_evaluation.md) précise les limites de révision et de publication.

## Contrôles et limites

Les fonctions d'accès contrôlent la fin du support avant toute lecture historique. Les statistiques glissantes sont intégralement rétrospectives. Les transformations calendaires sont déterministes, et aucune transformation statistique n'a été ajustée sur les blocs. Les tests synthétiques vérifient notamment qu'une tentative de lecture d'une cible future ou d'une heure achevée après le seuil est détectée. Ils couvrent aussi les horizons extrêmes, la continuité et les frontières, les changements d'heure, les valeurs manquantes, les masques, la symétrie A/B, la reproduction des sorties et le refus d'une source altérée ou d'un dossier existant.

L'exécution sous Python 3.14.6 a produit huit tables CSV totalisant 133 980 732 octets. La relecture a vérifié les empreintes des huit tables et des quatre fichiers de données de référence, l'alignement des clés, les cibles et les deux retards relatifs à la cible, les masques issus des métadonnées et les 8 682 lignes d'agrégation des exclusions. Les moyennes et écarts-types glissants ont été recalculés séparément sur un échantillon systématique d'origines. Les 79 tests préexistants et les huit tests ajoutés ont réussi. Le contrôle documentaire a examiné 31 fichiers sans erreur ni avertissement.

L'archive décrit une version révisée et les masques historiques exploitent la résolution constatée dans cette version. Le délai nul ne démontre ni l'accès réel aux puissances aux dates d'origine ni leur disponibilité à minuit. Les retards 24 h et 168 h suivent le temps UTC écoulé et peuvent donc désigner une autre heure locale autour des transitions. La couverture du panel complémentaire reflète ses exigences supplémentaires d'historique. Le bloc 2025 a déjà été observé lors de l'analyse exploratoire, et 2026 est incomplet. Les performances prédictives restent à évaluer après validation scientifique.
