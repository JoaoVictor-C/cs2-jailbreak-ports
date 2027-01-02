"""The gray map as geometry: spaces that are cut out of solid masses, stairs, doors, secrets, and a runner that walks everything.    python gray.py  -> checks and seconds on foot (about half a minute)
Same way of working as the first hotel: outer shells + masses - inner spaces, in layers between all heights."""
import math, sys, time
import numpy as np, shapely, shapely.affinity
from shapely.geometry import Polygon as P, Point, LineString, box; from shapely.ops import unary_union as U
from layout import *
T = 16; MITRE = dict(join_style=2, mitre_limit=3); pl = lambda k: P(PLACES[k][1])
SPACE, MASS, OPEN, SOLID, GLASS, GATE, CELL, LID, TEXT, SIGN, PRESS, PAINT, FLIGHTS, CLIPS, LAMP, PROP = ([] for _ in range(16))
def space(n, p, z, top, c="wall", lamp=True): SPACE.append(dict(n=n, p=p, z=z, top=top, c=c, lamp=lamp)); return p
def hole(x0, y0, x1, y1, z0, z1): OPEN.append((box(x0, y0, x1, y1), z0, z1))
def way(x0, y0, x1, y1, z0, z1): space("WAY", box(x0, y0, x1, y1), z0, z1, "cellar", lamp=False)        # a short corridor between two rooms, with its own floor and walls
def pane(p, z0, z1): OPEN.append((p, z0, z1)); GLASS.append((p, z0, z1))
def block(x0, y0, x1, y1, z0, z1, c="wood"): SOLID.append((box(x0, y0, x1, y1), z0, z1, c))
def parts(p): return [q for q in getattr(p, "geoms", [p]) if q.geom_type == "Polygon" and q.area > 30]
def quad(a, u, L, w): n = (-u[1], u[0]); return P([a, (a[0] + u[0] * L, a[1] + u[1] * L), (a[0] + u[0] * L + n[0] * w, a[1] + u[1] * L + n[1] * w), (a[0] + n[0] * w, a[1] + n[1] * w)])
def stair(a, u, w, z0, z1, tread=14, deep=None, c="step"):
    """a flight from height z0 at point a along u to z1. w = width to the LEFT of u. deep = where its body ends below (None = 16 under every step)"""
    n = math.ceil(abs(z1 - z0) / 8); h = (z1 - z0) / n; n -= z1 < z0        # down: the last step is the floor itself
    for i in range(n): t = z0 + h * (i + 1); SOLID.append((quad((a[0] + u[0] * tread * i, a[1] + u[1] * tread * i), u, tread, w), t - 24 if deep is None else deep, t, c))
    m = (a[0] - u[1] * w / 2, a[1] + u[0] * w / 2); FLIGHTS.append((m, (m[0] + u[0] * tread * n, m[1] + u[1] * tread * n), z0, z1)); return (a[0] + u[0] * tread * n, a[1] + u[1] * tread * n), n * tread
def tunnel(n, a, u, w, z0, z1, cap=1e9, head=150, tread=14):
    """a way down through the rock: first a tall slot, then the steps and the rock above the heads fill it again. cap = height of the ground above"""
    k = math.ceil((z0 - z1) / 8); h = (z0 - z1) / k; L = k * tread; cut = min(k, max(0, math.ceil((z0 + head - cap) / h))) if z0 + head > cap else 0
    if cut: space(n, quad(a, u, cut * tread, w), z1, z0 + head, "staff", lamp=False)
    b = (a[0] + u[0] * cut * tread, a[1] + u[1] * cut * tread); space(n, quad(b, u, L - cut * tread, w), z1, min(z0 + head, cap if cap < 1e8 else z0 + head), "staff", lamp=False)
    for i in range(k): SOLID.append((quad((a[0] + u[0] * tread * i, a[1] + u[1] * tread * i), u, tread, w), z1, z0 - h * (i + 1), "step")) if i < k - 1 else None
    for i in range(0, k, 5):
        f = z0 - h * i + head; top = z0 + head if i < cut else min(z0 + head, cap); m = min(5, k - i)
        if top - f > 2: SOLID.append((quad((a[0] + u[0] * tread * i, a[1] + u[1] * tread * i), u, tread * m, w), f, top, "rock"))
        if i % 20 == 0: q = (a[0] + u[0] * tread * (i + 2) - u[1] * w / 2, a[1] + u[1] * tread * (i + 2) + u[0] * w / 2); LAMP.append((*q, z0 - h * (i + 3) + 110, 900, 700))
    m = (a[0] - u[1] * w / 2, a[1] + u[0] * w / 2); FLIGHTS.append((m, (m[0] + u[0] * L, m[1] + u[1] * L), z0, z1)); return (a[0] + u[0] * L, a[1] + u[1] * L)
def gate(n, x0, y0, x1, y1, z, h, words, kind="guard"): GATE.append(dict(n=n, p=box(x0, y0, x1, y1), z0=z, z1=z + h, at=[(x0 + x1) / 2, (y0 + y1) / 2, z + h / 2], to=[0, 0, h + 4], words=words, kind=kind, face=90 if x1 - x0 > y1 - y0 else 0))        # slides up
def lid(n, kind, p, z0, z1, at, c="grille"): LID.append(dict(n=n, kind=kind, p=p, z0=z0, z1=z1, at=[round(v, 1) for v in at], c=c))
def label(s, x, y, z, f, size=70): TEXT.append((s, x, y, z, f, size))
def button(n, kind, x, y, z, f, words, size=34):
    a = math.radians(f); d = (math.cos(a), math.sin(a)); SOLID.append((quad((x + d[1] * 9, y - d[0] * 9), (-d[1], d[0]), 18, -5), z - 9, z + 9, "shine")); PRESS.append(dict(n=n, kind=kind, at=[round(x + 5 * d[0], 1), round(y + 5 * d[1], 1), z], stand=[round(x + 50 * d[0], 1), round(y + 50 * d[1], 1), z - 50])); label(words, x + 1.5 * d[0], y + 1.5 * d[1], z + 26, f, size)
# ================================================================ the ground: three heights, the lake, mountains all around
WORLD = box(-5900, -7000, 5600, 7800); HALL = pl("hall"); big = lambda k, d=T: pl(k).buffer(d, **MITRE)
TERR = pl("terrace").difference(HALL.buffer(T)).difference(big("gallery")); CANYON = pl("bridge"); LAKE_E = box(3762, -7000, 5600, 300)
GROUND = U([box(-5900, -700, 5600, 7800), HALL.buffer(T), big("gallery"), box(1314, -1716, 3762, 320)]).difference(TERR).difference(CANYON).difference(LAKE_E)
LOW = U([box(-5900, -3200, -500, -700), box(-500, -2000, 780, -700)]).difference(GROUND).difference(TERR); SHALLOW = U([box(-500, -2700, 5600, 300), box(-920, -3020, 920, -2600)]).difference(U([GROUND, LOW, TERR])); DEEP = WORLD.difference(box(-5900, 300, 5600, 7800)).difference(U([GROUND, LOW, TERR, SHALLOW]))
ROCK = pl("rock"); SPLIT_ = box(-800, -5870, 400, -4730); MOUTH = box(-500, -4740, 100, -4200)
MASS += [(GROUND, -240, 0), (TERR, -400, -64), (LOW, -760, -224), (SHALLOW, -760, -340), (DEEP, -760, -700), (CANYON, -760, -700), (GROUND.intersection(box(1200, -1716, 3762, 320)), -400, -200), (GROUND.intersection(CANYON.buffer(60)), -760, -200), (GROUND.intersection(LAKE_E.buffer(40)), -400, -200),
    (WORLD.buffer(500, **MITRE).difference(WORLD), -760, 800), (ROCK, -760, 300), (ROCK.difference(SPLIT_).difference(MOUTH), 300, 4500)]
WATER = U([SHALLOW, DEEP]).difference(ROCK)
# stairs outside
stair((-3050, -700), (0, -1), -300, 0, -224, deep=-240); stair((-450, -1060), (0, -1), 300, -64, -224, deep=-240); stair((300, -2000), (0, -1), 300, -224, -340, deep=-400)
block(600, -2500, 760, -1990, -244, -224, "jetty"); block(600, -2660, 1100, -2490, -244, -224, "jetty"); block(-500, -4310, 100, -4090, 280, 300, "jetty")
for y in (2195,): [MASS.append((box(a, y, c, y + 30), -16, 260)) for a, c in ((-5900, -600), (-400, 900), (1100, 5600))]        # the hedge of the north grounds
gate("gate_west", -600, 2207, -400, 2213, 0, 128, "NORTH GROUNDS"); gate("gate_east", 900, 2207, 1100, 2213, 0, 128, "NORTH GROUNDS"); MASS += [(box(-600, 2195, -400, 2225), 128, 260), (box(900, 2195, 1100, 2225), 128, 260)]
CLIPS += [(box(-5900, 2200, 5600, 2215), 260, 1400), (WORLD.buffer(20, **MITRE).difference(WORLD), 780, 1600), (ROCK.buffer(4).difference(ROCK.buffer(-6)), 4500, 4620)]
# ================================================================ helpers of the hotel: furniture as plain blocks, windows, doors that stay closed, roofs
def rel(p, u0, s0, u1, s1, south):
    """a box inside a room: u from its west wall, s from the wall with the door"""
    x0, y0, x1, y1 = p.bounds; return box(x0 + u0, *( (y1 - s1, x0 + u1, y1 - s0) if south else (y0 + s0, x0 + u1, y0 + s1)))
def furnish(p, z, south, more=True):
    """a guest room: bed with pillow and headboard, night table, wardrobe, desk"""
    w = p.bounds[2] - p.bounds[0]; put = lambda a, h0, h1, c: SOLID.append((rel(p, *a, south), z + h0, z + h1, c))
    put((w - 92, 118, w - 4, 192), 0, 22, "bed"); put((w - 30, 124, w - 6, 186), 22, 28, "linen"); put((w - 4, 110, w, 200), 0, 52, "wood"); put((w - 26, 86, w, 108), 0, 24, "wood"); put((132, 0, 186, 24), 0, 88, "wood"); put((0, 194, 62, 218), 0, 30, "wood")
def shut(x, y, z, f, n):
    """a door that never opens, with its number"""
    d = 3 if f == 90 else -3; block(x - 44, min(y, y + d * .6), x + 44, max(y, y + d * .6), z, z + 116, "trim"); block(x - 38, min(y, y + d), x + 38, max(y, y + d), z, z + 110, "door"); label(n, x, y + d * 1.4, z + 84, f, 34)
def front(f, at, a0, a1, z0, z1, balcony=False):
    """a lit window on a wall from outside. f = direction it looks to, at = the plane of the wall, a0 to a1 along the wall"""
    s = 1 if f in (0, 90) else -1; q = lambda u0, u1, d0, d1: box(u0, min(at + s * d0, at + s * d1), u1, max(at + s * d0, at + s * d1)) if f in (90, 270) else box(min(at + s * d0, at + s * d1), u0, max(at + s * d0, at + s * d1), u1)
    SOLID.append((q(a0 - 8, a1 + 8, 0, 4), z0 - 8, z1 + 8, "trim")); SOLID.append((q(a0, a1, 4, 7), z0, z1, "window")); m = (a0 + a1) / 2; SOLID.append((q(m - 2, m + 2, 7, 9), z0, z1, "trim"))
    if balcony: SOLID.append((q(a0 - 22, a1 + 22, 0, 44), z0 - 24, z0 - 14, "trim")); SOLID.append((q(a0 - 22, a1 + 22, 40, 44), z0 - 14, z0 + 22, "rail")); [SOLID.append((q(u, u + 4, 0, 40), z0 - 14, z0 + 22, "rail")) for u in (a0 - 22, a1 + 18)]
def roof(p, z, h=120): SOLID.extend([(p.buffer(18, **MITRE), z, z + 14, "trim"), (p.buffer(-8, **MITRE), z + 14, z + h * .6, "roof"), (p.buffer(-56, **MITRE), z + h * .6, z + h, "roof")])
def bench(x0, y0, x1, y1, f, c="sofa"):
    """sofa: f = direction it looks to"""
    block(x0, y0, x1, y1, 0, 18, c); b_ = {0: (x0, y0, x0 + 10, y1), 180: (x1 - 10, y0, x1, y1), 90: (x0, y0, x1, y0 + 10), 270: (x0, y1 - 10, x1, y1)}[f]; block(*b_, 18, 38, c)
def palm(x, y, h=150): SOLID.extend([(Point(x, y).buffer(30, 2), 0, 26, "trim"), (Point(x, y).buffer(7, 2), 26, h, "wood"), (Point(x, y).buffer(62, 2), h, h + 8, "garden"), (Point(x, y).buffer(36, 2), h + 8, h + 20, "garden")])
# ================================================================ the baths with the empty pool, and the guest wing beside them: here the prisoners wake up
space("OLD BATHS", pl("baths"), 0, 560, "jail"); space("THE POOL", box(*BASIN), -DEPTH, 0, "pool", lamp=False); x0, y0, x1, y1 = BASIN; stair((x1, y0), (-1, 0), -(y1 - y0), 0, -DEPTH, tread=20, deep=-DEPTH)
WING = U([box(-2916, 576, -900, 1260), box(-900, 806, -556, 1260)]); MASS.append((WING, 0, 544)); roof(WING, 544); BEDS = []; EXTRA = []
for z in (0, FLOOR1):
    space("GUEST CORRIDOR" if not z else "UPPER CORRIDOR", box(-2900, CORR[0], -556, CORR[1]), z, z + 160, "carpet"); space("WAY", box(PASS[0], 556, PASS[1], 814), z, z + 140, lamp=False); LAMP.append(((PASS[0] + PASS[1]) / 2, 690, z + 110, 900, 600)); pane(box(-2920, 850, -2896, 970), z + 40, z + 136)
    for south, row, (y0, y1), free in ((True, SOUTH, ROW_S, OPEN_S), (False, NORTH_, ROW_N, OPEN_N)):
        for i, (x, w) in enumerate(row):
            k = i + (0 if south else 6); n = str((200 if z else 100) + k + 1); f = 90 if south else 270; wy = CORR[0] if south else CORR[1]; label(n, x + 130, wy + (1.5 if south else -1.5), z + 84, f, 46) if not z or i in free else shut(x + 64, wy, z, f, n)
            if z and i not in free: front(90, 1260, x + w / 2 - 45, x + w / 2 + 45, z + 46, z + 130) if not south else None; continue
            p = space("ROOM " + n, box(x, y0, x + w, y1), z, z + 150, "room"); furnish(p, z, south); d = (y1, wy) if south else (wy, y0); OPEN.append((box(x + 24, d[0] - 1, x + 104, d[1] + 1), z, z + 112)); o = (556, 580) if south else (1240, 1264); pane(box(x + w / 2 - 50, o[0], x + w / 2 + 50, o[1]), z + 46, z + 130)
            if not z: m = (d[0] + d[1]) / 2; CELL.append(dict(n=f"cell_{k}", p=box(x + 23, m - 2, x + 105, m + 2), z0=0, z1=112, at=[x + 64, m, 56], to=[84, 0, 0], mid=[x + 64, m, 56])); EXTRA.append([[round(x + u), round(y1 - s if south else y0 + s), 4, 90 if south else 270] for u, s in ((98, 104), (40, 62), (40, 136), (100, 176))])
BEDS = [EXTRA[i][k] for k in range(4) for i in range(12)]; space("LUGGAGE", pl("luggage"), 0, 160, "staff"); hole(-770, 1006, -670, 1030, 0, 112); label("LUGGAGE", -720, 1008.5, 130, 270, 40)
for x0, y0, x1, y1, h in ((-870, 1180, -800, 1230, 40), (-790, 1190, -740, 1230, 30), (-640, 1170, -570, 1230, 60), (-640, 1060, -590, 1130, 34), (-860, 1180, -820, 1220, 70)): block(x0, y0, x1, y1, 0 if h != 70 else 40, h, "wood")
shut(-1010, CORR[1], 0, 270, "LINEN")
for i, x in enumerate(range(-2840, -960, 190)): front(90, 1260, x, x + 90, 392, 480, i in (1, 4, 5, 8)); front(270, 576, x, x + 90, 392, 480) if False else None
[front(180, -2916, y, y + 90, z, z + 86) for y in (620, 1090) for z in (46, 222, 392)]
# the balcony of the baths: from the police post, along the rooms, stairs down to the pool
block(-1000, 250, -900, 560, 160, 176, "floor"); block(-2900, 470, -1000, 560, 160, 176, "floor"); stair((-1000, -58), (0, 1), -84, 0, 176, deep=0); block(-1004, -58, -1000, 474, 176, 212, "rail"); block(-2900, 470, -1004, 474, 176, 212, "rail")
pane(box(-2700, -400, -1100, 200), 556, 580); [pane(box(x, -580, x + 220, -556), 60, 440) for x in (-2700, -2340, -1980, -1620, -1260)]; hole(-904, -250, -880, -100, 0, 150)
block(-2560, -500, -2500, -440, 0, 90, "wood"); label("SILENCE", -2000, 558, 440, 270, 260); label("OLD BATHS", -892, -175, 190, 180, 90); [block(x, 300, x + 40, 400, 0, 14, "linen") for x in (-2700, -2600, -2460, -1700, -1600, -1420)]
# ================================================================ link, police post, the ways of the guards
space("LINK", pl("link"), 0, 170, "lobby"); x0, y0, x1, y1 = pl("post").bounds; space("STAFF PASSAGE", pl("post"), 0, 160, "staff"); space("POLICE POST", pl("post"), 176, 376, "staff")
OPEN.append((box(-676, 430, -580, 700), 160, 176)); stair((-676, 430), (0, 1), -92, 176, 0, deep=0); block(-684, 430, -676, 738, 0, 212, "wall"); block(-676, 700, -580, 704, 176, 212, "rail")
hole(-800, 72, -700, 92, 0, 112); gate("staff_link", -800, 79, -700, 85, 0, 112, "STAFF", "staff"); way(-580, 120, -536, 210, 0, 112); gate("staff_hall", -561, 120, -555, 210, 0, 112, "STAFF", "staff"); hole(-780, 788, -690, 812, 0, 112); gate("staff_rooms", -780, 797, -690, 803, 0, 112, "STAFF", "staff")
hole(-660, 788, -586, 812, 176, 288); gate("staff_gallery", -660, 797, -586, 803, 176, 112, "STAFF", "staff"); hole(-904, 250, -880, 316, 176, 288); gate("staff_balcony", -895, 250, -889, 316, 176, 112, "STAFF", "staff"); pane(box(-904, 110, -880, 200), 216, 310); pane(box(-580, 230, -536, 400), 216, 310); hole(-902, 690, -882, 770, 0, 150)
LAMP += [(-730, 200, 120, 900, 600), (-730, 560, 120, 900, 600)]
e = tunnel("SERVICE STAIRS", (-900, 770), (-1, 0), 80, 0, -480, cap=-8); space("SERVICE CORRIDOR", box(e[0] - 100, 356, e[0] + 2, 770), -480, -350, "staff"); hole(e[0] - 90, 336, e[0] - 10, 360, -480, -368)        # post to the boiler room, below the guest wing
# ================================================================ the main house: lobby with reception, grand stairs, cage lift and gallery. Behind it the Palm Court with the glass in its floor
MAIN = U([box(-556, 304, 436, 1040), P([line(692, 436), line(692, 1316), (1316, 1040), (436, 1040)]).buffer(0)]).buffer(.1, **MITRE); MASS.append((MAIN, 0, 704)); roof(MAIN, 704); BELV = box(1040, 764, 1316, 1040); MASS.append((BELV, 704, 940)); roof(BELV, 940, 160)
space("LOBBY", pl("lobby"), 0, 512, "lobby"); space("PALM COURT", HALL, 0, 512, "court"); hole(-560, CORR[0] + 10, -536, CORR[1] - 10, 0, 140); hole(-560, CORR[0] + 10, -536, CORR[1] - 10, 176, 300)
hole(-480, 300, -300, 324, 0, 140); hole(40, 300, 190, 324, 0, 140); hole(-400, 300, 260, 324, 176, 400); hole(-560, -190, -536, 50, 0, 150); hole(-140, -560, 140, -536, 0, 150); stair((-140, -556), (0, -1), 280, 0, -64, deep=-70)
hole(-50, 1020, 130, 1044, 0, 140); [pane(box(x, 1020, x + 110, 1044), 24, 440) for x in (-410, -240, 210)]; pane(box(-50, 1020, 130, 1044), 190, 440)
block(-540, 320, 420, 420, 160, 176, "floor"); block(-540, 420, -420, 1024, 160, 176, "floor"); block(300, 420, 420, 790, 160, 176, "floor"); stair((-260, 728), (0, -1), 240, 0, 176, deep=0, c="carpet")        # gallery and grand stairs
[block(*q, 176, 212, "rail") for q in ((-420, 416, -260, 420), (-20, 416, 204, 420), (296, 416, 304, 420), (-424, 420, -420, 1024), (300, 420, 304, 790), (300, 786, 420, 790), (-400, 308, 260, 312))]; [SOLID.append((Point(x, y).buffer(13, 2), 0, 160, "trim")) for x, y in ((-434, 640), (-434, 800), (-434, 404), (-290, 404), (314, 560), (314, 774), (150, 404))]
[block(x, 420, x + 6, 728, 0, 30, "trim") for x in (-268, -18)]; CAGE = (250, 470); [block(x, y, x + 5, y + 5, 0, 330, "shine") for x in (199, 296) for y in (424, 516)]; block(196, 424, 304, 524, 330, 340, "shine"); [block(x, y, x + 3, y + 3, 0, 330, "shine") for x in (199, 298) for y in range(440, 512, 15)]        # a lift in an open cage
block(306, 528, 314, 534, 0, 70, "wood"); button("cage_low", "cage", 310, 534, 54, 90, "LIFT"); block(178, 412, 186, 420, 176, 240, "wood"); button("cage_top", "cage", 182, 412, 226, 270, "LIFT")
block(296, 712, 322, 980, 0, 46, "wood"); block(290, 706, 328, 986, 46, 50, "trim"); block(322, 954, 420, 980, 0, 46, "wood"); block(412, 700, 420, 1000, 60, 140, "wood"); [block(408, 712 + 24 * i, 412, 726 + 24 * i, 68 + 24 * j, 82 + 24 * j, "shine") for i in range(12) for j in range(3)]; label("RECEPTION", 411, 890, 149, 180, 40); block(300, 760, 310, 772, 50, 58, "shine")        # desk, wall of keys, the small bell
label("CHECK-IN ANY TIME.  NO CHECK-OUT.", 295, 846, 28, 180, 26); bench(-380, 860, -250, 900, 270); bench(-380, 740, -340, 840, 0); block(-310, 790, -260, 830, 0, 16, "wood"); bench(-150, 860, -110, 980, 0) if False else None; palm(-380, 970); palm(210, 960); block(-180, 790, -100, 830, 0, 22, "wood"); block(-176, 794, -140, 826, 22, 44, "wood")
# ---- the Palm Court
pane(box(-440, -440, 320, 200), 508, 532); OPEN.append((Point(0, 0).buffer(150, 8), -130, 0)); GLASS.append((Point(0, 0).buffer(150, 8), -12, 0)); [palm(x, y, h) for x, y, h in ((-400, -400, 190), (-430, 210, 160), (300, 230, 200), (300, -60, 150), (-250, -470, 150), (-300, 130, 130))]; [bench(*q) for q in ((-330, -330, -210, -290, 90), (-380, -270, -340, -160, 0), (180, 150, 300, 190, 270))]
for f, at, L_ in ((0, -540, (-480, -330)), (90, -540, (-440, -260, 180)), (180, 420, (-420, -240, -60, 120))):        # windows of the house look into the court
    for a in L_: front(f, at, a, a + 100, 216, 310, a in (-330, -260, -60)); front(f, at, a, a + 100, 370, 460)
[pane(box(x, -560, x + 120, -536), 40, 440) for x in (-460, -310, 200)]; LAMP += [(360, 850, 130, 1300, 700), (-480, 720, 130, 1300, 700), (110, 370, 130, 1300, 700), (-480, 500, 400, 2600, 1100), (300, 950, 420, 2600, 1100)]
for a in (-470, 250): front(270, 304, a, a + 90, 420, 490)
# ---- the front
for i, x in enumerate((-500, -350, -200, -50, 100, 250, 470, 620, 770, 920)): front(90, 1040, x, x + 84, 556, 650, i in (2, 6, 7)); front(270, 304, x, x + 84, 570, 650) if x < 300 else None
for i, x in enumerate((470, 620, 770, 920, 1070, 1200)): front(90, 1040, x, x + 84, 392, 480, i in (0, 3, 4))
[front(90, 1040, x, x + 84, z, z + 94) for x in (1070, 1200) for z in (556, 770)]; [front(f, at, 850, 950, 770, 864) for f, at in ((0, 1316), (180, 1040))]; [front(0, 1316, y, y + 84, z, z + 90) for y in (330, 520, 710, 900) for z in (216, 392, 556)]
[front(180, 1484, y, y + 110, z, z + 130) for y in (520, 740, 960, 1180, 1680, 1900) for z in (230, 460)]; block(1400, 1370, 1484, 1590, 158, 172, "roof")        # the cinema at the court
block(-120, 1040, 200, 1290, 152, 166, "roof"); [block(x, y, x + 10, y + 10, 0, 152, "shine") for x in (-116, 186) for y in (1276, 1120)]; label("HOTEL MIRAGEM", 40, 1292, 159, 90, 46); label("HOTEL  MIRAGEM", 300, 1064, 790, 90, 420); label("HOTEL  MIRAGEM", -60, 282, 780, 270, 300)
SOLID.extend([(Point(330, 1640).buffer(150, 4).difference(Point(330, 1640).buffer(132, 4)), 0, 26, "trim"), (Point(330, 1640).buffer(132, 4), 0, 10, "pool"), (Point(330, 1640).buffer(20, 2), 10, 90, "trim"), (Point(330, 1640).buffer(50, 2), 90, 98, "trim")])        # fountain
[palm(x, y, 220) for x, y in ((-300, 1180), (420, 1180), (760, 1160), (-460, 1500))]; [(block(x - 4, y - 4, x + 4, y + 4, 0, 130, "iron"), block(x - 12, y - 12, x + 12, y + 12, 130, 156, "window"), LAMP.append((x, y, 175, 1400, 700))) for x, y in ((-200, 1400), (700, 1420), (40, 1900), (980, 1800))]
# ---- stairs down to the club, behind a door beside the reception
way(416, 584, 456, 670, 0, 128); CX = 452; space("CLUB STAIRS", box(CX, 580, CX + 360, 1000), -560, 150, "casino", lamp=False); gate("gate_club", 433, 584, 439, 670, 0, 128, "MIDNIGHT CLUB")
lane = [(CX, 170), (CX + 190, 170)]; zz = [0, -144, -280, -424, -560]
for i in range(4):
    up = i % 2 == 0; x, w = lane[i % 2]; a = (x, 674 if up else 926); stair(a, (0, 1 if up else -1), -w if up else w, zz[i], zz[i + 1], deep=None)
    if i < 3: SOLID.append((box(CX, 912 if up else 580, CX + 360, 1000 if up else 688), zz[i + 1] - 16, zz[i + 1], "floor"))
SOLID.append((box(CX, 580, CX + 360, 674), -16, 0, "floor")); block(CX + 170, 674, CX + 190, 926, -560, 36, "wall"); block(CX + 190, 670, CX + 360, 674, 0, 40, "rail"); LAMP += [(CX + 180, 630, 120, 900, 600), (CX + 180, 960, -40, 900, 600), (CX + 180, 630, -180, 900, 600), (CX + 180, 960, -330, 900, 600)]; label("MIDNIGHT CLUB", 418.5, 627, 144, 180, 40)
# ---- bar, and the guest rooms above it
space("HOTEL BAR", pl("bar"), 0, 160, "casino"); hole(1000, 1020, 1100, 1044, 0, 120); space("WAY", box(860, 270, 960, 404), 0, 130, lamp=False); LAMP.append((910, 360, 110, 900, 600)); label("BAR", 1050, 1042, 136, 90, 60); label("BAR", *E(746, 690), 150, TURN - 90, 40)
block(1180, 520, 1204, 880, 0, 44, "wood"); block(1176, 516, 1208, 884, 44, 48, "trim"); block(1288, 540, 1300, 860, 30, 130, "window"); [SOLID.append((Point(1150, y).buffer(11, 2), 0, 30, "sofa")) for y in range(550, 880, 62)]; [SOLID.append((Point(x, y).buffer(24, 2), 0, 30, "wood")) for x, y in ((900, 500), (900, 700), (930, 900))]
space("EAST CORRIDOR", box(436, 620, 1300, 790), 176, 336, "carpet"); hole(416, 630, 440, 776, 176, 300); pane(box(1296, 660, 1320, 750), 216, 306)
for x, y0, y1, south, n in ((452, 806, 1024, False, "213"), (740, 806, 1024, False, "214"), (1028, 806, 1024, False, "215"), (760, 420, 604, True, "216"), (1036, 420, 604, True, "217")):
    wy = 790 if not south else 620; f = 270 if not south else 90
    if n in ("214", "216"): shut(x + 90, wy, 176, f, n); front(90, 1040, x + 90, x + 180, 216, 304) if not south else None; continue
    w = 272 if not south else 264; p = space("ROOM " + n, box(x, y0, x + w, y1), 176, 326, "room"); furnish(p, 176, south) if not south else [block(x + w - 92, 440, x + w - 4, 514, 176, 198, "bed"), block(x + w - 30, 446, x + w - 6, 508, 198, 204, "linen")]
    OPEN.append((box(x + 24, min(wy, y0 if not south else y1) - 1, x + 104, max(wy, y0 if not south else y1) + 1), 176, 288)); label(n, x + 130, wy + (-1.5 if not south else 1.5), 260, f, 46); pane(box(x + w / 2 - 50, 1020, x + w / 2 + 50, 1044), 216, 310) if not south else None
# 14 steps up to the old wing, its floor lies higher
OLD = pl("rooms"); UPW = box(640, 380, 740, 624); space("WAY", UPW.difference(OLD.buffer(1)), 176, 440, lamp=False); space("WAY", UPW.difference(box(600, 500, 800, 700)), 288, 440, lamp=False); stair((640, 620), (0, -1), 100, 176, 288, deep=176, c="carpet"); SOLID.append((box(640, 380, 740, 424).difference(OLD.buffer(1)), 176, 288, "floor")); LAMP.append((690, 540, 400, 900, 600))
# ================================================================ the bent wing: winter garden, restaurant, kitchen, laundry, above them the old guest floor
bent = math.radians(TURN); du, dv = (math.cos(bent), math.sin(bent)), (-math.sin(bent), math.cos(bent)); Q_ = lambda u0, v0, u1, v1: P(W(u0, v0, u1, v1))
space("WINTER GARDEN", pl("gallery"), 0, 272, "garden"); hole(416, -440, 440, -140, 0, 170); space("RESTAURANT", pl("dining"), 0, 272, "room"); hole(416, 60, 440, 250, 0, 150); hole(416, 430, 440, 530, 0, 130); OPEN.append((Q_(620, 186, 760, 214), 0, 130)); space("KITCHEN", pl("kitchen"), 0, 272, "staff"); space("LAUNDRY", pl("laundry"), 0, 272, "staff")
OPEN += [(Q_(876, 300, 900, 390), 0, 112), (Q_(1010, 456, 1100, 480), 0, 112)]; hole(1310, -950, 1334, -560, 0, 190); hole(1310, -360, 1334, -270, 0, 112)
for u, v in ((520, 330), (680, 330), (520, 560), (700, 540), (440, 440), (610, 450), (820, 300), (600, 250), (800, 620), (600, 640), (330, 600)): SOLID += [(P(W(u - 26, v - 26, u + 26, v + 26)), 0, 30, "linen"), (P(W(u - 62, v - 14, u - 36, v + 14)), 0, 18, "wood"), (P(W(u + 36, v - 14, u + 62, v + 14)), 0, 18, "wood")]
SOLID += [(Q_(980, 300, 1160, 340), 0, 36, "trim"), (Q_(904, 410, 1000, 456), 0, 36, "trim"), (Q_(1160, 210, 1300, 240), 0, 36, "trim")]; label("RESTAURANT", 418.5, 155, 158, 180, 50); label("RESTAURANT", 418.5, 480, 142, 180, 40); label("WINTER GARDEN", 418.5, -290, 182, 180, 50)
GUEST = OLD; space("GUEST FLOOR", GUEST, 288, 508, "carpet", lamp=False); OPEN.append((Q_(790, 98, 1204, 190), 272, 288)); a = E(700, 98); stair(a, du, 92, 0, 288); SOLID.append((Q_(780, 94, 1204, 98), 288, 324, "rail"))
wall = lambda *q: SOLID.append((Q_(*q).intersection(GUEST), 288, 508, "wall"))
wall(400, -56, 640, -46), wall(720, -56, 830, -46), wall(910, -56, 1020, -46), wall(1100, -56, 1500, -46); [SOLID.append((Q_(u, -56, u + 80, -46).intersection(GUEST), 400, 508, "wall")) for u in (640, 830, 1020)]; wall(770, -260, 780, -56), wall(960, -260, 970, -56)
wall(560, 198, 640, 208), wall(720, 198, 1215, 208), wall(1270, 198, 1500, 208); [SOLID.append((Q_(u, 198, v, 208).intersection(GUEST), 400, 508, "wall")) for u, v in ((640, 720), (1215, 1270))]; wall(940, 208, 950, 700); wall(550, 198, 560, 700)
CH = Q_(980, 600, 1044, 664); OPEN.append((CH, 272, 288)); SOLID += [(Q_(970, 590, 1054, 674).difference(CH).difference(Q_(970, 580, 1054, 602)), 288, 320, "rail")]; label("LAUNDRY", *E(1012, 690), 360, TURN - 90, 50); SOLID += [(Q_(980, 600, 1044, 664), 0, 26, "linen"), (Q_(1060, 640, 1110, 690), 0, 40, "linen"), (Q_(900, 560, 940, 690), 0, 40, "trim")]
for u, v in ((700, -240), (880, -240), (1060, -240)): SOLID += [(Q_(u, v, u + 74, v + 92).intersection(GUEST.buffer(-2)), 288, 310, "bed"), (Q_(u + 6, v + 4, u + 68, v + 28).intersection(GUEST.buffer(-2)), 310, 316, "linen")]
SOLID += [(Q_(830, 560, 920, 680), 288, 310, "bed"), (Q_(440, 380, 540, 420), 288, 306, "sofa"), (Q_(440, 420, 540, 430), 288, 326, "sofa"), (Q_(390, 250, 510, 310), 308, 320, "garden"), (Q_(400, 260, 500, 300), 288, 308, "wood"), (Q_(510, 480, 548, 600), 288, 306, "sofa"), (Q_(538, 480, 548, 600), 306, 326, "sofa"), (Q_(430, 500, 490, 560), 288, 304, "wood")]; [pane(Q_(u, -272, u + 110, -250), 330, 450) for u in (680, 820, 1020)]; roof(GUEST.buffer(16, **MITRE), 524)
LAMP += [(*E(u, v), 430, 1100, 700) for u, v in ((700, -150), (870, -150), (1060, -150), (600, 70), (1100, 20), (760, 440), (1060, 420), (430, 480), (560, 20))]
OPEN.append((Q_(860, -290, 1000, -240), 0, 150)); stair(E(1000, -262), (math.sin(bent), -math.cos(bent)), -140, 0, -64, deep=-70)        # garden to terrace
for u in (600, 1060): pane(Q_(u, -272, u + 160, -250), 40, 220)
# ================================================================ salon, stage, cinema
space("GRAND SALON", pl("salon"), 0, 700, "ballroom"); space("STAGE", pl("stage"), 48, 560, "cinema"); hole(3326, -1150, 3350, -250, 48, 460); stair((3330, -900), (-1, 0), -400, 48, 0, deep=0); [pane(box(x, -1720, x + 260, -1696), 60, 520) for x in (1420, 1780, 2140, 2500, 2860)]
space("CINEMA", pl("cinema"), 0, 700, "free"); hole(2200, 296, 2400, 336, 0, 150); hole(1480, 1400, 1504, 1560, 0, 150); label("CINEMA", 1482, 1480, 200, 180, 120); label("GRAND SALON", 1312, -760, 215, 180, 70)
# ================================================================ under the hotel
space("MIDNIGHT CLUB", pl("casino"), -560, -130, "casino"); space("BOILER ROOM", pl("boiler"), -480, -150, "garage"); space("WINE CELLAR", pl("cellar"), -560, -300, "cellar"); space("VAULT", pl("vault"), -560, -260, "vault"); space("ICE CELLAR", pl("ice"), -760, -460, "free")
way(-1020, 150, -940, 230, -480, -360); gate("staff_club", -1001, 150, -995, 230, -480, 118, "STAFF", "staff"); block(-990, 150, -950, 230, -560, -480, "floor"); stair((-950, 230), (1, 0), -80, -480, -560, deep=-560)
way(-966, -760, -560, -640, -560, -430); way(-1500, -580, -1400, -456, -480, -360); block(-1500, -630, -1400, -574, -560, -480, "floor"); stair((-1500, -630), (0, -1), 100, -480, -560, deep=-560)
way(880, 60, 1144, 190, -560, -430); gate("gate_vault", 1060, 60, 1066, 190, -560, 128, "VAULT"); way(-90, -1504, 90, -980, -560, -430); block(-90, -1560, 90, -1498, -760, -560, "floor"); stair((-90, -1560), (0, -1), 180, -560, -760, deep=-760)
space("CAVE STAIRS", box(460, -900, 1100, -780), -560, -430, "cellar"); a, L = stair((1100, -900), (1, 0), 120, -560, -270); space("CAVE STAIRS", box(1100, -900, 1684, -780), -560, -120, "cellar", lamp=False); hole(1680, -900, 1704, -780, -270, -140)
SOLID.append((box(a[0] - 14, -900, 1684, -780), -560, -270, "floor")); [LAMP.append((x, -840, z, 900, 700)) for x, z in ((900, -450), (1300, -330), (1560, -170))]
space("BOAT CAVE", pl("cave"), -340, -40, "pool"); CAVE = U([box(1700, -900, 2800, -600), box(1700, -1650, 2000, -600), box(2500, -1650, 2800, -600)]); SOLID.append((CAVE, -340, -270, "jetty")); [hole(x, -1730, x + 200, -1640, -340, -170) for x in (1750, 2150, 2550)]
lid("cave_bars", "bars", box(1750, -1684, 1950, -1678), -340, -170, (1850, -1681, -230)); lid("boat_gate", "locked", box(2150, -1684, 2350, -1678), -340, -170, (2250, -1681, -230)); SOLID.append((box(2550, -1684, 2750, -1678), -340, -170, "iron")); block(2190, -1400, 2310, -1100, -330, -270, "boat"); label("THE LAST BOAT", 2250, -899, -196, 90, 60)
SOLID.append((box(2230, -1100, 2270, -896), -276, -270, "jetty")); stair((2020, -900), (0, -1), 120, -270, -340, deep=-340)
# the lift to the mine, in a cage that only guards open
LX, LY = -1250, -372; SHAFT = box(LX - 80, LY - 80, LX + 80, LY + 80); space("MINE LIFT", SHAFT, -1016, -480, "shaft", lamp=False); OPEN.append((SHAFT, -1030, -470)); SOLID.append((box(LX - 96, -460, LX + 96, LY + 96).difference(SHAFT).difference(box(LX - 50, LY + 70, LX + 50, LY + 100)), -480, -150, "wall")); SOLID.append((box(LX - 50, LY + 80, LX + 50, LY + 96), -364, -150, "wall"))
gate("gate_lift", LX - 50, LY + 85, LX + 50, LY + 91, -480, 112, "MINE LIFT"); LAMP += [(LX, LY, -200, 900, 800), (LX, LY, -800, 900, 800)]
# ================================================================ the mine
space("MINE HALL", pl("minehall"), -1500, -1000, "cellar"); space("BIG SHAFT", pl("shaft"), -1500, -1150, "shaft"); space("DROPPER", box(-2780, -380, -2020, 380), -7100, -1500, "shaft", lamp=False); space("CRYSTAL CAVE", pl("pillars"), -1700, -700, "vault"); space("STONE SLIDES", pl("chutes"), -3400, -900, "pool"); space("ENGINE SHED", pl("shed"), -1500, -650, "free"); space("GEM CATHEDRAL", pl("deep"), -1500, -600, "free")
way(-1800, -90, -1690, 90, -1500, -1360); way(-3160, -90, -3000, 90, -1500, -1360); way(-310, -90, 10, 90, -1500, -1360); way(-1090, 690, -910, 910, -1500, -1360); way(-1090, -1510, -910, -690, -1500, -1360)
block(0, -300, 220, 300, -1700, -1500, "floor"); stair((220, -300), (1, 0), 110, -1500, -1700, deep=-1700); block(-1600, -1900, -400, -1500, -1640, -1500, "floor"); [LAMP.append((-2400, 0, z, 9000, 1800)) for z in (-2200, -3400, -4600, -5800, -6900)]; LAMP.append((-1000, -1100, -1400, 900, 800))
# the brick wall at the end of the wine cellar: the only other way into the mine
space("OLD TUNNEL", box(-2900, -1960, -2576, -1860), -560, -430, "cellar"); hole(-2580, -1960, -2550, -1860, -560, -430); lid("bricks", "bricks", box(-2570, -1960, -2564, -1860), -560, -430, (-2567, -1910, -500), "brick"); e = tunnel("OLD TUNNEL", (-2800, -1860), (0, 1), 100, -560, -1500); OPEN.append((box(-2900, -420, -2800, e[1] + 60), -1500, -1352))
# the drain of the pool: the one vent
DRAIN = box(-1836, -146, -1764, -74); OPEN.append((DRAIN, -160, -90)); lid("drain", "grille", DRAIN, -104, -96, (-1800, -110, -98))
# ================================================================ around the hotel and north
space("SNAKE HOUSE", pl("snakes"), 0, 600, "sports"); hole(-3200, 220, -3130, 380, 0, 150); pane(Point(-4350, 150).buffer(700, 8), 596, 620); label("SNAKE HOUSE", -3140, 300, 220, 0, 130)
space("RAILWAY STATION", pl("station"), 0, 500, "lobby"); space("SHOOTING CLUB", pl("club"), 0, 420, "garage"); space("CARNIVAL HALL", pl("carnival"), 0, 700, "casino")
for x in (-3400, -2300, -1200): hole(x, 2680, x + 260, 2704, 0, 180)
hole(-1500, 4296, -1240, 4320, 0, 180); hole(-404, 3300, -380, 3560, 0, 180); hole(300, 2680, 560, 2704, 0, 180); hole(3000, 2680, 3260, 2704, 0, 180); hole(-20, 3300, 4, 3560, 0, 180); hole(1000, 4396, 1260, 4420, 0, 180); hole(-1500, 4730, -1240, 4754, 0, 180); hole(900, 4730, 1160, 4754, 0, 180); hole(1996, 5700, 2020, 5960, 0, 180)
for n, x, y, z, f in (("RAILWAY STATION", -2200, 2682, 330, 270), ("SHOOTING CLUB", 1900, 2682, 300, 270), ("CARNIVAL HALL", -200, 4732, 420, 270), ("PALM COURT", 0, -560, 200, 270), ("PALM COURT", 115, 325, 150, 90), ("LOBBY", 115, 299, 150, 270)): label(n, x, y, z, f, 220 if z > 250 else 70)
for x in (-2300, -1700): SOLID.append((Point(x, 1715).buffer(140, 8), 0, 1100, "column")); SOLID.append((Point(x, 1715).buffer(230, 8), 1100, 1300, "roof"))
for s, x, y in (("FAIRGROUND", 3500, 4750), ("CIRCUS TENT", -3700, 4700), ("WATER TOWERS", -2000, 1290)): block(x - 8, y - 8, x + 8, y + 8, 0, 200, "wood"); block(x - 260, y - 4, x + 260, y + 4, 200, 300, "wood"); label(s, x, y - 5, 250, 270, 110); label(s, x, y + 5, 250, 90, 110)
# ================================================================ bells, lift, cable car, boat, the board of the animals
button("cells", "cells", -886, 225, 232, 0, "CABINS", 22); button("recall", "recall", -886, 350, 232, 0, "BIG BELL", 22)
button("lift_top_out", "lift", LX + 130, LY + 96, -430, 90, "LIFT"); button("lift_top_in", "lift", LX - 80, LY + 40, -430, 0, "DOWN"); block(LX + 104, LY + 92, LX + 156, LY + 96, -480, -150, "wall"); block(LX + 90, LY + 40, LX + 96, LY + 50, -1500, -1400, "wood"); button("lift_low", "lift", LX + 96, LY + 45, -1450, 0, "LIFT")
CARA, CARB = (-700, -1146, -64), (-200, -4008, 300); block(-630, -1064, -622, -1060, -64, 20, "wood"); button("cable_a", "cable", -626, -1060, -14, 90, "CABLE CAR"); block(-110, -4094, -102, -4090, 300, 384, "wood"); button("cable_b", "cable", -106, -4094, 350, 270, "CABLE CAR")
block(2414, -908, 2426, -900, -270, -180, "wood"); block(2130, -904, 2370, -901, -244, -170, "iron"); button("boat", "boat", 2420, -900, -220, 90, "START THE BOAT")
# the drawer and the board stand at the north end of the club
block(-200, 1296, 200, 1304, -470, -380, "wood"); SIGN.append(("board", "JOGO DO BICHO   0 OF 5", 0, 1295, -420, 270, 90)); block(-60, 1256, 60, 1300, -560, -522, "wood"); lid("drawer", "locked", box(-58, 1258, 58, 1298), -522, -504, (0, 1278, -512), "wood"); label("3 ANIMALS: THE DRAWER     5 ANIMALS: THE BOAT", 0, 1295, -450, 270, 36)
block(2390, 190, 2490, 242, -560, -520, "wood"); lid("prize", "glass", box(2393, 193, 2487, 239), -520, -484, (2440, 216, -502), "glass"); block(2716, -650, 2764, -610, -270, -266, "wood"); SIGN.append(("escape", "NOBODY HAS CHECKED OUT YET", 2250, -899, -226, 90, 40))
for area, l in TILES.items():
    for i, (x, y, z, f, _) in enumerate(l): SIGN.append((f"tile_{area}_{i}", "?", x + 2.5 * math.cos(math.radians(f)), y + 2.5 * math.sin(math.radians(f)), z + 52, f, 40)); PROP.append((f"tilebox_{area}_{i}", x, y, z + 52, f))
# ================================================================ marks on the floor: where a game stands, with its name
for g, (k, m, s) in GAMES.items(): PAINT.append((box(m[0] - s[0] / 2, m[1] - s[1] / 2, m[0] + s[0] / 2, m[1] + s[1] / 2), m[2], g, k))
COLORS = dict(wall="#9a9894", jail="#b9a88a", lobby="#b79a62", staff="#4f86c4", casino="#a33b4b", garage="#62666e", vault="#4b93a3", cellar="#77716a", pool="#3aa0b8", ballroom="#8159b8", cinema="#c49a35", garden="#5f9e5a", room="#d9c08a", sports="#4d9a62", shaft="#6d7886", free="#d5d2c6", floor="#a8a49a", step="#b5b0a5", rail="#5d5a55", wood="#7a5b3e", jetty="#8a6a48", rock="#6b6258", column="#c8c4ba", roof="#2f6f5e", iron="#23272b", grille="#3c4043", brick="#8d4a36", boat="#d8d2c0", closed="#5e2c2c", shine="#ffe2a8", trim="#e9e2d0", window="#ffdf9a", door="#6a3f2a", linen="#f1ede2", sofa="#3f7f78", carpet="#9c4a45", court="#d8c9a4", lawn="#58804a", low="#6b8f52", bed="#4b5f5c", terrace="#c9bfae", stone="#7d7f80", road="#4a4c50", mark="#f2ead8")
# ================================================================ carving
def solids():
    """everything solid as (polygon, low, high, material)"""
    outer = [(q["p"].buffer(T, **MITRE), q["z"] - T, q["top"] + T) for q in SPACE] + MASS; inner = [(q["p"], q["z"], q["top"]) for q in SPACE] + OPEN; zs = sorted({z for _, a, b in outer + inner for z in (a, b)}); out = []; live = []
    for a, b in zip(zs, zs[1:]):
        s = [p for p, z0, z1 in outer if z0 <= a and z1 >= b]; h = [p for p, z0, z1 in inner if z0 <= a and z1 >= b]; q = shapely.set_precision(U(s).difference(U(h)), .5) if s else P(); new = []
        for p in parts(q):        # every part by itself: a change in the mine does not cut the hotel into slices
            old = next((l for l in live if l[2] == a and abs(l[0].area - p.area) < 20 and l[0].symmetric_difference(p).area < 20), None)
            if old: old[2] = b; new.append(old)
            else: r = [p, a, b, "wall"]; out.append(r); new.append(r)
        live = new
    rooms = [(q["p"], q["z"], q["top"]) for q in SPACE]; fill = []
    for p, a, b, m in SOLID:        # the rock above a tunnel never stands inside another room
        if m == "rock":
            for r, z0, z1 in rooms:
                if z0 < b and z1 > a and (r.intersection(p).area > 30) and not r.covers(p): p = p.difference(r)
        fill.append((p, a, b, m))
    return [tuple(q) for q in out] + [q for q in fill if q[0].area > 3] + [(*flat(*q), "glass") for q in GLASS] + [(p, a, b, "clip") for p, a, b in CLIPS]
def flat(p, a, b):
    """the glass itself, 4 thick: flat in a roof, upright in a wall"""
    if b - a < 40: return p, (a + b) / 2 - 2, (a + b) / 2 + 2
    c = list(p.minimum_rotated_rectangle.exterior.coords)[:4]; c = c if math.dist(c[0], c[1]) > math.dist(c[1], c[2]) else c[1:] + c[:1]; m = lambda u, v: ((u[0] + v[0]) / 2, (u[1] + v[1]) / 2); return LineString([m(c[0], c[3]), m(c[1], c[2])]).buffer(2, cap_style=2), a, b
# ================================================================ the runner: a body 30 wide and 72 high, steps up to 18, falling allowed (no fall damage), no jumping
STEP = 24; X0, Y0, X1, Y1 = -5900, -7600, 5600, 7800
def columns(stuff):
    w, l = (X1 - X0) // STEP, (Y1 - Y0) // STEP; col = {}
    for p, a, b, _ in stuff:
        for q in parts(p.buffer(15, **MITRE)):
            x0, y0, x1, y1 = q.bounds; i0, i1, j0, j1 = max(0, int((x0 - X0) // STEP)), min(w, int((x1 - X0) // STEP) + 1), max(0, int((y0 - Y0) // STEP)), min(l, int((y1 - Y0) // STEP) + 1)
            if i1 <= i0 or j1 <= j0: continue
            shapely.prepare(q); gx, gy = np.meshgrid(X0 + (np.arange(i0, i1) + .5) * STEP, Y0 + (np.arange(j0, j1) + .5) * STEP, indexing="ij"); i, j = np.nonzero(shapely.contains_xy(q, gx, gy))
            for c in ((i + i0) * l + j + j0).tolist(): col.setdefault(c, []).append((a, b))
    return col, w, l
class Runner:
    def __init__(self, stuff):
        from scipy.sparse import coo_matrix
        col, w, l = columns(stuff); self.w, self.l = w, l; F = []; C_ = []; I = []; self.at = {}
        for c, s in col.items():
            s.sort(); m = []
            for a, b in s:
                if m and a <= m[-1][1] + .01: m[-1][1] = max(m[-1][1], b)
                else: m.append([a, b])
            for k, q in enumerate(m):
                top = m[k + 1][0] if k + 1 < len(m) else 1e9
                if top - q[1] >= 72: self.at.setdefault(c, []).append(len(F)); F.append(q[1]); C_.append(top); I.append(c)
        self.F, self.C, self.I = F, C_, I; A, B, V = [], [], []
        for c, L in self.at.items():
            i, j = divmod(c, l)
            for a, b in ((1, 0), (0, 1), (1, 1), (1, -1), (-1, 0), (0, -1), (-1, -1), (-1, 1)):
                if not (0 <= i + a < w and 0 <= j + b < l): continue
                R_ = self.at.get((i + a) * l + j + b)
                if not R_: continue
                for n in L:
                    best = None
                    for k in R_:        # walk or climb a step, else fall onto the next floor below
                        if F[k] - F[n] <= 18 and min(C_[n], C_[k]) - max(F[n], F[k]) >= 72 and (best is None or F[k] > F[best]): best = k
                    if best is not None: A.append(n); B.append(best); V.append(STEP * math.hypot(a, b) / 250 + max(0, F[n] - F[best] - 40) / 900)
        self.G = coo_matrix((V, (A, B)), shape=(len(F), len(F))).tocsr()
    def node(self, p, near=60):
        best = None
        for a in range(-3, 4):
            for b in range(-3, 4):
                i, j = int((p[0] - X0) // STEP) + a, int((p[1] - Y0) // STEP) + b
                for k in self.at.get(i * self.l + j, ()):
                    d = math.hypot(a, b) * STEP + abs(self.F[k] - p[2]) * 2
                    if d < near * 2 and (best is None or d < best[0]): best = (d, k)
        return None if best is None else best[1]
    def run(self, p, extra=(), back=False):
        """seconds from p to every place. extra = rides: (from, to, seconds)"""
        from scipy.sparse.csgraph import dijkstra; from scipy.sparse import coo_matrix
        G = self.G.T.tocsr() if back else self.G; e = [(self.node(a), self.node(b), s) for a, b, s in extra]; e = [q for q in e if None not in q]
        if e: a, b, s = zip(*e); G = G + coo_matrix((s, (a, b)), shape=G.shape).tocsr()
        k = self.node(p); assert k is not None, f"start {p} is inside something"; return dijkstra(G, indices=k)
LIFT = [((LX, LY, -480), (LX + 130, LY, -1500), 4.5), ((LX, LY, -1500), (LX, LY, -480), 4.5)]; CABLE = [((-700, -1030, -64), (-200, -4150, 300), 9), ((-200, -4150, 300), (-700, -1030, -64), 9)]
START = max(BEDS, key=lambda q: (q[0], q[1]))[:3];        # the bed that is nearest to the lobby: the hardest case for the guards
POST = (-730, 300, 176); MIDDLE = (0, -300, 0); INF = math.inf; STAND = lambda x, y, z, f: (x + 40 * math.cos(math.radians(f)), y + 40 * math.sin(math.radians(f)), z)
GOAL = {**{q["n"].title(): (*q["p"].representative_point().coords[0], q["z"]) for q in SPACE if q["n"] not in ("WAY", "DROPPER", "MINE LIFT", "SERVICE STAIRS", "CAVE STAIRS", "STAFF PASSAGE", "POLICE POST", "SERVICE CORRIDOR", *[f"ROOM {n}" for n in range(101, 113)])}, **{PLACES[k][5]: (*pl(k).centroid.coords[0], PLACES[k][2]) for k in ("court", "lawn", "shore", "fair", "camp")},
    "Split of the rock": (-200, -5200, 300), "Water towers": (-2000, 1500, 0), "Big Shaft": (-1850, 0, -1500), "Crystal Cave": (110, 0, -1500), "Stone Slides": (-1000, -1700, -1500), "Club Stairs": (560, 620, 0), "Guest Corridor": (-1000, 900, 0), "Guest Floor": (620, 200, 288), "Mine Hall": (-700, 300, -1500), "Boat Cave": (1850, -700, -270), "Old Baths": (-1100, -450, 0), "Arrival court": (40, 1400, 0), "Broken bridge": (3600, 1400, 0), "Gem Cathedral": (-4300, 0, -1500), "Wine Cellar": (-1760, -1390, -560), "Old Tunnel": (-2700, -1910, -560)}
GUN_AT = {g["n"]: (*g["at"][:2], next((f for f in (-560, -270) if abs(f - g["at"][2]) < 60), g["at"][2])) for g in GUNS}
AREA = lambda f: -701 < f < -690 or f < -3000        # deep water, canyon, the bottoms of the mine: the script brings people back from there
def job(kind):
    """one runner. guard: everything open | pris: the guards opened their doors | lock: guard doors shut | rebel: shut, and everything that breaks is broken"""
    stuff = solids(); lids = lambda *k: [(l["p"], l["z0"], l["z1"], "lid") for l in LID if not k or l["kind"] in k]; gates = lambda *k: [(g["p"], g["z0"], g["z1"], "gate") for g in GATE if g["kind"] in k]
    r = Runner(stuff + dict(guard=lids(), pris=lids() + gates("staff"), lock=lids() + gates("staff", "guard"), rebel=lids("locked", "glass") + gates("staff", "guard"))[kind]); ride = CABLE + (LIFT if kind in ("guard", "pris") else []); D = r.run(POST if kind == "guard" else START, ride)
    v = lambda p: (lambda k: float(D[k]) if k is not None else INF)(r.node(p)); out = dict(goal={n: v(p) for n, p in GOAL.items()}, tile={(a, i): v(STAND(*q[:4])) for a, l in TILES.items() for i, q in enumerate(l)}, gun={n: v(p) for n, p in GUN_AT.items()}, small=[v(p) for p in SMALL], press={p["n"]: v(p["stand"]) for p in PRESS}, beds=[v(b) for b in BEDS])
    if kind == "pris":
        H = r.run(MIDDLE, [(b, a, s) for a, b, s in ride], True); out["back"] = {n: (lambda k: k is not None and bool(np.isfinite(H[k])))(r.node(p)) for n, p in GOAL.items()}
        out["trap"] = [(round(X0 + (r.I[k] // r.l + .5) * STEP), round(Y0 + (r.I[k] % r.l + .5) * STEP), round(r.F[k])) for k in np.nonzero(np.isfinite(D) & ~np.isfinite(H))[0] if not AREA(r.F[k])]
    return kind, out
def plan_problems():
    bad = []
    for g, (k, m, s) in GAMES.items():
        q = PLACES[k]; free = P(q[1]) if k != "rock" else SPLIT_.union(MOUTH)
        if not free.buffer(1).covers(box(m[0] - s[0] / 2, m[1] - s[1] / 2, m[0] + s[0] / 2, m[1] + s[1] / 2)): bad.append(f"{g} does not fit into {q[5]}")
        if q[3] and k not in ("shaft", "bridge") and s[2] > q[3]: bad.append(f"{g} is higher than {q[5]}")
    for q in SPACE:        # a room under the ground may not look out of it: the ground has three heights
        if q["z"] > -230 or "STAIRS" in q["n"]: continue
        for n, p, z in (("hotel ground", GROUND, 0), ("terrace", TERR, -64), ("lawn", LOW, -224), ("shallow lake", SHALLOW, -340), ("deep lake", DEEP, -700), ("canyon", CANYON, -700)):
            if q["top"] + T > z and p.intersection(q["p"].buffer(T)).area > 900: bad.append(f"{q['n']} sticks out of the {n}")
    for k in BIG: x0, y0, x1, y1 = pl(k).bounds; (bad.append("too small: " + k) if min(x1 - x0, y1 - y0) < 1800 else None)
    allow = {"WAY", "CLUB STAIRS", "THE POOL", "CAVE STAIRS", "OLD TUNNEL", "SERVICE STAIRS", "MINE LIFT", "DROPPER", "STAFF PASSAGE"}
    for i, a in enumerate(SPACE):
        for c in SPACE[:i]:
            if a["z"] < c["top"] - 1 and c["z"] < a["top"] - 1 and not ({a["n"], c["n"]} & allow) and a["p"].intersection(c["p"]).area > 50: bad.append(f"{a['n']} and {c['n']} are inside each other")
    from plans import ring; road = LineString(ring(RACE) + [ring(RACE)[0]]).buffer(180); return bad + [f"{k} stands on the race road" for k, v in PLACES.items() if v[0] in ("north", "outside", "hotel") and road.intersects(P(v[1]))]
if __name__ == "__main__":
    from multiprocessing import Pool
    t0 = time.time(); bad = plan_problems()
    with Pool(4) as pool: J = dict(pool.map(job, ("guard", "pris", "lock", "rebel")))
    show = lambda v: "   -  " if v == INF else f"{v:6.1f}"; row = lambda what, n: [J[k][what][n] for k in ("pris", "guard", "lock", "rebel")]
    print(f"{'seconds':20} prisoner guard | guard doors shut: open ways, breaking everything")
    for n in sorted(GOAL, key=lambda n: J["pris"]["goal"][n]):
        a, b, c, d = row("goal", n); print(f"{n:20} {show(a)}   {show(b)} | {show(c)} {show(d)}")
        if INF in (a, b) and not (n == "Old Tunnel" and d < INF): bad.append("nobody reaches " + n)
        elif b > a and n not in ("The Pool", "Old Baths", "Guest Corridor"): bad.append(f"prisoners are first: {n}")
        if a < INF and not J["pris"]["back"][n]: bad.append("no way back from " + n)
    trap = J["pris"]["trap"]; print("floor where somebody gets stuck:", len(trap), trap[:: max(1, len(trap) // 10)]); (bad.append("places without a way back") if len(trap) > 12 else None)
    print("\nSECRETS               prisoner guard | guard doors shut: open ways, breaking everything")
    for area, l in TILES.items():
        for i, q in enumerate(l): a, b, c, d = row("tile", (area, i)); print(f"  {area:7} {q[4]:34} {show(a)} {show(b)} | {show(c)} {show(d)}"); (bad.append("tile not reached: " + q[4]) if a == INF else None)
    for g in GUNS: a, b, c, d = row("gun", g["n"]); print(f"  GUN {g['n']:12} {g['w']:14} {g['clip']:3} rounds   {show(a)} {show(b)} | {show(c)} {show(d)}"); (bad.append("gun not reached: " + g["n"]) if a == INF else None)
    for i, p in enumerate(SMALL): (bad.append(f"small thing not reached {p}") if J["pris"]["small"][i] == INF else None)
    bad += ["button not reached: " + n for n, v in J["guard"]["press"].items() if v == INF] + [f"bed in a wall {b}" for b, v in zip(BEDS, J["pris"]["beds"]) if v == INF]
    print("problems:", *(bad or ["none"]), sep="\n  "); print("%.0f s" % (time.time() - t0)); sys.exit(bool(bad))
