# Figure 3 — Radars de capacités posés sur une trajectoire de R&D en IA

Trajectoire du run AIF de référence à paramètres médians (préset Eli 04/26 ;
chaque paramètre échantillonné est fixé au quantile 0,5 de sa loi marginale,
ce qui n'est pas la médiane empirique des 1000 tirages),
avec quatre radars de capacités reliés aux bornes du modèle : présent
(juin 2026), AC (nov. 2029), SAR (juil. 2030), AGI-SC/TED-AI (mars 2031).
Les profils des radars sont illustratifs (tirage figé, graine dans le script).

![Figure 3](fig03_radars_trajectoire.png)

## Reproduire

```bash
python generate_graph.py    # -> fig03_radars_trajectoire.png
```

## Données

- `data/mc_eli_median_trajectory.json` — trajectoire Eli 04/26 du run AIF de
  référence (1000 tirages Monte Carlo, graine 42, horizon 2017–2200, cf. README
  racine) : série (année, compute effectif en OOM), dates et compute effectif
  des jalons, pente du taste par OOM et paramètre d'ancrage du taste.

Valeurs clés : dates des jalons — AC nov. 2029,
SAR juil. 2030, AGI-SC mars 2031.

## Source

Calculateur AI-futures (modèle AIF), code transmis à titre privé — mécanisme
détaillé et attribution : voir le README racine.
