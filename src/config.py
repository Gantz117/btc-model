"""Paramètres du modèle. Tout ce qui est réglable est ici."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"            # caches (données brutes)
SEED = DATA / "seed"
OUT = ROOT / "docs" / "data"    # sorties lues par le tableau de bord
for p in (DATA, OUT, OUT / "weekly", OUT / "monthly"):
    p.mkdir(parents=True, exist_ok=True)

GENESIS = "2009-01-03"
HALVINGS = ["2012-11-28", "2016-07-09", "2020-05-11", "2024-04-20", "2028-04-15"]  # 2028 = estimation

# Horizons (en jours) utilisés pour l'entraînement ; la prédiction se fait à l'horizon exact.
TRAIN_HORIZONS = [1, 2, 3, 4, 5, 6, 7, 9, 12, 15, 19, 24, 31]
TRAIN_START = "2013-01-01"
QUANTILES = (0.10, 0.50, 0.90)   # intervalle de confiance à 80 %
# Cible chiffrée au jour : désactivée (le backtest ne bat pas « prix inchangé » à 1 jour). Seule la fourchette est publiée.
CIBLE_JOUR = False
# Fourchettes symétriques autour de la cible : même écart vers le haut et vers le bas (en échelle log).
# Analyse du 14/12/2026 : les fourchettes du modèle penchaient vers le haut quand la baisse s'aggravait
# (rebond attendu), ce qui a multiplié les sorties par le bas pendant la chute de nov.–déc. 2026.
# False = largeurs haute et basse estimées séparément par le modèle (comportement d'avant).
FOURCHETTE_SYMETRIQUE = True
# Horizons dont la fourchette vient de la formule « volatilité simple » (src/simple_vol.py) et non du modèle.
# Analyse du 31/12/2026 (2020–2026, hors échantillon) : score meilleur que le modèle au jour et à la semaine ;
# non concluant à la fin de mois, qui garde donc le modèle. () = le modèle partout (comportement d'avant).
HORIZONS_VOLATILITE = ("jour", "semaine")
VOL_LAMBDAS = (0.94, 0.97, 0.985)
# Pour ces mêmes horizons : partir du prix au moment du calcul (Kraken) et du temps réellement restant,
# au lieu de la clôture de la veille. False = clôture de la veille.
PARTIR_DU_PRIX_ACTUEL = True

# Causalité de Granger : fenêtre d'analyse et seuil
GRANGER_WINDOW_DAYS = 3 * 365
GRANGER_MAX_LAG = 7
GRANGER_ALPHA = 0.05

# API BGeometrics (palier gratuit : ~10 requêtes/heure). Séries on-chain « whales » et cohortes.
# Si une série est réservée aux abonnés, elle est ignorée automatiquement.
BGEO_SERIES = {
    "coins-addr-10K-BTC": "whales_10k",          # BTC détenus par les adresses > 10 000 BTC
    "coins-addr-10K-1K-BTC": "whales_1k_10k",    # BTC détenus par les adresses 1 000–10 000 BTC
    "coins-addr-1K-100-BTC": "sharks_100_1k",    # BTC détenus par les adresses 100–1 000 BTC
    "sopr": "sopr",
    "lth-net-position-change-btc": "lth_netpos",  # variation de position des détenteurs long terme
    "funding-rate": "funding_rate",              # relevé toutes les 8 h -> moyenne journalière
    "etf-flow-btc": "etf_flow",                  # flux nets des ETF spot US (BTC), jours ouvrés depuis 2024-01-11
    "sth-realized-price": "sth_cost_basis",      # prix de revient des acheteurs < 155 j (gratuit : 7 jours de retard)
    "true-market-mean": "true_market_mean",      # prix de revient des coins actifs (gratuit : 7 jours de retard)
}
# Fréquence de rafraîchissement (jours) ; défaut 1. Les séries publiées avec retard n'ont pas besoin d'un appel quotidien.
BGEO_MAX_AGE = {"sth_cost_basis": 3, "true_market_mean": 3}
BGEO_MAX_CALLS = 9   # sur 10 requêtes/heure autorisées gratuitement
# Le palier gratuit ne renvoie que les ~4 dernières années : le cache local s'allonge ensuite jour après jour.
BGEO_SUM = {"etf_flow"}  # séries à agréger par somme (les autres par moyenne)

NEWS_FEEDS = [
    "https://cointelegraph.com/rss/tag/bitcoin",
    "https://www.coindesk.com/arc/outboundfeeds/rss/",
    "https://bitcoinmagazine.com/feed",
    "https://decrypt.co/feed",
    "https://news.google.com/rss/search?q=bitcoin+price&hl=en-US&gl=US&ceid=US:en",
]

# Gemini (API Google AI Studio, palier gratuit). Les modèles sont essayés dans l'ordre :
# si Google en retire un, le suivant prend le relais. Liste vérifiée le 02/11/2026.
# Modèles stables d'après ai.google.dev (vérifié le 15/11/2026). gemini-2.5-flash répond 404 aux nouvelles clés
# (réservé aux anciens utilisateurs). Un modèle retiré (404) est sauté ; « gemini-flash-latest » = dernier Flash.
GEMINI_MODELS = ["gemini-3.5-flash-lite", "gemini-3.8-flash", "gemini-3.6-flash", "gemini-3.1-flash-lite",
                 "gemini-flash-latest"]

HTTP_HEADERS = {"User-Agent": "Mozilla/5.0 (btc-model; +https://github.com)"}
