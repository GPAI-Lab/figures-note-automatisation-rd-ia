# Figure 17 — Capacités en R&D des systèmes d'IA le long des trajectoires

Trajectoire médiane et 20 trajectoires représentatives du run de référence du
modèle AIF, situées par rapport à deux repères : la **bande bleu pâle** est
l'étendue des capacités des meilleurs chercheurs humains (±3,09 σ) ; la
**bande rouge** est la distribution des seuils TED-AI (la borne AGI-SC), un
seuil par trajectoire — un paramètre d'entrée du modèle, non un résultat.
L'axe des ordonnées n'est pas gradué à dessein : seule compte la position des
courbes relativement aux deux bandes.

![Figure 17](fig17_trajectoires_capacites_rd.png)

## Reproduire

```bash
python generate_graph.py    # -> fig17_trajectoires_capacites_rd.png
```

## Données

- `data/trajectoires_mc_eli.npz` — extrait du run de référence AIF (1000
  trajectoires, graine 42) : 18 divergentes écartées (982 seuils), 869
  atteignent la borne, 855 traçables, 20 tracées (sélection par date,
  couvrant l'IC80). Champs : `targets`, `dates`, `sids`, `ted_time`,
  `mediane_annees`, `mediane_sd`, `serie_sids`, `serie_annees`, `serie_sd`,
  `serie_longueurs` (séries concaténées, à découper).

Garde-fou : le script rejoue la sélection des 20 trajectoires et s'arrête si
données et algorithme cessent de concorder.

## Source

Calculateur AI-futures (modèle AIF), code non redistribué — mécanisme, run de
référence et attribution : voir le README racine.
