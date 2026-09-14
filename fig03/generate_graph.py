#!/usr/bin/env python3
"""Figure 3 — Radars de capacités posés sur une trajectoire de R&D en IA.

Lit les données de data/, écrit fig03_radars_trajectoire.png. Méthode et provenance : README.md.
"""
import json
import os

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.legend_handler import HandlerPatch
from matplotlib.lines import Line2D
from matplotlib.offsetbox import AnnotationBbox, HPacker, TextArea, VPacker
from matplotlib.patches import ConnectionPatch, FancyArrow
from matplotlib.transforms import Bbox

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

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
OUT_NAME = "fig03_radars_trajectoire.png"

CURVE_COLOR = BLEU_MOYEN
FILL_COLOR  = GRILLE
EDGE_COLOR  = BLEU_TRAIT
RING_COLOR  = BLEU_TRAIT
RD_COLOR    = ROUGE
PROG_COLOR  = BLEU_MOYEN
AXIS_COLOR  = ENCRE
INK         = ENCRE
GREY        = GRIS
DBLUE       = BLEU_TRAIT
BG          = FOND

# ── 1. Données de la trajectoire ─────────────────────────────────────────────

def load_trajectory():
    """Trajectoire médiane figée du run mc_eli (data/mc_eli_median_trajectory.json)."""
    with open(os.path.join(DATA_DIR, "mc_eli_median_trajectory.json")) as f:
        return json.load(f)

data   = load_trajectory()
params = data["parameters"]

_years = np.array(data["time_series"]["year"], dtype=float)
_ec    = np.array(data["time_series"]["effective_compute_ooms"], dtype=float)
_keep  = (_years >= 2020) & (_years <= 2050)

# Capacités en R&D en IA, en écarts-types, recalées sur l'ancre « AC ».
years = _years[_keep]
taste = (params["ai_research_taste_at_coding_automation_anchor_sd"]
         + data["summary"]["ai_research_taste_slope_per_effective_oom"]
         * (_ec[_keep] - data["milestones"]["AC"]["effective_compute_ooms"]))

def taste_at(t):
    return float(np.interp(t, years, taste))

T_PRESENT = 2026.45   # mi-2026
MILESTONE_TIME = {
    "Présent": T_PRESENT,
    "AC":      data["milestones"]["AC"]["time"],
    "SAR":     data["milestones"]["SAR-level-experiment-selection-skill"]["time"],
    "AGI SC":  data["milestones"]["TED-AI"]["time"],
}

# ── 2. Données des quatre radars ─────────────────────────────────────────────

N_AXES = 10
ANGLES_RAD = np.linspace(0, 2 * np.pi, N_AXES, endpoint=False)
LEVEL_RADII = [3, 5, 7]
LEVEL_LW = 2.6
R_MAX = 8.0

# Valeurs illustratives, tirage figé. L'ordre des appels au générateur est
# significatif : deux tirages sont consommés sans être utilisés.

_rng = np.random.default_rng(42)
_low = np.concatenate([[2.2], _rng.uniform(1.0, 3.0, size=7), [1.5]])
_rng.uniform(5.0, 6.0, size=9)    # consommé
_rng.uniform(7.1, 7.7, size=10)   # consommé

# Index 0 = R&D en IA (nord), 1 = programmation (NNE), puis les huit autres
# domaines (fond `_low` commun, relevé de 1 dès SAR, remplacé au stade AGI-SC).

chart_present = np.concatenate([[_low[0] + 1.0], [5.0], _low[1:]])
chart_ac      = np.concatenate([[_low[0] + 2.0], [7.5], _low[1:]])
chart_sar     = np.concatenate([[7.4], [8.4], _low[1:] + 1.0])
chart_agi     = np.concatenate([[11.0], [11.0],
                                7.0 + _rng.uniform(0.1, 1.2, size=N_AXES - 2)])

MILESTONES = [
    dict(tag="Présent", chart=chart_present),
    dict(tag="AC",      chart=chart_ac),
    dict(tag="SAR",     chart=chart_sar),
    dict(tag="AGI SC",  chart=chart_agi),
]

def draw_radar(axp, vals, superhuman=False):
    """Dessine un radar polaire ; `superhuman` ajoute des flèches sur les huit autres axes."""
    axp.set_facecolor(BG)
    axp.patch.set_alpha(1.0)
    axp.set_zorder(5)
    axp.set_theta_zero_location("N")
    axp.set_theta_direction(-1)
    axp.set_yticks([]); axp.set_xticks([])
    axp.set_ylim(0, R_MAX)
    axp.yaxis.grid(False)
    axp.spines["polar"].set_visible(False)

    ring_theta = np.linspace(0, 2 * np.pi, 200)
    for i, r in enumerate(LEVEL_RADII):
        lw = LEVEL_LW * 2 if i == len(LEVEL_RADII) - 1 else LEVEL_LW
        axp.plot(ring_theta, np.full_like(ring_theta, r), color=RING_COLOR,
                 linewidth=lw, zorder=3, solid_capstyle="round")

    closed_angles = np.concatenate([ANGLES_RAD, [ANGLES_RAD[0]]])
    closed_vals = np.concatenate([vals, [vals[0]]])
    for poly in axp.fill(closed_angles, closed_vals, color=FILL_COLOR,
                         linewidth=0, zorder=2):
        poly.set_clip_on(False)
    line, = axp.plot(closed_angles, closed_vals, color=EDGE_COLOR,
                     linewidth=2, zorder=4)
    line.set_clip_on(False)

    r_outer = LEVEL_RADII[-1]
    for ang in ANGLES_RAD:
        axp.plot([ang, ang], [0, r_outer], color=AXIS_COLOR, linewidth=1.1,
                 zorder=3)
    if superhuman:
        for i in range(2, N_AXES):
            axp.annotate("", xy=(ANGLES_RAD[i], vals[i]), xytext=(ANGLES_RAD[i], 0),
                         arrowprops=dict(arrowstyle="-|>", color=AXIS_COLOR,
                                         linewidth=3.0, mutation_scale=18,
                                         shrinkA=0, shrinkB=0),
                         zorder=9, annotation_clip=False)
    for i, color in ((0, RD_COLOR), (1, PROG_COLOR)):
        axp.annotate("", xy=(ANGLES_RAD[i], vals[i]), xytext=(ANGLES_RAD[i], 0),
                     arrowprops=dict(arrowstyle="-|>", color=color,
                                     linewidth=3.0, mutation_scale=22,
                                     shrinkA=0, shrinkB=0),
                     zorder=10, annotation_clip=False)

# ── 3. Mise en page ──────────────────────────────────────────────────────────

RADAR_W, RADAR_H = 0.16, 0.233
LEADER = {                       # tag : (cap en degrés, longueur)
    "Présent": (178.8, 0.1504),
    "AC":      (144.5, 0.1810),
    "SAR":     (120.0, 0.3200),
    "AGI SC":  (86.0,  0.2900),
}

CAPTION_X_YEAR = {"SAR": 2043, "AGI SC": 2044}
CAPTION_DX = {"Présent": -0.04, "AC": 0.018}

# Légendes : liste de lignes, chaque ligne = segments (texte, couleur[, graisse]) ;
# sans graisse explicite, tout sauf GREY est en gras. 1re ligne = titre.

CAPTION_LINES = {
    "Présent": [
        [("Les systèmes d'IA sont", GREY)],
        [("spécialisés ", GREY), ("en programmation", PROG_COLOR)],
    ],
    "AC": [
        [("Automatisation de la programmation", INK)],
        [("Le niveau ", GREY), ("en programmation", PROG_COLOR)],
        [("est supérieur aux", GREY)],
        [("meilleurs experts humains", DBLUE)],
    ],
    "SAR": [
        [("Automatisation de la R&D en IA", INK)],
        [("Les capacités en ", GREY), ("R&D en IA", RD_COLOR)],
        [("atteignent le niveau des", GREY)],
        [("meilleurs experts", DBLUE), (" humains", GREY)],
    ],
    "AGI SC": [
        [("AGI SC", INK)],
        [("Les capacités des", GREY)],
        [("systèmes d'IA", GREY)],
        [("atteignent le niveau", GREY)],
        [("des ", GREY), ("meilleurs experts", DBLUE)],
        [("dans ", GREY), ("tous les", GREY, "bold")],
        [("domaines cognitifs", GREY, "bold")],
    ],
}

CAPTION_ARTISTS = []

def colored_caption(x, y, lines, fontsize=None, halign="center", valign="top"):
    """Paragraphe multi-lignes multicolore, ancré en coordonnées DONNÉES — pas en
    fraction de figure, que savefig(bbox_inches) laisserait en place au recadrage."""
    fontsize = _pt(fig, "secondaire") if fontsize is None else fontsize
    line_boxes = []
    for segs in lines:
        areas = []
        for seg in segs:
            text, color = seg[0], seg[1]
            weight = seg[2] if len(seg) > 2 else ("bold" if color != GREY else "normal")
            areas.append(TextArea(text, textprops=dict(
                color=color, fontsize=fontsize, fontweight=weight)))
        line_boxes.append(HPacker(children=areas, align="baseline", pad=0, sep=0))
    box = VPacker(children=line_boxes,
                  align="center" if halign == "center" else "left",
                  pad=0, sep=3)
    ab = AnnotationBbox(
        box, (x, y), xycoords=ax.transData,
        box_alignment=(0.5 if halign == "center" else 0.0,
                       1.0 if valign == "top" else 0.5),
        frameon=False, pad=0)
    ab.set_zorder(6)
    fig.add_artist(ab)
    CAPTION_ARTISTS.append(ab)
    return ab

# ── 4. Construction de la figure ─────────────────────────────────────────────

fig = plt.figure(figsize=(16, 11))
ax = fig.add_axes([0.06, 0.07, 0.92, 0.90])

ax.plot(years, taste, color=CURVE_COLOR, linewidth=4.4, zorder=4)
_style_axes(ax, grille="x")
ax.set_xlabel("Année", fontsize=_pt(fig, "axe"), fontweight="bold", color=INK,
              labelpad=8)
ax.set_ylabel("Capacités en R&D IA", fontsize=_pt(fig, "axe"),
              fontweight="bold", color=INK, labelpad=8)
ax.set_xlim(2020, 2050)
ax.set_xticks(range(2020, 2051, 2))
ax.set_ylim(-35, max(float(np.nanmax(taste)), 3.0) + 2.0)
ax.set_yticks([])

fig.canvas.draw()
_p0 = ax.transData.transform((2039.0, taste_at(2039.0)))
_p1 = ax.transData.transform((2041.0, taste_at(2041.0)))
ax.text(2040.0, taste_at(2040.0), "exemple de trajectoire",
        rotation=np.degrees(np.arctan2(_p1[1] - _p0[1], _p1[0] - _p0[0])),
        rotation_mode="anchor", ha="center", va="bottom",
        fontsize=_pt(fig, "annotation"), fontweight="bold", color=CURVE_COLOR,
        zorder=6)

# ── Étape 1 : poser les quatre radars ───────────────────────────────────────
inv = fig.transFigure.inverted()
placed = []
for ms in MILESTONES:
    t = MILESTONE_TIME[ms["tag"]]
    yv = taste_at(t)
    pfx, pfy = inv.transform(ax.transData.transform((t, yv)))
    cap, length = LEADER[ms["tag"]]
    cx = pfx + length * np.sin(np.radians(cap))
    cy = pfy + length * np.cos(np.radians(cap))
    axp = fig.add_axes([cx - RADAR_W / 2, cy - RADAR_H / 2, RADAR_W, RADAR_H],
                       projection="polar")
    draw_radar(axp, ms["chart"], superhuman=ms["tag"] == "AGI SC")
    placed.append((ms["tag"], t, yv, axp, cx, cy))

fig.canvas.draw()

# ── Étape 2 : points, traits de rappel, dates et légendes ───────────────────
for tag, t, yv, axp, cx, cy in placed:
    ax.scatter([t], [yv], color=INK, edgecolor=BG, linewidth=1.6,
               s=130, zorder=8)

    center_disp = fig.transFigure.transform((cx, cy))
    point_disp = ax.transData.transform((t, yv))
    phi = np.arctan2(point_disp[1] - center_disp[1], point_disp[0] - center_disp[0])
    bx, by = inv.transform(axp.transData.transform((np.pi / 2 - phi, R_MAX)))
    ax.add_artist(ConnectionPatch(
        xyA=(t, yv), coordsA=ax.transData,
        xyB=(bx, by), coordsB=fig.transFigure,
        color=GRIS, linewidth=1.8, alpha=0.9, zorder=2))

    ax.annotate(_mm_yyyy(t), xy=(t, yv), xytext=(-10, 3),
                textcoords="offset points", ha="right", va="center",
                fontsize=_pt(fig, "secondaire"), fontweight="bold", color=INK,
                zorder=9)

    if tag in CAPTION_X_YEAR:
        _, y_data = ax.transData.inverted().transform(
            fig.transFigure.transform((cx, cy)))
        colored_caption(CAPTION_X_YEAR[tag], y_data, CAPTION_LINES[tag],
                        halign="left", valign="center")
    else:
        x_data, y_data = ax.transData.inverted().transform(
            fig.transFigure.transform((cx + CAPTION_DX[tag],
                                       cy - RADAR_H / 2 - 0.006)))
        colored_caption(x_data, y_data, CAPTION_LINES[tag],
                        halign="center", valign="top")

# ── Boîte de légende des axes de radar (coin inférieur droit) ───────────────
class _HandlerArrow(HandlerPatch):
    """Rend les entrées FancyArrow sous forme de flèches horizontales."""

    def create_artists(self, legend, orig_handle, xd, yd, width, height,
                       fontsize, trans):
        a = FancyArrow(0, height / 2 - yd, width, 0, length_includes_head=True,
                       width=height * 0.32, head_width=height * 0.8,
                       head_length=width * 0.35, linewidth=0,
                       color=orig_handle.get_facecolor())
        a.set_transform(trans)
        return [a]

_style_legend(
    ax,
    [FancyArrow(0, 0, 1, 0, color=RD_COLOR),
     FancyArrow(0, 0, 1, 0, color=PROG_COLOR),
     FancyArrow(0, 0, 1, 0, color=AXIS_COLOR),
     Line2D([0], [0], color=EDGE_COLOR, linewidth=4.5, solid_capstyle="round")],
    ["R&D en IA", "programmation", "autres domaines",
     "niveau des meilleurs experts"],
    handler_map={FancyArrow: _HandlerArrow()},
    loc="lower right", bbox_to_anchor=(0.995, 0.01), ncol=1,
    frameon=True, handlelength=2.2)

# ── 5. Sauvegarde ─────────────────────────────────────────────────────────────

_credit(fig)
fig.canvas.draw()
_rend = fig.canvas.get_renderer()
_bbox = fig.get_tightbbox(_rend)
for _artist in CAPTION_ARTISTS:
    _bbox = Bbox.union([
        _bbox, Bbox(_artist.get_window_extent(_rend).get_points() / fig.dpi)])

out = os.path.join(BASE_DIR, OUT_NAME)
fig.savefig(out, dpi=150, facecolor=fig.get_facecolor(),
            bbox_inches=_bbox.padded(0.1))
print(f"Sauvegardé : {out}")
