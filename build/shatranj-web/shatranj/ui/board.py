"""BoardView methods of the App."""
import time
import pygame as pg
from .. import theme as th
from ..engine import in_check, color

class BoardView:
    def draw_game(self):
        g=self.game; b=g.board; end=self.over(); legal=[] if end else g.legal_moves(); c=self.c; k=self.k
        idx=lambda s:ord(s[0])-97+8*(int(s[1])-1)
        moves=g.moves_played(); last=[idx(moves[-1][:2]),idx(moves[-1][2:])] if moves else []
        if len(moves)==self.seen+1:
            took=g.history[-1][5]!="."; snd=self.thud if took else self.knock
            if snd: snd.play()
            self.anim=(*last,time.time())
        self.seen=len(moves)
        if self.anim and (time.time()-self.anim[2]>.25 or not moves): self.anim=None
        c.blit(self.night,(0,0)); c.blit(self.frame,self.P(22,32)); self.rule((22,32,636,636),th.GOLD,3); self.rule((36,46,608,608),th.GOLD,2)
        for i in range(64):
            r=self.square(i); light=(i%8+i//8)%2
            c.blit(self.tiles[light][(i*5)%8],self.P(r.x,r.y),self.R((0,0,75,75)))
            if i in last or i==self.sel:
                glow=pg.Surface(self.P(75,75),pg.SRCALPHA); glow.fill((255,206,90,110 if i==self.sel else 60)); c.blit(glow,self.P(r.x,r.y))
            if b[i] in "Kk" and color(b[i])==g.turn and in_check(b,g.turn): self.rule(r,th.RED,6)
        for i in range(64):
            r=self.square(i)
            if b[i]!="." and not (self.anim and i==self.anim[1]): self.piece(b[i],r.x,r.y-2)
            if self.sel is not None and any(idx(m[:2])==self.sel and idx(m[2:])==i for m in legal):
                if b[i]!=".": pg.draw.circle(c,th.RED,self.P(*r.center),round(35*k),max(2,round(4*k)))
                else: th.star(c,th.LAPIS,self.P(*r.center),round(10*k),0)
        if self.anim:
            a,z,t0=self.anim; t=min(1,(time.time()-t0)/.22); t=t*t*(3-2*t); p,q=self.square(a),self.square(z)
            self.piece(b[z],p.x+(q.x-p.x)*t,p.y+(q.y-p.y)*t-2-14*t*(1-t))
        for n in range(8):
            self.text("abcdefgh"[7-n if self.flip else n],77+n*75,652,th.GOLD,self.tiny,True)
            self.text(str(n+1 if self.flip else 8-n),29,77+n*75,th.GOLD,self.tiny,True)
        self.draw_panel(end,moves,idx)
