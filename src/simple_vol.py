"""Fourchette 80 % « volatilité simple », publiée au jour et à la semaine (C.HORIZONS_VOLATILITE).

demi-largeur (log) = q · σ_λ · √(jours restants)
  σ_λ : volatilité EWMA ; λ choisi parmi C.VOL_LAMBDAS (plus λ est grand, plus la mémoire est longue) ;
  q   : quantile 80 % des écarts passés |rendement à h jours| / (σ_λ·√h).
λ et q sont recalculés une fois par an, avec les seules données antérieures au 1er janvier : c'est exactement
la procédure testée sur 2020–2026, et la largeur ne saute pas d'un jour à l'autre à cause d'un changement de λ."""
import numpy as np
import pandas as pd

from . import config as C
from .features import ewma_vol

HIST_START = "2014-01-01"
SELECTION_DAYS = 1460      # λ est choisi sur le score des 4 dernières années


def vols(close):
    lr = np.log(close).diff()
    return {lam: ewma_vol(lr, lam) for lam in C.VOL_LAMBDAS}


def _pin(y, q, t):
    return np.where(y >= q, t * (y - q), (1 - t) * (q - y))


def calibrate(close, V, h, cutoff):
    """(λ, q) pour l'horizon h, avec les seules cibles connues avant `cutoff`."""
    y = np.log(close.shift(-h) / close)
    y = y[(y.index >= HIST_START) & (y.index < cutoff - pd.Timedelta(days=h))].dropna()
    best = None
    for lam, v in V.items():
        s = v.reindex(y.index) * np.sqrt(h)
        q = float((y.abs() / s).quantile(0.80))
        score = (_pin(y, -q * s, 0.1) + _pin(y, q * s, 0.9))[y.index >= cutoff - pd.Timedelta(days=SELECTION_DAYS)].mean()
        if best is None or score < best[0]:
            best = (score, lam, q)
    return best[1], best[2]


def half_width(close, V, t0, h, days_left=None):
    """Demi-largeur en log à partir de la clôture t0. `days_left` : temps réellement restant, en jours."""
    lam, q = calibrate(close, V, h, pd.Timestamp(year=(t0 + pd.Timedelta(days=1)).year, month=1, day=1))
    return q * float(V[lam].loc[t0]) * np.sqrt(h if days_left is None else days_left), lam, q


def apply_to_backtest(df, close):
    """Remplace, aux horizons concernés, la fourchette du modèle par celle qui est publiée. Le backtest ne connaît
    que les clôtures : il part donc de la clôture de la veille et ne mesure pas l'effet du prix actuel."""
    out, V = df.copy(), vols(close)
    for (name, h, year), g in df.groupby(["horizon", "h", df["t"].dt.year]):
        if name not in C.HORIZONS_VOLATILITE:
            continue
        lam, q = calibrate(close, V, int(h), pd.Timestamp(year=int(year), month=1, day=1))
        w = q * V[lam].reindex(g["t"]).values * np.sqrt(h)
        out.loc[g.index, "q10"], out.loc[g.index, "q90"] = g["p0"] * np.exp(-w), g["p0"] * np.exp(w)
        out.loc[g.index, "q50"] = g["p0"]
    return out
