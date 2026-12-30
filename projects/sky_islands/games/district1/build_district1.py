"""District 1 of the jailbreak map: the sanctuary of the angels, a block map to walk through (JoÃ£o, 2026-12-29). Plan and pictures: ../../design/district1*.   NOTES.md
    python build_district1.py [--script]      then build.sh district1       Colors, Jump rope, Lasers and Dodge course are the real games (fit.py), reached on foot. Street = height 0"""
import json, math, os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shapely
import shapely.affinity
from shapely.geometry import Polygon, LineString, Point, box as rect
from shapely.ops import unary_union
from common import *
import art, fit, hall, heaven as h
import plaza_ground as plaza, arena_ground as arena
from fields import GAMES, AT, HIGH
from sanctuary import PAVE, grove
from heaven import MARBLE, GOLD, IVORY, SHINE, FEATHER, SOFT
import sanctuary, meridian
MARBLE = meridian.STONE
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
    """With two existing landings, n risers need n-1 treads spanning the entire run."""
    count = n - flush
    rise = (z1 - z0) / n
    assert count > 0 and abs(rise) <= 16
    for i in range(count):
        k = i if way[0] == "+" else count - 1 - i
        a, b = k / count, (k + 1) / count
        if way[1] == "x":
            lo, hi = (x0+(x1-x0)*a, y0), (x0+(x1-x0)*b, y1)
        else:
            lo, hi = (x0, y0+(y1-y0)*a), (x1, y0+(y1-y0)*b)
        z = z0 + rise * (i+1)
        g.block((*lo, z-deep), (*hi, z), MARBLE)
    if flush:
        # A continuous side to the flight, outside the usable width.
        low, high = (z0, z1) if way[0] == "+" else (z1, z0)
        along_x = way[1] == "x"
        run = x1-x0 if along_x else y1-y0
        yaw = (0 if along_x else 90) + (180 if high < low else 0)
        for edge in ((y0-5,y1+5) if along_x else (x0-5,x1+5)):
            a = (x0,edge) if along_x else (edge,y0)
            b = (x1,edge) if along_x else (edge,y1)
            def ends(p):
                return [(p[0],edge+d) if along_x else (edge+d,p[1]) for d in (-5,5)]
            ramp(ends(a),ends(b),low+28,high+28,MARBLE)
            foot = a if low < high else b
            g.model(f"d1_rail_{run:g}_{abs(high-low)}_10", (*foot,min(low,high)+28), yaw, probed=False)

def rock(outline, top, deep, seed, hole=None, c=None, size=500, down=-420):
    """pale rock below an isle. hole = a shaft around c, for the pit of Colors"""
    p = Polygon(outline).buffer(12, join_style=2); cx, cy = c or p.centroid.coords[0]; A = sorted({round(math.degrees(math.atan2(y - cy, x - cx)) % 360, 1) for x, y in list(p.exterior.coords)[:-1]} | {i * 7.5 for i in range(48)} | ({45., 135., 225., 315.} if hole else set())); A = [a for a, b in zip(A, [-9] + A) if a - b > 1.5 or a in (45, 135, 225, 315)]
    def hit(a):
        l = LineString([(cx, cy), (cx + 9000 * math.cos(math.radians(a)), cy + 9000 * math.sin(math.radians(a)))]).intersection(p); return max((q for s in getattr(l, "geoms", [l]) for q in s.coords), key=lambda q: math.hypot(q[0] - cx, q[1] - cy))
    ro = [hit(a) for a in A]
    if not hole: return meridian.island(g, ro, top, deep, seed)
    low, tip = meridian.strata(ro,top,deep,seed); sq = [(cx + size * math.cos(math.radians(a)) / max(abs(math.cos(math.radians(a))), abs(math.sin(math.radians(a)))), cy + size * math.sin(math.radians(a)) / max(abs(math.cos(math.radians(a))), abs(math.sin(math.radians(a))))) for a in A]
    art.loft(g, (cx, cy, down), [[(*q, down) for q in sq], [(*q, top) for q in sq], [(*q, top) for q in ro], *low], tip, [IVORY]*4 + [meridian.BASALT]*len(low))
# ---------------------------------------------------------------- the plan
TOWN = [(-1300, -650), (-1280, -50), (-1230, 900), (-1050, 1450), (-300, 1650), (250, 1520), (430, 1230), (470, 700), (440, 180), (560, -100), (520, -700), (520, -1150), (330, -1420), (-300, -1500), (-900, -1400), (-1200, -1100)]
# The garden link stays at the same grade. Carry the chapel east of the new open court.
DX = AT["lasers"][0] - 1330
NAVE = [(700,330), (690,1300), (912,1510), (1470,1490), (720+DX,1670),
        (1450+DX,1830), (2050+DX,1640), (2190+DX,900), (2130+DX,150),
        (2530,75), (2110,150), (1500,180), (1280, -40), (825, -75), (695, 100)]
GARDEN = [(1480, -700), (1600, -330), (1850, -90), (2150, -110), (2330, -420), (2280, -900), (2100, -1350), (1700, -1450), (1480, -1250)]
RING = [(-1560, 1760), (-1190, 1700), (-960, 1960), (-1120, 2230), (-1500, 2260), (-1690, 2010)]
STONES = [(-390, 1790, 70, 40), (-590, 1900, 55, 95), (-740, 1800, 60, 150), (-870, 1690, 50, 205), (-1040, 1650, 60, 255)]
ROAD = [(-2150, -640), (-1290, -560), (-1290, -130), (-2150, -330)]; CHAPEL = [(750, 350), (1940, 350), (1940, 1560), (1310, 1640), (750, 1560)]
CHAPEL = [(x+DX,y) for x,y in CHAPEL]
GLASS = rect(-816, -216, 116, 716); NET = rect(904+DX,554,1756+DX,1406); NOTCH = rect(-560, -1700, -340, -1440); WATCHER = (330, -450)
HALLS = dict(whole=[(-1180, 780), (-930, 820), (-930, 1220), (-1080, 1240)], cracked=[(-760, 1010), (-330, 1010), (-330, 1420), (-700, 1380)], open=[(-130, 1080), (330, 1000), (330, 1300), (-60, 1420)], chains=[(-1010, -1220), (-650, -1290), (-650, -880), (-1130, -880)], fallen=[(1740, -1220), (2060, -1160), (2060, -860), (1780, -900)])
flat = lambda pts, w: LineString(pts).buffer(w / 2, cap_style=2, join_style=2)
# Join all same-height guard routes before tracing the outside wall.
# The armory apron ends flush with the south face of the hall island.
sx, sy = plaza.at(1150,212)
terrace = Polygon([(sx,sy-10),(-3620,-270),(-3360,-290),(-3100,-250),
                   (-2960,-110),(-3220,70),(-3360,190),(-3530,120),(sx,sy+140)])
armory = flat([(-3150,-170),(-2660,-130),(-2200,-160),(-1960,-170),
               (-1740,-165),(-1600,-225),(-1400,-330),(-1185,-330)],140)
WALK = unary_union([terrace,armory,rect(-1820,-185,-1660,-95),
    rect(-1266,-400,-1104,-260),
    flat([(-1185,-330),(-720,-540),(-150,-640),WATCHER,(480,-300),
          (500,275),(560,350),(735,410),(1280+DX,410)],140),
    rect(940+DX,410,1110+DX,543),flat([(-150,-640),(-330,-1360)],120),
    Point(WATCHER).buffer(170,12)])
# Chamfer reentrant corners and omit the part under the armory floor.
WALK = WALK.buffer(42,join_style=2).buffer(-42,join_style=3).difference(Polygon(hall.ISLE))
assert WALK.geom_type == "Polygon" and not WALK.interiors
town = Polygon(TOWN).difference(GLASS).difference(NOTCH); nave = Polygon(NAVE).difference(NET)
NAMES = LineString([(425, -1205), (370, -1270), (335, -1350), (205, -1405), (70, -1430), (-45, -1400), (-175, -1428)]); BAD = []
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
slab(town, -60, 0, PAVE); rock(TOWN, -61, 1500, 3, True, AT["colors"][:2]); slab(nave, 4, 64, PAVE); rock(NAVE, 3, 1100, 5); slab(Polygon(GARDEN).difference(rect(2180,-922,2780,-456)), -60, 0, GRASS, IVORY, 256); rock(GARDEN, -61, 900, 8); slab(Polygon(RING), 260, 320, PAVE); rock(RING, 259, 700, 11)
for i, (x, y, r, z) in enumerate(STONES): p = [(x + r * R.uniform(.85, 1.05) * math.cos(a), y + r * R.uniform(.85, 1.05) * math.sin(a)) for a in (2 * math.pi * k / 9 for k in range(9))]; slab(Polygon(p).convex_hull, z - 24, z, PAVE); rock(p, z - 25, r * 2.4, 20 + i)
# A broad, level gathering court inside the west gate. Keep the arch and
# the junction with the plaza at their original widths.
# Use the exact endpoints of the plaza bridge and the sloped west edge of town.
join = sorted((x,y) for x,y in plaza.LAND.exterior.coords[:-1] if x == plaza.LAND.bounds[2])
west = [join[0], (-2010,-798), (-1510,-798), (-1297,-560),
        (-1282,-46), (-1370,-118), (-1990,-240), join[-1]]
slab(Polygon(west), -40, 0, PAVE)
sanctuary.border(g, slab, [(-2010,-768),(-1530,-768),(-1460,-673),(-1740,-705),(-1920,-655)], 0, 706, (-1900,-720,32,.76))
sanctuary.border(g, slab, [(-1770,-243),(-1450,-182),(-1380,-196),(-1460,-302),(-1610,-322)], 0, 702)
sanctuary.border(g, slab, [(768,45),(853,-44),(1190,-20),(1040,18),(860,52)], 64, 708)
sanctuary.border(g, slab, [(1225,28),(1270,2),(1440,195),(1236,268),(1180,168)], 64, 711, (1280,151,175,.69))
ramp(((440, 590), (455, 860)), ((735, 620), (735, 900)), 0, 64); ramp(((1880, -110), (2110, -130)), ((1870, 180), (2100, 170)), 0, 64)
steps(-560, -1650, -340, -1440, "-y", 0, -160, 10)
# Rest the paving on the lawn. Extending it below zero duplicated the
# exposed ivory face beside the east end of Jump Rope (x=1480).
garden_path = flat([(1480,-950),(1700,-780),(1960,-640),(2010,-330),(1990,-110)],130)
slab(garden_path.intersection(Polygon(GARDEN)),0,1.2,PAVE)
def curb(outline, z, keep):
    """One continuous inward strip. Cut openings only at actual connections."""
    land = Polygon(outline).buffer(0)
    edge = land.difference(land.buffer(-16, join_style=2))
    edge = edge.difference(unary_union(keep).buffer(12, join_style=2))
    for name,cut in plaza.EXITS.items():
        if plaza.DOCK[name][2] == z:
            assert edge.disjoint(cut), name
    for part in getattr(edge, "geoms", [edge]):
        if part.area >= 16 * 36:
            slab(part, z, z+30, MARBLE)
            slab(part, z+30, z+34, PAVE, MARBLE)

bridge = rect(480, -1022, 1520, -878); cause = Polygon([(440, 590), (735, 620), (735, 900), (455, 860)]); link = Polygon([(1880, -110), (2110, -130), (2100, 170), (1870, 180)])
# Generate the waist-high wall once, after joining all ground-level land.
# Cutting individual islands at a buffered road left visible gaps at both ends.
perimeter = unary_union([Polygon(TOWN), Polygon(west), plaza.LAND, arena.APPROACH, arena.MAIN])
perimeter = perimeter.buffer(1,join_style=2).buffer(-1,join_style=2)
assert perimeter.geom_type == "Polygon", "disconnected ground at a road junction"
openings = [rect(480,-1240,540,-1160), bridge, cause, NOTCH,
            rect(-420,1560,-250,1700), flat([(440,-1190),(230,-1420),(-190,-1470)],40),
            *plaza.EXITS.values(), plaza.TOP.buffer(210),
            # The rim is 16 wide. Extend each stair cut through the full wall,
            # allowing for the simplified perimeter and diagonal corners.
            arena.HILL.buffer(12), arena.LOW.buffer(12), flat(arena.plan.FEATHER,200), arena.BROKEN.buffer(32), arena.RIM]
openings.extend(flat([plaza.spot(a,1300),plaza.spot(a,1700)],240) for a in (47.6,-137.5,-46.5))
curb(list(perimeter.simplify(1).exterior.coords)[:-1], 0, openings)
curb(NAVE, 64, [cause, link, Polygon(CHAPEL)])
curb(GARDEN, 0, [rect(2180,-922,2780,-456),rect(1450,-1330,1560,-1230), bridge, link])
curb(RING, 320, [rect(-1250,1640,-1000,1800), rect(-1700,1720,-1500,1880)])
# the gate in the west, to the plaza
for y in (-590,-380):
    foot = Point(-2120,y).buffer(35)
    assert perimeter.buffer(-16).contains(foot)
g.model("d1_west", (-2120,-485,0), probed=False)
# the secret way: stones in the clouds, behind the first stone of the hall of names, below the rope, up to the garden. Whoever falls is brought back by the script of the rope
SECRET = [(560, -1225, -45), (668, -1262, -90), (800, -1235, -130), (935, -1255, -140), (1070, -1230, -140), (1205, -1258, -130), (1335, -1235, -90), (1440, -1285, -45)]
for i, (x, y, z) in enumerate(SECRET):
    p = [(x + R.uniform(44, 52) * math.cos(a), y + R.uniform(44, 52) * math.sin(a)) for a in (2 * math.pi * k / 9 for k in range(9))]; slab(Polygon(p).convex_hull, z - 20, z, PAVE); rock(p, z - 21, 110, 40 + i)
for x, y, z in ((600, -1320, -60), (735, -1330, -90), (870, -1335, -100), (1000, -1330, -105), (1140, -1335, -100), (1270, -1330, -85), (1390, -1360, -60), (735, -1165, -150), (1000, -1160, -165), (1270, -1165, -150)): h.cloud(g, x, y, z-86, 86, R, balls=5)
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
slab(WALK, HIGH - 24, HIGH, PAVE); slab(WALK.buffer(5, join_style=2).difference(WALK.buffer(-1, join_style=2)), HIGH - 14, HIGH - 5, meridian.TRIM, meridian.TRIM, physics="none")
cuts = unary_union([rect(-1256,-280,-1114,-240),rect(1240+DX,368,1300+DX,452),
                    rect(-1820,-112,-1660,-80),rect(sx-20,sy,sx+24,sy+130)])
rail = WALK.difference(WALK.buffer(-10,join_style=2)).difference(cuts)
for points in [[(sx-10,sy+65),(-3510,-163),(-3150,-170),(-2660,-130),
                (-2200,-160),(-1960,-170),(-1740,-165),(-1600,-225),
                (-1400,-312),(-1185,-330),(-1185,-240)],
               [(-1740,-165),(-1740,-60)],[(480,-300),(500,275),(560,350),(735,410)]]:
    assert rail.disjoint(flat(points,64)), points
slab(rail,HIGH,HIGH+30,MARBLE)
slab(rail.buffer(1.5,join_style=2),HIGH+30,HIGH+34,meridian.TRIM,meridian.TRIM,physics="none")
steps(-1256, -260, -1114, 76, "+y", HIGH, 0, 12, flush=1); steps(1280+DX, 368, 1504+DX, 452, "+x", HIGH, 64, 8, flush=1)
land = unary_union([town, nave, GLASS]); busy = unary_union([rect(-1310,-315,-1060,160), rect(1190+DX,310,1590+DX,510), rect(705+DX,300,1120+DX,525), rect(-202,-1130,145,-788), GLASS.buffer(40), NET.buffer(30), cause.buffer(20), Polygon(ROAD), *[Polygon(q) for q in HALLS.values()]])
def carry(pts, w):
    """pairs of columns below the bridge with bows between them, where there is ground"""
    old = None
    for a, b in zip(pts, pts[1:]):
        l = math.dist(a, b); n = max(1, round(l / 340)); u = ((b[0] - a[0]) / l, (b[1] - a[1]) / l)
        for i in range(n + 1):
            x, y = a[0] + u[0] * l * i / n, a[1] + u[1] * l * i / n; q = [(x - u[1] * e * w, y + u[0] * e * w) for e in (-1, 1)]; z = 64 if nave.contains(Point(x, y)) else 0
            if i == 0 and a != pts[0]: continue
            if not all(land.contains(Point(p).buffer(24)) and WALK.contains(Point(p).buffer(23)) and not busy.intersects(Point(p).buffer(30)) for p in q) or math.dist((x, y), WATCHER) < 185: old = None; continue
            for p in q: g.model(f"d1_pier_{HIGH-24-z}_15", (*p,z), probed=False)
            if old and z == old[1]: [arch(o, p, HIGH - 24) for o, p in zip(old[0], q)]
            old = (q, z)
carry([(-1100, -366), (-720, -540), (-150, -640), WATCHER], 52); carry([(-170, -720), (-318, -1310)], 44); carry([WATCHER, (480, -300), (500, 330)], 52); carry([(790, 410), (1250+DX, 410)], 28)
# the watcher: a pillar with the eye of a seraph on top, the guards stand around it
h.lathe(g, (*WATCHER, 0), [(120, 168), (104, 150), (84, 130), (78, 40), (92, 26), (104, 18), (104, 0)], [MARBLE, GOLD, MARBLE, GOLD, MARBLE, MARBLE], 28, "default"); h.lathe(g, (*WATCHER, HIGH), [(66, 560), (66, 548), (46, 520), (40, 510), (34, 40), (46, 28), (52, 14), (52, 0)], [MARBLE, GOLD, GOLD, MARBLE, GOLD, MARBLE, MARBLE], 28, "default"); g.seraph("watcher", (*WATCHER, HIGH + 560), 150, 1.15)
for z in (330, 520): h.torus(g, (*WATCHER, z), 46, 4, (0, 0, 1), SHINE, 40, 8)
# ---------------------------------------------------------------- the hall where the angels sleep: armory of the guards
N0 = len(g.b.kids); GATES, GUNS = hall.build(g, slab, rock, rect, Polygon, PANES, DARK, own, turning)
for k in g.b.kids[N0:]:        # things inside the hall are not drawn from far away: it has only a few windows
    if g.E[k]["t"] == "CMapEntity" and name(g.E, g.E[k]) != "armory_door" and str(props(g.E, g.E[k]).get("classname", ["", ""])[1]).startswith("prop_"): setp(g.E, g.E[k], "fademindist", 2300); setp(g.E, g.E[k], "fademaxdist", 2600)
# ---------------------------------------------------------------- three open shrines in the north
def shrine(name, high, roof, seed, short=0.):
    p = Polygon(HALLS[name]); c = p.centroid.coords[0]; Q = random.Random(seed); slab(p.buffer(26, join_style=2), 0, 8, MARBLE); slab(p, 8, 16, PAVE); inner = p.buffer(-34, join_style=2); l = inner.exterior.length; n = round(l / 220); P = [inner.exterior.interpolate(l * (i + Q.uniform(-.16, .16)) / n).coords[0] for i in range(n)]
    for x, y in P:
        k = Q.uniform(.3, .85) if Q.random() < short else 1
        if k == 1: h.column(g, x, y, 16, high - 16, 20)
        else: h.lathe(g, (x, y, 16), [(9, (high - 16) * k + 9), (17, (high - 16) * k), (20, 26), (23, 24), (23, 18), (28, 16), (28, 0)], [MARBLE, MARBLE, GOLD, GOLD, MARBLE, MARBLE], 14, "default")
    ring = p.difference(p.buffer(-66, join_style=2)); return p, c, ring
p, c, ring = shrine("whole", 300, True, 1); slab(ring, 300, 330, MARBLE); slab(ring.buffer(8, join_style=2), 330, 342, GOLD, GOLD); slab(p.buffer(-4, join_style=2), 342, 372, MARBLE); slab(p.buffer(-34, join_style=2), 372, 396, MARBLE); slab(p.buffer(-64, join_style=2), 396, 416, MARBLE); g.model("angel", (*c, 16), 300, 1.0); h.torus(g, (c[0], c[1], 470), 60, 7, (0, 0, 1), SHINE, 40, 10)
p, c, ring = shrine("cracked", 330, True, 2, .2); cut = rect(-800, 1000, -470, 1440); slab(ring.intersection(cut), 330, 362, MARBLE); slab(p.intersection(rect(-800, 1000, -560, 1440)).buffer(-6, join_style=2), 362, 384, MARBLE); g.model("hourglass", (c[0] - 60, c[1], 16), 270, 1.5, solid=False)
p, c, ring = shrine("open", 280, False, 5, .5); h.lathe(g, (*c, 16), [(70, 22), (78, 22), (84, 0)], [GOLD, MARBLE], 28, "default"); h.disc(g, c, 66, 30, 36, art.WATER, MARBLE, 24); h.torus(g, (*c, 150), 54, 6, (.3, -.5, 1), SHINE, 40, 10)
# ---------------------------------------------------------------- the chain hall: chains of light begin here and go up to where the monsters are
p, c, ring = shrine("chains", 300, False, 7); slab(ring, 300, 330, MARBLE); slab(ring.buffer(8, join_style=2), 330, 342, GOLD, GOLD); h.lathe(g, (*c, 16), [(46, 34), (60, 26), (64, 0)], [GOLD, MARBLE], 28, "default")
def chain(a, b, r=17, thick=3.4, name=None):
    l = math.dist(a, b); d = [(q - p) / l for p, q in zip(a, b)]; n = max(2, round(l / (r * 1.62)))
    for i in range(n): t = i / (n - 1); h.torus(g, tuple(p + (q - p) * t for p, q in zip(a, b)), r, thick, (0, 1, 0) if i % 2 else (1, 0, 0), SHINE, 12, 5)
# Three tethers converge on the lip of a suspended bell above the chain hall.
bell = M("d1_bronze")
h.lathe(g, (*c, 520), [(15,240),(32,229),(36,205),(72,191),(84,145),(92,74),(125,23),(143,12),(143,0)],
        [GOLD,bell,GOLD,bell,bell,bell,GOLD,bell], 40)
h.lathe(g, (*c, 467), [(12,55),(23,33),(20,11),(8,0)], [bell,GOLD,bell], 20)
h.torus(g, (*c, 773), 38, 8, (1,0,0), GOLD, 32, 8)
for dx,dy in ((-110,-88),(100,-95),(18,112)):
    chain((c[0]+dx,c[1]+dy,337),(c[0]+dx*.85,c[1]+dy*.85,536),14,3)
chain((*c,50), (*c,470), 16,3)
PLAZA = plaza.build(g, dict(slab=slab, turned=turned, curb=curb, ramp=ramp, chain=chain, arch=arch, steps=steps, own=own, turning=turning, R=random.Random(77), WALK=WALK), SRC)
ARENA = arena.build(g, dict(at=AT,slab=slab, turned=turned, curb=curb, arch=arch, steps=steps, ramp=ramp, rock=rock, own=own, turning=turning, PLAZA=plaza.LAND))
# ---------------------------------------------------------------- the hall of names: a stone for every monster that was caught. The last one is empty
way = NAMES
for i in range(13):
    q = way.interpolate(way.length * i / 12); e = way.interpolate(way.length * min(1, i / 12 + .02)), way.interpolate(way.length * max(0, i / 12 - .02)); yaw = math.degrees(math.atan2(e[0].y - e[1].y, e[0].x - e[1].x)); tall = 150 + 40 * math.sin(math.pi * i / 12) + (32 if i == 12 else 0); inside = math.radians(yaw - 90); s = 1 if math.cos(inside) * (150 - q.x) + math.sin(inside) * (-1000 - q.y) > 0 else -1; n = (math.cos(inside) * s, math.sin(inside) * s)
    turned(q.x, q.y, 0, 12, 48, 34, yaw, MARBLE); turned(q.x, q.y, 12, tall, 38, 16, yaw, MARBLE); turned(q.x, q.y, tall, tall + 7, 42, 20, yaw, GOLD)
    if i < 12: turned(q.x + n[0] * 8.5, q.y + n[1] * 8.5, tall - 65, tall - 14, 30, 2, yaw, GOLD, DARK, "none"); g.text("I II III IV V VI VII VIII IX X XI XII".split()[i], (q.x + n[0] * 10.4, q.y + n[1] * 10.4, tall - 40), math.degrees(math.atan2(n[1], n[0])), .25, "255 205 100 255", "", 64)
# ---------------------------------------------------------------- the ruined chapel around the lasers
hole = unary_union([rect(730, 625, 770, 885), rect(730, 340, 770, 475), rect(1712, 330, 1908, 370), rect(836, 320, 1110, 386), rect(1245, 320, 1560, 386)])
hole = shapely.affinity.translate(hole,xoff=DX)
ch = CHAPEL + CHAPEL[:1]
for a, b in zip(ch, ch[1:]):
    l = math.dist(a, b); n = 2 * round(l / 210) + 1; yaw = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])); w = l / n
    heights = [404, 364, 404, 314, 254, 314, 364, 404]
    for i in range(n):
        t = (i + .5) / n; x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t; part = LineString([(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n), (a[0] + (b[0] - a[0]) * (i + 1) / n, a[1] + (b[1] - a[1]) * (i + 1) / n)]).buffer(12, cap_style=2).difference(hole)
        if part.area < 850: continue
        top = heights[i % len(heights)]
        if i % 2 == 0 or part.area < w * 24 * .99:
            slab(part, 64, top, MARBLE)
            slab(part, top, top + 8, IVORY)
            continue
        slab(part, 64, 108, MARBLE)
        # Glazing rises from intact sills. Leave the broken bays open to the sky.
        if top >= 350:
            turned(x, y, 108, 306, w, 3, yaw, PANES[i // 2 % 3], physics="convex_single")
# ---------------------------------------------------------------- the garden of fallen feathers, with a broken statue
c = Polygon(HALLS["fallen"]).centroid.coords[0]
g.prop(h.ANGEL, (c[0]-58, c[1]-85, 4), 14, 1.28, (89, 6))

for x, y, a, up, l in ((1660,-560,30,58,295),(1820,-400,140,70,190),
                       (1690,-1330,70,62,215),(1900,-1330,110,74,166)):
    m, k = math.radians(a), math.radians(up); d = (math.cos(m) * math.cos(k), math.sin(m) * math.cos(k), math.sin(k)); h.blade(g, (x - d[0] * 24, y - d[1] * 24, -20), d, (-math.sin(m), math.cos(m), 0), l, l * .26, 40, 8, physics="default")
path = flat([(1480, -950), (1700, -780), (1960, -640), (2010, -330), (1990, -110)], 170)
green = Polygon(GARDEN).difference(rect(2110,-945,2780,-410)).difference(path).difference(Point(c).buffer(150))
grove(g, green, 0, 931, 42)
# ---------------------------------------------------------------- the ring of feathers, turns around a light. Only by jumping over the stones
c = Polygon(RING).centroid.coords[0]; eye = (c[0], c[1], 620)
def wheel():
    h.torus(g, eye, 120, 8, (0, 1, 0), GOLD, 48, 10)
    for i in range(18): a = math.radians(20 * i); d = (math.cos(a), 0, math.sin(a)); h.blade(g, tuple(eye[j] + d[j] * 118 for j in range(3)), d, (-math.sin(a), .35, math.cos(a)), 170 if i % 2 else 130, 52, 0, 7)
turning("feather_ring", own(wheel), eye, "y", 9); h.lathe(g, (*eye[:2], eye[2] - 46), [(4, 92), (30, 78), (44, 58), (46, 46), (44, 34), (30, 14), (4, 0)], SHINE, 28); h.lathe(g, (c[0], c[1], 320), [(60, 30), (74, 24), (84, 0)], [GOLD, MARBLE], 28, "default")
# ---------------------------------------------------------------- the four games
for n in GAMES: fit.place(g, n, GAMES[n], JOBS[n])
h.cloud(g, 1000, -590, -240, 240, R, balls=6); h.cloud(g, -450, -2420, -330, 260, R, balls=6)
# ---------------------------------------------------------------- the sky: things that fly, only to look at
art.sky(g, (-1300, 900), tint="216 228 249", haze="156 184 224", clouds=(8800, 10800))
for kid in g.b.kids:
    ent = g.E[kid]
    if ent["t"] == "CMapEntity" and name(g.E,ent) == "haze":
        for key,val in dict(fogstart=2150,fogend=10200,fogmaxopacity=.66,fogfalloffexponent=1.18).items():
            setp(g.E,ent,key,val)
# Keep a full formation and two circulation lanes outside every game trigger.
for x,y,z,land in [(-7220,3470,96,arena.HILL_UP),(-2150,2980,-96,arena.LOW_DOWN),(1190,960,64,nave)]:
    court = rect(x-295,y-203,x+295,y+203)
    assert land.contains(court) and not WALK.intersects(court)
    for game,config in GAMES.items():
        ox,oy,_=config["at"]
        l,b,_,r,t,_=config["area"]
        assert not court.intersects(rect(ox+l,oy+b,ox+r,oy+t)),(game,x,y)
    sanctuary.court_edge(g,slab,x,y,z,land,court,WALK)
    h.torus(g,(x,y,z+.2),175,1.4,(0,0,1),meridian.TRIM,56,6)
MERIDIAN = meridian.build(g,slab,rock)
def boat(x, y, z):        # a boat made of feathers
    h.blade(g, (x - 260, y, z), (1, 0, .10), (0, 1, 0), 560, 190, 60, 16); h.blade(g, (x - 230, y, z + 20), (1, 0, .22), (0, .3, 1), 470, 120, 0, 9); h.blade(g, (x - 40, y, z + 20), (-.25, 0, 1), (1, 0, .25), 460, 200, 60, 9); h.torus(g, (x - 160, y, z + 520), 40, 5, (0, 0, 1), SHINE, 28, 8)
for i, (r, a, z, v) in enumerate(((3900, 40, 1450, .4),)):
    m = math.radians(a); turning(f"boat_{i}", own(lambda: boat(r * math.cos(m), r * math.sin(m), z)), (200, 0, z), "z", v, i == 1)
for k, (x, y, z, w) in enumerate(((-5200, 7400, -500, 560), (5200, 2700, -500, 560), (700, -4700, -500, 480), (-4900, -5200, -500, 440), (4600, -3300, -300, 420))): art.far_island(g, x, y, z, w, 70 + k, 5)
for out, z, w in ((TOWN, -130, 190), (NAVE, -80, 170), (GARDEN, -140, 170)):
    e = Polygon(out).buffer(20).exterior; n = round(e.length / 420)
    for i in range(n):
        x, y = e.interpolate(e.length * (i + R.random() * .6) / n).coords[0]
        if not (-760 < x < -140 and y < -1300) and not (480 < x < 1520 and -1180 < y < -720): h.cloud(g, x, y, z + R.uniform(-60, 0), w * R.uniform(.7, 1.3), R, balls=5)
# One distant, unadorned halo gives the horizon a quiet celestial landmark.
h.torus(g, (-50, 2350, 1750), 260, 12, (0, -1, .2), SHINE, 64, 12)
for x, y in ((-950, -650), (0, -900), (-900, 700), (250, 900), (2000, -700), (1850, 500)): g.lamp((x, y, 330), 110, 1000, "255 236 206")
for lo, hi, v in (((-1320, -1520, -20), (600, 1700, 620), 96), ((640, 60, 40), (2220+DX, 1860, 620), 96), ((1440, -1480, -20), (2360, -60, 500), 96), ((-1000, -2300, -300), (100, -1400, 300), 96), ((500, -1250, -200), (1500, -650, 420), 96), ((-2300, -3100, -600), (2500+DX, 2400, 1500), 224), ((-4300, -4300, -700), (4700, 4300, 1700), 560)): g.b.probe(lo, hi, v)
g.sound("click", "ui/menu_accept", 500, .6); g.sound("no", "ui/armsrace_level_down", 500, .5); g.sound("open", "ambient/cbble/chain_gate_b_02", 9000, 1); g.sound("near", "ui/csgo_ui_contract_type1", 420, .25); g.sound("door", "ui/armsrace_knife_reached_swish", 900, .5); [g.fx(f"burst_{i}", "particles/explosions_fx/bumpmine_detonate_sparks.vpcf") for i in range(4)]; g.b.cubemap((-300, -330, 260), (-1400, -1600, -300), (640, 1750, 1400), 1); g.b.cubemap((1330+DX, 980, 260), (640, 60, 0), (2250+DX, 1880, 1200), 2); g.b.cubemap((1900, -600, 200), (640, -1500, -300), (2400, 60, 1200), 2)
if __name__ == "__main__":
    if "--script" not in sys.argv: lit("dark", (30, 38, 56), line=1); lit("d1_bronze", (67,83,83), line=1, rough=.48); glow("d1_rose", (1., .5, .62), alpha=.42); glow("d1_blue", (.45, .7, 1.), alpha=.42); glow("d1_amber", (1., .8, .4), alpha=.42); art.materials(); h.materials(); sanctuary.materials(); hall.materials(); plaza.materials()
    if "--script" not in sys.argv: put("maps/scripts/district1_names.json", json.dumps(sorted({name(g.E, g.E[i]) for i in g.b.kids if g.E[i]["t"] == "CMapEntity"} - {""})))        # for the test
    g.finish(dict(back=[list(p) for p in T], low=-880, doors=GATES, guns=GUNS, plaza=PLAZA, arena=ARENA,meridian=MERIDIAN), CELLS, CT, moon=dict(brightness="1.26", color="255 223 184", skyintensity=".96"), sun=(32, 128))
