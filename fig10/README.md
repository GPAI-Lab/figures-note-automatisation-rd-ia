# Figure 10 — Research taste de l'IA en valeur absolue

Trajectoires temporelles (2026 → 2070) du *research taste* de l'IA du modèle
AIF, en multiplicateur par rapport au chercheur moyen (échelle log ; l'unité du
modèle fixe la moyenne des chercheurs humains à 1) : les 1000 trajectoires
sont découpées en trois groupes par terciles sur la pente du paramètre de
progression du taste (p33 ≈ 1,42 et p66 ≈ 2,84 SD par année de progrès au
rythme d'ancrage — ce paramètre n'est pas exprimé par OOM de compute
effectif), et chaque courbe est la médiane de son groupe. Deux repères : le meilleur chercheur humain (×3,35,
médiane sur les 1000 tirages du taste à 3,09 σ dans cette unité — le chercheur
médian valant lui ×0,73 à ×0,99 selon le tirage, le rapport meilleur/médian
`median_to_top_taste_multiplier`, ×3,65 en médiane, ne se lit pas directement
sur l'axe) et la bande AGI-SC, qui représente la distribution des seuils
TED-AI (le niveau exigé varie d'une trajectoire à l'autre, d'où un intervalle
p25–p75).

![Figure 10](fig10_taste_absolute.png)

## Reproduire

```bash
python make_figure.py    # -> fig10_taste_absolute.png
```

## Données

- `data/taste_mceli.npz` — extrait du run AIF de référence (1000 trajectoires,
  graine 42, horizon 2017–2200). Champs : `times` (grille commune, 1831 pas),
  `ai_research_taste` (1000×1831, multiplicateur vs chercheur moyen),
  `ai_research_taste_slope` (pente tirée par trajectoire, base des terciles),
  `median_to_top_taste_multiplier` (rapport meilleur/médian tiré par
  trajectoire, non utilisé pour le tracé), `top_researcher_taste` (taste du
  meilleur chercheur, 3,09 σ, dans l'unité de `ai_research_taste`, calculé
  avec la distribution de taste du modèle pour chaque tirage), `t_ted_ai`
  (date TED-AI, `NaN` = jamais avant 2200), `sample_id`.

Valeurs clés : terciles p33 ≈ 1,42 et p66 ≈ 2,84 SD par année de progrès
(rythme d'ancrage) ; meilleur chercheur humain ×3,35.

## Source

Modèle AIF (calculateur AI-futures, code privé) — attribution : voir le README
racine.
