"""Own models of the lake: swan boats, giant chess, tables under parasols, flowers, lilies, reeds, trees. Zero point = foot (boats, lilies, reeds: the surface of the water)"""
from kit import *
S_ = lambda a: math.sin(math.radians(a)); C_ = lambda a: math.cos(math.radians(a))
def leaves(k, n, where, size, mat, flat=.25):
    """n small closed leaves: where() gives (point, direction it points to)"""
    bm = bmesh.new()
    for _ in range(n):
        p, d = where(); p, d = Vector(p), Vector(d).normalized(); a = d.orthogonal().normalized(); a = (a * math.cos(q := k.R.uniform(0, 6.28)) + d.cross(a) * math.sin(q)); b = d.cross(a); s = size * k.R.uniform(.7, 1.3); v = [bm.verts.new(p + w * s) for w in (d * -.1, a * .42 + d * .45, b * flat * .5 + d * .5, a * -.42 + d * .45, d * 1.05)]
        for f in ((0, 1, 2), (0, 2, 3), (4, 2, 1), (4, 3, 2), (0, 3, 1), (4, 1, 3)): bm.faces.new([v[i] for i in f])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); return k.add(bm, mat)
def lump(k, at, r, mat, rough=.2, size=(1, 1, 1), n=14, rows=9):
    """a ball with dents: stones, crowns of trees"""
    p = k.ball((0, 0, 0), r, mat, n, rows); o = [Vector([k.R.uniform(-1, 1) for _ in range(3)]).normalized() for _ in range(7)]; h = [k.R.uniform(-1, 1) for _ in o]
    for v in p.bm.verts: d = v.co.normalized(); v.co *= 1 + rough * sum(q * max(0, d.dot(w)) ** 3 for q, w in zip(h, o))
    return p.size(*size).move(*at)
def blossom(k, at, r, mat): x, y, z = at; k.lathe([(r * .25, -r * .5), (r, 0), (r * .8, r * .35), (0, r * .25)], mat, 5, at, (k.R.uniform(-25, 25), k.R.uniform(-25, 25), k.R.uniform(0, 72)))
def flowers(k, rx, ry, h, z, n, mats, leaf="hedge", more=110):
    """a low cushion of leaves with blossoms"""
    R = k.R; top = lambda x, y: z + h * math.sqrt(max(.0, 1 - (x / rx) ** 2 * .8 - (y / ry) ** 2 * .8)); lump(k, (0, 0, z + h * .3), 1, leaf, .06, (rx * .78, ry * .78, h * .5), 16, 6)
    def spot(e=1): a, q = R.uniform(0, 6.283), math.sqrt(R.random()) * e; return rx * q * math.cos(a), ry * q * math.sin(a)
    def leaf_(): x, y = spot(); return (x, y, top(x, y) - h * .3), (x / rx * .9 + R.uniform(-.5, .5), y / ry * .9 + R.uniform(-.5, .5), .8)
    leaves(k, more, leaf_, 5.5, leaf)
    for i in range(n): x, y = spot(.97); blossom(k, (x, y, top(x, y) + R.uniform(.5, 2.5)), R.uniform(1.5, 2.3), mats[i % len(mats)])
# ---------------------------------------------------------------- the swan
@model("swan", budget=9000, sharp=45)
def swan(k):
    """paddle boat for two, 165 long"""
    X = [(-86, 2, 25, 30), (-78, 10, 12, 27), (-62, 21, -2, 24), (-38, 30, -10, 21), (-8, 34, -13, 20), (22, 31, -12, 20), (46, 22, -8, 21), (62, 12, 0, 20), (70, 3, 7, 16)]; ring = lambda x, w, a, b: [(x, w * q, a + (b - a) * h) for q, h in ((-.35, 0), (-.8, .28), (-1, .62), (-.94, 1), (.94, 1), (1, .62), (.8, .28), (.35, 0))]
    k.loft([ring(*q) for q in X], "white"); k.loft([[(x, s * w, z) for s, w, z in ((-1, w - 2.5, h - .5), (1, w - 2.5, h - .5), (1, w - 3, h + 1.1), (-1, w - 3, h + 1.1))] for x, w, h in ((-52, 24, 22.6), (-20, 31, 20.5), (20, 30, 20), (44, 21, 20.9))], "walnut")
    N = curve([(50, 0, 14), (63, 0, 32), (64, 0, 56), (53, 0, 80), (50, 0, 102), (60, 0, 116), (74, 0, 115)], 20); k.tube(N, [15 - 9 * min(1, i / 9) + (1.3 if i > 17 else 0) for i in range(21)], "white", 14); k.ball((72, 0, 115), 8.3, "white", 16, 10, size=(1.25, .92, .95))
    k.loft([[(x, w * q, z + h * p) for q, p in ((-1, 0), (-.6, .8), (.6, .8), (1, 0), (.6, -.7), (-.6, -.7))] for x, w, z, h in ((79, 4.6, 113.6, 4), (86, 3.9, 111.5, 2.8), (93, 3, 109.6, 1.6), (96, 1.5, 109, .7))], "coral"); k.ball((80.5, 0, 117.6), 2.9, "black", 10, 6)
    for s in (-1, 1):
        k.ball((77, s * 6.3, 117.5), 1.5, "black", 10, 6)
        for j, (n, L, w, out) in enumerate(((8, 62, 8.5, 0), (6, 42, 7.5, 2.6))):        # wings: two fans of feathers that start at the shoulder
            for i in range(n): a = 6 + (50 - 8 * j) * i / (n - 1); l = L * (.78 + .3 * math.sin(math.pi * (.25 + .6 * i / (n - 1)))); k.ball((l * .5, 0, 0), 1, "white", 12, 8, size=(l * .56, 1.9, w)).turn(y=-a).turn(z=180).move(30 - 2 * i, s * (30.5 + out + .45 * (i % 3)), 8 + 2.4 * i)
        k.ball((20, s * 32.5, 15), 1, "white", 16, 10, turn=(0, 24, 0), size=(25, 4.6, 14))
    for x in (-34, 8): k.box((x, 0, 26), (18, 46, 9), "coral", 2.5, 3); k.box((x - 12, 0, 35), (5, 46, 26), "coral", 2.2, 3, (0, -12, 0))
    k.cyl((32, 0, 20), 1, 15, "brass", 10); k.ring((32, 0, 35), 7, .8, "brass", 18, 6, (0, -25, 0)); k.tube([(32, 0, 35), (28, 0, 36)], .7, "brass", 6); [k.tube([(32, 0, 35), (32 + 6.4 * C_(a) * C_(25), 6.9 * S_(a), 35 + 6.4 * C_(a) * S_(25))], .5, "brass", 6) for a in (0, 120, 240)]
    k.tube([(x, 0, 30 + 9 * ((-58 - x) / 34) ** 2) for x in range(-58, -93, -6)], [14, 13, 10.5, 7.5, 4, .8], "white", 12); k.ring((58, 0, 22.5), 9.8, 1.2, "gilded", 18, 6, (0, 38, 0))
    k.hull([(x, s * w, z) for x, w in ((-80, 8), (-38, 30), (22, 31), (66, 8)) for s in (-1, 1) for z in (-10, 22)]); k.hull_box((58, 0, 62), (16, 14, 84))
# ---------------------------------------------------------------- giant chess: white, the dark side gets its color with tint
FOOT = [(14, 0), (14, 3), (12.5, 4.5), (13, 6), (11, 8.5)]
def piece(name, rows, h, more=None):
    def make(k): k.lathe(FOOT + rows, "white", 22); more and more(k); k.hull_cyl((0, 0, 0), 12, h, 8)
    model(name, budget=1400, sharp=42)(make)
NECK = lambda z, r=5.2: [(7.4, 13), (r + .6, z * .6), (r, z - 3), (r + 4.3, z - 1), (r + 4.3, z + 1), (r, z + 2.5)]
piece("chess_pawn", NECK(25) + [(5.5, 28.5), (8, 32), (8.4, 35.5), (7, 39.5), (4, 42), (0, 43)], 43)
piece("chess_rook", NECK(33, 7) + [(9.5, 41), (9.5, 44), (0, 44)], 50, lambda k: [k.box((7.4 * C_(a), 7.4 * S_(a), 46.5), (4.4, 5, 7), "white", .5, turn=(0, 0, a)) for a in range(0, 360, 60)])
piece("chess_bishop", NECK(38) + [(6.5, 42), (8, 47), (7, 53), (3.5, 59), (1.6, 61), (2.6, 63), (1.8, 65.4), (0, 66)], 66)
piece("chess_queen", NECK(44) + [(6, 50), (10, 60), (8, 61), (7.6, 62.5), (0, 65)], 68, lambda k: [k.ball((9 * C_(a), 9 * S_(a), 61.5), 1.9, "white", 8, 5) for a in range(0, 360, 45)] + [k.ball((0, 0, 67), 2.8, "white", 10, 6)])
piece("chess_king", NECK(47) + [(6, 53), (9.4, 63), (8.6, 65), (5, 68), (0, 69.5)], 78, lambda k: (k.box((0, 0, 73.5), (2.6, 2.6, 11), "white", .5), k.box((0, 0, 75), (2.4, 8.4, 2.6), "white", .5)))
def horse(k):
    O = [(-8, 12), (8, 12), (9, 20), (5, 28), (4.5, 33), (11, 30.5), (16.5, 30), (18.5, 33.5), (15.5, 39), (10, 45), (6, 51), (3.5, 57), (.5, 52), (-5, 47), (-9, 37), (-10, 24)]; k.plate(O, 10, "white", 2.2, turn=(90, 0, 0), seg=2).move(0, 5, 0); k.plate([(-11, 24), (-9.5, 24), (-8, 37), (-4, 46), (1, 52), (0, 55), (-6.5, 48.5), (-11.5, 38)], 4, "white", .8, turn=(90, 0, 0)).move(0, 2, 0); [k.ball((7.5, s * 5, 42), 1.2, "white", 8, 5) for s in (-1, 1)]
piece("chess_knight", [(10, 11), (10, 13), (0, 14)], 54, horse)
# ---------------------------------------------------------------- the terrace
def parasol(k, h=112, r=66):
    k.cyl((0, 0, 0), 15, 4, "marble", 24, 1); k.cyl((0, 0, 4), 8, 5, "marble", 20, 1.5); k.cyl((0, 0, 8), 1.5, h - 7, "walnut", 12); k.lathe([(2.2, 0), (3, 1.5), (1.2, 4), (1.8, 6), (0, 9)], "brass", 12, (0, 0, h - .5)); k.cyl((0, 0, h - 34), 2.8, 4, "brass", 12, .6); Z = lambda q: h - 22 * q ** 1.25
    for i in range(8):
        a, b = 45 * i, 45 * i + 45; P = lambda q, t, d=0: (r * q * C_(t), r * q * S_(t), Z(q) - d); k.loft([[P(q, a + .05), P(q, (a + b) / 2, 1.8 * q), P(q, b - .05), P(q, b - .05, .7), P(q, (a + b) / 2, 1.8 * q + .7), P(q, a + .05, .7)] for q in (.03, .35, .7, 1)], ("coral", "ivory")[i % 2])
        m = [(r * C_(t) * e, r * S_(t) * e) for e in (.992, .98) for t in (a + .2, (a + b) / 2, b - .2)]; O = [0, 1, 2, 5, 4, 3]; k.loft([[(*m[j], Z(1) - (1.8 if j in (1, 4) else 0) - d * (1.35 if j in (1, 4) else 1)) for j in O] for d in (-.3, 7)], ("coral", "ivory")[i % 2]); k.tube([(1.5 * C_(a), 1.5 * S_(a), h - 1.5), P(.35, a, 1.2), P(.7, a, 1.2), P(.985, a, 1.2)], .5, "walnut", 5); k.tube([(2 * C_(a), 2 * S_(a), h - 32), P(.45, a, 1.5)], .4, "walnut", 5)
    k.hull_cyl((0, 0, 0), 14, 9); k.hull_cyl((0, 0, 9), 3, h - 30)
def table(k, glass=False, bottle=False):
    k.lathe([(0, 29), (17.4, 29), (18, 29.6), (18, 30.4), (17.4, 31), (0, 31)], "marble", 30); k.lathe([(15, 28), (15.4, 29.1), (1.6, 29.1), (1.6, 27.5)], "iron_sea", 24); k.cyl((0, 0, 6), 1.5, 22.5, "iron_sea", 12); k.ball((0, 0, 15), 2.6, "iron_sea", 12, 6)
    for a in (30, 150, 270): k.tube([(0, 0, 9), (5 * C_(a), 5 * S_(a), 8), (10 * C_(a), 10 * S_(a), 3), (14 * C_(a), 14 * S_(a), .9)], [1.5, 1.3, 1.1, 1.2], "iron_sea", 8)
    for x, y in ((8, 5), (-9, 6)) if glass else (): k.lathe([(2, 31), (2, 31.4), (.3, 31.9), (.3, 35), (1.1, 36.5), (1.3, 41)], "glass_sea", 10, (x, y, 0))
    if bottle: k.lathe([(4.6, 31), (5.6, 38.8), (5.9, 39.6), (5.2, 39.6), (4.3, 31.6)], "steel", 18, (-3, -8, 0)); k.lathe([(1.9, 32), (1.9, 41), (.8, 45), (.8, 48.5), (1, 50)], "hedge", 12, (-3, -8, 0), (0, 12, 0)).move(0, 0, 1)
    k.hull_cyl((0, 0, 0), 15.5, 31)
def chair(k, x, y, a):
    """looks to the table in the middle when a = direction from the chair to the table"""
    def make():
        for s in (-1, 1): k.tube([(7.5, s * 7.5, 0), (6.5, s * 6.5, 10), (6, s * 6.2, 17.5)], .62, "iron_sea", 7); k.tube([(-9.5, s * 7, 0), (-7.5, s * 6.6, 12), (-7.4, s * 6.8, 19), (-9, s * 7, 30), (-10, s * 4.5, 35.6), (-10.3, 0, 37.2)], .62, "iron_sea", 7)
        k.ring((0, 0, 17.6), 8.6, .8, "iron_sea", 20, 6); k.cyl((0, 0, 17.2), 8.3, 1, "iron_sea", 20, .2); k.pillow((0, 0, 19.2), (16, 16, 3), "coral", n=16, rows=6); k.ring((-9, 0, 28), 4.4, .5, "iron_sea", 16, 5, (0, 82, 0)); k.tube([(-7.8, 0, 19), (-8.6, 0, 23.8)], .5, "iron_sea", 6); k.tube([(-9.6, 0, 32.2), (-10.2, 0, 37)], .5, "iron_sea", 6); [k.tube([(-9, s * 4.2, 28), (-8.8, s * 7, 28)], .5, "iron_sea", 6) for s in (-1, 1)]
    for p in k.group(make): p.turn(z=a).move(x, y, 0)
    k.hull_box((x, y, 9.5), (17, 17, 19), (0, 0, a)); k.hull_box((x - 9.5 * C_(a), y - 9.5 * S_(a), 28), (3, 15, 19), (0, 0, a))
@model("set_a", budget=9500, sharp=40)
def set_a(k): parasol(k); [p.move(0, 0, 0) for p in k.group(lambda: table_ring(k))]; [chair(k, 31 * C_(a), 31 * S_(a), a + 180 + t) for a, t in ((20, 0), (140, 12), (255, -8))]
def table_ring(k): k.lathe([(1.7, 29), (19.4, 29), (20, 29.6), (20, 30.4), (19.4, 31), (1.7, 31)], "marble", 30); k.lathe([(17, 28), (17.4, 29.1), (1.6, 29.1), (1.6, 27)], "iron_sea", 24); k.cyl((0, 0, 8.5), 2.6, 20, "iron_sea", 14, .5); [k.lathe([(2, 31), (2, 31.4), (.3, 31.9), (.3, 35), (1.1, 36.5), (1.3, 41)], "glass_sea", 10, (x, y, 0)) for x, y in ((11, 5), (-9, 8))]; k.hull_cyl((0, 0, 9), 17, 22)
@model("set_b", budget=6000, sharp=40)
def set_b(k): table(k, True, True); chair(k, -28, 4, -8); chair(k, 34, -16, 118)
@model("vase", budget=3200, sharp=42)
def vase(k):
    """stone urn with coral flowers, for posts"""
    k.box((0, 0, 1), (11, 11, 2), "white", .4); k.lathe([(5, 2), (4.6, 3), (2.6, 4.5), (2.6, 6.5), (5, 8), (8.4, 11.5), (9.6, 16), (9.4, 19), (11.4, 21), (11.6, 22.6), (10, 22.6)], "white", 22); n = len(k.parts); flowers(k, 14, 14, 11, 20.5, 30, ("coral", "coral", "rose"), more=90)
@model("bed", budget=4200, sharp=42)
def bed(k): flowers(k, 46, 15, 15, -2, 62, ("coral", "rose", "ivory", "coral"), more=210)
@model("lamp", budget=2200, sharp=40)
def lamp(k):
    """lamp post, 148 high, one globe. Its light stands at 138"""
    k.lathe([(9, 0), (9, 3), (7.5, 5), (7, 14), (4.5, 17), (4, 24), (2.8, 27), (2.2, 70), (2, 120), (3.2, 122), (3.2, 124), (2, 126), (5, 129), (5.4, 131)], "iron_sea", 16); k.ball((0, 0, 138), 8.4, "lit_soft", 18, 10); k.lathe([(6, 143.6), (6.2, 144.8), (3, 147), (1, 148.5), (1.4, 150), (0, 152)], "iron_sea", 14); [k.tube([(0, s * 1.6, 112), (0, s * 8, 113), (0, s * 11, 117), (0, s * 8, 120), (0, s * 6.5, 117)], .6, "iron_sea", 6) for s in (-1, 1)]; k.hull_cyl((0, 0, 0), 8, 24); k.hull_cyl((0, 0, 24), 3, 120)
def flag(mat):
    def make(k):
        k.cyl((0, 0, 0), 6, 8, "marble", 16, 1); k.cyl((0, 0, 7), 2, 273, "iron_white", 10, r2=1.2); k.ball((0, 0, 282), 3, "gilded", 10, 6); wave = lambda x, z: 5.5 * math.sin(x * .085 + z * .02) * min(1, x / 20); k.loft([[(x, wave(x, z) + d, z - x * .09) for d, z in ((-.25, 270), (-.25, 246), (-.25, 222), (.25, 222), (.25, 246), (.25, 270))] for x in range(0, 91, 6)], mat); [k.ring((0, 0, z), 2, .5, "iron", 10, 5) for z in (224, 246, 268)]; k.hull_cyl((0, 0, 0), 4, 280)
    return make
model("flag_coral", budget=1000, sharp=50)(flag("velvet_coral")); model("flag_sea", budget=1000, sharp=50)(flag("velvet_sea"))
# ---------------------------------------------------------------- water and trees
@model("lilies", budget=2600, sharp=45)
def lilies(k):
    """a patch 150 wide"""
    put = []
    for i in range(60):
        r = k.R.uniform(7, 15); a, q = k.R.uniform(0, 6.28), 68 * math.sqrt(k.R.random()); x, y = q * math.cos(a), q * math.sin(a)
        if len(put) > 24 or any(math.hypot(x - u, y - v) < r + s + .4 for u, v, s in put): continue
        put.append((x, y, r)); t = k.R.uniform(0, 360); k.plate([(0, 0)] + [(r * C_(t + 14 + 332 * j / 13), r * S_(t + 14 + 332 * j / 13)) for j in range(14)], .7, "lake_pad", at=(x, y, -.2))
        if i % 4 == 0 and r > 9:
            for n, e, c, m in ((8, 5.6, 28, "ivory"), (6, 4, 58, "rose")):
                for j in range(n): b = 360 * j / n + 15; d = (C_(b), S_(b)); k.loft([[(x + 2, y, .6)], *[[(x + 2 + d[0] * e * u * C_(c) - d[1] * w * s, y + d[1] * e * u * C_(c) + d[0] * w * s, .6 + e * u * S_(c) + z) for s, z in ((-1, .3), (0, 0), (1, .3), (0, .35))] for u, w in ((.35, 1), (.7, 1.1))], [(x + 2 + d[0] * e * C_(c), y + d[1] * e * C_(c), .9 + e * S_(c))]], m)
            k.ball((x + 2, y, 2), 1.1, "ochre", 7, 4)
@model("reeds", budget=2600, sharp=60)
def reeds(k):
    """a clump 56 wide, 50 to 90 high, from 14 under the water"""
    for i in range(64):
        a, q = k.R.uniform(0, 6.28), 24 * math.sqrt(k.R.random()); x, y = 1.1 * q * math.cos(a), q * math.sin(a); h = k.R.uniform(42, 84); b = k.R.uniform(0, 6.28); l = h * k.R.uniform(.05, .3); d = (math.cos(b), math.sin(b)); w = k.R.uniform(.7, 1.3)
        k.loft([*[[(x + d[0] * l * t * t - d[1] * w * s * (1 - t * .5), y + d[1] * l * t * t + d[0] * w * s * (1 - t * .5), -14 + (h + 14) * t + e) for s, e in ((-1, 0), (1, 0), (0, .9))] for t in (0, .4, .75)], [(x + d[0] * l, y + d[1] * l, h)]], "lake_leaf")
        if i % 9 == 0: k.tube([(x, y, -14), (x, y + 1, h + 6), (x, y + 1.4, h + 16)], .35, "lake_leaf", 4); k.cyl((x, y + 1.2, h + 3), 1.5, 10, "walnut", 8, .8)
for i, (nm, sz, m) in enumerate((("stone_a", (1, .8, .55), "rock"), ("stone_b", (.9, 1, .75), "rock"), ("stone_c", (1.2, .7, .4), "rock_moss"))):
    def make(k, sz=sz, m=m, i=i): k.R.seed(i + 3); lump(k, (0, 0, 20 * sz[2] * .55), 20, m, .5, sz, 12, 8); k.hull([(18 * sz[0] * r * math.cos(t * math.pi / 4), 18 * sz[1] * r * math.sin(t * math.pi / 4), sz[2] * (11 + 18 * h)) for h, r in ((-.8, .6), (0, 1), (.85, .52)) for t in range(8)])
    model(nm, budget=300, sharp=70)(make)
def tree(leaf, blossoms=None, n=1150, seed=1):
    """a broad crown on a forked trunk, 330 high. The leaves are real shapes, no pictures"""
    def make(k):
        R = k.R; R.seed(seed); T = [(0, 0, -8), (3, 2, 50), (-3, 4, 105), (2, 0, 150)]; k.tube(curve(T, 8), [15, 11, 9.5, 9, 8.5, 8.2, 8, 8, 7.5], "bark", 10); B = [(0, 0, 262, 74), *[(86 * C_(a) * q, 86 * S_(a) * q, z, r) for a, q, z, r in ((10, 1, 205, 62), (80, .9, 222, 60), (150, 1.05, 200, 64), (215, .9, 226, 62), (290, 1, 208, 62))], (30, -30, 180, 50), (-36, 30, 182, 50)]
        for x, y, z, r in B[:6]: k.tube(curve([(0, 0, 118), (x * .35, y * .35, 150), (x * .85, y * .85, z - 8)], 5), [7, 6, 5, 4, 3, 2], "bark", 7)
        for x, y, z, r in B: lump(k, (x, y, z), r * .8, leaf, .3, (1, 1, .74), 10, 7)
        def where():
            x, y, z, r = R.choice(B); d = Vector((R.gauss(0, 1), R.gauss(0, 1), R.gauss(.25, .9))).normalized(); return (x + d.x * r * .8, y + d.y * r * .8, z + d.z * r * .6), d + Vector((R.uniform(-.6, .6), R.uniform(-.6, .6), R.uniform(-.6, .3)))
        leaves(k, n, where, 20, leaf); blossoms and leaves(k, n // 2, where, 17, blossoms); k.hull_cyl((0, 0, 0), 11, 130)
    return make
model("tree_a", budget=12000, sharp=60)(tree("lake_leaf")); model("tree_b", budget=12000, sharp=60)(tree("lake_leaf", seed=4, n=1100)); model("jacaranda", budget=12000, sharp=60)(tree("lake_lilac", None, 1150, 2))
