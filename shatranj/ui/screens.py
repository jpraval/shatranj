"""Screens methods of the App."""
import time
import pygame as pg
from .. import theme as th
from ..engine import VARIANTS
from ..ai import LEVELS
HELP={
 "Origins":"Chaturanga ('four divisions' of an army) is an early Indian ancestor of chess. It passed to Sasanian Persia as chatrang, and after the Arab conquest became shatranj.",
 "Pieces":"Shah/Raja: one step any way. Firzan/Mantri: one diagonal step. Fil/Gaja: leaps two diagonally. Rukh/Ratha: slides straight. Faras/Ashva: knight. Baidaq/Padati: one forward, captures diagonally, becomes Firzan/Mantri.",
 "Winning":"Checkmate, or bare the enemy king (in Shatranj it is a draw if the bared king can bare yours at once; in Chaturanga whoever bares first wins). Stalemate: in this Shatranj profile the stalemating side wins; in this reconstructed Chaturanga the stalemated side wins (a configurable reading of a report attributed to al-Adli, not settled fact).",
 "Unlike modern chess":"No castling, double pawn step or en passant. Repetition and move-limit draws are optional modern safeguards.",
 "Uncertainty":"Early Indian rules are not fully known, above all the elephant's move. This two-player Chaturanga is a reconstruction. Sources are listed below.",
 "Sources":"en.wikipedia.org/wiki/Chaturanga and /wiki/Shatranj; chessvariants.org/historic.dir/chaturanga.html; H. J. R. Murray, A History of Chess (1913), pp. 57-61 checked directly for the Indian rules."}

class Screens:
    def draw(self):
        old=self.c.copy() if self.scene!=self.shown and hasattr(self,"c") else None
        if old: self.fade=(old,time.time()); self.shown=self.scene
        self.rescale(); self.buttons=[]; self.tip=None; k=self.k
        if self.scene=="menu": self.draw_menu()
        elif self.scene=="settings": self.draw_settings()
        elif self.scene=="learn": self.draw_learn()
        elif self.scene=="help":
            self.c.blit(self.paper,(0,0)); self.ornament((18,18,964,664),22)
            y=24
            for head,body in HELP.items():
                self.text(head,90,y,th.RED,self.head); y+=26; line=""
                for w in body.split()+[None]:
                    if w is None or self.f.size(line+w)[0]>760*k:
                        self.text(line,90,y); y+=21; line=""
                    if w: line+=w+" "
                y+=5
            self.button("Back",(340,636,120,38),lambda:self.go("menu"))
            self.button("Practise the moves",(480,636,220,38),self.learn)
        else: self.draw_game(); self.draw_overlays(); self.draw_assist(); self.draw_victory()
        self.draw_confirm()
        if self.tip:
            t,x,y=self.tip; w=self.f.size(t)[0]/k+18; box=(min(x-w/2,990-w),max(4,y),w,24)
            pg.draw.rect(self.c,th.PARCH,self.R(box)); self.rule(box); self.text(t,box[0]+9,box[1]-1)
        if self.fade:
            old,since=self.fade; left=1-(time.time()-since)/.3
            if left>0 and old.get_size()==self.c.get_size(): old.set_alpha(int(255*left)); self.c.blit(old,(0,0))
            else: self.fade=None
        self.win.fill(th.WORLDS[self.world][0]); self.win.blit(self.c,self.view[:2]); pg.display.flip()

    def draw_menu(self):
        c=self.c; c.blit(self.night,(0,0))
        for box in ((40,30,440,640),(520,30,440,640)):
            c.blit(self.paper,self.P(*box[:2]),self.R(box)); self.ornament(box)
        self.text("SHATRANJ",260,48,th.INK,self.big,True); self.text("The royal game",260,118,th.RED,self.head,True)
        self.divider(260,156,150)
        kept=self.saved() is not None
        self.button("New game",(70,184,186 if kept else 380,60),self.fresh,"play")
        if kept: self.button("Continue",(264,184,186,60),self.resume,"redo")
        mode={True:f"You vs computer, {self.level}, as "+("White" if self.human==1 else "Black"),
              False:"Two players","watch":f"{self.level} vs {self.level2}"}[self.vs_ai]
        self.text(mode,260,254,th.INK,self.f,True)
        for n,(ic,label,fn) in enumerate((("crown","Puzzles",self.start_puzzle),("bulb","Learn the pieces",self.learn),
                ("menu","Settings",lambda:self.go("settings")),("book","History",lambda:self.go("help")),
                ("exit","Exit",lambda:setattr(self,"run",False)))):
            self.button(label,(70,306+n*66,380,50),fn,ic)
        title=VARIANTS[self.variant].title.split(" (")[0]
        self.button(title,(560,48,360,42),lambda:self.cycle("variant",VARIANTS),"flip","Change variant")
        self.divider(740,104,150)
        self.rule((550,126,380,380),th.WALNUT,6); self.rule((550,126,380,380),th.GOLD,2)
        for y,row in enumerate((self.setup_position() or VARIANTS[self.variant].setup).split()[0].split("/")):
            row="".join("."*int(q) if q.isdigit() else q for q in row)
            for x,q in enumerate(row):
                at=(556+x*46,132+y*46)
                c.blit(self.tiles[(x+y+1)%2][x],self.P(*at),self.R((0,0,46,46)))
                if q!=".": c.blit(pg.transform.smoothscale(self.art[q.upper(),1 if q.isupper() else -1],self.P(46,46)),self.P(*at))
        shat=self.variant=="shatranj"
        for n,line in enumerate(("The Persian and Arabic game" if shat else "A reconstruction of the Indian ancestor",
                "Win by checkmate, stalemate or bare king" if shat else "A stalemated player wins",
                "A bare-back reply draws" if shat else "Whoever bares a king first wins")):
            self.text(line,740,528+n*30,th.RED if n==0 else th.INK,self.f,True)
        if self.setup=="Shuffled":
            self.button(f"Position {self.shuffle_no}: reshuffle",(590,620,300,36),
                        lambda:(self.reshuffle(),setattr(self,"typed","")),"restart")
        elif self.vs_ai is True: self.text(self.record_line(),740,628,th.INK,self.small,True)
    def draw_settings(self):
        self.c.blit(self.paper,(0,0)); self.ornament((18,18,964,664),22)
        self.text("Settings",500,44,th.INK,self.big,True); self.divider(500,122,180)
        self.text("The game",290,150,th.RED,self.head,True); self.text("Look and help",710,150,th.RED,self.head,True)
        onoff=lambda v:"On" if v else "Off"
        flip=lambda a:lambda:setattr(self,a,not getattr(self,a))
        watch=self.vs_ai=="watch"
        game=[("person","Mode: "+{True:"You vs computer",False:"Two players","watch":"Computer vs computer"}[self.vs_ai],
                  lambda:self.cycle("vs_ai",[True,False,"watch"])),
              ("level",("White level: " if watch else "Difficulty: ")+self.level,lambda:self.cycle("level",LEVELS)),
              ("level","Black level: "+self.level2,lambda:self.cycle("level2",LEVELS)) if watch else
                  ("side","You play: "+("White" if self.human==1 else "Black"),lambda:self.cycle("human",[1,-1])),
              ("clock","Time each: "+self.limit,lambda:self.cycle("limit",["No limit","5 min","10 min","30 min","3 min +2s","5 min +3s","10 min +5s"])),
              ("restart","Setup: "+self.setup,lambda:(self.cycle("setup",["Classical","Shuffled"]),setattr(self,"typed",""))),
              ("shield","Draw safeguards: "+onoff(self.safe),flip("safe"))]
        look=[("crown","Pieces: "+self.style,self.restyle),("shield","Danger markers: "+onoff(self.danger),flip("danger")),
              ("level","Computer analysis: "+onoff(self.analysis),flip("analysis"))]
        for x,items in ((100,game),(520,look)):
            for n,(ic,label,fn) in enumerate(items): self.button(label,(x,196+n*62,380,46),fn,ic)
        self.button("Done",(400,606,200,46),lambda:self.go("menu"))
