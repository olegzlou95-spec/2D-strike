import pygame as pg
from config import TEAM,W,H
from random import Random
V = pg.Vector2
R = pg.Rect
NAMES = ["Dust 2D","Mirage 2D"]
LAYOUTS = [
 [(192,52,54,143),(192,455,54,210),(196,280,86,86),
  (347,162,165,52),(348,316,52,166),(328,557,146,52),
  (513,260,76,76),(511,426,76,76),(604,52,72,101),
  (602,550,76,115),(694,193,52,172),(698,429,169,51),
  (817,98,115,50),(832,236,76,76),(836,546,82,82),
  (1018,52,52,173),(981,316,88,88),(1018,492,52,173)],
 [(160,171,164,50),(162,491,165,50),(213,302,58,108),
  (388,52,57,126),(383,245,65,68),(381,394,67,69),(391,530,55,135),
  (517,154,228,48),(526,505,223,48),(538,285,58,142),
  (676,286,58,140),(812,52,61,125),(805,248,124,48),
  (806,410,124,48),(816,538,58,127),(958,139,70,70),
  (957,509,70,70),(1017,282,57,142),(1110,184,80,40),(1110,483,80,40)]]

class Arena:
    def __init__(self,index):
        self.index = index
        self.bounds = R(12,52,1256,613)
        self.zones = {"CT":R(22,236,120,240),"T":R(1138,236,120,240)}
        self.spawns = {s:[V(z.centerx,z.centery+i) for i in (0,-83,83,-42,42)]
                       for s,z in self.zones.items()}
        self.walls = [R(*w) for w in LAYOUTS[index]]
        self.blocks = [r.inflate(26,26) for r in self.walls]
        self.nodes = [V(x,y) for x in range(32,1260,40) for y in range(72,655,40)
                      if not any(r.collidepoint(x,y) for r in self.blocks)]
        self.floor = pg.Surface((W,H))
        self.paint()

    def clear(self,a,b,wide=False):
        return not any(r.clipline(a,b) for r in (self.blocks if wide else self.walls))

    def paint(self):
        s = self.floor
        d = pg.draw
        rng = Random(64)
        s.fill((18,22,29))
        base = [(145,122,91),(93,120,127)][self.index]
        s.set_clip(self.bounds)
        for y in range(52,H,42):
            for x in range(-45 if y%84==10 else 0,W,90):
                n = rng.randint(-6,6)
                d.rect(s,tuple(v+n for v in base),(x,y,89,41))
        for _ in range(2000):
            p = rng.randrange(W),rng.randrange(H)
            d.circle(s,tuple(v-14 for v in base),p,rng.choice([1,1,2]))
        for side,z in self.zones.items():
            d.rect(s,TEAM[side],z,2,8)
            for x in range(z.x+10,z.right-10,15):
                d.line(s,TEAM[side],(x,z.y),(x-7,z.y+9),3)
        for r in self.walls:
            d.rect(s,(53,49,46),r.move(6,7),0,4)
        for r in self.walls:
            d.rect(s,(46,47,50),r,0,4)
            box = r.w==r.h or abs(r.w-r.h)<6
            d.rect(s,(144,86,48) if box else [(205,179,142),(177,176,160)][self.index],r.inflate(-6,-6),0,3)
            q = r.inflate(-15,-15)
            if box:
                for a,b in [(q.topleft,q.bottomright),(q.bottomleft,q.topright)]:
                    d.line(s,(210,153,87),a,b,6)
                d.rect(s,(231,178,109),q,3)
            else:
                d.rect(s,(115,112,105),q,2)
                for p in (q.topleft,q.bottomright,q.topright,q.bottomleft):
                    d.circle(s,(71,72,69),p,3)
        s.set_clip(None)

