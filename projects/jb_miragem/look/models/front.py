"""The face of the hotel: windows that are only a picture (nothing behind them), capitals, lanterns, the fountain. Origin of everything on a wall = in the plane of the wall, +x = out of it, z = 0 the sill."""
from kit import *
import math
def sash(k, w, h, x=1.7, mat="iron_sea", bars=1, cross=(.66, .33)):
    k.box((.7, 0, h / 2), (.8, w, h), "pane_day")
    for s in (-1, 1): k.box((x, s * (w / 2 - 1.6), h / 2), (2, 3.2, h), mat)
    for z in (1.8, h - 1.6): k.box((x, 0, z), (1.9, w - 6.4, 3.4), mat)
    k.box((x + .25, 0, h / 2), (2, 3.4, h - 6.6), mat)
    for z in cross: k.box((x - .3, 0, h * z), (1.3, w - 6.6, 1.5 if z > .5 else 1), mat)
    for s in (-1, 1): k.box((x - .4, s * w / 4, h / 2), (1.1, 1, h - 6.8), mat)
def frame(k, w, h, mat="white", head=True, sill=True):
    for s in (-1, 1): k.box((2, s * (w / 2 + 4), h / 2), (4, 8, h), mat, .5, 1); k.box((2.9, s * (w / 2 + 6.4), h / 2), (4, 2.2, h - .2), mat, .4, 1)
    k.box((2.2, 0, h + 4.2), (4.4, w + 16.4, 8.4), mat, .5, 1)
    if head: k.box((2, 0, h + 12), (3.6, w + 14, 7), mat, .3, 1); k.box((4.6, 0, h + 17.2), (9, w + 24, 3), mat, .8, 1); k.box((5.6, 0, h + 19.9), (11.2, w + 29, 2.2), mat, .7, 1); [k.box((3.4, s * (w / 2 + 4), h + 11.6), (5.4, 6.6, 7.6), mat, .8, 1) for s in (-1, 1)]; k.box((4, 0, h + 7), (6.4, 9, 15), mat, 1, 1)
    if sill: k.box((4.4, 0, -2), (8.8, w + 24, 4), mat, .8, 1); k.box((2, 0, -6.6), (4, w + 14, 5.4), mat, .5, 1); [k.box((3, s * (w / 2 - 2), -8.6), (5.6, 7, 9), mat, 1.2, 1) for s in (-1, 1)]
def shutter(k, y, h, mat="seamid", w=27):
    for s in (-1, 1): k.box((1.9, y + s * (w / 2 - 1.8), h / 2), (2.6, 3.6, h), mat, .35, 1)
    for z in (2.2, h * .52, h - 2.2): k.box((1.85, y, z), (2.4, w - 7.3, 4.2), mat)
    n = 13
    for i in range(n):
        z = 5.4 + (h - 11) * (i + .5) / n
        if abs(z - h * .52) > 3.4: k.box((1.7, y, z), (.5, w - 7.3, 6), mat, turn=(0, 32, 0))
    k.box((3.2, y - math.copysign(w / 2 - 3, y), h * .3), (1, 1.6, 5), "iron", .2, 1)
@model("front_window", budget=1800, sharp=35)
def window(k):
    """84 x 94, louvered shutters in sea green, folded back"""
    sash(k, 84, 94); frame(k, 84, 94); shutter(k, 64.5, 92); shutter(k, -64.5, 92); [k.box((.5, s * 64.5, z), (1.4, 5, 4), "iron") for s in (-1, 1) for z in (10, 84)]
def around(k, h): frame(k, 100, h); shutter(k, 72.5, h - 2); shutter(k, -72.5, h - 2); [k.box((.5, s * 72.5, z), (1.4, 5, 4), "iron") for s in (-1, 1) for z in (10, h - 10)]
@model("front_frame", budget=1700, sharp=35)
def frame_(k): around(k, 94)        # for real windows 100 x 94 and 100 x 84: only frame and shutters, the room behind has the bars
@model("front_frame84", budget=1700, sharp=35)
def frame84(k): around(k, 84)
def awning(k, w, z, out=40, drop=30, lip=9):
    """a cloth on two iron arms, ivory and coral stripes down the slope, each ends in a round tongue"""
    n = 11; P = [(.2, z), (out * .5, z - drop * .42), (out, z - drop)]; ring = P + [(x - .5, q - .9) for x, q in P[::-1]]; step = w / n
    for i in range(n):
        y0 = -w / 2 + i * step + .04; y1 = y0 + step - .08; c, m = (y0 + y1) / 2, "coral" if i % 2 else "canvas"; k.loft([[(x, y, q) for x, q in ring] for y in (y0, y1)], m)
        k.plate([(y1, .3), (y0, .3)] + [(c + (y1 - y0) / 2 * math.sin(t), -lip * .5 - lip * .5 * math.cos(t)) for t in (-1.5, -.8, 0, .8, 1.5)], .7, m, at=(out - .9, 0, z - drop - .6), turn=(90, 0, 90))
    for s in (-1, 1): y = s * (w / 2 - 2.5); k.tube([(-.3, y, z - drop - 14), (out - 1.2, y, z - drop - 1.6)], .7, "iron", 6); k.box((.5, y, z - drop - 14), (1.6, 3, 5), "iron", .3, 1)
    k.tube([(out - 1.3, -w / 2 + .5, z - drop - 1.7), (out - 1.3, w / 2 - .5, z - drop - 1.7)], .8, "iron", 6)
def balcony(k, w, deep, z=-10, h=38):
    """stone plate on consoles, belly rail of sea green iron. z = its floor"""
    k.box((deep / 2, 0, z - 3), (deep, w, 6), "white", .8, 1); k.box((deep / 2 + 1, 0, z - .8), (deep + 3.4, w + 5, 2.6), "white", .8, 1); k.box((deep / 2 - 2, 0, z - 8), (deep - 4, w - 6, 4.4), "white", .5, 1)
    for y in (-w / 2 + 14, w / 2 - 14): k.loft([[(x, y + s * 4.5, q) for x, q in ((.2, z - 9.5), (deep - 9, z - 9.5), (deep - 8, z - 13), (deep * .5, z - 17), (deep * .26, z - 27), (6, z - 33), (.2, z - 34))] for s in (-1, 1)], "white"); k.cyl((deep - 11.5, y - 5.4, z - 13.5), 3.6, 10.8, "white", 10, turn=(-90, 0, 0))
    belly = lambda q: [(0, 0), (1.6, h * .12), (4.6, h * .3), (3.4, h * .52), (.6, h * .78), (0, h)][q]
    o = deep - 1.5; W = w / 2 - 1.5; n = round(w / 7.5); way = [(1.5, -W), (o, -W), (o, W), (1.5, W)]
    for i in range(1, n): y = -W + 2 * W * i / n; k.tube([(o + belly(q)[0], y, z + 1 + belly(q)[1]) for q in range(6)], .42, "iron_sea", 4)
    for s in (-1, 1):
        for i in range(1, 6): x = 1.5 + (o - 1.5) * i / 6; k.tube([(x, s * (W + belly(q)[0]), z + 1 + belly(q)[1]) for q in range(6)], .42, "iron_sea", 4)
        k.box((o, s * W, z + h / 2 + 1), (1.8, 1.8, h + 1), "iron_sea", .3, 1); k.ball((o, s * W, z + h + 5), 2, "brass", 10, 6)
    for q, r in ((h + 1.4, 1.1), (3, .6)): k.tube([(x, y, z + q) for x, y in way], r, "iron_sea", 6)
@model("front_balcony", budget=3600, sharp=35)
def balcony_window(k):
    """glass door with balcony, shutters and awning: for the fine rooms"""
    for p in k.group(lambda: sash(k, 84, 102, cross=(.72, .28))): p.move(0, 0, -8)
    for p in k.group(lambda: frame(k, 84, 102, sill=False)): p.move(0, 0, -8)
    balcony(k, 132, 36); awning(k, 104, 110, 46, 30)
@model("front_awning", budget=700, sharp=35)
def awning_(k): awning(k, 118, 0, 44, 32)
@model("front_rail", budget=2200, sharp=35)
def rail_(k): balcony(k, 150, 30, 0, 36)
@model("front_arched", budget=1500, sharp=35)
def arched(k):
    """round head, 84 wide, 100 high: the top floor"""
    w, h, r = 84, 100, 42; head = arc(r, 0, 180, 12, (0, h - r)); k.plate([(-r, 0), (r, 0)] + head[0:], .7, "pane_day", at=(.4, 0, 0), turn=(90, 0, 90))
    band = lambda R, d, x, m: k.loft([[(x0, q * math.cos(a), h - r + q * math.sin(a)) for x0, q in ((x, R), (x, R + d), (x + 3.6, R + d), (x + 3.6, R))] for a in [math.pi * i / 14 for i in range(15)]], m)
    band(r, 8, .2, "white"); band(r + 5.6, 2.8, 1.2, "white"); band(r - 3.2, 3, -.9, "iron_sea")
    for s in (-1, 1): k.box((2, s * (r + 4), (h - r) / 2), (3.6, 8, h - r), "white"); k.box((3.2, s * (r + 4), h - r - 2), (6.2, 11, 5), "white", .8, 1); k.box((1.7, s * (r - 1.6), (h - r) / 2), (2, 3.2, h - r), "iron_sea")
    k.box((1.9, 0, h / 2 - 1), (2, 3, h - 2), "iron_sea"); k.box((1.6, 0, h - r), (1.6, w - 6, 2), "iron_sea"); k.box((1.6, 0, (h - r) / 2), (1.3, w - 6, 1.2), "iron_sea"); k.box((1.6, 0, 1.6), (1.7, w - 6, 3.2), "iron_sea")
    for s in (-1, 1): k.box((1.5, s * 21, (h - r + 34.6) / 2), (1, 1, h - r + 34.6), "iron_sea")
    k.loft([[(x, y * q, z) for y, z in ((-1, h - 1), (1, h - 1), (1.5, h + 13), (-1.5, h + 13))] for x, q in ((-.1, 4), (6.5, 4), (7.5, 3.4))], "white"); k.box((4.4, 0, -2), (8.8, w + 22, 4), "white", .8, 1); k.box((2, 0, -6.4), (4, w + 12, 5), "white", .5, 1)
@model("front_capital", budget=1700, sharp=40)
def capital(k):
    """for a flat pilaster 36 wide: two rows of palm leaves and two curls. 40 high"""
    k.box((3.3, 0, 20), (7.6, 34, 35), "white"); k.box((6, 0, 1.4), (12, 40, 2.8), "white", 1.1, 2); k.box((7, 0, 37.4), (15, 48, 4.4), "white", .9, 1)
    def leaf(y, z, h, w, out):
        R = []
        for t, f, q in ((0, 1, 0), (.3, .98, .3), (.6, .92, .62), (.82, .8, .86), (.95, .6, 1), (1, .36, .96)): x = 7 + out * t ** 3; b = w / 2 * f; R.append([(x - .6, y - b, z + h * q), (x + 1, y - b * .5, z + h * q), (x + 1.9, y, z + h * q), (x + 1, y + b * .5, z + h * q), (x - .6, y + b, z + h * q)])
        k.loft(R, "white")
    for y in (-14, 0, 14): leaf(y, 3, 15, 12.6, 4)
    for y in (-7, 7): leaf(y, 3.4, 24, 12, 5)
    for s in (-1, 1): k.tube([(8 + 2 * i / 20, s * (18 - (6.2 - .26 * i) * math.cos(.42 * i) * 1), 27 + (6.2 - .26 * i) * math.sin(.42 * i)) for i in range(20)], [1.7 - .05 * i for i in range(20)], "white", 6); k.ball((10, s * 18, 27), 1.8, "white", 8, 6)
    k.ball((9, 0, 32), 4, "white", 10, 6, size=(.8, 1, 1))
@model("front_lantern", budget=4200, sharp=42)
def lantern(k):
    """cast iron lamp post of the court, three globes, 168 high"""
    m = "iron_sea"; k.lathe([(12, 0), (12, 4), (10.5, 5.5), (10.5, 12), (9, 14), (6.5, 18), (6.2, 30), (7.4, 32), (7.4, 34), (5, 37), (3.6, 44), (3.3, 60), (2.6, 108), (3.8, 110), (3.8, 113), (2.6, 115), (2.3, 138), (4.5, 142), (5.2, 145)], m, 16)
    for i in range(8): a = math.pi * i / 4; k.box((6.4 * math.cos(a), 6.4 * math.sin(a), 24), (1.4, 1.8, 11), m, .3, 1, turn=(0, 0, 45 * i))
    globe = lambda x, y, z, r: (k.lathe([(1.4, -7), (4.6, -3), (5, -1), (4.4, 0)], m, 12, (x, y, z)), k.ball((x, y, z + r * .9), r, "lit_soft", 16, 10), k.lathe([(3.4, 0), (3.6, 1), (1, 3), (.8, 5), (0, 6)], "brass", 10, (x, y, z + r * 1.86)))
    globe(0, 0, 148, 9.5); k.lathe([(5.4, 0), (5.4, 1.2), (3, 2)], "brass", 14, (0, 0, 113))
    for s in (-1, 1): k.tube(curve([(0, s * 2, 112), (0, s * 10, 108), (0, s * 20, 112), (0, s * 23, 122), (0, s * 23, 126)], 12), 1.3, m, 7); globe(0, s * 23, 132, 7.6); k.tube([(0, s * (3 + 7 * (1 - i / 14) * math.cos(i * .5) + 4), 120 + 6 * (1 - i / 14) * math.sin(i * .5)) for i in range(14)], .7, m, 5)
@model("front_fountain", budget=15000, sharp=40)
def fountain(k):
    """basin 300 wide, two bowls like open flowers, a brass sun on top. Same outline as the gray one"""
    S = "marble"; k.loft([[(r * math.cos(a), r * math.sin(a), z) for r, z in ((131, 1), (131, 22), (130, 25.4), (132, 28), (147, 28), (151.5, 26), (151.5, 23), (147, 20), (145.5, 8), (149, 5), (153, 4), (153, 0), (140, 0))] for a in [2 * math.pi * i / 48 for i in range(48)]], S, closed=True)
    k.cyl((0, 0, 14), 131.4, 3, "water_pool", 48); k.lathe([(38, 5), (38, 16), (34, 20), (30, 22)], S, 16)
    for i in range(8):        # shells in the basin wall
        a = 45 * i + 22.5; p = k.group(lambda: (k.box((149.5, 0, 14), (5, 15, 21), S, .8, 1), k.ball((152.2, 0, 15), 5.5, "brass", 12, 6, size=(.3, 1, 1)))); [q.turn(z=a) for q in p]
    k.lathe([(22, 21), (24, 24), (22, 27), (15, 31), (12.5, 40), (14, 52), (18, 58), (19, 62), (15, 66), (13, 72), (16, 82)], S, 20)
    def bowl(R, z, n, h):
        N = n * 4; ring = lambda f: [(R * r * (1 + .075 * w * abs(math.cos(n * a / 2))) * math.cos(a), R * r * (1 + .075 * w * abs(math.cos(n * a / 2))) * math.sin(a), z + h * q) for r, q, w in (f,) for a in [2 * math.pi * i / N for i in range(N)]]
        k.loft([ring(f) for f in ((.22, 0, 0), (.45, .12, .3), (.74, .38, .8), (.93, .72, 1), (1, 1, 1), (.97, 1.04, 1), (.9, .8, .6), (.6, .66, 0))], S); k.cyl((0, 0, z + h * .7), R * .88, h * .14, "water_pool", 32)
    bowl(58, 80, 14, 19); k.lathe([(14, 90), (15, 97), (9, 102), (7, 112), (8.5, 122), (11, 127), (9, 131)], S, 16); bowl(30, 129, 10, 12); k.lathe([(7, 138), (8, 142), (4.5, 146), (4, 154), (6, 157), (6, 159), (3, 161)], S, 14)
    k.ball((0, 0, 171), 8, "brass", 16, 10)
    for i in range(16): l = 13 if i % 2 else 8; k.loft([[(1.1, -2.2, 6.6), (1.1, 2.2, 6.6), (-1.1, 2.2, 6.6), (-1.1, -2.2, 6.6)], [(0, 0, 8 + l)]], "brass", at=(0, 0, 171), turn=(22.5 * i, 0, 90))
    for i in range(14):        # water from the big bowl into the basin, from the small one into the big one
        a = 2 * math.pi * (i + .5) / 14; c, s = math.cos(a), math.sin(a); k.tube([((57 + 11 * t) * c, (57 + 11 * t) * s, 99.4 + 4 * t - 88 * t * t) for t in (0, .12, .3, .5, .7, .86, 1)], [.9, 1.3, 1.1, .9, .9, 1, 1.6], "glass_sea", 5)
    for i in range(10): a = 2 * math.pi * i / 10; c, s = math.cos(a), math.sin(a); k.tube([((29.5 + 7 * t) * c, (29.5 + 7 * t) * s, 141.6 + 2 * t - 46 * t * t) for t in (0, .15, .4, .7, 1)], [.7, .9, .8, .7, 1], "glass_sea", 5)
@model("front_dormer", budget=900, sharp=35)
def dormer(k):
    """stands on a clay roof, looks to +x, its back goes into the roof"""
    k.box((-30, 0, 24), (64, 62, 76), "facade"); k.box((1, 0, 24), (3, 66, 78), "white", .6, 1); k.box((2.9, 0, 26), (1, 40, 52), "pane_day")
    for s in (-1, 1): k.box((3.9, s * 21.5, 26), (3.6, 5, 56), "white", .5, 1); k.box((3.8, s * 10, 26), (1.4, 1.2, 50), "iron_sea")
    k.box((3.9, 0, 26), (2, 2.6, 51), "iron_sea"); k.box((3.8, 0, 36), (1.5, 38, 1.6), "iron_sea"); k.box((5, 0, -3), (7, 54, 4), "white", .6, 1); k.box((4.4, 0, 56), (5, 52, 5), "white", .6, 1)
    k.loft([[(x, y, z) for y, z in ((-37, 60), (0, 82), (37, 60), (37, 55), (0, 76), (-37, 55))] for x in (-74, 9)], "roof_clay"); k.loft([[(x, y, z) for y, z in ((-31, 58), (31, 58), (0, 77))] for x in (-60, 3.4)], "white"); k.tube([(-75, 0, 82), (11, 0, 82)], 4.5, "roof_clay", 8); k.ball((3.6, 0, 66), 5, "white", 12, 6, size=(.4, 1, 1))
