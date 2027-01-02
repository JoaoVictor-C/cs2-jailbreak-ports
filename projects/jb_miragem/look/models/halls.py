"""Own models of the four halls. +x is the front. Engine and coaches: zero point = top of the rails in the middle"""
import math, random
from kit import *
_box = Kit.box; Kit.box = lambda k, at, size, mat, bevel=0, seg=1, turn=(0, 0, 0): _box(k, at, size, mat, bevel, seg, turn)        # one facet per edge is enough for big things
def wheel(k, x, y, r, spokes=10, mat="iron_coral", rim="steel", side=1, pin=None):
    """a wheel that stands on z = 0, its outer side looks to side * y"""
    q = lambda p: p.turn(x=-90 * side).move(x, y, r)
    q(k.lathe([(r * .84, 0), (r * .98, 0), (r, .8), (r, 4.4), (r * .84, 4.4), (r * .84, 0)], rim, 28)) if False else q(k.ring((0, 0, 2.4), r * .91, r * .09, rim, 20, 6, flat=2.6 / (r * .09)))
    q(k.cyl((0, 0, .3), r * .2, 6, mat, 10, .6)); [k.tube([(x + r * .15 * math.cos(a), y + side * 2.6, r + r * .15 * math.sin(a)), (x + r * .88 * math.cos(a), y + side * 2.4, r + r * .88 * math.sin(a))], [r * .05 + .4, r * .035 + .3], mat, 4) for a in [2 * math.pi * (i + .5) / spokes for i in range(spokes)]]
@model("halls_engine", budget=22000, sharp=40)
def engine(k):
    """4-6-0 in sea green with brass bands, engine 300 long and its tender. x from -262 to 168"""
    body, trim = "iron_sea", "brass"; Z = 86; X = lambda p, x=0, z=Z: p.turn(y=90).move(x, 0, z)
    X(k.lathe([(27, 0), (27, 158)], body, 32), -48); X(k.lathe([(28.4, 0), (28.4, 2)], trim, 32), -49); [X(k.lathe([(27.9, 0), (27.9, 2.4)], trim, 32), x) for x in (-10, 28, 66, 104)]; X(k.lathe([(28.6, 0), (28.6, 34), (26, 36)], "iron", 32), 110)        # boiler, bands, smoke box
    X(k.lathe([(21, 0), (21, 1.5), (17, 5), (8, 7.4), (2, 8)], "iron", 28), 145.6); X(k.ring((0, 0, 0), 22, 1.3, trim, 32, 8), 146.6); X(k.cyl((0, 0, 0), 2.2, 4, trim, 12, .4), 153); [k.tube([(155.5, 0, Z), (155.5, 9 * math.cos(a), Z + 9 * math.sin(a))], .8, trim, 6) for a in (.6, 3.4)]
    k.lathe([(17, -3), (14, 1), (11, 5), (10.4, 24), (12.4, 30), (14.6, 33), (14.6, 36), (11, 37), (10.5, 30)], "iron", 24, (128, 0, Z + 26)); k.ring((128, 0, Z + 61), 14, 1.6, trim, 24, 8)        # chimney
    for x, r, h in ((84, 12, 20), (36, 14, 25)): k.lathe([(r * 1.35, -4), (r * 1.1, 0), (r, 4), (r, h * .6), (r * .85, h * .85), (r * .45, h), (.01, h * 1.06)], trim, 24, (x, 0, Z + 25))
    k.lathe([(3, -2), (2.2, 2), (2.2, 9), (5, 14), (4.4, 14.6), (.01, 15)], trim, 16, (4, 0, Z + 27)); k.tube([(-18, 0, Z + 26), (-18, 0, Z + 38)], 1.6, trim, 10); k.ball((-18, 0, Z + 39), 2.6, trim, 12, 6); k.cyl((-34, 0, Z + 25), 3.4, 11, trim, 14, .6)        # bell, whistle, valve
    k.box((45, 0, 49), (232, 20, 16), "iron", .5); k.box((32, 0, 56.5), (244, 92, 3), "iron", .4); [k.box((32, s * 45.6, 54.6), (244, 1.6, 6.4), "iron_coral", .3) for s in (-1, 1)]; [k.box((45, s * 13, 40), (236, 3, 14), "iron", .4) for s in (-1, 1)]        # frame, running board
    k.box((-42, 0, 56), (40, 42, 34), "iron", 2); [k.tube([(106, s * 20.5, Z + 21.5), (-46, s * 20.5, Z + 21.5)], .9, trim, 8) for s in (-1, 1)]; [k.ball((x, s * 20.2, Z + 20.5), 1.6, trim, 8, 5) for s in (-1, 1) for x in (100, 60, 20, -20)]
    for s in (-1, 1):
        for x in (-36, 18, 72): wheel(k, x, s * 27, 27, 12, side=s)
        for x in (114, 146): wheel(k, x, s * 27, 14, 8, side=s)
        y = s * 33.4; k.box((18, y, 20), (116, 2, 4), "steel", .6); [k.cyl((x, y - s * 1.6, 20), 3, 4.4, "steel", 12, .4, turn=(-90 * s, 0, 0)) for x in (-36, 18, 72)]; k.box((68, s * 35.9, 24.6), (102, 1.7, 3.6), "steel", .5, turn=(0, -6, 0)); [k.box((x, s * 15, 32), (10, 6, 20), "iron", .5) for x in (-36, 18, 72)]; [k.box((x, s * 15, 26), (8, 5, 28), "iron", .5) for x in (114, 146)]
        k.cyl((116, s * 37, 32), 9.5, 32, body, 20, 1, turn=(0, 90, 0)); [k.cyl((x, s * 37, 32), 10.4, 2, trim, 20, .4, turn=(0, 90, 0)) for x in (115.6, 147)]; k.box((132, s * 34, 46), (26, 14, 22), body, 1.5); k.box((132, s * 24, 50), (20, 12, 10), "iron", .5); k.tube([(132, s * 30, 54), (130, s * 31, 72), (126, s * 24, 92)], 3, trim, 10)
        k.box((-90, s * 44, 92.5), (80, 2.4, 71), body, .5); k.box((-90, s * 45.4, 78), (60, .8, 26), "iron_sea", .2); 
        for a, b, w, h in ((-90, 66.5, 62, 1), (-90, 89.5, 62, 1), (-121, 78, 1, 24), (-59, 78, 1, 24)): k.box((a, s * 45.5, b), (w, 1, h), trim, .2)
        k.tube([(-131.5, s * 44, 60), (-131.5, s * 44, 128)], 1.2, trim, 8); k.box((-90, s * 45.3, 109), (50, .6, 24), "black", .1); [k.box((x, s * 45.6, 109), (1.6, 1.3, 22.6), trim, .2) for x in (-115, -90, -65)]; [k.box((-90, s * 45.6, z), (52, 1.2, 1.6), trim, .2) for z in (97, 121.4)]
        k.tube([(150, s * 30, 24), (156, s * 30, 12)], 1.6, "iron", 8)
    k.box((-51, 0, 108), (2.4, 86, 40), body, .4); k.box((-51.1, 0, 73.6), (2.4, 86, 34.6), body, .4); [(k.cyl((-50.4, s * 30, 110), 8.5, 1, "black", 20, turn=(0, 90, 0)), k.ring((-49.2, s * 30, 110), 8.6, .9, trim, 20, 6, (0, 90, 0))) for s in (-1, 1)]; k.box((-92, 0, 58.7), (80, 86, 3.6), "planks_dark", .3)
    roof = [(49 * math.sin(a), 128 + 20 * math.cos(a) - 2) for a in [math.radians(-90 + 180 * i / 14) for i in range(15)]]; k.loft([[(x, y, z) for y, z in roof] + [(x, y * .96, z - 3) for y, z in roof[::-1]] for x in (-142, -46)], "ivory"); k.loft([[(x, y * .9, z - 1.5) for y, z in roof] for x in (-52, -50.1)], body)        # cab roof with its front
    k.box((160, 0, 48), (7, 90, 13), "iron_coral", .8); [(k.cyl((163, s * 30, 48), 3.4, 8, "iron", 12, .4, turn=(0, 90, 0)), k.cyl((170.6, s * 30, 48), 8, 2.4, "steel", 20, .6, turn=(0, 90, 0))) for s in (-1, 1)]; k.box((154, 0, 51), (14, 78, 4), "iron", .4)        # buffers
    P = [(s * (4 + 7.4 * i), 0) for s in (1,) for i in range(6)]; [k.tube([(163, s * y, 41), (186 - y * .55, s * y, 5)], 1.5, "iron_coral", 6) for s in (-1, 1) for y, _ in P]; k.tube([(163 + 1, -43, 41), (163 + 1, 43, 41)], 1.8, "iron_coral", 8); [k.tube([(163.5, s * 42, 5), (187, 0, 5)], 1.9, "iron_coral", 8) for s in (-1, 1)]; [k.tube([(163.5, s * 42, 5), (163.5, s * 42, 42)], 1.6, "iron_coral", 8) for s in (-1, 1)]
    k.box((148, 0, Z + 31), (8, 12, 8), "iron", .5); X(k.lathe([(6.5, 0), (9, 5), (9.4, 13), (8.4, 13)], trim, 24), 145, Z + 42); X(k.lathe([(8.2, 0), (7.8, 1.6), (.01, 2.4)], "lit", 24), 157.2, Z + 42); k.cyl((151, 0, Z + 50), 2.6, 4, trim, 12, .5)        # the lamp
    # ---- tender
    k.box((-203, 0, 47), (112, 84, 8), "iron", .5); k.box((-203, 0, 76), (108, 88, 52), body, 1.5); [k.box((-203, s * 44.2, z), (96, .8, 1.2), trim, .2) for s in (-1, 1) for z in (58, 94)]; [k.box((-203 + q * 48, s * 44.2, 76), (1.2, .8, 37), trim, .2) for s in (-1, 1) for q in (-1, 1)]; k.tube([(-150, -43, 102), (-150, 43, 102), (-256, 43, 102), (-256, -43, 102)], 1.3, trim, 8, closed=True)
    R = k.R; [k.ball((R.uniform(-244, -160), R.uniform(-34, 34), 101 + R.uniform(-1, 4)), R.uniform(8, 13), "black", 6, 4, (R.uniform(0, 90), R.uniform(0, 90), 0)) for i in range(34)]; k.box((-145, 0, 48), (18, 12, 5), "iron", .6)
    for s in (-1, 1): [wheel(k, x, s * 27, 15, 8, side=s) for x in (-238, -168)]; k.box((-203, s * 34.5, 24), (104, 3, 12), "iron", .6); [k.box((x, s * 35.5, 17), (14, 4, 14), "iron", .8) for x in (-238, -168)]; [k.box((x, s * 33, 38), (8, 6, 16), "iron", .6) for x in (-238, -203, -168)]
    [k.cyl((x, -26, 15 if x < -150 else 14 if x > 100 else 27), 2, 52, "iron", 10, turn=(-90, 0, 0)) for x in (-238, -168, -36, 18, 72, 114, 146)]; k.hull_box((-45, 0, 78), (430, 104, 150))
def coach(k, low, seed):
    """470 long: lower half in color, ivory above, windows with curtains, lamps are on. Door at both ends of the side"""
    L, W = 470, 104; R = random.Random(seed); k.box((0, 0, 40), (L - 6, 92, 8), "iron", .5); k.box((0, 0, 64), (L, W, 44), low, .8); k.box((0, 0, 87), (L + .6, W + 1.6, 2.4), "brass", .5); k.box((0, 0, 124), (L, W, 14), "ivory", .8); [k.box((0, s * (W / 2 + .5), z), (L - 8, 1, 1.3), "brass", .2) for s in (-1, 1) for z in (47, 80)]
    k.box((0, 0, 102), (L - 8, W - 12, 31), "black"); n = 9; p = 47; w = 33        # dark inside behind the panes
    for s in (-1, 1):
        y = s * (W / 2 - 2); X = [(i - (n - 1) / 2) * p for i in range(n)]
        for a, b in zip([-L / 2 + .3] + [x + w / 2 for x in X], [x - w / 2 for x in X] + [L / 2 - .3]): k.box(((a + b) / 2, y, 102.5), (b - a, 4, 30), "ivory", .3)
        for i, x in enumerate(X):
            k.box((x, s * (W / 2 - 5), 102.5), (w, .8, 29.6), "lit_soft"); [k.box((x + q * (w / 2 - 4.2), s * (W / 2 - 4.2), 102.5), (8.4, .8, 29.6), "velvet_wine" if low == "iron_coral" else "velvet_sea") for q in (-1, 1)]; k.box((x, s * (W / 2 - 3.2), 97 + 8 * (R.random() < .3)), (w, 1.6, 1.4), "walnut", .2); [k.box((x + q * (w / 2 - .8), s * (W / 2 + .2), 102.5), (1.6, 1, 30), "walnut", .2) for q in (-1, 1)]; [k.box((x, s * (W / 2 + .2), 102.5 + q * 14.4), (w - 3.4, .9, 1.5), "walnut", .2) for q in (-1, 1)]
        for x in (-211, 211):        # doors: steps, handle bars
            [k.box((x + q * 15, s * (W / 2 + .4), 65), (1.4, 1, 42), "brass", .2) for q in (-1, 1)]; k.tube([(x + 20, s * (W / 2 - .2), 56), (x + 20, s * (W / 2 + 2.4), 58), (x + 20, s * (W / 2 + 2.4), 84), (x + 20, s * (W / 2 - .2), 86)], .8, "brass", 8); k.box((x, s * (W / 2 - 1), 30), (32, 12, 2), "iron", .4); k.box((x, s * (W / 2 - 3), 22), (32, 12, 2), "iron", .4) if False else None; [k.box((x + q * 14, s * (W / 2 - 4), 35), (2, 4, 10), "iron", .3) for q in (-1, 1)]
        for x in (-150, 150): [wheel(k, x + q * 27, s * 27, 15, 6, "iron", side=s) for q in (-1, 1)]; k.box((x, s * 34, 21), (92, 3, 10), "iron", .6); [k.box((x + q * 27, s * 35.4, 15), (13, 4, 13), "iron", .8) for q in (-1, 1)]; k.box((x, s * 32, 31), (20, 8, 14), "iron", .8)
        k.tube([(-96, s * 36, 37), (-60, s * 36, 22), (60, s * 36, 22), (96, s * 36, 37)], 1.5, "iron", 6)
    [k.cyl((x + q * 27, -26, 15), 2, 52, "iron", 10, turn=(-90, 0, 0)) for x in (-150, 150) for q in (-1, 1)]
    half = [(56 * math.sin(a), 130 + 13 * math.cos(a)) for a in [math.radians(-90 + 180 * i / 12) for i in range(13)]]; k.loft([[(x, y, z) for y, z in half] + [(x, 56, 127.6), (x, -56, 127.6)][0:2] for x in (-L / 2 - 6, L / 2 + 6)], "iron"); k.box((0, 0, 145), (L - 60, 42, 10), "ivory", 1.5); [k.box((0, s * 21.1, 145.4), (L - 80, .6, 5), "lit_soft", .1) for s in (-1, 1)]; k.box((0, 0, 151.4), (L - 52, 50, 3), "iron", 1.2)
    for e in (-1, 1): k.box((e * (L / 2 + 1), 0, 88), (4, 34, 78), "iron", .8); k.box((e * (L / 2 + 5), 0, 48), (12, 10, 5), "iron", .6); [k.cyl((e * (L / 2 - 1) - (8 if e < 0 else 0), s * 30, 44), 3, 9, "iron", 10, .4, turn=(0, 90, 0)) for s in (-1, 1)]
    k.hull_box((0, 0, 78), (L, W + 4, 150))
@model("halls_coach", budget=12000, sharp=40)
def coach_sea(k): coach(k, "iron_sea", 2)
@model("halls_coach_red", budget=12000, sharp=40)
def coach_red(k): coach(k, "iron_coral", 3)

# ---------------------------------------------------------------- station
@model("halls_bench", budget=2600, sharp=40)
def bench(k):
    """a bench of the railway: iron sides with a curl, slats of oak, 112 long. Zero point = floor under the middle of its back"""
    for y in (-50, 0, 50): k.tube(curve([(22, y, 0), (20, y, 8), (19, y, 16), (4, y, 15), (3, y, 24), (1.6, y, 40)], 12), 1.1, "iron_sea", 6); k.tube(curve([(2, y, 0), (4, y, 8), (5, y, 15.4)], 5), 1.1, "iron_sea", 6)
    for s in (-1, 1): k.tube(curve([(3, s * 50, 27), (12, s * 50, 28.5), (21, s * 50, 27), (22, s * 50, 22), (18, s * 50, 21), (17, s * 50, 16)], 12), 1, "iron_sea", 6)
    [k.box((5 + 3.5 * i, 0, 17.5 + .12 * (i - 2) ** 2), (2.9, 112, 1.2), "oak", .25) for i in range(5)]; [k.box((4.6 - .2 * i, 0, 23 + 4.4 * i), (1.2, 112, 3.5), "oak", .25, turn=(0, -5, 0)) for i in range(4)]; k.hull_box((11.5, 0, 9), (23, 112, 18)); k.hull_box((3, 0, 28), (6, 112, 22))
def suitcase(k, at, size, mat, yaw=0, lie=True):
    n = len(k.parts); l, w, h = size; k.box((0, 0, h / 2), (w, l, h), mat, 1.2, 2); [k.box((0, q * l * .28, h / 2), (w + .5, 1.8, h + .5), "walnut_dark", .2) for q in (-1, 1)]; [k.box((a * (w / 2 - 1), b * (l / 2 - 1), c), (2.6, 2.6, 2.6), "brass", .4) for a in (-1, 1) for b in (-1, 1) for c in (1.2, h - 1.2)]; k.tube([(w / 2, -3.4, h / 2), (w / 2 + 1.8, -3, h / 2), (w / 2 + 1.8, 3, h / 2), (w / 2, 3.4, h / 2)], .5, "walnut_dark", 6); [p.turn(z=yaw).move(*at) for p in k.parts[n:]]
@model("halls_trolley", budget=3600, sharp=40)
def trolley(k):
    """luggage car of the porters, 84 long (y), loaded in a hurry"""
    k.box((0, 0, 14.5), (38, 84, 3), "planks_old", .4); [k.box((s * 18, 0, 11.6), (2.6, 82, 3.2), "iron_sea", .3) for s in (-1, 1)]
    for s in (-1, 1):
        for y in (-27, 27): wheel(k, s * 0 + 0, 0, 1, 1) if False else None; k.ring((s * 16.2, y, 6.6), 5.9, .8, "iron", 16, 6, (0, 90, 0)); [k.tube([(s * 16.2, y, 6.6), (s * 16.2, y + 5.6 * math.cos(a), 6.6 + 5.6 * math.sin(a))], .5, "iron_coral", 4) for a in [math.pi * i / 3 for i in range(6)]]
    [k.tube([(-16.2, y, 6.6), (16.2, y, 6.6)], .8, "iron", 6) for y in (-27, 27)]; [k.box((s * 12, y, 9), (3, 3, 5), "iron", .3) for s in (-1, 1) for y in (-27, 27)]
    k.tube([(-16, 41, 14), (-16, 41, 44), (16, 41, 44), (16, 41, 14)], 1, "iron_sea", 8); k.tube([(-16, 41, 30), (16, 41, 30)], .8, "iron_sea", 6)
    suitcase(k, (0, 22, 16), (30, 34, 15), "leather", 0); suitcase(k, (-2, -16, 16), (40, 30, 12), "leather_sea", 4); suitcase(k, (1, -14, 28), (34, 24, 9), "canvas", -7); suitcase(k, (0, 24, 31), (24, 26, 9), "oak", 8); k.cyl((2, -14, 37), 8, 9, "velvet_coral", 20, .6); k.cyl((2, -14, 45), 8.5, 2, "ivory", 20, .5); k.hull_box((0, 0, 24), (38, 84, 48))
@model("halls_arm", budget=900, sharp=40)
def arm(k):
    """wall lamp: brass arm with a hanging globe. Zero point = its plate on the wall, the globe is 24 out and 6 below"""
    k.cyl((0, 0, 0), 4.5, 1.2, "brass", 16, .4, turn=(0, 90, 0)); k.tube(curve([(.6, 0, -2), (8, 0, 9), (18, 0, 13), (24, 0, 9), (24, 0, 2)], 14), .9, "brass", 8); k.tube(curve([(.6, 0, 3), (7, 0, 3), (10, 0, 9.6)], 6), .6, "brass", 6); k.lathe([(1, 4), (4.6, 1.6), (5, 0), (4.4, 0)], "brass", 16, (24, 0, 0)); k.ball((24, 0, -5.6), 7.2, "lit", 16, 10); k.ball((24, 0, -13.2), 1, "brass", 8, 5)
@model("halls_lantern", budget=900, sharp=35)
def lantern(k):
    """hanging lantern of the lodge. Zero point = where its chain is fixed, 62 long"""
    k.cyl((0, 0, -2), 3, 2, "iron", 12, .4); k.cyl((0, 0, -32), .5, 31, "iron", 6); k.lathe([(9.6, -38), (9.2, -36.6), (3, -31), (1, -30)], "iron", 6); k.lathe([(7.4, -56), (8.6, -38)], "lit_soft", 6); k.lathe([(1, -62), (1.4, -60), (4, -58), (8, -57), (8.2, -55.6)], "iron", 6)
    for i in range(6): a = math.pi * i / 3; k.tube([(8 * math.cos(a), 8 * math.sin(a), -56.4), (9.2 * math.cos(a), 9.2 * math.sin(a), -37.4)], .5, "iron", 4)
# ---------------------------------------------------------------- carnival
@model("halls_macaw", budget=20000, sharp=45)
def macaw(k):
    """the great macaw of paper and feathers on its golden perch, 560 wide, 370 high, looks to +x. Zero point = the floor of its float"""
    B, Y, S, I = "coral", "gilded", "seamid", "ivory"; R = k.R
    k.tube([(0, -150, 60), (0, 150, 60)], 8, Y, 14); [(k.ball((0, s * 156, 60), 13, Y, 14, 8), k.cyl((0, s * 118, 3), 7, 53, Y, 12, r2=5), k.lathe([(26, 0), (24, 4), (12, 8), (9, 16)], Y, 20, (0, s * 118, 0))) for s in (-1, 1)]
    k.ball((0, 0, 148), 60, B, 24, 14, size=(.86, .9, 1.35), turn=(0, 8, 0)); k.lathe([(50, 0), (48, 26), (40, 52), (36, 66)], B, 24, (8, 0, 196)); k.ball((18, 0, 272), 48, B, 24, 14, size=(1.04, .9, 1))
    for s in (-1, 1):        # legs, feet around the perch, face
        k.tube([(6, s * 22, 92), (4, s * 23, 72)], [13, 8], B, 10); [k.tube(curve([(4, s * 23 + q * 7, 72), (12, s * 23 + q * 8, 66), (10.5, s * 23 + q * 8, 55)], 6), [4.4, 4.2, 4, 3.6, 3.2, 2.6, 2], "ink", 7) for q in (-1, 0, 1)]
        k.ball((40, s * 29, 268), 27, I, 18, 10, size=(1, .62, .92), turn=(0, 0, s * 20)); k.ball((46, s * 42, 276), 9, Y, 14, 8, size=(1, .7, 1)); k.ball((49, s * 47, 277), 5.4, "black", 12, 8); [k.tube([(30 - 2 * i, s * (45 - .6 * i * i), 256 - 6 * i), (58 - 3 * i, s * (40.5 - 2.6 * i), 257 - 6 * i)], 1, B, 5) for i in range(3)]
    k.tube(curve([(48, 0, 282), (78, 0, 285), (102, 0, 266), (106, 0, 238), (97, 0, 216)], 14), [25, 26, 26, 25.5, 24.5, 23, 21.5, 19.5, 17, 14.5, 12, 9, 6, 3.4, 1], I, 16); k.tube(curve([(48, 0, 252), (68, 0, 244), (80, 0, 232)], 6), [20, 19, 17, 14, 10.5, 7, 3], "black", 14)
    for i, a in enumerate((-34, -17, 0, 17, 34)): k.feather((6 - abs(a) * .3, a * .55, 308), 66 - abs(a) * .5, 20, (Y, B)[i % 2], None, Y, turn=(-a, -12, 0), fine=1, bend=.25)
    for j, (z, r, n, m) in enumerate(((228, 42, 15, Y), (200, 49, 17, B), (172, 54, 17, S), (146, 54, 17, B))): [k.feather((r * .9 * math.cos(a) + 4 + j * 2, r * math.sin(a), z), 52, 26, m, None, Y, turn=(0, 180 - 9, math.degrees(a)), fine=0, bend=-.05, sweep=0) for a in [math.radians(-112 + 224 * i / (n - 1)) for i in range(n)]]
    for s in (-1, 1):        # the open wings: three rows, the long ones behind. Their roots sit along an arm
        arm_ = lambda t: (-12, s * (44 + 62 * t), 200 + 34 * t - 16 * t * t); k.tube([arm_(t / 5) for t in range(6)], [25, 23, 20, 17, 14, 9], B, 12)
        for n, long, wide, m, tip, x, a0, a1 in ((13, 200, 34, S, Y, -12, 20, 150), (12, 138, 32, Y, None, -3, 26, 150), (10, 84, 30, B, None, 7, 30, 150)):
            for i in range(n): t = 1 - i / (n - 1); a = a0 + (a1 - a0) * (1 - t); p = arm_(t * .95); k.feather((p[0] + x + (i % 2) * 2.4, p[1], p[2]), long * (1 - .22 * abs(.35 - (1 - t))) * R.uniform(.96, 1.03), wide, m, tip, Y, turn=(-s * a, 0, 0), fine=1, bend=.06, sweep=.05, side=s)
    for i in range(7): a = (i - 3) * 9; k.feather((-26 - (i % 2) * 2.4, a * .7, 100), 92, 24, (S, Y)[i % 2], None, Y, turn=(180 + a, 0, 0), fine=1, bend=.1)
def cloth(k, L, W, bumps, mat, seed, trim="brass"):
    """something big below a cloth that reaches the floor. bumps = (x, y, radius, height)"""
    R = random.Random(seed); n, H = 64, lambda x, y: max(h * math.exp(-(((x - a) ** 2 + (y - b) ** 2) / r ** 2) ** 1.6) + 30 for a, b, r, h in bumps); sq = lambda a, e=.35: (math.copysign(abs(math.cos(a)) ** e, math.cos(a)) * L / 2, math.copysign(abs(math.sin(a)) ** e, math.sin(a)) * W / 2); ph = [R.uniform(0, 6) for _ in range(3)]
    fold = lambda a: .6 * math.sin(17 * a + ph[0]) + .4 * math.sin(29 * a + ph[1]); rings = []; A = [2 * math.pi * i / n for i in range(n)]; edge = [H(*[v * .9 for v in sq(a)]) for a in A]
    for g, z, w in ((1.07, 0, 7), (1.05, .03, 7), (1.02, .25, 6), (.995, .55, 4.5), (.97, .85, 2.4)): rings.append([(x * g + math.cos(a) * w * fold(a), y * g + math.sin(a) * w * fold(a), e * z + (.3 if z == 0 else 0)) for a, e in zip(A, edge) for x, y in [sq(a)]])
    for g in (.9, .78, .66, .54, .42, .3, .18, .08): rings.append([(x * g, y * g, H(x * g, y * g) + 1.6 * fold(a) * g) for a in A for x, y in [sq(a)]])
    k.loft(rings + [[(0, 0, H(0, 0))]], mat); k.tube([(x * 1.02 + math.cos(a) * (6.4 * fold(a) + 1.2), y * 1.02 + math.sin(a) * (6.4 * fold(a) + 1.2), e * .22) for a, e in zip(A, edge) for x, y in [sq(a)]], 1.3, trim, 5, closed=True); k.hull_box((0, 0, 36), (L, W, 72))
@model("halls_cloth_a", budget=2600, sharp=150)
def cloth_a(k): cloth(k, 400, 190, [(-110, 0, 80, 120), (40, 10, 90, 190), (150, -10, 55, 90)], "linen", 3, "walnut")
@model("halls_cloth_b", budget=2600, sharp=150)
def cloth_b(k): cloth(k, 330, 180, [(-60, 0, 110, 150), (100, 0, 60, 200)], "canvas", 8, "walnut")
@model("halls_cloth_c", budget=2600, sharp=150)
def cloth_c(k): cloth(k, 200, 170, [(0, 0, 70, 130), (-50, 30, 50, 80)], "linen", 12, "walnut")
def face(k, r, skin_, lip, x=0):
    """a friendly sleeping face on a dome of radius r, looks to +x"""
    D = lambda y, z, up=0: (x + r * .42 * math.sqrt(max(0, 1 - (y * y + z * z) / r / r)) + up, y, z)
    k.ball((x, 0, 0), r, skin_, 36, 18, size=(.42, 1, 1)); k.pillow(D(0, -r * .04, r * .04), (r * .24, r * .24, r * .42), skin_, n=16, rows=8, square=.8); [k.ball(D(s * r * .48, -r * .2, -r * .04), r * .19, "rose", 16, 8, size=(.5, 1, 1)) for s in (-1, 1)]
    for s in (-1, 1):
        k.tube([D(s * r * (.36 + .2 * math.cos(a)), r * (.22 - .1 * math.sin(a)), r * .012) for a in [math.pi * i / 10 for i in range(11)]], r * .026, "ink", 6); [k.tube([D(s * r * (.36 + .2 * math.cos(a)), r * (.22 - .1 * math.sin(a)), r * .012), D(s * r * (.36 + .29 * math.cos(a)), r * (.22 - .18 * math.sin(a)), r * .05)], [r * .018, r * .008], "ink", 5) for a in (.5, 1.1, 1.7, 2.3)]
        k.tube([D(s * r * (.36 + .25 * math.cos(a)), r * (.3 + .17 * math.sin(a)), r * .01) for a in [math.pi * (.1 + .8 * i / 8) for i in range(9)]], [r * (.012 + .03 * math.sin(math.pi * i / 8)) for i in range(9)], lip, 6)
    for q, w in ((0, .05), (.07, .036)): k.tube([D(r * .34 * math.cos(a), -r * (.36 - q * .6) - r * (.17 + q * .3) * math.sin(a), r * .01) for a in [math.pi * i / 12 for i in range(13)]], [r * (.012 + w * math.sin(math.pi * i / 12)) for i in range(13)], lip, 7)
@model("halls_sun", budget=12000, sharp=45)
def sun(k):
    """the sun of the parade, radius 190, hangs flat on a wall (zero point = middle of its back), looks to +x"""
    k.cyl((0, 0, 0), 116, 16, "coral", 40, 4, turn=(0, 90, 0)); face(k, 104, "gilded", "coral", 12); k.ring((18, 0, 0), 108, 6, "ivory", 48, 8, (0, 90, 0))
    for i in range(24):
        a = 15 * i; long, w, m = ((96, 15, "gilded"), (66, 12, "coral"))[i % 2]; wave = lambda t: (9 * math.sin(t * 5.5) if i % 2 == 0 else 0); P = []
        for t in (0, .2, .4, .6, .8): q = w * (1 - t * .9); P.append([(4, wave(t) - q, 104 + long * t), (12 - 6 * t, wave(t), 104 + long * t), (4, wave(t) + q, 104 + long * t)])
        k.loft(P + [[(4, wave(1), 104 + long)]], m, turn=(a, 0, 0))
@model("halls_moon", budget=9000, sharp=45)
def moon(k):
    """the moon of the parade: a pale face in a crescent, with stars"""
    n = 30; A = [math.radians(50 + 260 * i / n) for i in range(n + 1)]; out = [(170 * math.cos(a), 170 * math.sin(a)) for a in A]; c0, r0 = 62, math.hypot(170 * math.cos(A[0]) - 62, 170 * math.sin(A[0])); b = math.atan2(out[0][1], out[0][0] - c0); inn = [(c0 + r0 * math.cos(a), r0 * math.sin(a)) for a in [2 * math.pi - b + (2 * b - 2 * math.pi) * i / n for i in range(1, n)]]
    k.plate(out + inn, 18, "sealight", 5, turn=(90, 0, 90)); face(k, 100, "ivory", "seamid", 10)
    for y, z, r in ((118, 74, 26), (150, -6, 18), (112, -92, 22)): k.plate(star(r, r * .45), 9, "gilded", 2.4, turn=(90, 0, 90), at=(3, y, z)); k.tube([(4, y, z), (4, y * .6, z * .6)], 1.4, "gilded", 6)
def mask(k, a, b, plume):
    """half mask with plumes, 84 wide, hangs on a wall, looks to +x"""
    P = [(0, 11), (6, 15), (13, 20), (22, 23.5), (31, 23.5), (39, 20), (44, 15), (43, 8), (40, 1), (36, -7), (30, -12.5), (22, -15), (14, -13.5), (8, -8), (4, -3)]; k.plate([(x, y) for x, y in P] + [(-x, y) for x, y in P[:0:-1]], 7, a, 2.4, turn=(90, 0, 90)); [k.ball((6.6, s * 21, 4), 9, "black", 16, 8, size=(.25, 1, .55), turn=(s * 14, 0, 0)) for s in (-1, 1)]; [k.ring((7, s * 21, 4), 10, 1.1, "gilded", 20, 6, (s * 14, 90, 0)) for s in (-1, 1)]
    k.ball((7.5, 0, 19), 5, "gilded", 12, 8); [k.feather((1.5 + (i % 2), (i - 3) * 4.6, 16), 62 - 5 * abs(i - 3), 16, plume[i % len(plume)], None, "gilded", turn=(-(i - 3) * 15, 0, 0), fine=1, bend=-.08) for i in range(7)]; [k.ball((7, s * (8 + 5 * i), -7 + .4 * i * i), 1.6, "gilded", 8, 5) for s in (-1, 1) for i in range(5)]
@model("halls_mask_a", budget=2600, sharp=45)
def mask_a(k): mask(k, "ivory", 0, ("coral", "gilded"))
@model("halls_mask_b", budget=2600, sharp=45)
def mask_b(k): mask(k, "seamid", 0, ("gilded", "ivory", "coral"))
# ---------------------------------------------------------------- snake house
@model("halls_serpent", budget=16000, sharp=50)
def serpent(k):
    """the great snake of tiles in its basin, 300 high, looks to +x. Zero point = floor of the basin"""
    P = []; N = 40
    for i in range(N + 1): t = i / N; a = 2 * math.pi * 2.35 * t + .9; r = 92 - 34 * t; P.append((r * math.cos(a), r * math.sin(a), 24 + 92 * t))
    x, y, z = P[-1]; P += [(x * .55 - 8, y * .5, z + 26), (-26, y * .2, z + 62), (-14, 0, z + 104), (14, 0, z + 140), (48, 0, z + 158)]; Q = curve(P, 110); m = len(Q) - 1; rad = [23 * min(1, .12 + 3.2 * i / m) * (1 - .28 * max(0, (i / m - .78) / .22)) for i in range(m + 1)]; k.tube(Q, rad, "tile_mid", 18)
    for i in range(6, m - 3, 6): d = (Q[i + 1] - Q[i - 1]).normalized(); u = d.orthogonal().normalized(); w = d.cross(u); k.tube([Q[i] + (u * math.cos(a) + w * math.sin(a)) * (rad[i] + .3) for a in [2 * math.pi * j / 16 for j in range(16)]], 1.9 if i % 12 else 3.2, "gilded" if i % 12 else "tile_sea", 6, closed=True)
    hx, hz = Q[-1][0], Q[-1][2]; E = lambda X, w, h, up: [(X, w * math.cos(a), up + h * math.sin(a)) for a in [2 * math.pi * i / 16 for i in range(16)]]; n = len(k.parts)
    k.loft([E(-14, 16, 15, 0), E(4, 24, 18, 2), E(20, 29, 18, 3), E(40, 24, 14, 1), E(58, 16, 9, -2), E(66, 8, 5, -4)], "tile_mid"); k.loft([E(0, 18, 7, -14), E(22, 23, 6, -16), E(42, 18, 5, -16), E(56, 10, 3, -14)], "ivory")
    for s in (-1, 1): k.ball((30, s * 19, 14), 7, "gilded", 14, 8); k.ball((33.6, s * 22.4, 15), 3.6, "black", 10, 6); k.ball((60, s * 7, 2.6), 1.8, "black", 8, 5); k.tube([(66, 0, -9), (80, s * 1.4, -11), (92, s * 7, -8)], [1.5, 1.3, .6], "coral", 6)
    for i, a in enumerate((-40, -20, 0, 20, 40)): k.lathe([(4.6, 0), (3.6, 10), (.01, 22 - abs(a) * .15)], "gilded", 8, (6 - abs(a) * .12, a * .42, 17 - abs(a) * .07), turn=(-a * .7, -14, 0))
    [p.turn(y=-4).move(hx, 0, hz) for p in k.parts[n:]]
@model("halls_terrarium", budget=3000, sharp=40)
def terrarium(k):
    """glass box for a small snake on a walnut stand, 56 wide (y), 70 high"""
    R = k.R; k.box((0, 0, 32), (24, 58, 3), "walnut", .5); k.box((0, 0, 28), (21, 54, 5), "walnut", .4); [k.tube([(s * 9, q * 25, 26), (s * 10, q * 26, 0)], [1.6, 1], "walnut", 8) for s in (-1, 1) for q in (-1, 1)]; k.box((0, 0, 9), (17, 48, 1.4), "walnut", .3); k.box((0, 0, 35.5), (21, 54, 4), "sand", .3)
    for s in (-1, 1): [k.tube([(s * 11, q * 27.5, 33), (s * 11, q * 27.5, 66)], .6, "brass", 6) for q in (-1, 1)]; [k.tube([(s * 11, -27.5, z), (s * 11, 27.5, z)], .6, "brass", 6) for z in (34, 66)]; [k.tube([(-11, s * 27.5, z), (11, s * 27.5, z)], .6, "brass", 6) for z in (34, 66)]; k.box((s * 10.9, 0, 50), (.3, 54.6, 31), "glass"); k.box((0, s * 27.4, 50), (21.4, .3, 31), "glass")
    k.box((0, 0, 67), (24, 57, 1.4), "walnut", .3); k.box((0, 0, 65.6), (18, 48, .8), "lit_soft", .1); k.tube(curve([(4, -24, 37), (-2, -8, 46), (2, 8, 52), (-3, 23, 62)], 12), [2.6] * 7 + [2, 1.9, 1.7, 1.4, 1.1, .8], "bark", 8); k.tube(curve([(6, -18, 42), (-6, -10, 46), (4, -2, 53), (-5, 6, 50), (3, 12, 57), (6, 19, 55)], 30), [.5 + 1.1 * math.sin(math.pi * min(1, .1 + i / 34)) for i in range(31)], R.choice(("coral", "gilded")), 7)
    [k.ball((R.uniform(-7, 7), R.uniform(-22, 22), 38), R.uniform(1.6, 3.6), "pebbles", 7, 5, size=(1, 1.2, .7)) for _ in range(7)]; k.hull_box((0, 0, 34), (24, 58, 68))
@model("halls_popgun", budget=700, sharp=40)
def popgun(k):
    """toy rifle with a cork, lies on a counter, points to +x, 40 long"""
    k.loft([[(x, y * w, 1.6 + z * h + dz) for y, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for x, w, h, dz in ((-20, .7, 1, 0), (-19, .8, 2.9, 0), (-8, .8, 1.6, .5), (0, .9, 1.5, .8), (12, .8, 1.1, 1))], "oak", turn=(90, 0, 0), at=(0, 0, .95)); k.cyl((-2, -1.8, 2.15), .8, 24, "steel", 10, turn=(0, 90, 0)); k.cyl((21.5, -1.8, 2.15), .6, 2, "ivory", 8, turn=(0, 90, 0))
@model("halls_costumes", budget=5000, sharp=50)
def costumes(k):
    """a rail on wheels full of costumes, 130 wide (y), 78 high"""
    R = k.R; k.tube([(0, -65, 76), (0, 65, 76)], 1.1, "brass", 10)
    for s in (-1, 1): k.tube([(0, s * 62, 76), (0, s * 62, 5)], 1, "brass", 8); k.tube([(-13, s * 62, 5), (13, s * 62, 5)], 1, "brass", 8); [k.ball((q * 12, s * 62, 2.3), 2.3, "ink", 10, 6) for q in (-1, 1)]; k.ball((0, s * 65, 76), 1.9, "brass", 10, 6)
    k.tube([(0, -62, 12), (0, 62, 12)], .8, "brass", 8)
    for i in range(11):
        y = -52 + 10.2 * i + R.uniform(-1, 1); m = ("coral", "velvet_sea", "gilded", "ivory", "velvet_wine", "seamid", "rose")[(i * 3 + 1) % 7]; h = R.uniform(38, 54); ph = R.uniform(0, 6); rings = []; n = 20
        for z, w, t in ((71, 3, 1.4), (69, 9, 2.6), (64, 9.6, 3), (54, 8, 2.8), (70 - h * .6, 11, 3.4), (70 - h, 14, 4)): rings.append([(w * math.cos(a) * (1 + .1 * math.sin(6 * a + ph) * (z < 60)), y + t * math.sin(a), z + (math.sin(a * 2 + ph) if z < 40 else 0)) for a in [2 * math.pi * j / n for j in range(n)]])
        k.loft(rings, m); k.tube([(0, y, 71), (0, y, 74.5), (1.4, y, 76.8), (0, y, 78), (-1.4, y, 76.8)], .25, "steel", 4)
        if i % 3 == 0: k.ring((0, y, 64.6), 9.8, .7, "brass", 20, 4, flat=1); 
    k.hull_box((0, 0, 38), (28, 130, 76))
@model("halls_drum", budget=900, sharp=40)
def drum(k):
    """samba drum, 30 across, 36 high"""
    k.lathe([(14, 1), (15, 2), (15, 34), (14, 35)], "coral", 24); [k.ring((0, 0, z), 15.2, 1, "gilded", 24, 6) for z in (2.5, 33.5)]; k.cyl((0, 0, 34), 14.4, 1.4, "ivory", 24, .4); n = 10
    [k.tube([(15.9 * math.cos(a), 15.9 * math.sin(a), 3), (15.9 * math.cos(b), 15.9 * math.sin(b), 33)], .35, "ivory", 4) for i in range(n) for a, b in ((2 * math.pi * i / n, 2 * math.pi * (i + .5) / n), (2 * math.pi * (i + 1) / n, 2 * math.pi * (i + .5) / n))]; k.hull_cyl((0, 0, 0), 15, 36)
@model("halls_fruit", budget=9000, sharp=45)
def fruit(k):
    """fruits of paper, as tall as three people: pineapple, melon, orange, bananas. Zero point = the floor of the float"""
    H = lambda z: 46 * math.sin(math.pi * min(1, max(0, (z + 10) / 150))) ** .6; k.lathe([(H(z) if 0 < z < 136 else 18, z) for z in range(0, 141, 10)], "ochre", 20, (-20, 20, 0), a0=0)
    for j in range(1, 13):
        for i in range(10): a = 2 * math.pi * (i + .5 * (j % 2)) / 10; z = j * 10.6; r = H(z) - 1; k.lathe([(7.5, 0), (5, 3.4), (.01, 6.4)], "gilded", 4, (-20 + r * math.cos(a), 20 + r * math.sin(a), z), turn=(0, 90, math.degrees(a)))
    for j, (n, l, t) in enumerate(((9, 46, 62), (8, 58, 40), (6, 66, 18))): [k.feather((-20 + 6 * math.cos(a) * (3 - j) / 2, 20 + 6 * math.sin(a) * (3 - j) / 2, 132 + 4 * j), l, 17, ("seamid", "sea")[j % 2], None, "seamid", turn=(0, t, math.degrees(a)), fine=0, bend=-.25, sweep=0) for a in [2 * math.pi * (i + .3 * j) / n for i in range(n)]]
    k.ball((34, -62, 34), 34, "sea", 24, 14, size=(1, 1.25, 1)); [k.tube([(34 + 34.4 * math.cos(b) * math.cos(a), -62 + 43 * math.sin(b), 34 + 34.4 * math.cos(b) * math.sin(a)) for b in [math.pi * (-.42 + .84 * i / 8) for i in range(9)]], [1, 2.6, 3.2, 3.6, 3.6, 3.6, 3.2, 2.6, 1], "sealight", 5) for a in [2 * math.pi * i / 9 for i in range(9)]]
    k.ball((42, 70, 24), 24, "coral", 20, 12); k.feather((42, 70, 46), 20, 10, "seamid", None, "seamid", turn=(40, 30, 0), fine=0)
    for i in range(4): k.tube(curve([(58, -8 + 11 * i, 6), (70, -8 + 11 * i, 24), (64, -4 + 9 * i, 46), (50, 2 + 6 * i, 62)], 9), [2.5, 6, 7.4, 8, 8, 7.8, 7, 5.6, 4, 3], "gilded", 8)
