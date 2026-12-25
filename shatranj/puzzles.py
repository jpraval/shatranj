"""Mansubat verified by the engine. The attacker (White) wins by an unbroken series of checks."""
from .engine import in_check

# Position: https://static.chessvariants.org/mansubat.dir/mans01.html
DILARAM = dict(title="Dilaram's mate", position="1r4k1/8/5PP1/8/K1n3NR/7B/1r6/7R w", moves=6)   # usually given as 5; a rook block adds one

# Attributed to al-Adli. FEN as given in:
# https://www.chess.com/blog/introuble2/the-immortal-mansuba-of-abu-naim-al-khadim-a-modern-chess-study-and-murrays-proof-game
ADLI = dict(title="Al-Adli's mansuba", position="5K2/7r/4k1rn/4p3/4P3/5N2/8/3R1R2 w", moves=3)
PUZZLES = [ADLI, DILARAM]

def forced(game, n):
    """Black to move: is White's win still forced with n more White moves?"""
    end = game.status()
    if end: return end[0] == 1
    if n == 0 or not in_check(game.board, game.turn): return False
    for m in game.legal_moves():
        game.make_move(m); ok = solve(game, n); game.undo()
        if not ok: return False
    return True

def solve(game, n):
    """White to move: a move that forces the win within n moves, or None."""
    if n == 0 or game.status(): return None
    for m in game.legal_moves():
        game.make_move(m); ok = forced(game, n - 1); game.undo()
        if ok: return m
    return None

def defend(game, n):
    """Black's most stubborn reply."""
    def length(m):
        game.make_move(m)
        k = next((k for k in range(1, n + 1) if solve(game, k)), n + 1)
        game.undo(); return k
    return max(game.legal_moves(), key=length)
