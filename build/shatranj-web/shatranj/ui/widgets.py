"""Widgets methods of the App."""
import pygame as pg
from .. import theme as th
from ..engine import color

class Widgets:
    def P(self,x,y): return (round(x*self.k),round(y*self.k))
    def R(self,r): return pg.Rect(self.P(r[0],r[1]),self.P(r[2],r[3]))
    def rescale(self):
        w,h=self.win.get_size(); k=min(w/1000,h/700)
        self.view=((w-int(1000*k))//2,(h-int(700*k))//2,k)
        key=self.game.key if self.scene=="play" else self.variant
        world="shatranj" if key=="shatranj" else "chaturanga"
        if k==self.k and world==self.world: return
        self.world=world; back,motif,dark,light,frame,_=th.WORLDS[world]
        self.k=k; self.icons={}; size=self.P(1000,700); self.c=pg.Surface(size)
        self.f=th.font(round(19*k)); self.small=th.font(round(15*k)); self.tiny=th.font(round(11*k),True)
        self.head=th.font(round(22*k),True); self.big=th.font(round(54*k),True)
        self.paper=th.parchment(*size); self.night=pg.Surface(size); self.night.fill(back)
        for x in range(0,1001,100):
            for y in range(0,701,100): (th.star if world=="shatranj" else th.lotus)(self.night,motif,self.P(x,y),round(34*k))
        self.frame=th.wood(*self.P(636,636),frame,1)
        side=round(75*k)+1
        if self.style=="Royal": dark,light,frame=(98,56,32),(228,208,168),(58,31,18)   # teak and ivory
        self.tiles=[[th.wood(side,side,c,i*3+n) for i in range(8)] for n,c in enumerate((dark,light))]
        if self.style=="Royal":
            self.frame=th.wood(*self.P(636,636),frame,1)
            for row in self.tiles:
                for tile in row: pg.draw.rect(tile,(176,138,70),tile.get_rect().inflate(-round(7*k),-round(7*k)),1)
        draw={"Royal":th.royal,"Sculpted":lambda x,w,s:th.figure(x,w,s,True),"Figurative":th.figure,"Abstract":th.piece,"Battle":lambda x,w,s:th.royal(x,w,s,"war_"),
              "Procession":lambda x,w,s:th.figure(x,w,s,True,th.PROCESSION),
              "Staunton":lambda x,w,s:th.figure(x,w,s,True,th.STAUNTON)}[self.style]
        self.art={(x,c):draw(x,c==1,round(75*k)) for x in "KFRBNP" for c in (1,-1)}
        for c in (1,-1): self.art["E",c]=self.art["H",c]=self.art["B",c]
    def text(self,s,x,y,col=th.INK,font=None,center=False):
        t=(font or self.f).render(s,True,col); at=self.P(x,y)
        self.c.blit(t,t.get_rect(midtop=at) if center else at)
    def rule(self,box,col=th.GOLD,w=1,radius=0):
        pg.draw.rect(self.c,col,self.R(box),max(1,round(w*self.k)),border_radius=round(radius*self.k))
    def ornament(self,box,size=16):
        """Manuscript frame: double rule with a medallion at each corner."""
        x,y,w,h=box; accent=th.WORLDS[self.world][5]; motif=th.star if self.world=="shatranj" else th.lotus
        self.rule(box,th.GOLD,3); self.rule((x+7,y+7,w-14,h-14),accent,1)
        for at in ((x,y),(x+w,y),(x,y+h),(x+w,y+h)):
            pg.draw.circle(self.c,th.WALNUT,self.P(*at),round(size*.7*self.k))
            motif(self.c,th.GOLD,self.P(*at),round(size*.6*self.k),max(1,round(self.k)))
    def divider(self,x,y,half):
        pg.draw.line(self.c,th.GOLD,self.P(x-half,y),self.P(x+half,y),max(1,round(2*self.k)))
        (th.star if self.world=="shatranj" else th.lotus)(self.c,th.WORLDS[self.world][5],self.P(x,y),round(10*self.k),2)
    def button(self,label,box,fn,icon=None,tip=None,col=None):
        r=pg.Rect(box); x,y,k=self.view; m=pg.mouse.get_pos(); over=r.collidepoint(((m[0]-x)/k,(m[1]-y)/k))
        pg.draw.rect(self.c,(108,68,40) if over else th.WALNUT,self.R(r),border_radius=round(7*self.k))
        self.rule(r,th.GOLD,2 if over else 1,7)
        if icon:
            n=round(min(26,r.h-12)*self.k)
            if (icon,n) not in self.icons: self.icons[icon,n]=th.icon(icon,n)
            at=(r.x+(18 if r.w<200 else 22),r.centery) if label else r.center
            self.c.blit(self.icons[icon,n],self.icons[icon,n].get_rect(center=self.P(*at)))
        if label:
            t=self.f.render(label,True,th.IVORY); self.c.blit(t,t.get_rect(center=self.P(r.centerx+(13 if icon and r.w<200 else 0),r.centery)))
        if tip and over: self.tip=(tip,r.centerx,r.y-26)
        self.buttons.append((r,fn))
    def square(self,i):
        f,r=i%8,i//8
        if self.flip: f,r=7-f,7-r
        return pg.Rect(40+f*75,50+(7-r)*75,75,75)
    def piece(self,p,x,y):
        art=self.art[p.upper(),color(p)]
        self.c.blit(art,self.P(x,y))
