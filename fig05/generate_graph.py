#!/usr/bin/env python3
"""Figure 5 — Accélération maximale sur 1 an : modèle AIF vs modèle SIE.

Lit les données de data/, écrit fig05_accel_max_aif_sie.png. Méthode et provenance : README.md.
"""

from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from matplotlib.ticker import FixedLocator, FuncFormatter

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
DATA_AIF = HERE / "data" / "mc_eli_effective_compute.npz"
DATA_SIE = HERE / "data" / "davidson_sie_times_months.npz"

BASELINE_LO = 2024.0
BASELINE_HI = 2025.0
WINDOW = 1.0            # fenêtre glissante (années)
SEARCH_START = 2026.0   # début de recherche du max
SEARCH_END = 2100.0

OUT = HERE / "fig05_accel_max_aif_sie.png"

C_BOX = BLEU_BOITE
C_BG = FOND
Y_LO, Y_HI = 0.5, 24.0

def max_acceleration(times, series):
    """Ratio max (rythme sur 1 an / rythme baseline) le long d'une trajectoire AIF."""
    i_lo = int(np.argmin(np.abs(times - BASELINE_LO)))
    i_hi = int(np.argmin(np.abs(times - BASELINE_HI)))
    base = (series[i_hi] - series[i_lo]) / (times[i_hi] - times[i_lo])
    if base <= 0:
        return None
    w = int(round(WINDOW / (times[1] - times[0])))
    i_start = int(np.argmin(np.abs(times - SEARCH_START)))
    best = 0.0
    for i in range(i_start, len(times)):
        if times[i] > SEARCH_END:
            break
        j = i + w
        if j >= len(times) or times[j] > SEARCH_END + 1e-4:
            break
        ratio = ((series[j] - series[i]) / WINDOW) / base
        if ratio > best:
            best = ratio
    return best

def max_compression_years(times, software_contribution_param, time_period_months=12):
    """
    Compression maximale d'une trajectoire SIE : le plus grand nombre d'années
    de progrès baseline réalisées à l'intérieur d'une fenêtre glissante de durée
    < time_period_months. Balayage à deux pointeurs (O(n)).

    Conversion doublements -> années : il y a (4 / software_contribution_param)
    doublements par année baseline, donc années = D * software_contribution / 4.
    """
    doublings_per_year = 4 / software_contribution_param
    max_doublings = 0
    i = 0
    for j in range(len(times)):
        while times[j] - times[i] >= time_period_months:
            i += 1
        if j - i > max_doublings:
            max_doublings = j - i
    return max_doublings / doublings_per_year

def collect_aif():
    d = np.load(DATA_AIF)
    times = d["times"]
    ec = d["effective_compute"]
    out = []
    for row in ec:
        a = max_acceleration(times, row)
        if a is not None and np.isfinite(a):
            out.append(a)
    return np.array(out)

def collect_sie():
    d = np.load(DATA_SIE)
    padded = d["times_months"]
    lengths = d["lengths"]
    sc = float(d["software_contribution"])
    accel = [max_compression_years(row[:n], sc) for row, n in zip(padded, lengths)]
    return np.array([a for a in accel if np.isfinite(a)])

def pct(ratio):
    return _pct(round((ratio - 1) * 100), signe=True)


def draw_box(ax, a, color, x, hw=0.17, cap=0.065):
    p10, p25, p50, p75, p90 = np.clip(
        np.percentile(a, [10, 25, 50, 75, 90]), Y_LO, Y_HI)
    ax.add_patch(Rectangle((x - hw, p25), 2 * hw, p75 - p25, facecolor=color,
                           alpha=1.0, edgecolor=color, linewidth=2.2, zorder=3))
    ax.hlines(p50, x - hw, x + hw, color=C_BG, linewidth=2.6, zorder=5)
    ax.vlines(x, p75, p90, color=color, linewidth=2.0, zorder=4)
    ax.vlines(x, p10, p25, color=color, linewidth=2.0, zorder=4)
    ax.hlines(p90, x - cap, x + cap, color=color, linewidth=2.0, zorder=4)
    ax.hlines(p10, x - cap, x + cap, color=color, linewidth=2.0, zorder=4)

def main():
    fig, ax = plt.subplots(figsize=(10, 10))
    ax.set_yscale("log")

    series = [
        ("Modèle AIF", collect_aif(), C_BOX, 1),
        ("Modèle SIE", collect_sie(), C_BOX, 2),
    ]

    for name, a, color, x in series:
        p50 = np.percentile(a, 50)
        n_le = int((a <= 1.0).sum())
        draw_box(ax, a, color, x)
        ax.text(x, min(p50, Y_HI) * 1.07, pct(p50), ha="center", va="bottom",
                fontsize=_pt(fig, "valeur"), fontweight="bold", color=C_BG,
                zorder=6)
        ax.text(x, 0.62, f"{n_le} / {len(a)} scénarios\nn'accélèrent pas",
                ha="center", va="center", fontsize=_pt(fig, "secondaire"),
                style="italic", color=ENCRE, zorder=6)

    ax.axhline(1.0, color=AXES, linestyle="--", linewidth=1.6, zorder=2)

    pos = [1.5, 2, 3, 5, 10, 20]
    ticks = sorted([1 / r for r in pos] + [1.0] + pos)
    ax.yaxis.set_major_locator(FixedLocator(ticks))
    ax.yaxis.set_minor_locator(FixedLocator([]))
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: pct(v)))
    ax.set_ylim(Y_LO, Y_HI)

    _style_axes(ax, grille="y", categoriel="x")
    ax.set_ylabel("Accélération maximale du progrès des capacités\n"
                  "sur 1 année par rapport au rythme historique",
                  fontsize=_pt(fig, "axe"), fontweight="bold", color=ENCRE,
                  linespacing=1.4)
    ax.set_xlim(0.4, 2.6)
    ax.set_xticks([1, 2])
    ax.set_xticklabels([series[0][0], series[1][0]],
                       fontsize=_pt(fig, "categorie"), fontweight="bold",
                       color=ENCRE)

    _credit(fig)
    fig.savefig(OUT, dpi=150, bbox_inches="tight")
    print(f"Graphique enregistré : {OUT}")

if __name__ == "__main__":
    main()
