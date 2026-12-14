# Références naïves de prévision électrique — Mission 013

Au 14 décembre 2026, cette première partie définit les comparaisons avant tout calcul de performance. Elle reprend le [protocole 011](011_protocole_prevision_evaluation.md) et les règles de la [construction 012](012_construction_jeux_supervises.md).

## Information disponible à minuit

Pour chaque scénario $s\in\{A,B\}$, $Y^s_u$ désigne la puissance expérimentale en MW sur $[u,u+\Delta)$, avec $\Delta=1$ h. À l'origine quotidienne $t$ de 00:00 UTC, l'horizon $k\in\{1,\ldots,24\}$ vise l'heure commençant à $h=t+(k-1)\Delta$. Les deux scénarios utilisent des paires de demi-heures différentes. Une différence de performance ne permet pas de trancher la convention physique de l'étiquette RTE.

La comparaison est conditionnelle à l'accès aux valeurs révisées dès la fin de leur support ($L=0$). L'archive ne reconstitue ni les dates de publication ni les versions effectivement accessibles à chaque émission. Une puissance historique doit être calculable dans le scénario considéré et vérifier $u+\Delta\le t-L$. Les statuts finaux et les masques servent à l'audit et à la sélection rétrospective des fenêtres. Seules les entrées historiques alimentent les références. Aucune cible de la fenêtre, même celle de H+1, ne devient une entrée de cette émission.

## Références fixes

Les indices $s,t,k$ sont implicites dans les formules suivantes.

| Méthode | Prévision et entrée de la Mission 012 | Disponibilité et limite |
|---|---|---|
| Persistance | $P=Y^s_{u_*}$, dernière heure admissible, champ `persistence_mw` | $u_*$ est le plus grand début admissible tel que $0\le t-(u_*+\Delta)\le24\Delta$. Conserver cet âge. La valeur répétée aux 24 horizons ignore le profil intrajournalier. |
| Veille UTC | $J=Y^s_{h-24\Delta}$, champ `lag_target_24h_mw` | Support exact requis. À H+24, il finit à $t$ et tout délai positif l'exclut. Le type de journée peut changer. |
| Semaine précédente UTC | $S=Y^s_{h-168\Delta}$, champ `lag_target_168h_mw` | Support exact requis. À H+24, il finit 144 h avant $t$. Un même jour de semaine peut correspondre à un régime de consommation différent. |
| Combinaison fixe | $C=(J+S)/2$ | Complément proposé en section 5 du protocole 011. Les deux valeurs sont nécessaires. Les poids égaux ne sont pas ajustés et ne garantissent aucun gain. |

Pour un retard de $d$ heures, la fin du support vaut $t+(k-d)\Delta$. Les durées UTC ne préservent pas toujours l'heure locale aux changements d'heure. Une entrée requise manquante rend la prévision indisponible, sans substitution ni interpolation. Pour la persistance, la recherche bornée fait partie de la définition.

La combinaison fixe associe deux prévisions ponctuelles et fournit une seule valeur en MW par horizon. Elle ne produit ni ensemble de prédiction ni intervalle de prévision et ne quantifie pas l’incertitude.

## Populations et comparaison

Conserver la clé `(origin_utc, horizon)` dans chaque scénario. Vérifier son unicité et la présence des horizons 1 à 24 avant rapprochement avec les cibles. Une origine doit appartenir entièrement à son bloc UTC, jusqu'à la fin de H+24 incluse dans la borne autorisée.

- Le masque principal `common_minimal_ready` de `windows.csv` exige 24 cibles strictes et toutes les entrées du panel minimal dans chacun des deux scénarios. La combinaison fixe utilise deux entrées déjà requises.
- Le masque `common_extended_ready` exige en plus les retards de 1, 3 et 6 h au seuil et les moyennes et écarts-types de population sur 24 et 168 h complètes. Réévaluer les mêmes références sur ce sous-ensemble séparément. Comparer les méthodes à population identique dans chaque panel.

Les effectifs de contrôle proviennent du manifeste 012 à délai nul. En 2023, 351 origines sur 365 sont admissibles au panel minimal et 338 au complémentaire. En 2024, les effectifs correspondants sont de 358 et 349 sur 366. Chaque origine apporte 24 couples par scénario. Le panel complémentaire réduit sa propre couverture, sans changer la sélection principale.

Publier les effectifs, couvertures, indisponibilités et motifs d'exclusion par scénario, méthode, période et horizon. Distinguer les lacunes historiques, les cibles non strictes et les échecs techniques. Signaler toute sortie absente ou non finie sur le masque fixé avant calcul. Suspendre la comparaison affectée sans supprimer les erreurs gênantes ni remplacer une absence par zéro.

## Mesure des erreurs

Pour une méthode et un scénario donnés, sur un ensemble de clés $E$ de taille $N>0$,

$$
e_{t,k}=\widehat Y_{t,k}-Y^s_h,\qquad
\mathrm{MAE}=\frac{1}{N}\sum_{(t,k)\in E}|e_{t,k}|,\qquad
\mathrm{RMSE}=\sqrt{\frac{1}{N}\sum_{(t,k)\in E}e_{t,k}^2}.
$$

Une erreur positive indique une surestimation. La MAE mesure l'amplitude absolue moyenne en MW. La RMSE, également en MW, accorde davantage de poids aux grandes erreurs. Aucune des deux ne restitue le sens du biais. Pour un effectif nul, la métrique est indéfinie.

Calculer séparément les scores par horizon et sur les 24 horizons, pour 2023, pour 2024 puis sur l'union des clés des deux années. Chaque couple a le même poids. La RMSE globale se calcule sur les erreurs individuelles avant extraction de la racine carrée. La moyenne arithmétique des RMSE annuelles ou horaires ne convient pas. Les erreurs successives peuvent être dépendantes.

Les références fixes ne nécessitent aucun apprentissage. Une éventuelle combinaison ajustée relèverait d'une expérience distincte avec entraînement croissant jusqu'en 2022 puis 2023. Les scores de 2025 et du complément incomplet de 2026 restent réservés aux étapes ultérieures. Ces périodes ont déjà fait l'objet d'une exploration descriptive.
