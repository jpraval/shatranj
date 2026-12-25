import threading, pathlib, time, json, random
import pygame as pg
from shatranj.engine import Game, VARIANTS, in_check, color
from shatranj.ai import choose, LEVELS
from shatranj import theme as th, puzzles as pz

SAVE=pathlib.Path.home()/".shatranj_save.json"
HELP={
 "Origins":"Chaturanga ('four divisions' of an army) is an early Indian ancestor of chess. It passed to Sasanian Persia as chatrang, and after the Arab conquest became shatranj.",
 "Pieces":"Shah/Raja: one step any way. Firzan/Mantri: one diagonal step. Fil/Gaja: leaps two diagonally. Rukh/Ratha: slides straight. Faras/Ashva: knight. Baidaq/Padati: one forward, captures diagonally, becomes Firzan/Mantri.",
 "Winning":"Checkmate, or bare the enemy king (draw if it can bare yours at once). Stalemate: in this Shatranj profile the stalemating side wins; in this reconstructed Chaturanga the stalemated side wins (a configurable reading of a report attributed to al-Adli, not settled fact).",
 "Unlike modern chess":"No castling, double pawn step or en passant. Repetition and move-limit draws are optional modern safeguards.",
 "Uncertainty":"Early Indian rules are not fully known, above all the elephant's move. This two-player Chaturanga is a reconstruction. Sources: docs/HISTORICAL_RULES.md"}

class App:
    def __init__(self):
        pg.init(); pg.display.set_caption("SHATRANJ — The Royal Game")
        self.win=pg.display.set_mode((1200,840),pg.RESIZABLE); self.k=0; self.anim=None; self.seen=0
        self.knock=th.click_sound(); self.thud=th.click_sound(260)
        self.variant="shatranj"; self.level="Normal"; self.vs_ai=True; self.human=1; self.safe=True; self.style="Figurative"; self.limit="No limit"; self.level2="Easy"; self.moved=0; self.msg=("",0); self.last=time.monotonic()
        self.scene="menu"; self.puzzle=None; self.number=0; self.left=0; self.buttons=[]; self.token=0; self.run=True; self.new()
    def start_puzzle(self):
        """Each press of the menu button offers the next puzzle."""
        self.puzzle=pz.PUZZLES[self.number%len(pz.PUZZLES)]; self.number+=1; self.new(); self.go("play")
    def new(self):
        if self.puzzle:
            self.game=Game("shatranj",self.puzzle["position"]); self.flip=False; self.left=self.puzzle["moves"]
        else:
            self.game=Game(self.variant,modern_draws=self.safe or self.vs_ai=="watch"); self.flip=self.human==-1 and self.vs_ai is True
        self.reset(); self.used={1:0.0,-1:0.0}; self.flag=0; self.top=None
    def reset(self):
        self.sel=None; self.info=None; self.anim=None; self.token+=1; self.thinking=False; self.answer=None; self.paused=False
    def think(self):
        if self.puzzle:
            self.answer=pz.defend(self.game,self.left); self.thinking=True; return
        self.thinking=True; token=self.token; snap=Game.from_json(self.game.to_json()); level=self.level2 if self.vs_ai=="watch" and self.game.turn==-1 else self.level
        watch=self.vs_ai=="watch"
        def work():
            # random first moves so that computer games differ
            def report(d):
                if token==self.token: self.info=d
            m=random.choice(snap.legal_moves()) if watch and len(snap.history)<4 else choose(snap,level,report)
            if token==self.token: self.answer=m
        threading.Thread(target=work,daemon=True).start()
    def P(self,x,y): return (round(x*self.k),round(y*self.k))
    def R(self,r): return pg.Rect(self.P(r[0],r[1]),self.P(r[2],r[3]))
    def rescale(self):
        w,h=self.win.get_size(); k=min(w/1000,h/700)
        self.view=((w-int(1000*k))//2,(h-int(700*k))//2,k)
        if k==self.k: return
        self.k=k; self.icons={}; size=self.P(1000,700); self.c=pg.Surface(size)
        self.f=th.font(round(19*k)); self.small=th.font(round(15*k)); self.tiny=th.font(round(11*k),True)
        self.head=th.font(round(22*k),True); self.big=th.font(round(54*k),True)
        self.paper=th.parchment(*size); self.night=pg.Surface(size); self.night.fill(th.LAPIS)
        for x in range(0,1001,100):
            for y in range(0,701,100): th.star(self.night,(44,66,102),self.P(x,y),round(34*k))
        self.frame=th.wood(*self.P(636,636),th.WALNUT,1)
        side=round(75*k)+1
        self.tiles=[[th.wood(side,side,c,i*3+n) for i in range(8)] for n,c in enumerate(((126,79,46),(208,172,116)))]
        draw=th.figure if self.style=="Figurative" else th.piece
        self.art={(x,c):draw(x,c==1,round(75*k)) for x in "KFRBNP" for c in (1,-1)}
    def text(self,s,x,y,col=th.INK,font=None,center=False):
        t=(font or self.f).render(s,True,col); at=self.P(x,y)
        self.c.blit(t,t.get_rect(midtop=at) if center else at)
    def rule(self,box,col=th.GOLD,w=1,radius=0):
        pg.draw.rect(self.c,col,self.R(box),max(1,round(w*self.k)),border_radius=round(radius*self.k))
    def button(self,label,box,fn,icon=None,tip=None,col=None):
        r=pg.Rect(box); x,y,k=self.view; m=pg.mouse.get_pos(); over=r.collidepoint(((m[0]-x)/k,(m[1]-y)/k))
        pg.draw.rect(self.c,(108,68,40) if over else th.WALNUT,self.R(r),border_radius=round(7*self.k))
        self.rule(r,th.GOLD,2 if over else 1,7)
        if icon:
            n=round((r.h-12)*self.k)
            if (icon,n) not in self.icons: self.icons[icon,n]=th.icon(icon,n)
            at=(r.x+22,r.centery) if label else r.center
            self.c.blit(self.icons[icon,n],self.icons[icon,n].get_rect(center=self.P(*at)))
        if label:
            t=self.f.render(label,True,th.IVORY); self.c.blit(t,t.get_rect(center=self.P(*r.center)))
        if tip and over: self.tip=(tip,r.centerx,r.y-26)
        self.buttons.append((r,fn))
    def computer_turn(self):
        if self.puzzle: return self.game.turn==-1
        return self.vs_ai=="watch" or bool(self.vs_ai) and self.game.turn!=self.human
    def who(self,side):
        if self.puzzle: return "You" if side==1 else "Defender"
        if self.vs_ai=="watch": return self.level if side==1 else self.level2
        if self.vs_ai: return "You" if side==self.human else "Computer"
        return "Player 1" if side==1 else "Player 2"
    def over(self):
        return self.game.status() or ((-self.flag,"time") if self.flag else None)
    def save(self):
        d=json.loads(self.game.to_json()); d.update(used=[self.used[1],self.used[-1]],limit=self.limit,flag=self.flag)
        SAVE.write_text(json.dumps(d)); self.msg=("Game saved",time.time())
        m=self.game.moves_played(); end=self.over()
        rows=[f"{i//2+1}. "+" ".join(m[i:i+2]) for i in range(0,len(m),2)]
        result="unfinished" if not end else {1:"1-0",-1:"0-1",0:"1/2-1/2"}[end[0]]+" ("+end[1]+")"
        SAVE.with_suffix(".txt").write_text("\n".join([self.game.variant.title,"Start: "+self.game.start,*rows,"Result: "+result])+"\n")
    def step(self,back,whole=False):
        """Replay with the keyboard, one half-move at a time."""
        self.reset(); self.paused=True
        while (self.game.undo() if back else self.game.redo()) and whole: pass
        self.seen=len(self.game.history); self.top=None; self.count()
    def count(self):
        if self.puzzle: self.left=self.puzzle["moves"]-(len(self.game.history)+1)//2
    def scroll(self,step):
        most=max(0,(len(self.game.history)+1)//2-8)
        top=max(0,min(most,(most if self.top is None else self.top)+step))
        self.top=None if top==most else top
    def cycle(self,attr,opts):
        o=list(opts); setattr(self,attr,o[(o.index(getattr(self,attr))+1)%len(o)])
    def restyle(self):
        self.cycle("style",["Figurative","Abstract"]); self.k=0
    def pause(self):
        info=self.info; self.reset(); self.paused=True; self.info=info
    def go(self,scene): self.scene=scene
    def undo(self):
        self.reset(); self.game.undo()
        if self.vs_ai!="watch" and self.computer_turn(): self.game.undo()
        self.paused=self.computer_turn(); self.seen=len(self.game.history); self.count()
    def redo(self):
        self.reset(); self.game.redo()
        if self.vs_ai!="watch" and self.computer_turn(): self.game.redo()
        self.seen=len(self.game.history)
    def load(self):
        try:
            self.puzzle=None
            self.game=Game.from_json(SAVE.read_text()); self.variant=self.game.key; self.reset(); self.seen=len(self.game.history); self.top=None
            d=json.loads(SAVE.read_text()); self.used=dict(zip((1,-1),d.get("used",(0,0))))
            self.limit=d.get("limit","No limit"); self.flag=d.get("flag",0); self.msg=("Game loaded",time.time())
        except Exception: self.msg=("No saved game",time.time())
    def square(self,i):
        f,r=i%8,i//8
        if self.flip: f,r=7-f,7-r
        return pg.Rect(40+f*75,50+(7-r)*75,75,75)
    def piece(self,p,x,y):
        self.c.blit(self.art[p.upper(),color(p)],self.P(x,y))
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
            y=36
            for head,body in HELP.items():
                self.text(head,90,y,th.RED,self.head); y+=32; line=""
                for w in body.split()+[None]:
                    if w is None or self.f.size(line+w)[0]>760*k:
                        self.text(line,90,y); y+=24; line=""
                    if w: line+=w+" "
                y+=12
            self.button("Back",(440,636,120,38),lambda:self.go("menu"))
        else: self.draw_game()
        if self.tip:
            t,x,y=self.tip; w=self.f.size(t)[0]/k+18; box=(min(x-w/2,990-w),max(4,y),w,24)
            pg.draw.rect(self.c,th.PARCH,self.R(box)); self.rule(box); self.text(t,box[0]+9,box[1]-1)
        self.win.fill(th.LAPIS); self.win.blit(self.c,self.view[:2]); pg.display.flip()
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
        c.blit(self.paper,self.P(674,32),self.R((674,32,304,636))); self.rule((674,32,304,636),th.GOLD,3)
        self.text(self.puzzle["title"] if self.puzzle else g.variant.title.split(" (")[0],826,40,th.INK,self.head,True)
        if end: status=("Draw" if end[0]==0 else ("White" if end[0]==1 else "Black")+" wins")+": "+end[1].split(" (")[0]
        elif time.time()-self.msg[1]<1.5: status=self.msg[0]
        elif self.thinking: status="The opponent ponders…"
        elif self.puzzle: status=f"Win by checks in {self.left} moves"
        else: status=("White" if g.turn==1 else "Black")+" to move"+(" (check)" if in_check(b,g.turn) else "")
        self.text(status,826,70,th.RED,self.f,True)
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
        rows=(len(moves)+1)//2; most=max(0,rows-8); top=most if self.top is None else min(self.top,most)
        for n in range(min(8,rows-top)):
            row=top+n; y=236+n*28
            if row%2: pg.draw.rect(c,(218,198,154),self.R((684,y,272,28)))
            self.text(f"{row+1}.",690,y+1,th.INK,self.small)
            for col in range(2):
                ply=row*2+col
                if ply>=len(moves): break
                h=g.history[ply]; mv=h[4]; q=h[0][idx(mv[:2])]; x=722+col*120
                if ply==len(moves)-1: self.rule((x-3,y+1,112,26),th.RED,1,5)
                c.blit(pg.transform.smoothscale(self.art[q.upper(),color(q)],self.P(26,26)),self.P(x,y))
                self.text(mv[:2]+(" × " if h[5]!="." else " – ")+mv[2:],x+30,y+1)
        if not moves: self.text("No moves yet",826,250,th.INK,self.f,True)
        if most:
            pg.draw.rect(c,(196,172,126),self.R((960,236,8,224)),border_radius=round(4*k))
            size=max(30,224*8/rows)
            pg.draw.rect(c,th.WALNUT,self.R((960,236+(224-size)*top/most,8,size)),border_radius=round(4*k))
        self.rule((684,466,284,84),th.GOLD,1,7); info=self.info
        score=info["score"] if info else 0
        if end: score=end[0]*100000
        if info:
            verdict=("White" if score>0 else "Black")+" can force a win" if abs(score)>90000 else f"{score/100:+.2f}"
            self.text(f"{verdict}   depth {info['depth']}",692,469,th.RED,self.small)
            self.text(f"{info['nodes']:,} positions in {info['seconds']:.1f} s",692,488,th.INK,self.small)
            for n in (0,1):
                part=info["pv"][n*3:n*3+3]
                if part: self.text(("Best line: " if n==0 else "then ")+", ".join(x[:2]+"–"+x[2:] for x in part),692,507+n*19,th.INK,self.small)
        else: self.text("Computer analysis appears here",826,495,th.INK,self.small,True)
        share=1/(1+10**(-max(-3000,min(3000,score))/600)); white=round(604*share)
        pg.draw.rect(c,th.INK,self.R((661,48,10,604))); pg.draw.rect(c,th.IVORY,self.R((661,48 if self.flip else 652-white,10,white)))
        self.rule((661,48,10,604))
        acts=[("undo","Undo",self.undo),("redo","Redo",self.redo),("restart","Restart",self.new),
          ("flip","Flip board",lambda:setattr(self,"flip",not self.flip)),("save","Save game",self.save),("load","Load game",self.load),
          ("menu","Main menu",lambda:(self.reset(),self.go("menu")))]
        if self.paused: acts.append(("play","Resume computer",lambda:setattr(self,"paused",False)))
        elif self.vs_ai=="watch": acts.append(("pause","Pause",self.pause))
        for n,(ic,tip,fn) in enumerate(acts): self.button("",(690+(n%4)*70,560+(n//4)*50,60,42),fn,ic,tip)
        m=pg.mouse.get_pos(); ox,oy,_=self.view; at=((m[0]-ox)/k,(m[1]-oy)/k)
        for n in range(64):
            r=self.square(n)
            if b[n]!="." and r.collidepoint(at): self.tip=(("White " if color(b[n])==1 else "Black ")+g.variant.names[b[n].upper()],r.centerx,r.y-20)
    def click(self,pos):
        x,y,k=self.view; p=((pos[0]-x)/k,(pos[1]-y)/k)
        for r,fn in self.buttons:
            if r.collidepoint(p): fn(); return
        g=self.game
        if self.scene=="play" and 684<=p[0]<=972 and 236<=p[1]<=460:
            if p[0]>=954: self.top=None; self.scroll(-int((1-(p[1]-236)/224)*max(0,(len(g.history)+1)//2-8)))
            return
        if self.flag or self.scene!="play" or self.computer_turn(): return
        for i in range(64):
            if self.square(i).collidepoint(p):
                sq=lambda s:"abcdefgh"[s%8]+str(s//8+1)
                move=None if self.sel is None else sq(self.sel)+sq(i)
                if move in g.legal_moves():
                    g.make_move(move); self.sel=None
                    if self.puzzle:
                        if pz.forced(g,self.left-1): self.left-=1
                        else:
                            g.undo(); self.seen=len(g.history); self.msg=("That does not force the win",time.time())
                else: self.sel=i if g.board[i]!="." and color(g.board[i])==g.turn else None
    def tick(self):
        g=self.game; now=time.monotonic(); dt=min(1,now-self.last); self.last=now
        if self.scene=="play" and not (self.paused or self.over()):
            self.used[g.turn]+=dt
            if not self.puzzle and self.limit!="No limit" and self.used[g.turn]>=int(self.limit.split()[0])*60:
                self.flag=g.turn; self.thinking=False; self.answer=None; self.token+=1; return
        if self.flag: return
        if self.answer and not self.anim and (self.vs_ai!="watch" or time.time()-self.moved>.7):
            self.moved=time.time()
            g.make_move(self.answer); self.answer=None; self.thinking=False
        elif self.scene=="play" and self.computer_turn() and not (self.thinking or self.paused or g.status()):
            self.think()
    def loop(self,frames=None):
        clock=pg.time.Clock()
        while self.run and frames!=0:
            for e in pg.event.get():
                if e.type==pg.QUIT: self.run=False
                elif e.type==pg.KEYDOWN and self.scene=="play" and e.key in (pg.K_LEFT,pg.K_RIGHT,pg.K_HOME,pg.K_END):
                    self.step(e.key in (pg.K_LEFT,pg.K_HOME),e.key in (pg.K_HOME,pg.K_END))
                elif e.type==pg.MOUSEWHEEL and self.scene=="play": self.scroll(-e.y*2)
                elif e.type==pg.MOUSEBUTTONDOWN and e.button==1: self.click(e.pos)
            self.tick(); self.draw(); clock.tick(30)
            if frames: frames-=1
        pg.quit()

if __name__=="__main__": App().loop()
