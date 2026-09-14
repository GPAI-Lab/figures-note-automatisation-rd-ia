#!/usr/bin/env python3
"""Réimplémentation minimale du modèle SIE (Davidson & Houlden, 2025), fonction
de recherche Cobb-Douglas (σ = 1) ou CES (σ ≠ 1). Produit les données de
../data/acceleration_max_12m.npz (figures 14 et 15). Équations, correctifs et
provenance : README.md.

Reproduction bit-exacte du npz publié : l'ordre des tirages de
`tirer_parametres` et chaque expression numérique de `simuler` sont figés.
"""
import numpy as np
from scipy.integrate import solve_ivp

LOG2 = np.log10(2.0)     # OOM par doublement
CAP_AMP = 8.0 * LOG2     # OOM de logiciel (copies effectives) par OOM de compute effectif

ALPHA = 0.5              # poids du travail dans la fonction de recherche
PART_LOGICIEL = 0.5      # part du progrès de référence attribuée au logiciel
DT_LOGICIEL_MOIS = 3.0   # doublement initial du logiciel (rythme récent : 4 doublements/an)
HORIZON_MOIS = 48.0


def tirer_parametres(n, seed):
    """n jeux (r0, p, f0, limit_years), marginales par défaut du modèle SIE.
    Graine globale NumPy et ordre des tirages figés (reproduction bit-exacte)."""
    np.random.seed(seed)

    def log_uniforme(bas, haut):
        return np.exp(np.random.uniform(np.log(bas), np.log(haut), size=n))

    f0 = log_uniforme(2.0, 32.0)          # speed-up initial dû à l'automatisation
    r0 = log_uniforme(0.4, 3.6)           # rendement initial de la recherche
    limit_years = np.random.uniform(6.0, 16.0, size=n)  # distance au plafond
    p = log_uniforme(0.15, 0.6)           # rendements décroissants de la recherche
    return r0, p, f0, limit_years


def calibrer(r0, p, alpha=ALPHA):
    """(r0, p) de Davidson -> (λ, β) du moteur, via r0 = λα/β et p = λα."""
    return p / alpha, p / r0


def poids_effectif_travail(L, C, alpha, rho):
    """α_eff dans la CES en (L, C) ; rho = 0 redonne la Cobb-Douglas (α constant).
    Évalué en log-sum-exp pour rester stable quand L explose."""
    L = max(L, 1e-300)
    C = max(C, 1e-300)
    if abs(rho) < 1e-8:
        return alpha
    terme_L = np.log(alpha) + rho * np.log(L)
    terme_C = np.log(1 - alpha) + rho * np.log(C)
    m = max(terme_L, terme_C)
    return np.exp(terme_L - (m + np.log(np.exp(terme_L - m) + np.exp(terme_C - m))))


def simuler(lam, beta, rho, f0, limit_years, croissance_calcul_oom_an,
            alpha=ALPHA, horizon_mois=HORIZON_MOIS):
    """Intègre le SIE depuis l'automatisation totale (t = 0). Renvoie `times`
    (mois, 500 points), `gain_logiciel` et `gain_calcul` (log10 cumulés)."""
    fige = croissance_calcul_oom_an < 1e-6
    g_C = 0.0 if fige else np.log(2) / (12.0 / (croissance_calcul_oom_an / LOG2))
    plafond_S = (2 ** (4 / PART_LOGICIEL)) ** limit_years
    log_plafond = np.log(plafond_S)
    g_S0 = np.log(2) / (DT_LOGICIEL_MOIS / f0)

    def edo(t, y):
        S, g_S = y
        C = np.exp(g_C * t)
        a_eff = poids_effectif_travail(S, C, alpha, rho)   # L = S : R&D automatisée
        avancee = max(0, min(1, np.log(max(S, 1)) / log_plafond))
        declin = max(1 - avancee, 0)                       # épuisement linéaire des idées
        p_eff = lam * a_eff
        amortisseur = max(declin, 1e-12)                   # déclin -> 0 : amortissement -> ∞
        d_gS = g_S * ((p_eff - beta / amortisseur) * g_S + lam * (1 - a_eff) * g_C)
        return [g_S * S, d_gS]

    def plafond_atteint(t, y):
        return y[0] - plafond_S
    plafond_atteint.terminal, plafond_atteint.direction = True, 1

    def croissance_eteinte(t, y):
        return y[1] - 1e-10
    croissance_eteinte.terminal, croissance_eteinte.direction = True, -1

    sol = solve_ivp(edo, [0, horizon_mois], [1.0, g_S0], method="RK45",
                    rtol=1e-8, atol=1e-10, max_step=0.5, dense_output=True,
                    events=[plafond_atteint, croissance_eteinte])

    t = np.linspace(0, sol.t[-1], 500)
    S, _ = sol.sol(t)
    C = np.exp(g_C * t)
    return {"times": t,
            "gain_logiciel": np.log10(np.maximum(S, 1e-300)),
            "gain_calcul": np.log10(np.maximum(C, 1e-300))}


def gain_max_12_mois(t, traj, fenetre_mois=12.0, npts=3000):
    """Plus grand gain de `traj` sur une fenêtre glissante de 12 mois."""
    if t[-1] <= 0:
        return 0.0
    grille = np.linspace(0, t[-1], npts)
    debut = np.interp(grille, t, traj, right=traj[-1])
    fin = np.interp(grille + fenetre_mois, t, traj, right=traj[-1])
    return float(np.max(fin - debut))
