# Faisabilité d'une extension géographique

Étude documentaire du 6 novembre 2026. L'extension est strictement facultative : elle ne modifie pas le protocole national et ne constitue pas un préalable à la Mission 012.

## 1. Objet et méthode

L'objectif est d'identifier les usages possibles des données électriques aux échelles régionale, départementale et communale, en séparant description territoriale et prévision horaire H+1 à H+24.

L'état initial du dépôt est propre sur `main`, au commit `adcec83`. Les règles de développement, le [README](../README.md), le [protocole de Mission 011](011_protocole_prevision_evaluation.md), l'[étude de la source nationale](etude_donnees_rte.md), les [conventions d'agrégation](etude_agregation_horaire.md), la [préparation horaire](preparation_horaire_experimentale.md), la [synthèse exploratoire](010_synthese_exploratoire.md) et l'[étude éCO₂mix récente](exploration_faisabilite_application.md) ont été examinés.

Les pages officielles, schémas et notices ont été consultés avec l'outil web. Aucun export de données territoriales, échantillon d'observations, fond cartographique ou archive historique n'est téléchargé dans le dépôt. Aucun nouveau test réseau Python n'est effectué. Les contenus consultés peuvent être indexés ou mis en cache ; leur lecture ne démontre pas le fonctionnement actuel des API depuis l'environnement local.

Les mentions **vérifié dans la documentation**, **à vérifier sur les observations** et **proposition** distinguent les niveaux de preuve. Aucune carte, statistique territoriale ou performance n'a été calculée pendant cette étude.

## 2. Données actuellement utilisées

| Élément | État documenté dans le dépôt |
| --- | --- |
| Jeu source | ODRÉ `consommation-quotidienne-brute`, série électrique attribuée à RTE |
| Territoire | France métropolitaine hors Corse, une série nationale ; aucune ventilation locale dans les fichiers préparés |
| Champ et unité | `consommation_brute_electricite_rte`, MW ; champs gaziers exclus de la cible |
| Pas source | Étiquettes demi-horaires ; nature moyenne et support physique non confirmés directement pour cet export |
| Instantané | Acquisition du 4 novembre 2026, 258 576 observations brutes ; grille de 258 574 créneaux |
| Séries A/B | Deux hypothèses de paires demi-horaires, sorties en MW sur une grille horaire UTC commune ; aucune certification physique |
| Bornes horaires | Première heure : `[2011-12-31T23:00Z,2012-01-01T00:00Z)` ; dernière : `[2026-09-30T20:00Z,2026-09-30T21:00Z)` |
| Qualité | Absents, ambiguïtés, statuts, flags et références sources conservés ; aucune imputation de cible |

Le protocole de Mission 011 envisage une émission quotidienne à 00:00 UTC pour 24 heures écoulées. Il distingue cette fenêtre du lendemain civil français, qui peut compter 23 ou 25 heures. Il recommande d'abord une étude rétrospective conditionnelle sur archive révisée : la disponibilité des valeurs historiques à chaque émission n'est pas démontrée.

Une observation nationale récente a été récupérée lors de l'étude éCO₂mix précédente. Cela ne démontre ni la fraîcheur des données régionales, ni la présence d'une série départementale ou communale de même nature.

## 3. Sources officielles effectivement consultées

Consultation le **6 novembre 2026** ; repère UTC de la session documentaire : `2026-11-06T16:42:16Z`. Ce repère ne représente ni une date de publication ni l'heure d'une réponse API mesurée. Les rubriques précisées ci-dessous permettent de retrouver les informations.

| Réf. | Jeu ou document officiel | URL et rubrique |
| --- | --- | --- |
| S1 | ODRÉ/RTE — Données éCO2mix régionales temps réel | [Fiche `eco2mix-regional-tr`](https://odre.opendatasoft.com/explore/dataset/eco2mix-regional-tr/) : description, actualisation et quota |
| S2 | Métadonnées du jeu régional temps réel | [API de métadonnées](https://odre.opendatasoft.com/api/explore/v2.1/catalog/datasets/eco2mix-regional-tr) : `fields`, `metas.default`, `metas.custom` |
| S3 | ODRÉ/RTE — Données éCO2mix régionales consolidées et définitives | [Fiche `eco2mix-regional-cons-def`](https://odre.opendatasoft.com/explore/dataset/eco2mix-regional-cons-def/) ; [vue française avec facettes](https://odre.opendatasoft.com/explore/dataset/eco2mix-regional-cons-def/?flg=fr) |
| S4 | Métadonnées du jeu régional consolidé/définitif | [API de métadonnées](https://odre.opendatasoft.com/api/explore/v2.1/catalog/datasets/eco2mix-regional-cons-def) : schéma et description |
| S5 | RTE — Spécification des fichiers en puissance, juin 2025 | [PDF](https://assets.rte-france.com/prod/public/2025-06/Eco2mix%20-%20Sp%C3%A9cifications%20des%20fichiers%20en%20puissance.pdf) : §1.1 p. 1, §3.2 p. 6–10 |
| S6 | RTE — Chiffres clés de l'électricité | [Page officielle](https://www.rte-france.com/donnees-publications/eco2mix-donnees-temps-reel/chiffres-cles-electricite) : périmètre régional hors Corse et profondeur des indicateurs |
| S7 | Agence ORE — Consommation annuelle d'électricité et gaz par région | [Fiche du jeu](https://opendata.agenceore.fr/datasets/consommation-annuelle-d-electricite-et-gaz-par-region) : description, période, licence |
| S8 | Agence ORE — Consommation annuelle d'électricité et gaz par département | [Fiche du jeu](https://opendata.agenceore.fr/datasets/consommation-annuelle-d-electricite-et-gaz-par-departement) : mêmes rubriques |
| S9 | Agence ORE — Consommation annuelle d'électricité et gaz par commune | [Fiche du jeu](https://opendata.agenceore.fr/datasets/consommation-annuelle-d-electricite-et-gaz-par-commune) : mêmes rubriques |
| S10 | Agence ORE — Note méthodologique, version 1.8 du 13 août 2024 | [PDF effectivement lisible](https://opendata.agenceore.fr/data-fair/api/v1/datasets/em4slguomlcr2vwellzp4gpa/metadata-attachments/Methodo-conso-annuelle-elec-gaz-mailles.pdf) : modèle p. 2–3, traitements p. 5–6, qualité/confidentialité p. 7–8 |
| S11 | SDES — Données locales de consommation d'énergie | [Page officielle](https://www.statistiques.developpement-durable.gouv.fr/donnees-locales-de-consommation-denergie) : électricité, périodes, modalités de diffusion |
| S12 | SDES — Note méthodologique, septembre 2025 | [PDF lié depuis S11](https://www.statistiques.developpement-durable.gouv.fr/media/2012/download?inline=) : champ géographique p. 6, indicateurs de qualité p. 9 et définitions des fichiers |
| S13 | Enedis — Agrégats segmentés de consommation électrique au pas 1/2 h des points de soutirage > 36 kVA, maille régionale | [Jeu `conso-sup36-region`](https://opendata.enedis.fr/datasets/conso-sup36-region) : périmètre, cadence et licence |

Les liens « Table » des trois fiches ORE ont aussi été ouverts, mais leur rendu ne donne pas de lignes exploitables dans l'outil. Le schéma réellement servi par les exports actuels n'est donc pas contrôlé sur des observations. La notice S10 est une version datée ; elle ne certifie pas à elle seule le schéma d'une éventuelle nouvelle publication.

La piste cartographique [IGN ADMIN EXPRESS](https://geoservices.ign.fr/adminexpress) redirige vers [cartes.gouv.fr](https://cartes.gouv.fr/rechercher-une-donnee/dataset/IGNF_ADMIN-EXPRESS), dont le contenu n'est pas lisible dans cet outil. Aucun millésime, format, licence ou fichier de géométrie de ce produit n'est certifié ici. Un fond administratif compatible reste à sélectionner avant de produire une carte.

## 4. Sources régionales infra-horaires

### 4.1 ÉCO₂mix régional temps réel

S1 annonce des points de consommation quart-horaires issus de télémesures et d'estimations, avec un rafraîchissement **horaire**, distinct du pas des points. Le produit est une fenêtre mobile : sa description prévoit le retrait du mois M en milieu de M+1. L'accès est public sur le portail ; un quota de 50 000 appels API par utilisateur et par mois est annoncé. Ni accès anonyme direct depuis Python, ni frais/quota effectivement appliqué, ni retard de publication n'est mesuré dans cette étude.

S2 déclare `code_insee_region`, `libelle_region`, `nature`, `date`, `heure`, `date_heure` et `consommation`, cette dernière entière avec libellé MW. La profondeur descriptive est `(Mois-2) à (H-2)` ; le fuseau global est nul dans la vue consultée. Celle-ci porte une date de traitement d'août 2026 et ne prouve donc pas les bornes actuelles. La Licence Ouverte v2.0 y est indiquée.

L'API d'observations correspondante serait `https://odre.opendatasoft.com/api/explore/v2.1/catalog/datasets/eco2mix-regional-tr/records` ; elle n'est pas appelée ici. Un futur audit doit vérifier chaque région, son dernier point non nul et la cohérence des résultats sans supposer que le contrôle national antérieur se transpose.

### 4.2 ÉCO₂mix régional consolidé et définitif

S3 annonce des consommations demi-horaires, des révisions à partir des comptages, une actualisation quotidienne et le même quota annoncé. Sa description commence en janvier 2021, tandis que ses facettes affichent des années 2013–2020, puis jusqu'en 2026 ; une petite présence en 2012 est également visible. **La période exacte par région n'est pas auditée.** La contradiction entre texte et facettes interdit de garantir une série complète 2013–2026 sur cette seule lecture.

S4 confirme les identifiants régionaux, `date_heure`, `consommation` en MW et `nature`, ainsi que la Licence Ouverte v2.0. Le fuseau global est nul dans cette vue également. Les statuts doivent être conservés sans assimilation automatique au dictionnaire du projet national. L'endpoint `/records` sous cette API n'est pas exécuté.

La vue S3 présente douze régions métropolitaines continentales, de l'Île-de-France à Provence-Alpes-Côte d'Azur ; la Corse et les DROM n'y figurent pas. S6 confirme le périmètre régional hors Corse. Ce constat de facettes ne remplace pas un inventaire exhaustif des codes de chaque année ni une vérification des changements de découpages.

S5 distingue, pour le produit éCO₂mix documenté, puissances instantanées temps réel et puissances moyennes consolidées/définitives. Il fournit ces dernières au pas demi-horaire pour les fichiers régionaux. Cette distinction motive deux traitements séparés ; elle ne résout pas le support exact de l'étiquette dans les flux ODRÉ.

## 5. Sources locales annuelles

### 5.1 Jeux Agence ORE

Les trois identifiants techniques sont exactement :

- `consommation-annuelle-d-electricite-et-gaz-par-region` ;
- `consommation-annuelle-d-electricite-et-gaz-par-departement` ;
- `consommation-annuelle-d-electricite-et-gaz-par-commune`.

S7 et S8 annoncent **2011–2024**, une actualisation annuelle et une couverture France. S9 mentionne **2011–2025** dans sa description, mais conserve **2011–2024** dans sa couverture temporelle : le dernier millésime effectif doit être contrôlé avant toute comparaison. La fiche communale indique environ 880 Mo ; aucun export complet n'est ouvert. Les licences des fiches régionale et communale sont explicitement en version 2.0 ; la fiche départementale affiche « Licence Ouverte / Open Licence », dont la version doit être confirmée avec la ressource retenue.

S10 documente des consommations annuelles en **MWh**, nombres de points de livraison et ventilations par opérateur, énergie et activité. Les champs décrits comprennent `annee`, `Filiere`, `Operateur`, `code_commune`, `code_departement`, `code_region`, `Conso_total_mwh`, `pdl` et `nombre_de_mailles_secretisees`. Leur casse et leur présence doivent être rapprochées du schéma actuel avant lecture automatisée.

La note précise que certaines valeurs secrétisées sont encodées par zéro : **un zéro ne peut donc pas être interprété systématiquement comme une consommation nulle**. Elle décrit aussi des agrégations parfois partielles et des conversions de référentiels INSEE selon le millésime. Les indicateurs de thermosensibilité ou de consommation corrigée sont des produits méthodologiques distincts, pas des observations horaires supplémentaires.

Les pages publiques proposent consultation et téléchargement ; leurs API courantes, authentification éventuelle, pagination et quotas ne sont pas vérifiés ici. Le portail actuel utilise des chemins `/datasets/` et certaines pièces jointes Data Fair : ne pas réutiliser sans contrôle les anciens endpoints Opendatasoft. Aucune clé n'est nécessaire à la simple consultation des fiches effectuée pendant l'étude.

### 5.2 Apport du SDES

S11 confirme une diffusion annuelle de consommations et points de livraison, avec des mailles et classifications variant selon les périodes ; sa page annonce 2024 comme dernier millésime, à la date de mise à jour affichée du 1er octobre 2025. Le SDES constitue une source de contrôle méthodologique et de provenance, pas une nouvelle série horaire locale. Les ressources électriques et leurs versions sont à sélectionner dans son explorateur ; aucun fichier d'observations n'est ouvert.

S12 situe le champ général en France métropolitaine et DROM. Il décrit des indices de qualité mesurant la part issue de relevés plutôt qu'une fiabilité absolue ; leur complément peut provenir d'estimations. Ces indices ne sont pas présumés présents tels quels dans les fichiers ORE actuels. La présence effective de chaque territoire et la représentation des données confidentielles doivent être contrôlées par source, année et champ.

### 5.3 Piste Enedis limitée à certains segments

S13 fournit des agrégats régionaux demi-horaires des points de soutirage **> 36 kVA sur le réseau Enedis**, avec volumes, courbes moyennes et nombres de clients, segmentés par profil, puissance et activité. La fiche annonce une publication trimestrielle et une Licence Ouverte v2.0. La période exacte, les unités précises de chaque colonne et les champs de qualité ne sont pas vérifiés dans un export : ne pas les inventer à partir du titre.

Ce produit n'est ni la consommation totale d'une région ni une preuve de disponibilité quotidienne. Il ne représente pas toutes les petites consommations, les autres distributeurs ou les raccordements directs au transport. Il reste une piste spécialisée secondaire, sans utilité immédiate justifiant une acquisition dans cette mission.

## 6. Possibilités par échelle géographique

Dans le tableau, « documenté » signifie que le produit et sa granularité sont établis par les sources officielles, pas qu'une extraction ou un résultat territorial a été validé expérimentalement.

| Échelle et source | Description | Cartes | Comparaisons territoriales | Prévisions horaires H+1 à H+24 |
| --- | --- | --- | --- | --- |
| Région — ORE annuel | Usage documenté pour niveaux et évolutions annuels en MWh | Envisageables après choix des géométries et millésimes | Sous contrôle des couvertures, secteurs et secrets | Non justifiées à partir de ces seuls totaux annuels |
| Région — éCO₂mix consolidé/définitif | Source infra-horaire documentée ; audit des valeurs nécessaire | Cartes à instant/période définis envisageables | Conditionnelles à l'alignement et à la qualité | Faisabilité méthodologique conditionnelle, sans performance démontrée |
| Région — éCO₂mix temps réel | Description de points récents sous réserve de fraîcheur réelle | Possibles après contrôle des dates de tous les territoires | Ne pas comparer des régions à des instants différents | Conditionnelle à l'accès à l'émission, aux historiques et à la compatibilité physique |
| Département — ORE annuel | Usage documenté en MWh/an | Envisageables, avec valeurs confidentielles distinctes des zéros physiques | Conditionnelles à un périmètre comparable | Preuve insuffisante pour une cible horaire observée ; aucune série totale départementale infra-horaire vérifiée ici |
| Commune — ORE annuel | Usage documenté, avec vigilance renforcée sur secrets et petites mailles | Envisageables après rapprochement des codes et limites | Possible sur populations comparables, pas sur seuls totaux bruts | Preuve insuffisante pour une cible horaire observée ; les totaux annuels ne la déterminent pas |
| Région — segment Enedis > 36 kVA | Possible sur le segment décrit, après audit | Éventuellement, sans le présenter comme un total régional | Seulement à segment et couverture identiques | Extension spécialisée conditionnelle, distincte de l'objectif territorial total |

L'absence de série départementale ou communale horaire vérifiée dans cette étude n'est pas une preuve qu'aucun produit officiel spécialisé n'existe. Elle interdit simplement d'annoncer la faisabilité d'une prévision du total territorial sur les sources examinées.

## 7. Compatibilité scientifique et contrôles nécessaires

### Unités et identification de la cible

Un total annuel `E` en MWh ne définit pas une trajectoire horaire. Le diviser par la durée de l'année donne au mieux une puissance moyenne annuelle, pas les puissances de ses heures. Plusieurs courbes différentes peuvent partager le même total. Répartir ce total selon le profil national, la population ou un modèle produirait une **estimation locale** ; elle ne devrait pas devenir une cible mesurée ni une vérité de test. Aucune désagrégation n'est proposée comme remplacement d'observations.

Une consommation annuelle finale peut aussi être publiée après les origines de prévision de cette même année. L'utiliser comme variable connue à chaque heure créerait une fuite temporelle. Même une donnée annuelle utilisée seulement comme contexte doit porter sa date de publication.

### Géographie et agrégations

Les codes région/département/commune doivent rester textuels, avec référentiel et millésime documentés ; ne pas les convertir en nombres ni joindre seulement sur un libellé. Les changements de communes, regroupements et réaffectations doivent être explicités avant une évolution temporelle ou une carte.

Le libellé France d'une fiche locale ne signifie ni couverture complète de chaque code, ni identité avec la France métropolitaine hors Corse. Pour une comparaison nationale, filtrer explicitement le territoire retenu et vérifier les frontières. Aucune identité « somme des régions = série nationale » n'est présumée : pertes, périmètres de réseaux, estimations, révisions et transformations peuvent différer et doivent être documentés avant d'expliquer un écart.

Les agrégats ORE par opérateur et activité ne doivent pas être additionnés avec des totaux qui les incluent déjà. Définir une clé et des groupes disjoints avant toute somme, puis conserver les manquants et secrets. Une somme de communes confidentielles ne garantit pas le total publié d'un département. Pour comparer les territoires, annoncer s'il s'agit d'un volume total, d'une valeur par habitant ou par point de livraison, avec dénominateurs compatibles ; aucun indicateur de ce type n'est calculé ici.

### Horodatage, qualité et disponibilité

Une future série régionale exige au minimum une clé `(code_insee_region, timestamp UTC)`, la nature, l'unité et la provenance. Il faut contrôler cadence, trous, doublons, nulls, couverture par année et changements de statut, région par région. Les deux heures locales répétées en automne restent distinctes en UTC ; l'heure inexistante au printemps ne doit pas être créée.

Le paramètre de fuseau ou le type datetime ne prouve pas le rattachement de l'étiquette à un support moyen. Pour la convention exacte début/fin des observations ODRÉ régionales : **elle ne peut pas être confirmée à partir des sources consultées.** Aucune moyenne de quatre instantanés ne doit être présentée comme une moyenne horaire physique exacte sans hypothèse et validation distinctes.

Les règles A/B nationales demeurent séparées. Une nature régionale connue ne résout pas par analogie l'ambiguïté de la source nationale historique. Le pas demi-horaire commun ne prouve pas une filiation identique. Avant tout rapprochement, il faudrait une période commune, des supports alignés et des statuts comparables ; une corrélation élevée ne suffirait pas à établir l'équivalence physique.

Enfin, une cadence d'actualisation horaire ou quotidienne n'est pas un délai de publication garanti. Les données régionales à 00:00 UTC n'ont pas été observées dans cette mission. Le contrôle récent national ne justifie aucun historique régional disponible à l'époque. Les versions révisées ne permettent pas à elles seules une évaluation opérationnelle fidèle.

## 8. Conclusion et intégration facultative

**Faisabilité démontrée au niveau documentaire :** des sources officielles annuelles existent pour les régions, départements et communes ; une source électrique régionale infra-horaire est également identifiée. Les usages descriptifs et cartographiques disposent donc de candidats précis. Aucun résultat numérique ou cartographique effectivement calculé n'est revendiqué.

**Faisabilité conditionnelle :** une extension régionale rétrospective horaire est envisageable après audit de la couverture, des supports et des statuts. Une éventuelle application actualisée exige en plus un contrôle répété de fraîcheur et de disponibilité à l'émission. Les cartes et comparaisons annuelles locales restent elles aussi conditionnées à la qualité des données et au référentiel géographique retenu.

**Absence de preuve suffisante :** les données annuelles examinées ne justifient pas une prévision horaire mesurée du total d'un département ou d'une commune. Aucune chaîne territoriale opérationnelle, disponibilité à minuit ou compatibilité directe avec A/B n'est démontrée.

Si le temps disponible le permet après les travaux prioritaires nationaux, proposer d'abord un complément descriptif annuel limité à un millésime et une échelle, dans un dossier séparé. Un audit régional infra-horaire pourrait constituer une seconde extension indépendante, avec ses propres sources, masques et protocole proposé. Les deux pistes demanderaient une décision distincte avant acquisition ou développement. Elles ne deviennent ni des livrables obligatoires ni des tâches préalables à la Mission 012.

Le README, les données, les scénarios A/B, les scripts et le protocole de Mission 011 restent inchangés. Aucun modèle, application, téléchargement volumineux, ajout à l'index, commit ou push n'est réalisé.

## 9. Contrôles de cette étude

Le contrôle `python scripts/check_documentation.py --include-untracked`, exécuté avec `.venv`, examine **28 fichiers** sans erreur ni avertissement. `git diff --check` ne signale aucune anomalie ; les espaces finaux du nouveau rapport ont aussi été contrôlés séparément, car cette commande Git ne couvre pas les fichiers non suivis. Les sept liens relatifs du document pointent vers des fichiers existants ; aucun chemin personnel absolu n'est présent.

Les empreintes SHA-256 des **55 fichiers préexistants contrôlés**, dont les données et les documents scientifiques, sont inchangées. Seul `reports/exploration_faisabilite_geographique.md` est créé, sans modification de fichier existant. L'index est vide. Aucun test unitaire supplémentaire n'est créé ou exécuté : la mission n'ajoute aucune fonction et reste documentaire.
