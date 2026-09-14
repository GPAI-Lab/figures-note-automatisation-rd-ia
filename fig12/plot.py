#!/usr/bin/env python3
"""Figure 12 — Automatisation de l'économie : GATE standard vs R&D en IA automatisée.

Lit les données de data/, écrit fig12_gate_rsi.png. Méthode et provenance : README.md.
"""

import csv
import json
import os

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


HERE = os.path.dirname(os.path.abspath(__file__))

NAVY, PALE_BG = ENCRE, FOND
BLUE, RED = BLEU_SOMBRE, ROUGE

with open(os.path.join(HERE, "data", "metadata.json")) as f:
    META = json.load(f)

years, frac_std, frac_rsi = [], [], []
with open(os.path.join(HERE, "data", "trajectories.csv")) as f:
    for row in csv.DictReader(f):
        years.append(float(row["year"]))
        frac_std.append(float(row["automation_pct_standard"]))
        frac_rsi.append(float(row["automation_pct_rsi"]))
years = np.array(years)
frac_std = np.array(frac_std)
frac_rsi = np.array(frac_rsi)

YEAR_ZERO = META["year_zero"]
INITIAL_FRAC_PCT = META["initial_automation_pct"]
yA = META["year_100pct_standard"]
yB = META["year_100pct_rsi"]
x_trig = META["rsi_trigger"]["year"]
trig_pct = META["rsi_trigger"]["automation_pct"]


def norm_pct(frac_pct):
    return (frac_pct - INITIAL_FRAC_PCT) / (100.0 - INITIAL_FRAC_PCT) * 100.0


fig, ax = plt.subplots(1, 1, figsize=(13, 7))
_style_axes(ax)
ax.set_xlim(YEAR_ZERO, 2048)
ax.set_xticks(np.arange(YEAR_ZERO, 2049, 2))

ax.plot(years, norm_pct(frac_std), color=BLUE, lw=2.6,
        label="Trajectoire du modèle GATE")
ax.plot(years, norm_pct(frac_rsi), color=RED, lw=2.6,
        label="Trajectoire modifiée pour simuler\nune automatisation de la R&D en IA")

for y, c in ((yA, BLUE), (yB, RED)):
    ax.axvline(y, color=c, lw=1.5, ls=":", alpha=0.85, zorder=1)

y_trig = norm_pct(trig_pct)
ax.scatter([x_trig], [y_trig], s=220, color=RED,
           edgecolor=PALE_BG, linewidth=2.5, zorder=6)
ax.annotate(
    "Début d'automatisation\nde la R&D",
    xy=(x_trig, y_trig), xytext=((yB + yA) / 2, y_trig),
    fontsize=_pt(fig, "annotation"), color=NAVY, fontweight="bold",
    ha="center", va="center",
    arrowprops=dict(arrowstyle="->", color=NAVY, lw=1.6),
    bbox=dict(boxstyle="round,pad=0.35", facecolor=PALE_BG,
              edgecolor="none", alpha=0.85),
    zorder=7,
)

delta_years = abs(yA - yB)
arrow_y = 58
y_min, y_max = sorted((yA, yB))
ax.annotate("", xy=(y_max, arrow_y), xytext=(y_min, arrow_y),
            arrowprops=dict(arrowstyle="<->", color=NAVY, lw=2.2))
ax.text((y_min + y_max) / 2, arrow_y + 5,
        f"−{_fr(delta_years)} années",
        ha="center", va="bottom", fontsize=_pt(fig, "annotation"), color=NAVY,
        fontweight="bold", style="italic")

for y, c, dx in ((yA, BLUE, 3.0), (yB, RED, -3.0)):
    ax.scatter([y], [100.0], s=220, color=c,
               edgecolor=PALE_BG, linewidth=2.5, zorder=6)
    ax.annotate(f"Seuil AGI-SC\n{_mm_yyyy(y)}",
                xy=(y, 100.0), xytext=(y + dx, 88),
                fontsize=_pt(fig, "annotation"), color=NAVY, fontweight="bold",
                ha="center", va="top",
                arrowprops=dict(arrowstyle="->", color=NAVY, lw=1.6),
                zorder=7)

ax.set_xlabel("Année", fontsize=_pt(fig, "axe"), fontweight="bold", color=NAVY)
ax.set_ylabel("% d'automatisation de toutes les tâches\nà valeur économique (normalisé)",
              fontsize=_pt(fig, "axe"), fontweight="bold", color=NAVY)
ax.set_ylim(0, 102)
ax.yaxis.set_major_formatter(lambda v, _: _pct(v))
_style_legend(ax, loc="lower right")

plt.tight_layout()
out = os.path.join(HERE, "fig12_gate_rsi.png")
_credit(plt.gcf())
plt.savefig(out, dpi=150, bbox_inches="tight", facecolor=PALE_BG)
print(f"Graphique enregistré : {out}")
