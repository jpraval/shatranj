"""Headless matches. Usage: python -m tools.tournament A B [--variant v] [--games n] [--b-values B=90,F=220]"""
import argparse, random, multiprocessing as mp
from shatranj.engine import Game
from shatranj.ai import choose, VALUES, LEVELS

def play(job):
    n,a,b,variant,override,mobility=job
    rng=random.Random(n//2)          # each random opening is played with both colours
    game=Game(variant,modern_draws=True); a_side=1 if n%2==0 else -1
    changed={**VALUES[variant],**override}
    while not game.status() and len(game.history)<300:
        if len(game.history)<4: move=rng.choice(game.legal_moves())
        elif game.turn==a_side: move=choose(game,a)          # current defaults
        else: move=choose(game,b,values=changed,mobility=mobility)
        game.make_move(move)
    end=game.status()
    return 0 if not end else end[0]*a_side      # 1: A won, -1: B won, 0: draw

def match(a,b,variant="shatranj",games=20,override=None,mobility=4):
    with mp.Pool() as pool:
        r=pool.map(play,[(n,a,b,variant,override or {},mobility) for n in range(games)])
    return r.count(1),r.count(0),r.count(-1)

if __name__=="__main__":
    p=argparse.ArgumentParser(); p.add_argument("a",choices=LEVELS); p.add_argument("b",choices=LEVELS)
    p.add_argument("--variant",default="shatranj",choices=VALUES); p.add_argument("--games",type=int,default=20)
    p.add_argument("--b-values",default="",help="piece value changes for B, e.g. B=90,F=220")
    p.add_argument("--b-mobility",type=int,default=4,help="centipawns per extra move for B")
    x=p.parse_args()
    override={k:int(v) for k,v in (q.split("=") for q in x.b_values.split(",") if q)}
    w,d,l=match(x.a,x.b,x.variant,x.games,override,x.b_mobility)
    print(f"{x.variant}: {x.a} vs {x.b} {override or ''} B mobility {x.b_mobility} -> A wins {w}, draws {d}, B wins {l}")
