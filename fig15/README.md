# Figure 15 — Poids de l'hypothèse Cobb-Douglas dans le modèle SIE

Probabilité que l'accélération maximale du progrès sur 12 mois glissants
atteigne au moins ×N, pour trois bras du modèle SIE (1000 trajectoires
appariées chacun) : le modèle initial (Cobb-Douglas, calcul figé), la
Cobb-Douglas à calcul croissant (+0,25 OOM/an), et la CES (σ = 0,90) à calcul
croissant.

![Figure 15](fig15_acceleration_cd_vs_ces.png)

## Le modèle modifié

Le SIE d'origine combine travail `L` et calcul `C` en Cobb-Douglas
(`R = L^α · C^(1−α)`, substituables sans limite) ; le bras modifié en CES
(`R = [α·L^ρ + (1−α)·C^ρ]^(1/ρ)`, ρ = 1 − 1/σ). Avec σ < 1, dès que le
logiciel prend de l'avance sur le calcul, le poids effectif du travail
s'effondre et l'accélération s'arrête d'elle-même : le calcul devient le
goulet. σ = 0,90 est un point de comparaison, non une estimation empirique.
Les tirages sont appariés (mêmes r₀, p, f₀, distance au plafond dans tous les
bras) : rien d'autre que σ ne distingue les bras. Équations, métrique et
correctifs : [`moteur/`](moteur/).

## Reproduire

```bash
python generate_graph.py    # -> fig15_acceleration_cd_vs_ces.png
```

## Données

- `data/acceleration_max_12m.npz` — bit-identique au fichier de `fig14/data/`
  (schéma des champs : README de `fig14`) ; contient aussi le quatrième bras
  (CES à calcul figé), non tracé ici. Régénérable à l'identique par
  [`moteur/genere_donnees.py`](moteur/).

Valeurs clés : la part de trajectoires au-delà de ×5 passe d'environ 50 % à
20 % en CES, aucune au-delà de ×10 ; en CES à calcul croissant, 67 % ≥ ×2 et
48,5 % ≥ ×3.

## Source

Modèle SIE de Tom Davidson et Tom Houlden, Forethought, août 2025
(<https://github.com/thoulden/Accelerated_AI_Progress>) — attribution : voir le
README racine.
