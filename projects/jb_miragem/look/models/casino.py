"""Own models of the Midnight Club and its vault. +x = front, zero point at the foot, for wall things on the wall, for hanging things at the ceiling."""
from kit import *
import math, random
P2 = math.pi * 2
def around(k, outline, profile, mat):
    """a closed moulding along a flat outline (against the clock). profile = [(out, up)]"""
    n = len(outline); R = []
    for i, (x, y) in enumerate(outline): a, b = outline[i - 1], outline[(i + 1) % n]; d = (b[0] - a[0], b[1] - a[1]); l = math.hypot(*d); m = (d[1] / l, -d[0] / l); R.append([(x + m[0] * o, y + m[1] * o, z) for o, z in profile])
    return k.loft(R, mat, closed=True)
def stadium(r, L, n=12): return [(r * math.cos(a), r * math.sin(a) + L) for a in [math.pi * i / n for i in range(n + 1)]] + [(r * math.cos(a), r * math.sin(a) - L) for a in [math.pi + math.pi * i / n for i in range(n + 1)]]
def chips(k, x, y, z, n, mat): k.cyl((x, y, z), 1.15, .42 * n, mat, 10); k.cyl((x, y, z + .42 * n - .35), .7, .45, "ivory", 8)
def card(k, x, y, z, a, back=False): k.box((x, y, z + .05), (2.5, 3.5, .1), "ivory", turn=(0, 0, a)); k.box((x, y, z + .12), (1.9, 2.9, .06) if back else (.8, .9, .06), "wine" if back or k.R.random() < .5 else "black", turn=(0, 0, a))
def glass(k, x, y, z): k.lathe([(1.1, 0), (1.15, .15), (.2, .4), (.18, 2.2), (1, 2.9), (1.25, 4.4), (1.1, 4.4), (.1, 3)], "glass_amber", 10, (x, y, z))
@model("casino_table", budget=5000, sharp=40)
def table(k):
    """card table, 106 long (y), 62 wide, 30 high: felt, leather rim, the game of the last night still on it"""
    o = stadium(25, 22); k.plate([(x * .999, y * .999) for x, y in o], 1.6, "felt", at=(0, 0, 27.6)); around(k, o, [(-.6, 26.4), (4.6, 26.4), (5.8, 27.6), (5.9, 29), (4.8, 30.2), (2.6, 30.6), (.4, 30.1), (-.6, 28.9)], "leather"); around(k, o, [(-3, 24), (2.8, 24), (3.4, 26.6), (-3, 26.6)], "walnut"); around(k, [(x * .8, y * .86) for x, y in o], [(-.3, 29.1), (.3, 29.1), (.3, 29.3), (-.3, 29.3)], "brass")
    k.plate(stadium(20, 20, 8), 3, "walnut_dark", at=(0, 0, 24.8))
    for s in (-1, 1):
        k.lathe([(5, 2.5), (5.6, 4), (3.2, 7), (3.6, 9), (4.8, 15), (4.2, 19), (2.8, 22), (5.5, 24.9)], "walnut", 14, (0, s * 19, 0)); k.ring((0, s * 19, 7.6), 3.6, .5, "brass", 16, 6)
        for a in (0, 90, 180, 270): k.tube([(3 * math.cos(math.radians(a + 45)), 3 * math.sin(math.radians(a + 45)) + s * 19, 4.6), (9 * math.cos(math.radians(a + 45)), 9 * math.sin(math.radians(a + 45)) + s * 19, 3.4), (14 * math.cos(math.radians(a + 45)), 14 * math.sin(math.radians(a + 45)) + s * 19, 1.5)], [2, 1.7, 1.3], "walnut", 8); k.cyl((14 * math.cos(math.radians(a + 45)), 14 * math.sin(math.radians(a + 45)) + s * 19, 0), 1.6, 1.6, "brass", 10, .2)
    z = 29.2
    for x, y, a in ((14, -24, 20), (-13, -22, 200), (16, 8, 80), (-15, 14, 250), (2, 36, 170)):
        for i in range(2): card(k, x + i * 1.6, y + i * .9, z + i * .18, a + i * 14, i == 0)
        for i, (n, m) in enumerate(((7, "black"), (4, "coral"), (9, "ivory"))[: 2 + (x > 0)]): chips(k, x * .78 - 2.6 * i, y + 5 + (i % 2) * 2, z, n, m)
    for i in range(5): card(k, 0, -8 + i * 3.4, z + .07 * (i % 2), k.R.uniform(-5, 5))
    for i in range(9): chips(k, -4 + k.R.uniform(-3.4, 3.4), 4 + k.R.uniform(-5, 5) + (19 if i % 2 else -17), z, 1, ("black", "coral", "ivory", "seamid")[i % 4])
    k.box((0, -33, 30.1), (7, 4, 1.8), "walnut", .3); card(k, 0, -33, 31, 90, True); glass(k, 21, -16, z); glass(k, -20, 26, z); k.hull_box((0, 0, 15), (58, 104, 30))
@model("casino_chair", budget=2600, sharp=42)
def chair(k):
    """low leather club chair at the card tables, looks to +x. 24 wide, seat 18"""
    for x in (-8, 8):
        for s in (-1, 1): k.lathe([(.7, .3), (.75, 2.4), (1.25, 13)], "walnut", 8, (x, s * 8.6, 0)); k.lathe([(.86, 0), (.92, 2.2)], "brass", 8, (x, s * 8.6, 0))
    k.box((0, 0, 13.6), (22, 21.5, 2.8), "walnut", .6); k.pillow((.6, 0, 16.4), (21.5, 20.6, 5), "leather", n=24, square=.3)
    R = []
    for i in range(15): a = math.radians(70 + 220 * i / 14); h = 33 - 7.5 * (1 + math.cos(a)) ** 1.1 if math.cos(a) < .4 else 25; c, s = math.cos(a), math.sin(a); R.append([(r * c * .98, r * s, z) for r, z in ((10.2, 13.2), (12.2, 13.2), (12.9, 18), (13.1, h - 1.4), (12.2, h), (10.9, h - .6), (10.3, h - 2.4))])
    k.loft(R, "leather")
    for i in range(0, 15, 2): a = math.radians(70 + 220 * i / 14); k.ball((12.75 * math.cos(a) * .98, 12.75 * math.sin(a), 15.2), .42, "brass", 6, 4)
    k.hull_box((0, 0, 14), (23, 24, 28))
@model("casino_lamp", budget=2600, sharp=40)
def lamp(k):
    """green lamp over a card table, two shades on a bar along y, 344 long from the ceiling (zero) to the shades"""
    k.lathe([(.5, -3.4), (2.5, -3), (4.4, -1), (4.6, 0)], "brass", 20); k.cyl((0, 0, -322), .55, 320, "brass", 8); k.ball((0, 0, -322), 2, "brass", 12, 8); k.tube([(0, -26, -322), (0, 26, -322)], .8, "brass", 10)
    for s in (-1, 1):
        y = s * 24; k.ball((0, s * 26, -322), 1.3, "brass", 10, 6); k.cyl((0, y, -329), .5, 7, "brass", 8); k.lathe([(2.6, -331), (2.6, -329), (1, -327.6)], "brass", 14, (0, y, 0))
        k.loft([[(r * math.cos(a), y + r * math.sin(a), z) for r, z in ((12.5, -344), (11.8, -341), (7.5, -334), (2.2, -330.4), (1.6, -331), (6.8, -335), (11.2, -341.8), (11.9, -344))] for a in [P2 * i / 24 for i in range(24)]], "casino_enamel", closed=True); k.ring((0, y, -344), 12.2, .45, "brass", 24, 6); k.ball((0, y, -336.4), 2.9, "lit", 12, 8); k.cyl((0, y, -334.6), 1, 4.5, "brass", 8)
@model("casino_stool", budget=1100, sharp=40)
def stool(k):
    k.lathe([(8.2, 0), (8.4, .5), (7.4, 1.4), (2.4, 2.4), (1.3, 4), (1.3, 25.5), (3.4, 27)], "brass", 20); k.ring((0, 0, 9), 7, .5, "brass", 22, 6)
    for a in range(3): k.tube([(1, 0, 9), (7, 0, 9)], .4, "brass", 6).turn(z=120 * a)
    k.lathe([(6.2, 26.6), (7.6, 27), (8.3, 28.6), (8, 30.4), (6, 31.3), (.01, 31.6)], "leather", 22); k.ring((0, 0, 27.3), 7.9, .32, "brass", 22, 6); k.hull_cyl((0, 0, 0), 8, 31)
BOTTLE = (("green", "sea", 1.5, 11.5), ("amber", "leather", 1.7, 10), ("clear", "glass", 1.6, 9.4), ("red", "wine", 1.5, 11.8), ("brown", "rosewood", 1.9, 8.6), ("gold", "ochre", 1.4, 10.6), ("black", "black", 1.55, 12))
def bottle(k, x, y, z, kind, h=1.):
    _, m, r, H = BOTTLE[kind]; H *= h; k.lathe([(r * .9, 0), (r, .3), (r, H * .56), (r * .8, H * .64), (r * .34, H * .74), (r * .32, H * .96), (r * .42, H * .97), (r * .42, H)], m, 8, (x, y, z)); (k.cyl((x, y, z + H - .3), r * .33, 1, "gilded", 6) if kind % 2 else None)
    if kind % 3: k.lathe([(r * 1.04, H * .16), (r * 1.04, H * .46)], "paper", 8, (x, y, z))
@model("casino_backbar", budget=15000, sharp=40)
def backbar(k):
    """one bay of the wall of bottles: 118 wide (y), 130 high, 20 deep, its back (x = 0) on the wall"""
    W = 118; k.box((10, 0, 2), (18, W - 1, 4), "walnut_dark", .2); k.box((10, 0, 19), (19, W - 2, 30.6), "walnut", .2); k.box((10.6, 0, 35.2), (21.2, W, 2.4), "marble_black", .5)
    for i in range(4):
        y = (i - 1.5) * 28.6; k.box((19.7, y, 19.4), (.9, 25, 26), "walnut_dark", .25); k.box((20.1, y, 19.4), (.7, 21, 22), "walnut", .3); k.ball((21, y + (9 if i % 2 == 0 else -9), 20), .7, "brass", 8, 6)
    k.box((.9, 0, 80), (1.2, W - 6, 87), "mirror"); [k.box((7.1, s * (W / 2 - 3.2), 80), (13.8, 5, 88), "walnut", .5) for s in (-1, 1)]; [k.box((14.2, s * (W / 2 - 2.6), 80), (.7, 1.6, 78), "brass", .2) for s in (-1, 1)]
    k.box((7.9, 0, 125), (15, W - .8, 5), "walnut", .6); k.box((8.6, 0, 128.8), (17.2, W + 1, 3), "walnut_dark", .8); k.box((15.5, 0, 125), (.7, W - 8, 1.2), "brass", .15)
    for j, z in enumerate((36.4, 59, 81, 103)):
        if j: k.box((6.7, 0, z - .6), (11, W - 9, 1.2), "walnut_dark", .2); k.box((12.5, 0, z - .6), (.6, W - 9.6, 1), "brass", .15); k.box((2, 0, z - 1.9), (1.4, W - 12, 1.4), "lit_soft")
        y = -W / 2 + 9
        while y < W / 2 - 8:
            n = k.R.choice((1, 2, 3, 4)); q = k.R.randrange(7); h = k.R.uniform(.95, 1.35)
            for i in range(n):
                if y < W / 2 - 8: bottle(k, 7.4 + k.R.uniform(-.7, .7), y, z - .02, q, h); y += 3.9
            y += k.R.choice((0, 1, 4))
@model("casino_pier", budget=2800, sharp=36)
def pier(k):
    """a pier of the hall, 430 high, its back on the wall: a flat pilaster where people run (5 deep), above the heads a bracket, a lantern of amber glass and the arm that carries the beam"""
    k.box((2.6, 0, 9), (6.2, 34, 18), "walnut_dark", .6); k.box((2.2, 0, 78), (4.4, 28, 122), "walnut", .5); [k.box((4.5, y, 78), (1, 2.2, 108), "brass", .25) for y in (-8, 0, 8)]; k.box((2.8, 0, 19), (6.4, 31, 2.4), "brass", .5); k.box((3, 0, 138), (6.4, 31, 2.4), "brass", .5); upper(k)
def upper(k):
    for i, (d, w, z, h) in enumerate(((8, 32, 145, 12), (15, 35, 156, 11), (23, 38, 167, 12))): k.box((d / 2 - .5, 0, z), (d + 1, w, h), "walnut" if i % 2 else "walnut_dark", .8)
    k.box((10, 0, 285), (21, 24, 226), "walnut", .6); k.box((12.8, 0, 176), (27, 30, 7), "brass", .8); k.box((12.8, 0, 306), (27, 30, 7), "brass", .8)        # between them the lantern
    k.box((22, 0, 241), (5, 17, 122), "lit_soft", .5); [k.box((24.4, y, 241), (1.8, 1.2, 124), "brass", .2) for y in (-9, -3, 3, 9)]; [k.box((24.6, 0, z), (2, 20, 1.6), "brass", .2) for z in (203, 241, 279)]; [k.lathe([(.2, 0), (2, 2), (1.2, 5), (.01, 9)], "brass", 10, (24, y, 309)) for y in (-9, 9)]
    k.loft([[(x, y, z) for x, z in ((18, 344), (22, 366), (34, 386), (56, 402), (84, 412), (84, 424), (18, 424))] for y in (-7, 7)], "walnut"); k.tube([(20.6, 0, 342), (24, 0, 364.4), (35.4, 0, 383.6), (57, 0, 400), (84, 0, 410.6)], 1.3, "brass", 6); k.box((42, 0, 425.5), (88, 18, 9), "walnut_dark", .8); k.ball((84, 0, 410), 3.2, "brass", 12, 8)
@model("casino_corbel", budget=2200, sharp=36)
def corbel(k): upper(k)
@model("casino_crown", budget=14000, sharp=40)
def crown(k):
    """the crown of lamps around the Eye, zero = ceiling in its middle: two rings of brass, 48 bulbs, drops of glass, 12 rods"""
    for r, z, n in ((292, -62, 60), (238, -40, 48)):
        k.loft([[(q * math.cos(a), q * math.sin(a), z + h) for q, h in ((r - 5, -3), (r + 3, -5), (r + 6, -1), (r + 4, 4), (r + 5.4, 7), (r - 3, 7.4), (r - 5, 3))] for a in [P2 * i / 72 for i in range(72)]], "brass", closed=True)
        for i in range(n if r > 250 else 36):
            a = P2 * (i + .5) / (n if r > 250 else 36); x, y = math.cos(a), math.sin(a)
            if r > 250: k.lathe([(.9, 6.6), (2.1, 8.2), (1.4, 9.6)], "brass", 8, (r * x, r * y, z)); k.lathe([(1.1, 9.4), (3.1, 13), (2.6, 16.4), (.01, 18)], "lit", 8, (r * x, r * y, z))
            k.lathe([(.01, -17), (1.3, -13.6), (.3, -10), (.9, -7.4), (.2, -4)], "glass_amber", 6, ((r - .6) * x, (r - .6) * y, z))
    for i in range(12):
        a = P2 * (i + .25) / 12; x, y = math.cos(a), math.sin(a); k.tube([(291 * x, 291 * y, -57), (239 * x, 239 * y, -35)], 1.2, "brass", 8); k.tube([(239 * x, 239 * y, -35), (200 * x, 200 * y, 0)], 1, "brass", 8); k.tube([(291 * x, 291 * y, -56), (291 * x, 291 * y, 0)], .8, "brass", 8); [k.lathe([(1.4, -3), (4, -1), (4.2, .3)], "brass", 12, (r * x, r * y, 0)) for r in (200, 291)]
@model("casino_slot", budget=2200, sharp=38)
def slot(k):
    """one-armed bandit of 1938 on its stand, 24 wide, 58 high, 20 deep, back at x = 0"""
    k.box((9, 0, 13), (17, 20, 26), "walnut", .6); k.box((17.6, 0, 13), (1, 15, 19), "walnut_dark", .3); k.box((9.5, 0, 27), (19.5, 23, 2.4), "brass", .6); k.box((9, 0, 39), (17, 21, 22), "iron_sea", 1.2, 3); k.loft([[(x, y, z) for y, z in ((-10, 50), (-10, 53), (-6, 57), (0, 58.6), (6, 57), (10, 53), (10, 50))] for x in (1, 17)], "brass")
    k.box((17.6, 0, 43.6), (1, 16, 8), "brass", .3); [k.box((18, y, 43.6), (.9, 4.2, 6), "ivory", .1) for y in (-5, 0, 5)]; [k.ball((18.3, y, 43.6), 1.2, m, 8, 6, size=(.3, 1, 1)) for y, m in ((-5, "wine"), (0, "ochre"), (5, "wine"))]; k.box((18.4, 0, 32), (4, 13, 3.2), "brass", .8); k.lathe([(2.6, 0), (2.4, 1), (.6, 1.6)], "brass", 14, (17.2, 0, 53.4), (0, 90, 0)); [k.box((17.8, y, 37.6), (.7, 1, 2.6), "brass", .2) for y in (-7, -3.5, 3.5, 7)]
    k.cyl((9, 10, 38), 2.2, 2.6, "brass", 12, turn=(-90, 0, 0)); k.tube([(9, 12, 38), (9, 13.4, 40), (8, 13.4, 52)], .6, "brass", 8); k.ball((8, 13.4, 53), 1.7, "wine", 12, 8); k.hull_box((9.5, 0, 29), (19, 24, 58))
@model("casino_fortune", budget=5000, sharp=38)
def fortune(k):
    """wheel of fortune on a foot, 104 wide, 132 high, back against the wall (x = 0)"""
    k.box((11, 0, 4), (22, 74, 8), "walnut_dark", .8); k.box((6, 0, 40), (6, 13, 66), "walnut", .8); [k.tube([(6, s * 32, 7), (6, s * 4, 60)], 2, "walnut", 8) for s in (-1, 1)]; z = 76; k.cyl((8, 0, z), 3.4, 11, "brass", 16, turn=(0, 90, 0)); k.lathe([(5.4, 0), (5, 1.4), (2, 3), (.01, 3.6)], "brass", 16, (17, 0, z), (0, 90, 0)); n = 20
    for i in range(n):
        a, b = P2 * i / n, P2 * (i + 1) / n; m = ("wine", "ivory", "black", "ochre")[i % 4]; k.plate([(6 * math.cos(a), 6 * math.sin(a)), (47 * math.cos(a + .004), 47 * math.sin(a + .004)), (47 * math.cos((a + b) / 2) * 1.01, 47 * math.sin((a + b) / 2) * 1.01), (47 * math.cos(b - .004), 47 * math.sin(b - .004)), (6 * math.cos(b - .01), 6 * math.sin(b - .01))], 2.2, m, at=(14, 0, z), turn=(0, 90, 0)); k.ball((17, 49.4 * math.sin(a), z + 49.4 * math.cos(a)), 1.1, "brass", 6, 4)
    k.ring((15, 0, z), 49.4, 2.9, "walnut", 40, 8, (0, 90, 0), flat=.8); k.ring((16.4, 0, z), 46.4, .5, "brass", 40, 5, (0, 90, 0)); k.box((7, 0, z + 53), (8, 10, 8), "walnut", .8); k.loft([[(18.6, 0, z + 45)], [(17.4, -2.6, z + 56), (17.4, 2.6, z + 56), (19.4, 2.6, z + 56), (19.4, -2.6, z + 56)]], "brass"); k.box((14, 0, z + 55.6), (9, 5, 2), "brass", .4); k.hull_box((10, 0, 62), (20, 100, 124))
@model("casino_cashier", budget=3000, sharp=38)
def cashier(k):
    """window of the cashier, 112 wide, 138 high, 16 deep, back on the wall: marble shelf, brass bars, light behind"""
    k.box((5, 0, 20), (10, 112, 40), "walnut", .5); [k.box((10.2, y, 21), (1, 31, 29), "walnut_dark", .3) for y in (-36, 0, 36)]; k.box((7.6, 0, 41.4), (16, 116, 3), "marble_black", .7); k.box((1.6, 0, 82), (2, 100, 79), "lit_soft")
    for y in (-52, -18, 18, 52): k.box((5, y, 82), (9.8, 7.6, 79), "walnut", .6); k.box((10.2, y, 82), (.8, 2, 70), "brass", .2)
    k.box((5, 0, 122), (11, 112, 8), "walnut", .6); k.box((6, 0, 127.6), (14, 117, 4), "walnut_dark", 1); k.loft([[(x, y, z) for y, z in ((-34, 129), (34, 129), (30, 134), (14, 138), (0, 139.4), (-14, 138), (-30, 134))] for x in (.6, 8)], "walnut")
    for a, b in ((-48, -22), (-14, 14), (22, 48)):
        n = 7; [k.cyl((7, a + (b - a) * (i + .5) / n, 51 if abs(a + b) < 9 else 42.6), .42, 67 if abs(a + b) < 9 else 75.6, "brass", 6) for i in range(n)]; k.box((7, (a + b) / 2, 100), (1.3, b - a + .6, 1.3), "brass", .2); (k.box((7, (a + b) / 2, 51), (1.3, b - a + .6, 1.3), "brass", .2) if abs(a + b) < 9 else None)
    for i, (y, n) in enumerate(((-8, 6), (-5.4, 9), (7, 4))): chips(k, 12, y, 42.88, n, ("black", "coral", "ivory")[i])
    k.hull_box((6, 0, 65), (12, 112, 130))
@model("casino_mirror", budget=1200, sharp=38)
def mirror(k):
    """mirror with a fan of brass rays, 54 wide, 78 high, zero = lower middle on the wall"""
    o = [(-22, 0), (22, 0), (22, 46)] + [(22 * math.cos(a), 46 + 22 * math.sin(a)) for a in [math.pi * i / 14 for i in range(1, 14)]] + [(-22, 46)]; T = (90, 0, 90); k.plate(o, 1.2, "mirror", at=(.2, 0, 2), turn=T); n = len(o)
    k.loft([[(x, y + d[0] * e, z + 2 + d[1] * e) for x, e in ((.1, -.8), (2, -.6), (2.6, 1), (2, 3), (.1, 3.2))] for (y, z), d in [(o[i], (lambda a, b: ((b[1] - a[1]) / math.dist(a, b), (a[0] - b[0]) / math.dist(a, b)))(o[i - 1], o[(i + 1) % n])) for i in range(n)]], "brass", closed=True)
    for i in range(7): a = math.radians(30 + 20 * i); k.loft([[(x, 24 * math.cos(a) + w * math.sin(a), 48 + 24 * math.sin(a) - w * math.cos(a)) for x, w in ((.2, -1.6), (1.6, -.9), (1.6, .9), (.2, 1.6))], [(x, 31.5 * math.cos(a) + w * math.sin(a), 48 + 31.5 * math.sin(a) - w * math.cos(a)) for x, w in ((.2, -.6), (1, -.3), (1, .3), (.2, .6))]], "gilded")
@model("casino_mic", budget=1400, sharp=40)
def mic(k):
    k.lathe([(6.6, 0), (6.8, .7), (5.6, 1.6), (1.4, 2.4), (.9, 4)], "iron", 24); k.cyl((0, 0, 3), .5, 52, "brass", 10); k.lathe([(.9, 0), (1, 1.6), (.8, 3)], "brass", 10, (0, 0, 32)); k.pillow((1, 0, 58.6), (4, 4.6, 8), "steel", n=16, rows=8, square=.4); [k.ring((1, 0, 56 + i * 1.3), 2.16, .22, "brass", 16, 5) for i in range(5)]; k.hull_cyl((0, 0, 0), 5, 60)
@model("casino_bass", budget=2600, sharp=40)
def bass(k):
    """double bass in its iron stand, 74 high, strings to +x"""
    H = [(0, 0), (6, .6), (11.4, 4), (13.4, 10), (12.4, 16), (8.8, 20.5), (8, 24), (9.2, 28), (10.4, 32), (9.6, 37.4), (6, 41), (1.6, 43)]; o = H + [(-y, z) for y, z in H[:0:-1]]; T = (90, 0, 90); k.plate(o, 7, "rosewood", .5, at=(-3.5, 0, 8), turn=T); k.plate([(y * .95, 21 + (z - 21) * .96) for y, z in o], .5, "walnut", at=(3.3, 0, 8), turn=T)
    k.box((4, 0, 51), (2, 2.4, 26), "walnut_dark", .4); k.box((4.9, 0, 42), (1.2, 2.2, 26), "black", .3); k.scroll((4, 0, 63), 4.6, "walnut"); k.box((5, 0, 29), (2.2, 6, .8), "oak", .2); k.box((4.4, 0, 16), (1, 3.4, 11), "black", .3); [k.tube([(5, y * .6, 20.6), (6.3, y, 29.6), (5.3, y * .6, 62)], .09, "brass", 4) for y in (-1.5, -.5, .5, 1.5)]; [k.box((3.9, s * 5.4, 29), (.3, .8, 8), "black", .1, turn=(s * 10, 0, 0)) for s in (-1, 1)]; [k.cyl((4, s * 1, 64 + 2 * i), .3, 2.4, "brass", 6, turn=(-90 * s, 0, 0)) for s in (-1, 1) for i in (0, 1)]
    k.cyl((0, 0, 0), .35, 9, "iron", 8); [k.tube([(0, 0, 8.4), (9 * math.cos(a), 9 * math.sin(a), 0.5)], .6, "iron", 6) for a in (.6, 2.7, 4.7)]; k.tube([(-4, 0, 0.6), (-5, 0, 30)], .6, "iron", 6); k.tube([(-5, 0, 30), (-3, 0, 32)], .6, "iron", 6); k.tube([(-4, 0, .8), (0, 0, 4)], .5, "iron", 6); k.hull_box((0, 0, 30), (10, 24, 60))
@model("casino_drums", budget=9800, sharp=40)
def drums(k):
    """drum set of the band, 62 wide, looks to +x"""
    def drum(at, r, h, turn=(0, 0, 0), m="velvet_wine"): P = k.group(lambda: (k.cyl((0, 0, 0), r, h, m, 24), [k.ring((0, 0, z), r + .2, .7, "brass", 24, 6) for z in (.5, h - .5)], k.cyl((0, 0, h - .1), r - .5, .4, "ivory", 24), k.cyl((0, 0, -.3), r - .5, .4, "ivory", 24), [k.box((r + .4, 0, h / 2), (.8, .8, h - 1), "brass", .1).turn(z=45 * i) for i in range(8)])); [p.turn(*turn).move(*at) for p in P]
    drum((-7, 0, 12.6), 11.6, 15, (0, 90, 0)); [k.tube([(0, s * 9, 6), (3, s * 14, .5)], .6, "brass", 6) for s in (-1, 1)]; drum((-4, -7, 28), 5.6, 7, (0, -14, 0), "ivory"); drum((-4, 8, 28), 6, 7.6, (0, -14, 0), "ivory"); k.tube([(-2, 0, 23), (-2, 0, 30)], .8, "brass", 8); k.tube([(-3, -4, 30), (-3, 4, 30)], .6, "brass", 6); drum((-10, 24, 7), 8, 15); [k.tube([(-10 + 7.9 * math.cos(a), 24 + 7.9 * math.sin(a), 14), (-10 + 8.6 * math.cos(a), 24 + 8.6 * math.sin(a), .3)], .4, "brass", 6) for a in (.5, 2.6, 4.7)]; drum((-16, -17, 20), 6.8, 5.6)
    for x, y, h, r in ((-16, -17, 20, 0), (-2, -27, 42, 9.5), (-4, 29.5, 46, 10.5), (-18, -29, 31, 7)):
        k.cyl((x, y, 4), .4, h - 4, "brass", 6); [k.tube([(x, y, 7), (x + 6 * math.cos(a), y + 6 * math.sin(a), .4)], .4, "brass", 5) for a in (1, 3.1, 5.2)]; (k.lathe([(r, 0), (r * .3, .9), (r * .2, 2), (.01, 2.3)], "gilded", 24, (x, y, h - .6), (0, 8, 0)) if r else None)
    k.lathe([(6, 0), (1, 1.4), (1, 15), (6.2, 16), (6.6, 18), (.01, 19)], "leather", 16, (-31, 0, 0)); k.hull_box((-10, 2, 16), (26, 60, 32))
@model("casino_stand", budget=1200, sharp=40)
def stand(k):
    """band stand with notes, 26 wide: the front is a shell of wine and brass, the notes look to -x"""
    k.loft([[(x, y, z) for y, z in ((-11, 0), (11, 0), (13, 24), (9, 31), (0, 34), (-9, 31), (-13, 24))] for x in (-1, 1)], "velvet_wine"); k.box((-5, 0, 1), (10.4, 19, 1.6), "walnut_dark", .3); k.box((-3.4, 0, 27), (1, 20, 14), "walnut", .2, turn=(0, -18, 0)); k.box((-5, 0, 20.8), (4, 20, .8), "walnut", .2); k.box((-4.2, 0, 27), (.2, 13, 9.5), "paper", turn=(0, -18, 0)); k.box((-2, 0, 22), (2, 4, 30), "walnut_dark", .2)
    for i in range(5): a = math.radians(50 + 20 * i); k.box((1.1, 9.5 * math.cos(a), 12 + 10 * math.sin(a)), (.5, .8, 13), "brass", .1, turn=(20 * i - 40, 0, 0))
    k.box((1.2, 0, 7.4), (.7, 7, 5), "brass", .3); k.hull_box((-2, 0, 15), (8, 24, 30))
@model("casino_door", budget=9000, sharp=36)
def vaultdoor(k):
    """the round door of the vault, open, its inner side to +x, back at x = 0 on the wall. Radius 84, middle 85 high, hinge on the side -y"""
    z = 85; T = (0, 90, 0); C = (0, 0, z); k.lathe([(70, 0), (80, 2), (84, 6), (84, 15), (78, 15.4), (78, 20), (72, 20.4), (72, 24), (62, 24.4), (60, 22), (22, 22)], "steel", 64, C, T); k.ring((15.4, 0, z), 81, 1, "brass", 64, 6, T); k.ring((24.2, 0, z), 67, 1.4, "brass", 64, 6, T)
    for i in range(24): a = P2 * (i + .5) / 24; k.cyl((17.6, 72.6 * math.sin(a), z + 72.6 * math.cos(a)), 2.6, 11, "brass", 12, .5, turn=(-math.degrees(a), 0, 0))        # the bolts, out
    for i in range(12):
        a = P2 * (i + .5) / 12; u, v = math.sin(a), math.cos(a); k.tube([(24.6, 24 * u, z + 24 * v), (24.6, 62 * u, z + 62 * v)], 1.7, "brass", 10); k.box((24, 58 * u, z + 58 * v), (5, 7, 6), "iron", .8, turn=(-math.degrees(a), 0, 0)); k.lathe([(1.7, 0), (1.5, .8), (.01, 1.2)], "steel", 8, (21.6, 42 * math.sin(a + .26), z + 42 * math.cos(a + .26)), T)
    k.lathe([(25, 20), (26, 23), (24, 26.5), (15, 27), (14, 30), (6, 30.4), (5, 37), (.01, 37.6)], "iron_sea", 32, C, T); k.ring((27, 0, z), 20, 1, "brass", 32, 6, T); k.ring((36, 0, z), 17, 1.1, "brass", 32, 8, T); [k.tube([(36, 4 * math.sin(a), z + 4 * math.cos(a)), (36, 21 * math.sin(a), z + 21 * math.cos(a))], [1.1, .9], "brass", 8) or k.ball((36, 22 * math.sin(a), z + 22 * math.cos(a)), 1.8, "brass", 10, 6) for a in [P2 * i / 5 for i in range(5)]]
    for s in (-1, 1): k.box((9, -80, z + s * 30), (12, 34, 13), "iron", 1.2); k.cyl((9, -97, z + s * 30 - 9), 5.6, 18, "steel", 18, .8)
    k.cyl((9, -97, z - 58), 3.6, 116, "iron", 14, .6); [k.box((4, -97, z + s * 54), (8.4, 16, 10), "iron", 1) for s in (-1, 1)]; k.hull_box((13, 0, 85), (25, 150, 168))
def safes(k, seed, opened):
    """126 wide, 204 high: doors of safe boxes in a frame, back at x = 0"""
    R = random.Random(seed); W = 126; k.box((1.1, 0, 102), (1.8, W - 1, 203), "iron"); [k.box((3, s * (W / 2 - 1.5), 102), (6, 3, 204), "steel", .4) for s in (-1, 1)]; rows = [(0, 46, 3)] + [(46 + 14 * i, 14, 6) for i in range(9)] + [(172, 32, 4)]; j = 0
    for z, h, n in rows:
        w = (W - 6) / n
        for i in range(n):
            y = -W / 2 + 3 + w * (i + .5); c = z + h / 2 + (1 if z == 0 else 0); hh = h - 1.2; j += 1
            if j in opened: k.box((2.2, y, c), (.5, w - 1, hh), "black"); k.box((2.1 + w / 2, y - w / 2 + .9, c), (w - 1, 1.1, hh), "steel", .2); continue
            k.box((2.9, y, c), (2.2, w - 1, hh), "steel", .35, 1); big = h > 20
            if big: k.box((4.1, y, c), (.7, w - 8, hh - 7), "iron_sea" if z == 0 else "steel", .25, 1); k.lathe([(3, 0), (2.8, .9), (1, 1.5), (.9, 2.6), (1.5, 3.4), (.01, 3.8)], "brass", 12, (4.2, y + w * .2, c), (0, 90, 0)); k.box((5.2, y - w * .2, c), (1.4, 1.4, 9), "brass", .3); k.box((4.5, y, c + hh / 2 - 7), (.5, 8, 3), "brass", .1, 1)
            else: k.cyl((3.9, y + w * .28, c), 1.25, .9, "brass", 8, turn=(0, 90, 0)); k.cyl((3.9, y + w * .05, c), .8, .6, "brass", 6, turn=(0, 90, 0)); k.box((4, y - w * .26, c + 1.2), (.5, 4, 2), "brass")
    k.box((3.6, 0, 1), (6.2, W - 8, 1.6), "brass", .2)
@model("casino_safes", budget=7000, sharp=36)
def safes_a(k): safes(k, 1, ())
@model("casino_safes_open", budget=7000, sharp=36)
def safes_b(k): safes(k, 2, (13, 31, 46))
@model("casino_gold", budget=3000, sharp=36)
def gold(k):
    """bars of gold on a pallet, 40 x 30"""
    [k.box((0, y, 1.5), (30, 4, 3), "walnut_dark", .2) for y in (-16, 0, 16)]; [k.box((x, 0, 3.6), (5, 40, 1.3), "walnut", .2) for x in (-12, -6, 0, 6, 12)]; z = 4.2
    def bar(x, y, z, a): k.loft([[(u * 4.6, v * 1.9, 0) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(u * 4, v * 1.35, 2.2) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]], "gilded", at=(x, y, z), turn=(0, 0, a))
    for l, (nx, ny) in enumerate(((3, 9), (2, 9), (3, 6), (2, 5), (1, 3))):
        for i in range(nx):
            for j in range(ny): bar((i - (nx - 1) / 2) * 9.5, (j - (ny - 1) / 2) * 4.1 + (k.R.uniform(-.1, .1)), z + l * 2.19, k.R.uniform(-1.5, 1.5) if l < 4 else 20 * (j - 1))
    k.hull_box((0, 0, 8), (30, 40, 16))
@model("casino_sack", budget=800, sharp=50)
def sack(k): k.pillow((0, 0, 7), (14, 16, 14.4), "canvas", n=18, rows=9, square=.75); k.lathe([(3.4, 12.4), (1.7, 14.6), (3, 17.4), (2.2, 17.6), (.01, 15.6)], "canvas", 12); k.ring((0, 0, 14.7), 1.8, .4, "leather", 12, 6)
@model("casino_bulbs", budget=900, sharp=40)
def sign(k):
    """arrow of bulbs on the wall, points down, 40 wide, 56 high, zero = its middle on the wall"""
    o = [(0, -28), (22, -4), (9, -4), (9, 28), (-9, 28), (-9, -4), (-22, -4)]; k.plate(o, 2.4, "iron_sea", .4, turn=(90, 0, 90)); k.plate([(y * .86, z * .9) for y, z in o], .5, "velvet_wine", at=(2.3, 0, 0), turn=(90, 0, 90))
    for y, z in [(0, -23), (6.5, -16), (-6.5, -16), (13, -9), (-13, -9), (0, -10), (0, 0), (0, 10), (0, 20)]: k.cyl((2.5, y, z), 1.5, 1, "brass", 8, turn=(0, 90, 0)); k.ball((4.4, y, z), 1.7, "lit", 8, 6)
