"""Generates the Battle set, an Indo-Persian army. Run from the project root: python -m tools.make_war"""
import pygame as pg
from shatranj.theme import bevel
from .make_pieces import P, L, E, BASE

# material -> (shade, light): b base, g gilt, s steel, m mail, k scale armour, c army colour, d animal hide, f skin
ARMIES={"amber":dict(b=((188,162,114),(252,242,216)),g=((150,108,36),(250,214,116)),s=((118,128,142),(244,248,252)),
          m=((130,136,146),(222,228,234)),k=((150,116,56),(238,208,130)),c=((128,16,24),(222,62,58)),
          d=((168,150,124),(250,238,214)),f=((168,112,76),(236,188,140)),edge=(66,48,30)),
        "mewar":dict(b=((28,15,10),(112,72,50)),g=((120,86,34),(218,176,90)),s=((30,34,44),(128,138,156)),
          m=((34,36,44),(112,118,132)),k=((62,42,20),(160,116,56)),c=((8,52,84),(36,124,164)),
          d=((30,20,16),(112,82,62)),f=((92,56,36),(170,116,80)),edge=(212,166,84))}

def head(x,y):
    """Spired Persian helmet with nasal guard and mail curtain."""
    return [E("f",x-6,y,12,13),P("m",f"{x-8},{y+4} {x-10},{y+18} {x-4},{y+15} {x},{y+20} {x+4},{y+15} {x+10},{y+18} {x+8},{y+4} {x+5},{y+6} {x+4},{y+11} {x-4},{y+11} {x-5},{y+6}"),
        P("s",f"{x-8},{y+5} {x-7},{y-3} {x},{y-9} {x+7},{y-3} {x+8},{y+5}"),P("g",f"{x-9},{y+2} {x+9},{y+2} {x+9},{y+5} {x-9},{y+5}"),
        L("g",f"{x},{y-9} {x},{y-15}"),L("s",f"{x},{y+4} {x},{y+10}")]
def shield(x,y,r):
    return [E("g",x-r,y-r,2*r,2*r),E("c",x-r+2,y-r+2,2*r-4,2*r-4)]+[E("g",x+a*r*.35-2,y+b*r*.35-2,4,4) for a in (-1,1) for b in (-1,1)]
def spear(x0,y0,x1,y1):
    return [L("g",f"{x0},{y0} {x1},{y1}"),P("s",f"{x1-4},{y1+2} {x1},{y1-10} {x1+4},{y1+2} {x1},{y1+5}")]

ART={
"K":[L("g","80,83 80,10"),P("c","61,19 68,9 80,5 92,9 99,19 90,17 80,20 70,17"),E("g",77,1,6,6),
     P("c","30,83 34,46 66,46 72,83"),P("m","33,66 35,44 65,44 67,66 58,72 50,68 42,72"),P("s","40,46 60,46 58,64 42,64"),
     E("g",45,50,10,10),P("g","33,64 67,64 67,69 33,69"),*head(50,27),P("c","50,12 44,2 54,0 60,6 52,8"),
     P("s","27,56 19,42 14,26 15,10 19,24 25,38 32,52"),L("g","23,57 35,50"),E("m",27,50,11,11),*shield(69,63,12)],
"F":[P("c","34,83 38,50 62,50 68,83"),P("m","36,70 39,48 61,48 64,70 50,76"),P("g","37,66 63,66 63,71 37,71"),
     L("c","40,50 62,70"),*head(50,33),L("g","30,82 27,40"),E("s",19,28,16,16),P("s","27,22 30,30 27,34 24,30"),
     P("s","15,36 22,33 22,39"),P("s","39,36 32,33 32,39"),E("m",25,56,11,11),*shield(66,64,12)],
"P":[P("d","40,83 43,68 49,68 48,83"),P("d","53,68 59,68 62,83 54,83"),P("m","39,72 43,54 59,54 63,72 51,75"),
     P("c","41,66 61,66 61,70 41,70"),*head(51,40),*spear(72,83,72,24),E("m",63,58,10,9),
     L("s","42,68 27,81"),L("g","40,65 45,70"),*shield(36,64,11)],
"N":[L("d","17,54 8,66 11,80"),P("d","22,56 30,48 60,48 68,30 76,22 79,13 83,23 94,40 90,47 80,42 76,60 70,68 72,83 64,83 60,68 38,68 36,83 28,83 30,66"),
     P("k","20,52 32,46 62,46 72,40 78,58 70,72 58,66 40,66 28,74 22,64"),L("c","21,64 28,74 40,66 58,66 70,72 78,58"),
     P("s","76,21 82,22 93,39 88,43 79,32"),E("g",82,28,4,4),P("m","38,50 40,30 56,30 60,50"),P("c","44,48 58,48 60,66 52,66"),
     *head(48,17),*spear(18,58,90,9),P("c","76,18 62,8 74,8 84,13"),*shield(39,42,8)],
"B":[P("d","16,58 30,58 30,83 16,83"),P("d","46,58 60,58 60,83 46,83"),E("d",10,36,56,40),E("d",50,34,32,34),
     P("d","70,50 83,54 83,70 89,76 95,68 93,82 85,87 74,80 70,66"),P("m","13,46 56,42 58,66 46,76 30,70 16,74"),
     L("c","13,46 16,74 30,70 46,76 58,66"),E("d",46,38,17,28),P("s","62,35 76,34 82,52 74,62 66,50"),E("g",69,42,6,6),
     P("s","72,62 86,70 99,58 90,73 80,72"),P("g","14,30 52,28 52,46 14,46"),L("g","14,30 14,22"),
     *spear(17,34,12,10),*head(25,19),*head(42,18),*spear(52,34,62,8),*shield(33,38,7),E("m",72,47,4,4)],
"R":[L("g","24,60 24,6"),P("c","24,6 48,11 30,16 46,22 24,24"),P("m","34,50 36,32 52,32 55,50"),*head(44,20),
     L("g","62,14 74,24 76,38 72,50 62,56"),L("s","62,14 62,56"),L("g","46,36 80,35"),P("s","78,31 90,35 78,39"),
     P("c","16,48 66,48 76,36 86,34 80,48 74,68 20,68"),P("g","16,48 66,48 67,53 17,53"),*shield(62,60,8),
     E("g",24,54,34,34),E("d",30,60,22,22),L("g","41,55 41,87"),L("g","25,71 57,71"),L("g","29,59 53,83"),L("g","53,59 29,83"),
     E("s",36,66,10,10),P("s","41,71 70,78 92,70 72,86")]}

def pattern(kind,mask,n):
    """Rings for chain mail, overlapping arcs for scale armour."""
    out=pg.Surface((n,n),pg.SRCALPHA); step=n//42
    for row,y in enumerate(range(0,n,step*4//5 if kind=="m" else step)):
        for x in range((row%2)*step//2,n,step):
            if kind=="m": pg.draw.circle(out,(12,14,20,170),(x,y),step*.56,max(2,step//5))
            else: pg.draw.arc(out,(40,22,6,200),(x-step*.6,y-step*.6,step*1.2,step*1.2),3.3,6.1,max(2,step//5))
    out.blit(mask,(0,0),special_flags=pg.BLEND_RGBA_MIN)
    return out

def render(kind,army,n=640):
    c=ARMIES[army]; at=lambda p:(p[0]*n/100,p[1]*n/100)
    out=pg.Surface((n,n),pg.SRCALPHA)
    for i in range(6): pg.draw.ellipse(out,(0,0,0,18+i*9),(n*(.07+i*.02),n*(.87+i*.008),n*(.86-i*.04),n*(.12-i*.016)))
    grad={}
    for m,(lo,hi) in ((m,v) for m,v in c.items() if m!="edge"):
        g=grad[m]=pg.Surface((n,n),pg.SRCALPHA)
        for x in range(n):
            t=max(0,1-abs(x/n-.38)*2.1)
            pg.draw.line(g,[int(a+(b-a)*t) for a,b in zip(lo,hi)],(x,0),(x,n))
    for m,shape,v in BASE+ART[kind]:
        mask=pg.Surface((n,n),pg.SRCALPHA)
        if shape=="p": pg.draw.polygon(mask,(255,255,255),[at(q) for q in v])
        elif shape=="e": pg.draw.ellipse(mask,(255,255,255),(*at(v[:2]),*at(v[2:])))
        else: pg.draw.lines(mask,(255,255,255),False,[at(q) for q in v],n//48)
        paint=mask.copy(); paint.blit(grad[m],(0,0),special_flags=pg.BLEND_RGBA_MULT); out.blit(paint,(0,0))
        if m in "mk": out.blit(pattern(m,mask,n),(0,0))
        if shape!="l":
            if not (shape=="e" and v[2]<12):
                for layer in bevel(mask,n): out.blit(layer,(0,0))
            if shape=="p": pg.draw.lines(out,c["edge"],True,[at(q) for q in v],n//180)
            else: pg.draw.ellipse(out,c["edge"],(*at(v[:2]),*at(v[2:])),n//200)
    return out

if __name__=="__main__":
    pg.init()
    for army in ARMIES:
        for kind in "KFRBNP":
            pg.image.save(pg.transform.smoothscale(render(kind,army),(256,256)),f"shatranj/assets/pieces/war_{army}_{kind}.png")
    print("12 battle pieces written")
