#!/usr/bin/env python3
"""Figure 10 — Research taste de l'IA : terciles de progression et seuil AGI-SC.

Lit les données de data/, écrit fig10_taste_absolute.png. Méthode et provenance : README.md.
"""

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
DATA = HERE / "data" / "taste_mceli.npz"
OUT_PATH = HERE / "fig10_taste_absolute.png"

C_BG    = FOND
C_HIGH  = BLEU_BOITE
C_MID   = BLEU_MOYEN
C_LOW   = GRIS_CLAIR
C_THR   = ROUGE
C_BAND  = ROUGE_PALE
C_REF   = GRIS         # repères humains

d = np.load(DATA)
times = d["times"]
taste = d["ai_research_taste"]          # (1000, 1831)
slope = d["ai_research_taste_slope"]
top_taste = d["top_researcher_taste"]   # taste du meilleur chercheur (3,09 σ), même unité que `taste`
t_ted = d["t_ted_ai"]

p33, p66 = np.quantile(slope, [1 / 3, 2 / 3])
grp_low = slope < p33
grp_mid = (slope >= p33) & (slope < p66)
grp_high = slope >= p66

def median_curve(mask):
    med = np.median(taste[mask], axis=0).astype(float)
    med[med <= 0] = np.nan
    return times, med

yrs_l, med_l = median_curve(grp_low)
yrs_m, med_m = median_curve(grp_mid)
yrs_h, med_h = median_curve(grp_high)

# Repères humains. L'unité de `taste` est fixée par le modèle : chercheur MOYEN = 1.
# Le meilleur chercheur (3,09 σ) vaut, par trajectoire, `median_to_top_taste_multiplier`
# fois le chercheur médian, lequel est sous la moyenne : on trace la médiane, sur
# les 1000 tirages, de son niveau exprimé dans cette unité.
best_human = float(np.median(top_taste))

# Bande "Seuil AGI-SC" : taste absolu au croisement du jalon TED-AI
taste_at_ted = []
for row, ty in zip(taste, t_ted):
    if np.isfinite(ty) and times[0] < ty < times[-1]:
        taste_at_ted.append(np.interp(ty, times, row))
taste_at_ted = np.array(taste_at_ted)
agi_p25, agi_p50, agi_p75 = np.percentile(taste_at_ted, [25, 50, 75])

fig, ax = plt.subplots(figsize=(13, 7))
ax.set_yscale("log")

ax.plot(yrs_l, med_l, color=C_LOW,  linewidth=2.8, zorder=3, label="Progression lente")
ax.plot(yrs_m, med_m, color=C_MID,  linewidth=2.8, zorder=3, label="Progression modérée")
ax.plot(yrs_h, med_h, color=C_HIGH, linewidth=2.8, zorder=3, label="Progression rapide")


ax.axhspan(agi_p25, agi_p75, color=C_BAND, zorder=1)
ax.axhline(agi_p50, color=C_THR, linestyle="-", linewidth=1.6, alpha=0.85, zorder=4)
ax.text(2069.5, agi_p50 * 1.15, "Seuil AGI-SC",
        ha="right", va="bottom", fontsize=_pt(fig, "annotation"), color=C_THR,
        fontweight="bold", style="italic")

ax.axhline(1.0, color=C_REF, linestyle="-", linewidth=1.2, alpha=0.85, zorder=4)
ax.text(2069.5, 1.0 * 1.08, "Chercheur moyen",
        ha="right", va="bottom", fontsize=_pt(fig, "annotation"), color=C_REF,
        fontweight="bold", style="italic")
ax.axhline(best_human, color=C_REF, linestyle="-", linewidth=1.2, alpha=0.85, zorder=4)
ax.text(2069.5, best_human * 1.08, "Meilleur chercheur humain",
        ha="right", va="bottom", fontsize=_pt(fig, "annotation"), color=C_REF,
        fontweight="bold", style="italic")

_style_axes(ax)
ax.set_xlabel("Année", fontsize=_pt(fig, "axe"), fontweight="bold", color=ENCRE)
ax.set_ylabel("Capacité des meilleurs systèmes d'IA\nsur les tâches de R&D\n"
              "par rapport aux chercheurs",
              fontsize=_pt(fig, "axe"), fontweight="bold", color=ENCRE,
              labelpad=10)

ax.set_xlim(2026, 2070)
ax.set_ylim(0.006, 1e5)
ax.set_xticks([2026, 2030, 2035, 2040, 2045, 2050, 2055, 2060, 2065, 2070])

yticks = [0.01, 0.1, 1, 10, 100, 1000, 10000, 100000]
def _ylab(t):
    if t < 1:
        return ("×%g" % t).replace(".", ",")
    return ("×%s" % f"{int(t):,}").replace(",", " ")
ax.set_yticks(yticks)
ax.set_yticklabels([_ylab(t) for t in yticks])
ax.minorticks_off()

_h, _l = ax.get_legend_handles_labels()
_style_legend(ax, _h[::-1], _l[::-1], loc="upper right")

plt.tight_layout()
_credit(plt.gcf())
plt.savefig(OUT_PATH, dpi=150, bbox_inches="tight", facecolor=C_BG)
plt.close(fig)
print(f"Graphique enregistré : {OUT_PATH}")
