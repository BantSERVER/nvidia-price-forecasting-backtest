# Rapport : prévision de cours à 30 jours

## Backtest sur 6 actifs

Erreur moyenne de chaque méthode et couverture de l'intervalle Monte Carlo à 90 %.

| Actif | Période | Tests | Naïve | Régression | Monte Carlo | Couverture 90 % | Meilleure méthode |
|---|---|---|---|---|---|---|---|
| NVIDIA | 12/2020 – 12/2025 | 195 | 14.3% | 18.6% | 16.2% | 89% | Naïve |
| Apple | 12/2020 – 12/2025 | 195 | 7.1% | 10.8% | 7.8% | 88% | Naïve |
| S&P 500 | 12/2020 – 12/2025 | 195 | 4.4% | 5.6% | 4.4% | 88% | Monte Carlo |
| Or | 12/2020 – 12/2025 | 196 | 4.3% | 5.4% | 4.0% | 92% | Monte Carlo |
| EUR/USD | 12/2020 – 12/2025 | 204 | 2.1% | 2.9% | 2.1% | 89% | Naïve |
| TotalEnergies | 12/2020 – 12/2025 | 200 | 5.5% | 8.1% | 6.0% | 93% | Naïve |

## Simulation Monte Carlo à 30 jours : NVIDIA

- Prix de départ : 177.31 $ (au 16/12/2025)
- Volatilité estimée : 3.13% par jour, soit 50% par an
- Prix médian : 182.59 $
- Intervalle à 90 % : 138.58 $ à 242.28 $ (-22% / +37%)
- Probabilité de hausse : 57%