# Figure 20. Croyances conservatrices du planificateur, modèle GATE

Même graphique que la [figure 19](../fig19/) (répartition de la production
mondiale (GWP) entre consommation, investissement en capital et investissement
IA), mais le long d'une trajectoire où le planificateur a des croyances
conservatrices : 95 % de probabilité que l'automatisation plafonne à 20 % des
tâches, croyances mises à jour à mesure que l'automatisation dépasse ce
plafond. Le tracé est identique en tout point à celui de la figure 19, seules
les données changent : les deux images se comparent directement.

![Figure 20](fig20_croyances_conservatrices.png)

Comme en figure 19, cette trajectoire est une simulation unique (même base de
paramètres médians, seules les croyances changent) : ses dates ne se comparent
pas terme à terme à celles de `fig07`, `fig08` ou `fig12`.

## Reproduire

```bash
python generate_graph.py    # -> fig20_croyances_conservatrices.png
```

## Données

- `data/gate_mc_v6_conservative_beliefs_run.csv` : trajectoire GATE v6 à
  croyances conservatrices (t0 = 2026, 500 pas de 0,1 an) ; colonnes
  auto-descriptives : `year`, `automation_pct`, `gwp` et les cinq parts
  d'allocation `q_*_path` (sommant à 1).

Valeurs clés : investissement IA initial ≈ 3 % de la production mondiale
(contre ≈ 21 % dans le scénario de référence) ; 100 % d'automatisation atteint
en 2034,9 contre 2034,3, soit un décalage de quelques mois seulement.

## Source

Modèle GATE (Epoch AI, <https://epoch.ai/gate>). Attribution : voir le
README racine.
