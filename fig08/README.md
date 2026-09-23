# Figure 8 — Part des trajectoires atteignant la borne AGI-SC avant 2030

Proportion de trajectoires Monte Carlo franchissant la borne AGI-SC avant 2030,
pour les modèles GATE, AIF et SIE (1000 trajectoires chacun). C'est la lecture
à seuil fixe de la [figure 7](../fig07/), dont le README documente la méthode
d'harmonisation des trois modèles ; les trajectoires n'aboutissant pas comptent
au dénominateur mais jamais au numérateur (parts rapportées aux 1000).

![Figure 8](fig08_part_avant_2030_sar.png)

## Reproduire

```bash
python generate_graph.py    # -> fig08_part_avant_2030_sar.png et .svg
```

## Données

- `data/gate_mc_summary_v6.csv`, `data/aif_mceli_milestones.npz`,
  `data/sie_davidson_sar.npz` — identiques octet à octet à ceux de la
  [figure 7](../fig07/README.md), qui en détaille la provenance (le dossier
  reste autonome).

Valeurs clés : 23,4 % (GATE), 32,8 % (AIF), 27,8 % (SIE)
avant 2030.

## Source

Modèles GATE (Epoch AI, <https://epoch.ai/gate>), AIF (calculateur AI-futures,
code privé) et SIE (Davidson & Houlden,
<https://github.com/thoulden/Accelerated_AI_Progress>) — attribution : voir le
README racine.
