# SHATRANJ — The Royal Game
Historical chess (Shatranj and a two-player Chaturanga reconstruction) in Python and Pygame.

![Demo](docs/demo.gif)

## Install and run (Ubuntu 24.04)
    python3 -m venv .venv && . .venv/bin/activate
    pip install -r requirements.txt
    python main.py
Tests: `python -m unittest -v`

## Play
Choose variant, difficulty, opponent and colour in the menu. Click a piece, then a marked square. Pawns promote automatically. Save/Load uses `~/.shatranj_save.json`. After undoing to the computer's turn, press Resume AI.
Levels search 1–4 plies; Expert deepens for up to 5 s.

## How it works
- A rules engine with no Pygame dependency supports two variants.
- The computer uses negamax with alpha-beta pruning, iterative deepening and a transposition table, on a background thread.
- 24 automated tests (`python -m unittest`).

## Analysis and replay
The bar beside the board and the box under the move list show the computer's last evaluation (in pawns, positive favours White), search depth, positions searched and best line, starting with the move it chose. These come from an untuned evaluation.
Left and Right arrows step through a game; Home and End jump to either end. Press Resume to continue against the computer. Save also writes a readable record to `~/.shatranj_save.txt`.

## Tournament tool
    python -m tools.tournament Normal Easy --games 10
Results so far: docs/STRENGTH.md

## Elephant options
The Variant button also offers Chaturanga with a forward-stepping or straight-leaping Gaja.

## Puzzles
Choose Puzzles in the menu; go back and choose it again for the next one. You must win by continuous checks. Both solutions are verified by the engine. Dilaram's mate is usually given in five moves; with a rook block allowed it takes six.

## Known limitations
No opening book or four-player play. AI values are untuned, with a simple mobility term.
Rules and sources: docs/HISTORICAL_RULES.md

## Screenshots
![Menu](docs/screens/menu.png)
![Game](docs/screens/game.png)

## Art and credits
Board, pieces and sounds are generated in code (`shatranj/theme.py`). Choose Sculpted (the default, shaded relief), Figurative pieces (original drawings on the theme of the Indian army: chariot, elephant, horse, infantry) or Abstract (inspired by early Islamic-era sets). Neither replicates a particular set. Theme reference: http://history.chess.free.fr/india.htm. Hover over a piece to see its name. Fonts: Cinzel and EB Garamond, SIL Open Font License (see `shatranj/assets`).

## Game screen
Hover over an icon to see what it does. Scroll the move list with the wheel or touchpad, or click its scrollbar. Each side has a clock: it counts up with no limit, or down from 5, 10 or 30 minutes. Running out of time loses (an app feature, not a historical rule). Undo does not give time back.

## Computer vs computer
Set **Mode** to Computer vs computer and pick a level for each side. The first four moves are random so games differ, and draw safeguards are always on. Use the pause icon to stop; undo and redo step one move.

## Web version
    pip install pygbag==0.9.2
    sh tools/build_web.sh
    sh tools/run_web.sh
Then open http://localhost:8000. To publish, set Settings → Pages → Source to "GitHub Actions" and push to `main`.
In the browser the interface pauses while the computer thinks, Expert is limited to 3 s, and saved games may be lost on reload.

## Variant themes
![Shatranj](docs/screens/shatranj.png)
![Chaturanga](docs/screens/chaturanga.png)
