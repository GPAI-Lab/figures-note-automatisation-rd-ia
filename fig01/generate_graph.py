#!/usr/bin/env python3
"""Figure 1. Frontière Elo humaine et machine aux échecs.

Lit les données de data/, écrit fig01_chess_elo.png et .svg. Méthode et provenance : README.md.
"""
import json, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker


# ── Charte graphique ─────────────────────────────────────────────────────────

BLEU_TEXTE  = "#031b3d"
FOND        = "#fcfdfe"
GRILLE      = "#c6d6e6"
BLEU_CLAIR  = "#4f86c6"
BLEU_MARINE = "#012a4d"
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
plt.rcParams["svg.hashsalt"] = "fig01"   # identifiants SVG stables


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


HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data", "frontiere_echecs_humain_machine.json")
OUT  = os.path.join(HERE, "fig01_chess_elo.png")

COL_HUM = BLEU_CLAIR
COL_IA  = BLEU_MARINE
BG      = FOND

EST_TYPES = {"estimation", "estimé"}


def mid_year(s):
    yrs = [float(p) for p in str(s).split("-") if p.strip().isdigit()]
    return sum(yrs) / len(yrs)


def load_series(entries, year_key):
    """Renvoie (x, y, is_est) triés par année."""
    rows = []
    for d in entries:
        y = mid_year(d[year_key]) if year_key == "periode" else float(d[year_key])
        rows.append((y, float(d["elo"]), d["type"].strip().lower() in EST_TYPES))
    rows.sort(key=lambda r: r[0])
    x = np.array([r[0] for r in rows])
    e = np.array([r[1] for r in rows])
    est = np.array([r[2] for r in rows])
    return x, e, est


def draw_frontier(ax, x, e, est, color):
    """Trace la ligne, puis les marqueurs (pleins = mesurés, creux = estimés)."""
    ax.plot(x, e, color=color, linewidth=2.8, solid_joinstyle="round",
            solid_capstyle="round", zorder=3)
    m = ~est
    ax.scatter(x[m], e[m], s=85, zorder=5, facecolors=color,
               edgecolors=BG, linewidths=1.2)
    ax.scatter(x[est], e[est], s=60, zorder=5, facecolors=BG,
               edgecolors=color, linewidths=2.0)


def main():
    data = json.load(open(DATA, encoding="utf-8"))
    xh, eh, esth = load_series(data["frontiere_humaine"], "periode")
    xm, em, estm = load_series(data["frontiere_machine"], "annee")

    fig, ax = plt.subplots(figsize=(13, 7))

    draw_frontier(ax, xh, eh, esth, COL_HUM)
    draw_frontier(ax, xm, em, estm, COL_IA)

    # Étiquettes directes des deux séries
    ax.text(1862, 2760, "Frontière de la performance humaine",
            color=COL_HUM, fontsize=_pt(fig, "annotation"), fontweight="bold",
            va="bottom", ha="left", zorder=6)
    ax.text(1972, 1250, "Frontière de la\nperformance IA",
            color=COL_IA, fontsize=_pt(fig, "annotation"), fontweight="bold",
            va="center", ha="left", linespacing=1.25, zorder=6)

    def idx(x, target):
        return int(np.argmin(np.abs(x - target)))

    def annot(text, xy, xytext, color):
        ax.annotate(text, xy=xy, xytext=xytext, ha="center", va="center",
                    fontsize=_pt(fig, "secondaire"), color=ENCRE,
                    linespacing=1.35, zorder=8,
                    bbox=dict(boxstyle="round,pad=0.45", fc=BG, ec=color,
                              lw=1.2),
                    arrowprops=dict(arrowstyle="-|>", color=color, lw=1.4,
                                    shrinkA=0, shrinkB=7,
                                    connectionstyle="arc3,rad=0"))

    im = idx(xm, 1997)
    annot(f"$\\bf{{Deep\\ Blue}}$ bat Kasparov\n1997 · {int(em[im])} Elo (estimé)",
          (xm[im], em[im]), (1962, 3380), COL_IA)
    ih = idx(xh, 2014)
    annot(f"$\\bf{{Magnus\\ Carlsen}}$\n2014 · {int(eh[ih])} Elo (record)",
          (xh[ih], eh[ih]), (2013, 2230), COL_HUM)

    # Légende : codage mesuré / estimé, commun aux deux séries
    ax.scatter([], [], s=85, facecolors=GRIS, edgecolors=BG, linewidths=1.2,
               label="performance Elo mesurée")
    ax.scatter([], [], s=60, facecolors=BG, edgecolors=GRIS, linewidths=2.0,
               label="valeur estimée")

    _style_axes(ax, grille="y")
    ax.set_xlabel("Année", fontsize=_pt(fig, "axe"), fontweight="bold",
                  color=ENCRE, labelpad=10)
    ax.set_ylabel("Niveau de jeu (score Elo)", fontsize=_pt(fig, "axe"),
                  fontweight="bold", color=ENCRE, labelpad=12)
    ax.set_xlim(1828, 2036)
    ax.set_ylim(500, 3850)
    ax.set_xticks(list(range(1850, 2026, 25)))
    ax.yaxis.set_major_locator(matplotlib.ticker.MultipleLocator(400))
    ax.tick_params(axis="both", which="major", length=5, color=AXES)
    _style_legend(ax, loc="upper left", scatterpoints=1)

    plt.tight_layout()
    _credit(fig)
    svg = os.path.splitext(OUT)[0] + ".svg"
    fig.savefig(OUT, dpi=150, bbox_inches="tight", facecolor=BG)
    fig.savefig(svg, bbox_inches="tight", facecolor=BG,
                metadata={"Date": None})
    plt.close(fig)
    print(f"Graphiques enregistrés : {os.path.basename(OUT)}, {os.path.basename(svg)}")


if __name__ == "__main__":
    main()
