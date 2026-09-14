#!/usr/bin/env python3
"""Figure 8 — Part des trajectoires atteignant la borne AGI-SC avant 2030.

Lit les données de data/, écrit fig08_part_avant_2030_sar.png. Méthode et provenance : README.md.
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

SEUIL = 2030.0
OUT = HERE / "fig08_part_avant_2030_sar.png"

HORIZON = 2076.0
GATE_T0 = 2026.0

C_BG, C_BOX = FOND, BLEU_BOITE


def gate_dates():
    vals = []
    with (DATA / "gate_mc_summary_v6.csv").open() as f:
        for row in csv.DictReader(f):
            x = (row["year_100pct_automation"] or "").strip()
            vals.append(GATE_T0 + float(x) if x else np.nan)
    v = np.asarray(vals, float)
    return np.minimum(np.where(np.isfinite(v), v, HORIZON), HORIZON)


def aif_dates():
    ted = np.load(DATA / "aif_mceli_milestones.npz")["ted_time"]
    return np.minimum(np.where(np.isfinite(ted), ted, HORIZON), HORIZON)


def sie_dates():
    z = np.load(DATA / "sie_davidson_sar.npz")
    mat, lengths, sc, t0, target = (z["times_months"], z["lengths"], z["sc"],
                                    z["t0"], z["target"])
    dates = np.full(len(lengths), HORIZON)
    for i in range(len(lengths)):
        k = int(lengths[i])
        ey = mat[i, :k] / 12.0
        by = np.arange(k) * sc[i] / 4.0
        if target[i] > by[-1]:
            continue
        d = t0[i] + float(np.interp(target[i], by, ey))
        if d < HORIZON:
            dates[i] = d
    return dates


def render_part(series, out):
    """Une seule grandeur, trois entités -> une seule couleur."""
    noms = [nom.replace("\n", " ") for nom, _ in series]
    parts = [100.0 * float((d < SEUIL).mean()) for _, d in series]
    effectifs = [(int((d < SEUIL).sum()), len(d)) for _, d in series]

    fig, ax = plt.subplots(figsize=(9, 6.4), dpi=150)

    for x, (p, (k, n)) in enumerate(zip(parts, effectifs)):
        ax.add_patch(Rectangle((x - 0.32, 0), 0.64, p, facecolor=C_BOX,
                               edgecolor=C_BOX, linewidth=0, zorder=3))
        ax.annotate(f"{k} / {n}", (x, p), textcoords="offset points",
                    xytext=(0, 6), ha="center", va="bottom",
                    fontsize=_pt(fig, "secondaire"), color=GRIS_CLAIR, zorder=4)
        ax.annotate(_pct(p, 1), (x, p), textcoords="offset points",
                    xytext=(0, 24), ha="center", va="bottom",
                    fontsize=_pt(fig, "valeur"), fontweight="bold",
                    color=ENCRE, zorder=4)

    _style_axes(ax, grille="y", categoriel="x")
    ax.set_xlim(-0.7, len(series) - 0.3)
    ax.set_xticks(range(len(series)))
    ax.set_xticklabels(noms, fontsize=_pt(fig, "categorie"), fontweight="bold",
                       color=ENCRE)
    ax.set_ylim(0, max(parts) * 1.28)
    ax.yaxis.set_major_formatter(lambda v, _: _pct(v))
    ax.set_ylabel(f"Part des trajectoires atteignant\nla borne AGI-SC avant {SEUIL:.0f}",
                  fontsize=_pt(fig, "axe"), fontweight="bold", color=ENCRE,
                  linespacing=1.4)

    _credit(fig)
    fig.savefig(out, dpi=150, bbox_inches="tight", facecolor=C_BG)
    plt.close(fig)
    print(f"\n[{out.name}]  seuil {SEUIL:.0f}")
    for nom, p, (k, n) in zip(noms, parts, effectifs):
        print(f"  {nom:<34}{_pct(p, 1):>9}   ({k} / {n})")
    print(f"Graphique enregistré : {out.name}")


def main():
    render_part([("Modèle GATE", gate_dates()),
                 ("Modèle AIF", aif_dates()),
                 ("Modèle SIE modifié", sie_dates())], OUT)


if __name__ == "__main__":
    main()
