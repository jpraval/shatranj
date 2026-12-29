"""Procedural art: wood, parchment, turned pieces and sound. Palette: lapis, walnut, boxwood, gold."""
import random, math, array, pathlib
import pygame as pg
ASSETS=pathlib.Path(__file__).parent/"assets"
LAPIS=(24,42,74); WALNUT=(52,31,20); PARCH=(231,214,176); GOLD=(190,150,72); IVORY=(243,232,204); INK=(45,29,18); RED=(148,48,32)

def font(size,title=False):
    return pg.font.Font(str(ASSETS/("Cinzel.ttf" if title else "Garamond.ttf")),max(8,size))

def wood(w,h,base,seed):
    rng=random.Random(seed); s=pg.Surface((w,h)); s.fill(base)
    for _ in range(h//2):
        y=rng.randrange(h); d=rng.randint(-16,14); amp=rng.uniform(1,4); ph=rng.random()*6
        col=[max(0,min(255,c+d)) for c in base]
        pg.draw.lines(s,col,False,[(x,y+amp*math.sin(x/70+ph)) for x in range(0,w+16,16)],rng.choice((1,1,2)))
    return s

def parchment(w,h):
    rng=random.Random(7); small=pg.Surface((w//6,h//6))
    for x in range(w//6):
        for y in range(h//6):
            edge=min(x,y,w//6-x,h//6-y); d=rng.randint(-5,5)-max(0,24-edge)
            small.set_at((x,y),[max(0,c+d) for c in PARCH])
    return pg.transform.smoothscale(small,(w,h))

def star(surf,color,c,r,width=1):
    """Eight-pointed star: two overlaid squares."""
    for turn in (0,math.pi/4):
        pg.draw.polygon(surf,color,[(c[0]+r*math.cos(turn+i*math.pi/2),c[1]+r*math.sin(turn+i*math.pi/2)) for i in range(4)],width)

# Abstract turned forms, inspired by early Islamic-era sets. Right half-profile: (half width, height) on a 100 grid.
HALF={"K":[(30,84),(31,60),(27,42),(17,31),(8,28),(12,21),(8,14),(0,11)],
      "F":[(25,84),(25,66),(21,52),(12,44),(6,42),(9,36),(6,31),(0,29)],
      "R":[(28,84),(23,62),(31,26),(17,27),(0,48)],
      "B":[(27,84),(27,62),(23,46),(24,29),(15,27),(10,41),(0,43)],
      "N":[(23,84),(20,68),(19,52),(14,41),(0,36)],
      "P":[(19,84),(12,67),(8,59),(13,53),(9,46),(0,43)]}
def outline(k):
    right=[(50+x,y) for x,y in HALF[k]]
    left=[(50-x,y) for x,y in HALF[k][::-1]]
    if k=="N": left=[(50,36),(42,27),(33,29),(31,40),(36,48),(30,68),(27,84)]  # the horse's head leans out
    return right+left

def piece(kind,white,size):
    n=size*4; at=lambda p:(p[0]*n/100,p[1]*n/100)
    base,shine,edge=((206,184,138),(252,244,220),(92,66,38)) if white else ((38,22,16),(122,82,56),(214,172,92))
    out=pg.Surface((n,n),pg.SRCALPHA)
    pg.draw.ellipse(out,(0,0,0,80),(n*.17,n*.82,n*.74,n*.13))
    shade=pg.Surface((n,n),pg.SRCALPHA)
    for x in range(n):  # light from the upper left
        t=max(0,1-abs(x/n-.38)*2.6)
        pg.draw.line(shade,[int(b+(s-b)*t) for b,s in zip(base,shine)],(x,0),(x,n))
    foot=[(18,83),(82,83),(85,88),(80,92),(20,92),(15,88)]
    for shape in (outline(kind),foot):
        pts=[at(p) for p in shape]; mask=pg.Surface((n,n),pg.SRCALPHA); pg.draw.polygon(mask,(255,255,255),pts)
        mask.blit(shade,(0,0),special_flags=pg.BLEND_RGBA_MULT); out.blit(mask,(0,0))
        pg.draw.lines(out,edge,True,pts,max(2,n//65))
    for y in (74,79):  # incised bands
        pg.draw.line(out,edge,at((29 if kind!="P" else 37,y)),at((71 if kind!="P" else 63,y)),max(2,n//110))
    return pg.transform.smoothscale(out,(size,size))

def royal(kind,white,size,prefix=""):
    """A Royal piece from its PNG: Amber is the light army, Mewar the dark."""
    image=pg.image.load(str(ASSETS/"pieces"/f"{prefix}{'amber' if white else 'mewar'}_{kind}.png"))
    return pg.transform.smoothscale(image,(size,size))

def click_sound(pitch=520):
    """A short synthesised wooden knock; returns None without an audio device."""
    try:
        if not pg.mixer.get_init(): pg.mixer.init()
        rate,_,channels=pg.mixer.get_init(); rng=random.Random(2); data=array.array("h")
        for i in range(rate//9):
            t=i/rate; v=int(9000*math.exp(-t*55)*(math.sin(6.283*pitch*t)+.4*rng.uniform(-1,1)*math.exp(-t*200)))
            data.extend([v]*channels)
        return pg.mixer.Sound(buffer=data.tobytes())
    except (pg.error,TypeError): return None

# Figurative set (original drawings). "p" polygon, "e" ellipse (x,y,w,h), "l" incised line, "d" dot.
def P(s): return ("p",[tuple(map(int,q.split(","))) for q in s.split()])
def L(s): return ("l",P(s)[1])
def E(*box): return ("e",box)
def D(x,y,r=2): return ("d",(x,y,r))
FIGURES={
"K":[P("22,84 24,66 30,66 30,30 36,24 64,24 70,30 70,66 76,66 78,84"), L("50,13 50,24"),  # throne
     P("24,17 30,9 40,5 50,3 60,5 70,9 76,17"), L("24,17 28,21 33,17 38,21 44,17 50,21 56,17 62,21 67,17 72,21 76,17"),  # parasol
     P("34,72 37,50 45,45 55,45 63,50 66,72"), E(42,29,16,17), P("42,33 43,27 50,22 57,27 58,33"), D(50,28),
     L("40,54 50,62 60,54"), D(50,64), L("28,72 72,72"), L("46,38 48,38"), L("53,38 55,38")],
"F":[P("30,84 34,58 40,46 60,46 66,58 70,84"), E(40,26,20,21), P("39,31 40,22 50,17 60,22 61,31"),
     P("47,19 50,8 53,19"), D(50,24), L("46,36 48,36"), L("53,36 55,36"), L("40,50 62,74"), L("36,66 64,66"),
     P("66,52 74,50 76,70 68,70"), L("68,56 74,55"), D(50,51)],
"R":[P("30,44 32,18 38,18 38,44"), P("34,19 56,19 62,27 34,27"), L("56,19 56,44"),  # banner and canopy
     E(40,30,13,14), P("36,56 40,43 54,43 58,56"), P("18,54 70,54 76,40 86,38 80,50 76,68 22,68"),
     L("24,61 72,61"), E(27,56,34,34), E(38,67,12,12), L("44,56 44,90"), L("27,73 61,73"), L("32,61 56,85"), L("56,61 32,85")],
"B":[P("20,84 21,48 30,36 56,34 66,42 66,84 54,84 52,70 36,70 34,84"),
     P("58,36 70,28 82,32 86,46 84,64 88,76 94,74 92,83 82,83 76,70 75,58 64,56"),  # head and trunk
     E(52,36,19,26), P("28,36 30,20 52,20 54,36"), P("26,21 41,8 56,21"), D(41,8), L("34,22 34,34"), L("48,22 48,34"),
     P("76,56 84,66 92,62 84,62 80,54"), D(76,42), L("24,48 50,46 48,62 28,64 24,48"), D(37,55,3), L("21,54 16,70"),
     L("36,79 34,79"), L("56,79 66,79")],
"N":[P("28,84 30,66 36,48 46,32 50,16 58,24 66,28 82,48 84,56 76,60 62,50 58,58 68,72 70,84"),
     P("56,23 62,10 66,28"), L("46,31 36,34 42,38 32,44 39,48 30,56 37,59 29,68"), D(63,37,3), D(78,54),
     L("58,27 62,50"), L("60,46 81,52"), L("66,42 74,57"), L("34,72 48,66 64,72"), D(48,73,3)],
"P":[L("70,16 70,86"), P("66,22 70,8 74,22"), P("36,88 41,68 38,54 60,54 57,68 64,88 55,88 49,72 45,88"),
     E(40,35,18,19), P("39,41 42,32 49,28 57,32 59,41"), D(49,28), L("47,47 49,47"), L("54,47 56,47"),
     L("58,60 70,56"), E(24,52,26,28), E(30,59,14,14), D(37,66,3)]}

def bevel(mask,n):
    """Fake volume: a soft highlight on the upper-left edge and shade on the lower right."""
    layers=[]
    for shift,color,strength in ((n//22,(255,250,230),210),(-n//16,(20,8,2),190)):
        rim=mask.copy(); rim.blit(mask,(shift,shift),special_flags=pg.BLEND_RGBA_SUB)
        rim=pg.transform.smoothscale(pg.transform.smoothscale(rim,(n//14,n//14)),(n,n))
        rim.fill((0,0,0,strength),special_flags=pg.BLEND_RGBA_MULT)
        rim.fill((*color,0),special_flags=pg.BLEND_RGBA_ADD)
        rim.blit(mask,(0,0),special_flags=pg.BLEND_RGBA_MIN); layers.append(rim)
    return layers

def figure(kind,white,size,relief=False,art=None):
    n=size*5; at=lambda p:(p[0]*n/100,p[1]*n/100)
    base,shine,edge=((196,172,126),(255,248,226),(88,60,32)) if white else ((44,24,18),(140,92,62),(226,184,100))
    out=pg.Surface((n,n),pg.SRCALPHA); shade=pg.Surface((n,n),pg.SRCALPHA)
    for x in range(n):
        t=max(0,1-abs(x/n-.4)*2.2)
        pg.draw.line(shade,[int(b+(s-b)*t) for b,s in zip(base,shine)],(x,0),(x,n))
    pg.draw.ellipse(out,(0,0,0,85),(n*.14,n*.86,n*.76,n*.12))
    w=max(2,n//75)
    def solid(draw):
        mask=pg.Surface((n,n),pg.SRCALPHA); draw(mask,(255,255,255),0)
        mask.blit(shade,(0,0),special_flags=pg.BLEND_RGBA_MULT); out.blit(mask,(0,0))
        if relief:
            for layer in bevel(mask,n): out.blit(layer,(0,0))
        draw(out,edge,max(1,w//2) if relief else w)
    for kind_,v in (art or FIGURES)[kind]+[P("14,86 86,86 90,91 84,97 16,97 10,91")]:
        if kind_=="p": solid(lambda s,c,width:pg.draw.polygon(s,c,[at(q) for q in v],width))
        elif kind_=="e": solid(lambda s,c,width:pg.draw.ellipse(s,c,(*at(v[:2]),*at(v[2:])),width))
        elif kind_=="l": pg.draw.lines(out,edge,False,[at(q) for q in v],w)
        else: pg.draw.circle(out,edge,at(v[:2]),v[2]*n/100)
    for x in range(20,85,8): pg.draw.circle(out,edge,at((x,91.5)),n/90)  # beaded plinth
    return pg.transform.smoothscale(out,(size,size))

def icon(name,size,c=IVORY):
    """Line icons on a 100x100 grid, drawn large and scaled down."""
    s=pg.Surface((200,200),pg.SRCALPHA)
    def l(*pts,w=9,closed=False):
        q=[(x*2,y*2) for x,y in pts]; pg.draw.lines(s,c,closed,q,w*2)
        for p in q: pg.draw.circle(s,c,p,w-1)
    def f(*pts): pg.draw.polygon(s,c,[(x*2,y*2) for x,y in pts])
    def o(x,y,r,w=9): pg.draw.circle(s,c,(x*2,y*2),r*2,w*2)
    def arc(a,b,r=30): l(*[(50+r*math.cos(math.radians(t)),54+r*math.sin(math.radians(t))) for t in range(a,b+1,15)])
    if name in ("undo","redo"):
        l((24,40),(62,40),(76,50),(78,64),(68,76),(40,76)); f((10,40),(34,20),(34,60))
        if name=="redo": s=pg.transform.flip(s,True,False)
    elif name=="restart": arc(-30,270); f((50,8),(72,24),(50,40))
    elif name=="flip": l((34,82),(34,30)); f((18,36),(34,12),(50,36)); l((68,18),(68,70)); f((52,64),(68,88),(84,64))
    elif name in ("save","load"):
        l((16,62),(16,84),(84,84),(84,62)); l((50,16),(50,60))
        if name=="save": f((30,46),(70,46),(50,68))
        else: f((30,32),(70,32),(50,8))
    elif name=="menu":
        for y in (26,50,74): l((20,y),(80,y))
    elif name=="play": f((28,16),(84,50),(28,84))
    elif name=="pause": l((36,22),(36,78),w=10); l((64,22),(64,78),w=10)
    elif name=="bulb": o(50,38,27); l((40,66),(60,66)); l((40,78),(60,78)); l((46,90),(54,90))
    elif name=="crown": f((14,74),(10,28),(32,48),(50,18),(68,48),(90,28),(86,74)); l((16,86),(84,86))
    elif name=="level":
        for x,y in ((22,66),(50,46),(78,22)): l((x,84),(x,y),w=10)
    elif name=="person": o(50,30,17); l((18,86),(24,62),(50,54),(76,62),(82,86))
    elif name=="side": o(50,50,36); pg.draw.rect(s,c,(100,40,66,120),border_top_right_radius=60,border_bottom_right_radius=60)
    elif name=="shield": l((50,10),(84,22),(78,66),(50,90),(22,66),(16,22),closed=True)
    elif name=="clock": o(50,50,38); l((50,28),(50,50),(66,60))
    elif name=="book": l((50,24),(14,16),(14,76),(50,84),(86,76),(86,16),closed=True); l((50,24),(50,84))
    elif name=="exit": l((48,14),(16,14),(16,86),(48,86)); l((38,50),(76,50)); f((68,32),(92,50),(68,68))
    return pg.transform.smoothscale(s,(size,size))

# one world per family of variants: backdrop, motif colour, dark and light squares, frame, accent
WORLDS={"shatranj":((20,40,72),(48,88,122),(46,92,108),(214,200,164),(30,38,62),(74,166,170)),
        "chaturanga":((84,26,28),(140,62,44),(146,60,38),(232,190,112),(72,32,20),(226,140,44))}

def lotus(surf,color,c,r,width=1):
    """Eight petals around a small centre."""
    for i in range(8):
        a=i*math.pi/4
        at=lambda d,t: (c[0]+d*math.cos(a+t),c[1]+d*math.sin(a+t))
        pg.draw.polygon(surf,color,[at(r*.25,0),at(r*.65,.3),at(r,0),at(r*.65,-.3)],width)
    pg.draw.circle(surf,color,c,max(2,r*.16),width)

def glow(size,color,strength=170):
    """Soft round light, brightest in the middle."""
    s=pg.Surface((size,size),pg.SRCALPHA); half=size//2
    for r in range(half,0,-2):
        pg.draw.circle(s,(*color,int(strength*(1-r/half)**.6)),(half,half),r)
    return s

# Procession: riders and animals. Original drawings, themed on the Indian chessmen Hyde illustrated (reproduced by Murray).
_EL=FIGURES["B"]; _ELEPHANT=_EL[:3]+_EL[8:10]+_EL[10:12]
_LEGS=lambda xs: [P(f"{x},62 {x+7},62 {x+7},84 {x},84") for x in xs]
PROCESSION={
"K":_ELEPHANT+[P("26,26 48,26 48,38 26,38"),L("26,32 48,32"),P("32,26 33,17 41,17 42,26"),E(32,8,10,10),
    L("46,26 46,6"),P("28,8 34,2 46,0 58,2 64,8"),D(46,1,3)],
"F":_LEGS((27,35,52,60))+[E(22,45,44,23),P("32,50 42,36 54,50"),P("58,52 66,34 68,20 78,16 90,24 88,30 76,30 72,44 68,62"),
    D(78,21),L("22,52 16,68"),P("36,40 38,24 48,24 50,40"),E(37,11,12,14),P("37,15 39,8 47,7 50,15"),L("50,28 62,12")],
"R":FIGURES["R"],
"B":_ELEPHANT+[P("26,30 54,30 54,38 26,38"),L("30,30 30,4"),P("30,4 56,10 30,19"),D(39,11,3)],
"N":[P("20,58 30,50 60,50 68,32 74,26 78,18 80,28 92,42 88,48 78,43 74,60 66,66 70,84 63,84 58,68 40,68 34,84 27,84 30,66"),
    D(79,33),L("20,56 11,66 14,78"),P("40,52 62,52 58,68 44,68"),P("42,50 43,32 55,32 58,50"),E(43,18,13,15),
    P("43,23 45,15 53,14 57,23"),L("54,38 66,30 64,8"),D(50,59,3)],
"P":[P("36,88 41,68 39,52 59,52 57,68 63,88 55,88 49,72 45,88"),E(40,33,18,19),P("39,39 42,30 49,26 57,30 59,39"),D(49,26),
    L("66,20 76,32 79,48 76,62 66,74"),L("66,20 66,74"),L("34,48 84,48"),P("80,43 90,48 80,53"),L("56,56 66,48")]}
_base=lambda w: P(f"{50-w},82 {50+w},82 {54+w},88 {46-w},88")
STAUNTON={
"K":[_base(20),P("34,82 42,44 58,44 66,82"),E(32,36,36,11),P("38,38 34,22 66,22 62,38"),P("46,22 46,14 39,14 39,8 46,8 46,1 54,1 54,8 61,8 61,14 54,14 54,22")],
"F":[_base(19),P("35,82 43,44 57,44 65,82"),E(33,37,34,10),P("37,39 27,16 39,28 42,11 50,26 58,11 61,28 73,16 63,39"),
    E(23,11,8,8),E(38,5,8,8),E(54,5,8,8),E(69,11,8,8)],
"R":[_base(21),P("32,82 36,42 64,42 68,82"),P("28,44 28,22 37,22 37,30 45,30 45,22 55,22 55,30 63,30 63,22 72,22 72,44")],
"B":[_base(19),P("36,82 44,54 56,54 64,82"),E(34,47,32,10),E(34,14,32,38),E(45,5,10,10),L("44,36 58,22")],
"N":[_base(20),P("30,82 34,66 44,52 30,56 22,48 30,36 42,28 44,14 52,24 58,20 72,34 76,54 70,82"),D(46,34,3),D(27,49),L("56,28 66,44 66,68")],
"P":[_base(17),P("34,82 43,54 57,54 66,82"),E(36,48,28,10),E(39,28,22,23)]}
for _art in (PROCESSION,STAUNTON): assert set(_art)==set("KFRBNP")
