# Paramétrisation du modèle GATE — configuration « v6 »

Ce document spécifie, paramètre par paramètre, la configuration « v6 » du
modèle [GATE](https://epoch.ai/gate) (Epoch AI) dont sortent les données GATE
du dépôt : le run Monte Carlo de 1000 simulations (`fig07`, `fig08`, `fig12`)
et les deux simulations uniques (`fig19`, paramètres fixés à la médiane de
leur distribution marginale ; `fig20`, même base avec croyances conservatrices
du planificateur). Chaque paramétrisation est comparée à la configuration
originale du modèle.

Les distributions sont spécifiées par percentiles (p0 et p100 = bornes) et
échantillonnées via un metalog, sauf mention contraire. Les corrélations de
rang entre paramètres sont identiques dans les deux configurations.

## Distributions modifiées en v6

| Paramètre | Original | v6 | Changement |
|-----------|----------|----|------------|
| `main.hardware_init` | metalog {1e17, 5e17, **1e18**, 7e18, 2e19} | metalog {3.16e17, 1.58e18, **3.16e18**, 2.21e19, 6.32e19} | tous les percentiles ×10^0.5 (+0.5 OOM) |
| `main.software_inputs_init` | metalog {5e7, 1e8, **1e9**, 1e11, 3e12} | metalog {5e8, 1e9, **1e10**, 1e12, 3e13} | tous les percentiles ×10 (+1 OOM) |
| `rnd.hardware_returns` | metalog {0, 0.12, **5.2**, 7.1, 100} | metalog {0, 0.12, **5.2**, 7.1, p99=10, 20} | régularisation : p5/p50/p95 inchangés ; l'ancienne spec (p100=100) rendait le metalog infaisable et l'implémentation retombait sur un tirage uniforme par morceaux (~5 % des tirages étalés uniformément de 7 à 100, p99 ≈ 80) |
| `objective.eta` | point **1.45** | log-normale décalée : min 1, p50 **1.45**, p99.9 6 (p0.01 implicite ≈ 1.02) | paramètre désormais échantillonné |

## Valeurs ponctuelles recalibrées (conditions initiales 2026)

| Paramètre | Original | v6 |
|-----------|----------|----|
| `main.training_compute_init` | 5e+25 | **1e+27** |
| `main.best_training_run` | 5e+25 | **1e+27** |
| `main.runtime_compute_init` | 1e+28 | **4e+29** |
| `main.gwp_init` | 1.05e+14 | **1.25e+14** |
| `main.hardware_inputs_init` | 1e+11 | **2e+11** |
| `main.compute_investment_init` | 1e+10 | **5e+11** |

En outre, les simulations utilisent l'override
`main.labor_reallocation_friction = 1.0` (0.0 dans les deux fichiers de
configuration).

## Distributions identiques à l'original

| Paramètre | p0 | p5 | p50 | p95 | p100 |
|-----------|----|----|-----|-----|------|
| `main.hardware_growth_init` | 0.175 | 0.24 | **0.275** | 0.32 | 0.45 |
| `main.software_growth_init` | 0.25 | 0.3 | **0.7** | 0.95 | 1 |
| `main.ces_term_rho` | -3 | -2.5 | **-0.65** | -0.2 | -0.1 |
| `main.physical_compute_limit` | 5e+32 | 8.6e+34 | **2e+38** | 5e+41 | 2e+44 |
| `compute.depreciation` | 0.2 | 0.25 | **0.3** | 0.45 | 0.5 |
| `compute.exponent` | 3 | 3.5 | **4** | 4.5 | 5 |
| `objective.discount_rate` | 0.01 | 0.03 | **0.05** | 0.15 | 0.25 |
| `rnd.software_returns` | 0.2 | 0.5 | **1.25** | 6 | 100 |
| `rnd.hardware_cap` | 1e+20 | 1e+21 | **1e+23** | 1e+25 | 1e+26 |
| `rnd.software_cap` | 1 | 50 | **10000** | 1e+08 | 1e+15 |
| `rnd.gamma_rnd_software` | 0 | 0.1 | **0.35** | 1 | 1.5 |
| `rnd.gamma_rnd_hardware` | 0 | 0.1 | **0.35** | 1 | 1.5 |
| `rnd.rnd_wedge` | 1 | 2 | **8** | 20 | 100 |
| `automation.flop_gap_frac` | 0 | 0.3 | **0.55** | 0.8 | 1 |
| `automation.train_reqs` | 31 | 33 | **36.5** | 41 | 44 |
| `automation.initial_frac` | 0 | 0.05 | **0.1** | 0.2 | 0.5 |
| `runtime.range_oom` | 6 | 7 | **9** | 11 | 12 |

## Valeurs ponctuelles identiques à l'original

| Paramètre | Valeur |
|-----------|--------|
| `main.labor_force_init` | 3.4e+09 |
| `main.software_init` | 1 |
| `main.capital_init` | 4.5e+14 |
| `main.labor_reallocation_friction` | 0 |
| `labor.pop_growth` | 0.0025 |
| `production.alpha` | 0.35 |
| `production.delta` | 0 |
| `capital.depreciation` | 0.065 |
| `capital.adj_timescale_k` | 1 |
| `compute.adj_timescale_q` | 2 |
| `rnd.total_lambda_rnd_hardware` | 0.0875 |
| `rnd.total_lambda_rnd_software` | 0.0875 |
| `automation.schedule_type` | clip |
| `automation.max_fracs` | {'36.5': 1} |
| `runtime.initial_compute_cost_oom` | 15 |
| `runtime.inference_oom_per_training_oom` | 2 |
| `runtime.tradeoff_range_oom_max` | 4 |
| `beliefs.train_reqs_beliefs` | {'36.5': 1} |

Note : `automation.max_fracs` et `beliefs.train_reqs_beliefs` sont reconstruits
à chaque tirage (`{train_reqs échantillonné : 1}`) — leur valeur de
configuration est sans effet en Monte Carlo. Pour `fig20`, seules changent les
croyances du planificateur sur le plafond d'automatisation (95 % de
probabilité d'un plafond à 20 % des tâches, mises à jour en cours de
trajectoire, cf. son README).
