# Figure 1. Frontière Elo humaine et machine aux échecs

Enveloppe supérieure des performances aux échecs au fil du temps : records
humains successifs d'un côté (bleu clair), records des programmes de l'autre
(bleu marine). Marqueur plein = valeur mesurée, marqueur creux = estimation ;
le dernier point humain (Carlsen, 2823 en 2026) n'est pas un record.

![Figure 1](fig01_chess_elo.png)

## Reproduire

```bash
python generate_graph.py    # -> fig01_chess_elo.png et .svg
```

## Données

- `data/frontiere_echecs_humain_machine.json` : points-frontière des deux
  séries (année, nom, ELO, type mesuré/estimé, source par point) : 17 points
  humains, 14 machine ; compilation datée du 2026-06-23, le fichier porte ses
  propres métadonnées et sa bibliographie.

**Mise en garde :** les échelles ELO humaine (FIDE/Kaufman) et machine
(USCF/CCRL) ne sont pas directement comparables : la figure se lit
qualitativement (la machine rejoint le sommet humain vers 1997, le dépasse
nettement dès 2007), pas comme un écart de points.

## Sources

- Kaufman 2023 : Larry Kaufman, « Accuracy, Ratings, and GOATs », Chess.com, 2023, <https://www.chess.com/article/view/chess-accuracy-ratings-goat>
- FIDE : listes de classement officielles, <https://ratings.fide.com>
- CCRL : Computer Chess Rating Lists, liste 40/15, <https://computerchess.org.uk/ccrl/>
- Wikipedia : « Computer chess », « Deep Blue (chess computer) », <https://en.wikipedia.org/wiki/Computer_chess>, <https://en.wikipedia.org/wiki/Deep_Blue_(chess_computer)>
- Silver et al. 2018 : « A general reinforcement learning algorithm… », *Science* 362(6419) (arXiv:1712.01815)
