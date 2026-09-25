# Paramétrisations des modèles

Paramétrisations exactes des runs de modèles tiers dont sortent les données du
dépôt (codes sources : voir le README racine).

- [`sampling_config_eli-04-02-26.yaml`](sampling_config_eli-04-02-26.yaml) :
  configuration d'échantillonnage du run AIF de référence (distribution d'Eli
  Lifland, avril 2026) : marginales et matrice de corrélations de rang. Run
  unique (1000 trajectoires, graine 42) derrière toutes les figures AIF
  (`fig03`, `fig05`, `fig09`, `fig10`, `fig11`, `fig17`, jalons de `fig07` et
  `fig08`). Le fichier porte `num_samples: 10000` : c'est la valeur du fichier
  d'origine, surchargée à 1000 en ligne de commande pour le run de référence ;
  la graine (42) et l'horizon (2017–2200) sont ceux du fichier.
- [`parametres_gate_v6.md`](parametres_gate_v6.md) : spécification de la
  configuration GATE « v6 » (t0 = 2026, horizon 50 ans), comparée à l'originale :
  run de 1000 simulations (`fig07`, `fig08`, `fig12`) et simulations uniques
  (`fig19`, `fig20`).

Le moteur SIE réimplémenté (figures 14 et 15) est publié dans
[`fig15/moteur/`](../fig15/moteur/).
