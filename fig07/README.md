# Figure 7 — Date d'atteinte de la borne AGI-SC : modèles GATE, AIF et SIE

Box-and-whisker des dates de franchissement de la borne AGI-SC pour trois
modèles, 1000 trajectoires Monte Carlo chacun (boîtes = IC50, moustaches =
IC80).

![Figure 7](fig07_gate_aif_sie_sar.png)

## Construction

- **GATE** — 2026 + `year_100pct_automation` (l'automatisation à 100 % sert de
  proxy de la borne) ; colonne vide = jamais franchi.
- **AIF** — date du jalon TED-AI de chaque trajectoire.
- **SIE** — date reconstruite, le modèle n'ayant pas d'échelle calendaire :
  origine tirée des dates SAR du run AIF, distance = gap SAR→TED-AI en années
  de progrès baseline, parcourue au rythme propre à chaque trajectoire SIE
  (compteur de doublements ramené en années baseline, facteur `sc / 4`).

Aucune trajectoire exclue : celles qui n'aboutissent pas avant 2076 sont
écrasées sur cette valeur et comptent dans les percentiles (leur part est
reportée à droite du trait des 2076).

## Reproduire

```bash
python generate_graph.py    # -> fig07_gate_aif_sie_sar.png
```

## Données

- `data/gate_mc_summary_v6.csv` — 1000 simulations GATE v6 (t0 = 2026,
  horizon 50 ans) ; seule `year_100pct_automation` est utilisée.
- `data/aif_mceli_milestones.npz` — jalons du run AIF de référence (1000
  trajectoires, graine 42) : dates et compute effectif (OOM) des jalons SAR,
  TED-AI et AIR-30x, rythme baseline 2024-2025 par trajectoire.
- `data/sie_davidson_sar.npz` — 1000 trajectoires SIE (graine 42) :
  `times_months` (1000×261, paddée en NaN), `lengths`, `sc`, `seed`,
  `max_time_months`, ancrages `t0` / `target` tirés de l'AIF : deux
  lognormales indépendantes ajustées sur les 871 trajectoires dont les jalons
  SAR et TED-AI sont atteints à moins de 1e3 OOM de compute effectif (8 des
  879 trajectoires atteignant TED-AI sont écartées, divergences numériques),
  `t0` étant ajustée sur l'écart à 2025 (`t0 − 2025`).

Valeurs clés : médianes 2034,5 (GATE), 2033,9 (AIF), 2033,7 (SIE).

## Source

Modèles GATE (Epoch AI, <https://epoch.ai/gate>), AIF (calculateur AI-futures,
code privé) et SIE (Davidson & Houlden,
<https://github.com/thoulden/Accelerated_AI_Progress>) — attribution : voir le
README racine.
