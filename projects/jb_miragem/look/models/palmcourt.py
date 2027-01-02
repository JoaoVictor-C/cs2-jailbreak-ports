"""Own models of the Palm Court and the winter garden. Runs in Blender (models_build.py palmcourt).
The iron palms: a post (290 high) or a corbel carries a crown of iron leaves. Every crown is made for its two bays, so that its side leaves meet the leaves of the neighbour in the middle: together they draw the arches of the court."""
import math
import bmesh
from mathutils import Vector
from kit import *
WHITE, H, OUT = "iron_white", 213, 15        # H = from the collar (290) to the iron of the roof, OUT = axis of a post in front of the wall
CROWNS = [(70, 127), (70, 70), (103, 70), (95, 103), (90, 104), (90, 90), (122, 90), (100, 80), (80, 165), (165, 120), (76, 85), (66, 76), (71, 66), (53, 71), (56, 53)]; CORNERS = [(85, 100), (120, 122), (104, 95), (127, 56)]        # (reach to the left, to the right)
def leaves(k, L, mat, thick=.5):
    """many iron leaves as one part: (foot, tip, side, half width)"""
    bm = bmesh.new()
    for a, b, s, w in L:
        d = b - a; s = (s - d * (s.dot(d) / d.length_squared)).normalized() * w; n = s.cross(d).normalized() * thick; n = n if n.z > 0 else -n; m = a + d * .42; v = [bm.verts.new(p) for p in (a, m + s, b, m - s, m + n * 2.2, m - n)]
        for i in range(4): bm.faces.new((v[i], v[(i + 1) % 4], v[4])); bm.faces.new((v[(i + 1) % 4], v[i], v[5]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); return k.add(bm, mat)
def crown(k, left, right, corner=False, front=205):
    """left, right = how far the side leaves reach. The tips of the others stand on the line between two bays"""
    ALL = []; wall = 45 if corner else 90
    for a in (-45, -23, 0, 23, 45) if corner else (-90, -60, -30, 0, 30, 60, 90):
        R = min([front] + [l / c for l, e in ((left, wall), (right, -wall)) for c in [math.cos(math.radians(a - e))] if c > .05]); s = math.sin(math.radians(a)); u = Vector((math.cos(math.radians(a)), s, 0)); w = Vector((-s, u.x, 0)); flat = abs(a) == wall
        at = lambda t: u * (3 + (R - 3) * (1 - math.cos(t * math.pi / 2)) ** .92) + Vector((0, 0, H * math.sin(t * math.pi / 2)))
        k.tube([at(i / 13) for i in range(14)], [2.3 - 1.5 * i / 13 for i in range(14)], WHITE, 6); long = sum((at((i + 1) / 40) - at(i / 40)).length for i in range(40)); n = int(long / (13 if not flat else 11)); big = (17 if flat else min(37, 15 + R * .12))
        for i in range(int(n * .24), n + 1):
            t = i / n; p = at(min(t, .995)); d = (at(min(1, t + .01)) - at(t - .01)).normalized(); q = (t - .2) / .8; l = big * (.35 + .65 * math.sin(math.pi * min(1, .12 + .8 * q)))
            for e in (-1, 1):
                x = (w if not flat else d.cross(w).normalized()) * e        # the leaves on the wall lie flat on it
                if flat and x.z < 0: l *= .8
                v = (d * .62 + x * .78 - (Vector((0, 0, .16)) if not flat else Vector())).normalized(); ALL.append((p, p + v * l, d.cross(v).cross(v), l * .11 + .5))
        ALL.append((at(.97), at(1) + (at(1) - at(.97)).normalized() * 5, w, 1.8))
    leaves(k, ALL, WHITE)
    k.lathe([(4.5, -3), (6.2, 0), (8.2, 9), (8.8, 11), (7.6, 12), (3.5, 15), (.01, 15.5)], WHITE, 18)
    L = []        # short leaves around the collar
    for i in range(9): a = math.radians(-100 + 25 * i); u = Vector((math.cos(a), math.sin(a), 0)); L += [(u * 5 + Vector((0, 0, 4)), u * (17 if i % 2 else 13) + Vector((0, 0, 25 if i % 2 else 19)), Vector((-u.y, u.x, 0)), 2.6)]
    leaves(k, L, WHITE)
for L_, R_ in CROWNS: model(f"palmcourt_crown_{L_}_{R_}", budget=5200, sharp=30)(lambda k, l=L_, r=R_: crown(k, l, r))
for L_, R_ in CORNERS: model(f"palmcourt_corner_{L_}_{R_}", budget=5200, sharp=30)(lambda k, l=L_, r=R_: crown(k, l, r, True))
def collar(k, z): k.lathe([(5, z - 9), (6.6, z - 8), (7.2, z - 5.5), (6.6, z - 3), (5.6, z - 2.2), (5.2, z)], "brass", 20)
@model("palmcourt_post", budget=1800, sharp=35)
def post(k):
    """cast iron post, 290 high, its axis 15 in front of the wall, a strap ties it to the wall"""
    k.lathe([(11.5, 0), (11.5, 9), (10, 11), (9.2, 12), (9.8, 14.5), (9, 17), (7.4, 19), (7, 24)], WHITE, 8, a0=22.5); k.fluted((0, 0, 24), 6.6, 74, WHITE, 10, .12, .96); k.lathe([(6.4, 97), (7.6, 98.5), (8, 101), (7.4, 104), (5.8, 106), (5.4, 110), (4.9, 200), (4.8, 284)], WHITE, 16); k.lathe([(7.95, 99.6), (8.5, 100.2), (8.5, 101.8), (7.95, 102.4)], "brass", 20); collar(k, 290)
    for z in (190,): k.ring((0, 0, z), 5.6, 1, WHITE, 16, 8); k.box((-10, 0, z), (9.6, 2.4, 2), WHITE, .3); k.box((-14.5, 0, z), (1.2, 8, 8), WHITE, .3)
    k.hull_cyl((0, 0, 0), 9, 290)
@model("palmcourt_corbel", budget=1800, sharp=35)
def corbel(k):
    """carries a crown where a door is below. Origin like the post: on the floor, axis 15 in front of the wall"""
    k.box((-14.2, 0, 265), (1.8, 11.5, 48), WHITE, .6); k.box((-14, 0, 290), (2.6, 14, 4), WHITE, .6); k.box((-14, 0, 241.5), (2.6, 9, 3), WHITE, .6)
    k.tube(curve([(-13.5, 0, 246), (-9, 0, 246.5), (-3, 0, 254), (-1, 0, 266), (0, 0, 283)], 14), [1.6, 2, 2.4, 2.8, 3, 3.2, 3.4, 3.6, 3.8, 4, 4.2, 4.4, 4.6, 4.8, 5], WHITE, 10)
    k.tube(curve([(-13.5, 0, 280), (-9, 0, 281), (-7, 0, 276), (-9.5, 0, 272.5), (-11.5, 0, 275)], 16), 1.1, WHITE, 8); k.ball((-1.5, 0, 259), 1.2, WHITE); collar(k, 290)
    k.ball((-9.2, 0, 246), 2.3, "brass", 12, 8)
def cushion(k, at, size, mat, turn=(0, 0, 0)): return k.pillow(at, size, mat, turn, 24, 8, .3)
@model("palmcourt_sofa", budget=6000, sharp=45)
def sofa(k):
    """rattan sofa with sea green cushions, 120 long, 40 deep, back 38 high, looks to +x"""
    C = "oak"; L, D = 58, 18.5
    for y in (-L, L):
        k.tube(curve([(-D, y * .985, 0), (-D - .6, y, 18), (-D, y, 30), (-D + 2, y * .99, 37)], 12), 1.3, C, 8); k.tube([(D, y, 0), (D, y, 25)], 1.3, C, 8); k.tube(curve([(-D, y, 30), (-6, y * 1.005, 27.4), (D - 3, y * 1.01, 26.6), (D + .8, y * 1.005, 24), (D, y, 20)], 16), 1.5, C, 8)
        for i in range(6): x = -D + 4.6 + i * 5.6; k.tube([(x, y, 10.5), (x, y, 27.2)], .5, C, 6)
    for y in (-19.5, 19.5): k.tube([(D, y, 0), (D, y, 11.5)], 1.2, C, 8); k.tube([(-D, y, 0), (-D, y, 11.5)], 1.2, C, 8)
    for x in (-D, D): k.tube([(x, -L, 11), (x, L, 11)], 1.3, C, 8); k.tube([(x, -L, 4.6), (x, L, 4.6)], .7, C, 6)
    for y in (-L, L): k.tube([(-D, y, 11), (D, y, 11)], 1.2, C, 8); k.tube([(-D, y, 4.6), (D, y, 4.6)], .7, C, 6)
    k.box((0, 0, 11), (2 * D, 2 * L, 1.2), C); top = curve([(-D + 2, -L * .99, 37), (-D + 1, -L * .5, 37.6), (-D + .6, 0, 38.6), (-D + 1, L * .5, 37.6), (-D + 2, L * .99, 37)], 24); k.tube(top, 1.5, C, 8)
    for i in range(1, 24): p = top[i]; k.tube([(-D, p.y, 11), (p.x, p.y, p.z)], .5, C, 5)
    for i in range(3): y = (i - 1) * 38; cushion(k, (1.5, y, 15.2), (35, 37.4, 7.4), "velvet_sea"); cushion(k, (-11.4, y * .98, 25.4), (7, 35, 17), "velvet_sea", (0, -9, (-1.5, 1, 2)[i]))
    cushion(k, (-5.6, 44, 23.8), (5.2, 14.5, 14), "coral", (8, -20, -14))
@model("palmcourt_peacock", budget=6000, sharp=45)
def peacock(k):
    """the famous rattan chair with the round high back, looks to +x. 40 wide, 58 high"""
    C = "oak"; n = 28; Z = 15; k.lathe([(13.5, 0), (14.2, .6), (13.8, 2), (10.5, 7), (10.2, 9), (14.5, Z - 1.5), (15.6, Z - .4), (15.2, Z + .6)], C, 28, at=(1, 0, 0)); [k.ring((1, 0, z), r, .8, C, 28, 6) for z, r in ((1, 14), (8, 10.4), (Z, 15.6))]; cushion(k, (1.5, 0, Z + 2.2), (27, 27, 5), "velvet_sea")
    lean = lambda y, z: -13 - (z - Z) * .14 + abs(y) ** 2 * .012; R = [(19.5 * math.sin(a) * (1 if abs(a) < 2.2 else 1), 39 - 0 + 19 * math.cos(a)) for a in [math.radians(-142 + 284 * i / n) for i in range(n + 1)]]; rim = [(lean(y, z), y, z) for y, z in R]; k.tube(rim, 1.3, C, 8); k.tube([(x + .2, y * .8, 39 + (z - 39) * .8) for x, y, z in rim], .7, C, 6); k.tube([(x + .3, y * .36, 32 + (z - 39) * .34) for x, y, z in rim], .7, C, 6)
    for i in range(1, n, 1): x, y, z = rim[i]; j = i - n / 2; k.tube(curve([(-12.6, j * .96, Z), (-13.6, j * 1.16, 29 + (z - 39) * .18), (x, y, z)], 5), .4, C, 5)
    for s in (-1, 1): a = rim[0 if s < 0 else -1]; k.tube(curve([a, (-9, s * 16.4, 24.5), (2, s * 17.6, 25), (11, s * 15.5, 23), (12.5, s * 9.5, Z + .4)], 14), 1.2, C, 8); [k.tube([(x, s * 14.3, Z), (x + .6, s * 17.2, 24.4)], .45, C, 5) for x in (-6, -1, 4)]
    k.hull_cyl((1, 0, 0), 15, 18); k.hull_box((-14, 0, 36), (5, 36, 40))
@model("palmcourt_pot", budget=1500, sharp=40)
def pot(k):
    """glazed jardiniere for the big palms, earth 23 high"""
    k.lathe([(19, 0), (20, 1), (19.6, 2.6), (18.4, 3.6), (21, 7), (25.6, 14), (27.4, 20), (27.2, 22.6), (28.6, 23.4), (29.2, 25), (28.4, 26.2), (26.2, 26.2), (25.4, 24.8), (25, 22.5), (.01, 23)], "porcelain", 36); k.lathe([(24, 22.7), (16, 24), (.01, 24.4)], "earth", 24); k.lathe([(25.3, 13), (26.3, 13.4), (27.6, 17.4), (27.5, 19.3), (26.6, 19.6)], "azulejo_sea", 36)
@model("palmcourt_piano", budget=6000, sharp=40)
def piano(k):
    """grand piano, 58 wide, 66 long, lid open. The pianist sits at +x"""
    W = "black"; y0, y1 = -29, 29; side = curve([(-36, 14, 0), (-37, 21, 0), (-33, 27.5, 0), (-26, 29, 0)], 8); wave = curve([(20, -29, 0), (2, -28.4, 0), (-11, -19, 0), (-20, -6, 0), (-29, 4, 0), (-35.4, 11, 0), (-36, 14, 0)], 22); body = [(p.x, p.y) for p in wave] + [(p.x, p.y) for p in side[1:]] + [(20, 29)]; c = (-6, 7); inner = [(c[0] + (x - c[0]) * .94, c[1] + (y - c[1]) * .94) for x, y in body]
    k.plate(body[::-1], 11, W, .5, at=(0, 0, 27)); k.plate(inner[::-1], .6, "gilded", 0, at=(0, 0, 37.9)); k.box((26, 0, 27.6), (13, 58, 3.4), W, .5)        # case, iron frame, key bed
    for s in (-1, 1): k.box((25.6, s * 27.2, 32.2), (12.6, 3.4, 7), W, .8); 
    k.box((27.2, 0, 30), (8.4, 50.8, 1.6), "porcelain", .2); [k.box((24.6, -24.6 + i * 1.44 * 1.0 + .7, 31.1), (4.6, .75, 1), W, .1) for i in range(35) if i % 7 not in (2, 6)]; k.box((21.4, 0, 33.6), (1.6, 51, 8), W, .4); k.box((32.1, 0, 29.9), (.9, 51, 1.8), W, .3)
    for i in range(26): y = -25 + i * 2; x0 = 18; x1 = next((p[0] for p in inner[:23] if p[1] > y), -36) + 2; (k.box(((x0 + x1) / 2, y, 38.9), (x0 - x1, .14, .14), "brass") if x0 - x1 > 6 else None)
    lid = k.plate(body[::-1], .9, W, .3, at=(0, -29, .2)); lid.turn(x=-33).move(0, 29.4, 38.6) if False else lid.move(0, 58, 0); lid.m = Matrix.Translation((0, 29.6, 38.4)) @ rot(x=-34) @ Matrix.Translation((0, -29.2, 0)) if False else Matrix.Translation((0, 29.2, 38.3)) @ rot(x=-34) @ Matrix.Translation((0, -29.2, 0))
    a = math.radians(34); k.tube([(6, -25, 37), (6, 29.2 - 50 * math.cos(a), 38.3 + 50 * math.sin(a) + .3)], .5, W, 8)        # the stick that holds the lid
    n = len(k.parts); k.box((0, 0, 5.4), (.7, 30, 10.4), W, .3); k.box((1, 0, .7), (2.6, 30, .8), W, .3); [p.turn(y=-14).move(17.4, 0, 38) for p in k.parts[n:]]; [k.box((18.6 - .12 * i, y, 44.6), (.16, 8.6, 11), "paper", turn=(0, -14, t)) for i, (y, t) in enumerate(((-4.6, 1), (4.8, -1)))]
    for x, y in ((21, -24), (21, 24), (-27, 17)): k.lathe([(1.4, 2), (1.9, 3), (1.5, 5), (2.5, 18), (3.4, 25), (3.4, 27.4)], W, 12, (x, y, 0)); k.cyl((x, y - .7, 1.2), 1.2, 1.4, "brass", 12, .1, (-90, 0, 0)); k.cyl((x, y, 1.6), .8, 1, "brass", 10)
    for s in (-1, 1): k.tube([(19, s * 3, 5), (19, s * 3.4, 27.2)], .7, W, 8); k.box((20.6, s * 2.2, 3.3), (5.6, 1.2, .5), "brass", .15)
    k.box((19, 0, 4), (3.4, 9, 2.6), W, .5); k.hull([(x, y, z) for x, y in body[::3] + [(20, 29), (32, -29), (32, 29)] for z in (0, 39)])
@model("palmcourt_stool", budget=900, sharp=40)
def stool(k):
    k.pillow((0, 0, 17.6), (14.4, 26.4, 4.6), "velvet_sea", (0, 0, 0), 24, 6, .25); k.box((0, 0, 15.2), (14, 26, 3), "black", .4); [k.tube([(x * 5.6, y * 11.4, 14.6), (x * 6.4, y * 12.2, 0)], [1.1, .8], "black", 8) for x in (-1, 1) for y in (-1, 1)]; k.hull_box((0, 0, 10), (14, 26, 20))
@model("palmcourt_clock", budget=3000, sharp=40)
def clock(k):
    """the clock over the garden door, 76 across, back at x 0, middle at the origin. It stopped at 3:40, when the police came"""
    T = (0, 90, 0); k.lathe([(36, 0), (38, 1), (38, 2.4), (35, 4.4), (32.5, 4.8), (31.5, 3.4), (31.5, 1.6), (.01, 1.7)], "brass", 48, turn=T); k.lathe([(31.4, 1.4), (31.4, 2.2), (.01, 2.2)], "porcelain", 48, turn=T); k.ring((2.3, 0, 0), 22, .35, "brass", 48, 6, T)
    for i in range(12): a = math.radians(30 * i); k.box((2.5, 26.6 * math.sin(a), 26.6 * math.cos(a)), (.7, 1.6 if i % 3 else 2.6, 6.4), "marble_sea", turn=(-30 * i, 0, 0))
    for deg, l, w in ((-110, 15, 2), (-240, 23, 1.4)): n = len(k.parts); k.loft([[(0, 0, -4)], [(0, -w, 2), (.3, 0, 2), (0, w, 2), (-.3, 0, 2)], [(0, -w * .7, l * .7), (.25, 0, l * .7), (0, w * .7, l * .7), (-.25, 0, l * .7)], [(0, 0, l)]], "ink"); [p.turn(x=deg).move(3.1 if l < 20 else 3.7, 0, 0) for p in k.parts[n:]]        # clockwise for the reader, who looks to -x
    k.lathe([(1.6, 2), (1.6, 4.2), (.01, 4.8)], "brass", 14, turn=T)
@model("palmcourt_globe", budget=1500, sharp=40)
def globe(k):
    """two glass globes on a brass branch. Origin = axis of a post, the arms go to both sides (y)"""
    k.lathe([(5.2, -3), (7, -2.4), (7, 2.4), (5.2, 3)], "brass", 20)
    for s in (-1, 1): k.tube(curve([(2, s * 4, 0), (4, s * 9, -4), (5, s * 15, -2), (5, s * 16.5, 4), (5, s * 16.5, 7)], 14), .8, "brass", 8); k.lathe([(1, 6), (3, 7), (3.4, 8.4), (2.4, 9)], "brass", 16, (5, s * 16.5, 0)); k.ball((5, s * 16.5, 13.8), 5.6, "lit_soft", 20, 12); k.ball((4.4, s * 9.5, -4), 1.1, "brass", 10, 6)
@model("palmcourt_table", budget=1500, sharp=40)
def table(k):
    """garden table: marble top 32 across, 30 high, sea green cast iron foot"""
    k.lathe([(15.2, 28.4), (16, 28.8), (16, 29.6), (15.6, 30), (.01, 30)], "marble", 32); k.lathe([(13.8, 27.2), (14.6, 27.4), (14.6, 28.5), (13.8, 28.6)], "iron_sea", 28); k.lathe([(1.6, 7), (2.4, 9), (1.3, 12), (1.2, 20), (2.2, 23), (5, 27), (5, 28.4)], "iron_sea", 14)
    for i in range(3): n = len(k.parts); k.tube(curve([(1, 0, 10), (5, 0, 11), (9, 0, 5), (12.6, 0, 1)], 12), [1.4 - .04 * i_ for i_ in range(13)], "iron_sea", 8); k.ball((13, 0, 1), 1.2, "iron_sea", 10, 6); k.tube(curve([(1.8, 0, 22), (7, 0, 22), (11, 0, 27.6)], 8), .6, "iron_sea", 6); [p.turn(z=120 * i + 20) for p in k.parts[n:]]
    k.hull_cyl((0, 0, 0), 15, 30)
@model("palmcourt_chair", budget=2500, sharp=40)
def chair(k):
    """garden chair of sea green iron with a round seat, looks to +x, seat 18 high"""
    M = "iron_sea"; k.ring((0, 0, 17), 8.6, .7, M, 28, 8); k.pillow((0, 0, 17.8), (16.4, 16.4, 2.6), "linen", (0, 0, 0), 24, 6, .98)
    for a in (38, 142, 218, 322): c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); k.tube(curve([(8.4 * c, 8.4 * s, 17), (8 * c, 8 * s, 9), (9.8 * c, 9.8 * s, 0)], 8), .6, M, 8); k.tube([(8.1 * c, 8.1 * s, 8), (0, 0, 8)], .35, M, 6)
    arc_ = curve([(-6.6, -5.4, 17), (-9, -7.6, 26), (-10.4, -6.4, 33), (-11, 0, 36.4), (-10.4, 6.4, 33), (-9, 7.6, 26), (-6.6, 5.4, 17)], 24); k.tube(arc_, .65, M, 8); k.tube(curve([(-8.6, 0, 17), (-9.6, 0, 26), (-11, 0, 36.2)], 6), .4, M, 6)
    for s in (-1, 1): k.tube(curve([(-9.7, s * .2, 27), (-10.4, s * 2.6, 32.5), (-10.6, s * 4.8, 30.4), (-9.8, s * 3.6, 27.4), (-9.2, s * 1.2, 24), (-8.9, s * 4.4, 21), (-7.9, s * 6.2, 20.6)], 18), .38, M, 6)
    k.hull_cyl((0, 0, 0), 9, 18); k.hull_box((-9.6, 0, 27), (2, 15, 18))
@model("palmcourt_trough", budget=2500, sharp=40)
def trough(k):
    """plant box of iron, 72 long, 18 deep, 22 high, earth 19 high. Looks to +x, its back at x -9"""
    M = "iron_sea"; k.box((0, 0, 11.5), (16.4, 70.4, 15), M, .5); k.box((0, 0, 19.6), (18, 72, 2), M, .6); k.box((0, 0, 20.4), (15, 69, 1.2), "earth"); k.box((0, 0, 4.4), (17.4, 71.4, 1.6), M, .5)
    for i in range(6): y = (i - 2.5) * 11.6; k.ring((8.3, y, 11.6), 4.6, .55, "brass", 20, 6, (0, 90, 0)); k.ball((8.4, y, 11.6), 1, "brass", 8, 6)
    for x in (-7.2, 7.2):
        for y in (-34, 34): k.lathe([(.9, 0), (1.5, .8), (1, 2), (1.6, 4)], "brass", 10, (x, y, 0))
    k.hull_box((0, 0, 10.5), (18, 72, 21))
@model("palmcourt_basin", budget=4000, sharp=40)
def basin(k):
    """wall fountain: a half shell on a foot, water, and a small upper shell. Wall at x 0, 84 wide, looks to +x"""
    def half(rows, mat, at, sq=1.):
        n = 20; k.loft([[(r * math.cos(a) * sq, r * math.sin(a), z) for r, z in rows] for a in [math.radians(-90 + 180 * i / n) for i in range(n + 1)]], mat, at)
    half([(0, 0), (40, 0), (41, 1), (41, 4), (37, 6), (36, 17), (39, 20), (41.5, 20.8), (41.5, 23.6), (40, 24.4), (36.6, 24.4), (35.6, 23.4), (34, 9), (0, 8)], "marble_sea", (0, 0, 0)); half([(0, 9), (34.2, 9.4), (35.2, 20), (0, 20)], "water_pool", (.3, 0, 0))
    half([(0, 52), (2, 52), (5, 53.5), (12, 57), (16, 61.4), (16.8, 62.6), (15.6, 62.8), (11, 59.8), (0, 58.6)], "marble", (0, 0, 0)); half([(0, 58), (11.4, 59), (14.6, 61.6), (0, 61.6)], "water_pool", (.3, 0, 0)); half([(0, 44), (1, 44), (3, 47), (2.2, 50), (4.6, 53.4), (0, 53.6)], "marble", (.15, 0, 0))
    k.tube(curve([(6, 0, 86.4), (8, 0, 85), (9.4, 0, 78), (9.8, 0, 61.5)], 12), [.55] * 6 + [.7] * 7, "porcelain", 8)        # the water from the mouth of the lion
    for y in (-7.4, 7.4): k.tube(curve([(15.6, y, 62.4), (18, y * 1.1, 60), (19, y * 1.15, 48), (19.4, y * 1.2, 20)], 12), [.3] * 5 + [.5] * 8, "porcelain", 6)
    k.hull([(x, y, z) for z in (0, 24) for x, y in [(41 * math.cos(math.radians(a)), 41 * math.sin(math.radians(a))) for a in range(-90, 91, 30)]])
