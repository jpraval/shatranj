- `shatranj/engine.py`: rules, no Pygame. 64-square list (a1=0), uppercase White, moves like `e2e3`, JSON saves.
- `shatranj/ai.py`: negamax search, evaluation, repetition handling, analysis reports.
- `shatranj/puzzles.py`: mansubat and a checks-only mate solver.
- `shatranj/theme.py`: generated art, icons and sound.
- `shatranj/ui/`: widgets, menu and history screens, board, side panel.
- `main.py`: application state, input, clocks, AI thread.
- `tools/tournament.py`: headless matches.

Each elephant option is a variant with its own piece letter (B, E, H). Four players needs changes to turns, teams, board and outcomes.
