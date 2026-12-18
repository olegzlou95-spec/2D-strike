import pygame as pg
from audio import Audio
from config import W,H,FPS
from entities import Player,Bot
from maps import Arena
from ui import UI

class Game:
    def __init__(self):
        pg.mixer.pre_init(44100,-16,1,512)
        pg.init()
        self.screen = pg.display.set_mode((W,H))
        pg.display.set_caption("2D Strike: CS2 Edition")
        self.ui = UI(self.screen)
        self.audio = Audio()
        self.running = True
        self.state,self.page = "menu","home"
        self.skin,self.index,self.level = 0,0,1
        self.side,self.preview = "CT","AK-47"

    def start(self):
        self.arena = Arena(self.index)
        self.score = {"CT":0,"T":0}
        self.round(16000)

    def round(self,cash):
        self.state = "play"
        self.time = 90
        self.shots,self.blasts,self.feed = [],[],[]
        self.player = Player(self.side,self.arena.spawns[self.side][0],"YOU")
        self.player.cash = min(cash,16000)
        self.people = [self.player]
        for team,points in self.arena.spawns.items():
            for i,pos in enumerate(points):
                if team!=self.side or i:
                    self.people.append(Bot(team,pos,team+"-"+str(i+1)))

    def can_buy(self):
        return self.player.hp and self.arena.zones[self.side].collidepoint(self.player.pos)

    def action(self,key):
        self.audio.play("click")
        if key=="quit":
            self.running = False
        elif key in ("home","inventory"):
            self.state,self.page = "menu",key
        elif key in ("CT","T"):
            self.side = key
        elif key=="weapon":
            items = ["AK-47","M4A4","AWP","Desert Eagle","P250"]
            self.preview = items[(items.index(self.preview)+1)%len(items)]
        elif key=="start":
            self.start()
        elif key=="resume":
            self.state = "play"
        elif isinstance(key,tuple):
            field,value = key
            if field=="buy":
                if self.state=="buy" and self.can_buy():
                    self.notice = self.player.buy(value)
            elif field=="map":
                self.index = value
            elif field=="level":
                self.level = value
            elif field=="skin":
                self.skin = value

    def event(self,e):
        if e.type==pg.QUIT:
            self.running = False
        elif e.type==pg.MOUSEBUTTONDOWN and e.button==1:
            for rect,key in self.ui.buttons:
                if rect.collidepoint(e.pos):
                    self.action(key)
                    self.ui.buttons.clear()
                    break
        elif e.type==pg.KEYDOWN:
            if e.key==pg.K_ESCAPE:
                if self.state=="play":
                    self.state = "pause"
                elif self.state in ("pause","buy"):
                    self.state = "play"
                elif self.state in ("end","menu"):
                    self.action("home")
            elif e.key==pg.K_b and self.state in ("play","buy") and self.can_buy():
                self.state = "buy" if self.state=="play" else "play"
                self.notice = ""
            elif self.state=="play" and self.player.hp:
                if e.key==pg.K_r:
                    self.player.gun.reload(self.audio)
                elif e.key in (pg.K_1,pg.K_2,pg.K_3):
                    self.player.equip(e.key-pg.K_0)
            self.ui.buttons.clear()

    def hit(self,a,b,damage):
        absorb = min(a.armor,int(damage*.3))
        a.armor -= absorb
        a.hp = max(0,a.hp-damage+absorb)
        a.hurt = .12
        if self.player in (a,b.owner):
            self.audio.play("hit")
        if not a.hp:
            self.feed.insert(0,(f"{b.owner.name} [{b.name}] {a.name}",5,b.owner.team))
            del self.feed[5:]
            b.owner.cash = min(16000,b.owner.cash+300)

    def update(self,dt):
        p = self.player if self.state!="menu" else None
        if self.state=="round":
            self.delay -= dt
            if self.delay<=0:
                self.round(p.cash+(3400 if self.winner==self.side else 2800))
            return
        if self.state!="play":
            return
        self.time = max(0,self.time-dt)
        self.feed = [(v,t-dt,c) for v,t,c in self.feed if t>dt]
        self.blasts = [(v,t-dt) for v,t in self.blasts if t>dt]
        for a in self.people:
            if not a.hp:
                continue
            a.tick(dt)
            if a is p:
                keys = pg.key.get_pressed()
                v = pg.Vector2(keys[pg.K_d]-keys[pg.K_a],keys[pg.K_s]-keys[pg.K_w])
                if v.length_squared():
                    p.move(v.normalize()*205*dt,self.arena)
                target = pg.mouse.get_pos()
                delta = target-p.pos
                if delta.length_squared():
                    p.face = delta.normalize()
                    if pg.mouse.get_pressed()[0]:
                        p.shoot(self,target)
            else:
                a.think(self,dt)
        self.shots = [b for b in self.shots if b.step(self,dt)]
        alive = {side:sum(a.hp>0 and a.team==side for a in self.people) for side in self.score}
        if not self.time or not min(alive.values()):
            self.winner = None
            self.result = "НИЧЬЯ"
            if alive["CT"]!=alive["T"]:
                self.winner = max(alive,key=alive.get)
                self.score[self.winner] += 1
                self.result = self.winner+" ВЫИГРАЛИ РАУНД"
            self.state,self.delay = "round",2.5
            if max(self.score.values())>=5:
                self.result = self.winner+" ВЫИГРАЛИ МАТЧ"
                self.state = "end"

    def run(self):
        clock = pg.time.Clock()
        while self.running:
            dt = min(clock.tick(FPS)/1000,.05)
            for event in pg.event.get():
                self.event(event)
            self.update(dt)
            self.ui.draw(self)
            pg.display.flip()
        pg.quit()

if __name__=="__main__":
    Game().run()

