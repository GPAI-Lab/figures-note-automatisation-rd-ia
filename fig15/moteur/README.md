# Moteur SIE généralisé (Cobb-Douglas / CES)

Réimplémentation minimale du modèle SIE de Davidson & Houlden avec fonction de
recherche généralisée — le code d'origine impose la Cobb-Douglas, comparer
deux fonctions de recherche demandait de le réécrire. C'est ce moteur qui a
produit [`../data/acceleration_max_12m.npz`](../data/), dont vivent les
figures 14 et 15.

- [`moteur.py`](moteur.py) — tirage des paramètres, calibration
  (r0, p) → (λ, β), intégration de l'EDO (Cobb-Douglas ou CES selon ρ),
  accélération max sur 12 mois glissants.
- [`genere_donnees.py`](genere_donnees.py) — rejoue les quatre bras (tirages
  appariés, graine 42) et compare au npz publié ; `--ecrire` le remplace.

## Reproduire

```bash
python genere_donnees.py            # écart au npz publié : 0.0 attendu, ~1 min
python genere_donnees.py --ecrire   # remplace ../data/acceleration_max_12m.npz
```

Reproduction **bit-exacte** (graine globale NumPy, ordre des tirages et
expressions numériques figés). Dépendances : `numpy` plus **`scipy`** (npz
généré avec scipy 1.13.1).

## Écarts assumés avec le code d'origine

Intégration en temps continu (RK45) là où l'original itère par doublements
discrets ; reproduit l'original à environ quatre points près aux seuils élevés
(README de `fig14`). Deux correctifs : (1) l'évolution de g_S est la **limite
continue exacte** de la récurrence de Davidson,
`dg_S/dt = g_S · [p_eff·(1 − 1/r_eff)·g_S + λ·(1 − α_eff)·g_C]` ;
(2) p_eff·(1 − 1/r_eff) est évalué sous la forme algébrique **p_eff − β/D**,
sans diviser par r_eff — un garde-fou sur r_eff inverserait la physique quand
α_eff → 0 (goulet de calcul en CES). Aucun résultat à σ ≥ 0,5 n'en dépend.

## Provenance et licence

Modèle et distributions : Tom Davidson et Tom Houlden (Forethought, août 2025,
<https://github.com/thoulden/Accelerated_AI_Progress>). Leur dépôt est sans
licence : aucun code n'en est repris, l'implémentation est originale et ne
reprend que les valeurs par défaut (factuelles) des distributions. Scripts
sous la licence [MIT](../../LICENSE) du dépôt.
