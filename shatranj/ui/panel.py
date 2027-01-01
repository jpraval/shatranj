"""Panel methods of the App."""
import time
import pygame as pg
from .. import theme as th, shuffle
from ..engine import MODERN_FIFTY_MOVE_RULE
from ..engine import in_check, color

class Panel:
    def draw_panel(self,end,moves,idx):
        g=self.game; b=g.board; c=self.c; k=self.k
        c.blit(self.paper,self.P(674,32),self.R((674,32,304,636))); self.ornament((674,32,304,636))
        self.text(self.puzzle["title"] if self.puzzle else g.variant.title.split(" (")[0].split(":")[0]+(f" #{n}" if (n:=shuffle.number(g.key,g.start)) else ""),826,43,th.INK,self.head,True)
        if end: status=("Draw" if end[0]==0 else ("White" if end[0]==1 else "Black")+" wins")+": "+end[1].split(" (")[0]
        elif time.time()-self.msg[1]<1.5: status=self.msg[0]
        elif self.thinking: status="The opponent ponders…"
        elif self.puzzle: status=f"Win by checks in {self.left} moves"
        else: status=("White" if g.turn==1 else "Black")+" to move"+(" (check)" if in_check(b,g.turn) else "")
        if not end and g.modern_draws and g.quiet>=40:   # warn before the no-progress draw
            status=("White" if g.turn==1 else "Black")+f" to move, draw in {(MODERN_FIFTY_MOVE_RULE-g.quiet+1)//2}"
        if not self.computer_turn() and not end:
            self.button("",(936,42,32,28),self.ask_hint,"bulb","Hint (H)")
        self.text(status,826,73,th.RED,self.f,True)
        for n,side in enumerate((1,-1)):
            x=684+n*144; card=(x,100,140,70); active=not end and g.turn==side
            if active: pg.draw.rect(c,(246,226,170),self.R(card),border_radius=round(7*k))
            self.rule(card,th.RED if active else th.GOLD,2 if active else 1,7)
            pg.draw.circle(c,th.IVORY if side==1 else th.INK,self.P(x+16,116),round(8*k))
            pg.draw.circle(c,th.GOLD,self.P(x+16,116),round(8*k),max(1,round(k)))
            self.text(self.who(side),x+30,105)
            secs=self.used[side] if self.limit=="No limit" or self.puzzle else max(0,int(self.limit.split()[0])*60-self.used[side]+.999)
            self.text(f"{int(secs)//60:02}:{int(secs)%60:02}",x+70,126,th.INK,self.head,True)
            for m,pc in enumerate([q for q in g.captured() if color(q)==-side][:15]):
                c.blit(pg.transform.smoothscale(self.art[pc.upper(),-side],self.P(24,24)),self.P(x+m*8,174))
        self.text("White",734,204,th.RED); self.text("Black",854,204,th.RED); self.rule((684,230,284,1))
        rows=(len(moves)+1)//2; most=max(0,rows-self.visible_rows()); top=most if self.top is None else min(self.top,most)
        for n in range(min(self.visible_rows(),rows-top)):
            row=top+n; y=236+n*28
            if row%2: pg.draw.rect(c,(218,198,154),self.R((684,y,272,28)))
            self.text(f"{row+1}.",690,y+1,th.INK,self.small)
            for col in range(2):
                ply=row*2+col
                if ply>=len(moves): break
                h=g.history[ply]; mv=h[4]; q=h[0][idx(mv[:2])]; x=722+col*120
                if ply==len(moves)-1: self.rule((x-3,y+1,112,26),th.RED,1,5)
                c.blit(pg.transform.smoothscale(self.art[q.upper(),color(q)],self.P(26,26)),self.P(x,y))
                self.text(mv[:2]+(" × " if h[5]!="." else " – ")+mv[2:]+(" ?" if ply in self.marks else ""),x+30,y+1)
        if not moves: self.text("No moves yet",826,250,th.INK,self.f,True)
        if most:
            pg.draw.rect(c,(196,172,126),self.R((960,236,8,self.visible_rows()*28)),border_radius=round(4*k))
            size=max(30,self.visible_rows()**2*28/rows)
            pg.draw.rect(c,th.WALNUT,self.R((960,236+(self.visible_rows()*28-size)*top/most,8,size)),border_radius=round(4*k))
        info=self.info if self.analysis else None
        if self.analysis or self.reviewing: self.rule((684,466,284,84),th.GOLD,1,7)
        score=info["score"] if info else 0
        if end: score=end[0]*100000
        if self.reviewing: self.text(self.review_text(),826,495,th.RED,self.f,True)
        elif info:
            verdict=("White" if score>0 else "Black")+" can force a win" if abs(score)>90000 else f"{score/100:+.2f}"
            self.text(f"{verdict}   depth {info['depth']}",692,469,th.RED,self.small)
            self.text(f"{info['nodes']:,} positions in {info['seconds']:.1f} s",692,488,th.INK,self.small)
            for n in (0,1):
                part=info["pv"][n*3:n*3+3]
                if part: self.text(("Best line: " if n==0 else "then ")+", ".join(x[:2]+"–"+x[2:] for x in part),692,507+n*19,th.INK,self.small)
        elif self.analysis: self.text("Computer analysis appears here",826,495,th.INK,self.small,True)
        if self.analysis:
            share=1/(1+10**(-max(-3000,min(3000,score))/600)); white=round(604*share)
            pg.draw.rect(c,th.INK,self.R((661,48,10,604))); pg.draw.rect(c,th.IVORY,self.R((661,48 if self.flip else 652-white,10,white)))
            self.rule((661,48,10,604))
        acts=[("undo","Undo",self.undo),("redo","Redo",self.redo),("restart","Restart",lambda:self.guard(self.new)),
          ("flip","Flip board",lambda:setattr(self,"flip",not self.flip)),("save","Save game",self.save),("load","Load game",lambda:self.guard(self.load)),
          ("menu","Main menu",lambda:(self.reset(),self.go("menu")))]
        if self.paused: acts.append(("play","Resume computer",lambda:setattr(self,"paused",False)))
        elif self.vs_ai=="watch": acts.append(("pause","Pause",self.pause))
        for n,(ic,tip,fn) in enumerate(acts): self.button("",(690+(n%4)*70,560+(n//4)*50,60,42),fn,ic,tip)
        m=pg.mouse.get_pos(); ox,oy,_=self.view; at=((m[0]-ox)/k,(m[1]-oy)/k)
        for n in range(64):
            r=self.square(n)
            if b[n]!="." and r.collidepoint(at): self.tip=(("White " if color(b[n])==1 else "Black ")+g.variant.names[b[n].upper()],r.centerx,r.y-20)
