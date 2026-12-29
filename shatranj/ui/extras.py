"""Drag and drop, danger markers, record, game review and piece practice."""
import json, threading, time
import pygame as pg
from .. import theme as th
from ..ai import choose
from ..engine import Game, attacked, color

def sq(i): return "abcdefgh"[i%8]+str(i//8+1)

class Extras:
    def point(self,pos=None):
        x,y,k=self.view; m=pos or pg.mouse.get_pos(); return ((m[0]-x)/k,(m[1]-y)/k)
    def under(self,pos=None):
        return next((i for i in range(64) if self.square(i).collidepoint(self.point(pos))),None)
    def release(self,pos):
        i=self.under(pos); self.drag=False
        if self.scene=="play" and not self.ask and self.sel is not None and i is not None and i!=self.sel:
            if sq(self.sel)+sq(i) in self.game.legal_moves(): self.skip=True; self.click(pos)
    def draw_overlays(self):
        g=self.game; b=g.board
        if self.over(): return
        if self.danger and not self.computer_turn():
            for s,p in enumerate(b):
                if p!="." and color(p)==g.turn and p not in "Kk" and attacked(b,s,-g.turn) and not attacked(b,s,g.turn):
                    r=self.square(s); pg.draw.circle(self.c,th.RED,self.P(r.x+12,r.y+12),round(9*self.k))
                    self.text("!",r.x+12,r.y+2,th.IVORY,self.small,True)
        if self.drag and self.sel is not None and pg.mouse.get_pressed()[0]:
            x,y=self.point(); self.piece(b[self.sel],x-37,y-45)
    # ---- record against the computer
    def record(self):
        try: return json.loads(self.saved("record") or "{}")
        except ValueError: return {}
    def note_result(self):
        end=self.over(); g=self.game
        if not end or self.scene!="play" or id(g) in self.counted: return
        self.counted.add(id(g))
        if self.puzzle:
            if end[0]==1: data=self.record(); data.setdefault("solved",{})[self.puzzle["title"]]=1; self.store(json.dumps(data),"record")
        elif self.vs_ai is True and g.history:
            data=self.record(); row=data.setdefault(f"{g.key}/{self.level}",[0,0,0])
            row[1 if end[0]==0 else 0 if end[0]==self.human else 2]+=1
            self.store(json.dumps(data),"record")
    def record_line(self):
        w,d,l=self.record().get(f"{self.variant}/{self.level}",[0,0,0])
        return f"Your record at {self.level}: {w} won, {d} drawn, {l} lost"
    # ---- review: compare each move with what a three-move search preferred
    def start_review(self):
        self.dismissed=True; self.marks={}; self.reviewing="Reviewing the game…"
        full=Game.from_json(self.game.to_json()); game=self.game
        def look(g,level):
            seen=[]; choose(g,level,seen.append)
            if seen: return seen[-1]["score"],seen[-1]["pv"][0]
            end=g.status(); return (end[0]*100000 if end else 0),None
        def work():
            played=full.moves_played(); replay=Game(full.key,full.start,full.modern_draws)
            for n,move in enumerate(played):
                if game is not self.game: return
                side=replay.turn
                if self.vs_ai is not True or side==self.human:
                    best,better=look(replay,"Normal"); replay.make_move(move); after,_=look(replay,"Easy")
                    if better and better!=move and (best-after)*side>150: self.marks[n]=better
                else: replay.make_move(move)
                self.reviewing=f"Reviewing move {n+1} of {len(played)}"
            self.reviewing=f"{len(self.marks)} mistakes marked with ?" if self.marks else "No clear mistakes found"
        if self.web: self.job=work
        else: threading.Thread(target=work,daemon=True).start()
    def review_text(self):
        ply=len(self.game.history)     # the move about to be played in the position shown
        if ply in self.marks: return f"Better here: {self.marks[ply][:2]}–{self.marks[ply][2:]}"
        return self.reviewing
    # ---- practice: click every square a piece can reach
    def learn(self,n=0):
        v=self.variant
        setup=Game(v).board; fil=next(p for p in setup if p in "BEH")
        self.lesson=n%6; kind=("K","F","R",fil,"N","P")[self.lesson]
        pos={"P":"7k/p7/8/2ppp3/3P4/8/P7/K7 w","K":"7k/p7/8/8/3K4/8/P7/8 w"}.get(kind,f"7k/p7/8/8/3{kind}4/8/P7/K7 w")
        self.drill=Game(v,pos); self.want={m[2:] for m in self.drill.legal_moves() if m[:2]=="d4"}
        self.found=set(); self.wrong=None; self.scene="learn"
    def draw_learn(self):
        c=self.c; c.blit(self.night,(0,0)); c.blit(self.frame,self.P(22,32)); self.flip=False
        for i in range(64):
            r=self.square(i); c.blit(self.tiles[(i%8+i//8)%2][i%8],self.P(r.x,r.y),self.R((0,0,75,75)))
            if self.drill.board[i]!=".": self.piece(self.drill.board[i],r.x,r.y-2)
            if sq(i) in self.found: th.star(c,(255,214,90),self.P(*r.center),round(16*self.k),0)
            if self.wrong and self.wrong[0]==i and time.time()-self.wrong[1]<.6: self.rule(r,th.RED,6)
        c.blit(self.paper,self.P(674,32),self.R((674,32,304,636))); self.ornament((674,32,304,636))
        kind=self.drill.board[27].upper(); done=self.found==self.want
        self.text(self.drill.variant.names[kind],826,70,th.INK,self.head,True)
        for n,line in enumerate(("Click every square it","can move to or capture on.",f"{len(self.found)} of {len(self.want)} found",
                "Well done!" if done else "")):
            self.text(line,826,130+n*34,th.RED if n==3 else th.INK,self.f,True)
        self.button("Next piece",(726,330,200,44),lambda:self.learn(self.lesson+1))
        self.button("Main menu",(726,390,200,44),lambda:self.go("menu"))
    def practise(self,pos):
        i=self.under(pos)
        if i is None: return
        if sq(i) in self.want: self.found.add(sq(i))
        else: self.wrong=(i,time.time())
