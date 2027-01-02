"""Own models of the baths: teak, white iron, brass, striped cushions. Runs inside Blender (models_build.py). +x = front, origin = foot, wall or ceiling"""
from math import cos, pi, radians, sin
from kit import *
def fold(k, x, y, z, a=0, mat="linen", band="seamid", w=13, l=9, n=1):
    """a pile of n folded towels, z = where it lies. Every one has its bands at the front"""
    for i in range(n): m = len(k.parts); q = k.R.uniform(-3, 3); k.box((0, 0, 1.15), (l, w, 2.2), mat, .8, 2); k.box((l / 2 - 1.6, 0, 1.15), (.8, w + .12, 2.32), band, .2, 1); [p.turn(z=a + q).move(x, y, z + 2.1 * i) for p in k.parts[m:]]
def lounger(k, lift, cushion, towel):
    """100 x 40, seat 13 high = the gray block. The feet of the guest at +x, the back can be lifted"""
    for s in (-1, 1):
        k.box((0, s * 18.2, 10.6), (99, 2.4, 3.6), "oak", .5); [k.box((x, s * 18.2, 5), (2.6, 2.6, 10), "oak", .4) for x in (-36, 44)]
    for x in (-44, 44): k.box((x, 0, 10.4), (2.2, 35, 2.6), "oak", .3)
    k.tube([(-36, -18, 4.2), (-36, 18, 4.2)], .7, "brass", 8); k.box((44, 0, 4.4), (1.6, 35, 1.8), "oak", .3)
    def top(x0, x1):        # slats and cushion between two places
        n = round((x1 - x0) / 5.2); w = (x1 - x0) / n; [k.box((x0 + w * (i + .5), 0, 12.9), (w - 1, 34.6, 1.2), "oak", .2, 1) for i in range(n)]; k.box(((x0 + x1) / 2, 0, 15.1), (x1 - x0 - .8, 33.4, 3.4), cushion, 1.3, 3)
    top(-11, 48); m = len(k.parts); top(-49, -11.2); k.pillow((-40, 0, 18.2), (12, 27, 5), "velvet_coral" if towel != 1 else "linen", n=16, rows=6); [p.move(11.2, 0, -12.3).turn(y=lift).move(-11.2, 0, 12.3) for p in k.parts[m:]]
    if lift > 5: h = 24 * sin(radians(lift)); [k.tube([(-11.2 - 24 * cos(radians(lift)), s * 15.4, 12.1 + h), (-29 - lift * .1, s * 15.4, 11.2)], .55, "brass", 8) for s in (-1, 1)]
    if towel == 1: fold(k, 38, 3, 16.6, 8, n=2)
    if towel == 2:        # thrown over the foot end: it hangs down at one side
        R = [[(x, y, z + .25 * sin(x * .9 + y * .2)) for x in [12 + 20 * i / 9 for i in range(10)]] for y, z in ((10, 17.5), (-4, 17.6), (-14, 17.6), (-17.8, 16.8), (-19.9, 14), (-20.3, 9), (-20.6, 3.4))]; n = len(R); k.loft([[*r, *[(x, y + (.4 if i > 3 else 0), z - (.5 if i < 4 else 0)) for x, y, z in r[::-1]]] for i, r in enumerate(R)], "stripe_awning")
    k.hull_box((0, 0, 7), (99, 38.8, 14))
for n, a, c, t in (("a", 42, "stripe_sea", 0), ("b", 42, "stripe_sea", 1), ("c", 0, "stripe_sea", 2), ("d", 28, "stripe_sea", 2)): model(f"baths_lounger_{n}", budget=2600)(lambda k, a=a, c=c, t=t: lounger(k, a, c, t))
@model("baths_guard", budget=6000)
def guard(k):
    """the high chair of the life guard, fills the block 60 x 60 x 90, looks to +x. Parasol above the heads"""
    W = "white"; P = lambda x, y, z: (x * (1 - z / 90 * .28), y * (1 - z / 90 * .28), z)
    for s in (-1, 1):
        for x in (-27, 27): a, b = P(x, s * 27, 0), P(x, s * 27, 84 if x < 0 else 62); k.loft([[(c[0] + u * 1.7, c[1] + v * 1.7, c[2]) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for c in (a, b)], W)
        for z in (14, 52): a, b = P(-27, s * 27, z), P(27, s * 27, z); k.box(((a[0] + b[0]) / 2, a[1], z), (b[0] - a[0], 2, 3.4), W, .4)
        a, b = P(-27, s * 27, 15), P(27, s * 27, 51); k.tube([a, b], 1, W, 8); k.box((2, s * 20.9, 69), (42, 4, 2), "oak", .6); k.box((20, s * 20.9, 61), (2.6, 2.6, 15), W, .3)
    for i, z in enumerate((12, 23, 34, 45)): w = P(0, 27, z)[1] * 2; k.box((P(27, 0, z)[0], 0, z), (3, w, 2.4), "oak", .5)
    for z in (14, 52): a = P(-27, 27, z); k.box((a[0], 0, z), (2, a[1] * 2, 3.4), W, .4)
    [k.box((-16.5 + 7.6 * i, 0, 54.6), (6.6, 41, 1.8), "oak", .4) for i in range(6)]; [k.box((-20.6 + .2 * i, 0, 60.5 + 7.4 * i), (1.6, 40, 5.8), "oak", .4) for i in range(4)]; k.box((1, 0, 57.2), (36, 36, 3.6), "stripe_sea", 1.3, 3); k.box((26, 0, 32.6), (12, 36, 1.6), "oak", .4)
    k.tube([(-24.6, 0, 13), (-24.6, 0, 149)], .9, "brass", 10); n = 16; rim = lambda r, z: [(-24.6 + r * cos(2 * pi * i / n), r * sin(2 * pi * i / n), z - (1.6 if i % 2 else 0) * r / 42) for i in range(n)]; k.loft([rim(42, 128), rim(28, 137.6), rim(12, 144), rim(1.2, 146.6), rim(1.1, 145.6), rim(12, 142.8), rim(28, 136.4), rim(41.6, 126.8)], "coral", closed=True); k.ball((-24.6, 0, 149.6), 1.7, "brass", 12, 8)
    for i in range(8): a = pi / 4 * i; k.tube([(-24.6 + .7 * cos(a), .7 * sin(a), 121), (-24.6 + 20 * cos(a), 20 * sin(a), 139.6)], .3, "brass", 5)
    k.lathe([(1.5, 119), (1.5, 122)], "brass", 12, (-24.6, 0, 0))
    k.ring((-1, 25.6, 33), 9, 2.5, "white", 28, 10, (90, 0, 0)); [k.box((-1 + 9 * cos(a), 25.6, 33 + 9 * sin(a)), (5.6, 5.5, 4.2), "coral", 1.6, 2, (0, -math.degrees(a) + 90, 0)) for a in [pi / 4 + pi / 2 * i for i in range(4)]]; k.tube([(-1, 20, 43), (-1, 27, 42.2)], .5, "brass", 6)
    k.hull_box((0, 0, 45), (58, 58, 90))
@model("baths_radiator", budget=3600)
def radiator(k):
    """cast iron, 130 long, back at x = 0, marble shelf on top"""
    for i in range(30): k.box((6, (i - 14.5) * 4.1, 19), (6.6, 2.9, 27), "iron_white", 1.1, 1)
    for z in (8, 30): k.tube([(6, -60, z), (6, 60, z)], 1.1, "iron_white", 8)
    for y in (-52, 0, 52): k.box((6, y, 3), (5, 2.2, 6), "iron_white", .5); k.box((5, y, 35.4), (10, 1.6, 2.6), "brass", .3)
    k.box((6.2, 0, 37.6), (12.6, 134, 2), "marble", .6); k.tube([(6, 59, 8), (6, 63.5, 8), (6, 64.5, 7), (6, 64.5, 0)], .8, "brass", 8); k.cyl((6, 62.6, 8), 1.5, 2.6, "brass", 10, .3); k.hull_box((6.5, 0, 19.3), (13, 134, 38.6))
@model("baths_globe", budget=1500)
def globe(k):
    """opal globe on a stepped brass plate, x = 0 is the wall, origin = middle of the plate"""
    k.box((.5, 0, 0), (1, 7, 26), "brass", .3, 1); k.box((1.3, 0, 0), (1, 4.4, 20), "brass", .3, 1); k.tube(curve([(1.4, 0, -7), (7, 0, -8.6), (12, 0, -6), (12.6, 0, -2.4)], 10), .7, "brass", 8); k.lathe([(1, -3), (3.6, -1.8), (4.4, .2), (4.1, .8), (1, .2)], "brass", 16, (12.6, 0, 0)); k.ball((12.6, 0, 7.4), 8, "lit_soft", 20, 12); k.ball((12.6, 0, 15.6), 1, "brass", 8, 6)
@model("baths_pendant", budget=1500)
def pendant(k):
    """big opal globe, origin = the end of its rod, 36 deep"""
    k.lathe([(5.4, -7.6), (5.8, -6.4), (3.4, -4), (1.4, -2.6), (1.2, .6)], "brass", 20); k.ball((0, 0, -21), 15, "lit_soft", 24, 14); k.ring((0, 0, -21), 15.2, .6, "brass", 32, 6); k.lathe([(0, -38.6), (1.4, -37.6), (1, -36.4), (2.6, -35.6), (2.6, -35)], "brass", 12)
@model("baths_shower", budget=3600)
def shower(k):
    """brass shower on the wall: two taps, riser, a rose as big as a plate. Origin = floor at the wall"""
    R = curve([(4, 0, 40), (4, 0, 92), (5, 0, 99), (11, 0, 103), (18, 0, 102), (21.4, 0, 98), (22, 0, 94)], 24); k.tube(R, .85, "brass", 10); k.lathe([(8.4, 89), (8.6, 90), (7, 91.6), (2, 93), (1.2, 95)], "brass", 24, (22, 0, 0))
    for z in (52, 86): k.tube([(.6, 0, z), (4, 0, z)], .6, "brass", 8); k.lathe([(2, 0), (2, .5), (.8, 1)], "brass", 14, (0, 0, z), (0, 90, 0))
    k.box((4, 0, 42), (2.6, 17, 2.6), "brass", .8)
    for s in (-1, 1): k.tube([(.6, s * 7, 42), (4, s * 7, 42)], .9, "brass", 8); k.lathe([(2.4, 0), (2.4, .6), (1, 1)], "brass", 14, (0, s * 7, 42), (0, 90, 0)); k.cyl((5, s * 7, 42), .8, 2, "brass", 8, turn=(0, 90, 0)); [k.box((7, s * 7, 42), (1, 5.4, 1), "porcelain", .4, 2, (a, 0, 0)) for a in (20, 110)]
    k.box((2.4, 15, 48), (4.8, 9, .8), "porcelain", .3); k.box((2.6, 15, 49.2), (2.6, 4, 1.7), "sealight", .7)
@model("baths_bench", budget=1400)
def bench(k):
    """marble feet, teak slats, 110 x 18 x 18"""
    for y in (-42, 42): k.box((0, y, 8), (14, 6, 12.8), "marble", .8); k.box((0, y, 1.2), (17, 9, 2.4), "marble", .6)
    [k.box((-7.2 + 3.6 * i, 0, 16), (3, 110, 2.2), "oak", .5) for i in range(5)]; [k.box((0, y, 14.5), (15, 3, 1.2), "brass", .2) for y in (-42, 42)]; k.hull_box((0, 0, 8.6), (17.6, 110, 17.2))
@model("baths_lockers", budget=5600)
def lockers(k):
    """four lockers for the clothes of the guests, 128 wide, 20 deep, 84 high, back at x = 0. The third stands open"""
    M = "iron_sea"; k.box((10, 0, 2), (18, 126, 4), "walnut", .3); k.box((10.4, 0, 82.6), (21.4, 130, 3), "walnut", .8); k.box((.7, 0, 42.6), (1.2, 125.4, 77.2), "walnut", .1); [k.box((10.2, y, 42.6), (19, 2, 77.6), "walnut", .2) for y in (-62.4, -31.5, 0, 31.5, 62.4)]
    def door(n):
        """leaf 29.3 x 76 hinged at y = 0"""
        for y in (1.7, 27.6): k.box((0, y, 38), (1.5, 3.2, 76), M, .2, 1)
        for z in (1.8, 30, 74.2): k.box((0, 14.65, z), (1.4, 23, 3.6), M, .2, 1)
        [k.box((0, 14.65, 34 + 2.9 * i), (.5, 23, 3), M, 0, turn=(0, 32, 0)) for i in range(13)]; k.box((-.1, 14.65, 16), (.6, 23, 25), M); k.box((.75, 14.65, 74.2), (.5, 7, 2.6), "brass", .15); k.ball((1.6, 26.8, 40), 1, "brass", 10, 6)
    for i, a in ((0, 0), (1, 0), (2, 68), (3, 0)): m = len(k.parts); door(i); [p.turn(z=-a).move(19 if not a else 19.6, -63 + 31.5 * i + 1.1, 4.4) for p in k.parts[m:]]
    k.box((9.6, 15.75, 62), (17.4, 29.4, 1), "oak", .1); fold(k, 9, 13, 62.5, n=3, w=15); fold(k, 9.5, 15.75, 4.2, n=4, mat="sealight", band="linen", w=15); k.tube([(9, .9, 56), (9, 30.6, 56)], .5, "brass", 6)
    k.hull_box((10, 0, 42), (20, 128, 84))
@model("baths_towels", budget=6000)
def towels(k):
    """open white shelf full of folded towels, 84 wide, 18 deep, 66 high, back at x = 0"""
    for y in (-41, 41): k.box((9, y, 33), (18, 2, 66), "white", .4)
    for z in (5, 24, 43, 64.6): k.box((9, 0, z), (17.6, 80.4, 1.6), "white", .3)
    k.box((.5, 0, 34), (1, 80.4, 60), "sealight"); [[fold(k, 9.6, -30 + 20 * i, z + .8, n=k.R.choice((3, 4, 5, 2)), mat=k.R.choice(("linen", "linen", "sealight")), w=15) for i in range(4) if (i, z) != (2, 24)] for z in (5, 24, 43)]
    for i in range(5): k.cyl((3, -30 + 6.4 * i, 68.6), 3.1, 13, ("linen", "sealight")[i % 2], 14, .5, (0, 90, 0))
    k.hull_box((9, 0, 33), (18, 84, 66))
def robe(k, y, mat):
    """a bathrobe on its hook: folds that get wider to the foot"""
    R = []
    for z, w, d in ((-1, 2, 1.6), (-4, 7.6, 2.6), (-9, 9.4, 3.2), (-20, 8.6, 3.4), (-34, 9.8, 4), (-46, 10.8, 4.4)): R.append([(.5 + (d + .8 * sin(i * 1.9) * (-z / 46)) * sin(pi * i / 15), y - w * cos(pi * i / 15), z) for i in range(16)])
    k.loft(R[::-1], mat); k.box((3.6, y, -20), (1.6, 15, 1.8), "seamid", .5); k.tube([(4.2, y + 2, -20), (4.9, y + 2.6, -27), (5, y + 2.4, -34)], .6, "seamid", 6); k.tube([(4.2, y + 1, -20), (4.9, y + .4, -25), (5, y, -30)], .6, "seamid", 6)
@model("baths_hooks", budget=3000)
def hooks(k):
    """brass rail with hooks, two robes and a towel. x = 0 is the wall, z = 0 the hooks"""
    k.box((.6, 0, 1), (1.2, 62, 4), "walnut", .3); [(k.tube([(1, y, 2), (3.4, y, 1.4), (4, y, .2), (3.6, y, -1.2), (2.4, y, -1.2)], .4, "brass", 6), k.ball((1.3, y, 2), .9, "brass", 8, 6)) for y in (-24, -8, 8, 24)]; robe(k, -24, "linen"); robe(k, 8, "sealight")
@model("baths_tub", budget=1600)
def tub(k):
    """fluted marble tub with a brass ring, earth 22 high"""
    N = 32; ring = lambda r, z, q=0: [((r - q * (i % 2)) * cos(2 * pi * i / N), (r - q * (i % 2)) * sin(2 * pi * i / N), z) for i in range(N)]; k.lathe([(12, 0), (12.6, .8), (12.6, 3), (11.4, 4)], "marble", 32); k.loft([ring(11.6, 3.6, .7), ring(14.6, 9, .9), ring(16.4, 17, 1), ring(16.8, 21, .8)], "marble"); k.lathe([(16.6, 20.6), (18, 21.4), (18.2, 24.4), (17.4, 25), (15.6, 24.6), (15.4, 21.8), (0, 22)], "marble", 32); k.ring((0, 0, 20.8), 16.9, .6, "brass", 32, 6); k.cyl((0, 0, 21), 15.5, 1.5, "earth", 24, .3); k.hull_cyl((0, 0, 0), 17, 24)
@model("baths_ladder", budget=1800)
def ladder(k):
    """pool ladder, origin = the edge of the pool, +x = over the water"""
    for s in (-1, 1): k.tube(curve([(-13, s * 11, 0), (-13, s * 11, 18), (-9, s * 11, 27), (-1, s * 11, 30), (5, s * 11, 26), (7, s * 11, 14), (7, s * 11, -20), (7, s * 11, -62)], 26), .95, "brass", 10); k.lathe([(2.6, 0), (2.6, .6), (1.2, 1.4)], "brass", 14, (-13, s * 11, .9)); k.tube([(7, s * 11, -56), (.6, s * 11, -56)], .8, "brass", 8); k.lathe([(2.2, 0), (2.2, .6), (1, 1)], "brass", 12, (0, s * 11, -56), (0, 90, 0)); k.ball((7, s * 11, -62), .95, "brass", 10, 6)
    for z in (-10, -26, -42, -56): k.box((7, 0, z), (4.4, 21, 1.4), "oak", .4)
@model("baths_clock", budget=4200)
def clock(k):
    """wall clock, 92 across, x = 0 is the wall. It stopped at ten to three, when the police came"""
    k.lathe([(46, 0), (46, 3), (43.5, 5), (41, 4.4), (40.6, 2.4)], "brass", 56, turn=(0, 90, 0)); k.cyl((.2, 0, 0), 41, 2.6, "porcelain", 56, turn=(0, 90, 0))
    for i in range(60):
        if i % 5: k.box((3, 0, 37.4), (.5, .7, 3), "sea", turn=(0, 0, 0)).turn(x=6 * i)
    for i in range(12): k.box((3.1, 0, 32.6 if i % 3 else 30), (.8, 2.4 if i % 3 else 4, 12 if i % 3 else 17), "sea", .2, 1).turn(x=30 * i)
    for a, l, w in ((-85, 20, 3), (60, 32, 2)): k.loft([[(3.9 + e, y, z) for y, z in ((-w / 2, -6), (w / 2, -6), (w * .9, l * .6), (0, l), (-w * .9, l * .6))] for e in (0, .7)], "brass_old").turn(x=a).move((a > 0) * .9)
    k.cyl((3.4, 0, 0), 2.6, 2.6, "brass", 16, .3, (0, 90, 0))
@model("baths_bracket", budget=1700)
def bracket(k):
    """iron bracket under the balcony, origin = the wall under the floor of the balcony, 74 out, 52 down"""
    k.box((1, 0, -28), (2, 7, 52), "iron_white", .4, 1); k.box((37.2, 0, -1.5), (73.6, 6, 3), "iron_white", .4, 1); k.tube([(1.5, 0, -49)] + [(1.5 + 68 * (1 - cos(radians(a))), 0, -49 + 46.4 * sin(radians(a))) for a in range(10, 91, 8)], 1.7, "iron_white", 8)
    k.ring((14, 0, -14.6), 11.4, 1, "iron_white", 24, 6, (90, 0, 0)); k.ring((33.4, 0, -10), 7.4, .9, "iron_white", 20, 6, (90, 0, 0)); k.ring((47.4, 0, -7.4), 4.9, .8, "iron_white", 16, 6, (90, 0, 0)); k.ball((1.5, 0, -55), 2.6, "iron_white", 12, 8); k.ball((14, 0, -14.6), 3, "brass", 12, 6, size=(1, .5, 1)); [k.tube([(14 + 11 * cos(a), 0, -14.6 + 11 * sin(a)), (14, 0, -14.6)], .5, "iron_white", 6) for a in [pi / 3 * i for i in range(6)]]
