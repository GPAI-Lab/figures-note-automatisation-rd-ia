# Figure 9 — Baromètre des politiques de gel du compute

Répartition des trajectoires Monte Carlo du modèle AIF par année d'arrivée
AGI-SC (équivalent TED-AI), ensemble de paramètres Eli 04/26. Une barre empilée
par scénario, 1000 trajectoires chacun : baseline (pas de gel), puis gels de la
puissance de calcul en 2028, 2029, 2030 et 2031. « Geler » signifie que les
trois séries de puissance de calcul (entraînement, inférence, expérimentation)
sont figées à partir de l'année-seuil ; la main-d'œuvre humaine et les 1000
tirages de paramètres restent inchangés.

![Figure 9](fig09_policy_barometer.png)

## Reproduire

```bash
python make_figure.py    # -> fig09_policy_barometer.png
```

## Données

- `data/policy_barometer_data_mceli.json` — temps d'arrivée AGI-SC (année
  décimale, `null` = jamais atteint avant 2200) des 1000 trajectoires de chaque
  scénario (`baseline` + `frozen` `2028`…`2031`), extraits de runs du
  calculateur AI-futures reprenant les tirages du run de référence (graine 42).

Valeur clé : le gel 2029 fait passer de 52 % à 40 % la part
de trajectoires atteignant AGI-SC avant 2035.

## Source

Modèle AIF (calculateur AI-futures, code privé) — attribution : voir le README
racine.
