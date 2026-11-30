"""
Prévision du cours de NVIDIA : simulation Monte Carlo et backtest des méthodes.

Question : peut-on prévoir le cours de NVIDIA à 30 jours ?
Et surtout : les méthodes de prévision font-elles mieux qu'une prévision naïve ?

Étapes :
  1. Charger 5 ans de cours journaliers
  2. Simuler 10 000 trajectoires futures (Monte Carlo, mouvement brownien géométrique)
  3. Backtester 3 méthodes sur le passé : on se place à une date, on prévoit
     le prix 30 jours plus tard, puis on compare avec le prix réel
  4. Enregistrer les graphiques et le rapport

Lancer :  python prevision_nvidia.py
"""

from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # génère les images sans ouvrir de fenêtre
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import norm


# =============================================================================
# PARAMÈTRES
# =============================================================================

FICHIER_DONNEES = Path("data/NVDA.csv")
DOSSIER_RESULTATS = Path("resultats")

HORIZON = 30                  # nombre de jours de bourse à prévoir
NB_SIMULATIONS = 10_000
FENETRE_CALIBRAGE = 252       # 1 an d'historique pour estimer rendement et volatilité
FENETRE_TENDANCE = 90         # 90 jours pour la régression linéaire
PAS_BACKTEST = 5              # une prévision tous les 5 jours de bourse
NIVEAU_INTERVALLE = 0.90      # intervalle de confiance à 90 %
GRAINE_ALEATOIRE = 42         # résultats identiques à chaque lancement


# =============================================================================
# 1. DONNÉES
# =============================================================================

def charger_donnees():
    df = pd.read_csv(FICHIER_DONNEES, parse_dates=["Date"], index_col="Date")
    prix = df["Close"].sort_index()
    rendements = np.log(prix / prix.shift(1)).dropna()   # rendements logarithmiques
    return prix, rendements


# =============================================================================
# 2. SIMULATION MONTE CARLO
# =============================================================================

def simuler_trajectoires(prix_depart, mu, sigma, horizon, nb_simulations):
    """
    Mouvement brownien géométrique : chaque jour, le rendement logarithmique
    suit une loi normale de moyenne mu et d'écart-type sigma (paramètres JOURNALIERS).
    """
    rng = np.random.default_rng(GRAINE_ALEATOIRE)
    chocs = rng.normal(mu, sigma, size=(horizon, nb_simulations))
    return prix_depart * np.exp(np.cumsum(chocs, axis=0))   # une colonne = une trajectoire


def graphique_monte_carlo(prix, trajectoires):
    historique = prix.iloc[-120:]                            # 6 derniers mois
    dates_futures = pd.bdate_range(prix.index[-1], periods=HORIZON + 1)[1:]
    p5, p50, p95 = np.percentile(trajectoires, [5, 50, 95], axis=1)

    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(historique.index, historique, color="black", label="Cours historique")
    ax.plot(dates_futures, trajectoires[:, :50], color="steelblue", alpha=0.15, lw=0.8)
    ax.fill_between(dates_futures, p5, p95, color="steelblue", alpha=0.25, label="Intervalle 5 % – 95 %")
    ax.plot(dates_futures, p50, color="navy", lw=2, label="Médiane")
    ax.set_title(f"NVIDIA : {NB_SIMULATIONS:,} trajectoires simulées sur {HORIZON} jours".replace(",", " "))
    ax.set_ylabel("Prix ($)")
    ax.legend(loc="upper left")
    enregistrer(fig, "monte_carlo.png")


# =============================================================================
# 3. LES TROIS MÉTHODES DE PRÉVISION
# =============================================================================

def prevision_naive(historique):
    """Le prix dans 30 jours = le prix d'aujourd'hui (la référence à battre)."""
    return historique.iloc[-1]


def prevision_regression(historique):
    """Prolonge la droite de tendance des 90 derniers jours."""
    y = historique.iloc[-FENETRE_TENDANCE:].values
    x = np.arange(len(y))
    pente, ordonnee = np.polyfit(x, y, 1)
    return pente * (len(y) - 1 + HORIZON) + ordonnee


def prevision_monte_carlo(historique):
    """
    Médiane et intervalle à 90 % du mouvement brownien géométrique.
    Sur 30 jours, le rendement logarithmique suit une loi normale :
    moyenne = mu x 30 et écart-type = sigma x racine(30). On peut donc
    calculer la médiane et l'intervalle directement, sans simuler.
    """
    r = np.log(historique / historique.shift(1)).dropna().iloc[-FENETRE_CALIBRAGE:]
    mu, sigma = r.mean(), r.std()
    prix = historique.iloc[-1]
    z = norm.ppf(0.5 + NIVEAU_INTERVALLE / 2)                # 1,645 pour 90 %
    centre = mu * HORIZON
    ecart = sigma * np.sqrt(HORIZON)
    return prix * np.exp(centre), prix * np.exp(centre - z * ecart), prix * np.exp(centre + z * ecart)


# =============================================================================
# 4. BACKTEST
# =============================================================================

def backtest(prix):
    """On se place à des dates passées, on prévoit, puis on compare avec la réalité."""
    lignes = []
    for i in range(FENETRE_CALIBRAGE, len(prix) - HORIZON, PAS_BACKTEST):
        historique = prix.iloc[:i + 1]                       # uniquement ce qu'on savait ce jour-là
        prix_reel = prix.iloc[i + HORIZON]
        mediane, bas, haut = prevision_monte_carlo(historique)
        lignes.append({
            "Date": prix.index[i],
            "Prix du jour": historique.iloc[-1],
            "Prix réel à 30 jours": prix_reel,
            "Naïve": prevision_naive(historique),
            "Régression": prevision_regression(historique),
            "Monte Carlo": mediane,
            "Borne basse": bas,
            "Borne haute": haut,
        })
    return pd.DataFrame(lignes).set_index("Date")


def evaluer(resultats):
    """Erreur moyenne et taux de bonne direction (hausse / baisse) pour chaque méthode."""
    reel = resultats["Prix réel à 30 jours"]
    hausse_reelle = reel > resultats["Prix du jour"]
    scores = {}
    for methode in ["Naïve", "Régression", "Monte Carlo"]:
        prevision = resultats[methode]
        erreur = (prevision - reel).abs() / reel
        bonne_direction = (prevision > resultats["Prix du jour"]) == hausse_reelle
        scores[methode] = {
            "Erreur moyenne": erreur.mean(),
            "Bonne direction": np.nan if methode == "Naïve" else bonne_direction.mean(),
        }
    scores = pd.DataFrame(scores).T
    couverture = ((reel >= resultats["Borne basse"]) & (reel <= resultats["Borne haute"])).mean()
    return scores, couverture


def graphique_backtest(resultats):
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.fill_between(resultats.index, resultats["Borne basse"], resultats["Borne haute"],
                    color="steelblue", alpha=0.25, label="Intervalle Monte Carlo à 90 %")
    ax.plot(resultats.index, resultats["Prix réel à 30 jours"], color="black", lw=1.5, label="Prix réel 30 jours plus tard")
    ax.plot(resultats.index, resultats["Régression"], color="darkorange", lw=1, alpha=0.8, label="Prévision par régression")
    ax.set_title("Backtest : prévisions à 30 jours face au prix réellement observé")
    ax.set_ylabel("Prix ($)")
    ax.legend(loc="upper left")
    enregistrer(fig, "backtest.png")


def graphique_erreurs(scores):
    fig, ax = plt.subplots(figsize=(7, 4))
    couleurs = ["grey", "darkorange", "steelblue"]
    barres = ax.bar(scores.index, scores["Erreur moyenne"] * 100, color=couleurs)
    ax.bar_label(barres, fmt="%.1f %%")
    ax.set_ylabel("Erreur moyenne (%)")
    ax.set_title("Erreur moyenne des prévisions à 30 jours (plus bas = meilleur)")
    enregistrer(fig, "erreurs_par_methode.png")


# =============================================================================
# 5. SORTIES
# =============================================================================

def enregistrer(fig, nom):
    fig.tight_layout()
    fig.savefig(DOSSIER_RESULTATS / nom, dpi=120)
    plt.close(fig)


def ecrire_rapport(prix, mu, sigma, trajectoires, scores, couverture, nb_tests):
    finaux = trajectoires[-1]
    prix_actuel = prix.iloc[-1]
    p5, p50, p95 = np.percentile(finaux, [5, 50, 95])
    lignes = [
        "# Rapport : prévision du cours de NVIDIA",
        "",
        f"Données : {len(prix)} jours, du {prix.index[0]:%d/%m/%Y} au {prix.index[-1]:%d/%m/%Y}",
        "",
        f"## Simulation Monte Carlo à {HORIZON} jours",
        "",
        f"- Prix de départ : {prix_actuel:.2f} $",
        f"- Volatilité estimée : {sigma:.2%} par jour, soit {sigma * np.sqrt(252):.0%} par an",
        f"- Prix médian : {p50:.2f} $",
        f"- Intervalle à 90 % : {p5:.2f} $ à {p95:.2f} $ ({p5 / prix_actuel - 1:+.0%} / {p95 / prix_actuel - 1:+.0%})",
        f"- Probabilité de hausse : {(finaux > prix_actuel).mean():.0%}",
        "",
        f"## Backtest ({nb_tests} prévisions à {HORIZON} jours)",
        "",
        "| Méthode | Erreur moyenne | Bonne direction |",
        "|---|---|---|",
    ]
    for methode, ligne in scores.iterrows():
        direction = "—" if pd.isna(ligne["Bonne direction"]) else f"{ligne['Bonne direction']:.0%}"
        lignes.append(f"| {methode} | {ligne['Erreur moyenne']:.1%} | {direction} |")
    lignes += [
        "",
        f"Couverture de l'intervalle Monte Carlo à 90 % : **{couverture:.0%}** des prix réels sont tombés dedans.",
    ]
    (DOSSIER_RESULTATS / "rapport.md").write_text("\n".join(lignes), encoding="utf-8")


# =============================================================================
# PROGRAMME PRINCIPAL
# =============================================================================

def main():
    DOSSIER_RESULTATS.mkdir(exist_ok=True)
    prix, rendements = charger_donnees()
    print(f"Données : {len(prix)} jours ({prix.index[0]:%d/%m/%Y} au {prix.index[-1]:%d/%m/%Y})")

    # Simulation à partir de la dernière année d'historique
    recents = rendements.iloc[-FENETRE_CALIBRAGE:]
    mu, sigma = recents.mean(), recents.std()
    trajectoires = simuler_trajectoires(prix.iloc[-1], mu, sigma, HORIZON, NB_SIMULATIONS)
    graphique_monte_carlo(prix, trajectoires)

    # Backtest des trois méthodes
    resultats = backtest(prix)
    scores, couverture = evaluer(resultats)
    resultats.round(2).to_csv(DOSSIER_RESULTATS / "backtest.csv")
    graphique_backtest(resultats)
    graphique_erreurs(scores)

    ecrire_rapport(prix, mu, sigma, trajectoires, scores, couverture, len(resultats))
    print((DOSSIER_RESULTATS / "rapport.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
