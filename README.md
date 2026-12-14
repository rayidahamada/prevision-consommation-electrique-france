# Prévision de la consommation électrique en France

Projet universitaire M1 MIASHS 2026–2027 : prévision de la consommation électrique en France à l'aide du Machine Learning.

L'objectif est de prévoir la consommation électrique française sur les **24 prochaines heures**, à partir de données officielles RTE diffusées par ODRÉ. Le périmètre étudié est la France métropolitaine hors Corse.

Le benchmark rétrospectif de la Mission 012 retient une émission quotidienne à 00:00 UTC pour les 24 prochaines heures écoulées. Le jour civil français suit un autre calendrier et peut compter 23 ou 25 heures aux changements d'heure.

Source officielle : [ODRÉ — Consommation quotidienne brute](https://odre.opendatasoft.com/explore/dataset/consommation-quotidienne-brute/). Le champ électrique est publié en MW au pas demi-horaire. Les colonnes gazières du même jeu ne constituent pas la cible électrique. La licence indiquée est la Licence Ouverte 2.0 ; la provenance et la date de mise à jour de la version réutilisée doivent rester documentées.

Les approches envisagées sont la régression linéaire, Random Forest et Gradient Boosting. Leur comparaison utilisera des découpages chronologiques, en veillant à n'utiliser que les informations disponibles au moment de la prévision.

## Objectifs

- Explorer et documenter les données de consommation électrique.
- Préparer des variables explicatives et des jeux de données reproductibles.
- Comparer ultérieurement des méthodes de prévision en respectant l'ordre temporel.
- Évaluer les performances et présenter les limites des résultats.

## État actuel

- Un instantané a été acquis le 4 novembre 2026 et audité : **258 576 observations**, avec une dernière observation au 30 septembre 2026. Son empreinte et sa provenance sont conservées dans les rapports.
- Les doublons temporels, puissances contradictoires, créneaux absents et statuts manquants ont été diagnostiqués.
- Une grille UTC régulière de 30 minutes a été préparée, avec qualité et provenance : **258 574 créneaux**, dont **258 521 avec une puissance disponible**, **22 ambigus** et **31 absents**. Les 1 440 statuts RTE manquants sont conservés sans remplacement.
- Deux séries horaires **expérimentales distinctes** ont été produites sur les mêmes bornes, sous les hypothèses d'étiquette de début et de fin d'intervalle. Aucune n'est présentée comme la convention physique confirmée par RTE.
- Une première analyse exploratoire descriptive a été réalisée lors de la Mission 010 : qualité des données, évolution chronologique, distributions, profils calendaires et comparaison des scénarios A et B. Le [notebook exécuté](notebooks/010_analyse_exploratoire.ipynb), la [synthèse](reports/010_synthese_exploratoire.md) et cinq figures sont versionnés dans le commit `c9ccb33`. Cette analyse ne confirme la convention physique d'aucun des deux scénarios.
- La Mission 011 a documenté un [protocole de prévision et d'évaluation](reports/011_protocole_prevision_evaluation.md) : émission quotidienne envisagée à 00:00 UTC, 24 horizons horaires, découpage chronologique, références simples et métriques MAE/RMSE. La première expérience recommandée est un benchmark rétrospectif conditionnel sur archive révisée, sans disponibilité historique des publications démontrée. Les choix proposés restent soumis à examen scientifique.
- Une étude exploratoire éCO₂mix examine la récupération d'observations récentes pour une éventuelle application web, présentée ci-dessous.
- Des tests automatisés couvrent l'acquisition simulée, l'audit et les préparations sur données synthétiques. Les résultats d'exécution sont consignés dans les rapports de mission.

La Mission 012 a construit des jeux supervisés distincts pour A et B, avec variables calendaires et historiques, cibles en MW et masques de qualité et de disponibilité. Les jeux locaux sont destinés à un benchmark conditionnel sur archive révisée. Leur validation scientifique précède la modélisation et l'évaluation de performances.

## Limites scientifiques ouvertes

Le rattachement début/fin d'intervalle des observations ODRÉ et la constance de leurs conventions historiques ne sont pas confirmés. La documentation éCO2mix distingue puissances instantanées et moyennes, mais sa transposition exacte à cet export reste à établir. Les scénarios horaires supposent une puissance moyenne demi-horaire et restent des constructions expérimentales.

Les absences et conflits ne sont pas imputés ; les flags et statuts restent traçables. La disponibilité des données et de leurs révisions à l'instant d'une prévision historique reste une question distincte de leur date d'observation. Le 6 novembre 2026, les appels ont échoué dans l'environnement Codex, mais un contrôle éCO₂mix a réussi depuis le PowerShell Windows ordinaire. Ce succès ne prouve ni l'identité des versions historiques ni leur disponibilité passée.

## Perspective facultative : application web de prévision

Une application web pourrait afficher les prévisions des 24 prochaines heures, **seulement si le temps disponible et les conditions techniques et scientifiques le permettent**. Streamlit est une possibilité envisagée, sans choix définitif. Aucune application n'est développée ; elle ne constitue pas un livrable obligatoire. La prévision et son évaluation scientifique restent prioritaires.

Le commit `50111ef` regroupe les scripts, tests et conclusions de cette étude. Le [rapport de faisabilité](reports/exploration_faisabilite_application.md) et le [dossier exploratoire](experiments/faisabilite_application/) détaillent les contrôles et leur reproduction ; les journaux locaux sont exclus de Git.

Le contrôle du 6 novembre 2026 a récupéré une consommation de **59 358 MW horodatée à 14:00 UTC**, âgée d'environ **24 minutes à réception**. Deux requêtes distinctes concordent ponctuellement sur le maximum temporel et le comptage des observations éligibles. Cela établit un accès ponctuel à une observation récente, sans résoudre l'anomalie de pagination d'un audit précédent.

**B — Faisabilité envisageable, mais conditionnelle.** La disponibilité quotidienne à 00:00 UTC, les délais réels de publication et la compatibilité physique avec les scénarios A/B restent non démontrés. L'âge d'une observation ne mesure pas son délai de publication.

## Outils

Python, NumPy, pandas, Matplotlib, scikit-learn, Jupyter et ipykernel ; Git et GitHub pour le suivi des versions.

## Structure

```text
data/
  raw/              # Données sources, ignorées par Git
  processed/        # Grille et CSV expérimentaux générés, ignorés par Git
notebooks/          # Analyses exploratoires
experiments/        # Études exploratoires facultatives
src/                # Acquisition, audit et préparations reproductibles
models/             # Modèles à venir
reports/
  environnement.md  # Environnement et limites de reproductibilité
  figures/          # Figures des rapports
tests/              # Tests unitaires sur données synthétiques
requirements.txt    # Dépendances directes
AGENTS.md           # Règles de développement
```

Les dossiers vides sont conservés avec des fichiers `.gitkeep`. Ne pas ajouter de données volumineuses, confidentielles ou de secrets au dépôt.

**Les données brutes, la grille demi-horaire, les CSV horaires et les jeux supervisés sont conservés localement.** La reproduction exacte exige l'accès à une copie de l'instantané historique conservée séparément et la vérification de son SHA-256. Une nouvelle acquisition depuis le portail vivant peut contenir des données différentes.

Les artefacts générés dans `models/` sont exclus de Git ; seuls `.gitkeep` et un éventuel `README.md` y sont autorisés par les règles actuelles. Les extensions usuelles de modèles sérialisés sont également ignorées dans tout le dépôt. La provenance et les procédures de génération des futurs modèles devront être documentées sans publier leurs binaires.

## Installation sous Windows / PowerShell

Depuis la racine du projet, utiliser un interpréteur Python fonctionnel :

La création de `.venv` ci-dessous concerne une nouvelle installation. Si cet environnement existe déjà, utiliser directement son interpréteur sans le recréer.

```powershell
python --version
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
```

Si `python` pointe vers un alias Windows inutilisable, remplacer la commande de création par le chemin d'un Python installé. Dans cet environnement :

```powershell
& "$env:USERPROFILE\anaconda3\python.exe" -m venv .venv
```

L'environnement local utilise Python 3.14.6. L'installation des six dépendances et la réussite de `pip check` et des imports ont été déclarées comme vérifiées dans le terminal PowerShell du responsable du projet. Cette déclaration ne constitue pas une vérification indépendante par Codex. Les versions ne sont pas figées : une installation future pourra résoudre des versions différentes. Voir [la documentation de l'environnement](reports/environnement.md) pour la portée de ces validations et les limites de reproductibilité.

Dans VS Code, sélectionner `.venv\Scripts\python.exe` avec **Python: Select Interpreter**, puis sélectionner ce même environnement pour les notebooks.

## Vérifier l'environnement et lancer les tests

```powershell
.\.venv\Scripts\python.exe -c "import numpy, pandas, matplotlib, sklearn, jupyter, ipykernel; print('Imports OK')"
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Exécuter ces commandes depuis la racine du dépôt. Les tests sont synthétiques ; ils ne prouvent ni l'accès au portail ni une convention physique des données. Le notebook de la Mission 010 s'exécute depuis la racine du projet avec le noyau `.venv` et les données locales dont les empreintes sont contrôlées ; il ne télécharge aucune donnée.

## Scripts et reproduction des préparations

- [Acquisition et audit](src/odre_data.py) : téléchargement officiel vers un nouveau dossier `data/raw/odre_*`, manifeste et audit JSON local.
- [Diagnostic temporel](src/diagnostic_temporel.py) : diagnostic de l'instantané historique, avec assertions propres à cette version.
- [Préparation demi-horaire](src/preparer_electricite.py) : grille UTC, traitement explicite des conflits/absences et provenance.
- [Préparation horaire expérimentale](src/preparer_horaire_experimental.py) : deux hypothèses séparées, qualité et bornes communes.
- [Construction des jeux supervisés](src/construire_jeux_supervises.py) : variables, cibles et masques A/B, avec délai d'accès hypothétique paramétrable et manifeste local.

Consulter les commandes réellement utilisées dans les rapports ci-dessous. Les scripts de préparation offrent des chemins explicites et refusent d'écraser leurs sorties. Ne pas relancer une acquisition volumineuse ou une reconstruction sans validation de la version et des chemins ; aucun téléchargement automatique n'est déclenché par le dépôt.

## Principaux rapports

- [Environnement Python et reproductibilité](reports/environnement.md).
- [Étude initiale des données et du protocole](reports/etude_donnees_rte.md).
- [Acquisition et audit qualité](reports/audit_qualite_donnees.md) et [résultats de l'audit local](reports/audit_observations.json).
- [Diagnostic des anomalies temporelles](reports/diagnostic_anomalies_temporelles.md).
- [Préparation demi-horaire contrôlée](reports/preparation_electricite_phase1.md).
- [Étude des conventions et de l'agrégation](reports/etude_agregation_horaire.md).
- [Préparation horaire expérimentale A/B](reports/preparation_horaire_experimentale.md).
- [Audit des mises à jour et de Git, avec complément externe](reports/mission_009_audit_mises_a_jour_et_git.md).
- [Corrections documentaires et préparation du commit](reports/mission_009_bis_preparation_commit.md).
- [Synthèse de l'analyse exploratoire — Mission 010](reports/010_synthese_exploratoire.md), accompagnée du [notebook exécuté](notebooks/010_analyse_exploratoire.ipynb).
- [Protocole de prévision et d'évaluation — Mission 011](reports/011_protocole_prevision_evaluation.md).
- [Construction des jeux supervisés — Mission 012](reports/012_construction_jeux_supervises.md).

Les rapports sont datés et peuvent décrire des états historiques : lire leurs compléments pour connaître les vérifications ultérieures. Les limites et hypothèses ne constituent pas des résultats de prévision.

## Prochaines étapes du projet

1. Valider scientifiquement les jeux supervisés et les choix de la Mission 012.
2. Ajuster les modèles candidats et appliquer les références naïves selon les masques validés.
3. Effectuer une validation chronologique, puis une évaluation finale sur le bloc 2025 avec MAE et RMSE. Documenter l'exposition de ce bloc pendant l'analyse exploratoire.

Ces étapes sont prévues ; aucun résultat prédictif n'est annoncé à ce stade.

## Suivi du projet

Le [tableau Kanban GitHub Projects](https://github.com/users/rayidahamada/projects/1/views/2) regroupe les fiches du dépôt selon quatre statuts (« À faire », « En cours », « À valider » et « Terminé »). Chaque fiche précise les critères de validation, la catégorie, la priorité, le caractère facultatif et les éventuels blocages. Les fiches historiques, créées rétrospectivement, renvoient aux livrables et aux commits publiés. La consultation du tableau privé nécessite un droit d’accès au projet GitHub.

## Versionnement

Dépôt distant : https://github.com/rayidahamada/prevision-consommation-electrique-france

Le dépôt utilise la branche `main`. Les scripts, tests et rapports des premières étapes ont été versionnés dans le commit `b718383` (`chore: versionner les audits ODRÉ et documenter les préparations expérimentales`). Le titre de la section des prochaines étapes du README a ensuite été reformulé dans le commit `7c4729c` (`docs: reformuler le titre des prochaines étapes`). Les données brutes et les sorties volumineuses restent exclues du suivi Git.
