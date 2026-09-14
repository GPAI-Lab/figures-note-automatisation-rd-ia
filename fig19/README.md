# Figure 19 — Répartition de la production mondiale, modèle GATE

Comment le planificateur du modèle GATE répartit la production mondiale (GWP)
entre consommation, investissement en capital et investissement IA, le long de
la trajectoire de référence (configuration « v6 », chaque paramètre fixé à la
médiane de sa distribution marginale) ; le trait vertical marque l'année des
100 % d'automatisation. La [figure 20](../fig20/) trace le même graphique sur
la trajectoire à croyances conservatrices du planificateur — le tracé est
identique en tout point, les deux images se comparent directement.

![Figure 19](fig19_repartition_production_gate.png)

Cette trajectoire est une simulation unique à paramètres médians : ce n'est
**pas** la médiane de l'ensemble des 1000 trajectoires, et ses dates ne se
comparent pas terme à terme à celles de `fig07`, `fig08` ou `fig12`.

## Reproduire

```bash
python generate_graph.py    # -> fig19_repartition_production_gate.png
```

## Données

- `data/gate_mc_v6_median_run.csv` — trajectoire GATE v6 à paramètres médians
  (t0 = 2026, 500 pas de 0,1 an) ; colonnes auto-descriptives : `year`,
  `automation_pct`, `gwp` et les cinq parts d'allocation `q_*_path`
  (sommant à 1).

Valeurs clés : investissement IA initial ≈ 21 % de la production mondiale ;
100 % d'automatisation atteint en 2034,3.

## Source

Modèle GATE (Epoch AI, <https://epoch.ai/gate>) — attribution : voir le
README racine.
