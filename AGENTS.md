# Règles de développement avec Codex

## Contexte

Projet universitaire M1 MIASHS 2026–2027 : prévision de la consommation électrique en France par Machine Learning.

## Participation personnelle et accompagnement pédagogique

- Présenter ce travail comme un projet universitaire de Data Science du Master 1 MIASHS à l’Université Paul-Valéry Montpellier 3. Ne pas le qualifier de TER.
- Pour chaque mission, distinguer avant exécution les contributions personnelles réservées, les besoins d’accompagnement pédagogique et les opérations techniques, complexes ou répétitives confiées à Codex.
- Choisir les méthodes selon la question scientifique. Mobiliser les enseignements pertinents sans chercher à couvrir tout le programme. Distinguer les supports de cours effectivement consultés avec ChatGPT de ceux qui restent inaccessibles.
- Privilégier des exercices courts sur de petits échantillons, des calculs manuels, des fonctions Python accessibles, des notebooks Jupyter, des graphiques et leur interprétation statistique. Adapter la charge au temps disponible et aux modalités de rendu confirmées.
- Sans autorisation explicite, laisser les exercices, le code et les interprétations réservés à l’étudiant sans solution. Préparer les données et les consignes, puis accompagner la vérification des travaux transmis.
- Distinguer les apports personnels, assistés et automatisés. N’attribuer que les contributions réellement effectuées. Après vérification, validation et autorisation, isoler les contributions personnelles dans des commits identifiables.

## Protection du travail et autorisations

- Examiner les fichiers existants et l'état Git avant toute modification.
- Ne pas supprimer ni écraser le travail existant sans autorisation explicite.
- Ne pas créer de commit, effectuer de push, publier ni modifier le dépôt distant sans validation explicite de l'utilisateur.
- Ne jamais contourner les restrictions de sécurité ; signaler les blocages.
- Ne pas exposer de jetons, mots de passe ou données personnelles.
- Ne pas télécharger de données RTE ni entraîner de modèles sans demande explicite.

## Organisation et reproductibilité

- Placer le code réutilisable dans `src/`, les analyses dans `notebooks/` et les tests dans `tests/`.
- Utiliser `.venv` et déclarer les dépendances dans `requirements.txt`.
- Ne pas versionner l'environnement virtuel, les secrets ou les données brutes.
- Documenter la provenance, la licence, les unités et les transformations des données lorsqu'elles seront introduites.
- Ne jamais inventer de données, de résultats ou de validations.
- Pour les prévisions, respecter la chronologie et éviter les fuites de données entre entraînement et évaluation.
- Garder les chemins portables et documenter les commandes nécessaires.

## Gestion des tâches et versionnement

- Décomposer chaque mission en tâches cohérentes et autonomes.
- Associer chaque tâche terminée, vérifiée et validée à un commit. Versionner les tâches indépendantes dès qu’elles remplissent ces conditions, selon les autorisations de la mission.
- Privilégier les commits atomiques et les messages explicites.
- Exécuter les tests pertinents avant chaque commit.
- Examiner les modifications et sélectionner explicitement les fichiers à versionner.
- Publier régulièrement les commits sur GitHub après validation et autorisation.
- Respecter les autorisations de versionnement définies pour chaque mission.
- Ne jamais antidater les commits, fabriquer un historique ou réécrire artificiellement les contributions.
- Ne jamais versionner les données ignorées, les fichiers temporaires ou les informations confidentielles.

## Suivi du projet

- Maintenir un tableau Kanban associé au dépôt GitHub.
- Utiliser quatre statuts nommés « À faire », « En cours », « À valider » et « Terminé ».
- Donner à chaque tâche un intitulé précis, une description, des critères de validation et, lorsque cela est pertinent, les références aux livrables et aux commits.
- Identifier les tâches facultatives et les éventuels blocages.
- Actualiser le tableau après chaque changement significatif de l’état d’avancement.
- Considérer une tâche produisant des modifications dans le dépôt comme terminée lorsque ses livrables sont validés, versionnés et publiés.
- Clôturer les tâches administratives sur la base de leur résultat documenté.

## Vérification et communication

- Exécuter les contrôles pertinents pour les changements réalisés.
- Distinguer les vérifications réussies, les échecs et les contrôles impossibles.
- Présenter en français les changements, les commandes et les limites.

## Qualité rédactionnelle et documentaire

- Rédiger le README et les rapports dans un français académique, clair, impersonnel et naturel.
- Ne pas désigner le responsable du projet comme « l'utilisateur » ou « l'étudiant » dans les textes destinés à être publiés.
- Éviter les formulations de dialogue avec un assistant, les commentaires sur la génération du texte et les instructions de pilotage internes.
- Réserver les consignes destinées à Codex à `AGENTS.md`, sauf lorsqu'elles sont nécessaires à la reproductibilité.
- Distinguer les résultats effectivement vérifiés, les déclarations du responsable du projet, les hypothèses scientifiques et les opérations non réalisées.
- Dater les constats susceptibles de devenir obsolètes.
- Ne jamais transformer une incertitude scientifique en certitude pour améliorer le style.
- Préserver les faits historiques, les échecs, les sources et la traçabilité.
- Vérifier que les gabarits Python ne réintroduisent pas d'anciennes formulations lors d'une exécution.
- Relire les textes destinés à GitHub avant toute proposition de commit ; exécuter `python scripts/check_documentation.py` et examiner les avertissements sans réécrire automatiquement les constats historiques.
