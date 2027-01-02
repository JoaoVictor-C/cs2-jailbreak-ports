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
# ================================================================ the baths: cabins on two floors, the empty pool
space("OLD BATHS", pl("baths"), 0, 560, "jail"); space("THE POOL", box(*BASIN), -DEPTH, 0, "pool", lamp=False); x0, y0, x1, y1 = BASIN; stair((x1, y0), (-1, 0), -(y1 - y0), 0, -DEPTH, tread=20, deep=-DEPTH)
cut = [(box(x, 340, x + w - 16, 560), 0, 160) for x, w in CABINS] + [(box(x, 340, x + w - 16, 560), 176, 336) for x, w in UPPER]; doors = []
for i, (p, z, _) in enumerate(cut): x = (p.bounds[0] + p.bounds[2]) / 2; doors.append((box(x - 40, 323, x + 40, 341), z, z + 112)); CELL.append(dict(n=f"cell_{i}", p=box(x - 41, 330, x + 41, 334), z0=z, z1=z + 112, at=[x, 332, z + 56], to=[0, 0, 110] if z else [84, 0, 0], mid=[x, 332, z + 56])); label(str(i + 1), x + 58, 322, z + 80, 270, 90)
for zs in ((0, 160), (160, 176), (176, 336), (336, 352)):
    q = box(-2900, 324, -940, 560); h = [p for p, a, b in cut + doors if a <= zs[0] and b >= zs[1]]
    if zs == (0, 160) or zs == (176, 336):        # below the lintel of the doors and above
        SOLID.append((q.difference(U(h + [p for p, a, b in doors if a == zs[0]])), zs[0], zs[0] + 112, "wall")); SOLID.append((q.difference(U(h)), zs[0] + 112, zs[1], "wall"))
    else: SOLID.append((q, *zs, "floor"))
BEDS = [[round(p.bounds[0] + (p.bounds[2] - p.bounds[0]) * u), y, z + 4, 270] for y in (500, 410) for u in (.27, .73) for p, z, _ in cut]; BEDS = [BEDS[i + 12 * k] for k in range(4) for i in range(12)]
block(-2900, 240, -900, 324, 160, 176, "floor"); block(-2900, 240, -1000, 244, 176, 212, "rail"); stair((-1000, -58), (0, 1), -84, 0, 176, deep=0); block(-1004, -58, -1000, 240, 176, 212, "rail")
pane(box(-2700, -400, -1100, 200), 556, 580); [pane(box(x, -580, x + 220, -556), 60, 440) for x in (-2700, -2340, -1980, -1620, -1260)]; hole(-904, -250, -880, -100, 0, 150)
block(-2560, -500, -2500, -440, 0, 90, "wood"); label("SILENCE", -2000, 322, 460, 270, 300); label("OLD BATHS", -892, -175, 190, 180, 90)
# ================================================================ link, police post, the ways of the guards
space("LINK", pl("link"), 0, 170, "lobby"); x0, y0, x1, y1 = pl("post").bounds; space("STAFF PASSAGE", pl("post"), 0, 160, "staff"); space("POLICE POST", pl("post"), 176, 376, "staff")
OPEN.append((box(-676, 500, -580, 770), 160, 176)); stair((-676, 500), (0, 1), -92, 176, 0, deep=0); block(-684, 500, -676, 808, 0, 212, "wall"); block(-676, 770, -580, 774, 176, 212, "rail")
hole(-800, 72, -700, 92, 0, 112); gate("staff_link", -800, 79, -700, 85, 0, 112, "STAFF", "staff"); way(-580, 120, -500, 210, 0, 112); gate("staff_hall", -569, 120, -563, 210, 0, 112, "STAFF", "staff"); hole(-780, 858, -690, 878, 0, 112); gate("staff_court", -780, 865, -690, 871, 0, 112, "STAFF", "staff")
hole(-904, 250, -880, 316, 176, 288); gate("staff_balcony", -895, 250, -889, 316, 176, 112, "STAFF", "staff"); pane(box(-904, 110, -880, 200), 216, 310); hole(-902, 770, -882, 850, 0, 150)
LAMP += [(-730, 200, 120, 900, 600), (-730, 640, 120, 900, 600)]
e = tunnel("SERVICE STAIRS", (-900, 850), (-1, 0), 80, 0, -480, cap=-8); space("SERVICE CORRIDOR", box(e[0] - 100, 356, e[0] + 2, 850), -480, -350, "staff"); hole(e[0] - 90, 336, e[0] - 10, 360, -480, -368)        # post to the boiler room, below the cabins
# ================================================================ the hall, the glass in its floor, stairs down to the club
space("PALM HALL", HALL, 0, 1060, "lobby"); hole(-580, -190, -500, 50, 0, 150); hole(-130, 520, 130, 590, 0, 150); hole(-140, -600, 140, -520, 0, 150); stair((-140, -548), (0, -1), 280, 0, -64, deep=-70)
pane(Point(0, 0).buffer(300, 8), 1056, 1080); OPEN.append((Point(0, 0).buffer(150, 8), -130, 0)); GLASS.append((Point(0, 0).buffer(150, 8), -12, 0)); [pane(box(x - 50, y - 50, x + 50, y + 50), 560, 800) for x, y in [(566 * math.cos(math.radians(a)), 566 * math.sin(math.radians(a))) for a in range(15, 375, 45)]]
space("WAY", P([(-400, 340), (-290, 430), (-350, 592), (-520, 592)]), 0, 128, lamp=False); LAMP.append((-400, 480, 100, 900, 600)); space("CLUB STAIRS", box(-540, 580, -180, 1000), -560, 150, "casino", lamp=False); gate("gate_club", -520, 566, -350, 572, 0, 128, "MIDNIGHT CLUB")
lane = [(-540, 170), (-350, 170)]; zz = [0, -144, -280, -424, -560]
for i in range(4):
    up = i % 2 == 0; x, w = lane[i % 2]; a = (x, 674 if up else 926); stair(a, (0, 1 if up else -1), -w if up else w, zz[i], zz[i + 1], deep=None)
    if i < 3: SOLID.append((box(-540, 912 if up else 580, -180, 1000 if up else 688), zz[i + 1] - 16, zz[i + 1], "floor"))
SOLID.append((box(-540, 580, -180, 674), -16, 0, "floor")); block(-370, 674, -350, 926, -560, 36, "wall"); block(-350, 670, -180, 674, 0, 40, "rail"); LAMP += [(-360, 630, 120, 900, 600), (-360, 960, -40, 900, 600), (-360, 630, -180, 900, 600), (-360, 960, -330, 900, 600)]; label("MIDNIGHT CLUB", -400, 600, 138, 90, 50)
# ================================================================ the bent wing: winter garden, kitchen, guest floor
bent = math.radians(TURN); du, dv = (math.cos(bent), math.sin(bent)), (-math.sin(bent), math.cos(bent)); Q_ = lambda u0, v0, u1, v1: P(W(u0, v0, u1, v1))
space("WINTER GARDEN", pl("gallery").difference(HALL.buffer(T)), 0, 272, "garden"); OPEN.append((Q_(470, -190, 600, 60), 0, 170)); space("KITCHEN", pl("kitchen").difference(HALL.buffer(T)), 0, 272, "staff"); OPEN.append((Q_(620, 186, 700, 214), 0, 112)); hole(1310, -950, 1334, -560, 0, 190); hole(1310, -360, 1334, -270, 0, 112)
GUEST = pl("rooms").difference(HALL.buffer(T)); space("GUEST FLOOR", GUEST, 288, 508, "room", lamp=False); OPEN.append((Q_(790, 98, 1204, 190), 272, 288)); a = E(700, 98); stair(a, du, 92, 0, 288); SOLID.append((Q_(780, 94, 1204, 98), 288, 324, "rail"))
wall = lambda *q: SOLID.append((Q_(*q).intersection(GUEST), 288, 508, "wall"))
wall(560, -56, 640, -46), wall(720, -56, 830, -46), wall(910, -56, 1020, -46), wall(1100, -56, 1500, -46); [SOLID.append((Q_(u, -56, u + 80, -46).intersection(GUEST), 400, 508, "wall")) for u in (640, 830, 1020)]; wall(770, -260, 780, -56), wall(960, -260, 970, -56)
wall(560, 198, 640, 208), wall(720, 198, 1215, 208), wall(1270, 198, 1500, 208); [SOLID.append((Q_(u, 198, v, 208).intersection(GUEST), 400, 508, "wall")) for u, v in ((640, 720), (1215, 1270))]; wall(940, 208, 950, 700)
CH = Q_(660, 560, 724, 624); OPEN.append((CH, 272, 288)); SOLID += [(Q_(650, 550, 734, 634).difference(CH).difference(Q_(650, 540, 734, 562)), 288, 320, "rail")]; label("LAUNDRY", *E(692, 690), 360, TURN - 90, 50)
LAMP += [(*E(u, v), 430, 1100, 700) for u, v in ((690, -150), (870, -150), (1060, -150), (760, 20), (1100, 20), (760, 440), (1060, 420))]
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
for n, x, y, z, f in (("RAILWAY STATION", -2200, 2682, 330, 270), ("SHOOTING CLUB", 1900, 2682, 300, 270), ("CARNIVAL HALL", -200, 4732, 420, 270), ("PALM HALL", 0, 590, 210, 90), ("PALM HALL", 0, -590, 200, 270)): label(n, x, y, z, f, 220 if z > 250 else 70)
for x in (-2300, -1700): SOLID.append((Point(x, 1325).buffer(140, 8), 0, 1100, "column")); SOLID.append((Point(x, 1325).buffer(230, 8), 1100, 1300, "roof"))
for s, x, y in (("FAIRGROUND", 3500, 4750), ("CIRCUS TENT", -3700, 4700), ("WATER TOWERS", -2000, 900)): block(x - 8, y - 8, x + 8, y + 8, 0, 200, "wood"); block(x - 260, y - 4, x + 260, y + 4, 200, 300, "wood"); label(s, x, y - 5, 250, 270, 110); label(s, x, y + 5, 250, 90, 110)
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
COLORS = dict(wall="#9a9894", jail="#b9a88a", lobby="#b79a62", staff="#4f86c4", casino="#a33b4b", garage="#62666e", vault="#4b93a3", cellar="#77716a", pool="#3aa0b8", ballroom="#8159b8", cinema="#c49a35", garden="#5f9e5a", room="#d9c08a", sports="#4d9a62", shaft="#6d7886", free="#d5d2c6", floor="#a8a49a", step="#b5b0a5", rail="#5d5a55", wood="#7a5b3e", jetty="#8a6a48", rock="#6b6258", column="#c8c4ba", roof="#2f6f5e", iron="#23272b", grille="#3c4043", brick="#8d4a36", boat="#d8d2c0", closed="#5e2c2c", shine="#ffe2a8", lawn="#58804a", low="#6b8f52", bed="#4b5f5c", terrace="#c9bfae", stone="#7d7f80", road="#4a4c50", mark="#f2ead8")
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
    return [tuple(q) for q in out] + [q for q in fill if q[0].area > 30] + [(*flat(*q), "glass") for q in GLASS] + [(p, a, b, "clip") for p, a, b in CLIPS]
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
START = BEDS[3][:3]; POST = (-730, 300, 176); MIDDLE = (0, -300, 0); INF = math.inf; STAND = lambda x, y, z, f: (x + 40 * math.cos(math.radians(f)), y + 40 * math.sin(math.radians(f)), z)
GOAL = {**{q["n"].title(): (*q["p"].representative_point().coords[0], q["z"]) for q in SPACE if q["n"] not in ("WAY", "DROPPER", "MINE LIFT", "SERVICE STAIRS", "CAVE STAIRS", "STAFF PASSAGE", "POLICE POST", "SERVICE CORRIDOR")}, **{PLACES[k][5]: (*pl(k).centroid.coords[0], PLACES[k][2]) for k in ("court", "lawn", "shore", "fair", "camp")},
    "Split of the rock": (-200, -5200, 300), "Water towers": (-2000, 1100, 0), "Big Shaft": (-1850, 0, -1500), "Crystal Cave": (110, 0, -1500), "Stone Slides": (-1000, -1700, -1500), "Club Stairs": (-400, 620, 0), "Mine Hall": (-700, 300, -1500), "Boat Cave": (1850, -700, -270), "Old Baths": (-1100, -450, 0), "Broken bridge": (3600, 1400, 0), "Gem Cathedral": (-4300, 0, -1500), "Wine Cellar": (-1760, -1390, -560), "Old Tunnel": (-2700, -1910, -560)}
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
        elif b > a and n not in ("The Pool", "Old Baths"): bad.append(f"prisoners are first: {n}")
        if a < INF and not J["pris"]["back"][n]: bad.append("no way back from " + n)
    trap = J["pris"]["trap"]; print("floor where somebody gets stuck:", len(trap), trap[:: max(1, len(trap) // 10)]); (bad.append("places without a way back") if len(trap) > 12 else None)
    print("\nSECRETS               prisoner guard | guard doors shut: open ways, breaking everything")
    for area, l in TILES.items():
        for i, q in enumerate(l): a, b, c, d = row("tile", (area, i)); print(f"  {area:7} {q[4]:34} {show(a)} {show(b)} | {show(c)} {show(d)}"); (bad.append("tile not reached: " + q[4]) if a == INF else None)
    for g in GUNS: a, b, c, d = row("gun", g["n"]); print(f"  GUN {g['n']:12} {g['w']:14} {g['clip']:3} rounds   {show(a)} {show(b)} | {show(c)} {show(d)}"); (bad.append("gun not reached: " + g["n"]) if a == INF else None)
    for i, p in enumerate(SMALL): (bad.append(f"small thing not reached {p}") if J["pris"]["small"][i] == INF else None)
    bad += ["button not reached: " + n for n, v in J["guard"]["press"].items() if v == INF] + [f"bed in a wall {b}" for b, v in zip(BEDS, J["pris"]["beds"]) if v == INF]
    print("problems:", *(bad or ["none"]), sep="\n  "); print("%.0f s" % (time.time() - t0)); sys.exit(bool(bad))
