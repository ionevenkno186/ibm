import math
import numpy as np


def dixon_coles_probs(lam_home: float, lam_away: float, rho: float = -0.05, max_goals: int = 8):
    """
    Egyszerűsített Dixon–Coles gólmodell.
    A rho korrigálja az alacsony gólszámú döntetleneket (0-0, 1-1, 1-0, 0-1).
    Visszaadja: (hazai_győzelem_%, döntetlen_%, vendég_győzelem_%)
    """
    def poisson_pmf(k, lam):
        return (lam ** k) * math.exp(-lam) / math.factorial(k)

    def tau(x, y, lh, la, r):
        if x == 0 and y == 0:
            return 1.0 - lh * la * r
        elif x == 0 and y == 1:
            return 1.0 + lh * r
        elif x == 1 and y == 0:
            return 1.0 + la * r
        elif x == 1 and y == 1:
            return 1.0 - r
        return 1.0

    p_home = 0.0
    p_draw = 0.0
    p_away = 0.0

    for h in range(max_goals + 1):
        ph = poisson_pmf(h, lam_home)
        for a in range(max_goals + 1):
            pa = poisson_pmf(a, lam_away)
            p = ph * pa * tau(h, a, lam_home, lam_away, rho)
            if p < 0:
                p = 0.0
            if h > a:
                p_home += p
            elif h == a:
                p_draw += p
            else:
                p_away += p

    total = p_home + p_draw + p_away
    if total == 0:
        return 33.3, 33.3, 33.3
    return (p_home / total) * 100.0, (p_draw / total) * 100.0, (p_away / total) * 100.0


def elo_win_prob(home_rating: float, away_rating: float, home_adv: float = 65.0) -> float:
    """
    Elo alapú hazai győzelmi esély (0-100%).
    NBA: home_adv ~ 65-75 Elo (~2.5-3 pont)
    NFL: home_adv ~ 48-55 Elo (~2 pont)
    """
    diff = (home_rating + home_adv) - away_rating
    return (1.0 / (1.0 + 10.0 ** (-diff / 400.0))) * 100.0


def brier_score(probs_pct: list[float], outcomes: list[int]) -> float:
    """
    Brier-score számítása (0.00 = tökéletes, 0.25 = érmedobás).
    outcomes: 1 ha bejött a tipp, 0 ha nem.
    """
    if not probs_pct or len(probs_pct) != len(outcomes):
        return 0.0
    p = np.array(probs_pct) / 100.0
    y = np.array(outcomes)
    return float(np.mean((p - y) ** 2))
