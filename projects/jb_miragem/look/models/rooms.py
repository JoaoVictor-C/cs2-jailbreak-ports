"""Own models of the guest wing, the police post and the old guest floor.   python models_build.py rooms [NAME,NAME]
+x = front. Beds fit exactly on the gray bed (88 x 74, 22 high, pillow up to 28, headboard 52 at the wall), wardrobe 54 x 24 x 88, desk 62 x 24 x 30: people bump into the invisible gray blocks, never into these."""
import math, random
from kit import *
sin, cos, pi = math.sin, math.cos, math.pi
# ---------------------------------------------------------------- helpers: cloth, carpentry
def cover(k, x0, x1, w, top, drop, mat, n=12, thick=.7, seed=1, fold=.5, puff=.35, end=0):
    """a blanket over a bed from x0 to x1: it hangs down on both sides with soft folds. end = how deep it also hangs over the foot end"""
    R = random.Random(seed); ph = [R.uniform(0, 6) for _ in range(6)]; rings = []; h = w / 2
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n; out = []; e = max(0, (i - n + 1)) * end
        for j in range(5): z = top - drop + (drop - 2.2) * j / 4; out.append((-h - .7 - fold * (1 + sin(x * .55 + ph[0])) * (1 - j / 4.6), z + .5 * sin(x * .3 + ph[1]) * (j == 0)))
        out += [(-h + .4, top - .7)] + [(-h + 2.6 + (w - 5.2) * j / 8, top + puff * sin(pi * j / 8) + .28 * sin(x * .21 + j * 1.3 + ph[2]) + .2 * sin(x * .5 - j + ph[3])) for j in range(9)] + [(h - .4, top - .7)]
        for j in range(4, -1, -1): z = top - drop + (drop - 2.2) * j / 4; out.append((h + .7 + fold * (1 + sin(x * .5 + ph[4])) * (1 - j / 4.6), z + .5 * sin(x * .33 + ph[5]) * (j == 0)))
        inn = [(y - thick if y > h - 1 else y + thick if y < -h + 1 else y, z - (thick if abs(y) < h + .1 else 0)) for y, z in out]; rings.append([(x + e, y, z) for y, z in out + inn[::-1]])
    return k.loft(rings, mat)
def drape(k, y0, y1, z0, z1, mat, waves=5, deep=1.5, tie=None, side=0, x=0, n=None, seed=1, thick=.5):
    """a curtain in the plane y-z, hanging from z1 to z0. tie = (height, part of the width that is left there), side = -1 or 1: to this edge it is pulled. Folds are deeper at the foot"""
    R = random.Random(seed); ph = R.uniform(0, 6); m = waves * 6; zs = [z0 + (z1 - z0) * t for t in ((0, .5, 1) if not tie else (0, .12, .24, .32, .38, .46, .6, .8, 1))]; rings = []
    for z in zs:
        q = 1
        if tie: d = (z - tie[0]) / ((z1 - tie[0]) if z > tie[0] else (tie[0] - z0)); q = tie[1] + (1 - tie[1]) * (abs(d) ** .75 if d > 0 else .35 * abs(d) ** .7)
        a, b = (y0, y0 + (y1 - y0) * q) if side < 0 else (y1 - (y1 - y0) * q, y1) if side > 0 else (y0, y1); f = [(x + deep * (.55 + .45 * (1 - (z - z0) / (z1 - z0))) * (1 + .25 * sin(j * .37 + ph)) * sin(2 * pi * waves * j / m + ph), a + (b - a) * j / m) for j in range(m + 1)]
        rings.append([(p, y, z) for p, y in f] + [(p - thick, y, z) for p, y in f[::-1]])
    return k.loft(rings, mat)
def field(k, at, w, h, mat, d=1., f=2.6, inner=None):
    """a raised panel in a frame, looks to +x. at = lower middle"""
    x, y, z = at; k.box((x + .25, y, z + h / 2), (.7, w - .4, h - .4), inner or mat)
    for s in (-1, 1): k.box((x + d / 2, y + s * (w - f) / 2, z + h / 2), (d, f, h), mat, .22, 1); k.box((x + d / 2 - .05, y, z + h / 2 + s * (h - f) / 2), (d - .1, w - 2 * f - .05, f), mat, .22, 1)
def book(k, x, y, z, a, mat, size=(6, 8.5, 1.3)):
    n = len(k.parts); k.box((0, 0, .1), (size[0], size[1], .2), mat); k.box((0, 0, size[2] - .1), (size[0], size[1], .2), mat); k.box((.15, 0, size[2] / 2), (size[0] - .5, size[1] - .4, size[2] - .42), "paper"); k.box((-size[0] / 2 + .1, 0, size[2] / 2), (.22, size[1], size[2] - .41), mat); [p.turn(z=a).move(x, y, z) for p in k.parts[n:]]; return z + size[2]
def put(k, n, x=0, y=0, z=0, a=0, tilt=0): [p.turn(y=tilt).turn(z=a).move(x, y, z) for p in k.parts[n:]]
def glass(k, x, y, z, kind="wine", mat="glass"):
    rows = [(1.3, 0), (1.3, .12), (.18, .35), (.15, 2.4), (.5, 2.8), (1.15, 3.6), (1.25, 4.6), (1.1, 5.6)] if kind == "wine" else [(.9, 0), (.95, .1), (.12, .3), (.1, 2.6), (.45, 3.2), (.75, 4.6), (.72, 7)] if kind == "flute" else [(1.1, 0), (1.25, 3.2)]
    k.lathe(rows, mat, 10, (x, y, z))
def bottle(k, x, y, z, mat="cellars_bottle", h=11, turn=(0, 0, 0)): k.lathe([(1.5, 0), (1.55, .3), (1.55, h * .55), (1.2, h * .68), (.55, h * .8), (.5, h * .97), (.62, h * .975), (.6, h)], mat, 12, (x, y, z), turn)
# ---------------------------------------------------------------- beds with their night table. _n / _s: the table stands on the other side
def night(k, s, wood, shade):
    """night table with lamp, clock, book: u 86 to 108 of the gray room"""
    y = s * 58; x = 13; k.box((x, y, 22.9), (25, 21.5, 1.4), wood, .4); k.box((x, y, 17.4), (22.5, 19, 9.4), wood, .25); k.box((x + 11.6, y, 17.4), (.8, 16.4, 6.8), wood, .3); k.ball((x + 12.7, y, 17.4), .8, "brass", 10, 6); k.box((x, y, 5), (21, 17.5, .9), wood, .2)
    for a in (-1, 1):
        for b in (-1, 1): k.cyl((x + a * 9.6, y + b * 8, 0), .7, 13, wood, 8, r2=1.05)
    k.lathe([(2.9, 0), (3, .4), (2.2, .9), (.7, 1.4), (.55, 2.4), (1.5, 4.2), (1.7, 5.6), (1, 7.4), (.45, 8.2), (.4, 10.5)], "brass", 16, (9, y + s * 3, 23.6)); k.lathe([(5.9, 9), (3.4, 16.2)], shade, 18, (9, y + s * 3, 23.6)); k.ring((9, y + s * 3, 32.65), 5.9, .2, "brass", 18, 5)
    book(k, 18, y - s * 4, 23.6, 20 * s, "sea"); book(k, 17.6, y - s * 3.8, 24.9, 34 * s, "coral", (5, 7.4, .9))
def bedding(k, spread, throw, seed, sheet="linen", top=19.4, drop=9.4):
    k.box((48, 0, 15.2), (84, 71, 8.5), "white", 2, 3); k.box((48, 0, 9.8), (87, 68, 2.4), "walnut_dark"); cover(k, 30, 92.6, 72.4, top + 1.4, drop, spread, 14, seed=seed); cover(k, 24.5, 33, 73, top + 2.3, drop - .6, sheet, 3, seed=seed + 3, puff=.5)
    if throw: cover(k, 68, 85, 74.2, top + 2.1, drop + .4, throw, 5, seed=seed + 5, fold=.7)
    for y, a in ((-17.5, 4), (17.5, -7)): k.pillow((16.5, y, top + 4.2), (19, 31, 7.5), sheet, (0, -9, a), 20, 8, .4)
def bed(k, s, kind):
    if kind == "deco":        # walnut, rounded, with a brass line
        k.box((1.6, 0, 20), (3, 86, 40), "walnut", .6); out = [(-45 + 1.5, 0)] + [(-43.5, 30)] + [(-43.5 + 15 - 15 * cos(a * pi / 12), 30 + 15 * sin(a * pi / 12)) for a in range(1, 7)] + [(28.5 + 15 * sin(a * pi / 12), 30 + 15 * cos(a * pi / 12)) for a in range(0, 7)] + [(43.5, 0)]
        k.plate([(x, z) for x, z in out][::-1], 1.6, "walnut", .4, (4.4, 0, 6), (90, 0, 90)); k.box((6.3, 0, 33), (.5, 74, 1), "brass", .15); [k.box((6.2, y, 42), (.5, .9, 16), "brass", .15) for y in (-9, -3, 3, 9)]
        for y in (-36.6, 36.6): k.box((48, y, 11), (84, 1.8, 8), "walnut", .5)
        k.box((92.4, 0, 12.5), (2.4, 76, 21), "walnut", 1, 3); k.box((93.8, 0, 18), (.5, 70, .9), "brass", .15); bedding(k, "velvet_sea", "linen", 2, drop=4.6); k.box((90, 0, 2), (4, 70, 4), "walnut_dark"); night(k, s, "walnut", "lit_soft")
    elif kind == "brass":
        for x, h in ((3.4, 50), (93, 31)):
            for y in (-37, 37): k.cyl((x, y, 0), 1.25, h, "brass", 12); k.ball((x, y, h + 1.4), 2.1, "brass", 12, 8)
            P = [(x, -37, h - 7)] + [(x, -37 + 74 * i / 12, h - 7 + 8 * sin(pi * i / 12)) for i in range(1, 12)] + [(x, 37, h - 7)]; k.tube(P, .95, "brass", 10); k.tube([(x, -37, 14), (x, 37, 14)], .8, "brass", 8)
            for y in range(-28, 29, 8): k.tube([(x, y, 14), (x, y, h - 7 + 8 * sin(pi * (y + 37) / 74))], .42, "brass", 6)
            k.ring((x, 0, (h + 12) / 2), 5.5 if h > 40 else 3.4, .5, "brass", 18, 6, (0, 90, 0))
        for y in (-36.6, 36.6): k.box((48, y * .97, 8.6), (89, 1.2, 3), "brass_old", .3)
        bedding(k, "linen", "velvet_coral", 7); night(k, s, "white", "lit_soft")
    elif kind == "white":
        for x, h in ((3.2, 48), (93, 29)):
            P = [(x, -36.5, 0), (x, -36.5, h * .7)] + [(x, -36.5 + 9 - 9 * cos(a * pi / 8), h * .7 + 9 * sin(a * pi / 8) * h / 48) for a in range(1, 5)]; Q = [(a, -b, c) for a, b, c in P[::-1]]; k.tube(P + Q, 1.1, "iron_white", 10); k.tube([(x, -36.5, 13), (x, 36.5, 13)], .8, "iron_white", 8); z = h * .7 + 9 * h / 48
            for y in (-26, -18, -10, 10, 18, 26): k.tube([(x, y, 13), (x, y, z)], .4, "iron_white", 6)
            k.tube([(x, 7 * cos(a * pi / 9) * .9, (z + 13) / 2 + 9 * sin(a * pi / 9) * h / 48) for a in range(18)], .45, "iron_white", 6, True)
        for y in (-36.6, 36.6): k.box((48, y * .97, 8.6), (89, 1.2, 3), "iron_white", .3)
        bedding(k, "stripe_sea", None, 11); cover(k, 62, 91, 74.4, 22.4, 9.8, "seamid", 7, seed=4, fold=.8, puff=.8); night(k, s, "seamid", "lit_soft")
    else:        # club: dark wood, high back of leather buttons
        k.box((1.8, 0, 25), (3.4, 88, 50), "walnut_dark", .8); k.box((4.1, 0, 36), (1.4, 78, 22), "leather", .7, 3); [k.ball((4.9, -32.5 + 13 * i + (6.5 if j else 0), 31 + 10 * j), .55, "brass", 8, 4) for j in (0, 1) for i in range(6 - j)]; k.box((3, 0, 51), (6, 91, 2.2), "walnut_dark", .7)
        for y in (-36.6, 36.6): k.box((48, y, 11), (84, 1.8, 9), "walnut_dark", .5)
        k.box((92.4, 0, 12), (2.4, 76, 22), "walnut_dark", .7); k.box((90, 0, 2), (4, 70, 4), "walnut_dark"); bedding(k, "velvet_wine", "canvas", 17, drop=4.6); night(k, s, "walnut_dark", "lit_soft")
for kind in ("deco", "brass", "white", "club"):
    for side, s in (("n", 1), ("s", -1)): model(f"rooms_bed_{kind}_{side}", budget=5200)(lambda k, kind=kind, s=s: bed(k, s, kind))
@model("rooms_bed_old", budget=3000)
def bed_old(k):
    """old iron bed with a bare striped mattress and a folded gray blanket, 92 long"""
    for x, h in ((2, 40), (90, 28)):
        k.tube([(x, -35, 0), (x, -35, h - 5), (x, -33.5, h - 1.5), (x, -30, h), (x, 30, h), (x, 33.5, h - 1.5), (x, 35, h - 5), (x, 35, 0)], 1, "iron", 8); k.tube([(x, -35, 12), (x, 35, 12)], .7, "iron", 6); [k.tube([(x, y, 12), (x, y, h)], .4, "iron", 6) for y in range(-25, 26, 10)]
    for y in (-35, 35): k.box((46, y, 11.5), (88, 1, 2.6), "iron", .2)
    k.box((46, 0, 16.6), (84, 68, 7.5), "canvas", 2.4, 3); k.pillow((14, 3, 22.6), (17, 28, 6), "linen", (0, -8, 9)); k.box((76, -6, 21.4), (17, 40, 2), "rose", .8, 3, (0, 0, 5)); k.box((76, -6, 23.4), (16, 38, 1.7), "rose", .7, 3, (0, 0, 3))
# ---------------------------------------------------------------- wardrobes, 54 wide, 24 deep, 88 high, back at x = 0
def wardrobe(k, wood, door, knob="brass", mirror=True, ajar=0, top="suit"):
    k.box((11.5, 0, 2.2), (21, 51, 4.4), wood, .4); k.box((11.3, 0, 43), (21.4, 52, 77.2), wood, .5); k.box((12, 0, 82.8), (24, 54, 2.4), wood, .9, 3); k.box((11.6, 0, 84.6), (22.4, 52, 1.5), wood, .4)
    for s in (-1, 1):
        y = s * 12.9; field(k, (22, y, 17), 24.4, 62, wood, 1.3, 3, "mirror" if mirror and s < 0 else door); field(k, (22, y, 6), 24.4, 9.6, wood, 1.1, 2); k.ball((24, y, 10.8), .9, knob, 10, 6); k.tube([(23, s * 2.6, 44), (24.6, s * 2.6, 44.6), (24.6, s * 2.6, 50.4), (23, s * 2.6, 51)], .4, knob, 6)
    if top == "suit":        # trunk and hat box on top, as in every hotel
        k.box((11, -9, 90.2), (16, 30, 9.4), "leather", .8, 2, (0, 0, 4)); [k.box((11, y, 90.2), (16.5, 1.6, 9.8), "brass_old", .3, 1, (0, 0, 4)) for y in (-18, 0)]
        k.lathe([(6.4, 0), (6.4, 6.6), (6.7, 6.7), (6.7, 8.8), (0, 9.2)], "stripe_rose", 18, (11, 16.5, 85.4))
    elif top == "box": k.lathe([(7.4, 0), (7.4, 7), (7.8, 7.1), (7.8, 9), (0, 9.4)], "sealight", 18, (11, 12, 85.4)); k.lathe([(6, 0), (6, 5), (6.3, 5.1), (6.3, 6.8), (0, 7.1)], "coral", 18, (11, 13, 94.9)); k.pillow((11, -12, 88), (14, 24, 6), "linen", (0, 0, 8))
@model("rooms_wardrobe_walnut", budget=2200)
def w1(k): wardrobe(k, "walnut", "walnut")
@model("rooms_wardrobe_dark", budget=2200)
def w2(k): wardrobe(k, "walnut_dark", "rosewood", mirror=False, top="suit")
@model("rooms_wardrobe_white", budget=2200)
def w3(k): wardrobe(k, "white", "sealight", top="box")
# ---------------------------------------------------------------- desk with its chair, back of the desk at x = 0, 62 wide
def chair(k, x, y, a, wood, seat):
    n = len(k.parts); k.box((0, 0, 17), (16, 16.5, 1.6), wood, .5); k.box((.3, 0, 18.5), (14.6, 15, 1.9), seat, .9, 3)
    for s in (-1, 1): k.tube([(6.7, s * 6.9, 0), (6.9, s * 7, 16.4)], [.55, .85], wood, 8); k.tube([(-8.6, s * 6.6, 0), (-7.2, s * 7, 16), (-8, s * 7, 26), (-10.6, s * 6.6, 37)], [.55, .85, .8, .6], wood, 8)
    k.tube([(-10.5, -6.6, 36.4), (-11.3, -3, 37.6), (-11.5, 0, 37.9), (-11.3, 3, 37.6), (-10.5, 6.6, 36.4)], .9, wood, 8); k.tube([(-8.7, -6.9, 28), (-9.2, 0, 28.4), (-8.7, 6.9, 28)], .65, wood, 6); [k.tube([(-8.9, y, 28.2), (-11, y * 1.15, 37.2)], .35, wood, 6) for y in (-3, 0, 3)]
    [p.turn(z=a).move(x, y, 0) for p in k.parts[n:]]
def desk(k, wood, seat, knob="brass", top=None):
    k.box((12, 0, 28.9), (24.4, 62, 1.8), wood, .5); k.box((12, 0, 29.9), (17, 50, .25), top or "leather_sea")
    for s in (-1, 1):
        k.box((11.5, s * 21.8, 17), (21, 15.6, 21.6), wood, .35); [k.cyl((11.5 + a * 9, s * 21.8 + b * 6.2, 0), .7, 6.4, wood, 8, r2=1.1) for a in (-1, 1) for b in (-1, 1)]
        for z in (9.9, 17, 24.1): k.box((22.2, s * 21.8, z), (.8, 13.4, 5.9), wood, .3); k.ball((23.1, s * 21.8, z), .65, knob, 8, 5)
    k.box((11.5, 0, 25.8), (20, 28, 4), wood, .3); k.ball((22, 0, 25.8), .6, knob, 8, 5)
@model("rooms_desk_walnut", budget=3200)
def d1(k): desk(k, "walnut", "velvet_sea"); chair(k, 31, 3, 158, "walnut", "velvet_sea")
@model("rooms_desk_dark", budget=3200)
def d2(k): desk(k, "walnut_dark", "leather", top="leather"); chair(k, 30, -4, 205, "walnut_dark", "leather")
@model("rooms_desk_white", budget=3200)
def d3(k): desk(k, "white", "velvet_coral", top="sealight"); chair(k, 32, 4, 171, "white", "velvet_coral")
# ---------------------------------------------------------------- washbasin with shelf, mirror, towel: back at x = 0
@model("rooms_basin", budget=2600)
def basin(k):
    k.lathe([(4, 0), (4.2, 1), (2.9, 3), (2.4, 12), (2.7, 21), (3.8, 25)], "porcelain", 16, (7, 0, 0)); rim = [(r * cos(a), q * sin(a), z) for r, q, z in ((1, 1, 0),) for a in (0,)]
    def ring(rx, ry, z): return [(7.6 + rx * cos(2 * pi * i / 20), ry * sin(2 * pi * i / 20), z) for i in range(20)]
    k.loft([ring(3.6, 4, 24), ring(6.2, 9.4, 27.4), ring(7.4, 11.4, 30.6), ring(7.5, 11.5, 31.6), ring(6.3, 10.2, 31.7), ring(5.6, 9.2, 29.4), ring(2, 3, 27.6)], "porcelain"); k.box((1.2, 0, 33), (2.4, 23, 8), "porcelain", .8, 2)
    for y in (-5, 5): k.cyl((3.4, y, 35), .5, 1.4, "brass", 8); k.box((3.4, y, 36.7), (.6, 2.8, .5), "brass", .2); k.box((3.4, y, 36.7), (2.8, .6, .5), "brass", .2)
    k.tube([(2.4, 0, 35), (3, 0, 38), (5, 0, 39), (6.8, 0, 38), (7, 0, 36.6)], .5, "brass", 8); k.box((3, 0, 47), (5, 22, .5), "glass_sea", .1); [k.box((2.4, s * 9, 46.3), (4, .5, .8), "brass", .1) for s in (-1, 1)]; glass(k, 3.2, -6, 47.3, "cup"); k.cyl((3.2, 5, 47.3), .9, 4.2, "coral", 10, .2); k.cyl((3.4, 7.4, 47.3), .7, 2.6, "brass", 10, .2)
    k.lathe([(11.2, 0), (11.2, .7), (10.2, 1)], "brass", 28, (.1, 0, 66), (0, 90, 0)); k.cyl((1.1, 0, 66), 10.1, .25, "mirror", 28, turn=(0, 90, 0))
    for s in (1,): k.tube([(0, s * 15, 42), (2.6, s * 15, 42), (2.6, s * 24, 42), (0, s * 24, 42)], .35, "brass", 6); k.box((3.1, s * 19.5, 34), (.5, 7.4, 16.6), "linen", .2); k.box((2.1, s * 19.5, 36), (.5, 7.4, 12.6), "linen", .2); k.box((2.6, s * 19.5, 42.5), (1.5, 7.4, .5), "linen", .2); k.box((3.4, s * 19.5, 29), (.3, 7.5, 1.6), "seamid", .05)
# ---------------------------------------------------------------- window: curtains on a rod and a radiator below. Middle of the window at y = 0, plane of the wall x = 0. Window 100 wide, 46 to 130
def window(k, mat, long, seed, radiator=True):
    k.tube([(4.4, -69, 138), (4.4, 69, 138)], .85, "brass", 10); [k.ball((4.4, s * 70, 138), 1.8, "brass", 12, 8) for s in (-1, 1)]; [k.tube([(-4, y, 138), (4.4, y, 138)], .6, "brass", 6) for y in (-60, 0, 60)]; z0 = 3 if long else 51; tie = 62 if long else 78
    for s in (-1, 1): drape(k, *sorted((s * 67, s * 30)), z0, 136.8, mat, 6, 1.9, (tie, .42), s, 4.4, seed=seed + s); k.ring((4.6, s * 59.3, tie), 8.6, .8, "brass_old", 16, 6, (0, 0, 0), 1.1).size(.42, 1, 1).move(2.6, 0, 0)
    if not radiator: return
    for i in range(12): k.box((4.3, -24.75 + 4.5 * i, 17.5), (5.4, 3.1, 25), "iron_white", 1.2, 2)
    k.tube([(4.3, -27, 7.5), (4.3, 27, 7.5)], 1, "iron_white", 6); k.tube([(4.3, 25, 8), (4.3, 30.5, 8), (4.3, 31, 7), (4.3, 31, 0)], .7, "brass_old", 8); k.cyl((4.3, 31, 8), 1.3, 2, "brass", 8); [(k.box((4.3, y, 2.6), (5, 2, 5), "iron_white", .5), k.tube([(-4, y, 24), (3, y, 24)], .6, "iron_white", 6)) for y in (-20.25, 20.25)]
for m in ("coral", "sea", "wine"):
    for long in (0, 1): model(f"rooms_window_{m}_{long}", budget=4200)(lambda k, m=m, long=long: window(k, "velvet_" + m, long, 3))
for long in (0, 1): model(f"rooms_window_linen_{long}", budget=4200)(lambda k, long=long: window(k, "linen", long, 5))
@model("rooms_curtain", budget=4200)
def curtain(k): window(k, "linen", 0, 9, False)
@model("rooms_crown", budget=3600)
def crown(k):
    """a half round crown on the wall above a bed, white cloth falls out of it to both sides of the head board. Origin = the wall on the floor, 118 high"""
    k.plate([(9 * sin(pi * i / 14), -13 * cos(pi * i / 14)) for i in range(15)], 3, "gilded", .6, (0, 0, 115)); k.plate([(10.4 * sin(pi * i / 14), -14.6 * cos(pi * i / 14)) for i in range(15)], 1.2, "gilded", .4, (0, 0, 118.05)); k.lathe([(0, 0), (1.6, .6), (.6, 1.6), (0, 3.4)], "gilded", 10, (4, 0, 119.2))
    for s in (-1, 1):
        R = []
        for i in range(10): t = i / 9; z = 115.6 - 107 * t; a, b = (1 + 38 * t ** .62), (12 + 35 * t ** .8); R.append([(4.6 + (1.6 - .7 * t) * sin(2 * pi * 4 * j / 20) + 1.5 * (1 - t) + .5 * d, s * (a + (b - a) * j / 20), z) for d, J in ((1, range(21)), (-1, range(20, -1, -1))) for j in J])
        k.loft(R, "linen")
# ---------------------------------------------------------------- lamps. Origin = the ceiling (they hang down) or the wall
@model("rooms_bowl", budget=1300)
def bowl(k):
    """glass bowl on three brass rods under a plaster rose, 26 deep"""
    k.lathe([(0, -2.3), (5, -2.2), (7, -1.7), (11, -1.5), (13, -.8), (15, -.6), (15.6, 0)], "white", 28); k.cyl((0, 0, -5), 1.6, 3, "brass", 14, .4); [k.tube([(.9 * cos(a), .9 * sin(a), -4.5), (9.7 * cos(a), 9.7 * sin(a), -19)], .22, "brass", 5) for a in (0, 2.1, 4.2)]
    k.lathe([(0, -26), (4, -25.5), (7.6, -23.4), (9.6, -20), (9.8, -19), (9.3, -19), (7, -22.6), (0, -24.8)], "lit_soft", 24); k.ring((0, 0, -19.2), 9.9, .5, "brass", 28, 6); k.ball((0, 0, -26.6), .9, "brass", 10, 6)
@model("rooms_lantern", budget=1600)
def lantern(k):
    """corridor lamp: eight sided Art Deco lantern, 24 deep"""
    k.lathe([(1.2, -3), (4.6, -1), (4.8, 0)], "brass", 16); k.tube([(0, 0, -2), (0, 0, -7)], .4, "brass", 8); k.lathe([(6.4, -10), (5.8, -8.6), (2, -7), (.5, -6.4)], "brass", 8); k.lathe([(4.3, -22.5), (5.8, -20), (6, -10.2)], "lit_soft", 8); k.lathe([(0, -25.4), (1, -25), (1.6, -24), (4.6, -22.6), (4.5, -22)], "brass", 8)
    for i in range(8): a = pi / 4 * i; k.tube([(6.1 * cos(a), 6.1 * sin(a), -10), (5.9 * cos(a), 5.9 * sin(a), -20), (4.4 * cos(a), 4.4 * sin(a), -22.5)], .25, "brass", 5)
@model("rooms_sconce", budget=1400)
def sconce(k):
    """wall lamp like a shell of glass over a brass bracket, x = 0 is the wall, origin = middle of the plate"""
    k.box((.5, 0, -1), (1, 4.6, 13), "brass", .4, 2); k.lathe([(0, -4.6), (.7, -4), (.5, -3), (1, -2), (1.1, 0)], "brass", 10, (3.4, 0, -2)); k.tube([(.8, 0, -3), (2.2, 0, -4.2), (3.4, 0, -2.6)], .5, "brass", 8); R = []
    for z, r in ((0, 1.6), (2, 3.4), (5, 5.4), (8.4, 6.9), (11, 7.4)): R.append([(.4 + (r * .8) * max(0, sin(pi * i / 16)) * (1 + .05 * (i % 2)), -r * cos(pi * i / 16), z - 1.5) for i in range(17)])
    k.loft(R, "lit_soft"); k.tube([(.6 + 7.5 * .8 * sin(pi * i / 16), -7.5 * cos(pi * i / 16), 9.6) for i in range(17)], .35, "brass", 6)
# ---------------------------------------------------------------- an open door leaf, 78 x 110, hinge at the origin, the leaf along +x
@model("rooms_door", budget=3400)
def door(k):
    """the same door as house.leaf_face: stiles and rails, sunk panels with a raised field, knob and keyhole plate"""
    W, H, Z = 78, 109.4, .6; rows = ((10.5, 35.5), (43.5, H - 6.5)); k.box((W / 2, 0, Z + H / 2), (W - 2, 1, H - 2), "walnut_dark", 0)
    for x in (2.7, W - 2.7): k.box((x, 0, Z + H / 2), (5.4, 2.8, H), "walnut", .2, 1)
    for a, b in ((0, 10.5), (35.5, 43.5), (H - 6.5, H)): k.box((W / 2, 0, Z + (a + b) / 2), (W - 10.8, 2.78, b - a), "walnut", .2, 1)
    for a, b in rows:
        k.box((W / 2, 0, Z + (a + b) / 2), (4.6, 2.76, b - a), "walnut", .2, 1)
        for c in (-1, 1):
            m = W / 2 + c * (2.3 + 31.3 / 2); w, h, z = 31.3, b - a, Z + (a + b) / 2
            for s in (-1, 1):
                k.box((m, s * .78, z), (w - 5, .7, h - 5), "walnut", .32, 1)
                for u in (-1, 1): k.box((m + u * (w / 2 - .55), s * .95, z), (1.1, .9, h), "walnut", .35, 2); k.box((m, s * .94, z + u * (h / 2 - .55)), (w - 2.2, .88, 1.1), "walnut", .35, 2)
    for s in (-1, 1):
        k.box((W / 2, s * 1.48, Z + 5), (W - 3, .2, 8), "brass", .05); k.box((W - 2.7, s * 1.5, 39.2), (2.3, .34, 8.6), "brass", .12, 2); k.cyl((W - 2.7, s * 1.62, 41), 1.05, .5, "brass", 18, .15, (-90 * s, 0, 0)); k.cyl((W - 2.7, s * 2, 41), .5, 1.6, "brass", 12, 0, (-90 * s, 0, 0)); k.ball((W - 2.7, s * 4.1, 41), 1.3, "brass", 18, 12); k.box((W - 2.7, s * 1.7, 37.4), (.4, .04, 1.3), "ink", 0)
    for z in (14, 58, 98): k.cyl((.1, -1.5, z - 2.2), .45, 4.4, "brass", 10)
# ---------------------------------------------------------------- what the guests left. Origin = where it stands
@model("rooms_tripod", budget=2600)
def tripod(k):
    """101, the photographer: a wooden plate camera on its tripod under the black cloth"""
    for a in (20, 140, 260): c, s = cos(math.radians(a)), sin(math.radians(a)); k.tube([(1.5 * c, 1.5 * s, 46), (8 * c, 8 * s, 23), (14 * c, 14 * s, 0)], [1, 1, .6], "oak", 8); k.ring((7.6 * c, 7.6 * s, 24), 1.3, .3, "brass", 10, 5)
    k.cyl((0, 0, 45), 3.4, 2, "brass", 16, .4); k.box((0, 0, 48), (16, 11, 1.6), "walnut", .3); k.box((-5.6, 0, 55.5), (3, 13, 13.4), "walnut", .4); k.box((6.4, 0, 54.6), (2, 11, 11.6), "walnut", .4)
    for i in range(6): k.box((-3.4 + 1.6 * i, 0, 55), (.9, 11.4 - .5 * i, 11.4 - .5 * i), "black", .1)
    k.lathe([(3, 0), (3, 2.6), (3.5, 2.8), (3.5, 4.4), (2.6, 4.5), (2.4, 3.4)], "brass", 18, (7.3, 0, 55), (0, 90, 0)); k.cyl((10.6, 0, 55), 2.3, .2, "glass_sea", 16, turn=(0, 90, 0))
    R = [];
    for x, w, h, z in ((-16, 7.5, 9, 53), (-12, 8.2, 11, 54), (-7.5, 8, 9, 55.2), (-3, 7.6, 8.6, 55.4)): R.append([(x + .8 * sin(3 * a), w * cos(a) * (1 + .05 * sin(5 * a)), z + h * sin(a) - (14 if sin(a) < -.3 and x < -10 else 0)) for a in [2 * pi * i / 16 for i in range(16)]])
    k.loft(R, "black")
@model("rooms_vanity", budget=3200)
def vanity(k):
    """102, the singer: mirror with lamps around it, powder, perfume, a string of pearls. For a desk (top = 0)"""
    k.box((5, 0, 16), (2, 40, 30), "white", .8, 2); k.box((6.2, 0, 16), (.4, 31, 21.5), "mirror", .05); k.box((5, 0, .8), (9, 40, 1.6), "white", .5)
    for y, z in [(-17.6, 4 + 6 * i) for i in range(5)] + [(17.6, 4 + 6 * i) for i in range(5)] + [(-11.5 + 7.7 * i, 28.8) for i in range(4)]: k.cyl((5.8, y, z), .9, .8, "brass", 8, turn=(0, 90, 0)); k.ball((7.5, y, z), 1.35, "lit", 10, 6)
    k.lathe([(2, 0), (2.4, .6), (2.4, 2), (0, 2.8)], "rose", 14, (13, -10, 0)); k.lathe([(1.2, 0), (1.5, 2), (.5, 3), (.4, 4), (.9, 4.2), (0, 5.6)], "glass_sea", 12, (12, 9, 0)); k.lathe([(1, 0), (1, 2.4), (.3, 2.8), (.5, 4.6), (0, 5)], "glass_amber", 10, (15, 13, 0)); [k.ball((17 + 3 * cos(i * .5) + .05 * i, -1 + 5 * sin(i * .5) + .1 * i, .5), .5, "porcelain", 6, 4) for i in range(13)]; k.cyl((16, -16, 0), .5, 2.6, "coral", 8, .1, (0, 0, 0))
@model("rooms_toys", budget=3600)
def toys(k):
    """103, the child: a tower of bricks, paper boats in a line, a tin train"""
    R = random.Random(4); C = ("coral", "sea", "ochre", "white", "seamid")
    for i, (x, y, z) in enumerate(((0, 0, 0), (0, 5, 0), (.4, 2.4, 4), (.1, -4.8, 0), (-.3, 2.8, 8), (8, 6, 0), (5, -9, 0))): k.box((x, y, z + 2), (4, 4, 4), C[i % 5], .25, 1, (0, 0, R.uniform(-16, 16)))
    k.loft([[(a, b, 12) for a, b in ((-2, .7), (2, .7), (2, 4.7), (-2, 4.7))], [(-.2, 2.7, 15.4)]], "coral")
    for i in range(4):
        n = len(k.parts); k.loft([[(-5, 0, 2.9)], [(-3, -1.7, 2.5), (-2.5, 0, 0), (-3, 1.7, 2.5), (-3, 0, 1.4)], [(3, -1.7, 2.5), (2.5, 0, 0), (3, 1.7, 2.5), (3, 0, 1.4)], [(5, 0, 2.9)]], "paper"); k.loft([[(-2.4, -.12, 1.5), (2.4, -.12, 1.5), (2.4, .12, 1.5), (-2.4, .12, 1.5)], [(-.1, -.05, 5), (.1, -.05, 5), (.1, .05, 5), (-.1, .05, 5)]], "paper" if i % 2 else "sealight"); put(k, n, 14 + 7 * i, 16 - 5 * i + (i % 2) * 3, 0, -40 + 14 * i)
    for i in range(3):
        n = len(k.parts); k.box((0, 0, 3.4), (8, 4, 3.4 if i else 2), C[i], .4); [k.cyl((a, s * 2.1, 1.3), 1.3, .5 * s, "iron", 12, turn=(-90, 0, 0)) for a in (-2.4, 2.4) for s in (-1, 1)]
        if not i: k.cyl((-2, 0, 5.4), 1.9, 6, "sea", 12, .3, (0, 90, 0)); k.cyl((2.6, 0, 6.8), .7, 2.4, "brass", 10, r2=1); k.box((-3, 0, 6.6), (2.6, 4, 4.6), "coral", .3)
        put(k, n, 30 - 9.2 * i, -14 - 2 * i, 0, 12)
@model("rooms_cards", budget=3600)
def cards(k):
    """104, the gambler: chips, a last hand of cards, whisky, ashtray. For a desk"""
    R = random.Random(9); k.box((12, 0, .15), (16, 34, .3), "felt", .1)
    for i, (x, y, n_, m) in enumerate(((9, -10, 9, "coral"), (12, -12, 6, "sea"), (9.5, -6.5, 12, "white"), (13, -8, 4, "black"), (7, 6, 7, "coral"), (16, 2, 2, "ochre"))): [k.cyl((x + R.uniform(-.12, .12), y + R.uniform(-.12, .12), .3 + .42 * j), 1.45, .4, m, 14, .07) for j in range(n_)]
    for i in range(5): n = len(k.parts); k.box((0, 0, 0), (4.6, 3.2, .06), "white"); k.box((-1.4, .8, .05), (.7, .6, .05), "coral" if i % 2 else "black"); k.box((.3, 0, .05), (1.1, 1, .05), "coral" if i % 2 else "black"); [p.turn(z=-30 + 15 * i).move(18 + 1.2 * cos(i - 2), 8 + 2.6 * (i - 2) * .8, .42 + .12 * i) for p in k.parts[n:]]
    bottle(k, 6, 15, .3, "glass_amber", 10); k.cyl((6, 15, .4), 1.3, 4, "ochre", 12); glass(k, 11, 14, .3, "cup"); k.lathe([(2.4, 0), (2.9, 1.1), (2.3, 1.1), (1.9, .4)], "porcelain", 14, (17, -15, .3)); k.tube([(16, -14, 1.3), (19, -11, 1.4)], .35, "leather", 6)
@model("rooms_globe", budget=3600)
def globe(k):
    """105, the professor: a globe, a leaning pile of books, a magnifier. For a desk"""
    k.lathe([(4.2, 0), (4.3, .6), (1.4, 1.4), (.7, 2.4), (.8, 4)], "walnut", 18, (10, -14, 0)); k.ball((10, -14, 11), 6.2, "seamid", 24, 14, (0, 23, 0)); R = random.Random(3)
    for a, b, r in ((20, 20, 3), (70, -10, 2.6), (150, 30, 3.4), (215, 5, 2.6), (300, 35, 3), (330, -25, 2.2)): u, v = math.radians(a), math.radians(b); k.ball((10 + 5.15 * cos(u) * cos(v), -14 + 5.15 * sin(u) * cos(v), 11 + 5.15 * sin(v)), r * .42, "ochre", 10, 6, size=(1, 1, 1)).size(1)
    k.ring((10, -14, 11), 7, .3, "brass", 28, 5, (90, 0, 20)); z = 0
    for i, (m, s) in enumerate((("wine", (9, 12, 2)), ("sea", (8, 11, 1.6)), ("leather", (8, 11.5, 2.2)), ("ochre", (7, 10, 1.2)), ("ink", (6.5, 9.4, 1.8)), ("coral", (6, 9, 1)))): z = book(k, 10 + R.uniform(-.8, .8), 15 + R.uniform(-.8, .8), z, R.uniform(-18, 18), m, s)
    k.box((15, 1, .2), (10, 15, .3), "paper", .05, 1, (0, 0, 8)); k.box((15.4, 1, .45), (9.4, 7, .2), "linen", .05, 1, (0, 0, 8)); k.ring((16, 3, .9), 2, .25, "brass", 16, 6); k.tube([(17.6, 4.4, .9), (20.5, 6.8, .9)], .4, "walnut", 8)
@model("rooms_champagne", budget=3000)
def champagne(k):
    """106, just married: champagne in its bucket, two glasses, a bouquet. For a desk"""
    k.lathe([(3.6, 0), (3.8, .5), (4.9, 9), (5.3, 9.4), (5, 9.5), (4.5, 8.6), (0, 8)], "steel", 20, (10, -4, 0)); k.ring((10, -9.4, 7.4), 1.1, .2, "steel", 10, 5, (90, 0, 0)); bottle(k, 11, -4.5, 3, "cellars_bottle", 13, (14, 18, 0)); n = len(k.parts); glass(k, 0, 0, 0, "flute"); put(k, n, 17, 6, 0); n = len(k.parts); glass(k, 0, 0, 0, "flute"); put(k, n, 14, 10, .9, 30, 86); R = random.Random(2)
    for i in range(9): a, b = R.uniform(0, 6.3), R.uniform(0, 1); p = (8 + 2.6 * b * cos(a), 20 + 3 * b * sin(a) - 2, 4.2 + 1.4 * (1 - b)); k.blossom((p[0], p[1], p[2] + .5), 1.6, ("coral", "white", "rose")[i % 3], (R.uniform(-30, 30), R.uniform(-30, 30), 0)); k.tube([p, (11, 9.5, .8)], .18, "hedge", 5)
    k.loft([[(8 + 4 * cos(a), 18 + 4 * sin(a), 3.6) for a in [2 * pi * i / 12 for i in range(12)]], [(11 + .8 * cos(a), 10 + .8 * sin(a), .9) for a in [2 * pi * i / 12 for i in range(12)]]], "linen")
@model("rooms_telescope", budget=2600)
def telescope(k):
    """107 and 207: a brass telescope on a tripod, it looks to +x and up"""
    for a in (60, 180, 300): c, s = cos(math.radians(a)), sin(math.radians(a)); k.tube([(1 * c, 1 * s, 46), (13 * c, 13 * s, 0)], [1.1, .7], "walnut", 8); k.ball((13 * c, 13 * s, .6), .8, "brass", 8, 5)
    k.ring((0, 0, 22), 6.6, .3, "brass", 20, 5); k.cyl((0, 0, 44), 2.2, 4, "brass", 14, .5); k.ball((0, 0, 50), 2.2, "brass", 14, 8); n = len(k.parts)
    k.lathe([(1.2, -19), (1.4, -18.6), (1.4, -16), (1, -15.6), (1, -11), (1.7, -10.6), (1.7, 4), (1.9, 4.2), (2.4, 5), (2.4, 20), (2.8, 20.3), (2.8, 24), (2.4, 24), (2.3, 23)], "brass", 18); k.lathe([(1.84, -7), (1.84, 1)], "leather", 18); k.cyl((0, 0, 23), 2.2, .2, "glass_sea", 16); [p.turn(y=64).move(0, 0, 53) for p in k.parts[n:]]
@model("rooms_typewriter", budget=3600)
def typewriter(k):
    """108, the writer: typewriter with a sheet in it, a pile of paper, coffee. For a desk. The keys look to +x"""
    k.loft([[(3, -7.5, .6), (20, -7.5, .6), (20, -7.5, 2.2), (13, -7.5, 5.4), (12, -7.5, 8), (4, -7.5, 8.6), (3, -7.5, 7)], [(3, 7.5, .6), (20, 7.5, .6), (20, 7.5, 2.2), (13, 7.5, 5.4), (12, 7.5, 8), (4, 7.5, 8.6), (3, 7.5, 7)]], "ink")
    for r in range(4): [k.cyl((19 - 1.75 * r, -5.6 + 1.25 * j + .3 * (r % 2), 2.5 + .82 * r), .48, .7, "white", 8) for j in range(9)]
    k.box((20, 0, 2.1), (.9, 8, .5), "ink", .15); k.cyl((6.4, -9, 9.8), 1.2, 18, "black", 12, .1, (-90, 0, 0)); [k.cyl((6.4, s * 9.4, 9.8), 1.6, .9, "ink", 12, .2, (-90 * s, 0, 0)) for s in (-1, 1)]; k.tube([(6.4, 9, 10.4), (9, 11.6, 11.4), (9.6, 12.4, 11)], .25, "steel", 6)
    k.loft([[(x, y, z) for y in (-5.4, 5.4) for x, z in ((5, 9.4), (4.3, 12), (2.6, 17.5), (2.3, 17.5), (4, 12), (4.7, 9.4))][:6], [(x, 5.4, z) for x, z in ((5, 9.4), (4.3, 12), (2.6, 17.5), (2.3, 17.5), (4, 12), (4.7, 9.4))]], "paper"); k.box((11, -18, 1.2), (11, 8.6, 2.4), "paper", .05, 1, (0, 0, 5)); k.box((11, -18.2, 2.55), (11, 8.6, .15), "white", 0, 1, (0, 0, -6))
    k.lathe([(1.3, 0), (1.9, 1.4), (1.9, 3.4), (1.6, 3.4), (1.5, 2.4)], "porcelain", 14, (14, 17, .5)); k.lathe([(1.6, 0), (3, .5), (3, .7)], "porcelain", 14, (14, 17, 0)); k.ring((14, 19.4, 2.5), 1, .25, "porcelain", 10, 5, (0, 90, 90))
@model("rooms_bass", budget=4200)
def bass(k):
    """109, the musician: a double bass, 72 high, leans back to -x a little; its bow beside it"""
    H = [(0, 5), (6, 5.6), (11.4, 9), (13.4, 15), (12.4, 21), (8.8, 25.5), (8, 29), (9.2, 33), (10.4, 37), (9.6, 42.4), (6, 46), (1.6, 48)]
    k.plate(H + [(-y, z) for y, z in H[:0:-1]], 6.5, "rosewood", .5, (-3.2, 0, 0), (90, 0, 90)); k.box((4.4, 0, 52), (1.6, 2, 38), "walnut_dark", .5); k.box((2.6, 0, 58), (2, 2.4, 28), "rosewood", .6); k.tube([(2.6, 0, 70), (2.4, 0, 74), (.6, 0, 76), (-1, 0, 74.6), (-.4, 0, 73.2)], [1.2, 1, .9, .8, .6], "rosewood", 8); [k.tube([(2.4, -3.6, z), (2.4, 3.6, z)], .3, "brass", 6) for z in (68.4, 71)]
    k.box((5.6, 0, 22.5), (3.4, 5.6, 1), "oak", .3); k.box((4.4, 0, 13.5), (1, 3.4, 10), "walnut_dark", .4); [k.tube([(5, y * .7, 17), (7.2, y, 23), (5.4, y * .5, 69)], .1, "steel", 4) for y in (-1.6, -.5, .5, 1.6)]; k.cyl((0, 0, 0), .4, 8, "steel", 8)
    for s in (-1, 1): k.tube([(3.45, s * 4.6, 26), (3.5, s * 5.2, 25), (3.5, s * 4.7, 22), (3.5, s * 5.6, 19), (3.45, s * 6.2, 18)], .28, "black", 5)
    [p.turn(y=-9).move(0, 0, 0) for p in k.parts]; k.tube([(8, 16, .6), (-9, 19, 30)], .35, "rosewood", 6)
@model("rooms_birdcage", budget=3600)
def birdcage(k):
    """110, the old lady: a cage on a stand, its little door open, the bird is gone"""
    k.lathe([(8, 0), (8.2, .6), (3, 1.6), (1, 3), (.8, 30), (1.2, 33), (3, 34.4), (9, 35)], "brass", 20); k.lathe([(9.4, 35), (9.6, 35.4), (9.6, 37), (9.2, 37.2)], "iron_white", 20)
    for i in range(20):
        a = 2 * pi * i / 20
        if i in (0, 1, 19): k.tube([(9.1 * cos(a), 9.1 * sin(a), 47)] + [(9.1 * cos(b * pi / 10) * cos(a), 9.1 * cos(b * pi / 10) * sin(a), 52 + 9 * sin(b * pi / 10)) for b in range(0, 5)], .17, "brass", 4); continue
        k.tube([(9.1 * cos(a), 9.1 * sin(a), 37)] + [(9.1 * cos(b * pi / 10) * cos(a), 9.1 * cos(b * pi / 10) * sin(a), 52 + 9 * sin(b * pi / 10)) for b in range(0, 5)], .17, "brass", 4)
    [k.ring((0, 0, z), 9.2, .25, "brass", 24, 5) for z in (47, 52)]; k.ball((0, 0, 61.4), 1.2, "brass", 10, 6); k.ring((0, 0, 64), 1.6, .25, "brass", 12, 5, (90, 0, 0)); k.tube([(0, -3.4, 46), (0, 3.4, 46)], .3, "walnut", 6); [k.tube([(0, s * 3.2, 46), (0, 0, 57)], .08, "brass", 4) for s in (-1, 1)]
    n = len(k.parts); [k.tube([(0, y, 0), (0, y, 9.6)], .16, "brass", 4) for y in (0, 1.6, 3.2, 4.8)]; [k.tube([(0, 0, z), (0, 4.8, z)], .16, "brass", 4) for z in (0, 9.6)]; [p.turn(z=-40).move(9.3, 3.2, 37.3) for p in k.parts[n:]]; R = random.Random(1); [k.ball((6 + 9 * R.random(), -9 + 18 * R.random(), .25), .3, "ochre", 5, 3) for _ in range(9)]
@model("rooms_trophy", budget=3200)
def trophy(k):
    """111, the football team: the cup, two scarves, a whistle. For a desk"""
    k.box((11, 0, 1.6), (8, 8, 3.2), "marble_black", .5); k.lathe([(2.6, 3.2), (2.2, 3.8), (.8, 5), (.7, 7), (1.3, 7.8), (.8, 8.6), (2.4, 10), (4.6, 13), (5.2, 17), (5.6, 20), (5.2, 20), (4.6, 17.4), (0, 14)], "gilded", 24, (11, 0, 0))
    for s in (-1, 1): k.tube([(11, s * 4.9, 18.4), (11, s * 8, 19), (11, s * 8.6, 16.4), (11, s * 6.6, 13.6), (11, s * 4, 12)], .45, "gilded", 8)
    for s, m in ((-1, "sea"), (1, "coral")): cover(k, 2, 20, 8, 1.6, 1.5, m, 8, .4, s + 3, .1, .5).move(0, s * 17, 0)
    k.cyl((20, 6, .6), .9, 1, "brass", 10, .2, (-90, 0, 0))
def hat(k, at, mat, band, brim=7, h=4.6, turn=(0, 0, 0), soft=True):
    n = len(k.parts); q = .48 * brim; k.lathe([(q + .2, .3), (brim - .3, -.2 if soft else .2), (brim, .25), (brim - .2, .5), (q + .3, .8), (q, 1.2), (q * .96, h - 1), (q * .82, h - .2), (q * .4, h - (.7 if soft else 0)), (0, h - (.9 if soft else 0))], mat, 20, squash=.9); k.lathe([(q + .25, .85), (q + .12, 2)], band, 20, squash=.9); [p.turn(*turn).move(*at) for p in k.parts[n:]]
@model("rooms_hats", budget=6500)
def hats(k):
    """112, the traveller in hats: two rows of them on a rail of pegs on the wall. x = 0 is the wall, z = 0 the lower row"""
    C = (("canvas", "ink", 7, 4.6), ("ink", "wine", 6.6, 5), ("coral", "white", 8.6, 3.8), ("linen", "sea", 7.4, 4.4), ("sea", "ochre", 6.8, 4.8), ("walnut", "ink", 7, 4.8), ("rose", "wine", 9, 3.6), ("white", "black", 6.8, 3.4), ("wine", "ink", 6.4, 4.6), ("canvas", "coral", 8.4, 4))
    for j in (0, 1): k.box((.7, 0, 20 * j + 7.6), (1.4, 92, 3.2), "walnut", .4)
    for i, (m, b, r, h) in enumerate(C): j = i // 5; y = -36 + 18 * (i % 5) + (4 if j else -2); z = 20 * j + 7.6; k.tube([(1, y, z), (4.4, y, z + .8)], .45, "brass", 6); k.ball((4.6, y, z + .9), .8, "brass", 8, 5); hat(k, (2.6, y, z - 1.4), m, b, r, h, (0, 76 + (i * 7) % 9, (i * 13) % 11 - 5))
@model("rooms_magic", budget=3600)
def magic(k):
    """205, the magician: top hat, wand, cards out of the hat, a silk in three colors. For a desk"""
    n = len(k.parts); k.lathe([(4.4, 0), (4.1, 6), (4.5, 8), (6.6, 8.4), (7, 8.9), (6.6, 8.9), (4.1, 8.5), (3.8, 6), (3.9, 1), (0, .6)], "ink", 24, squash=.9); k.lathe([(4.28, 5.2), (4.3, 7)], "wine", 24, squash=.9); put(k, n, 10, -8, 0); k.cyl((17, 0, .5), .35, 13, "black", 8, .1, (-90, 0, -12)); k.cyl((17, 0, .5), .38, 1.4, "white", 8, 0, (-90, 0, -12)); R = random.Random(8)
    for i in range(7): k.box((10 + 1.2 * cos(i), -8 + 1.5 * (i - 3) * .5, 10.5 + 3 * sin(pi * i / 6)), (.08, 3, 4.4), ("white", "coral")[i % 2], 0, 1, (10 * (i - 3), 6 * cos(i), 10 * i))
    for i, m in enumerate(("coral", "ochre", "sea")): k.tube(curve([(12 - i, -5, 9.4), (14, 0 + i, 9), (15, 4 + 2 * i, 2), (14 - 3 * i, 9 + 2 * i, .8), (10 + 2 * i, 16, .8), (13 - 4 * i, 21, .7)], 14), [.5 + .35 * sin(j * 1.1) ** 2 for j in range(15)], m, 7)
@model("rooms_easel", budget=3000)
def easel(k):
    """210, the painter: an easel with the mountains of the hotel, the picture looks to +x"""
    for s in (-1, 1): k.tube([(2, s * 13, 0), (-4, s * 2.4, 66)], .9, "oak", 6)
    k.tube([(-22, 0, 0), (-4.4, 0, 60)], .8, "oak", 6); k.box((2.6, 0, 23), (4.6, 30, 1.4), "oak", .3); n = len(k.parts); k.box((0, 0, 14), (1, 38, 28), "linen", .15); z = .55
    k.box((z, 0, 20.5), (.1, 37, 14.6), "sealight"); k.cyl((z + .03, 9, 21.5), 2.6, .08, "ochre", 18, turn=(0, 90, 0))
    for i, (m, P) in enumerate((("seamid", [(-18.5, 13), (-18.5, 17), (-13, 20), (-9, 18), (-5, 24.6), (-2.6, 24.4), (0, 18), (6, 20), (12, 17), (18.5, 20), (18.5, 13)]), ("sea", [(-18.5, 7), (-18.5, 13), (-10, 16.4), (-2, 13), (6, 15.6), (13, 12.4), (18.5, 14), (18.5, 7)]), ("hedge", [(-18.5, .8), (-18.5, 9), (-12, 10.6), (-5, 7), (4, 8.6), (11, 6), (18.5, 8), (18.5, .8)]), ("white", [(-4, 4), (-4, 8), (-1, 8), (-1, 9.6), (1, 9.6), (1, 8), (5, 8), (5, 4)]), ("coral", [(-4.4, 8), (-3.6, 8.8), (-1, 8.8), (-1, 8)]))): k.plate(P[::-1], .06, m, 0, (z + .1 + .07 * i, 0, 0), (90, 0, 90))
    [p.turn(y=-5).move(1.6, 0, 24) for p in k.parts[n:]]; k.box((3.4, -9, 24.2), (3, 8, 1), "walnut", .2); [k.cyl((14 + 2 * i, 20 - 7 * (i % 2), 0), 1.5, 4, ("coral", "sea", "ochre")[i], 12, .2) for i in range(3)]
@model("rooms_gramophone", budget=3600)
def gramophone(k):
    """213: a gramophone with its big horn, a few records"""
    k.box((0, 0, 3.6), (15, 15, 6.4), "walnut", .6, 2); k.box((0, 0, .6), (16.6, 16.6, 1.2), "walnut", .4); k.cyl((0, 0, 6.9), 6, .5, "felt", 28); k.cyl((0, 0, 7.4), 5.8, .2, "black", 28); k.cyl((0, 0, 7.6), 1.7, .06, "coral", 16); k.tube([(-7.4, 0, 4), (-10.4, 0, 4), (-10.4, 3, 4), (-11.6, 3, 4)], .35, "steel", 6)
    P = curve([(-6.5, -5, 7), (-8.4, -6, 11), (-7, -5, 15.6), (-2, -2, 18.4), (4, 1, 21), (10, 4, 23.6)], 14); n = len(P) - 1; rows = []; w = P[-1] - P[-2]; w = w.normalized(); u = w.orthogonal().normalized(); v = w.cross(u); k.tube(P, [.6 + 2 * (i / n) ** 2 for i in range(n + 1)], "brass", 12); c = P[-1]
    k.loft([[tuple(c + w * d + (u * cos(a) + v * sin(a)) * r * (1 + (.06 * cos(8 * a) if r > 6 else 0))) for a in [2 * pi * i / 32 for i in range(32)]] for d, r in ((-.3, 2.4), (3, 3.6), (6, 6), (8, 9.4), (8.8, 12.6), (8.9, 13), (8.3, 12.4), (7.3, 9.2), (5.4, 5.8), (2.6, 3.4), (.4, 2))], "brass"); k.tube([(4, 4.6, 7.6), (-1, 6.6, 9.4), (-6.5, 2, 9), (-6.8, -3.4, 8.6)], .45, "brass", 8); [k.cyl((12 + i, -14 + 1.5 * i, .0 + .25 * i), 5.8, .2, "black" if i % 2 else "paper", 24) for i in range(4)]
@model("rooms_suitcase", budget=3200)
def suitcase(k):
    """an open suitcase on a folding stand, packed in a hurry. Opens to +x"""
    for s in (-1, 1): k.tube([(-7, s * 11, 0), (7, s * 11, 15.5)], .6, "walnut", 6); k.tube([(7, s * 9.6, 0), (-7, s * 9.6, 15.5)], .6, "walnut", 6)
    for x in (-7, 7): k.tube([(x, -12, 15.5), (x, 12, 15.5)], .6, "walnut", 6)
    k.box((0, 0, 16.5), (18.4, 28.4, .9), "leather", .2)
    for s in (-1, 1): k.box((0, s * 13.7, 19.6), (18, .8, 6), "leather", .2); k.box((s * 8.6, 0, 19.6), (.8, 26.6, 6), "leather", .2)
    n = len(k.parts); k.box((0, 0, 0), (18, 28, .8), "leather", .2); k.box((0, 0, .55), (16, 26, .3), "stripe_rose"); [k.box((0, s * 13.7, 2), (18, .8, 3.4), "leather", .2) for s in (-1, 1)]; k.box((8.6, 0, 2), (.8, 26.6, 3.4), "leather", .2); [p.move(9, 0, 0).turn(y=-103).move(-9.4, 0, 22.4) for p in k.parts[n:]]
    for i, (x, y, w, d, m) in enumerate(((-3, -6, 9, 12, "linen"), (3, 6, 10, 11, "sealight"), (-3, 7, 8, 10, "coral"), (3, -7, 8, 11, "white"))): k.box((x, y, 19 + i * .5), (w, d, 3.4), m, 1, 3, (0, 0, 7 * (i - 1)))
    cover(k, 4, 15, 6, 23.5, 3.6, "velvet_sea", 6, .4, 5, .5, .4).move(-3, -4, 0); k.box((-1, 2, 24), (6, 4, .8), "leather", .2, 1, (0, 0, 24))
@model("rooms_shoes", budget=5000)
def shoes(k):
    """a pair of shoes that somebody put in front of the door to be polished"""
    L = ((-5.5, .9, 2.2), (-5.2, 1.35, 3.5), (-4.2, 1.6, 3.8), (-2.6, 1.55, 3.6), (-.9, 1.55, 3.3), (.8, 1.75, 2.75), (2.4, 1.95, 2.15), (3.8, 1.9, 1.75), (5, 1.55, 1.5), (5.8, .95, 1.15), (6.1, .4, .8)); side = lambda x, s: .18 * math.sin((x + 5.5) / 11.6 * pi) * s
    for s, a in ((-1, 4), (1, -9)):
        n = len(k.parts); R = []
        for x, w, h in L: R.append([(x, side(x, s) + w * math.copysign(abs(cos(t)) ** .75, cos(t)), .55 + (h - .55) * (max(0, sin(t)) ** .8 if sin(t) > 0 else 0)) for t in [2 * pi * i / 20 for i in range(20)]])
        k.loft(R, "ink"); out = [(x, side(x, s) + w + .12) for x, w, h in L[1:]][::-1] + [(-5.65, 0)] + [(x, side(x, s) - w - .12) for x, w, h in L[1:]] + [(6.3, side(6, s))]; out = out if sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(out, out[1:] + out[:1])) > 0 else out[::-1]; k.plate(out, .3, "black", .08, (0, 0, .28)); k.plate([(max(-5.6, x), y) for x, y in out if x < -2.4] if False else [(-2.6, -1.5), (-2.6, 1.5), (-4.4, 1.6), (-5.4, 1.1), (-5.55, 0), (-5.4, -1.1), (-4.4, -1.6)][::-1], .5, "black", .06, (0, 0, 0))
        rim = [(-3.2 + 1.5 * cos(t), side(-3, s) + .9 * sin(t), 3.62 - .16 * cos(t)) for t in [2 * pi * i / 20 for i in range(20)]]; k.tube(rim, .3, "ink", 8, closed=True); k.plate([(x * .96 - .12, y * .96) for x, y, z in rim], .06, "black", 0, (0, 0, 0)).turn(0, 6, 0).move(0, 0, 3.4)
        for i in range(4): x = -.7 + i * .62; z = 3.28 - .33 * i; k.tube([(x, side(x, s) - .75, z - .22), (x, side(x, s), z + .06), (x, side(x, s) + .75, z - .22)], .09, "ink", 6)
        put(k, n, 0, s * 2.7, 0, a)
# ---------------------------------------------------------------- corridors
@model("rooms_cart", budget=6500)
def cart(k):
    """room service: a cart with a white cloth, silver covers, coffee pot, a rose"""
    for a in (-1, 1):
        for b in (-1, 1): k.tube([(a * 9.6, b * 17, 3), (a * 9.6, b * 17, 30)], .6, "brass", 8); k.cyl((a * 9.6, b * 17 - .5, 1.6), 1.6, 1, "iron", 12, .2, (-90, 0, 0))
    k.box((0, 0, 9), (20, 35, .9), "walnut", .3); k.box((0, 0, 30), (21, 37, 1), "walnut", .3); cover(k, -11.4, 11.4, 37.6, 31.6, 11, "linen", 8, .4, 3, .4, .05)
    for y, r in ((-10, 5.6), (6, 4.6)): k.lathe([(r + 1, 0), (r + 1.2, .4), (r, .6), (r * .96, 2.2), (r * .7, r * .8), (r * .2, r * .98), (0, r)], "steel", 24, (1, y, 32.1)); k.ball((1, y, 32.9 + r), .8, "brass", 10, 6)
    k.lathe([(1.8, 0), (2.6, 2), (2.4, 5), (1.3, 7.4), (1.5, 8), (.3, 9), (0, 9.6)], "steel", 16, (-5, 14, 32.1)); k.tube([(-3, 14, 34.4), (0, 14, 37), (.8, 14, 39)], [.7, .5, .35], "steel", 8); k.ring((-8, 14, 36.6), 1.9, .3, "walnut", 12, 6, (90, 0, 0)); k.lathe([(1.1, 0), (.7, 1), (.9, 5), (1.1, 5.4)], "glass_sea", 12, (6, 14.6, 32.1)); k.tube([(6, 14.6, 33), (6.4, 14.4, 40)], .15, "hedge", 5); k.blossom((6.5, 14.4, 40.6), 1.5, "coral", (10, 12, 0))
    k.box((0, -6, 12), (12, 14, 5), "linen", 1.4, 3); k.box((0, 9, 11), (11, 11, 3), "linen", 1, 3, (0, 0, 10)); bottle(k, -5, -14, 9.5); bottle(k, 1, -14.6, 9.5); k.tube([(-10, -17, 31), (-12.6, -17, 34), (-12.6, 17, 34), (-10, 17, 31)], .6, "brass", 8)
@model("rooms_console", budget=4200)
def console(k):
    """half round table at the wall with a vase of flowers, 40 wide, 12 deep"""
    out = [(12 * sin(pi * i / 16), -20 * cos(pi * i / 16)) for i in range(17)]; k.plate(out, 1.4, "walnut", .4, (0, 0, 29)); k.plate([(a * .9, b * .92) for a, b in out], 3.6, "walnut", .1, (0, 0, 25.3)); k.plate([(a * .96, b * .96) for a, b in out], .6, "marble", .1, (0, 0, 30.45))
    for x, y in ((1.5, -16), (1.5, 16), (8.6, -6), (8.6, 6)): k.tube(curve([(x * .8, y, 25.4), (x + 1, y * 1.02, 17), (x * .8, y * .95, 5), (x + .8, y * .99, 0)], 8), [1.2, 1.3, 1.2, 1, .8, .7, .65, .7, .9], "walnut", 8)
    k.lathe([(2, 0), (2.2, .5), (1.5, 1.4), (3.4, 5), (3.9, 8), (2.6, 11.6), (1.9, 13), (2.6, 14.2), (2.3, 14.2), (1.5, 12.8)], "sea", 20, (5.4, 0, 31.1)); R = random.Random(6)
    for i in range(15): a = i * 2.4; r = 1 + 7.6 * (i / 15) ** .7; p = (5.4 + r * .55 * cos(a) + 1, r * sin(a), 56 - r * .9 + R.uniform(-1, 2)); k.tube([(5.4, 0, 44), (5.4 + (p[0] - 5.4) * .5, p[1] * .4, 50), p], .16, "hedge", 4); k.blossom(p, R.uniform(1.7, 2.5), ("coral", "white", "rose", "white")[i % 4], (-(p[1]) * 7, (p[0] - 6.4) * 9, i * 50))
    for i in range(10): a = i * 2.1 + .4; k.ball((5.4 + 3.4 * cos(a) + 1, 5.6 * sin(a), 49 + R.uniform(-2, 2)), 2.2, "hedge", 7, 4, (20 * cos(a), 40, math.degrees(a)), (1.3, .6, .25))
@model("rooms_plaque", budget=500)
def plaque(k): k.box((.4, 0, 0), (.8, 17, 9), "brass", .3, 2); k.box((.9, 0, 0), (.3, 14.6, 6.8), "ivory", .1); [k.ball((.9, s * 7.9, t * 3.9), .25, "brass_old", 6, 4) for s in (-1, 1) for t in (-1, 1)]
# ---------------------------------------------------------------- police post
@model("rooms_policedesk", budget=6500)
def policedesk(k):
    """two desks of the hotel pushed together, 150 long, 46 deep, back at x = 0 (wall with the window). Telephone, lamp with green shade, typewriter papers, stamps"""
    for s in (-1, 1):
        n = len(k.parts); k.box((23, 0, 28.9), (46, 73, 1.9), "walnut", .5); k.box((24, 0, 29.95), (34, 58, .25), "leather_sea"); [k.box((22, t * 27, 15.5), (41, 16, 25), "walnut", .35) for t in (-1, 1)]; k.box((22, 0, 1.6), (38, 66, 3.2), "walnut_dark", .2)
        for t in (-1, 1):
            for z in (8, 16, 24): k.box((42.9, t * 27, z), (.9, 13.6, 6.8), "walnut", .3); k.ball((43.9, t * 27, z), .7, "brass", 8, 5)
        put(k, n, 0, s * 37.5, 0)
    R = random.Random(5)
    for i in range(11): k.box((R.uniform(10, 38), R.uniform(-66, 66), 30.3 + .07 * i), (11, 8.5, .06), ("paper", "white", "linen")[i % 3], 0, 1, (0, 0, R.uniform(-40, 40)))
    for y, m in ((-56, "sea"), (-54.6, "wine"), (22, "ochre")): book(k, 9, y, 30.2 + (2 if y == -54.6 else 0), R.uniform(-9, 9), m, (9, 12, 2))
    k.lathe([(3.6, 0), (3.7, .35), (3.2, .8), (1.5, 1.15), (.8, 1.8), (.55, 12.6)], "brass", 20, (12, -24, 30)); A = [math.radians(a) for a in range(-14, 195, 16)]; k.loft([[(12.4 + a * cos(t), y, 41.4 + b * sin(t)) for t in A for a, b in ((2.9, 2.5),)] + [(12.4 + 2.5 * cos(t), y, 41.4 + 2.1 * sin(t)) for t in A[::-1]] for y in (-30, -18)], "felt"); k.cyl((12.4, -28.5, 42), .6, 9, "lit", 10, turn=(-90, 0, 0))
    k.box((14, 6, 32), (8, 9, 4), "black", 1.2, 2); k.tube([(14, -.6, 37), (14, 2, 38), (14, 10, 38), (14, 12.6, 37)], [1.3, .7, .7, 1.3], "black", 10); k.cyl((18.4, 6, 32.4), 2.3, .5, "ivory", 16, .1, (0, 65, 0)); k.tube(curve([(12, 10.6, 31), (8, 16, 30.6), (3, 12, 30.5), (0, 16, 24)], 12), .3, "black", 6)
    k.lathe([(1.6, 0), (1.7, 3.6), (1.4, 3.6), (1.3, 2.6)], "porcelain", 12, (34, -12, 30.1)); k.lathe([(2.6, 0), (3, 1), (2.4, 1), (2, .4)], "glass_amber", 14, (30, 50, 30.1)); [k.cyl((36, 30 + 3.4 * i, 30.1), .9, 1, "walnut", 8, .1) for i in range(3)]; [k.tube([(36, 30 + 3.4 * i, 31), (36, 30 + 3.4 * i, 34)], [.3, .6], "walnut", 6) for i in range(3)]
@model("rooms_files", budget=1800)
def files(k):
    """filing cabinets, 66 wide, 17 deep, 52 high, back at x = 0. One drawer stands open"""
    for i in (-1, 0, 1):
        k.box((8, i * 22, 26), (15.6, 21.6, 52), "iron_sea", .4, 1)
        for j in range(4):
            o = 7 if (i, j) == (0, 2) else 0; k.box((16.2 + o, i * 22, 7 + 12.5 * j), (.8, 19.6, 11.4), "iron_sea", .25, 1); k.box((16.9 + o, i * 22, 9.4 + 12.5 * j), (.3, 6, 2.4), "brass", .1); k.tube([(16.5 + o, i * 22 - 3, 5 + 12.5 * j), (18 + o, i * 22 - 3, 5 + 12.5 * j), (18 + o, i * 22 + 3, 5 + 12.5 * j), (16.5 + o, i * 22 + 3, 5 + 12.5 * j)], .3, "brass", 6)
            if o: k.box((12.4 + o, 0, 32 - .6), (7, 18.6, 9), "iron_sea"); [k.box((9.6 + o + 1.1 * q, 0, 36.6), (.5, 17, 4), "paper" if q % 2 else "ochre", 0, 1, (0, 5, 0)) for q in range(6)]
    k.box((8, -20, 55.5), (12, 15, 7), "paper", .2, 1, (0, 0, 6)); k.box((8, -20, 59.4), (12.6, 15.6, 1), "paper", .2, 1, (0, 0, 6)); z = 52; [book(k, 8, 20 + .5 * i, 52 + 1.7 * i, 7 * i - 8, m, (9, 12, 1.7)) for i, m in enumerate(("wine", "ink", "ochre"))]
@model("rooms_coats", budget=4200)
def coats(k):
    """coat stand with two police coats and caps"""
    k.lathe([(9, 0), (9, 1), (2, 2), (1.2, 4), (1.1, 60), (1.6, 62), (1, 66), (1.7, 68), (0, 70)], "walnut", 14)
    for a in range(0, 360, 60): c, s = cos(math.radians(a)), sin(math.radians(a)); k.tube([(1 * c, 1 * s, 60), (5 * c, 5 * s, 58.6), (8 * c, 8 * s, 62), (8 * c, 8 * s, 64.5)], .5, "walnut", 6)
    for a, m in ((0, "ink"), (180, "sea")):
        n = len(k.parts); k.loft([[(x + w * .45 * cos(t) * (1 + .1 * sin(4 * t)), w * sin(t) * (1 + .05 * sin(6 * t + z)), z) for t in [2 * pi * i / 20 for i in range(20)]] for z, w, x in ((16, 9, 7), (28, 8.6, 7), (42, 8, 7.2), (53, 8.4, 7.4), (57, 6, 7.4), (60, 2.6, 7.6), (62, 2, 7.6))], m); [k.tube([(7.4, s * 7.4, 55), (8, s * 9.6, 44), (8.6, s * 9.4, 30)], [2.2, 2.2, 1.9], m, 10) for s in (-1, 1)]; [k.ball((11.3, 1.2, 30 + 6 * i), .45, "brass", 6, 4) for i in range(4)]; put(k, n, a=a)
    for a in (60, 240): c, s = cos(math.radians(a)), sin(math.radians(a)); n = len(k.parts); k.lathe([(4, 0), (4.1, 2), (5.4, 3.6), (5.2, 4.4), (0, 4.8)], "ink", 18); k.lathe([(4.15, .2), (4.2, 1.6)], "ochre", 18); k.plate([(2, -3.6), (5.4, -2.6), (6.6, 0), (5.4, 2.6), (2, 3.6)], .3, "black", 0, (0, 0, .1)); k.ball((4.9, 0, 2.9), .6, "brass", 8, 5); [p.turn(z=a).move(8 * c, 8 * s, 64) for p in k.parts[n:]]
@model("rooms_evidence", budget=5200)
def evidence(k):
    """what the police took out of the casino in the night: a wheel, chips, bottles, a cash box, with paper tags. 70 x 20, back at x = 0, on a folding table 30 high"""
    k.box((10, 0, 29.3), (20, 70, 1.4), "planks_old", .2)
    for s in (-1, 1): k.tube([(2, s * 30, 0), (18, s * 30, 28.6)], .7, "walnut", 6); k.tube([(18, s * 28.6, 0), (2, s * 28.6, 28.6)], .7, "walnut", 6)
    n = len(k.parts); k.lathe([(6, 0), (12.6, 2), (13, 3), (12.4, 3.6), (10, 2.6), (4, 2.2), (1.4, 3.6), (.8, 5.6), (0, 6.4)], "walnut", 32); [k.box((8.6 * cos(a), 8.6 * sin(a), 3), (2.4, 1.3, .5), "coral" if i % 2 else "black", 0, 1, (0, 0, math.degrees(a))) for i in range(20) for a in [2 * pi * i / 20]]; [k.tube([(0, 0, 5), (4 * cos(a), 4 * sin(a), 5)], .3, "brass", 6) for a in (0, 1.57, 3.14, 4.71)]; [p.turn(y=62).move(4.6, -14, 42) for p in k.parts[n:]]
    R = random.Random(2); [k.cyl((13 + R.uniform(-3, 3), 4 + 3.2 * i, 30 + .42 * j), 1.45, .4, ("coral", "sea", "white", "ochre")[i], 12, .07) for i in range(4) for j in range(3 + 2 * i)]; k.box((9, 24, 33), (10, 14, 6), "iron_sea", .4); k.tube([(9, 21, 36), (9, 21, 38), (9, 27, 38), (9, 27, 36)], .3, "steel", 6); [bottle(k, 5 + 3 * (i % 2), 6 + 3.6 * i, 30, ("cellars_bottle", "glass_amber")[i % 2], 11) for i in range(3)]
    for y in (-26, 1, 15, 29): k.box((19.6, y, 31.6), (.1, 4.6, 3), "paper", 0, 1, (0, -20, 0))
# ---------------------------------------------------------------- the old guest floor
@model("rooms_fireplace", budget=9000, sharp=45)
def fireplace(k):
    """big old chimney piece of green and white stone, 92 wide, 62 high, 14 deep, back at x = 0, an opening 44 x 38 with embers"""
    k.box((8, 0, .9), (30, 100, 1.8), "marble_black", .4)
    for s in (-1, 1):
        k.box((5.5, s * 33, 25), (11, 20, 46.4), "marble", .5); k.box((11.3, s * 33, 24), (1, 13, 32), "marble_sea", .2); k.box((6.4, s * 33, 4.2), (13.4, 22.4, 5), "marble", .7); k.box((6.4, s * 33, 47), (13.4, 22.4, 3), "marble", .7)
        n = len(k.parts); k.fluted((12, s * 33, 7), 3.1, 37, "marble", 12); k.cyl((12, s * 33, 5.9), 4, 1.3, "brass", 20, .4); k.lathe([(2.7, 0), (3.2, .5), (3, 1.2), (4.2, 3.2), (4.2, 3.8)], "brass", 20, (12, s * 33, 42.6))
    k.box((5.5, 0, 44), (11, 46.2, 9.6), "marble", .4); k.box((11.2, 0, 44), (.8, 34, 6), "marble_sea", .2); k.box((7.4, 0, 53), (15, 92, 8.8), "marble", .8); k.box((8.6, 0, 59), (19, 99, 3), "marble", 1.1, 3); k.lathe([(0, 0), (4, .2), (4.6, 1), (3, 2), (0, 2.4)], "brass", 20, (14.6, 0, 53), (0, 90, 0))
    k.box((.5, 0, 20.5), (.9, 46, 37.4), "brick_dark"); [k.box((3.6, s * 22.6, 20.5), (6, .8, 37.4), "brick_dark") for s in (-1, 1)]
    for i in range(7): k.tube([(9, -14 + 4.6 * i, 3), (9, -14 + 4.6 * i, 10)], .5, "iron", 6)
    k.tube([(9, -16, 6), (9, 16, 6)], .5, "iron", 6); k.tube([(4, -12, 7), (6, 11, 8)], 2.2, "bark", 8); k.tube([(7, -10, 7), (3.6, 12, 7.4)], 2, "bark", 8); k.tube([(6, -7, 11), (5, 9, 10.6)], 1.8, "bark", 8); R = random.Random(7); [k.ball((R.uniform(2.6, 7.4), R.uniform(-13, 13), R.uniform(3.4, 5)), R.uniform(.9, 1.8), "lit_coral" if i % 3 else "iron", 6, 4) for i in range(22)]
@model("rooms_billiard", budget=7000)
def billiard(k):
    """billiard table of the gray block: 120 x 60, 32 high, long side = y. Balls, two cues, a triangle"""
    k.box((0, 0, 27), (46, 106, 5), "felt", .2); k.box((0, 0, 21.5), (54, 114, 6), "walnut", .8)
    for s in (-1, 1): k.box((s * 26.4, 0, 28.3), (7, 119.6, 4.4), "rosewood", 1, 3); k.box((0, s * 56.4, 28.3), (46, 7, 4.4), "rosewood", 1, 3); k.box((s * 22.4, 0, 29.3), (1.6, 102, 1.8), "felt", .6); k.box((0, s * 52.4, 29.3), (43, 1.6, 1.8), "felt", .6)
    for a in (-1, 1):
        for b in (-1, 0, 1): k.lathe([(3.4, 0), (3.6, 1), (2, 2), (1.7, 3), (4.4, 9), (4.6, 12), (2.6, 15), (3.8, 17), (3.8, 20)], "walnut", 14, (a * 21, b * 49, 0)); k.ring((a * 22.6, b * 52.4 if b else 0, 30.55), 2.5, .5, "brass", 14, 6); k.cyl((a * 22.6, b * 52.4 if b else 0, 30.4), 2.3, .25, "black", 14)
    C = ("coral", "ochre", "sea", "white", "wine", "black", "seamid", "rose"); R = random.Random(12)
    for i in range(9): k.ball((R.uniform(-17, 17), -44 + 10 * i + R.uniform(-3, 3), 30.5), 1.05, C[i % 8], 12, 8)
    k.tube([(-12, 30, 32.4), (18, -28, 31)], [.55, .3], "oak", 8); n = len(k.parts); k.tube([(-6, -5, 30.1), (6, -5, 30.1), (0, 6, 30.1)], .6, "walnut", 6, True); put(k, n, 4, 40, 0, 20)
@model("rooms_billiardlamp", budget=2600)
def billiardlamp(k):
    """three green shades on a brass bar, 84 deep below the ceiling, long side = y"""
    for s in (-1, 1): k.tube([(0, s * 24, 0), (0, s * 24, -66)], .5, "brass", 8); k.cyl((0, s * 24, -1.4), 3, 1.4, "brass", 16, .4)
    k.tube([(0, -40, -66), (0, 40, -66)], .9, "brass", 10); [k.ball((0, s * 41, -66), 1.6, "brass", 10, 6) for s in (-1, 1)]
    for y in (-32, 0, 32): k.cyl((0, y, -71), 1.3, 5, "brass", 12); k.lathe([(11.6, -80), (11.8, -79.4), (9.6, -75), (4, -71.6), (1.2, -71), (1.2, -71.4), (3.8, -72.2), (9.2, -75.6)], "felt", 24, (0, y, 0)); k.ball((0, y, -76.6), 2.4, "lit", 12, 8)
@model("rooms_chandelier", budget=6000)
def chandelier(k):
    """old brass chandelier with eight glass tulips, one is missing. Origin = ceiling, 62 deep"""
    k.lathe([(1.4, -4), (6, -1.6), (7, 0)], "brass_old", 20); k.tube([(0, 0, -3), (0, 0, -32)], .6, "brass_old", 8); [k.ball((0, 0, -8 - 6 * i), 1.1, "brass_old", 8, 5) for i in range(4)]; k.lathe([(0, -62), (1.4, -60.6), (1, -58), (3.6, -54), (4.4, -50), (2, -46), (1.4, -42), (2.8, -38), (1.2, -33), (.8, -31)], "brass_old", 20)
    for i in range(8):
        a = pi / 4 * i; c, s = cos(a), sin(a); k.tube([tuple((r * c, r * s, z)) for r, _, z in curve([(3, 0, -50), (10, 0, -57), (19, 0, -54), (24, 0, -47), (24, 0, -44)], 9)], .6, "brass_old", 7); k.cyl((24 * c, 24 * s, -44), 2.4, .8, "brass_old", 12, .2); k.tube([tuple((r * c, r * s, z)) for r, _, z in curve([(2, 0, -38), (7, 0, -34), (10, 0, -38), (8, 0, -41)], 7)], .35, "brass_old", 6)
        if i != 3: k.lathe([(1.4, 0), (3.4, 2.4), (3.8, 5), (5, 8), (4.6, 8), (3.3, 5)], "lit_soft", 12, (24 * c, 24 * s, -43.1))
@model("rooms_canopy", budget=9000)
def canopy(k):
    """the bed of the emperor: four turned posts, a sky of faded coral velvet. 120 long, 90 wide, 110 high, head at x = 0"""
    for x in (4, 116):
        for y in (-42, 42): k.lathe([(3, 0), (3.2, 3), (2, 5), (3.4, 9), (3.4, 20), (2.2, 24), (1.8, 27), (2.6, 40), (1.8, 56), (1.4, 60), (2, 62), (1.5, 100), (2.4, 103), (2.4, 106)], "walnut_dark", 14, (x, y, 0)); k.ball((x, y, 114.4), 2.4, "gilded", 12, 8)
    for y in (-42, 42): k.box((60, y, 108), (118, 4, 5), "walnut_dark", .8); k.box((60, y, 12), (110, 2.4, 9), "walnut_dark", .5)
    for x in (4, 116): k.box((x, 0, 108), (4, 80, 5), "walnut_dark", .8)
    out = [(-40, 0)] + [(-40, 30)] + [(-40 + 80 * i / 12, 34 + 16 * sin(pi * i / 12) ** .8) for i in range(1, 12)] + [(40, 30), (40, 0)]; k.plate(out[::-1], 2.4, "walnut_dark", .5, (2.6, 0, 10), (90, 0, 90)); k.box((5.3, 0, 32), (.8, 66, 14), "velvet_coral", .6, 2); k.box((116, 0, 17), (2.6, 80, 18), "walnut_dark", .6)
    for y in (-41.8, 41.8):
        drape(k, 6, 22, 4, 105, "velvet_coral", 3, 1.8, (48, .6), -1, 0, seed=int(y) + 50); [p.turn(z=-90).move(0, y, 0) for p in k.parts[-1:]]; k.parts[-1].m = k.parts[-1].m; R = []
    for y in (-43.6, 43.6): k.loft([[(x, y - .25, 106), (x, y + .25, 106), (x, y + .25, 98 - 2.6 * abs(sin(pi * x / 14))), (x, y - .25, 98 - 2.6 * abs(sin(pi * x / 14)))] for x in [6 + 108 * i / 48 for i in range(49)]], "velvet_coral")
    k.loft([[(118.3 - .25, y, 106), (118.3 + .25, y, 106), (118.3 + .25, y, 98 - 2.6 * abs(sin(pi * y / 14))), (118.3 - .25, y, 98 - 2.6 * abs(sin(pi * y / 14)))] for y in [-40 + 80 * i / 40 for i in range(41)]], "velvet_coral")
    k.box((60, 0, 109.6), (110, 82, .6), "damask_coral"); k.box((61, 0, 14), (108, 80, 9), "white", 2, 3); cover(k, 40, 113, 82, 20, 10, "damask_coral", 14, seed=3); cover(k, 32, 42, 82.8, 21, 9, "linen", 3, seed=8); [k.pillow((20, y, 22.5), (22, 36, 9), "linen", (0, -12, a)) for y, a in ((-19, 5), (19, -3))]; k.pillow((33, 2, 25), (12, 20, 8), "velvet_coral", (0, -30, 6))
def ghost(k, P, mat="linen", n=28, seed=1):
    """a dust sheet over something: rings of (half depth, half width, height, offset x), from the floor up. Folds fall out of the lower edge"""
    R = random.Random(seed); ph = R.uniform(0, 6); s = lambda v, e: math.copysign(abs(v) ** e, v); rings = []
    for i, (a, b, z, dx) in enumerate(P): w = .09 * (1 - i / (len(P) - 1)) ** 1.5; rings.append([(dx + a * s(cos(t), .6) * (1 + w * sin(7 * t + ph)), b * s(sin(t), .6) * (1 + w * sin(9 * t + ph)), max(0, z + (.9 * sin(3 * t + ph) if 0 < i < len(P) - 2 else 0))) for t in [2 * pi * j / n for j in range(n)]])
    k.loft(rings + [[(P[-1][3], 0, P[-1][2] + .3)]], mat)
@model("rooms_ghostchair", budget=900, sharp=150)
def ghostchair(k): ghost(k, [(17, 17, 0, 0), (16, 16.4, 9, 0), (15.4, 16, 18, 0), (14.6, 15.4, 24, -.4), (9, 14.4, 27, -5), (6, 13.6, 36, -8), (4.6, 11.6, 41, -8.6), (2, 7, 42.6, -8.8)], seed=2)
@model("rooms_ghosttable", budget=900, sharp=150)
def ghosttable(k): ghost(k, [(18, 32, 0, 0), (16.6, 30, 12, 0), (16, 29, 26, 0), (15.4, 28.4, 30, 0), (14, 27, 31, 0), (5, 9, 32, 0), (4, 6, 41, 0), (2, 3, 46, 0)], seed=5)
@model("rooms_ghosttall", budget=900, sharp=150)
def ghosttall(k): ghost(k, [(15, 30, 0, 0), (13.6, 28.6, 20, 0), (13, 27.6, 50, 0), (12.6, 27, 74, 0), (12, 26.4, 79, 0), (8, 20, 80.6, 0)], seed=9)
@model("rooms_linenshelf", budget=6000)
def linenshelf(k):
    """shelf of the linen room, 92 wide, 18 deep, 84 high, full of folded sheets and towels, back at x = 0"""
    for y in (-45, 0, 45): k.box((9, y, 42), (17.6, 1.6, 84), "planks_white", .2, 1)
    for z in (4, 23, 42, 61, 82): k.box((9, 0, z), (17.4, 91, 1.4), "planks_white", .2, 1)
    R = random.Random(13); C = ("linen", "white", "linen", "sealight", "linen", "rose")
    for z in (4.7, 23.7, 42.7, 61.7):
        for s in (-1, 1):
            for i in range(3):
                h = 0
                for j in range(R.randint(2, 6)): t = R.uniform(1.7, 2.5); k.box((9.4 + R.uniform(-.6, .6), s * (8 + 14.2 * i), z + .05 + h + t / 2), (14, 12.4, t - .08), R.choice(C), .6, 1, (0, 0, R.uniform(-2, 2))); h += t
@model("rooms_basket", budget=1800)
def basket(k):
    """laundry basket on wheels, full of sheets"""
    k.loft([[(a * (9 + .22 * z) , b * (13 + .22 * z), z) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for z in (4, 24)] + [[(a * 13.2, b * 17.2, 24) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]], "canvas"); k.tube([(-14, -18, 24), (14, -18, 24), (14, 18, 24), (-14, 18, 24)], .9, "walnut", 8, True); [k.cyl((a * 8, b * 12 - .5, 1.7), 1.7, 1, "iron", 10, .2, (-90, 0, 0)) for a in (-1, 1) for b in (-1, 1)]
    for i, (x, y, z, a, m) in enumerate(((-3, -6, 25, 20, "linen"), (4, 6, 25.5, -30, "white"), (0, 1, 29, 60, "linen"), (5, -8, 26, 5, "sealight"))): k.pillow((x, y, z), (20, 22, 9), m, (8 * i - 10, 6, a), 16, 6, .6)
@model("rooms_frame", budget=700)
def frame(k):
    """gold picture frame 36 x 28 (inside 30 x 22), x = 0 is the wall, origin = its middle"""
    C = [(x, [(y * (15 + w), z * (11 + w)) for y, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))]) for x, w in ((0, 0), (0, 3.6), (1.1, 3.6), (1.5, 3.2), (2.3, 3), (2.5, 2.5), (2.2, 1.9), (1.3, 1.5), (1.15, .9), (1.5, .7), (1.5, .3), (1.1, 0))]; k.loft([[(x, y, z) for y, z in q] for x, q in C], "gilded", closed=True)        # a carved moulding with real mitres
