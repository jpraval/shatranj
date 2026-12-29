"""BoardView methods of the App."""
import time, math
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
            self.anim=(*last,time.time()-(.22 if self.skip else 0)); self.skip=False   # a dropped piece needs no slide
            if "+" in self.limit and not self.puzzle: self.used[-g.turn]-=int(self.limit.split("+")[1][:-1])
        self.seen=len(moves)
        if self.anim and (time.time()-self.anim[2]>.45 or not moves): self.anim=None
        c.blit(self.night,(0,0)); c.blit(self.frame,self.P(22,32)); self.rule((22,32,636,636),th.GOLD,3); self.rule((36,46,608,608),th.GOLD,2)
        for i in range(64):
            r=self.square(i); light=(i%8+i//8)%2
            c.blit(self.tiles[light][(i*5)%8],self.P(r.x,r.y),self.R((0,0,75,75)))
            if i in last or i==self.sel:
                wash=pg.Surface(self.P(75,75),pg.SRCALPHA); wash.fill((255,206,90,60)); c.blit(wash,self.P(r.x,r.y))
                if i==self.sel: c.blit(th.glow(round(84*k),(255,226,130),230),self.P(r.x-4,r.y-4))
            if b[i] in "Kk" and color(b[i])==g.turn and in_check(b,g.turn): 
                pulse=.5+.5*math.sin(time.time()*6)
                c.blit(th.glow(round((84+16*pulse)*k),(225,40,25),int(170+80*pulse)),self.P(r.x-4-8*pulse,r.y-4-8*pulse))
                self.rule(r,th.RED,3)
        for i in range(64):
            r=self.square(i)
            if b[i]!="." and not (self.drag and i==self.sel and pg.mouse.get_pressed()[0]) and not (self.anim and i==self.anim[1]):
                # pieces drop into place file by file when a game starts
                wait=max(0,min(1,1-(time.time()-self.born-(i%8)*.05)/.4))
                lift=4+2*math.sin(time.time()*5) if i==self.sel else 0   # the chosen piece hovers
                self.piece(b[i],r.x,r.y-2-45*wait*wait-lift)
            if self.sel is not None and any(idx(m[:2])==self.sel and idx(m[2:])==i for m in legal):
                if b[i]!=".": pg.draw.circle(c,th.RED,self.P(*r.center),round(35*k),max(2,round(4*k)))
                else:
                    mark=(236,190,70) if self.style=="Royal" else th.LAPIS
                    th.star(c,mark,self.P(*r.center),round(10*k),0)
        if self.anim:
            taken=g.history[-1][5]; age=time.time()-self.anim[2]
            if taken!="." and age<.4:
                ghost=self.art[taken.upper(),color(taken)].copy(); ghost.set_alpha(int(255*(1-age/.4)))
                q=self.square(self.anim[1]); c.blit(ghost,self.P(q.x,q.y-2-18*age/.4))
            a,z,t0=self.anim; t=min(1,(time.time()-t0)/.22); t=t*t*(3-2*t); p,q=self.square(a),self.square(z)
            self.piece(b[z],p.x+(q.x-p.x)*t,p.y+(q.y-p.y)*t-2-14*t*(1-t))
        for n in range(8):
            self.text("abcdefgh"[7-n if self.flip else n],77+n*75,652,th.GOLD,self.tiny,True)
            self.text(str(n+1 if self.flip else 8-n),29,77+n*75,th.GOLD,self.tiny,True)
        self.draw_panel(end,moves,idx)
