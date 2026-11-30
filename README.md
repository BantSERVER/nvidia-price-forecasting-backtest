# Peut-on prévoir un cours de bourse à 30 jours ? Monte Carlo et backtest sur 6 actifs

**La question :** une méthode de prévision fait-elle mieux qu'une prévision naïve ("le prix dans 30 jours = le prix d'aujourd'hui") ?

Plutôt que d'afficher une prévision sans la vérifier, ce projet **teste trois méthodes sur 5 ans d'historique et sur 6 actifs de natures différentes**. Pour chaque actif, on se place à environ 200 dates passées, on prévoit le prix 30 jours plus tard, puis on compare avec le prix réellement observé.

![Comparaison des méthodes sur 6 actifs](resultats/comparaison_actifs.png)

---

## Résultats

**Près de 1 200 prévisions à 30 jours, de décembre 2021 à novembre 2025 (erreur absolue moyenne)**

| Actif | Naïve | Régression (90 j) | Monte Carlo | Couverture de l'intervalle à 90 % |
|---|---|---|---|---|
| NVIDIA | **14,3 %** | 18,6 % | 16,2 % | 89 % |
| Apple | **7,1 %** | 10,8 % | 7,8 % | 88 % |
| S&P 500 | 4,4 % | 5,6 % | **4,4 %** | 88 % |
| Or | 4,3 % | 5,4 % | **4,0 %** | 92 % |
| EUR/USD | **2,1 %** | 2,9 % | 2,1 % | 89 % |
| TotalEnergies | **5,5 %** | 8,1 % | 6,0 % | 93 % |

**Ce qu'il faut retenir**
1. **La prévision naïve est presque imbattable.** Elle gagne sur 4 actifs sur 6. Monte Carlo ne la devance que sur le S&P 500 (à peine) et sur l'or (de 0,3 point). Ce sont les deux actifs à la tendance haussière la plus régulière sur la période.
2. **Prolonger la tendance récente est toujours la pire méthode.** La régression sur 90 jours fait moins bien que la prévision naïve sur les 6 actifs, avec jusqu'à 50 % d'erreur en plus. Le "momentum" des 3 derniers mois ne se prolonge pas de façon prévisible.
3. **L'intervalle de risque, lui, est fiable partout.** L'intervalle Monte Carlo à 90 % contient le prix réel dans 88 à 93 % des cas, sur les 6 actifs, qu'il s'agisse d'actions, d'un indice, d'or ou d'une devise. Le modèle ne sait pas dire *où* ira le prix, mais il mesure correctement *jusqu'où* il peut aller. C'est l'usage qu'en fait la gestion des risques (VaR, scénarios de stress).

**Détail pour NVIDIA** : l'intervalle Monte Carlo suit le prix réel, même pendant la hausse de 2023-2024.

![Backtest NVIDIA](resultats/backtest.png)

**Simulation à 30 jours au 16/12/2025** : prix médian de 183 $, intervalle à 90 % de 139 $ à 242 $ (-22 % / +37 %), probabilité de hausse de 57 %.

![Simulation Monte Carlo](resultats/monte_carlo.png)

---

## Méthode

- **Données** : 5 ans de cours de clôture journaliers (décembre 2020 à décembre 2025), téléchargés depuis Yahoo Finance.
- **Les 3 méthodes comparées :**
  - *Naïve* : le prix dans 30 jours est égal au prix du jour. C'est la référence à battre.
  - *Régression linéaire* : on prolonge la droite de tendance des 90 derniers jours.
  - *Monte Carlo* : mouvement brownien géométrique calibré sur la dernière année (rendement moyen et volatilité). On retient la médiane comme prévision, et l'intervalle 5 %–95 % comme mesure du risque.
- **Backtest sans biais d'anticipation** : à chaque date, les méthodes n'utilisent **que les données disponibles ce jour-là**.
- **Indicateurs** : erreur absolue moyenne (en % du prix réel) et taux de couverture de l'intervalle à 90 %.

---

## Ce que j'ai corrigé dans ma première version

- **Erreur d'unités dans la simulation** : la volatilité *journalière* était combinée à un horizon exprimé en *années*. L'incertitude à 30 jours était ainsi divisée par environ 16, et l'intervalle affiché (environ ±2 %) était beaucoup trop étroit par rapport à la réalité (-22 % / +37 % pour NVIDIA).
- **Prévision par moyenne mobile supprimée** : elle appliquait une hausse fixe arbitraire (+0,2 % par jour) au lieu d'estimer quoi que ce soit.
- **Ajout du backtest, puis extension à 6 actifs** : la première version prévoyait le cours de NVIDIA sans jamais vérifier ses prévisions.

---

## Lancer le projet

```bash
pip install -r requirements.txt
python telecharger_donnees.py   # optionnel : les données sont déjà dans data/
python prevision_cours.py
```

Pour ajouter un actif, il suffit d'ajouter son symbole Yahoo dans `telecharger_donnees.py` et une ligne dans la liste `ACTIFS` en haut de `prevision_cours.py`. L'horizon, le nombre de simulations et les fenêtres de calcul se modifient au même endroit.

```
nvidia-price-forecasting-backtest/
├── prevision_cours.py        Simulation, backtest et graphiques (≈ 280 lignes commentées)
├── telecharger_donnees.py    Téléchargement des cours (Yahoo Finance)
├── data/                     Cours de clôture des 6 actifs
└── resultats/                Graphiques, comparaison et rapport générés
```

---

## Limites

- **Le modèle suppose des rendements normaux** : il sous-estime les krachs et les envolées extrêmes.
- **Une seule période (2020-2025)**, globalement haussière pour les actions et l'or : la petite avance de Monte Carlo sur le S&P 500 et l'or vient de cette tendance et pourrait disparaître sur une période baissière.
- **Les prévisions se chevauchent** (une tous les 5 jours, pour un horizon de 30 jours) : les tests ne sont pas indépendants, et les écarts de quelques dixièmes de point entre méthodes ne sont pas significatifs.

---

Projet individuel réalisé dans le cadre du **MBA Finance & Data Performance (ESLSCA Paris)**.

`Python` `pandas` `NumPy` `SciPy` `Matplotlib` `Monte Carlo` `Backtest` `Séries temporelles`

📫 [LinkedIn](https://www.linkedin.com/in/jessykouola) · [Profil GitHub](https://github.com/BantSERVER)
