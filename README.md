# Prévoir le cours de NVIDIA ? Simulation Monte Carlo et backtest

**La question :** peut-on prévoir le cours de NVIDIA à 30 jours ? Et surtout, une méthode de prévision fait-elle mieux qu'une prévision naïve ("le prix dans 30 jours = le prix d'aujourd'hui") ?

Plutôt que d'afficher une prévision sans la vérifier, ce projet **teste les méthodes sur 5 ans d'historique** : on se place à 195 dates passées, on prévoit le prix 30 jours plus tard, puis on compare avec le prix réellement observé.

![Backtest](resultats/backtest.png)

---

## Résultats

**Backtest : 195 prévisions à 30 jours, de décembre 2021 à novembre 2025**

| Méthode | Erreur moyenne | Bonne direction (hausse / baisse) |
|---|---|---|
| **Naïve** (prix inchangé) | **14,3 %** | — |
| Régression linéaire sur 90 jours | 18,6 % | 53 % |
| Monte Carlo (médiane) | 16,2 % | 54 % |

![Erreur par méthode](resultats/erreurs_par_methode.png)

**Ce qu'il faut retenir**
- **Aucune méthode ne bat la prévision naïve.** Prolonger la tendance des 90 derniers jours fait même pire, avec 18,6 % d'erreur contre 14,3 %. C'est le comportement attendu sur un marché liquide : les mouvements de prix à court terme sont très difficiles à prévoir.
- **Deviner la direction revient à jouer à pile ou face** : 53 à 54 % de bonnes réponses.
- **En revanche, l'intervalle de risque est fiable.** L'intervalle Monte Carlo à 90 % a contenu le prix réel dans **89 % des cas**. Le modèle ne sait pas dire *où* ira le prix, mais il mesure correctement *jusqu'où* il peut aller. C'est exactement l'usage qu'en fait la gestion des risques.

**Simulation à 30 jours à partir du 16/12/2025** (prix de départ : 177,72 $)

![Simulation Monte Carlo](resultats/monte_carlo.png)

| | Valeur |
|---|---|
| Volatilité annuelle estimée | 50 % |
| Prix médian | 183 $ |
| Intervalle à 90 % | 139 $ à 243 $ (-22 % / +37 %) |
| Probabilité de hausse | 57 % |

---

## Méthode

- **Données** : 1 255 cours de clôture journaliers de NVIDIA, du 17/12/2020 au 16/12/2025.
- **Simulation Monte Carlo** : 10 000 trajectoires d'un mouvement brownien géométrique. Le rendement logarithmique journalier suit une loi normale, dont la moyenne et la volatilité sont estimées sur la dernière année.
- **Backtest sans biais d'anticipation** : à chaque date, les méthodes n'utilisent **que les données disponibles ce jour-là**.
- **Indicateurs** : erreur absolue moyenne (en % du prix réel), taux de bonne direction et taux de couverture de l'intervalle à 90 %.

---

## Ce que j'ai corrigé dans ma première version

- **Erreur d'unités dans la simulation** : la volatilité *journalière* était combinée à un horizon exprimé en *années*. L'incertitude à 30 jours était ainsi divisée par environ 16, et l'intervalle affiché (environ ±2 %) était beaucoup trop étroit par rapport à la réalité (-22 % / +37 %).
- **Prévision par moyenne mobile supprimée** : elle appliquait une hausse fixe arbitraire (+0,2 % par jour) au lieu d'estimer quoi que ce soit.
- **Ajout du backtest** : la première version prévoyait sans jamais vérifier ses prévisions.

---

## Lancer le projet

```bash
pip install -r requirements.txt
python prevision_nvidia.py
```

Le script (≈ 250 lignes commentées) génère dans `resultats/` les 3 graphiques, le détail du backtest (`backtest.csv`) et le rapport (`rapport.md`). L'horizon, le nombre de simulations et les fenêtres de calcul se modifient en haut du fichier.

```
nvidia-price-forecasting-backtest/
├── prevision_nvidia.py   Simulation, backtest et graphiques
├── data/NVDA.csv         Cours de clôture journaliers (Investing.com)
└── resultats/            Graphiques, backtest et rapport générés
```

---

## Limites

- **Le modèle suppose des rendements normaux** : il sous-estime les krachs et les envolées extrêmes, fréquents sur NVIDIA.
- **Une seule action, sur une période de forte hausse** (le cours a été multiplié par 13) : les résultats ne se généralisent pas à tous les marchés.
- **Les prévisions se chevauchent** (une tous les 5 jours, pour un horizon de 30 jours) : les 195 tests ne sont pas indépendants.

---

Projet individuel réalisé dans le cadre du **MBA Finance & Data Performance (ESLSCA Paris)**.

`Python` `pandas` `NumPy` `SciPy` `Matplotlib` `Monte Carlo` `Backtest` `Séries temporelles`

📫 [LinkedIn](https://www.linkedin.com/in/jessykouola) · [Profil GitHub](https://github.com/BantSERVER)
