"""Screens methods of the App."""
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
        self.rescale(); self.buttons=[]; self.tip=None; k=self.k
        if self.scene=="menu":
            self.c.blit(self.night,(0,0))
            self.c.blit(self.paper,self.P(270,24),self.R((270,24,460,652))); self.rule((270,24,460,652),th.GOLD,3)
            self.rule((278,32,444,636))
            self.text("SHATRANJ",500,48,th.INK,self.big,True); self.text("The royal game",500,118,th.RED,self.head,True)
            for i,x in enumerate("RNBKFBNR"):
                self.c.blit(pg.transform.smoothscale(self.art[x,1 if i%2 else -1],self.P(46,46)),self.P(316+i*46,150))
            items=[("play","New game",lambda:(setattr(self,"puzzle",None),self.new(),self.go("play"))),
              ("crown","Puzzles",self.start_puzzle),
              ("crown","Variant: "+VARIANTS[self.variant].title.split(" (")[0],lambda:self.cycle("variant",VARIANTS)),
              ("level",("White level: " if self.vs_ai=="watch" else "Difficulty: ")+self.level,lambda:self.cycle("level",LEVELS)),
              ("person","Mode: "+{True:"You vs computer",False:"Two players",
                "watch":"Computer vs computer"}[self.vs_ai],lambda:self.cycle("vs_ai",[True,False,"watch"])),
              (("level","Black level: "+self.level2,lambda:self.cycle("level2",LEVELS)) if self.vs_ai=="watch" else
               ("side","You play: "+("White" if self.human==1 else "Black"),lambda:self.cycle("human",[1,-1]))),
              ("clock","Time each: "+self.limit,lambda:self.cycle("limit",["No limit","5 min","10 min","30 min"])),
              ("shield","Draw safeguards: "+("On" if self.safe else "Off"),lambda:self.cycle("safe",[True,False])),
              ("crown","Pieces: "+self.style,self.restyle),("book","Historical rules",lambda:self.go("help")),
              ("exit","Exit",lambda:setattr(self,"run",False))]
            for i,(ic,label,fn) in enumerate(items): self.button(label,(330,206+i*41,340,35),fn,ic)
        elif self.scene=="help":
            self.c.blit(self.paper,(0,0)); self.rule((14,14,972,672),th.GOLD,3)
            y=24
            for head,body in HELP.items():
                self.text(head,90,y,th.RED,self.head); y+=26; line=""
                for w in body.split()+[None]:
                    if w is None or self.f.size(line+w)[0]>760*k:
                        self.text(line,90,y); y+=21; line=""
                    if w: line+=w+" "
                y+=5
            self.button("Back",(440,636,120,38),lambda:self.go("menu"))
        else: self.draw_game(); self.draw_victory()
        if self.tip:
            t,x,y=self.tip; w=self.f.size(t)[0]/k+18; box=(min(x-w/2,990-w),max(4,y),w,24)
            pg.draw.rect(self.c,th.PARCH,self.R(box)); self.rule(box); self.text(t,box[0]+9,box[1]-1)
        self.win.fill(th.WORLDS[self.world][0]); self.win.blit(self.c,self.view[:2]); pg.display.flip()
