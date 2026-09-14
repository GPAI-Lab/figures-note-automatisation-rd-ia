#!/usr/bin/env python3
"""Figure 7 — Date d'atteinte de la borne AGI-SC : modèles GATE, AIF et SIE.

Lit les données de data/, écrit fig07_gate_aif_sie_sar.png. Méthode et provenance : README.md.
"""

import csv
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
OUT = HERE / "fig07_gate_aif_sie_sar.png"

HORIZON = 2076.0        # 50 ans après le t0 des runs
GATE_T0 = 2026.0        # origine du temps du run GATE

C_BG, C_BOX = FOND, BLEU_BOITE


def gate_dates():
    """Dates GATE, non-atteintes écrasées sur l'horizon."""
    vals = []
    with (DATA / "gate_mc_summary_v6.csv").open() as f:
        for row in csv.DictReader(f):
            x = (row["year_100pct_automation"] or "").strip()
            vals.append(GATE_T0 + float(x) if x else np.nan)
    v = np.asarray(vals, float)
    n_never = int((~np.isfinite(v)).sum())
    n_late = int((np.isfinite(v) & (v >= HORIZON)).sum())
    return np.minimum(np.where(np.isfinite(v), v, HORIZON), HORIZON), len(v), n_never + n_late


def aif_dates():
    """Dates du jalon TED-AI, non-atteintes écrasées sur l'horizon."""
    ted = np.load(DATA / "aif_mceli_milestones.npz")["ted_time"]
    n_never = int((~np.isfinite(ted)).sum())
    n_late = int((np.isfinite(ted) & (ted >= HORIZON)).sum())
    d = np.minimum(np.where(np.isfinite(ted), ted, HORIZON), HORIZON)
    return d, len(ted), n_never + n_late


def sie_dates():
    """Dates SIE reconstituées depuis les trajectoires de doublements."""
    z = np.load(DATA / "sie_davidson_sar.npz")
    mat, lengths, sc, t0, target = (z["times_months"], z["lengths"], z["sc"],
                                    z["t0"], z["target"])
    n = len(lengths)
    dates = np.full(n, HORIZON)
    n_cens = n_late = 0
    for i in range(n):
        k = int(lengths[i])
        ey = mat[i, :k] / 12.0                  # mois -> années calendaires
        by = np.arange(k) * sc[i] / 4.0         # doublements -> années baseline
        if target[i] > by[-1]:
            n_cens += 1                         # gap non franchi en 600 mois
            continue
        d = t0[i] + float(np.interp(target[i], by, ey))
        if d >= HORIZON:
            n_late += 1                         # franchi, mais après l'horizon
            continue
        dates[i] = d
    return dates, n, n_cens + n_late


def draw_hbox(ax, pcts, y, color, hh=0.30, cap=0.13):
    p10, p25, p50, p75, p90 = pcts
    ax.add_patch(Rectangle((p25, y - hh), p75 - p25, 2 * hh, facecolor=color,
                           edgecolor=color, linewidth=2.2, zorder=3))
    ax.vlines(p50, y - hh, y + hh, color=C_BG, linewidth=2.6, zorder=5)
    ax.hlines(y, p75, p90, color=color, linewidth=2.0, zorder=4)
    ax.hlines(y, p10, p25, color=color, linewidth=2.0, zorder=4)
    ax.vlines(p90, y - cap, y + cap, color=color, linewidth=2.0, zorder=4)
    ax.vlines(p10, y - cap, y + cap, color=color, linewidth=2.0, zorder=4)


def render(series, out):
    n_box = len(series)
    fig, ax = plt.subplots(figsize=(13, 1.87 * n_box + 0.3), dpi=150)
    fig.subplots_adjust(left=0.14, right=0.995, top=0.97, bottom=0.17)

    ys = list(range(n_box - 1, -1, -1))
    print(f"\n{'série':<34}{'médiane':>10}{'IC50':>18}{'p10-p90':>18}")
    for (name, pcts, cens_txt), y in zip(series, ys):
        p10, p25, p50, p75, p90 = pcts
        draw_hbox(ax, pcts, y, C_BOX)
        ax.text(min(p50, HORIZON - 0.5), y + 0.34,
                _mm_yyyy(p50) if p50 < HORIZON else "2076+",
                ha="center", va="bottom", fontsize=_pt(fig, "valeur"),
                fontweight="bold", color=ENCRE, zorder=6)
        ax.text(HORIZON + 1.4, y, cens_txt, ha="left", va="center",
                fontsize=_pt(fig, "secondaire"), fontweight="bold",
                color=ENCRE, zorder=6)
        print(f"{name.replace(chr(10), ' '):<34}{p50:>10.1f}"
              f"{f'{p25:.1f}-{p75:.1f}':>18}{f'{p10:.1f}-{p90:.1f}':>18}")

    _style_axes(ax, grille="x", categoriel="y")
    ax.set_yticks(ys)
    ax.set_yticklabels([s[0] for s in series], fontsize=_pt(fig, "categorie"),
                       fontweight="bold", color=ENCRE)
    ax.set_ylim(-0.7, n_box - 1 + 0.7)
    ax.set_xlim(2026, HORIZON + 16)
    ticks = list(np.arange(2026, 2076, 10)) + [HORIZON]
    ax.set_xticks(ticks)
    ax.set_xticklabels([f"{int(v)}" for v in ticks[:-1]] + ["2076+"])
    ax.axvline(HORIZON, color=AXES, linestyle=":", linewidth=1.4, zorder=1)
    ax.text(HORIZON + 1.4, n_box - 1 + 0.62, "non atteint avant 2076",
            ha="left", va="center", fontsize=_pt(fig, "secondaire"),
            fontweight="bold", color=ENCRE, zorder=6)
    ax.set_xlabel("Date d'atteinte de la borne AGI-SC",
                  fontsize=_pt(fig, "axe"), fontweight="bold", color=ENCRE)
    ax.spines["left"].set_visible(False)
    _credit(fig)
    fig.savefig(out, dpi=150, facecolor=C_BG)
    plt.close(fig)
    print(f"Graphique enregistré : {out.name}")


def main():
    gate_d, n_gate, gate_cens = gate_dates()
    aif_d, n_aif, aif_cens = aif_dates()
    sie_d, n_sie, sie_cens = sie_dates()

    print(f"non atteint avant {HORIZON:.0f} :")
    print(f"  GATE {gate_cens} / {n_gate}")
    print(f"  AIF  {aif_cens} / {n_aif}")
    print(f"  SIE  {sie_cens} / {n_sie}")

    pct = lambda a: tuple(np.percentile(a, [10, 25, 50, 75, 90]))
    render([("Modèle GATE", pct(gate_d), _pct(100 * gate_cens / n_gate, 1)),
            ("Modèle AIF", pct(aif_d), _pct(100 * aif_cens / n_aif, 1)),
            ("Modèle SIE\nmodifié", pct(sie_d), _pct(100 * sie_cens / n_sie, 1))],
           OUT)


if __name__ == "__main__":
    main()
