import pygame as pg
from array import array
from math import sin, pi
from random import Random

class Audio:
    def __init__(self):
        self.bank = {}
        rng = Random(87)
        try:
            if not pg.mixer.get_init():
                pg.mixer.init(44100,-16,1)
            rate,fmt,channels = pg.mixer.get_init()
            if fmt != -16:
                return
            for name,hz,length,noise in [
                ("P250",220,.14,.56),("Desert Eagle",116,.28,.48),
                ("M4A4",176,.13,.42),("AK-47",130,.19,.63),
                ("AWP",75,.49,.58),("HE",52,.65,.7),
                ("hit",490,.088,.35),("click",900,.055,.12),
                ("reload",380,.36,.78)]:
                buf = array("h")
                for i in range(int(rate*length)):
                    t = i/rate
                    x = t/length
                    if name == "reload":
                        x = (t%.18)/.18
                    a = sin(2*pi*hz*t*(1-.38*x))
                    sample = int(9800*(1-x)**4*((1-noise)*a+noise*rng.uniform(-1,1)))
                    buf.extend([sample]*channels)
                self.bank[name] = pg.mixer.Sound(buffer=buf)
        except (pg.error, OSError):
            self.bank.clear()

    def play(self,name):
        try:
            if name in self.bank:
                self.bank[name].play()
        except pg.error:
            self.bank.clear()

