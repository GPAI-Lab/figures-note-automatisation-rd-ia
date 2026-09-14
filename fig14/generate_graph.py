#!/usr/bin/env python3
"""Figure 14 — Le modèle SIE dans son état initial : accélération max sur 12 mois.

Lit les données de data/, écrit fig14_acceleration_sie_initial.png. Méthode et provenance : README.md.
"""

from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle


# ── Charte graphique ─────────────────────────────────────────────────────────

BLEU_NUIT   = "#050a14"
BLEU_ENCRE  = "#040f21"
BLEU_TEXTE  = "#031b3d"
BLEU_BOITE  = "#02274b"
BLEU_TRAIT  = "#08345a"
FOND        = "#fcfdfe"
FOND_APLAT  = "#eff3f7"
GRILLE      = "#c6d6e6"
ROUGE       = "#f04135"
ROUGE_PALE  = "#f4cccc"
BLEU_MOYEN  = "#1b56a2"
BLEU_SOMBRE = "#0d3870"
GRIS_CLAIR  = "#a3b2bf"
GRIS        = "#5d7990"

ENCRE      = BLEU_TEXTE
AXES       = GRIS_CLAIR
CREDIT_INK = GRIS

LARGEUR_REF = 13.0
CORPS = dict(axe=18, graduation=16, categorie=16, legende=16, annotation=16,
             valeur=17, secondaire=13, credit=9)

plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["pdf.fonttype"] = 42


def _pt(fig, role):
    return CORPS[role] * fig.get_size_inches()[0] / LARGEUR_REF


def _style_axes(ax, grille="both", categoriel=None):
    fig = ax.figure
    fig.patch.set_facecolor(FOND)
    ax.set_facecolor(FOND)
    for cote in ("top", "right"):
        ax.spines[cote].set_visible(False)
    for cote in ("left", "bottom"):
        ax.spines[cote].set_color(AXES)
    ax.set_axisbelow(True)
    if grille:
        ax.grid(True, axis=grille, alpha=0.35, color=GRILLE, linestyle="--",
                linewidth=1.0)
    ax.tick_params(labelsize=_pt(fig, "graduation"), colors=ENCRE)
    if categoriel:
        ax.tick_params(axis=categoriel, length=0)


def _style_legend(ax, *args, **kwargs):
    kwargs.setdefault("fontsize", _pt(ax.figure, "legende"))
    kwargs.setdefault("framealpha", 0.92)
    kwargs.setdefault("edgecolor", GRILLE)
    kwargs.setdefault("facecolor", FOND)
    kwargs.setdefault("labelcolor", ENCRE)
    kwargs.setdefault("borderpad", 0.8)
    kwargs.setdefault("handletextpad", 0.9)
    return ax.legend(*args, **kwargs)


def _credit(fig):
    for x, txt, ha in ((0.005, "gpaipolicylab.org", "left"),
                       (0.995, "© 2026 GPAI Policy Lab", "right")):
        fig.text(x, 0.005, txt, ha=ha, va="bottom", fontsize=_pt(fig, "credit"),
                 color=CREDIT_INK, zorder=10)


def _fr(x, decimales=1):
    return f"{x:.{decimales}f}".replace(".", ",")


def _pct(x, decimales=0, signe=False):
    s = f"{x:+.{decimales}f}" if signe else f"{x:.{decimales}f}"
    return s.replace(".", ",") + "\u202f%"


def _mm_yyyy(t):
    mois = int(round(t * 12))
    return f"{mois % 12 + 1:02d}/{mois // 12}"


HERE = Path(__file__).resolve().parent
DATA = HERE / "data"

SEUILS = (1, 2, 3, 5, 10)

OUT = HERE / "fig14_acceleration_sie_initial.png"

C_BG, C_SIE = FOND, BLEU_ENCRE

LABEL = "Modèle SIE initial (Cobb-Douglas, calcul figé)"


def charge():
    """La série tracée, prise dans les accélérations gelées."""
    z = np.load(DATA / "acceleration_max_12m.npz")
    meta = dict(n=int(z["n"]), seed=int(z["seed"]),
                yardstick=float(z["yardstick"]))
    return z["cobb_douglas_compute000"], meta


def part(a):
    """Probabilité cumulée P(accélération ≥ ×N), en points de pourcentage."""
    return np.array([100.0 * float(np.mean(a >= N)) for N in SEUILS])


def render(p, out):
    """Barres simples : une par seuil, une seule hypothèse."""
    x = np.arange(len(SEUILS))
    largeur = 0.62

    haut = float(p.max())

    fig, ax = plt.subplots(figsize=(13, 6.4), dpi=150)

    for xi, pi in enumerate(p):
        ax.add_patch(Rectangle((xi - largeur / 2, 0), largeur, pi,
                               facecolor=C_SIE, edgecolor=C_SIE, linewidth=0,
                               zorder=3, label=LABEL if xi == 0 else None))
        ax.annotate(_pct(pi), (xi, pi), textcoords="offset points",
                    xytext=(0, 6), ha="center", va="bottom",
                    fontsize=_pt(fig, "valeur"), fontweight="bold",
                    color=ENCRE, zorder=5)

    _style_axes(ax, grille="y", categoriel="x")
    ax.set_xlim(-0.6, len(SEUILS) - 0.4)
    ax.set_xticks(x)
    ax.set_xticklabels([f"≥ ×{N}" for N in SEUILS],
                       fontsize=_pt(fig, "categorie"), fontweight="bold",
                       color=ENCRE)
    ax.set_ylim(0, haut * 1.32)
    ax.set_yticks(np.arange(0, 101, 20))
    ax.yaxis.set_major_formatter(lambda v, _: _pct(v))
    ax.set_xlabel("Accélération maximale sur 12 mois,\n"
                  "en années de progrès pré-accélération",
                  fontsize=_pt(fig, "axe"), fontweight="bold", color=ENCRE,
                  linespacing=1.4)
    ax.set_ylabel("Part des trajectoires", fontsize=_pt(fig, "axe"),
                  fontweight="bold", color=ENCRE)
    _style_legend(ax, loc="upper right")

    _credit(fig)
    fig.savefig(out, dpi=150, bbox_inches="tight", facecolor=C_BG)
    plt.close(fig)


def main():
    a, meta = charge()
    p = part(a)

    print(f"[{OUT.name}]  n = {meta['n']}, graine {meta['seed']}, "
          f"yardstick {_fr(meta['yardstick'], 3)} OOM(a)/an")
    print(f"\n{'seuil':>7} | {'part':>17}")
    print("-" * 27)
    for j, N in enumerate(SEUILS):
        print(f"{'≥ ×' + str(N):>7} | {_pct(p[j], 1):>17}")

    render(p, OUT)
    print(f"\nGraphique enregistré : {OUT.name}")


if __name__ == "__main__":
    main()
