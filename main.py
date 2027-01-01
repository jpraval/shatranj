import asyncio, sys, traceback, threading, pathlib, time, json, random
import pygame as pg
from shatranj.engine import Game, color
from shatranj.ai import choose, LEVELS
from shatranj import theme as th, puzzles as pz, shuffle
from shatranj.ui.widgets import Widgets
from shatranj.ui.screens import Screens
from shatranj.ui.board import BoardView
from shatranj.ui.panel import Panel
from shatranj.ui.victory import Victory
from shatranj.ui.assist import Assist
from shatranj.ui.extras import Extras

WEB=sys.platform=="emscripten"   # browsers have no threads
if WEB: LEVELS["Expert"]=(30,3.0)
SAVE=pathlib.Path.home()/".shatranj_save.json"

class App(Widgets, Screens, BoardView, Panel, Victory, Assist, Extras):
    def __init__(self):
        pg.init(); pg.display.set_caption("SHATRANJ — The Royal Game")
        self.win=pg.display.set_mode((1200,840),pg.RESIZABLE); self.k=0; self.anim=None; self.seen=0
        self.knock=th.click_sound(); self.thud=th.click_sound(260)
        self.variant="shatranj"; self.level="Normal"; self.vs_ai=True; self.human=1; self.safe=True; self.style="Royal"; self.shown="menu"; self.analysis=False; self.danger=True; self.drag=False; self.skip=False; self.counted=set(); self.marks={}; self.reviewing=""; self.web=WEB; self.auto=SAVE.with_name(".shatranj_autosave.json"); self.stored=None; self.typed=""; self.fade=None; self.born=0; self.limit="No limit"; self.level2="Easy"; self.moved=0; self.msg=("",0); self.last=time.monotonic()
        self.scene="menu"; self.view=(0,0,1.0); self.setup="Classical"; self.shuffle_no=random.randrange(1,2881); self.buttons=[]; self.world=None; self.ended=None; self.dismissed=False; self.job=None; self.puzzle=None; self.number=0; self.left=0; self.buttons=[]; self.token=0; self.run=True; self.new()
    def start_puzzle(self):
        """Each press of the menu button offers the next puzzle."""
        self.puzzle=pz.PUZZLES[self.number%len(pz.PUZZLES)]; self.number+=1; self.new(); self.go("play")
    def visible_rows(self): return 8 if self.analysis or self.reviewing else 11
    def setup_position(self):
        if self.setup=="Classical": return None
        # variants have different counts, so wrap the number into range
        self.shuffle_no=(self.shuffle_no-1)%len(shuffle.arrangements(self.variant))+1
        return shuffle.position(self.variant,self.shuffle_no)
    def reshuffle(self):
        self.shuffle_no=random.randrange(1,len(shuffle.arrangements(self.variant))+1)
    def type_number(self,key):
        """Type a setup number on the menu to replay or share it."""
        if key.isdigit(): self.typed=(self.typed+key)[-4:]
        elif key=="\b": self.typed=self.typed[:-1]
        else: return
        if self.typed and int(self.typed): self.shuffle_no=int(self.typed)
    def new(self):
        if self.puzzle:
            self.game=Game("shatranj",self.puzzle["position"]); self.flip=False; self.left=self.puzzle["moves"]
        else:
            self.game=Game(self.variant,self.setup_position(),modern_draws=self.safe or self.vs_ai=="watch"); self.flip=self.human==-1 and self.vs_ai is True
        self.born=time.time(); self.marks={}; self.reviewing=""; self.reset(); self.used={1:0.0,-1:0.0}; self.flag=0; self.top=None
    def reset(self):
        self.sel=None; self.info=None; self.anim=None; self.token+=1; self.thinking=False; self.answer=None; self.paused=False; self.hint=None; self.ask=None; self.drag=False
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
        if WEB: self.job=work          # run after the next frame is on screen
        else: threading.Thread(target=work,daemon=True).start()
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
        d=json.loads(self.snapshot()); d.update(used=[self.used[1],self.used[-1]],limit=self.limit,flag=self.flag,puzzle=self.puzzle["title"] if self.puzzle else None)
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
        most=max(0,(len(self.game.history)+1)//2-self.visible_rows())
        top=max(0,min(most,(most if self.top is None else self.top)+step))
        self.top=None if top==most else top
    def cycle(self,attr,opts):
        o=list(opts); setattr(self,attr,o[(o.index(getattr(self,attr))+1)%len(o)])
    def restyle(self):
        self.cycle("style",["Royal","Battle","Sculpted","Figurative","Procession","Staunton","Abstract"]); self.k=0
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
    def load(self,text=None):
        try:
            self.puzzle=None
            text=text or SAVE.read_text(); self.game=Game.from_json(text); self.variant=self.game.key; self.reset()
            found=shuffle.number(self.variant,self.game.start)
            self.setup="Shuffled" if found else "Classical"; self.shuffle_no=found or self.shuffle_no; self.seen=len(self.game.history); self.top=None
            d=json.loads(text); self.vs_ai=d.get("mode",self.vs_ai); self.human=d.get("human",self.human)
            self.level=d.get("level",self.level); self.level2=d.get("level2",self.level2)
            self.flip=self.human==-1 and self.vs_ai is True; self.used=dict(zip((1,-1),d.get("used",(0,0))))
            self.limit=d.get("limit","No limit"); self.puzzle=next((z for z in pz.PUZZLES if z["title"]==d.get("puzzle")),None); self.count(); self.flag=d.get("flag",0); self.msg=("Game loaded",time.time())
        except Exception: self.msg=("No saved game",time.time())

    def click(self,pos):
        x,y,k=self.view; p=((pos[0]-x)/k,(pos[1]-y)/k)
        for r,fn in self.buttons:
            if r.collidepoint(p): fn(); return
        g=self.game
        if not self.ask and self.scene=="play" and 684<=p[0]<=972 and 236<=p[1]<=236+self.visible_rows()*28:
            if p[0]>=954: self.top=None; self.scroll(-int((1-(p[1]-236)/(self.visible_rows()*28))*max(0,(len(g.history)+1)//2-self.visible_rows())))
            return
        if self.ask: return
        if self.scene=="learn": self.practise(pos); return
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
                else: self.drag=True; self.sel=i if g.board[i]!="." and color(g.board[i])==g.turn else None
    def tick(self):
        g=self.game; now=time.monotonic(); dt=min(1,now-self.last); self.last=now
        if self.scene=="play" and not (self.paused or self.ask or self.over()):
            self.used[g.turn]+=dt
            if not self.puzzle and self.limit!="No limit" and self.used[g.turn]>=int(self.limit.split()[0])*60:
                self.flag=g.turn; self.thinking=False; self.answer=None; self.token+=1; return
        if self.flag: return
        if self.answer and not self.anim and not self.ask and (self.vs_ai!="watch" or time.time()-self.moved>.7):
            self.moved=time.time()
            g.make_move(self.answer); self.answer=None; self.thinking=False
        elif self.scene=="play" and self.computer_turn() and not (self.thinking or self.paused or self.ask or g.status()):
            self.think()
    async def loop(self,frames=None):
        clock=pg.time.Clock()
        while self.run and frames!=0:
            for e in pg.event.get():
                if e.type==pg.QUIT: self.run=False
                elif e.type==pg.KEYDOWN and self.scene=="play" and e.key in (pg.K_LEFT,pg.K_RIGHT,pg.K_HOME,pg.K_END):
                    self.step(e.key in (pg.K_LEFT,pg.K_HOME),e.key in (pg.K_HOME,pg.K_END))
                elif e.type==pg.KEYDOWN and self.scene=="menu" and self.setup=="Shuffled": self.type_number(e.unicode)
                elif e.type==pg.KEYDOWN and self.scene=="play" and e.key==pg.K_h: self.ask_hint()
                elif e.type==pg.KEYDOWN and e.key==pg.K_ESCAPE: self.ask=None
                elif e.type==pg.MOUSEBUTTONUP and e.button==1: self.release(e.pos)
                elif e.type==pg.MOUSEWHEEL and self.scene=="play": self.scroll(-e.y*2)
                elif e.type==pg.MOUSEBUTTONDOWN and e.button==1: self.click(e.pos)
            self.tick(); self.draw(); self.autosave(); self.note_result(); clock.tick(30)
            await asyncio.sleep(0)             # lets the browser repaint
            if self.job:
                job,self.job=self.job,None; job()
            if frames: frames-=1
        pg.quit()

async def main():
    print("SHATRANJ: starting")
    try:
        await App().loop()
    except Exception:
        report=traceback.format_exc(); print(report)
        if not WEB: raise
        # a browser gives no terminal, so show the error on the page itself
        window=pg.display.get_surface() or pg.display.set_mode((1000,700)); font=pg.font.Font(None,22)
        while True:
            pg.event.pump(); window.fill((60,8,8))
            for n,line in enumerate(report.splitlines()[-28:]):
                window.blit(font.render(line[:130],True,(255,235,200)),(12,12+n*24))
            pg.display.flip(); await asyncio.sleep(.1)

if __name__=="__main__": asyncio.run(main())
