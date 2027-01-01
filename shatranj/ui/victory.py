"""The banner shown when a game ends."""
import time
import pygame as pg
from .. import theme as th
from ..explain import explain

class Victory:
    def draw_victory(self):
        end=self.over()
        if not end: self.ended=None; self.dismissed=False; return
        self.ended=self.ended or time.time()
        if self.dismissed or time.time()-self.ended<.8: return   # let the last move be seen
        before=self.c.copy(); left=1-(time.time()-self.ended-.8)/.35
        k=self.k; accent=th.WORLDS[self.world][5]; winner,reason=end
        shade=pg.Surface(self.P(608,608),pg.SRCALPHA); shade.fill((10,6,4,120)); self.c.blit(shade,self.P(36,46))
        box=(90,190,500,320)
        self.c.blit(self.paper,self.P(*box[:2]),self.R(box)); self.rule(box,th.GOLD,4); self.rule((100,200,480,300),accent,2)
        motif=th.star if self.world=="shatranj" else th.lotus
        for x,y in ((100,200),(580,200),(100,500),(580,500)):
            pg.draw.circle(self.c,th.WALNUT,self.P(x,y),round(20*k)); motif(self.c,th.GOLD,self.P(x,y),round(17*k),max(1,round(2*k)))
        motif(self.c,accent,self.P(340,250),round(30*k),max(2,round(3*k)))
        solved=self.puzzle and winner==1
        title="Puzzle solved" if solved else "A drawn game" if winner==0 else ("White" if winner==1 else "Black")+" is victorious"
        self.text(title,340,292,th.INK,self.head,True)
        by="by "+reason.split(" (")[0]+(f"  ({self.who(winner)})" if winner and not solved else "")
        self.text(by,340,326,th.RED,self.f,True)
        for n,line in enumerate(explain(self.game,winner,reason)): self.text(line,340,354+n*22,th.INK,self.small,True)
        self.text(f"{(len(self.game.history)+1)//2} moves",340,404,th.INK,self.small,True)
        first=("Next puzzle",self.start_puzzle) if solved else ("Play again",self.new)
        for n,(label,fn) in enumerate((first,("Review game",self.start_review),
                                       ("Main menu",lambda:(self.reset(),self.go("menu"))))):
            self.button(label,(118+n*152,436,140,40),fn)
        if left>0: before.set_alpha(int(255*left)); self.c.blit(before,(0,0))   # fade the banner in
