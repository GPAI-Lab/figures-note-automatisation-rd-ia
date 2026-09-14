#!/usr/bin/env python3
"""Figure 17 — Capacités en R&D des systèmes d'IA le long des trajectoires.

Lit les données de data/, écrit fig17_trajectoires_capacites_rd.png. Méthode et provenance : README.md.
"""

from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.colors import to_rgb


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
OUT = HERE / "fig17_trajectoires_capacites_rd.png"

X_START, X_END = 2025.0, 2065.0
HUMAIN_LO, HUMAIN_HI = -3.1, 3.1      # étendue des meilleurs chercheurs humains
YLIM_LO = -10.0
ANNEE_REF = 2035.0                    # année où se mesure l'écart à la médiane
A_MIN, A_MAX = 0.12, 0.85

C_BG, C_TRAJ = FOND, BLEU_BOITE
C_HUMAIN, C_SEUIL = GRILLE, ROUGE


def charge():
    """Trajectoires gelées du run Monte Carlo de référence."""
    z = np.load(DATA / "trajectoires_mc_eli.npz")
    bornes = np.concatenate([[0], np.cumsum(z["serie_longueurs"])])
    series = {int(s): (z["serie_annees"][a:b], z["serie_sd"][a:b])
              for s, a, b in zip(z["serie_sids"], bornes[:-1], bornes[1:])}
    return z, series


def select_representatives(sids, ted, dates):
    """20 trajectoires par date AGI-SC : 3 dans [p10, p25], 14 dans [p25, p75],
    3 dans [p75, p90]. L'ordre de `sids` (figé dans le npz) départage les ex æquo."""
    p10, p25, p75, p90 = (np.percentile(dates, q) for q in (10, 25, 75, 90))

    def pick(cibles, lo, hi, used):
        pool = [(s, d) for s, d in zip(sids, ted) if lo <= d <= hi and s not in used]
        out = []
        for cible in cibles:
            if not pool:
                break
            j = min(range(len(pool)), key=lambda i: abs(pool[i][1] - cible))
            out.append(pool[j][0]); used.add(pool[j][0]); pool.pop(j)
        return out

    used = set()
    choisies = (pick(np.linspace(p10, p25, 5)[1:-1], p10, p25, used)
                + pick(np.linspace(p25, p75, 14), p25, p75, used)
                + pick(np.linspace(p75, p90, 5)[1:-1], p75, p90, used))
    return choisies, (p10, p25, p75, p90)


def bande_degradee(ax, y_lo, y_plein, y_hi, couleur):
    """Bande horizontale en dégradé : opacité 0 en `y_lo`, pleine de `y_plein` à `y_hi`."""
    ys = np.linspace(y_lo, y_hi, 512)
    alpha = np.where(ys <= y_plein, (ys - y_lo) / max(y_plein - y_lo, 1e-9), 1.0)
    rgba = np.zeros((ys.size, 1, 4))
    rgba[..., 0:3] = to_rgb(couleur)
    rgba[..., 3] = alpha[:, None]
    ax.imshow(rgba, extent=[X_START, X_END, y_lo, y_hi], aspect="auto",
              origin="lower", zorder=1)


def crochet(ax, x, y_lo, y_hi, largeur=1.0):
    """Crochet « ] » délimitant un intervalle sur l'axe des ordonnées."""
    ax.plot([x, x], [y_lo, y_hi], color=C_TRAJ, lw=1.8, zorder=6)
    for y in (y_lo, y_hi):
        ax.plot([x - largeur, x], [y, y], color=C_TRAJ, lw=1.8, zorder=6)


def main():
    z, series = charge()
    sids = [int(s) for s in z["sids"]]
    ted, targets, dates = z["ted_time"], z["targets"], z["dates"]

    choisies, (p10, p25, p75, p90) = select_representatives(sids, ted, dates)
    if choisies != [int(s) for s in z["serie_sids"]]:
        raise SystemExit(
            "La sélection rejouée ne retombe pas sur les séries livrées : "
            "les données et l'algorithme de choix ne concordent plus.")

    tg10, tg50, tg90, tg98 = np.percentile(targets, [10, 50, 90, 98])
    print(f"Borne AGI-SC : P10 = {_fr(tg10, 2)} | P50 = {_fr(tg50, 2)} | "
          f"P90 = {_fr(tg90, 2)} écarts-types")
    print(f"Date d'atteinte : IC80 [{_fr(p10, 1)} ; {_fr(p90, 1)}] | "
          f"IC50 [{_fr(p25, 1)} ; {_fr(p75, 1)}]")
    n50 = sum(p25 <= float(ted[sids.index(s)]) <= p75 for s in choisies)
    print(f"{len(choisies)} trajectoires tracées, dont {n50} dans l'IC50, "
          f"choisies parmi {len(sids)}")

    fig, ax = plt.subplots(figsize=(13, 7), dpi=150)

    ax.axhspan(HUMAIN_LO, HUMAIN_HI, color=C_HUMAIN, alpha=0.6, zorder=1)
    bande_degradee(ax, tg10, tg90, tg90, C_SEUIL)
    ax.text(X_END - 0.5, 0.0, "Capacités des meilleurs chercheurs humains",
            ha="right", va="center", fontsize=_pt(fig, "annotation"),
            color=ENCRE, style="italic", zorder=5)

    ax.axhline(tg50, color=C_TRAJ, linestyle="--", linewidth=1.4, zorder=5)
    x_crochet = X_END - 0.8
    crochet(ax, x_crochet, tg10, tg90)
    ax.text(x_crochet - 1.4, (tg10 + tg90) / 2, "AGI-SC", ha="right",
            va="center", fontsize=_pt(fig, "annotation"), color=ENCRE,
            style="italic", zorder=7,
            bbox=dict(boxstyle="round,pad=0.45", facecolor=C_BG,
                      edgecolor="none", alpha=0.85))

    med_a, med_sd = z["mediane_annees"], z["mediane_sd"]
    med_ref = float(np.interp(ANNEE_REF, med_a, med_sd))

    def sd_en_ref(a, sd):
        return float(np.interp(ANNEE_REF, a, sd)) if a[0] <= ANNEE_REF <= a[-1] \
            else np.nan

    ecarts = np.array([abs(sd_en_ref(*series[s]) - med_ref) for s in choisies])
    finis = ecarts[np.isfinite(ecarts)]
    echelle = np.percentile(finis, 90) if finis.size else 1.0
    for s, ecart in zip(choisies, ecarts):
        a = (A_MIN if not np.isfinite(ecart)
             else A_MIN + (A_MAX - A_MIN) * (1.0 - min(ecart / echelle, 1.0)))
        ax.plot(*series[s], color=C_TRAJ, lw=0.8, alpha=a, zorder=3)

    ax.plot(med_a, med_sd, color=C_TRAJ, lw=2.4, zorder=6)

    _style_axes(ax, grille="x")
    ax.set_xlim(X_START, X_END)
    ax.set_ylim(YLIM_LO, tg98)
    ax.set_xticks(np.arange(X_START, X_END + 1, 5))
    ax.set_yticks([])
    ax.set_xlabel("Année", fontsize=_pt(fig, "axe"), fontweight="bold",
                  color=ENCRE)
    ax.set_ylabel("Capacités en R&D des systèmes d'IA",
                  fontsize=_pt(fig, "axe"), fontweight="bold", color=ENCRE)

    legende = _style_legend(ax, handles=[
        Line2D([0], [0], color=C_TRAJ, lw=2.4, label="Trajectoire médiane"),
        Line2D([0], [0], color=C_TRAJ, lw=0.8, alpha=0.55,
               label="20 trajectoires représentatives")],
        loc="upper right", framealpha=1.0)
    legende.set_zorder(20)

    _credit(fig)
    fig.savefig(OUT, dpi=150, bbox_inches="tight", facecolor=C_BG)
    plt.close(fig)
    print(f"\nGraphique enregistré : {OUT.name}")


if __name__ == "__main__":
    main()
