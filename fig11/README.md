# Figure 11 — Gel des capacités de R&D de l'IA à leur niveau de mi-2026

Dates de franchissement de la borne AGI-SC (jalon TED-AI) sur les
1000 trajectoires du run AIF de référence : baseline contre bras contrefactuel
où le *research taste* de l'IA est gelé à son niveau de mi-2026. Boîtes = IC50,
moustaches = IC80.

![Figure 11](fig11_taste_freeze_wisker_sdnative_full1000.png)

## Construction du contrefactuel

Mêmes tirages de paramètres dans les deux bras, tous deux re-simulés avec le
calculateur : le bras baseline reproduit les dates TED-AI du run de référence
à la précision numérique près (766 dates sur 879 identiques, 9 écarts
supérieurs à 0,01 an, écart maximal 0,14 an, médiane inchangée). Le gel
plafonne le taste de l'IA (le plancher `F` de `E[max(T, F)]`, point 3 de la boucle décrite au README
racine) à son niveau de mi-2026 ; compute et automatisation de la programmation
continuent comme en baseline. La date TED-AI du bras gelé est détectée sur
l'échelle native du jalon (croisement du seuil en σ, interpolation
log-espace) ; les trajectoires plafonnant sous le seuil jusqu'en 2200 sont
censurées.

Le gel n'isole donc qu'un des deux canaux d'accélération du modèle — la
qualité des expériences choisies (taste), pas la quantité de travail de
programmation. L'écart de cinq ans mesure ce canal ; le franchissement malgré
le gel montre que l'autre canal suffit, plus tard. Trajectoires n'aboutissant
pas : portées à la sentinelle 2100, comptées dans les percentiles.

## Reproduire

```bash
python make_figure.py    # -> fig11_taste_freeze_wisker_sdnative_full1000.png
```

## Données

- `data/taste_freeze_results_sdnative_mc_eli.json` — 1000 entrées (graine 42) :
  `sample_id`, `t_ted_base`, `t_frozen` (années décimales, `null` = jamais
  avant 2200), `censored`, `delay`, `freeze_taste`, `ec_target` (diagnostic
  hérité, non utilisé).

Valeurs clés : médianes 2034 (baseline) → 2039 (gelé), soit environ 5 ans
d'écart.

## Source

Modèle AIF (calculateur AI-futures, code privé) — attribution : voir le README
racine.
