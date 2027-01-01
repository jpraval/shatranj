"""Player aids: auto-save, confirmation, hints and move previews."""
import json, threading
import pygame as pg
from .. import theme as th, puzzles as pz
from ..ai import choose
from ..engine import Game, legal, color

class Assist:
    # ---- auto-save: a file on the desktop, localStorage in a browser (which outlives the tab)
    def store(self,text=None,key="shatranj"):
        """Write the auto-save; an empty string removes it."""
        try:
            if self.web:
                from platform import window
                window.localStorage.setItem(key,text)
            elif text: self.path(key).write_text(text)
            else: self.path(key).unlink(missing_ok=True)
        except Exception: pass                     # never let saving stop the game
    def path(self,key): return self.auto if key=="shatranj" else self.auto.with_name(f".shatranj_{key}.json")
    def saved(self,key="shatranj"):
        try:
            if self.web:
                from platform import window
                return str(window.localStorage.getItem(key) or "").strip("null") or None
            return self.path(key).read_text() or None
        except Exception: return None
    def snapshot(self):
        d=json.loads(self.game.to_json())
        d.update(used=[self.used[1],self.used[-1]],limit=self.limit,flag=self.flag,
                 puzzle=self.puzzle["title"] if self.puzzle else None,
                 mode=self.vs_ai,human=self.human,level=self.level,level2=self.level2)
        return json.dumps(d)
    def autosave(self):
        state=(id(self.game),len(self.game.history),bool(self.over()))
        if self.scene!="play" or self.puzzle or state==self.stored: return
        self.stored=state
        if self.game.history: self.store("" if self.over() else self.snapshot())
    def resume(self):
        text=self.saved()
        if text: self.load(text); self.go("play")
    # ---- confirmation before an unfinished game is thrown away
    def guard(self,action,unfinished=None):
        if unfinished is None: unfinished=bool(self.game.history) and not self.over()
        if unfinished: self.ask=action
        else: action()
    def fresh(self):
        def start(): self.puzzle=None; self.store(""); self.new(); self.go("play")
        self.guard(start,self.saved() is not None)
    def confirm(self):
        action,self.ask=self.ask,None
        self.store(""); self.stored=None   # an abandoned game must not come back under Continue
        action()
    def draw_confirm(self):
        if not self.ask: return
        shade=pg.Surface(self.c.get_size(),pg.SRCALPHA); shade.fill((10,6,4,150)); self.c.blit(shade,(0,0))
        box=(290,260,420,180); self.c.blit(self.paper,self.P(290,260),self.R(box)); self.ornament(box)
        self.text("Abandon this game?",500,286,th.INK,self.head,True)
        self.text("The unfinished game will be lost.",500,326,th.RED,self.f,True)
        self.buttons=[]; self.tip=None            # only these two can be pressed
        self.button("Keep playing",(320,376,170,42),lambda:setattr(self,"ask",None))
        self.button("Abandon",(510,376,170,42),self.confirm)
    # ---- hint and move preview
    def ask_hint(self):
        if self.over() or self.computer_turn() or self.thinking: return
        g=self.game; token=self.token; ply=len(g.history)
        if self.puzzle:
            move=pz.solve(g,self.left); self.hint=(ply,move) if move else None; return
        copy=Game.from_json(g.to_json())
        def work():
            move=choose(copy,"Hard")
            if token==self.token and move: self.hint=(ply,move)
        if self.web: self.job=work
        else: threading.Thread(target=work,daemon=True).start()
    def draw_assist(self):
        if self.over() or self.ask: return
        g=self.game; idx=lambda s:ord(s[0])-97+8*(int(s[1])-1)
        if self.hint and self.hint[0]==len(g.history):
            a,b=(self.square(idx(self.hint[1][i:i+2])) for i in (0,2))
            for r in (a,b): self.rule(r,th.WORLDS[self.world][5],5,8)
            pg.draw.line(self.c,(255,214,90),self.P(*a.center),self.P(*b.center),round(5*self.k))
            pg.draw.circle(self.c,(255,214,90),self.P(*b.center),round(11*self.k))
        if self.sel is not None or self.anim: return
        x,y,k=self.view; m=pg.mouse.get_pos(); at=((m[0]-x)/k,(m[1]-y)/k)
        for s in range(64):
            if g.board[s]!="." and self.square(s).collidepoint(at):
                side=color(g.board[s]); ink=(255,214,90) if side==g.turn else (214,52,40)
                for a,t in legal(g.board,side):     # for the opponent: where it could go on its turn
                    if a==s: pg.draw.circle(self.c,ink,self.P(*self.square(t).center),round(15*self.k),max(2,round(3*self.k)))
