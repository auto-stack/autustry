"""Original 16 px terrain tiles and 48 px survey installations for AGE."""
from math import cos, hypot, sin
from random import Random
from PIL import Image, ImageDraw


def swatch(spec):
    return ["#"+s for s in spec.split()]


def corners():
    pic = Image.new("RGBA", (16, 16))
    d = ImageDraw.Draw(pic)
    for x, i in ((0, 1), (15, -1)):
        for y, j in ((0, 1), (15, -1)):
            d.line((x, y+4*j, x, y, x+4*i, y), "#fff69a")
    return pic


# Each theme has four substrates, a raised shelf and a paved service track.
DESERT = [
    "76505a 86575a 95615b a5695d b4755f",
    "9d6051 ab705a b9795b c58560 dc9667",
    "b97758 c78a5e d59966 e4a770 efba80",
    "82565a 905e59 a16858 b8755e c58c69",
    "382a3d 4a3649 644252 874e52 a96858",
    "443946 524654 645560 796775 958179",
]
SHORE = [
    "102c45 133957 174664 1b536d 32677b",
    "18536a 1d6578 257a88 2e9297 56b4ad",
    "56918a 71a397 95b8a0 a9c697 d3d89a",
    "466968 53796c 67876c 84996e abb57a",
    "202f43 2c4154 3d5960 52736b 718c74",
    "263747 344856 455967 546d76 749393",
]


def ground(coast, kind, mask, variant):
    """Four bits describe the north, east, south and west edges of one tile."""
    pal = SHORE if coast else DESERT
    a, b, c, e, f = swatch(pal[kind])
    rng = Random(variant + kind*413 + mask*7)
    pic = Image.new("RGB", (16, 16), c)
    d = ImageDraw.Draw(pic)
    for _ in range(14):
        x, y = rng.randrange(16), rng.randrange(16)
        d.line((x, y, x+rng.randrange(1, 5), y), rng.choice([b, c, e]))
    if kind == 5:
        d.rectangle((0, 0, 15, 15), b, a)
        d.line((1, 14, 1, 1, 14, 1), c)
        d.line((4, 8, 12, 8), a)
        d.line((4, 9, 12, 9), c)
        for x, y in ((2, 2), (13, 13)):
            d.point((x, y), f)
        if mask & 5:
            for x in (1, 9):
                d.line((x, 2, x+4, 2), "#e89e59")
        elif not mask & 10:
            for y in (1, 9):
                d.line((2, y, 2, y+4), "#e89e59")
    elif kind == 4:
        for _ in range(5):
            x, y = rng.randrange(-4, 13), rng.randrange(-4, 12)
            d.polygon([(x,y+2),(x+3,y),(x+7,y+1),(x+6,y+4),(x+1,y+5)], b)
            d.line((x,y+2,x+3,y,x+6,y+1), e)
        if mask & 1:
            d.line((0,1,4,1,5,0,15,0), f)
        if mask & 8:
            d.line((0,0,0,15), e)
        if mask & 2:
            d.line((15,0,15,15), a)
        if mask & 4:
            for x in range(0, 16, 4):
                y = rng.randrange(6, 10)
                d.rectangle((x,y,x+3,15), a)
                d.rectangle((x,y,x+2,y+4), b)
                d.line((x,y,x+3,y), f)
                d.line((x,y+1,x,y+3), e)
                d.point((x+2,y+6), c)
    elif coast and kind <= 1:
        for _ in range(4):
            x, y = rng.randrange(13), rng.randrange(16)
            d.line((x, y, x+2, y), e)
            if variant == 2:
                d.point((x+3, y-1), f)
    elif variant in (1, 4):
        for _ in range(3):
            x, y = rng.randrange(3, 13), rng.randrange(2, 12)
            d.rectangle((x,y+1,x+2,y+2), a)
            d.line((x,y,x+1,y), f)
    # Break up the square grid with irregular contour bands at transitions.
    if kind < 4 and mask:
        for side in range(4):
            if not mask & (1 << side):
                continue
            edge = Image.new("RGBA", (16, 16))
            brush = ImageDraw.Draw(edge)
            depth = rng.randrange(2, 6)
            foam = coast and kind == 1
            for x in range(16):
                depth = min(6, max(1, depth+rng.choice([-1,0,0,1])))
                brush.line((x,0,x,depth), f if foam else e)
                brush.point((x,depth), "#b1e5cb" if foam else b)
                if rng.random() < .34:
                    brush.point((x,depth+2), f if foam else a)
            edge = edge.rotate(-90*side)
            pic.paste(edge,(0,0),edge)
    if not coast and kind in (1, 2, 3) and variant == 5:
        for _ in range(2):
            x, y = rng.randrange(4,12), rng.randrange(4,12)
            d.ellipse((x-3,y,x+3,y+2),"#805052")
            d.polygon([(x-3,y),(x-2,y-3),(x+1,y-4),(x+3,y-2),(x+2,y+1)],"#794754")
            d.line((x-3,y,x-2,y-3,x+1,y-4),"#f1a065")
            d.point((x,y-2),"#be755c")
    if coast and kind in (2, 3) and variant in (3, 4):
        for _ in range(6):
            x, y = rng.randrange(2, 14), rng.randrange(5, 15)
            d.ellipse((x-2,y-3,x+2,y+1), "#385b59")
            d.line((x-1,y-2,x,y-4,x+2,y-2), "#b6c269")
            d.point((x,y-1), "#6e9c60")
    return pic


def installation(kind, coast):
    """Layered machinery, shadows, pipe runs and status lamps."""
    pic = Image.new("RGBA", (48, 48))
    d = ImageDraw.Draw(pic)
    ink, dark, low, steel, silver, rim = swatch("141b2b 212d40 374456 576679 8c9daa c7d4cf")
    red, gold, light = swatch("a34531 ee873c ffd276" if not coast else "156578 26c2c3 b3fff0")

    def plate(x, y, w, h, face, raised=2):
        pts = [(x+2,y),(x+w-3,y),(x+w-1,y+2),(x+w-1,y+h-3),
               (x+w-3,y+h-1),(x+2,y+h-1),(x,y+h-3),(x,y+2)]
        d.polygon([(i,j+raised) for i,j in pts], ink)
        d.polygon(pts, face, ink)
        d.line((x+2,y+1,x+w-3,y+1), rim)
        d.line((x+2,y+h-2,x+w-3,y+h-2), low)

    def disk(x, y, r, fill, edge):
        d.ellipse((x-r,y-r,x+r,y+r), fill, edge)

    if kind == "ore":
        rng = Random(31)
        for _ in range(65):
            x,y = rng.randrange(4,44), rng.randrange(6,42)
            if hypot(x-24,y-24)>19:
                continue
            r = rng.randrange(2,5)
            d.ellipse((x-r,y,x+r,y+r), "#14213385")
            d.polygon([(x-r,y),(x,y-r-2),(x+r,y-1),(x+1,y+r)],red,ink)
            d.polygon([(x-r+1,y),(x,y-r-1),(x+1,y+r-1)],gold)
            d.line((x-1,y-1,x,y-r+1),light)
        return pic

    d.polygon([(6,12),(36,10),(47,20),(47,44),(42,47),(12,47),(5,38)], "#13152686")
    plate(3,5,41,38,low)
    plate(6,7,35,32,dark)
    for i in (4,37):
        for j in (5,34):
            d.rectangle((i,j,i+5,j+6), steel, ink)
            d.line((i+1,j+1,i+4,j+1),rim)
            d.line((i+1,j+3,i+4,j+3),gold)
    for x in range(13,36,4):
        d.line((x,41,x+1,40), light)
    if kind == "hub":
        for x,y in [(7,18),(34,18),(18,6),(18,29)]:
            plate(x,y,10,10,gold)
        disk(23,24,14,ink,dark)
        for r,fc,ol in [(14,steel,ink),(12,silver,rim),(10,dark,ink),(8,red,gold),
                        (6,gold,light),(4,light,rim),(2,"#fffce3",light)]:
            disk(23,21,r,fc,ol)
        for i in range(8):
            x,y = round(23+12*cos(i*.785)), round(21+12*sin(i*.785))
            d.rectangle((x-1,y-1,x+1,y+1),ink)
            d.point((x,y), gold)
    elif kind == "array":
        for x in (7,23):
            for y in (5,21):
                plate(x,y,16,15,"#316395")
                for j in (4,8,12):
                    d.line((x+j,y+2,x+j,y+12),"#82c9db")
                for j in (5,9):
                    d.line((x+2,y+j,x+13,y+j),"#5f97b8")
                d.line((x+2,y+6,x+5,y+3),"#d2f1f1")
    elif kind == "tank":
        for x in (14,32):
            d.rectangle((x-8,11,x+8,31),steel,ink)
            disk(x,30,8,low,ink)
            for i,c in ((-7,silver),(-5,rim),(-3,silver),(3,low),(5,dark)):
                d.line((x+i,14,x+i,32),c,2)
            for y in (18,28):
                d.rectangle((x-8,y,x+8,y+3),gold,ink)
            disk(x,11,8,silver,ink)
            disk(x,11,5,steel,rim)
            disk(x,11,2,low,ink)
    elif kind == "relay":
        for x in (9,30):
            plate(x,24,9,11,red)
        plate(13,14,20,19,steel)
        disk(22,17,14,low,ink)
        disk(22,15,14,rim,ink)
        disk(21,15,11,silver,steel)
        disk(22,16,6,steel,rim)
        d.line((23,18,32,6),dark,3)
        d.line((22,17,31,6),light)
        disk(32,5,3,gold,ink)
        d.point((32,4),"white")
    else:
        for i in range(3):
            x = 8+i*11
            plate(x,9,11,26,(gold,silver,red)[i])
            for y in range(13,31,4):
                d.line((x+2,y,x+8,y), dark)
    return pic
