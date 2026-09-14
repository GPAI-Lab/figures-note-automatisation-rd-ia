#!/usr/bin/env python3
"""Figure 20 — Répartition de la production mondiale (GATE, croyances conservatrices).

Lit les données de data/, écrit fig20_croyances_conservatrices.png. Méthode et provenance : README.md.
"""

import csv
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
DATA = HERE / "data"

TITRE = "Croyances conservatrices du planificateur (95 % : plafond à 20 %)"
FICHIER = "gate_mc_v6_conservative_beliefs_run.csv"
SORTIE = "fig20_croyances_conservatrices.png"

C_BG = FOND
C_CONSO, C_CAPITAL, C_IA = GRILLE, GRIS, BLEU_BOITE

CATEGORIES = [
    ("Consommation", C_CONSO, ("q_consumption_path",)),
    ("Investissement en capital", C_CAPITAL, ("q_capital_path",)),
    ("Investissement IA", C_IA, ("q_compute_path", "q_hardware_rnd_path",
                                 "q_software_rnd_path")),
]


def charge(fichier):
    """Trajectoire gelée d'un run GATE : années, parts, automatisation."""
    annees, automatisation, parts = [], [], {}
    with (DATA / fichier).open() as f:
        for ligne in csv.DictReader(f):
            annees.append(float(ligne["year"]))
            automatisation.append(float(ligne["automation_pct"]))
            for _, _, colonnes in CATEGORIES:
                for c in colonnes:
                    parts.setdefault(c, []).append(float(ligne[c]))
    return (np.array(annees), np.array(automatisation),
            {c: np.array(v) for c, v in parts.items()})


def trace(fichier, sortie):
    """Trace l'empilement d'une trajectoire et l'enregistre sous `sortie`."""
    annees, automatisation, parts = charge(fichier)

    empile = np.vstack([sum(parts[c] for c in colonnes) * 100.0
                        for _, _, colonnes in CATEGORIES])
    libelles = [nom for nom, _, _ in CATEGORIES]
    couleurs = [c for _, c, _ in CATEGORIES]

    atteint = annees[automatisation >= 100.0]
    an_100 = float(atteint[0]) if atteint.size else None

    print(f"Run GATE v6 (croyances conservatrices) | {annees[0]:.0f}–{annees[-1]:.0f}, "
          f"pas de {_fr(annees[1] - annees[0], 1)} an, {len(annees)} points")
    if an_100 is not None:
        i = int(np.argmax(annees >= an_100))
        print(f"100 % d'automatisation atteint en {_fr(an_100, 1)}")
        for (nom, _, _), serie in zip(CATEGORIES, empile):
            print(f"  {nom:<26} {_pct(serie[i], 1):>8} à cette date, "
                  f"{_pct(serie[0], 1):>8} au départ, "
                  f"{_pct(serie[-1], 1):>8} à l'horizon")
    ia = empile[2]
    print(f"Investissement IA : maximum {_pct(ia.max(), 1)} "
          f"en {_fr(annees[int(np.argmax(ia))], 1)}")

    fig, ax = plt.subplots(figsize=(13, 7), dpi=150)

    ax.stackplot(annees, empile, labels=libelles, colors=couleurs,
                 edgecolor=C_BG, linewidth=0.6, zorder=2)

    if an_100 is not None:
        ax.axvline(an_100, color=C_BG, linestyle=(0, (4, 3)), linewidth=1.6,
                   zorder=4)
        ax.annotate(f"100 % d'automatisation\n{_fr(an_100, 1)}",
                    (an_100, 45), textcoords="offset points", xytext=(12, 0),
                    ha="left", va="center", fontsize=_pt(fig, "annotation"),
                    color=ENCRE, zorder=5)

    _style_axes(ax)
    ax.set_xlim(annees[0], annees[-1])
    ax.set_ylim(0, 100)
    ax.yaxis.set_major_formatter(lambda v, _: _pct(v))
    ax.set_xlabel("Année", fontsize=_pt(fig, "axe"), fontweight="bold",
                  color=ENCRE)
    ax.set_ylabel("Part de la production mondiale", fontsize=_pt(fig, "axe"),
                  fontweight="bold", color=ENCRE)

    poignees, noms = ax.get_legend_handles_labels()
    _style_legend(ax, handles=poignees[::-1], labels=noms[::-1],
                  loc="lower right")

    _credit(fig)
    out = HERE / sortie
    fig.savefig(out, dpi=150, bbox_inches="tight", facecolor=C_BG)
    plt.close(fig)
    print(f"\nGraphique enregistré : {out.name}")


def main():
    print(TITRE)
    trace(FICHIER, SORTIE)


if __name__ == "__main__":
    main()
