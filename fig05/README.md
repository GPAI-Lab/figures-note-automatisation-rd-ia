# Figure 5 — Accélération maximale sur 1 an : modèle AIF vs modèle SIE

Facteur d'accélération maximal du progrès sur une fenêtre glissante de 1 an,
rapporté au rythme baseline de chaque modèle (boîtes = IC50, moustaches =
IC80). AIF : croissance du compute effectif, baseline 2024,0–2025,0, maximum
cherché entre 2026 et 2100. SIE : doublements du niveau logiciel convertis en
années de progrès au rythme historique initial (8 doublements/an). **Mise en
garde :** les deux baselines ne s'interprètent pas strictement de la même
façon — la comparaison est géométriquement valide, pas terme à terme.

![Figure 5](fig05_accel_max_aif_sie.png)

## Reproduire

```bash
python generate_graph.py    # -> fig05_accel_max_aif_sie.png
```

## Données

- `data/mc_eli_effective_compute.npz` — run AIF de référence (1000 trajectoires,
  graine 42) : `times` (1831 pas, 2017→2200), `effective_compute` (1000×1831,
  OOM), `sample_id` (identifiant de tirage de chaque ligne ; les lignes ne
  sont pas dans l'ordre des identifiants, ce champ permet le recoupement avec
  les autres fichiers AIF du dépôt).
- `data/davidson_sie_times_months.npz` — 1000 trajectoires SIE générées avec le
  code public (paramètres par défaut, graine NumPy 42) : `times_months`
  (1000×125, paddée en NaN), `lengths`, `software_contribution` (0,5), `seed`.

Valeurs clés : médianes +104 % (AIF) et +331 % (SIE). Sur le run AIF,
18 trajectoires divergent numériquement : médiane et percentiles y sont
insensibles, moyenne et p99 seraient inutilisables.

## Source

Modèle AIF (calculateur AI-futures, code privé) et modèle SIE (Davidson &
Houlden, <https://github.com/thoulden/Accelerated_AI_Progress>) —
attribution : voir le README racine.
