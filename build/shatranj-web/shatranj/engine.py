"""Pure rules engine (no Pygame). Board: 64 chars, a1=0; uppercase = white."""
from dataclasses import dataclass
from collections import Counter
import json

@dataclass(frozen=True)
class Variant:
    title: str; setup: str; stalemate_wins_for: str; names: dict
    counter_bare: bool=True   # may a bared king draw by baring back at once?

# Modern safeguard, not a historical rule: 50 moves by each side (counted in half-moves).
MODERN_FIFTY_MOVE_RULE = 100
# Chaturanga is a reconstruction: its "stalemated player wins" setting is a
# configurable reading of a report attributed to al-Adli, not settled fact.
VARIANTS = {
 "shatranj": Variant("Shatranj", "rnbfkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBFKBNR w", "stalemater",
   dict(K="Shah",F="Firzan",R="Rukh",B="Fil",N="Faras",P="Baidaq")),
 "chaturanga": Variant("Chaturanga (reconstruction)", "rnbfkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBFKBNR w", "stalemated",
   dict(K="Raja",F="Mantri",R="Ratha",B="Gaja",N="Ashva",P="Padati"),
   counter_bare=False)}   # Indian rule: whoever bares first wins (Murray p. 61)
# Other reported elephant moves, as their own piece letters:
# E = one diagonal step or one step forward (reported by al-Biruni); H = two squares straight, leaping.
for _key,_piece,_title in (("chaturanga_forward","E","Chaturanga: forward Gaja"),
                           ("chaturanga_straight","H","Chaturanga: straight Gaja")):
    _base=VARIANTS["chaturanga"]; _e=_piece.lower()
    VARIANTS[_key]=Variant(_title,_base.setup.replace("B",_piece).replace("b",_e),_base.stalemate_wins_for,
                           {**_base.names,_piece:"Gaja"},_base.counter_bare)
# Al-Adli: the straight-leaping elephant starts in the corner, the chariot beside it (Murray pp. 57, 60).
from dataclasses import replace
VARIANTS["chaturanga_straight"]=replace(VARIANTS["chaturanga_straight"],setup="hnrfkrnh/pppppppp/8/8/8/8/PPPPPPPP/HNRFKRNH w")
ORTH=[(1,0),(-1,0),(0,1),(0,-1)]; DIAG=[(1,1),(1,-1),(-1,1),(-1,-1)]
KNIGHT=[(1,2),(2,1),(-1,2),(-2,1),(1,-2),(2,-1),(-1,-2),(-2,-1)]
LEAP={"K":ORTH+DIAG,"F":DIAG,"B":[(2*a,2*b) for a,b in DIAG],"N":KNIGHT,
      "E":DIAG,"H":[(2*a,2*b) for a,b in ORTH]}
def table(d):
    return [[(s//8+r)*8+s%8+f for f,r in d if 0<=s%8+f<8 and 0<=s//8+r<8] for s in range(64)]
T={k:table(v) for k,v in LEAP.items()}
RAYS=[[[ (s//8+r*i)*8+s%8+f*i for i in range(1,8) if 0<=s%8+f*i<8 and 0<=s//8+r*i<8] for f,r in ORTH] for s in range(64)]
PAWN={c:table([(-1,c),(1,c)]) for c in (1,-1)}
FORWARD={c:table([(0,c)]) for c in (1,-1)}

def name(s): return "abcdefgh"[s%8]+str(s//8+1)
def color(p): return 1 if p.isupper() else -1

def pseudo(b,turn):
    for s,p in enumerate(b):
        if p=="." or color(p)!=turn: continue
        k=p.upper()
        if k=="R":
            for ray in RAYS[s]:
                for t in ray:
                    if b[t]=="." or color(b[t])!=turn: yield s,t
                    if b[t]!=".": break
        elif k=="P":
            t=s+8*turn
            if 0<=t<64 and b[t]==".": yield s,t
            for t in PAWN[turn][s]:
                if b[t]!="." and color(b[t])!=turn: yield s,t
        else:
            for t in T[k][s]+(FORWARD[turn][s] if k=="E" else []):
                if b[t]=="." or color(b[t])!=turn: yield s,t

def attacked(b,sq,by):
    own=(lambda k:k) if by==1 else str.lower
    for k in "KFBNEH":
        if any(b[t]==own(k) for t in T[k][sq]): return True
    if any(b[t]==own("P") for t in PAWN[-by][sq]): return True
    if any(b[t]==own("E") for t in FORWARD[-by][sq]): return True
    for ray in RAYS[sq]:
        for t in ray:
            if b[t]!=".":
                if b[t]==own("R"): return True
                break
    return False

def in_check(b,turn): return attacked(b,b.index("K" if turn==1 else "k"),-turn)

def apply(b,s,t):
    old=(b[s],b[t]); p=b[s]
    if p in "Pp" and t//8 in (0,7): p="F" if p=="P" else "f"
    b[t],b[s]=p,"."
    return old
def revert(b,s,t,old): b[s],b[t]=old

def legal(b,turn):
    out=[]
    for s,t in pseudo(b,turn):
        old=apply(b,s,t)
        if not in_check(b,turn): out.append((s,t))
        revert(b,s,t,old)
    return out

def bare(b,c): return sum(p!="." and color(p)==c for p in b)==1

def outcome(v,b,turn,moves):
    """(winner 1/-1/0, reason) or None. `turn` is the side to move."""
    if not moves:
        if in_check(b,turn): return -turn,"checkmate"
        return (-turn if v.stalemate_wins_for=="stalemater" else turn),"stalemate"
    me,them=bare(b,turn),bare(b,-turn)
    if me and them: return 0,"both kings bare"
    if them: return turn,"bare king"
    if me:
        if not v.counter_bare: return -turn,"bare king"
        for s,t in moves:
            old=apply(b,s,t); can=bare(b,-turn); revert(b,s,t,old)
            if can: return None
        return -turn,"bare king"
    return None

class Game:
    def __init__(self,variant="shatranj",position=None,modern_draws=False):
        self.key=variant; self.variant=VARIANTS[variant]; self.modern_draws=modern_draws
        self.start=position or self.variant.setup
        self.load_position(self.start)
    def load_position(self,text):
        rows,side=text.split()
        rows=rows.split("/")
        if len(rows)!=8 or side not in ("w","b"): raise ValueError("bad position")
        b=[]
        for row in reversed(rows):
            r="".join("."*int(c) if c.isdigit() else c for c in row)
            if len(r)!=8 or set(r)-set(".KFRBNPEHkfrbnpeh"): raise ValueError("bad rank")
            b+=r
        turn=1 if side=="w" else -1
        if b.count("K")!=1 or b.count("k")!=1 or in_check(b,-turn): raise ValueError("illegal position")
        self.start=text; self.board=b; self.turn=turn
        self.history=[]; self.redo_stack=[]; self.quiet=0
    def position(self):
        rows=[]
        for r in range(7,-1,-1):
            s="".join(self.board[r*8:r*8+8])
            for n in range(8,0,-1): s=s.replace("."*n,str(n))
            rows.append(s)
        return "/".join(rows)+(" w" if self.turn==1 else " b")
    def _moves(self): return legal(self.board,self.turn)
    def legal_moves(self):
        return [] if self.status() else [name(s)+name(t) for s,t in self._moves()]
    def make_move(self,text):
        if text not in self.legal_moves(): raise ValueError("illegal move: "+text)
        s,t=(ord(text[i])-97+8*(int(text[i+1])-1) for i in (0,2))
        self.history.append((self.board[:],self.turn,self.quiet,self.position(),text,self.board[t]))
        quiet=self.board[t]=="." and self.board[s] not in "Pp"
        apply(self.board,s,t); self.turn*=-1; self.quiet=self.quiet+1 if quiet else 0
        self.redo_stack.clear()
    def undo(self):
        if not self.history: return False
        self.board,self.turn,self.quiet,_,text,_=self.history.pop()
        self.redo_stack.append(text); return True
    def redo(self):
        if not self.redo_stack: return False
        rest=self.redo_stack[:-1]; self.make_move(self.redo_stack[-1]); self.redo_stack=rest; return True
    def status(self):
        o=outcome(self.variant,self.board,self.turn,self._moves())
        if o is None and self.modern_draws:
            if Counter(h[3] for h in self.history)[self.position()]>=2: o=(0,"repetition (modern safeguard)")
            elif self.quiet>=MODERN_FIFTY_MOVE_RULE: o=(0,"50-move rule (modern safeguard)")
        return o
    def moves_played(self): return [h[4] for h in self.history]
    def captured(self): return [h[5] for h in self.history if h[5]!="."]
    def to_json(self):
        return json.dumps(dict(variant=self.key,start=self.start,moves=self.moves_played(),modern_draws=self.modern_draws))
    @classmethod
    def from_json(cls,text):
        d=json.loads(text); g=cls(d["variant"],d["start"],d["modern_draws"])
        for m in d["moves"]: g.make_move(m)
        return g
