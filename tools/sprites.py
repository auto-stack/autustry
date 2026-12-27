"""Build the 32 px Autustry reef tile strip. Requires Pillow, no source art."""

from pathlib import Path
from random import Random

from PIL import Image, ImageDraw

SIZE = 32
OUT = Path(__file__).resolve().parents[1] / "game" / "art" / "reef.png"
INK = "071421"


class Tile:
    def __init__(self, turn=0):
        self.image = Image.new("RGBA", (SIZE, SIZE))
        self.draw = ImageDraw.Draw(self.image)
        self.turn = turn

    def xy(self, x, y):
        for _ in range(self.turn):
            x, y = SIZE - 1 - y, x
        return x, y

    def rect(self, color, x, y, u, v):
        a, b = self.xy(x, y)
        c, d = self.xy(u, v)
        self.draw.rectangle((min(a, c), min(b, d), max(a, c), max(b, d)), "#" + color)

    def line(self, color, *points):
        self.draw.line([self.xy(x, y) for x, y in points], "#" + color)

    def poly(self, color, *points):
        self.draw.polygon([self.xy(x, y) for x, y in points], "#" + color)

    def oct(self, color, x, y, w, h, cut=2):
        u, v = x + w - 1, y + h - 1
        self.poly(color, (x + cut, y), (u - cut, y), (u, y + cut), (u, v - cut),
                  (u - cut, v), (x + cut, v), (x, v - cut), (x, y + cut))


def sea(t, seed):
    rng = Random(seed)
    t.rect("0d3043", 0, 0, 31, 31)
    for i in range(7):
        x, y = rng.randint(2, 24), 2 + i * 4
        t.oct(rng.choice(("0c2d40", "0e3447", "0f3749")), x - 2, y - 1, 10, 4, 1)
        t.line("123d50", (x, y), (x + 2, y), (x + 3, y - 1), (x + 5, y - 1))
    for _ in range(8):
        x, y = rng.randint(0, 29), rng.randint(0, 31)
        t.rect("174356", x, y, x + rng.randint(0, 2), y)
    x, y = [(6, 9), (20, 25), (15, 13), (3, 20)][seed]
    t.line("1c5362", (x, y), (x + 3, y), (x + 4, y - 1), (x + 7, y - 1))
    t.rect("38818a", x + 4, y - 1, x + 5, y - 1)
    t.rect("2b6979", x + 1, y + 2, x + 1, y + 2)


def reef(t, seed, rich=False):
    sea(t, seed)
    rocks = (
        [(10, 12), (20, 13), (16, 18)],
        [(21, 9), (11, 20)],
        [(16, 14)],
        [(9, 10), (16, 16), (22, 20)],
    )[seed]
    for x, y in rocks:
        t.oct("124758", x - 10, y - 7, 20, 18, 6)
        t.oct("17596a", x - 9, y - 6, 18, 16, 5)
        t.oct("237884", x - 8, y - 5, 15, 13, 5)
        t.line("49aba8", (x - 8, y), (x - 5, y - 3), (x - 3, y - 3))
        t.line("77d4c0", (x, y + 8), (x + 4, y + 8), (x + 6, y + 6))
        t.rect("44a8aa", x - 4, y + 10, x, y + 10)
    rng = Random(seed + 812)
    for i in range(7):
        x, y = rng.randint(5, 23), rng.randint(10, 20)
        t.oct("143649", x, y, 5, 5, 1)
        t.oct("446371", x, y, 4, 3, 1)
    for x, y in rocks:
        t.oct("0a2735", x - 6, y - 3, 13, 12, 4)
        t.oct("224051", x - 5, y - 3, 11, 10, 3)
        t.poly("37596a", (x - 5, y), (x, y), (x, y + 5), (x - 4, y + 3))
        t.oct("537282", x - 5, y - 4, 10, 6, 2)
        t.line("819ba0", (x - 5, y - 2), (x - 3, y - 4), (x, y - 4))
    if rich:
        for x, y, h in ((12, 16, 8), (16, 15, 12), (21, 15, 7), (17, 21, 8), (8, 22, 4)):
            t.poly("522837", (x - 4, y - h + 4), (x, y - h), (x + 3, y - h + 2),
                   (x + 3, y), (x, y + 3), (x - 4, y))
            t.poly("dc5620", (x - 3, y - h + 4), (x, y - h + 1), (x + 2, y - h + 3),
                   (x + 2, y), (x, y + 2), (x - 3, y))
            t.rect("ff9e31", x - 2, y - h + 3, x, y)
            t.line("fff18d", (x - 2, y - h + 3), (x, y - h + 1), (x + 2, y - h + 3))


def deck(t):
    t.rect("0b2534", 0, 0, 31, 31)
    t.oct("162537", 0, 0, 32, 32)
    t.oct("51677b", 1, 1, 30, 29)
    t.oct("25364b", 1, 2, 30, 29)
    t.oct("33495d", 2, 2, 28, 27)
    t.oct("2d4256", 4, 4, 24, 23, 4)
    t.line("435569", (4, 23), (8, 27), (23, 27), (27, 23))
    for x in (3, 27):
        for y in (3, 26):
            t.rect("17293a", x, y, x + 1, y + 2)
            t.rect("81939b", x, y, x + 1, y)
    t.rect("51657a", 13, 15, 18, 15)
    t.rect("51657a", 15, 13, 15, 17)


def belt(t, selected):
    t.rect(INK, 0, 0, 31, 31)
    t.rect("112935", 0, 7, 31, 24)
    for x in range(0, 32, 4):
        t.rect("1e3943", x, 7, x, 24)
        t.rect("0b1d2a", x + 1, 7, x + 1, 24)
    for y in (1, 25):
        t.rect("253a4e", 0, y, 31, y + 5)
        t.rect("537084", 0, y, 31, y)
        t.rect("182837", 0, y + 5, 31, y + 5)
        for x in (1, 17):
            t.rect(INK, x, y, x + 4, y + 5)
            t.rect("75939f", x + 1, y, x + 3, y + 3)
            t.rect("3a5b6c", x + 1, y + 2, x + 3, y + 4)
            t.rect("27b8ad", x + 8, y + 2, x + 11, y + 2)
    for x, color in ((4, "347a7a"), (11, "157d78"), (13, "59f5ca")):
        t.poly(color, (x, 9), (x + 5, 9), (x + 11, 15), (x + 11, 16),
               (x + 5, 22), (x, 22), (x + 6, 16), (x + 6, 15))
    t.line("d3ffe1", (13, 9), (18, 9), (24, 15), (24, 16))
    if selected:
        for _ in range(4):
            t.rect("ffb423", 0, 0, 31, 1)
            t.rect("fff7b4", 0, 0, 7, 1)
            t.rect("fff7b4", 24, 0, 31, 1)
            t.turn = (t.turn + 1) % 4


def platform(t):
    deck(t)
    t.oct(INK, 2, 2, 28, 29, 6)
    t.oct("536c7f", 3, 3, 26, 25, 6)
    t.oct("162537", 4, 4, 24, 23, 6)


def drill(t):
    platform(t)
    for _ in range(4):
        t.oct(INK, 2, 2, 10, 11)
        t.oct("a53622", 3, 3, 8, 9)
        t.oct("ff7228", 3, 3, 8, 6)
        t.rect("ffcd67", 5, 3, 8, 4)
        t.rect("562937", 5, 7, 8, 7)
        t.rect("f68a29", 13, 4, 18, 5)
        t.turn += 1
    t.turn = 0
    t.oct(INK, 5, 5, 22, 23, 7)
    t.oct("ad3a19", 6, 6, 20, 20, 6)
    t.oct("ffa72e", 6, 6, 20, 17, 6)
    t.oct("472536", 7, 7, 18, 17, 5)
    for _ in range(4):
        t.rect("ffe2a2", 14, 6, 17, 8)
        t.rect("cc5323", 14, 9, 17, 9)
        t.turn += 1
    t.turn = 0
    t.oct("141d27", 9, 9, 14, 14, 4)
    t.poly("d55c1c", (10, 10), (21, 10), (21, 14), (16, 23), (10, 14))
    for y, x, u in ((11, 10, 21), (15, 11, 20), (19, 14, 17)):
        t.line("8d3117", (x, y + 3), (u, y + 1))
        t.line("ffa939", (x, y + 2), (u, y))
        t.line("fff6bd", (x, y + 1), (u, y - 1))
    t.rect("fff6bd", 15, 21, 16, 22)


def dock(t):
    deck(t)
    t.oct(INK, 2, 2, 28, 29, 3)
    t.oct("b96d24", 3, 3, 26, 26)
    t.oct("ffcd41", 3, 3, 26, 23)
    t.rect("ffe990", 5, 3, 26, 4)
    t.rect(INK, 7, 5, 24, 27)
    for x in (4, 25):
        for y in (8, 19):
            t.rect("855128", x, y, x + 2, y + 5)
            t.rect("ffe984", x, y, x + 2, y + 2)
    for x, body, edge in ((8, "f3a229", "fff291"), (16, "c85d25", "ffb94b")):
        t.rect(body, x, 5, x + 6, 13)
        t.rect(edge, x, 5, x + 6, 5)
        for u in range(x + 1, x + 6, 2):
            t.rect("824426", u, 7, u, 11)
    t.rect("515973", 7, 15, 24, 23)
    for y in (16, 18, 20):
        t.rect("2e3547", 7, y, 24, y)
    t.rect("ffe15e", 8, 22, 23, 23)
    for x in (9, 14, 19):
        t.line("342d37", (x, 23), (x + 1, 22))
        t.line("342d37", (x + 1, 23), (x + 2, 22))
    t.rect("5afec7", 12, 25, 19, 25)


def turret(t):
    platform(t)
    t.oct("126294", 3, 4, 24, 24, 6)
    t.oct("48d7f5", 3, 3, 24, 21, 6)
    t.oct("133758", 4, 4, 22, 19, 6)
    for y in (10, 16):
        t.rect(INK, 14, y, 30, y + 5)
        t.rect("5f899f", 16, y + 1, 28, y + 3)
        t.rect("c2eef0", 16, y + 1, 28, y + 1)
        t.rect("24679e", 26, y, 29, y + 4)
        t.rect("9feaff", 26, y, 29, y)
        t.rect("3bf6ff", 30, y + 1, 30, y + 3)
    t.oct(INK, 4, 6, 16, 20, 4)
    t.oct("126ca5", 5, 7, 14, 17, 4)
    t.oct("20adf0", 5, 7, 14, 14, 3)
    t.line("91faff", (5, 12), (5, 10), (8, 7), (15, 7), (18, 10))
    t.oct("142c49", 7, 10, 8, 9)
    for y in (11, 14, 17):
        t.rect("5dffff", 9, y, 12, y)
    t.rect("a5ffff", 16, 12, 17, 16)


def cargo(t):
    t.oct(INK, 8, 8, 16, 17, 3)
    t.oct("ac3a1a", 9, 9, 14, 15)
    t.oct("ff952f", 9, 9, 14, 12)
    t.rect("ffdc68", 11, 9, 20, 10)
    t.rect("ca4d14", 11, 12, 20, 18)
    t.poly("fff9bb", (12, 15), (15, 12), (16, 12), (19, 15), (16, 18), (15, 18))
    t.rect("ffcc38", 14, 15, 17, 16)
    for x in (11, 18):
        t.rect("622d23", x, 20, x + 2, 22)


def drone(t):
    for turn in (0, 1):
        def wing(c, *p):
            t.poly(c, *((x, 31 - y if turn else y) for x, y in p))
        wing(INK, (6, 15), (11, 4), (23, 1), (27, 1), (22, 7), (25, 13), (15, 15))
        wing("c53236", (8, 14), (12, 5), (24, 2), (20, 8), (23, 13))
        wing("ff6941", (9, 12), (12, 5), (24, 2), (18, 7))
        wing("ffb360", (10, 10), (12, 5), (19, 4), (13, 7))
        y = 7 if not turn else 19
        t.oct(INK, 16, y, 12, 6, 1)
        t.rect("ac393c", 17, y + 1, 24, y + 4)
        t.rect("ff8051", 17, y + 1, 24, y + 1)
        t.rect("ff5a30", 26, y + 1, 28, y + 4)
        t.rect("ffdf81", 26, y + 2, 30, y + 3)
    t.poly(INK, (1, 15), (11, 9), (19, 9), (23, 16), (19, 22), (11, 22), (1, 16))
    t.poly("ff463b", (3, 15), (12, 10), (18, 10), (20, 16), (18, 20), (12, 20), (3, 16))
    t.line("ffbb7a", (3, 15), (12, 10), (17, 10))
    t.oct("541e33", 8, 12, 8, 8)
    t.oct("ffae49", 8, 13, 5, 6, 1)
    t.rect("fff7a4", 8, 14, 11, 16)


def effect(t, target):
    for turn in range(4):
        t.turn = turn
        if target:
            t.line("892445", (4, 12), (4, 4), (12, 4))
            t.line("ff4151", (5, 11), (5, 5), (11, 5))
            t.line("ffe6ad", (6, 11), (6, 6), (11, 6))
            t.rect("ff6549", 15, 2, 16, 8)
        else:
            t.poly("ff5c29", (16, 16), (5, 4), (14, 10), (17, 2), (18, 11), (23, 6))
            t.rect("ffcc39", 9, 2, 10, 3)
            t.rect("fff7b0", 20, 5, 21, 6)
            t.poly("ffc332", (16, 16), (10, 9), (15, 12), (17, 7), (19, 12), (21, 14))
    if not target:
        t.oct("ffffd1", 12, 12, 8, 8)


def tiles():
    for seed in range(4):
        t = Tile()
        sea(t, seed)
        yield t.image
    for seed in range(4):
        t = Tile()
        reef(t, seed)
        yield t.image
    t = Tile()
    deck(t)
    yield t.image
    for turn in range(4):
        t = Tile(turn)
        belt(t, False)
        yield t.image
    for building in (drill, dock, turret, cargo, drone):
        t = Tile()
        building(t)
        yield t.image
    yield Tile().image
    for target in (False, True):
        t = Tile()
        effect(t, target)
        yield t.image
    t = Tile()
    reef(t, 0, rich=True)
    yield t.image
    for turn in range(4):
        t = Tile(turn)
        belt(t, True)
        yield t.image


if __name__ == "__main__":
    strip = Image.new("RGBA", (SIZE * 26, SIZE))
    for index, sprite in enumerate(tiles()):
        strip.paste(sprite, (SIZE * index, 0))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    strip.save(OUT)
