"""District 1 of the jailbreak map: the sanctuary of the angels, a block map to walk through (João, 2026-12-29). Plan and pictures: ../../design/district1*.   NOTES.md
    python build_district1.py [--script]      then build.sh district1       Colors, Jump rope, Lasers and Dodge course are the real games (fit.py), reached on foot. Street = height 0"""
import json, math, os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shapely
from shapely.geometry import Polygon, LineString, Point, box as rect
from shapely.ops import unary_union
from common import *
import art, fit, hall, heaven as h
import plaza_ground as plaza, arena_ground as arena
from fields import GAMES, AT, HIGH
from heaven import MARBLE, GOLD, PAVE, IVORY, SHINE, FEATHER, SOFT
g = Game("district1"); R = random.Random(129); DARK, GRASS = M("dark"), art.GRASS; PANES = [M("d1_rose"), M("d1_blue"), M("d1_amber")]
def own(make): n = len(g.b.kids); make(); k = g.b.kids[n:]; del g.b.kids[n:]; return k
def turning(name, meshes, at, axis, speed, back=False):
    k = g.b.link(g.b.brush_entity(dict(classname="func_rotating", targetname=name, maxspeed=speed, fanfriction=0, spawnflags=1 + 64 + dict(z=0, x=4, y=8)[axis] + (2 if back else 0), dmg=0, solidbsp=0, volume=0, rendercolor="255 255 255", renderamt=255, disableshadows=1), meshes)); set_origin(g.E[k], *at)
# ---------------------------------------------------------------- ground from any outline, with holes: one closed body
def pieces(p):
    """convex pieces that share whole edges"""
    P = [list(t.exterior.coords)[:3] for t in shapely.constrained_delaunay_triangles(p).geoms]; P = [q if Polygon(q).exterior.is_ccw else q[::-1] for q in P]; area = lambda q: Polygon(q).area; P = [q for q in P if area(q) > .01]; again = True
    def convex(q): return all((b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0]) > 1e-3 for a, b, c in zip(q, q[1:] + q[:1], q[2:] + q[:2]))
    while again:
        again = False; edge = {(q[i], q[(i + 1) % len(q)]): k for k, q in enumerate(P) for i in range(len(q))}
        for (a, b), k in edge.items():
            m = edge.get((b, a))
            if m is None or m == k: continue
            p1, p2 = P[k], P[m]; i, j = p1.index(b), p2.index(a); q = p1[i:] + p1[:i]; w = p2[j:] + p2[:j]; new = q + w[1:-1]
            if len(new) == len(set(new)) and convex(new): P = [x for n, x in enumerate(P) if n not in (k, m)] + [new]; again = True; break
    return P
def slab(p, z0, z1, top, side=None, size=512, physics="default"):
    for q in getattr(p, "geoms", [p]):
        q = shapely.set_precision(q, .5)
        for q in getattr(q, "geoms", [q]):
            if q.area < 60: continue
            q = shapely.geometry.polygon.orient(q.simplify(.1)); tx = ((1, 0, 0, 0), (0, -1, 0, 0), size, size); f = []
            for w in pieces(q): f += [((0, 0, 1), [(*a, z1) for a in w], 0, tx), ((0, 0, -1), [(*a, z0) for a in w], 1, tx)]
            for ring in (q.exterior, *q.interiors):
                c = list(ring.coords)
                for a, b in zip(c, c[1:]): w = [(*a, z0), (*b, z0), (*b, z1), (*a, z1)]; v = normal(w); f.append((v, w, 1, art.wrap(v, 512)))
            g.b.link(g.b.mesh(f, [top, side or MARBLE], physics))
def turned(x, y, z0, z1, w, d, yaw, mat, side=None, physics="default"):
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); return h.poly(g, [(x + a * c - b * s, y + a * s + b * c) for a, b in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2))], z0, z1, mat, side, physics=physics)
def ramp(a, b, za, zb, mat=PAVE):
    """a, b = the two ends, (left, right) each. Two halves: four corners are never quite flat"""
    P = [(*a[0], za), (*a[1], za), (*b[1], zb), (*b[0], zb)]; P = P if Polygon([p[:2] for p in P]).exterior.is_ccw else P[::-1]
    for t in ((0, 1, 2), (0, 2, 3)):
        w = [P[i] for i in t]; lo = [(x, y, z - 40) for x, y, z in w]; f = [(normal(w), w, 0, ((1, 0, 0, 0), (0, -1, 0, 0), 512, 512)), ((-normal(w)[0], -normal(w)[1], -normal(w)[2]), lo[::-1], 1)]
        for i in range(3): j = (i + 1) % 3; q = [lo[i], lo[j], w[j], w[i]]; v = normal(q); f.append((v, q, 1, art.wrap(v, 512)))
        g.b.link(g.b.mesh(f, [mat, MARBLE], "default"))
def steps(x0, y0, x1, y1, way, z0, z1, n, deep=60, flush=0):
    """from z0 at the beginning to z1 at the end of the rectangle. way = +x -x +y -y. flush = 1: the last step is the floor itself"""
    for i in range(n - flush):
        a, b = i / n, (i + 1) / n; z = z0 + (z1 - z0) * (i + (z1 > z0)) / n; z = z if z1 > z0 else z0 + (z1 - z0) * (i + 1) / n; a, b = (a, b) if way[0] == "+" else (1 - b, 1 - a)
        r = ((x0 + (x1 - x0) * a, y0), (x0 + (x1 - x0) * b, y1)) if way[1] == "x" else ((x0, y0 + (y1 - y0) * a), (x1, y0 + (y1 - y0) * b)); g.block((*r[0], z - deep), (*r[1], z), MARBLE)
def rock(outline, top, deep, seed, hole=None, c=None, size=500, down=-420):
    """pale rock below an isle. hole = a shaft around c, for the pit of Colors"""
    p = Polygon(outline).buffer(12, join_style=2); cx, cy = c or p.centroid.coords[0]; A = sorted({round(math.degrees(math.atan2(y - cy, x - cx)) % 360, 1) for x, y in list(p.exterior.coords)[:-1]} | {i * 7.5 for i in range(48)} | ({45., 135., 225., 315.} if hole else set())); A = [a for a, b in zip(A, [-9] + A) if a - b > 1.5 or a in (45, 135, 225, 315)]
    def hit(a):
        l = LineString([(cx, cy), (cx + 9000 * math.cos(math.radians(a)), cy + 9000 * math.sin(math.radians(a)))]).intersection(p); return max((q for s in getattr(l, "geoms", [l]) for q in s.coords), key=lambda q: math.hypot(q[0] - cx, q[1] - cy))
    ro = [hit(a) for a in A]
    if not hole: return art.island(g, ro, top, deep, seed, IVORY, rock=IVORY)
    low, tip = art.under(ro, top, deep, seed, 7); sq = [(cx + size * math.cos(math.radians(a)) / max(abs(math.cos(math.radians(a))), abs(math.sin(math.radians(a)))), cy + size * math.sin(math.radians(a)) / max(abs(math.cos(math.radians(a))), abs(math.sin(math.radians(a))))) for a in A]
    art.loft(g, (cx, cy, down), [[(*q, down) for q in sq], [(*q, top) for q in sq], [(*q, top) for q in ro], *low], tip, [IVORY] * (len(low) + 4))
# ---------------------------------------------------------------- the plan
TOWN = [(-1300, -650), (-1280, -50), (-1230, 900), (-1050, 1450), (-300, 1650), (250, 1520), (430, 1230), (470, 700), (440, 180), (560, -100), (520, -700), (520, -1150), (330, -1420), (-300, -1500), (-900, -1400), (-1200, -1100)]
NAVE = [(700, 330), (690, 1300), (720, 1670), (1450, 1830), (2050, 1640), (2190, 900), (2130, 150), (1500, 180), (1050, 90)]
GARDEN = [(1480, -700), (1600, -330), (1850, -90), (2150, -110), (2330, -420), (2280, -900), (2100, -1350), (1700, -1450), (1480, -1250)]
RING = [(-1560, 1760), (-1190, 1700), (-960, 1960), (-1120, 2230), (-1500, 2260), (-1690, 2010)]
STONES = [(-390, 1790, 70, 40), (-590, 1900, 55, 95), (-740, 1800, 60, 150), (-870, 1690, 50, 205), (-1040, 1650, 60, 255)]
ROAD = [(-2150, -640), (-1290, -560), (-1290, -130), (-2150, -330)]; CHAPEL = [(750, 350), (1940, 350), (1940, 1560), (1310, 1640), (750, 1560)]
GLASS = rect(-816, -216, 116, 716); NET = rect(904, 554, 1756, 1406); NOTCH = rect(-560, -1700, -340, -1440); WATCHER = (330, -450)
HALLS = dict(whole=[(-1180, 780), (-930, 820), (-930, 1220), (-1080, 1240)], cracked=[(-760, 1010), (-330, 1010), (-330, 1420), (-700, 1380)], open=[(-130, 1080), (330, 1000), (330, 1300), (-60, 1420)], chains=[(-1010, -1220), (-650, -1290), (-650, -880), (-1130, -880)], fallen=[(1740, -1220), (2060, -1160), (2060, -860), (1780, -900)])
flat = lambda pts, w: LineString(pts).buffer(w / 2, cap_style=2, join_style=2)
WALK = unary_union([flat([(-1180, -330), (-720, -540), (-150, -640), WATCHER], 140), flat([WATCHER, (480, -300), (500, 330)], 140), flat([(500, 320), (735, 410), (1280, 410)], 100), flat([(-150, -640), (-330, -1360)], 120), rect(-1265, -400, -1105, -260), Point(WATCHER).buffer(170, 12), flat([(-1250, -330), (-1400, -312), (-1600, -225), (-1740, -120), (-1740, -40)], 116)])
town = Polygon(TOWN).difference(GLASS).difference(NOTCH); nave = Polygon(NAVE).difference(NET)
NAMES = LineString([(425, -1205), (380, -1290), (300, -1372), (150, -1398), (-20, -1412), (-175, -1428)]); BAD = []
SRC = os.path.join(CS2, "content", "csgo_addons", "jail_sky_games"); T = [(-2050 + 75 * i, y, 4, 5) for i in range(8) for y in (-440, -500)]; CELLS = plaza.jails(SRC); CT = hall.SPAWN
solid = unary_union([Polygon(q).buffer(26) for q in HALLS.values()] + [NAMES.buffer(24)]); ground = [(Polygon(TOWN).difference(GLASS).difference(NOTCH), 0), (nave, 64), (Polygon(GARDEN), 0), (Polygon(ROAD), 0), (rect(-2080, 30, -1670, 1040), HIGH)] + arena.GROUND
for x, y, z, _ in T + CT:
    if not (any(p.contains(Point(x, y).buffer(20)) and abs(z - 4 - q) < 1 for p, q in ground) and not solid.intersects(Point(x, y).buffer(18))): BAD.append(("spawn", x, y))
for n, q in GAMES.items():
    for x, y, z in [[p[i] + q["at"][i] for i in range(3)] for p in q["street"]]:
        if not (any(p.contains(Point(x, y).buffer(20)) and abs(z - 4 - w) < 1 for p, w in ground) and not solid.intersects(Point(x, y).buffer(18))): BAD.append(("street", n, x, y, z))
assert not BAD, BAD
JOBS = {n: fit.job(n) for n in GAMES}        # the seven games at the same time, each in its own process
# ---------------------------------------------------------------- the isles
slab(town, -60, 0, PAVE); rock(TOWN, -61, 1500, 3, True, AT["colors"][:2]); slab(nave, 4, 64, PAVE); rock(NAVE, 3, 1100, 5); slab(Polygon(GARDEN), -60, 0, GRASS, IVORY, 256); rock(GARDEN, -61, 900, 8); slab(Polygon(RING), 260, 320, PAVE); rock(RING, 259, 700, 11)
for i, (x, y, r, z) in enumerate(STONES): p = [(x + r * R.uniform(.85, 1.05) * math.cos(a), y + r * R.uniform(.85, 1.05) * math.sin(a)) for a in (2 * math.pi * k / 9 for k in range(9))]; slab(Polygon(p).convex_hull, z - 24, z, PAVE); rock(p, z - 25, r * 2.4, 20 + i)
slab(Polygon(ROAD), -40, 0, PAVE); ramp(((440, 590), (455, 860)), ((735, 620), (735, 900)), 0, 64); ramp(((1880, -110), (2110, -130)), ((1870, 180), (2100, 170)), 0, 64)
steps(-560, -1650, -340, -1440, "-y", 0, -160, 10)
slab(flat([(1480, -950), (1700, -780), (1960, -640), (2010, -330), (1990, -110)], 130).intersection(Polygon(GARDEN)), -8, 1.2, PAVE)        # the path in the garden
# processional ways: golden lines in the paving, and statues along them
def line(pts, w=6): slab(flat(pts, w).intersection(town), -4, .8, GOLD, GOLD, physics="none")
for o in (-95, 95): line([(-1290, -345 + o), (-1000, -330 + o), (-880, -300 + o)]); line([(-450 + o, -230), (-450 + o, -420), (-450 + o, -1440)]); line([(120, 260 + o * .9), (440, 640 + o)])
def statue(x, y, z, yaw, size=1.0, tall=70, model=None):
    turned(x, y, z, z + 12, 84, 84, yaw, MARBLE); turned(x, y, z + 12, z + tall, 58, 58, yaw, MARBLE); turned(x, y, z + tall, z + tall + 7, 68, 68, yaw, GOLD)
    g.model(model, (x, y, z + tall + 7), yaw, size, solid=False) if model else g.prop(h.ANGEL, (x, y, z + tall + 7), yaw, size)
for x, y, yaw, s in ((-1000, -205, 300, 1.0), (-935, -480, 60, .9), (-610, -760, 0, 1.0), (-300, -960, 180, .85), (190, -150, 150, .9), (260, 760, 200, 1.05)): statue(x, y, 0, yaw, s)
# low broken walls along the edge: they stop a careless step, and there are gaps
def curb(outline, z, keep, seed, miss=.34):
    Q = random.Random(seed); keep = unary_union(keep).buffer(30); c = outline + outline[:1]
    for a, b in zip(c, c[1:]):
        l = math.dist(a, b); n = max(1, round(l / 108)); yaw = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])); nx, ny = -(b[1] - a[1]) / l, (b[0] - a[0]) / l
        for i in range(n):
            t = (i + .5) / n; x, y = a[0] + (b[0] - a[0]) * t + nx * 14, a[1] + (b[1] - a[1]) * t + ny * 14
            if Q.random() < miss or Point(x, y).buffer(50).intersects(keep): continue
            high = Q.choice((26, 32, 38, 38)); turned(x, y, z, z + high, l / n * Q.uniform(.8, .97), 16, yaw, MARBLE); high == 38 and turned(x, y, z + 38, z + 43, l / n * .8, 20, yaw, GOLD)
bridge = rect(480, -1022, 1520, -878); cause = Polygon([(440, 590), (735, 620), (735, 900), (455, 860)]); link = Polygon([(1880, -110), (2110, -130), (2100, 170), (1870, 180)])
curb(TOWN, 0, [rect(480, -1240, 540, -1160), bridge, cause, Polygon(ROAD), NOTCH, rect(-420, 1560, -250, 1700), flat([(440, -1190), (230, -1420), (-190, -1470)], 40)], 1); curb(NAVE, 64, [cause, link, Polygon(CHAPEL)], 2); curb(GARDEN, 0, [rect(1450, -1330, 1560, -1230), bridge, link], 3, .55); curb(RING, 320, [rect(-1250, 1640, -1000, 1800), rect(-1700, 1720, -1500, 1880)], 4, .5)
for a, b in ((ROAD[0], ROAD[1]), (ROAD[2], ROAD[3])):
    l = math.dist(a, b); yaw = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
    for i in range(8): t = (i + .5) / 8; x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t; i != 5 and turned(x, y, 0, 34, l / 8 * .9, 14, yaw, MARBLE)
# the gate in the west, to the plaza
for y in (-618, -352): h.column(g, -2120, y, 0, 420, 28)
turned(-2120, -485, 420, 452, 60, 350, 0, MARBLE); turned(-2120, -485, 452, 466, 72, 366, 0, GOLD); h.torus(g, (-2120, -485, 560), 70, 7, (1, 0, 0), SHINE, 40, 10)
# the secret way: stones in the clouds, behind the first stone of the hall of names, below the rope, up to the garden. Whoever falls is brought back by the script of the rope
SECRET = [(560, -1225, -45), (668, -1262, -90), (800, -1235, -130), (935, -1255, -140), (1070, -1230, -140), (1205, -1258, -130), (1335, -1235, -90), (1440, -1285, -45)]
for i, (x, y, z) in enumerate(SECRET):
    p = [(x + R.uniform(44, 52) * math.cos(a), y + R.uniform(44, 52) * math.sin(a)) for a in (2 * math.pi * k / 9 for k in range(9))]; slab(Polygon(p).convex_hull, z - 20, z, PAVE); rock(p, z - 21, 110, 40 + i)
for x, y, z in ((600, -1320, -60), (735, -1330, -90), (870, -1335, -100), (1000, -1330, -105), (1140, -1335, -100), (1270, -1330, -85), (1390, -1360, -60), (735, -1165, -150), (1000, -1160, -165), (1270, -1165, -150)): h.cloud(g, x, y, z, 105, R, balls=5)
# ---------------------------------------------------------------- the white bridge of the guards
def arch(p0, p1, z, thick=30, foot=96):
    """bow between two columns"""
    l = math.dist(p0, p1); u = ((p1[0] - p0[0]) / l, (p1[1] - p0[1]) / l); s = (-u[1] * thick / 2, u[0] * thick / 2); n = 10; low = lambda t: z - 10 - (foot - 10) * abs(2 * t - 1) ** 2.4; f = []
    P = lambda t, e, q: (p0[0] + (p1[0] - p0[0]) * t + e * s[0], p0[1] + (p1[1] - p0[1]) * t + e * s[1], q); add = lambda w, way: f.append((lambda v: (v if sum(a * b for a, b in zip(v, way)) > 0 else tuple(-a for a in v), w, 0))(normal(w)))
    for i in range(n):
        a, b = i / n, (i + 1) / n
        for e in (-1, 1): add([P(a, e, low(a)), P(b, e, low(b)), P(b, e, z), P(a, e, z)], (e * s[0], e * s[1], 0))
        add([P(a, -1, low(a)), P(b, -1, low(b)), P(b, 1, low(b)), P(a, 1, low(a))], (0, 0, -1)); add([P(a, -1, z), P(b, -1, z), P(b, 1, z), P(a, 1, z)], (0, 0, 1))
    for t, w in ((0, -1), (1, 1)): add([P(t, -1, low(t)), P(t, 1, low(t)), P(t, 1, z), P(t, -1, z)], (w * u[0], w * u[1], 0))
    g.b.link(g.b.mesh(f, [MARBLE], "none"))
slab(WALK, HIGH - 24, HIGH, PAVE); slab(WALK.buffer(5, join_style=2).difference(WALK.buffer(-1, join_style=2)), HIGH - 14, HIGH - 5, GOLD, GOLD, physics="none")
rail = WALK.difference(WALK.buffer(-10, join_style=2)).difference(unary_union([rect(-1256, -290, -1114, -240), rect(1240, 368, 1300, 452), rect(-1830, -110, -1650, 20), plaza.WALK.buffer(-6, cap_style=2)])); slab(rail, HIGH, HIGH + 30, MARBLE); slab(rail.buffer(1.5, join_style=2), HIGH + 30, HIGH + 34, GOLD, GOLD, physics="none")
steps(-1256, -260, -1114, 76, "+y", HIGH, 0, 12, flush=1); steps(1280, 368, 1504, 452, "+x", HIGH, 64, 8, flush=1)
land = unary_union([town, nave, GLASS]); busy = unary_union([GLASS.buffer(40), NET.buffer(30), cause.buffer(20), Polygon(ROAD), *[Polygon(q) for q in HALLS.values()]])
def carry(pts, w):
    """pairs of columns below the bridge with bows between them, where there is ground"""
    old = None
    for a, b in zip(pts, pts[1:]):
        l = math.dist(a, b); n = max(1, round(l / 210)); u = ((b[0] - a[0]) / l, (b[1] - a[1]) / l)
        for i in range(n + 1):
            x, y = a[0] + u[0] * l * i / n, a[1] + u[1] * l * i / n; q = [(x - u[1] * e * w, y + u[0] * e * w) for e in (-1, 1)]; z = 64 if nave.contains(Point(x, y)) else 0
            if i == 0 and a != pts[0]: continue
            if not all(land.contains(Point(p).buffer(22)) and not busy.intersects(Point(p).buffer(22)) for p in q) or math.dist((x, y), WATCHER) < 185: old = None; continue
            for p in q: h.column(g, *p, z, HIGH - 24 - z, 15)
            if old and z == old[1]: [arch(o, p, HIGH - 24) for o, p in zip(old[0], q)]
            old = (q, z)
carry([(-1100, -366), (-720, -540), (-150, -640), WATCHER], 52); carry([(-170, -720), (-318, -1310)], 44); carry([WATCHER, (480, -300), (500, 330)], 52); carry([(790, 410), (1250, 410)], 34)
# the watcher: a pillar with the eye of a seraph on top, the guards stand around it
h.lathe(g, (*WATCHER, 0), [(120, 168), (104, 150), (84, 130), (78, 40), (92, 26), (104, 18), (104, 0)], [MARBLE, GOLD, MARBLE, GOLD, MARBLE, MARBLE], 28, "default"); h.lathe(g, (*WATCHER, HIGH), [(66, 560), (66, 548), (46, 520), (40, 510), (34, 40), (46, 28), (52, 14), (52, 0)], [MARBLE, GOLD, GOLD, MARBLE, GOLD, MARBLE, MARBLE], 28, "default"); g.seraph("watcher", (*WATCHER, HIGH + 560), 150, 1.15)
for z in (330, 520): h.torus(g, (*WATCHER, z), 46, 4, (0, 0, 1), SHINE, 40, 8)
# ---------------------------------------------------------------- the hall where the angels sleep: armory of the guards
N0 = len(g.b.kids); GATES, GUNS = hall.build(g, slab, rock, rect, Polygon, PANES, DARK, own, turning)
for k in g.b.kids[N0:]:        # things inside the hall are not drawn from far away: it has only a few windows
    if g.E[k]["t"] == "CMapEntity" and name(g.E, g.E[k]) != "armory_door" and str(props(g.E, g.E[k]).get("classname", ["", ""])[1]).startswith("prop_"): setp(g.E, g.E[k], "fademindist", 2300); setp(g.E, g.E[k], "fademaxdist", 2600)
# ---------------------------------------------------------------- three open shrines in the north
def shrine(name, high, roof, seed, short=0.):
    p = Polygon(HALLS[name]); c = p.centroid.coords[0]; Q = random.Random(seed); slab(p.buffer(26, join_style=2), 0, 8, MARBLE); slab(p, 8, 16, PAVE); inner = p.buffer(-34, join_style=2); l = inner.exterior.length; n = round(l / 128); P = [inner.exterior.interpolate(l * i / n).coords[0] for i in range(n)]
    for x, y in P:
        k = Q.uniform(.3, .85) if Q.random() < short else 1
        if k == 1: h.column(g, x, y, 16, high - 16, 20)
        else: h.lathe(g, (x, y, 16), [(9, (high - 16) * k + 9), (17, (high - 16) * k), (20, 26), (23, 24), (23, 18), (28, 16), (28, 0)], [MARBLE, MARBLE, GOLD, GOLD, MARBLE, MARBLE], 14, "default")
    ring = p.difference(p.buffer(-66, join_style=2)); return p, c, ring
p, c, ring = shrine("whole", 300, True, 1); slab(ring, 300, 330, MARBLE); slab(ring.buffer(8, join_style=2), 330, 342, GOLD, GOLD); slab(p.buffer(-4, join_style=2), 342, 372, MARBLE); slab(p.buffer(-34, join_style=2), 372, 396, MARBLE); slab(p.buffer(-64, join_style=2), 396, 416, MARBLE); g.model("angel", (*c, 16), 300, 1.0); h.torus(g, (c[0], c[1], 470), 60, 7, (0, 0, 1), SHINE, 40, 10)
p, c, ring = shrine("cracked", 330, True, 2, .2); cut = rect(-800, 1000, -470, 1440); slab(ring.intersection(cut), 330, 362, MARBLE); slab(p.intersection(rect(-800, 1000, -560, 1440)).buffer(-6, join_style=2), 362, 384, MARBLE); g.model("hourglass", (c[0] - 60, c[1], 16), 270, 1.5, solid=False)
for x, y, yaw, l in ((-430, 1130, 24, 150), (-400, 1290, 70, 120), (-470, 1215, 130, 80)): turned(x, y, 16, 46, l, 40, yaw, MARBLE)        # the piece of the roof that came down
p, c, ring = shrine("open", 280, False, 5, .5); h.lathe(g, (*c, 16), [(70, 22), (78, 22), (84, 0)], [GOLD, MARBLE], 28, "default"); h.disc(g, c, 66, 30, 36, art.WATER, MARBLE, 24); h.torus(g, (*c, 150), 54, 6, (.3, -.5, 1), SHINE, 40, 10)
# ---------------------------------------------------------------- the chain hall: chains of light begin here and go up to where the monsters are
p, c, ring = shrine("chains", 300, False, 7); slab(ring, 300, 330, MARBLE); slab(ring.buffer(8, join_style=2), 330, 342, GOLD, GOLD); h.lathe(g, (*c, 16), [(46, 34), (60, 26), (64, 0)], [GOLD, MARBLE], 28, "default")
def chain(a, b, r=17, thick=3.4, name=None):
    l = math.dist(a, b); d = [(q - p) / l for p, q in zip(a, b)]; n = max(2, round(l / (r * 1.62)))
    for i in range(n): t = i / (n - 1); h.torus(g, tuple(p + (q - p) * t for p, q in zip(a, b)), r, thick, (0, 1, 0) if i % 2 else (1, 0, 0), SHINE, 12, 5)
chain((*c, 50), (c[0], c[1], 1500), 24, 4.6)
for k, (dx, dy) in enumerate(((-130, -110), (110, -130), (140, 90), (-150, 100))): h.lathe(g, (c[0] + dx, c[1] + dy, 16), [(16, 22), (26, 16), (28, 0)], [GOLD, MARBLE], 20, "default"); chain((c[0] + dx, c[1] + dy, 36), (c[0] + dx * 2.6, c[1] + dy * 2.6, 1300 + 60 * k))
PLAZA = plaza.build(g, dict(slab=slab, turned=turned, statue=statue, curb=curb, chain=chain, arch=arch, steps=steps, own=own, turning=turning, R=random.Random(77), WALK=WALK), SRC)
ARENA = arena.build(g, dict(slab=slab, turned=turned, statue=statue, curb=curb, arch=arch, steps=steps, ramp=ramp, rock=rock, own=own, turning=turning, PLAZA=plaza.LAND))
# ---------------------------------------------------------------- the hall of names: a stone for every monster that was caught. The last one is empty
way = NAMES
for i in range(13):
    q = way.interpolate(way.length * i / 12); e = way.interpolate(way.length * min(1, i / 12 + .02)), way.interpolate(way.length * max(0, i / 12 - .02)); yaw = math.degrees(math.atan2(e[0].y - e[1].y, e[0].x - e[1].x)); tall = 176 + 18 * math.sin(i * 1.9) + (40 if i == 12 else 0); inside = math.radians(yaw - 90); s = 1 if math.cos(inside) * (150 - q.x) + math.sin(inside) * (-1000 - q.y) > 0 else -1; n = (math.cos(inside) * s, math.sin(inside) * s)
    turned(q.x, q.y, 0, 12, 48, 34, yaw, MARBLE); turned(q.x, q.y, 12, tall, 38, 16, yaw, MARBLE); turned(q.x, q.y, tall, tall + 7, 42, 20, yaw, GOLD)
    if i < 12: turned(q.x + n[0] * 8.5, q.y + n[1] * 8.5, 54, tall - 14, 30, 2, yaw, GOLD, DARK, "none"); g.text("I II III IV V VI VII VIII IX X XI XII".split()[i], (q.x + n[0] * 10.4, q.y + n[1] * 10.4, tall - 40), math.degrees(math.atan2(n[1], n[0])), .25, "255 205 100 255", "", 64)
# ---------------------------------------------------------------- the ruined chapel around the lasers
hole = unary_union([rect(730, 625, 770, 885), rect(730, 340, 770, 475), rect(1712, 330, 1908, 370)]); Q = random.Random(44); ch = CHAPEL + CHAPEL[:1]
for a, b in zip(ch, ch[1:]):
    l = math.dist(a, b); n = 2 * round(l / 210) + 1; yaw = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])); w = l / n
    for i in range(n):
        t = (i + .5) / n; x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t; part = LineString([(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n), (a[0] + (b[0] - a[0]) * (i + 1) / n, a[1] + (b[1] - a[1]) * (i + 1) / n)]).buffer(12, cap_style=2).difference(hole)
        if part.area < 300: continue
        top = 64 + Q.choice((300, 340, 340, 380) if y < 1500 else (190, 250, 340)); cutoff = part.area < w * 24 * .8
        if i % 2 == 0 or cutoff: slab(part.buffer(4, join_style=2) if not cutoff else part, 64, top, MARBLE); slab(part.buffer(8, join_style=2) if not cutoff else part, top, top + 8, GOLD if top > 380 else MARBLE); continue
        slab(part, 64, 108, MARBLE)
        if Q.random() < .72: turned(x, y, 108, 108 + Q.choice((90, 150, 212)), w, 3, yaw, PANES[i // 2 % 3], physics="convex_single")
        if Q.random() < .6: slab(part, 320, 356, MARBLE)
for x, y, yaw, l in ((830, 1480, 20, 130), (1850, 1470, 100, 110), (1880, 700, 80, 90)): turned(x, y, 64, 100, l, 44, yaw, MARBLE)
# ---------------------------------------------------------------- the garden of fallen feathers, with a broken statue
c = Polygon(HALLS["fallen"]).centroid.coords[0]; h.lathe(g, (*c, 0), [(92, 40), (104, 34), (112, 0)], [GOLD, MARBLE], 32, "default"); g.prop(h.ANGEL, (c[0] - 60, c[1] - 40, 52), 40, 1.9, (78, 0)); turned(c[0] + 130, c[1] + 60, 0, 52, 90, 62, 33, MARBLE); turned(c[0] - 150, c[1] - 90, 0, 30, 70, 50, 70, MARBLE)
for x, y, a, up, l in ((1660, -560, 30, 58, 330), (1820, -400, 140, 70, 260), (2180, -560, 200, 50, 380), (2210, -820, 170, 66, 300), (1690, -1330, 70, 62, 340), (1900, -1330, 110, 74, 240), (2150, -260, 250, 55, 300), (1570, -640, 300, 72, 210)):
    m, k = math.radians(a), math.radians(up); d = (math.cos(m) * math.cos(k), math.sin(m) * math.cos(k), math.sin(k)); h.blade(g, (x - d[0] * 24, y - d[1] * 24, -20), d, (-math.sin(m), math.cos(m), 0), l, l * .26, 40, 8, physics="default")
path = flat([(1480, -950), (1700, -780), (1960, -640), (2010, -330), (1990, -110)], 170); green = Polygon(GARDEN).buffer(-40).difference(path).difference(Point(c).buffer(130)); k = 0
while k < 46:
    x, y = R.uniform(1480, 2330), R.uniform(-1450, -90)
    if green.contains(Point(x, y)): art.plant(g, R.choice(("fern", "leaf", "hosta", "fern")), (x, y, 0), R, (.8, 1.5)); k += 1
# ---------------------------------------------------------------- the ring of feathers, turns around a light. Only by jumping over the stones
c = Polygon(RING).centroid.coords[0]; eye = (c[0], c[1], 620)
def wheel():
    h.torus(g, eye, 120, 8, (0, 1, 0), GOLD, 48, 10)
    for i in range(18): a = math.radians(20 * i); d = (math.cos(a), 0, math.sin(a)); h.blade(g, tuple(eye[j] + d[j] * 118 for j in range(3)), d, (-math.sin(a), .35, math.cos(a)), 170 if i % 2 else 130, 52, 0, 7)
turning("feather_ring", own(wheel), eye, "y", 9); h.lathe(g, (*eye[:2], eye[2] - 46), [(4, 92), (30, 78), (44, 58), (46, 46), (44, 34), (30, 14), (4, 0)], SHINE, 28); h.lathe(g, (c[0], c[1], 320), [(60, 30), (74, 24), (84, 0)], [GOLD, MARBLE], 28, "default")
# ---------------------------------------------------------------- the four games
for n in GAMES: fit.place(g, n, GAMES[n], JOBS[n])
h.cloud(g, 1000, -590, -190, 260, R, balls=6); h.cloud(g, -450, -2420, -330, 260, R, balls=6)
# ---------------------------------------------------------------- the sky: things that fly, only to look at
art.sky(g, (-1300, 900), tint="255 236 214", haze="255 226 190", clouds=(8800, 10800))
def boat(x, y, z):        # a boat made of feathers
    h.blade(g, (x - 260, y, z), (1, 0, .10), (0, 1, 0), 560, 190, 60, 16); h.blade(g, (x - 230, y, z + 20), (1, 0, .22), (0, .3, 1), 470, 120, 0, 9); h.blade(g, (x - 40, y, z + 20), (-.25, 0, 1), (1, 0, .25), 460, 200, 60, 9); h.torus(g, (x - 160, y, z + 520), 40, 5, (0, 0, 1), SHINE, 28, 8)
for i, (r, a, z, v) in enumerate(((3300, 200, 1500, .55), (4300, 40, 1950, .4), (3000, 100, 1150, .5))):
    m = math.radians(a); turning(f"boat_{i}", own(lambda: boat(r * math.cos(m), r * math.sin(m), z)), (200, 0, z), "z", v, i == 1)
for x, y, z, l, t in ((-2560, -1500, 260, 380, 24), (2700, 600, 420, 460, -30), (900, 2500, 260, 420, 60), (-500, -3000, 200, 360, 15), (2500, -1800, 500, 300, 75)):        # pieces of old temples
    d = (math.sin(math.radians(t)), .2, math.cos(math.radians(t))); u = (d[2], 0, -d[0]); n = 16; w = (d[1] * u[2] - d[2] * u[1], d[2] * u[0] - d[0] * u[2], d[0] * u[1] - d[1] * u[0]); L = lambda s, r: [tuple(o + d[i] * s + r * (math.cos(2 * math.pi * j / n) * u[i] + math.sin(2 * math.pi * j / n) * w[i]) for i, o in enumerate((x, y, z))) for j in range(n)]; art.loft(g, tuple(o + d[i] * (l + 12) for i, o in enumerate((x, y, z))), [L(l, 46), L(l - 30, 70), L(l - 60, 44), L(40, 50), L(0, 38)], (x, y, z), [IVORY, MARBLE, GOLD, MARBLE, MARBLE, IVORY])
for x, y, z, s, t in ((-9900, 900, 700, 4, (20, 14)), (3100, -600, 100, 5, (-18, 30))): g.prop(h.ANGEL, (x, y, z), R.uniform(0, 360), s, t)
for k, (x, y, z, w) in enumerate(((-5200, 7400, -500, 560), (5200, 2700, -500, 560), (700, -4700, -500, 480), (-4900, -5200, -500, 440), (4600, -3300, -300, 420))): art.far_island(g, x, y, z, w, 70 + k, 5)
for out, z, w in ((TOWN, -130, 190), (NAVE, -80, 170), (GARDEN, -140, 170)):
    e = Polygon(out).buffer(20).exterior; n = round(e.length / 420)
    for i in range(n):
        x, y = e.interpolate(e.length * (i + R.random() * .6) / n).coords[0]
        if not (-760 < x < -140 and y < -1300) and not (480 < x < 1520 and -1180 < y < -720): h.cloud(g, x, y, z + R.uniform(-60, 0), w * R.uniform(.7, 1.3), R, balls=5)
h.wing(g, (60, 2350, -300), 1, 1700); h.wing(g, (-160, 2350, -300), -1, 1500); h.torus(g, (-50, 2350, 1750), 330, 20, (0, -1, .2), SHINE, 64, 12)        # far in the north the halo of the plane above
for x, y in ((-950, -650), (0, -900), (-900, 700), (250, 900), (2000, -700), (1850, 500)): g.lamp((x, y, 330), 110, 1000, "255 236 206")
for lo, hi, v in (((-1320, -1520, -20), (600, 1700, 620), 96), ((640, 60, 40), (2220, 1860, 620), 96), ((1440, -1480, -20), (2360, -60, 500), 96), ((-1000, -2300, -300), (100, -1400, 300), 96), ((500, -1250, -200), (1500, -650, 420), 96), ((-2300, -3100, -600), (2500, 2400, 1500), 224), ((-4300, -4300, -700), (4700, 4300, 1700), 560)): g.b.probe(lo, hi, v)
g.sound("click", "ui/menu_accept", 500, .6); g.sound("no", "ui/armsrace_level_down", 500, .5); g.sound("open", "ambient/cbble/chain_gate_b_02", 9000, 1); g.sound("near", "ui/csgo_ui_contract_type1", 420, .25); g.sound("door", "ui/armsrace_knife_reached_swish", 900, .5); [g.fx(f"burst_{i}", "particles/explosions_fx/bumpmine_detonate_sparks.vpcf") for i in range(4)]; g.b.cubemap((-300, -330, 260), (-1400, -1600, -300), (640, 1750, 1400), 1); g.b.cubemap((1330, 980, 260), (640, 60, 0), (2250, 1880, 1200), 2); g.b.cubemap((1900, -600, 200), (640, -1500, -300), (2400, 60, 1200), 2)
if __name__ == "__main__":
    if "--script" not in sys.argv: lit("dark", (30, 38, 56), line=1); glow("d1_rose", (1., .5, .62), alpha=.42); glow("d1_blue", (.45, .7, 1.), alpha=.42); glow("d1_amber", (1., .8, .4), alpha=.42); art.materials(); h.materials(); hall.materials(); plaza.materials()
    if "--script" not in sys.argv: put("maps/scripts/district1_names.json", json.dumps(sorted({name(g.E, g.E[i]) for i in g.b.kids if g.E[i]["t"] == "CMapEntity"} - {""})))        # for the test
    g.finish(dict(back=[list(p) for p in T], low=-880, doors=GATES, guns=GUNS, plaza=PLAZA, arena=ARENA), CELLS, CT, moon=h.SUN, sun=(40, 128))
