"""Negamax, alpha-beta, iterative deepening, transposition table."""
import time
from .engine import MODERN_FIFTY_MOVE_RULE,pseudo,apply,revert,legal,outcome,name,color,VARIANTS

# Hand-chosen heuristics, not empirically tuned. The variants move identically, so they start equal.
VALUES={v:dict(K=0,F=180,B=130,N=400,R=600,P=100) for v in VARIANTS}
for _v in VALUES.values(): _v.update(E=_v["B"],H=_v["B"])
LEVELS={"Beginner":(1,None),"Easy":(2,None),"Normal":(3,None),"Hard":(4,None),"Expert":(30,5.0)}
MATE=100000
class Timeout(Exception): pass

def evaluate(vals,b,turn,mobility=0):
    # optional mobility term: difference in available (pseudo-legal) moves
    score=mobility*(sum(1 for _ in pseudo(b,1))-sum(1 for _ in pseudo(b,-1))) if mobility else 0
    material={c:sum(vals[p.upper()] for p in b if p!="." and color(p)==c) for c in (1,-1)}
    for s,p in enumerate(b):
        if p==".": continue
        c,k=color(p),p.upper(); f,r=s%8,s//8
        centre=14-int(abs(2*f-7)+abs(2*r-7))
        v=vals[k]
        if k=="P": v+=8*(r-1 if c==1 else 6-r)
        elif k in "NFBEH": v+=4*centre
        elif k=="K":
            # shelter early, centralise in the endgame
            v+=3*centre if material[-c]<1500 else -3*centre
        score+=c*v
    # a lone or nearly lone army is in danger under the bare-king rule
    for c in (1,-1):
        n=sum(p!="." and color(p)==c for p in b)
        if n<5: score-=c*(5-n)*80
    return score*turn

def choose(game,level="Normal",report=None,values=None,mobility=4):
    """report(dict) is called after each depth; score is in centipawns from White's side."""
    depth_max,limit=LEVELS[level]
    b=game.board[:]; v=game.variant; vals=values or VALUES[game.key]; tt={}
    # positions already seen; returning to one is scored as a draw when safeguards are on
    seen={("".join(h[0]),h[1]) for h in game.history} if game.modern_draws else set()
    path=set()
    start=time.monotonic(); nodes=0
    deadline=time.monotonic()+limit if limit else None
    def order(moves,best):
        return sorted(moves,key=lambda m:(m!=best, -(vals.get(b[m[1]].upper(),0)*10-vals[b[m[0]].upper()]) if b[m[1]]!="." else 1))
    def search(turn,depth,alpha,beta,ply,quiet):
        nonlocal nodes; nodes+=1
        if deadline and time.monotonic()>deadline: raise Timeout
        if ply and game.modern_draws:
            here=("".join(b),turn)
            if here in seen or here in path: return 0,None
        moves=legal(b,turn)
        o=outcome(v,b,turn,moves)
        if o: return o[0]*turn*(MATE-ply),None
        limit=MODERN_FIFTY_MOVE_RULE if game.modern_draws else 0
        if limit and ply and quiet>=limit: return 0,None
        if depth==0:
            score=evaluate(vals,b,turn,mobility)
            # an advantage fades as the draw nears, so the stronger side pushes a pawn or captures
            if limit and quiet>limit//2: score=score*(limit-quiet)//(limit//2)
            return score,None
        key=("".join(b),turn,quiet if quiet>60 else 0); hit=tt.get(key); best=None
        if hit:
            d,score,flag,best=hit
            if d>=depth and ply and abs(score)<MATE-100 and (flag==0 or flag==1 and score>=beta or flag==-1 and score<=alpha):
                return score,best
        a0=alpha; top=-10*MATE; path.add(key)
        for s,t in order(moves,best):
            after=0 if b[t]!="." or b[s] in "Pp" else quiet+1
            old=apply(b,s,t)
            try: score=-search(-turn,depth-1,-beta,-alpha,ply+1,after)[0]
            finally: revert(b,s,t,old)
            if score>top: top,best=score,(s,t)
            alpha=max(alpha,score)
            if alpha>=beta: break
        path.discard(key)
        tt[key]=(depth,top,1 if top>=beta else -1 if top<=a0 else 0,best)
        return top,best
    def line(first,length):
        # expected continuation, read back from the transposition table
        copy=b[:]; turn=game.turn; m=first; out=[]
        while m and len(out)<length and m in legal(copy,turn):
            out.append(name(m[0])+name(m[1])); apply(copy,*m); turn=-turn
            hit=tt.get(("".join(copy),turn,0)); m=hit[3] if hit else None
        return out
    moves=game.legal_moves()
    if not moves: return None
    result=moves[0]
    for d in range(1,depth_max+1):
        try: score,m=search(game.turn,d,-10*MATE,10*MATE,0,game.quiet)
        except Timeout: break  # path is rebuilt on the next call
        result=name(m[0])+name(m[1])
        if report: report(dict(depth=d,score=score*game.turn,nodes=nodes,seconds=time.monotonic()-start,pv=line(m,d)))
        if abs(score)>MATE-100: break
    return result
