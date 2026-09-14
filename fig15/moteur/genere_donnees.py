#!/usr/bin/env python3
"""Régénère les 4 × 1000 accélérations de ../data/acceleration_max_12m.npz
(figures 14 et 15) : tirages appariés graine 42, bras Cobb-Douglas et CES
(σ = 0,9), calcul figé et croissant. Par défaut, calcule et compare au npz
publié (écart 0.0 attendu, ~1 min) sans rien écrire ; `--ecrire` le remplace.
"""
import argparse
from pathlib import Path

import numpy as np

from moteur import (CAP_AMP, DT_LOGICIEL_MOIS, HORIZON_MOIS,
                    calibrer, gain_max_12_mois, simuler, tirer_parametres)

N = 1000
GRAINE = 42
SIGMA_CES = 0.9
SEUILS = (1, 2, 5, 10)

# 1 an de progrès au rythme récent : 0,5 OOM logiciel + 0,5 OOM matériel.
YARDSTICK = (12.0 / DT_LOGICIEL_MOIS) / 8.0 + 0.5

NPZ = Path(__file__).resolve().parent.parent / "data" / "acceleration_max_12m.npz"


def bras(r0, p, f0, limit_years, sigma, croissance):
    """Accélération max sur 12 mois, en multiples du yardstick, par tirage."""
    rho = 1.0 - 1.0 / sigma
    out = np.empty(len(r0))
    for i in range(len(r0)):
        lam, beta = calibrer(float(r0[i]), float(p[i]))
        res = simuler(lam, beta, rho, float(f0[i]), float(limit_years[i]), croissance)
        eflop = res["gain_logiciel"] / CAP_AMP + res["gain_calcul"]
        out[i] = gain_max_12_mois(res["times"], eflop) / YARDSTICK
    return out


def main():
    parseur = argparse.ArgumentParser(description=__doc__)
    parseur.add_argument("--ecrire", action="store_true",
                         help="remplace ../data/acceleration_max_12m.npz")
    args = parseur.parse_args()

    r0, p, f0, limit_years = tirer_parametres(N, GRAINE)

    resultats = {}
    for croissance in (0.25, 0.0):
        for nom, sigma in (("cobb_douglas", 1.0), ("ces", SIGMA_CES)):
            cle = "%s_compute%03d" % (nom, round(croissance * 100))
            resultats[cle] = bras(r0, p, f0, limit_years, sigma, croissance)
            probs = "  ".join("≥×%d %5.1f%%" % (s, 100 * np.mean(resultats[cle] >= s))
                              for s in SEUILS)
            print("%-24s %s" % (cle, probs), flush=True)

    if NPZ.exists():
        ref = np.load(NPZ)
        ecart = max(float(np.abs(resultats[c] - ref[c]).max()) for c in resultats)
        print("écart max au npz publié : %g" % ecart)

    if args.ecrire:
        np.savez_compressed(
            NPZ,
            yardstick=np.float64(YARDSTICK), n=np.int64(N), seed=np.int64(GRAINE),
            sigma_ces=np.float64(SIGMA_CES), horizon_mois=np.float64(HORIZON_MOIS),
            **resultats)
        print("écrit :", NPZ)


if __name__ == "__main__":
    main()
