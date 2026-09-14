# Figure 12 — Automatisation de l'économie : trajectoire GATE standard vs automatisation de la R&D en IA

Comparaison de deux trajectoires d'automatisation des tâches à valeur
économique, simulées avec le modèle GATE : la trajectoire p75 standard, et la
même trajectoire (paramètres identiques) où une boucle de rétroaction de R&D se
déclenche à 2028,8, au franchissement de 10^31.5 eFLOP de compute d'entraînement
effectif — au-delà, les rendements de la R&D software deviennent
auto-renforçants. L'axe vertical est normalisé : la part automatisée initiale
(10,26 %) est ramenée à 0 %.

![Figure 12](fig12_gate_rsi.png)

## Reproduire

```bash
python plot.py    # -> fig12_gate_rsi.png
```

## Données

- `data/trajectories.csv` et `data/metadata.json` — les deux trajectoires
  (500 pas) et leurs métadonnées, auto-descriptifs. Scénario p75 d'un Monte
  Carlo GATE de 1000 simulations (t0 = 2026, horizon 50 ans).

Valeurs clés : l'automatisation de la R&D avance le
franchissement de 100 % d'automatisation de 2038,2 à 2032,7, soit −5,5 années.

## Source

Modèle GATE d'Epoch AI (<https://epoch.ai/gate>) — attribution : voir le README
racine.
