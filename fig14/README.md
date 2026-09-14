# Figure 14 — Le modèle SIE dans son état initial

Probabilité que l'accélération maximale du progrès sur une fenêtre glissante de
12 mois atteigne au moins ×N, sous le modèle SIE tel que publié (Cobb-Douglas,
σ = 1, calcul figé). ×5 signifie que cinq années de progrès au rythme récent
sont comprimées en douze mois. Le script calcule chaque barre comme la fraction
des 1000 trajectoires du npz dont l'accélération maximale atteint le seuil ×N.

![Figure 14](fig14_acceleration_sie_initial.png)

## Reproduire

```bash
python generate_graph.py    # -> fig14_acceleration_sie_initial.png
```

## Données

- `data/acceleration_max_12m.npz` — accélération maximale sur 12 mois de
  1000 trajectoires (graine 42), pour quatre séries appariées. Champs :
  `cobb_douglas_compute000` (la série tracée), `cobb_douglas_compute025`,
  `ces_compute025`, `ces_compute000` (tracées en `fig15`), et les scalaires
  `n` (1000), `seed` (42), `sigma_ces` (0,9), `horizon_mois` (48),
  `yardstick` (1,0 OOM/an ; les valeurs, déjà divisées par lui, se lisent en
  multiples ×N).

Les trajectoires proviennent d'une **réimplémentation indépendante** du modèle
SIE — le code d'origine ne permet pas la comparaison de fonctions de recherche —,
corrigée sur deux points, et reproduisant l'original à environ quatre points
près aux seuils élevés. Ce moteur est publié dans
[`../fig15/moteur/`](../fig15/moteur/), qui documente les équations, les deux
correctifs et la régénération bit-exacte du npz.

Valeurs clés : ≈67 % des trajectoires au moins ×2, ≈1/2
au-delà de ×5, ≈1/5 au-delà de ×10, ≈1/10 sans accélération.

## Source

Modèle SIE de Tom Davidson et Tom Houlden, Forethought, août 2025
(<https://github.com/thoulden/Accelerated_AI_Progress>) — attribution : voir le
README racine.
