#!/usr/bin/env python3
"""Figure 11 — Gel du research taste à mi-2026 : dates AGI-SC, baseline vs gelé.

Lit les données de data/, écrit fig11_taste_freeze_wisker_sdnative_full1000.png. Méthode et provenance : README.md.
"""
import json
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
SENT = 2100.0

C_BOX, C_BG = BLEU_BOITE, FOND


def draw_hbox(ax, a, y, color, hw=0.30, cap=0.13):
    p10, p25, p50, p75, p90 = np.percentile(a, [10, 25, 50, 75, 90])
    ax.add_patch(Rectangle((p25, y - hw), p75 - p25, 2 * hw, facecolor=color,
                           alpha=1.0, edgecolor=color, linewidth=2.2, zorder=3))
    ax.vlines(p50, y - hw, y + hw, color=C_BG, linewidth=2.6, zorder=5)
    ax.hlines(y, p75, p90, color=color, linewidth=2.0, zorder=4)
    ax.hlines(y, p10, p25, color=color, linewidth=2.0, zorder=4)
    ax.vlines([p10, p90], y - cap, y + cap, color=color, linewidth=2.0, zorder=4)
    return p50


def clip(x):
    if x is None or x >= SENT:
        return SENT
    return x


def main():
    rows = json.load(open(DATA / "taste_freeze_results_sdnative_mc_eli.json"))

    # BASELINE : 2100+ (jamais franchi ou après 2100) écrasé sur SENT.
    t_base = np.array([clip(r.get("t_ted_base")) for r in rows])
    # GELÉ : t_frozen si dispo, sinon (baseline jamais franchie -> pas de gel calculé) SENT.
    t_cf = np.array([clip(r["t_frozen"]) if r.get("t_frozen") is not None else SENT
                     for r in rows])

    fig, ax = plt.subplots(figsize=(13, 5), dpi=150)
    fig.subplots_adjust(left=0.245, right=0.985, top=0.95, bottom=0.26)
    p50b = draw_hbox(ax, t_base, 1, C_BOX)
    p50f = draw_hbox(ax, t_cf, 0, C_BOX)
    for v, y in [(p50b, 1), (p50f, 0)]:
        ax.text(min(v, 2099), y + 0.36,
                _mm_yyyy(v) if v < SENT else "2100+", ha="center", va="bottom",
                fontsize=_pt(fig, "valeur"), fontweight="bold", color=ENCRE,
                zorder=6)
    _style_axes(ax, grille="x", categoriel="y")
    ax.set_yticks([1, 0])
    ax.set_yticklabels(["Trajectoires AIF\n(d'origine)",
                        "Capacités en R&D\ndes systèmes d'IA figées\nà leur niveau de mi-2026"],
                       fontsize=_pt(fig, "categorie"), fontweight="bold",
                       color=ENCRE)
    ax.set_ylim(-0.7, 1.7)
    ax.set_xlim(2026, 2104)
    ax.set_xticks([2026, 2036, 2046, 2056, 2066, 2076, 2086, 2100])
    ax.set_xticklabels(["2026", "2036", "2046", "2056", "2066", "2076",
                        "2086", "2100+"])
    ax.set_xlabel("Date de franchissement de la borne AGI-SC",
                  fontsize=_pt(fig, "axe"), fontweight="bold", color=ENCRE)
    ax.spines["left"].set_visible(False)
    out = HERE / "fig11_taste_freeze_wisker_sdnative_full1000.png"
    _credit(fig)
    fig.savefig(out, dpi=150, facecolor=C_BG)
    plt.close(fig)
    print(f"Figure : {out.name}")


if __name__ == "__main__":
    main()
