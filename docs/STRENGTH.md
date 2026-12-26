# Strength measurements
Headless matches, four random opening half-moves, colours alternated, games capped at 300 half-moves (counted as draws).

```
shatranj: Easy vs Beginner  -> A wins 19, draws 1, B wins 0
chaturanga: Easy vs Beginner  -> A wins 19, draws 1, B wins 0
shatranj: Normal vs Easy  -> A wins 8, draws 2, B wins 0
shatranj: Easy vs Easy {'B': 60} -> A wins 1, draws 26, B wins 3
shatranj: Easy vs Easy {'B': 250} -> A wins 3, draws 22, B wins 5
chaturanga: Normal vs Easy  -> A wins 4, draws 2, B wins 0
```

- Higher levels beat lower ones clearly.
- Changing the Fil value (default 130) to 60 or 250 gave no clear difference: most games were drawn and the samples are small. The values are unchanged.

## Mobility term (added)
A is without it, B with 4 centipawns per extra move:

```
shatranj: Easy vs Easy  B mobility 4 -> A wins 4, draws 22, B wins 14
chaturanga: Easy vs Easy  B mobility 4 -> A wins 5, draws 21, B wins 14
shatranj: Normal vs Normal  B mobility 4 -> A wins 3, draws 1, B wins 6
```

B did better in all three matches, so the term is now on by default. The level-against-level results above were measured before this change.
