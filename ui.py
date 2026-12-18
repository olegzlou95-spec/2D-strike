import pygame as pg
from functools import lru_cache
from config import *
from maps import NAMES
D,R,V = pg.draw,pg.Rect,pg.Vector2

# Each byte describes a column of a 5 by 7 glyph.
glyph = dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ", """
7e0909097e 7f49494936 3e41414122 7f4141221c 7f49494941 7f09090901
3e41495132 7f0808087f 00417f4100 2040413f01 7f08142241 7f40404040
7f020c027f 7f0408107f 3e4141413e 7f09090906 3e4151215e 7f09192946
2649494932 01017f0101 3f4040403f 1f2040201f 7f2018207f 6314081463
0304780403 6151494543""".split()))
glyph.update({a:glyph[b] for a,b in zip("АВЕКМНОРСТХ","ABEKMHOPCTX")})
glyph.update(dict(zip("БГДЁЖЗИЙЛПУФЦЧШЩЪЫЬЭЮЯ","""
7f49494931 7f01010101 603e21217f 7c55545445 63147f1463 2241494936
7f1008047f 7e1109057e 403e01017f 7f0101017f 070848483f 0e117f110e
3f20203f60 070808087f 7f407f407f 3f203f207f 017f484830 7f4830007f
7f48484830 224149493e 7f083e413e 460909097f""".split())))
glyph.update(dict(zip("0123456789-:$/.+[]","""
3e4549513e 00427f4000 6251494946 2241494936 1814127f10 2745454539
3e49494932 0171090503 3649494936 264949493e 0808080808 0036360000
244a7f4a12 6010080403 0060600000 08083e0808 007f414100 0041417f00""".split())))

@lru_cache(512)
def label(value,size,color):
    surf = pg.Surface((max(1,len(value)*6*size),7*size),pg.SRCALPHA)
    for i,c in enumerate(value.upper()):
        for x,b in enumerate(bytes.fromhex(glyph.get(c,""))):
            for y in range(7):
                if b>>y&1:
                    D.rect(surf,color,((6*i+x)*size,y*size,size,size))
    return surf

def txt(s,value,x,y,n=2,c=WHITE,center=False):
    a = label(str(value),n,c)
    s.blit(a,(x-a.get_width()//2 if center else x,y))

def panel(s,r,alpha=222):
    layer = pg.Surface(r[2:],pg.SRCALPHA)
    layer.fill((*BG,alpha))
    s.blit(layer,r[:2])

def rifle(s,pos,face,skin,name,scale):
    base,trim = SKINS[skin][1:]
    def point(x,y):
        return V(pos)+(face*x+V(-face.y,face.x)*y)*scale
    def box(x,y,w,h,c):
        D.polygon(s,c,[point(x,y),point(x+w,y),point(x+w,y+h),point(x,y+h)])
    dark = (28,32,39)
    if name=="HE":
        D.circle(s,(98,126,69),point(8,0),int(5*scale))
        box(6,-6,5,2,GOLD)
        return
    small = name in ("P250","Desert Eagle")
    end = 15 if small else 39 if name=="AWP" else 31
    if not small:
        box(-14,-3,15,6,dark)
        box(-13,-2,9,4,base)
        box(9,2,5,7,dark)
        box(10,6,5,2,trim)
    box(1,1,4,7,dark)
    box(4,-1,end-4,2,dark)
    box(-1,-3,12 if small else 22,6,dark)
    box(0,-2,10 if small else 20,4,base)
    for x in range(2,10 if small else 19,5):
        box(x,-2,2,4,trim)
    if name=="AWP":
        box(2,-6,12,3,dark)
        box(12,-7,3,5,trim)
    elif name=="M4A4":
        box(2,-5,9,2,dark)
    elif name=="AK-47":
        box(12,8,5,2,base)

class UI:
    def __init__(self,s):
        self.s = s
        self.buttons = []

    def button(self,r,title,action,on=False,n=2):
        r = R(r)
        self.buttons.append((r,action))
        hover = r.collidepoint(pg.mouse.get_pos())
        D.rect(self.s,GOLD if on else (64,78,91) if hover else (39,49,61),r,0,4)
        txt(self.s,title,r.centerx,r.centery-7*n//2,n,BG if on else WHITE,True)

    def lobby(self,g):
        s = self.s
        s.fill(BG)
        c = TEAM[g.side]
        for i in range(-400,1300,52):
            D.line(s,(27,34,43),(i,720),(i+360,60),2)
        for radius in (192,211,284):
            D.circle(s,(44,55,66),(485,378),radius,2)
        panel(s,(0,0,W,74))
        txt(s,"2D STRIKE",30,26,3,GOLD)
        for i,(name,key) in enumerate(zip(["Играть","Инвентарь","Выход"],["home","inventory","quit"])):
            self.button((262+i*186,14,174,46),name,key,g.page==key)
        txt(s,"$16000",914,29,2,GOLD)
        txt(s,"РАНГ  /  СЕРЕБРО",1050,29)
        txt(s,"CS2 EDITION",36,111,2,MUTE)
        txt(s,g.side,34,147,8,c)
        txt(s,"05 / 05",37,225,2,MUTE)
        # Original operator silhouette
        black = (12,17,24)
        coat = (51,78,103) if g.side=="CT" else (125,83,56)
        D.ellipse(s,black,(304,586,360,39))
        for sign in (-1,1):
            x = 485+sign*56
            D.line(s,coat,(485+sign*39,421),(x,572),65)
            D.rect(s,(34,43,51),(x-28,492,56,48),0,11)
            D.rect(s,black,(x-38,563,76,41),0,12)
        D.rect(s,coat,(380,246,210,210),0,48)
        D.rect(s,(32,42,52),(411,251,148,192),0,18)
        for x in range(421,548,33):
            D.rect(s,(53,63,69),(x,376,27,54),0,4)
        D.rect(s,black,(430,143,110,130),0,47)
        D.rect(s,coat,(422,126,126,80),0,35)
        D.rect(s,(21,28,33),(427,188,116,43),0,13)
        D.rect(s,c,(439,197,92,16),0,7)
        D.line(s,WHITE,(451,200),(477,200),2)
        txt(s,g.side,485,271,3,c,True)
        for a,b in [((388,286),(355,369)),((578,289),(628,359))]:
            D.line(s,coat,a,b,58)
            D.circle(s,coat,a,29)
            D.circle(s,black,b,32)
        rifle(s,(446,335),V(1,-.12).normalize(),g.skin,g.preview,10)
        for p in [(452,380),(604,352)]:
            D.circle(s,(28,34,40),p,23)
        self.button((373,642,103,48),"CT","CT",g.side=="CT")
        self.button((484,642,103,48),"T","T",g.side=="T")
        txt(s,SKINS[g.skin][0],482,616,2,GOLD,True)
        panel(s,(838,110,404,576))
        if g.page=="inventory":
            txt(s,"ИНВЕНТАРЬ",868,141,3)
            for i,(name,base,trim) in enumerate(SKINS):
                y = 201+73*i
                self.button((868,y,344,60),name,("skin",i),g.skin==i)
                D.rect(s,base,(876,y+8,9,44))
                D.rect(s,trim,(886,y+8,5,44))
            self.button((868,593,344,60),g.preview+"  +","weapon")
        else:
            txt(s,"КОМАНДНЫЙ БОЙ",865,142,3)
            txt(s,"ДО 5 ПОБЕД   /   90 СЕК",867,187,2,MUTE)
            txt(s,"КАРТА",867,248,2,GOLD)
            for i,name in enumerate(NAMES):
                self.button((867+176*i,281,165,65),name,("map",i),g.index==i)
            txt(s,"СЛОЖНОСТЬ БОТОВ",867,391,2,GOLD)
            for i,name in enumerate(LEVELS):
                self.button((867+116*i,427,108,52),name,("level",i),g.level==i)
            txt(s,"B  /  ЗАКУПКА НА БАЗЕ",867,526,2,MUTE)
            self.button((867,575,342,80),"ИГРАТЬ","start",True,4)

    def game(self,g):
        s,p = self.s,g.player
        s.blit(g.arena.floor,(0,0))
        for side,z in g.arena.zones.items():
            txt(s,side,z.centerx,z.y+23,2,TEAM[side],True)
        for a in g.people:
            c = TEAM[a.team]
            if not a.hp:
                D.circle(s,(65,58,56),a.pos,8,2)
                continue
            if a is p:
                D.circle(s,WHITE,a.pos,19,2)
            D.circle(s,BG,a.pos,15)
            D.circle(s,c,a.pos,13)
            rifle(s,a.pos+a.face*6,a.face,g.skin if a is p else 0,a.gun.name,1)
            D.circle(s,(37,46,57),a.pos-a.face*3,8)
            if a.flash:
                D.circle(s,(255,222,127),a.pos+a.face*31,6)
            if a.hurt:
                D.circle(s,(255,89,72),a.pos,16,2)
        for b in g.shots:
            if b.he:
                D.circle(s,BG,b.pos,6)
                D.circle(s,GOLD,b.pos,4)
            else:
                D.line(s,(255,236,163),b.pos,b.pos-b.direction*13,3)
        for pos,t in g.blasts:
            D.circle(s,GOLD,pos,int(136*(1-t/.33)),max(1,int(t*32)))
        panel(s,(0,0,W,52))
        txt(s,NAMES[g.index],22,19,2,MUTE)
        txt(s,"CT  "+str(g.score["CT"]),484,15,3,TEAM["CT"])
        t = int(g.time+.99)
        txt(s,f"{t//60}:{t%60:02}",640,15,3,WHITE,True)
        txt(s,str(g.score["T"])+"  T",724,15,3,TEAM["T"])
        txt(s,"ESC / ПАУЗА",1110,19,2,MUTE)
        for i,(line,life,side) in enumerate(g.feed):
            y = 60+i*31
            panel(s,(870,y,398,28))
            txt(s,line,884,y+7,2,TEAM[side])
        panel(s,(0,665,W,55))
        txt(s,f"HP {p.hp}",18,681,3,WHITE if p.hp>30 else (250,92,72))
        txt(s,f"БРОНЯ {p.armor}",166,685,2,TEAM["CT"])
        txt(s,"$"+str(p.cash),311,685,2,GOLD)
        if g.can_buy():
            txt(s,"B / КУПИТЬ",443,685)
        w = p.gun
        txt(s,"ПЕРЕЗАРЯДКА" if w.loading else f"[{p.slot}] "+w.name,847,674)
        txt(s,SKINS[g.skin][0],847,697,2,GOLD)
        txt(s,f"{w.ammo}/{w.reserve}",1116,682,3)
        if not p.hp:
            txt(s,"ВЫ ВЫБЫЛИ",640,685,2,GOLD,True)
        if g.state=="play":
            x,y = pg.mouse.get_pos()
            for v in (V(1,0),V(-1,0),V(0,1),V(0,-1)):
                D.line(s,(110,255,158),V(x,y)+v*4,V(x,y)+v*11,2)
        else:
            panel(s,(0,0,W,H),163)
            if g.state=="buy":
                panel(s,(300,111,680,504))
                txt(s,"ЗАКУПКА  /  $"+str(p.cash),338,150,3,GOLD)
                for i,(item,cost) in enumerate(SHOP.items()):
                    self.button((338+i%2*310,215+i//2*80,292,64),item+"  $"+str(cost),("buy",item))
                txt(s,g.notice,640,474,2,GOLD,True)
                self.button((338,520,602,57),"B / ЗАКРЫТЬ","resume",True)
            else:
                txt(s,"ПАУЗА" if g.state=="pause" else g.result,640,245,4,GOLD,True)
                if g.state=="pause":
                    self.button((470,340,340,58),"ПРОДОЛЖИТЬ","resume",True)
                if g.state in ("pause","end"):
                    self.button((470,420,340,58),"В ЛОББИ","home")

    def draw(self,g):
        self.buttons.clear()
        pg.mouse.set_visible(g.state!="play")
        if g.state=="menu":
            self.lobby(g)
        else:
            self.game(g)

