# Figures de la note Automatisation de la R&D en IA

Données et scripts reproduisant les figures quantitatives des travaux du GPAI
Policy Lab sur l'automatisation de la R&D en IA. Chaque figure a son dossier :
un script Python, ses données dans `data/`, un court README (reproduction,
provenance, valeurs clés).

La note : <https://gpaipolicylab.org/note-8>

| Dossier | Figure | Script |
|---|---|---|
| [`fig01/`](fig01/) | Frontière ELO humaine et machine aux échecs (courbes, points-frontière) | `generate_graph.py` |
| [`fig03/`](fig03/) | Radars de capacités posés sur une trajectoire de R&D en IA (courbe + radars) | `generate_graph.py` |
| [`fig05/`](fig05/) | Accélération maximale sur 1 an : modèle AIF vs modèle SIE (box-and-whisker) | `generate_graph.py` |
| [`fig07/`](fig07/) | Date d'atteinte de la borne AGI-SC : modèles GATE, AIF et SIE (box-and-whisker) | `generate_graph.py` |
| [`fig08/`](fig08/) | Part des trajectoires atteignant la borne AGI-SC avant 2030 (histogramme) | `generate_graph.py` |
| [`fig09/`](fig09/) | Baromètre des politiques de gel du compute : arrivée d'AGI-SC par scénario de gel (barres empilées) | `make_figure.py` |
| [`fig10/`](fig10/) | Research taste de l'IA en valeur absolue : terciles de progression et seuil AGI-SC (courbes log) | `make_figure.py` |
| [`fig11/`](fig11/) | Gel des capacités de R&D de l'IA à mi-2026 : dates d'arrivée AGI-SC, baseline vs gelé (box-and-whisker) | `make_figure.py` |
| [`fig12/`](fig12/) | Automatisation de l'économie : trajectoire GATE standard vs automatisation de la R&D en IA (courbes) | `plot.py` |
| [`fig14/`](fig14/) | Le modèle SIE dans son état initial : accélération maximale sur 12 mois (histogramme) | `generate_graph.py` |
| [`fig15/`](fig15/) | Poids de l'hypothèse Cobb-Douglas dans le modèle SIE : Cobb-Douglas vs CES (barres groupées) | `generate_graph.py` |
| [`fig17/`](fig17/) | Capacités en R&D des systèmes d'IA le long des trajectoires : médiane et 20 trajectoires (courbes) | `generate_graph.py` |
| [`fig19/`](fig19/) | Répartition de la production mondiale, modèle GATE, scénario de référence (aires empilées) | `generate_graph.py` |
| [`fig20/`](fig20/) | Répartition de la production mondiale, modèle GATE, croyances conservatrices (aires empilées) | `generate_graph.py` |

## Reproduire

```bash
pip install -r requirements.txt
cd fig07 && python generate_graph.py
```

Chaque script ne lit que le `data/` de son dossier : aucune simulation n'est
relancée, aucun accès réseau, la figure est reproduite à l'identique.

## Codes sources des modèles

Les figures s'appuient sur les sorties de modèles dont le code n'est pas
redistribué ici :

- **AIF** (calculateur AI-futures) : code transmis à titre privé, seules les
  sorties sont publiées. Toutes les figures AIF utilisent le **même run de
  référence** : 1000 simulations Monte Carlo, horizon 2017–2200, graine 42,
  dont 879 atteignent le jalon TED-AI ; les médianes sont comparables d'une
  figure à l'autre. Configuration d'échantillonnage :
  [`modeles/sampling_config_eli-04-02-26.yaml`](modeles/sampling_config_eli-04-02-26.yaml).
- **SIE** (Davidson & Houlden,
  <https://github.com/thoulden/Accelerated_AI_Progress>) : trajectoires
  générées avec ce code (graine fixée, paramètres dans les README de figures).
  Exception : `fig14` et `fig15` reposent sur une réimplémentation
  indépendante, publiée dans [`fig15/moteur/`](fig15/moteur/), qui régénère
  leur npz à l'identique.
- **GATE** (Epoch AI, <https://epoch.ai/gate>) : seules les sorties sont
  publiées, configuration « v6 » (t0 = 2026, horizon 50 ans) spécifiée dans
  [`modeles/parametres_gate_v6.md`](modeles/parametres_gate_v6.md) : un run de
  1000 simulations (`fig07`, `fig08`, `fig12`) et deux simulations uniques
  (`fig19`, `fig20`). Pour `fig19`, chaque paramètre est fixé à la médiane de
  sa marginale : cette trajectoire n'est **pas** la médiane de l'ensemble, ses
  dates ne se comparent pas à celles du run de 1000. Même réserve pour
  `fig03`, trajectoire AIF à paramètres médians (quantile 0,5 de chaque loi
  marginale).

`fig01` n'utilise aucune sortie de modèle (classements ELO publiés, sources
dans son README). Les numéros de dossiers suivent la numérotation interne des
figures ; les numéros absents sont des schémas sans données ou des figures de
sources externes. Les scripts du dépôt sont originaux.

## Le modèle AIF en bref

Le calculateur referme la boucle de R&D et laisse l'économie exogène : quatre
séries d'entrée (main-d'œuvre, calcul d'inférence, d'expérimentation,
d'entraînement) couvrent 2017–2200. Deux variables d'état : `P(t)`, progrès
cumulé en OOM de compute effectif, et `RS(t)`, stock de recherche.

La boucle, à chaque pas :

1. `P` fixe la part du travail de programmation automatisée (logistique calée
   sur le présent et le jalon AC).
2. Travail humain et calcul d'inférence se combinent en CES (élasticité tirée
   au sort, pénalité de parallélisation).
3. `P` fixe le *research taste* de l'IA, en écarts-types de la distribution
   des chercheurs humains, converti en multiplicateur borné (plafond
   paramétré par `taste_limit`, qui fixe l'exposant de la borne et non la
   borne elle-même).
   Taste agrégé du laboratoire : `E[max(T, F)]`.
4. Calcul d'expérimentation (rendement décroissant) et travail de
   programmation se combinent en une seconde CES, multipliée par le taste :
   c'est `RS'(t)`.
5. Progrès logiciel : `r × RS'(t) / RS(t)` (les idées faciles s'épuisent).
6. `dP/dt` = progrès logiciel + croissance exogène du compute d'entraînement.

En parallèle, le modèle suit l'horizon de tâche (type METR) : 69,9 minutes
début 2026, chaque doublement coûtant une fraction fixe du précédent (médiane
0,92). AC est atteint quand l'horizon franchit un seuil tiré au sort.

| Jalon | Seuil |
|---|---|
| **AC** | seuil d'horizon de tâche franchi |
| **SAR** | taste = meilleur chercheur humain (3,09 σ), et AC atteint |
| SIAR | 3 × cet écart-type |
| **TED-AI** (borne **AGI-SC**) | base + `ted_ai_m2b` × 3,09 σ |
| ASI | base + (`ted_ai_m2b` + 2) × 3,09 σ, soit deux crans au-dessus de TED-AI |

La base vaut 3,09 σ, sauf si le taste de l'IA atteint ce niveau avant AC : la
base est alors le niveau déjà atteint à AC, plus haut (128 trajectoires sur
1000 dans le run de référence, seuil relevé de +0,84 σ en médiane).
`ted_ai_m2b` est tiré au sort par trajectoire (médiane ≈ 1,5) : le niveau qui
vaut AGI-SC se représente par une bande, non par un trait. Le run tire
25 paramètres (21 échantillonnés, 9 corrélés par copule gaussienne), 1000 jeux
(graine 42), intégrés sur 2017–2200.

## Licence

- **Code** (scripts Python) : [MIT](LICENSE).
- **Données et figures** (`fig*/data/`, `.png`) : [CC BY 4.0](LICENSE-DATA) ;
  attribution suggérée : « Figure : GPAI Policy Lab, CC BY 4.0,
  gpaipolicylab.org ».

La licence porte sur le travail original du GPAI Policy Lab ; elle ne couvre
ni les modèles tiers (AIF, SIE, GATE) ni les sources de la figure 1 : toute
réutilisation doit aussi créditer le modèle ou la source d'origine.
