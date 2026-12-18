import pygame as pg
import random as rng
from collections import deque
from config import GUNS,SHOP
V = pg.Vector2

class Weapon:
    def __init__(self,name):
        self.name = name
        _,self.slot,self.size,self.damage,self.delay,self.duration,self.spread = GUNS[name]
        self.ammo = self.size
        self.reserve = 0 if self.slot==3 else self.size*5
        self.cool = self.loading = 0

    def reload(self,audio):
        if self.reserve and self.ammo<self.size and not self.loading:
            self.loading = self.duration
            audio.play("reload")

    def tick(self,dt):
        self.cool = max(0,self.cool-dt)
        if self.loading:
            self.loading = max(0,self.loading-dt)
            if not self.loading:
                n = min(self.reserve,self.size-self.ammo)
                self.reserve -= n
                self.ammo += n

class Player:
    def __init__(self,team,pos,name):
        self.team,self.pos,self.name = team,V(pos),name
        self.hp,self.armor,self.cash = 100,0,16000
        self.bag = {2:Weapon("P250")}
        self.slot = 2
        self.face = V(1 if team=="CT" else -1,0)
        self.flash = self.hurt = 0

    @property
    def gun(self):
        return self.bag[self.slot]

    def equip(self,slot):
        if slot in self.bag and slot!=self.slot:
            self.gun.loading = 0
            self.slot = slot

    def buy(self,item):
        if self.cash < SHOP[item]:
            return "Недостаточно денег"
        if item=="Броня":
            if self.armor==100:
                return "Броня полная"
            self.armor = 100
        else:
            gun = Weapon(item)
            if gun.slot==3 and 3 in self.bag:
                return "Уже есть"
            self.bag[gun.slot] = gun
            self.equip(gun.slot)
        self.cash -= SHOP[item]
        return "Куплено"

    def move(self,delta,arena):
        for i in range(2):
            q = self.pos.copy()
            q[i] += delta[i]
            if arena.bounds.inflate(-26,-26).collidepoint(q) and arena.clear(self.pos,q,True):
                self.pos = q

    def tick(self,dt):
        for gun in self.bag.values():
            gun.tick(dt)
        self.flash = max(0,self.flash-dt)
        self.hurt = max(0,self.hurt-dt)

    def shoot(self,g,target,error=0):
        w = self.gun
        if w.cool or w.loading:
            return
        if not w.ammo:
            w.reload(g.audio)
            return
        w.ammo -= 1
        w.cool = w.delay
        angle = error+w.spread
        g.shots.append(Bullet(self,self.face.rotate(rng.uniform(-angle,angle)),w,self.pos.distance_to(target)))
        if self.slot==3:
            self.slot = 1 if 1 in self.bag else 2
            del self.bag[3]
            g.audio.play("click")
        else:
            self.flash = .055
            g.audio.play(w.name)

class Bullet:
    def __init__(self,owner,direction,w,distance):
        self.owner,self.pos,self.direction = owner,owner.pos.copy(),direction
        self.name,self.damage = w.name,w.damage
        self.he = w.slot==3
        self.remaining = min(420,distance) if self.he else 1500
        self.fuse = 1.05

    def step(self,g,dt):
        length = min(self.remaining,dt*(490 if self.he else 1100))
        while length>0:
            n = min(5,length)
            q = self.pos+self.direction*n
            if not g.arena.bounds.collidepoint(q) or not g.arena.clear(self.pos,q):
                self.remaining = 0
                break
            self.pos = q
            self.remaining -= n
            length -= n
            if not self.he:
                for a in g.people:
                    if a.hp and a.team!=self.owner.team and a.pos.distance_to(q)<=14:
                        g.hit(a,self,self.damage)
                        return False
        if self.he:
            self.fuse -= dt
            if self.fuse>0:
                return True
            g.audio.play("HE")
            g.blasts.append((self.pos,.32))
            for a in g.people:
                dist = a.pos.distance_to(self.pos)
                if a.hp and a.team!=self.owner.team and dist<136 and g.arena.clear(self.pos,a.pos):
                    g.hit(a,self,int(self.damage*(1-dist/136))+1)
            return False
        return self.remaining>0

def route(arena,start,end):
    if arena.clear(start,end,True):
        return [end]
    if not hasattr(arena,"graph"):
        bounds = arena.bounds.inflate(-26,-26)
        nodes = [V(p) for wall in arena.blocks for r in [wall.inflate(8,8)]
                 for p in (r.topleft,r.topright,r.bottomleft,r.bottomright)
                 if bounds.collidepoint(p) and arena.clear(p,p,True)]
        arena.graph = {tuple(p):[q for q in nodes if p!=q and arena.clear(p,q,True)] for p in nodes}
    queue = deque([[V(p)] for p in arena.graph if arena.clear(start,p,True)])
    seen = {tuple(path[0]) for path in queue}
    while queue:
        path = queue.popleft()
        if arena.clear(path[-1],end,True):
            return path+[end]
        for q in arena.graph[tuple(path[-1])]:
            if tuple(q) not in seen:
                seen.add(tuple(q))
                queue.append(path+[q])
    return []

class Bot(Player):
    def __init__(self,team,pos,name):
        super().__init__(team,pos,name)
        self.buy(rng.choice(["AK-47","M4A4","Desert Eagle"]))
        self.armor = 50
        self.path = []
        self.target = None
        self.wait = 0

    def think(self,g,dt):
        enemies = [a for a in g.people if a.hp and a.team!=self.team]
        visible = [a for a in enemies if g.arena.clear(self.pos,a.pos)]
        target = min(visible,key=lambda a:self.pos.distance_squared_to(a.pos),default=None)
        if target is not self.target:
            self.wait = (.65,.38,.19)[g.level]
            self.target = target
        if not self.gun.ammo:
            if not self.gun.reserve:
                self.equip(2)
            self.gun.reload(g.audio)
        if target:
            self.path = []
            offset = target.pos-self.pos
            if offset.length_squared():
                self.face = offset.normalize()
            self.wait -= dt
            if self.wait<=0:
                self.shoot(g,target.pos,(11,6,2)[g.level])
                if rng.random()<.23:
                    self.wait = (.55,.32,.18)[g.level]
        else:
            if not self.path:
                self.path = route(g.arena,self.pos,rng.choice(g.arena.nodes))
            if self.path:
                v = self.path[0]-self.pos
                if v.length()<4:
                    self.path.pop(0)
                else:
                    self.face = v.normalize()
                    old = self.pos.copy()
                    self.move(self.face*dt*(110+15*g.level),g.arena)
                    if old==self.pos:
                        self.path = []

