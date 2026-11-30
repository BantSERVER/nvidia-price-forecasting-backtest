# Rapport : prévision du cours de NVIDIA

Données : 1255 jours, du 17/12/2020 au 16/12/2025

## Simulation Monte Carlo à 30 jours

- Prix de départ : 177.72 $
- Volatilité estimée : 3.13% par jour, soit 50% par an
- Prix médian : 183.01 $
- Intervalle à 90 % : 138.91 $ à 242.83 $ (-22% / +37%)
- Probabilité de hausse : 57%

## Backtest (195 prévisions à 30 jours)

| Méthode | Erreur moyenne | Bonne direction |
|---|---|---|
| Naïve | 14.3% | — |
| Régression | 18.6% | 53% |
| Monte Carlo | 16.2% | 54% |

Couverture de l'intervalle Monte Carlo à 90 % : **89%** des prix réels sont tombés dedans.