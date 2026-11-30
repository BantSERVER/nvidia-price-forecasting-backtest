"""
Télécharge 5 ans de cours journaliers depuis Yahoo Finance dans le dossier data/.

Lancer :  python telecharger_donnees.py
(nécessite :  pip install yfinance)
"""

from pathlib import Path

import yfinance as yf

DATE_DEBUT = "2020-12-17"
DATE_FIN = "2025-12-17"

# nom du fichier -> symbole Yahoo Finance
SYMBOLES = {
    "NVDA": "NVDA",          # NVIDIA
    "AAPL": "AAPL",          # Apple
    "SP500": "^GSPC",        # indice S&P 500
    "OR": "GC=F",            # once d'or (contrat à terme)
    "EURUSD": "EURUSD=X",    # taux de change euro / dollar
    "TTE": "TTE.PA",         # TotalEnergies (Bourse de Paris)
}

dossier = Path(__file__).parent / "data"
dossier.mkdir(exist_ok=True)

for nom, symbole in SYMBOLES.items():
    donnees = yf.download(symbole, start=DATE_DEBUT, end=DATE_FIN, auto_adjust=True, progress=False)
    if donnees.empty:
        print(f"{nom} : aucune donnée reçue")
        continue
    cloture = donnees["Close"].squeeze().dropna().round(4)
    cloture.index.name = "Date"
    cloture.rename("Close").to_csv(dossier / f"{nom}.csv")
    print(f"{nom} : {len(cloture)} jours enregistrés")
