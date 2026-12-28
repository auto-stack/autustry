"""Original indexed-colour scenery and maps for the desktop client.

All drawing happens during export. A fixed seed keeps the on-screen previews
and the two lighting palettes aligned, including the suspension cables.
"""
from math import sin, cos, hypot
from random import Random

from PIL import Image, ImageDraw


def blend(a, b, t):
    t = max(0, min(1, t))
    return tuple(round(x*(1-t) + y*t) for x, y in zip(a, b))


def rgb(h):
    return tuple(bytes.fromhex(h))


def skyline(night=False):
    r = Random(308)
    canvas = Image.new("RGB", (480, 270))
    draw = ImageDraw.Draw(canvas)
    box, line = draw.rectangle, draw.line
    if night:
        colors = "111735 283563 39678b 77b6b6 34587b 243d5f 1c2b48 172136"
        sun, cloud, accent = "#fff6cf", "#698cac", "#ffb25c"
    else:
        colors = "272943 955068 f88856 fccb78 bc6060 7f4657 462f46 262239"
        sun, cloud, accent = "#ffefad", "#ffcd84", "#ff9947"
    top, mid, low, horizon, far, hill, city, deep = map(rgb, colors.split())
    iron, ink, steel = "#162132", "#101725", "#3c4855"
    for y in range(270):
        a, b, t = (top, mid, y/69) if y < 69 else (
            (mid, low, (y-69)/43) if y < 112 else (low, horizon, (y-112)/48))
        line((0, y, 480, y), blend(a, b, round(t*16)/16))
    for _ in range(130):
        x, y = r.randrange(480), r.randrange(84)
        draw.point((x, y), blend(canvas.getpixel((x, y)), rgb("ffe6be"), r.random()*.75))
    for radius in (63, 54, 46):
        for y in range(106-radius, 107+radius):
            dx = int((radius**2-(106-y)**2)**.5)
            c = blend(canvas.getpixel((331, y)), rgb(sun[1:]), .09)
            line((331-dx, y, 331+dx, y), c)
    draw.ellipse((294, 69, 368, 143), sun)
    # Long cloud banks broken into short, stepped horizontal strokes.
    for _ in range(27):
        x, y = r.randrange(150, 501), r.randrange(34, 155)
        color = blend(canvas.getpixel((180, y)), rgb(cloud[1:]), .32)
        for j in range(r.randrange(3, 9)):
            u = x+r.randrange(-30, 26)
            box((u, y-j, u+r.randrange(8, 46), y-j+1), color)
    for i, shade in enumerate((far, hill, city)):
        for x in range(480):
            y = int(137+24*i+11*sin(x*.045+i)+5*sin(x*.112)+4*sin(x*.23)
                    +13*cos(x*.017)+r.uniform(-1, 1))
            line((x, y, x, 270), shade)
    for x in range(185, 491, 13):
        h = r.randrange(151, 186)
        box((x, h, x+12, 210), city)
        if x % 3:
            box((x+2, h-9, x+6, h), city)
            line((x+3, h-15, x+3, h), city)
            draw.point((x+3, h-15), accent)
        for j in range(3):
            line((x+1+j*4, h+5, x+2+j*4, h+5), accent)
    # Derrick, upper catwalk, hoist wheel and cable runs.
    def mast(x, y, foot, span):
        for side in (-1, 1):
            line((x+side*4, y, x+side*span, foot), ink, 3)
            line((x+side*4-2, y, x+side*span-2, foot), steel)
        for v in range(y, foot-15, 15):
            w = 4 + int((span-4)*(v-y)/(foot-y))
            line((x-w, v, x+w, v), iron, 2)
            line((x-w, v, x+w+2, v+15), iron, 2)
            line((x+w, v, x-w-2, v+15), iron, 2)
        box((x-8, y-3, x+8, y+2), ink)
        line((x, y-11, x, y), ink)
        box((x-1, y-12, x+1, y-11), accent)

    def cable(x, y, x2, y2, sag):
        line([(x+round((x2-x)*t/48),
               round(y+(y2-y)*t/48+sag*t*(48-t)/576)) for t in range(49)], iron)

    mast(255, 106, 207, 17)
    mast(417, 65, 212, 22)
    mast(463, 113, 214, 13)
    for slack in (16, 21):
        cable(255, 106, 417, 66, slack)
        cable(417, 68, 480, 109, slack-4)
        cable(165, 121, 255, 106, slack)
    for x, y in ((273, 108), (319, 105), (366, 93)):
        line((x, y, x, y+8), ink)
        box((x-5, y+7, x+5, y+14), iron)
        box((x-3, y+9, x+3, y+11), accent)
        line((x-6, y+14, x+6, y+14), ink)
    # Rail supports and a diagonal conveyor rising out of the valley.
    for x in range(190, 480, 15):
        y = 196-max(0, min(x-275, 125))//4
        line((x, y, x, 258), deep, 3)
        line((x, y+20, x+15, y), deep, 2)
        line((x, y, x+15, y+20), deep, 2)
        box((x, y-7, x+8, y-2), iron)
        line((x+1, y-6, x+7, y-6), accent)
    for offset, color, width in [(0, iron, 7), (-3, steel, 1), (2, ink, 2)]:
        line([(190, 196+offset), (275, 196+offset), (400, 165+offset), (480, 165+offset)], color, width)
    for x, y, w in [(377, 145, 23), (397, 132, 49), (437, 157, 42), (236, 177, 35)]:
        box((x, y, x+w, 253), iron)
        box((x+2, y+2, x+w//4, 225), steel)
        box((x-2, y-1, x+w+2, y+3), ink)
        line((x-1, y-2, x+w, y-2), steel)
        for j in range(x+4, x+w-4, 6):
            box((j, y+7, j+3, y+10), accent)
            box((j, y+15, j+3, y+17), ink)
        for j in range(x+3, x+w-3, 11):
            line((j, y-9, j, y-2), ink)
        line((x+2, y-9, x+w-5, y-9), ink)
    for x in (403, 415, 427):
        box((x, 109, x+7, 127), iron)
        box((x, 114, x+7, 118), "#9b4e44")
        box((x-1, 108, x+8, 110), ink)
    for i in range(4):
        x, y = 237+i*7, 67+int(3*sin(i*2))
        line([(x-3, y), (x, y+2), (x+3, y-1)], iron)
    for i, color in enumerate((deep, iron, ink)):
        for x in range(480):
            y = int(197+i*18+19*sin(x*.024)+7*sin(x*.085)+r.uniform(-2, 2))
            line((x, y, x, 270), color)
            if r.random() < .26:
                box((x, y-4, x+3, y), color)
            if r.random() < .07:
                draw.point((x, y+2), accent)
    # A dithered shadow keeps the left navigation readable in both palettes.
    px = canvas.load()
    for x in range(280):
        for y in range(270):
            t = min(.94, max(0, (271-x)/123))
            t = int(t*12 + ((x % 2)*2 + y % 2)/4)/12
            px[x, y] = blend(px[x, y], rgb("101927"), t)
    return canvas


def terrain(coast):
    """Two original topographic swatches. Each cell is a colour sample."""
    out = Image.new("RGB", (160, 88))
    draw = ImageDraw.Draw(out)
    rng = Random(90+coast)
    palette = ("123851 1a5363 337984 50a394 a6c89b 818769 595f57 485359 273447" if coast else
               "252337 482f41 683c44 905043 bd7146 d99858 ebbb79 785358 3b3646").split()
    for y in range(88):
        for x in range(160):
            u, v = x/15, y/11
            level = sin(u+.4*sin(v))+cos(v-.3*u)+.52*sin(u*2.5-v*1.7)+rng.uniform(-.2,.2)
            level += (x-88)/32 if coast else 1.8*sin(hypot(x-85, y-36)/5)
            draw.point((x, y), "#"+palette[max(0, min(8, int(level+4)))])
    for x, y in ((35, 27), (108, 58), (128, 22)):
        draw.rectangle((x-3, y-3, x+3, y+3), "#1a293b", "#fff0c7")
        draw.point((x, y), "#ffce73")
    return out

# Six original block glyphs. The shadow sits on the pixel grid at 1x and 2x.
def wordmark():
    glyphs = {
        "A": (14, 27, 27, 31, 27, 27, 27),
        "U": (27, 27, 27, 27, 27, 27, 14),
        "T": (31, 31, 14, 14, 14, 14, 14),
        "S": (15, 24, 24, 14, 3, 3, 30),
        "R": (30, 27, 27, 30, 27, 27, 27),
        "Y": (27, 27, 27, 14, 14, 14, 14),
    }
    out = Image.new("RGBA", (141, 24))
    d = ImageDraw.Draw(out)
    for lift, color in ((3, "#8f4a35"), (1, "#d98343"), (0, "#fff2d1")):
        for i, char in enumerate("AUTUSTRY"):
            for y, row in enumerate(glyphs[char]):
                for x in range(5):
                    if row & (16 >> x):
                        a, b = i*18+x*3, y*3+lift
                        d.rectangle((a, b, a+2, b+2), color)
    return out


def badge(is_map):
    out = Image.new("RGBA", (14, 14))
    d = ImageDraw.Draw(out)
    c = "#ffbd72"
    if is_map:
        d.line([(1, 3), (5, 1), (9, 3), (13, 1), (13, 10), (9, 12),
                (5, 10), (1, 12), (1, 3)], c)
        d.line((5, 2, 5, 9), c)
        d.line((9, 4, 9, 11), c)
    else:
        for x, y in [(5, 3), (10, 7), (4, 11)]:
            d.line((1, y, 13, y), c)
            d.rectangle((x-1, y-1, x+1, y+1), c)
    return out
