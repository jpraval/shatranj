"""Shuffled setup: a modern twist, not a historical variant. Black mirrors White."""
from functools import lru_cache
from itertools import permutations
from .engine import VARIANTS

@lru_cache(maxsize=None)
def arrangements(variant):
    """Every legal back rank, in a fixed order so that each has a lasting number."""
    pieces=VARIANTS[variant].setup.split()[0].split("/")[-1]
    out=[]
    for p in sorted(set(permutations(pieces))):
        row="".join(p)
        # the two leaping elephants must not share the same set of squares
        if "B" in row and row.index("B")%4==row.rindex("B")%4: continue
        if "H" in row and row.index("H")%2==row.rindex("H")%2: continue
        out.append(row)
    return out

def position(variant,number):
    row=arrangements(variant)[number-1]
    return f"{row.lower()}/pppppppp/8/8/8/8/PPPPPPPP/{row} w"

def number(variant,start):
    """The setup number of a shuffled start, or None for classical and other positions."""
    if start==VARIANTS[variant].setup: return None
    row=start.split()[0].split("/")[-1]
    rows=arrangements(variant)
    return rows.index(row)+1 if row in rows and position(variant,rows.index(row)+1)==start else None
