#!/usr/bin/env python3
"""Figure 1 — Frontière ELO humaine et machine aux échecs.

Lit les données de data/, écrit fig01_chess_elo.png. Méthode et provenance : README.md.
"""
import json, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker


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


HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data", "frontiere_echecs_humain_machine.json")

COL_HUM = BLEU_MOYEN
COL_IA  = BLEU_TRAIT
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
    """Trace la ligne en trait plein, puis les marqueurs."""
    ax.plot(x, e, color=color, linewidth=3.5, linestyle="solid", zorder=3)
    m = ~est
    ax.scatter(x[m], e[m], color=color, s=55, zorder=5, alpha=0.85)
    ax.scatter(x[est], e[est], s=55, zorder=5,
               facecolors=BG, edgecolors=color, linewidths=1.8)


def main():
    data = json.load(open(DATA))
    xh, eh, esth = load_series(data["frontiere_humaine"], "periode")
    xm, em, estm = load_series(data["frontiere_machine"], "annee")

    XLIM = (1850, 2040)
    YLIM = (-10, 3800)

    fig, ax = plt.subplots(figsize=(13, 7))

    draw_frontier(ax, xh, eh, esth, COL_HUM)
    draw_frontier(ax, xm, em, estm, COL_IA)

    ax.text(1900, 2880, "frontière de la performance humaine",
            color=COL_HUM, fontsize=_pt(fig, "annotation"), fontweight="bold",
            va="bottom", ha="left", zorder=6)
    ax.text(1948, 825, "frontière de la performance IA",
            rotation=45, rotation_mode="anchor", color=COL_IA,
            fontsize=_pt(fig, "annotation"),
            fontweight="bold", va="bottom", ha="left", zorder=6)

    def idx(x, target):
        return int(np.argmin(np.abs(x - target)))

    def annot(text, xy, xytext, color):
        ax.annotate(text, xy=xy, xytext=xytext, ha="center", va="center",
                    fontsize=_pt(fig, "secondaire"), fontweight="bold",
                    color=color, zorder=8,
                    bbox=dict(boxstyle="round,pad=0.35", fc=BG, ec=color,
                              lw=1.3, alpha=0.96),
                    arrowprops=dict(arrowstyle="-|>", color=color, lw=1.8,
                                    shrinkA=4, shrinkB=5))

    ih = idx(xh, 2014); annot(f"Magnus Carlsen\n2014 · {int(eh[ih])} Elo (record)",
                              (xh[ih], eh[ih]), (2012, 1450), COL_HUM)

    ax.plot([], [], color=ENCRE, marker="o", markersize=8, linestyle="none",
            alpha=0.85, label="performances Elo mesurées")
    ax.plot([], [], color=ENCRE, marker="o", markersize=8, linestyle="none",
            markerfacecolor=BG, markeredgewidth=1.8, label="valeurs estimées")

    _style_axes(ax)
    ax.set_xlabel("Année", fontsize=_pt(fig, "axe"), fontweight="bold",
                  color=ENCRE, labelpad=10)
    ax.set_ylabel("niveau de jeu (score ELO)", fontsize=_pt(fig, "axe"),
                  fontweight="bold", color=ENCRE, labelpad=10)
    ax.set_xlim(*XLIM); ax.set_ylim(*YLIM)
    ax.set_xticks(list(range(1850, 2031, 25)))
    ax.tick_params(axis="x", labelrotation=45)
    ax.yaxis.set_major_locator(matplotlib.ticker.MultipleLocator(400))
    ax.yaxis.set_minor_locator(matplotlib.ticker.MultipleLocator(200))
    ax.tick_params(axis="y", which="minor", length=3, width=0.8)
    _style_legend(ax, loc="upper left")

    plt.tight_layout()
    out = os.path.join(HERE, "fig01_chess_elo.png")
    _credit(plt.gcf())
    plt.savefig(out, dpi=150, bbox_inches="tight")
    print(f"Sauvegardé : {out}")


if __name__ == "__main__":
    main()
