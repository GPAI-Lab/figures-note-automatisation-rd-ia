#!/usr/bin/env python3
"""Figure 9 — Baromètre des politiques de gel du compute (modèle AIF).

Lit les données de data/, écrit fig09_policy_barometer.png. Méthode et provenance : README.md.
"""

import json
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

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
DATA = HERE / "data" / "policy_barometer_data_mceli.json"
OUT = HERE / "fig09_policy_barometer.png"


C_BG = FOND
ORANGE = "#f08a3c"
RAMPE = [ROUGE, ORANGE, BLEU_MOYEN, BLEU_SOMBRE, BLEU_ENCRE]

def categorize(t):
    if t is None:
        return 4          # jamais atteint -> "après 2050"
    if t < 2030:
        return 0
    if t < 2035:
        return 1
    if t < 2040:
        return 2
    if t < 2050:
        return 3
    return 4              # >= 2050 -> "après 2050"

def main():
    data = json.load(open(DATA))
    baseline = data["baseline"]
    frozen = {int(k): v for k, v in data["frozen"].items()}

    seg_labels = ["< 2030", "2030–2035", "2035–2040", "2040–2050", "> 2050"]
    colors = RAMPE
    text_colors = [C_BG] * len(RAMPE)
    label_colors = RAMPE

    scenarios = [("Simulation de référence\n(pas de gel)", baseline)]
    scenarios += [(f"Gel de la puissance\nde calcul en {y}", frozen[y])
                  for y in sorted(frozen)]

    fig, ax = plt.subplots(figsize=(13, 7.5))

    y_positions = np.arange(len(scenarios))[::-1].astype(float)
    bar_height = 0.62
    segment_labels = []          # (étiquette, largeur du segment en %)

    for ypos, (label, times) in zip(y_positions, scenarios):
        n = max(len(times), 1)
        counts = [0, 0, 0, 0, 0]
        for v in times:
            counts[categorize(v)] += 1
        is_ref = label.startswith("Simulation de référence")
        cum = 0.0
        for k, (c, color, tc) in enumerate(zip(counts, colors, text_colors)):
            if c > 0:
                w = 100.0 * c / n
                ax.barh(ypos, w, left=cum, height=bar_height, color=color,
                        edgecolor=C_BG, linewidth=1.0, zorder=2)
                segment_labels.append((
                    ax.text(cum + w / 2, ypos, _pct(w), ha="center",
                            va="center", fontsize=_pt(fig, "secondaire"),
                            color=tc, fontweight="bold", zorder=3), w))
                if is_ref:
                    base_y = ypos + bar_height / 2 + 0.10
                    if k == 2:
                        lx, ly = cum + w, base_y + 0.34
                    elif k == 3:
                        lx, ly = cum, base_y
                    else:
                        lx, ly = cum + w / 2, base_y
                    ax.text(lx, ly, seg_labels[k], ha="center", va="bottom",
                            fontsize=_pt(fig, "annotation"), fontweight="bold",
                            color=label_colors[k], zorder=4)
                cum += w

    _style_axes(ax, grille="x", categoriel="y")
    ax.set_yticks(y_positions)
    ax.set_yticklabels([s[0] for s in scenarios],
                       fontsize=_pt(fig, "categorie"), fontweight="bold",
                       color=ENCRE)
    ax.set_ylim(min(y_positions) - 0.7, max(y_positions) + 0.95)
    ax.set_xlim(0, 100)
    ax.set_xlabel("Pourcentage de trajectoires atteignant AGI-SC par date",
                  fontsize=_pt(fig, "axe"), fontweight="bold", color=ENCRE)
    ax.xaxis.set_major_formatter(lambda v, _: _pct(v))

    fig.tight_layout(rect=[0, 0.055, 1, 1])

    fig.canvas.draw()
    rendu = fig.canvas.get_renderer()
    x0 = ax.transData.transform((0.0, 0.0))[0]
    for artiste, largeur in segment_labels:
        place = ax.transData.transform((largeur, 0.0))[0] - x0
        if artiste.get_window_extent(rendu).width > 0.78 * place:
            artiste.remove()

    _credit(fig)
    fig.savefig(OUT, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print(f"Graphique enregistré : {OUT}")

if __name__ == "__main__":
    main()
