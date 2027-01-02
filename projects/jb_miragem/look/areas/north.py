"""The open north of Hotel Miragem: four halls from outside, fairground, circus, water towers, broken bridge, Grand Prix road, the hedge with its gates.
Everybody was here on the last day of April 1946: the wheel stands still, the booths are shut, the circus has not unloaded its wagons, the rain took the bridge.
What people remember: the white ferris wheel above the striped tents, seen over the hedge from the court.   NORTH_SPLIT=1: every part alone, so that check_place.py sees each joint"""
import contextlib, itertools, math, os, random
import shapely
from shapely import affinity
from shapely.geometry import LineString, Point, Polygon, box as rect
from shapely.ops import unary_union
from kit import BELT, CASING_, EAVES, NODRAW, arc, cross, dot, polys, unit
import house
BOX = ((-5900, -1100, -760), (5600, 7800, 2000))
VIEWS = {"gate": (-500, 1900, 64, -8, 84, 95), "start": (1000, 2400, 64, -6, 172, 90), "fair": (3050, 4560, 64, -14, 72, 100), "circus": (-2560, 4480, 64, -12, 128, 100), "towers": (-1100, 1400, 64, -22, 155, 95), "bridge": (3560, 1180, 74, 10, 22, 100), "snake": (-2980, 820, 64, -8, 206, 95), "axle": (3180, 6700, 900, 12, 52, 75), "mast": (-2760, 4560, 330, -28, 140, 80), "stump": (3900, 1180, -40, 12, 128, 85), "door": (-2420, 2420, 110, -12, 62, 85), "air": (600, -900, 2300, 26, 92, 95)}
PLAIN = dict(dado=None, rail=None, skirt=None, eaves=None, casing=None, cornice=None, plain=True)        # these houses are drawn here: house.py does not see the doors of facades
STYLES = {**{n + " OUT": PLAIN for n in ("STATION", "CLUB", "CARNIVAL", "SNAKE HOUSE")}, "ROAD": dict(floor="asphalt"), "FAIR": dict(floor="sand"), "CAMP": dict(floor="wild")}
MATERIALS = dict(north_glass=dict(draw="flat", color="#8fb9b4", rough=(0, .12)), north_fall=dict(draw="stripe", a="#eef6f2", b="#b9d8d2", units=40), north_cloth=dict(src="hessian_230", color="#f3e6cb", units=60, px=1024, rough=(1, 0), contrast=.5), north_cloth_coral=dict(src="hessian_230", color="#cf5a40", units=60, px=1024, rough=(1, 0), contrast=.5))
FINE = ["boulder_01",        # boulders grow out of the river bed
        "WALK THROUGH: people run through blocks (4", "WALK THROUGH: people run through ashlar (",        # stones around the mouth of the river, 600 above the floor of the canyon
        "WALK THROUGH: people run through ivory (316", "WALK THROUGH: people run through ivory (40 x 40 x 49",        # the gate: its opening is free, its piers stand in the hedge | balls on top of the hedge
        # one mesh holds the same parts of a whole hall, of the wheel or of all strings of bulbs: gray walls, plinths and poles stop people there. Each part was checked alone with NORTH_SPLIT=1
        *[f"WALK THROUGH: people run through {q}" for q in ("white (4", "white (3", "iron_sea (4", "iron_sea (19", "iron_sea (11", "lit (", "glass_sea (", "ivory (2", "iron_white (11")],
        # not at the same place: the bars lie 1.2 to 3.4 in front of the wall, the leaves at least 1 (walls that stand askew, far from the zero point, the check rounds there) | sides of slabs inside of the road
        "FLICKERS: facade and iron_sea", "FLICKERS: iron_sea and white", "FLICKERS: white and iron_sea", "FLICKERS: hedge and rock", "FLICKERS: rock and hedge", "FLICKERS: asphalt and white", "FLICKERS: white and asphalt",
        "FLICKERS: ivory and white, 75 "]        # one stone of a round window, under its frame
SPLIT = bool(os.environ.get("NORTH_SPLIT")); STEP = .05
# ---------------------------------------------------------------- tools
@contextlib.contextmanager
def one(k, backs=True):
    """all small parts built inside become a few meshes (parts that share a corner never come into the same one). backs: plates lie on a wall, their back is never drawn. Plates that are seen from behind: full()"""
    if backs: k.plate = lambda *a, wall=True, **q: type(k).plate(k, *a, wall=wall, **q)
    try:
        with merged(k): yield
    finally: k.__dict__.pop("plate", None)
def full(k, *a, **q): return type(k).plate(k, *a, **{"wall": False, **q})
@contextlib.contextmanager
def merged(k):
    if SPLIT: yield; return
    real = k.mesh; bins = {}
    def key(p): return tuple(round(v / STEP) for v in p)
    def keys(p): return itertools.product(*[{round((v - .012) / STEP), round((v + .012) / STEP)} for v in p])
    def mesh(faces, materials, solid=False, smooth=None, weld=.01):
        if solid not in (False, None, "none"): return real(faces, materials, solid, smooth, weld)
        if k.far([p for f in faces for p in f[1]]): return None
        half = set(); K = []
        for n, pts, *_ in faces:
            L = [tuple(round(v * 50) for v in p) for p in pts]; c = cross(tuple(b - a for a, b in zip(pts[0], pts[1])), tuple(b - a for a, b in zip(pts[0], pts[-1]))); L = L[::-1] if dot(c, n) < 0 else L; L = [a for a, b in zip(L, L[-1:] + L[:-1]) if a != b]
            if len(L) < 3: continue
            for e in zip(L, L[1:] + L[:1]):
                if e in half: raise ValueError("edge used twice")
                half.add(e)
        if any((b, a) not in half for a, b in half): raise ValueError("mesh is not closed")
        V = {key(p) for f in faces for p in f[1]}; near = {q for f in faces for p in f[1] for q in keys(p)}
        B = next((b for b in bins.setdefault(smooth, []) if len(b["f"]) < 2600 and len(b["m"]) < 12 and not (near & b["v"])), None)
        if B is None: B = dict(f=[], m=[], v=set(), parts=[]); bins[smooth].append(B)
        for m in materials: (B["m"].append(m) if m not in B["m"] else None)
        new = [(n, p, B["m"].index(materials[i]), *t) for n, p, i, *t in faces]; B["f"] += new; B["v"] |= V; B["parts"].append((faces, materials))
    k.mesh = mesh
    try: yield
    finally: del k.mesh
    for s, L in bins.items():
        for b in L:
            try: real(b["f"], b["m"], False, s)
            except ValueError as e: print("north: parts one by one,", e, len(b["parts"])); [real(f, m, False, s) for f, m in b["parts"]]
S_ = lambda y: (0, y, -1, 0)        # walls as frames. Looks south: s = -x | north: s = x | east: s = -y | west: s = y
N_ = lambda y: (0, y, 1, 0)
E_ = lambda x: (x, 0, 0, -1)
W_ = lambda x: (x, 0, 0, 1)
swell = lambda m, w, z, h, n=14: [(m + w * math.cos(math.pi * i / n), z + h * math.sin(math.pi * i / n)) for i in range(n + 1)]        # half an ellipse, flat below
circ = lambda s, z, r, n=24: [(s + r * math.cos(2 * math.pi * i / n), z + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
def arched(m, w, z0, z1, n=14, h=None): r = w / 2; h = h or r; return Polygon([(m - r, z0), (m + r, z0), *[(m + r * math.cos(math.pi * i / n), z1 - h + h * math.sin(math.pi * i / n)) for i in range(n + 1)]])
def body(k, V, F, mat, smooth=None, solid=False):
    """a convex body from corners and faces"""
    c = [sum(v[i] for v in V) / len(V) for i in range(3)]; out = []
    for f in F: w = [V[i] for i in f]; n = unit(cross(tuple(b - a for a, b in zip(w[0], w[1])), tuple(b - a for a, b in zip(w[0], w[2])))); n = n if dot(n, tuple(a - b for a, b in zip(w[0], c))) > 0 else tuple(-v for v in n); out.append((n, w, 0, k.uv(n, mat, w[0])))
    k.mesh(out, [mat], solid, smooth)
def hip(k, x0, y0, x1, y1, z, h, mat, flat=0):
    """a hipped roof, ridge along the longer side"""
    w = min(x1 - x0, y1 - y0) / 2; a = ((x0 + w, (y0 + y1) / 2), (x1 - w, (y0 + y1) / 2)) if x1 - x0 > y1 - y0 else (((x0 + x1) / 2, y0 + w), ((x0 + x1) / 2, y1 - w)); V = [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]
    if math.dist(*a) < 2: body(k, V + [(*a[0], z + h)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (0, 1, 2, 3)], mat)
    elif x1 - x0 > y1 - y0: body(k, V + [(*a[0], z + h), (*a[1], z + h)], [(0, 1, 5, 4), (1, 2, 5), (2, 3, 4, 5), (3, 0, 4), (0, 1, 2, 3)], mat)
    else: body(k, V + [(*a[0], z + h), (*a[1], z + h)], [(0, 1, 4), (1, 2, 5, 4), (2, 3, 5), (3, 0, 4, 5), (0, 1, 2, 3)], mat)
def frame(k, f, shape, w, mat, deep=1.):
    """a moulding around the sides and the head of an opening (not along its foot)"""
    c = list(shapely.geometry.polygon.orient(shape).exterior.coords)[:-1]; z = min(p[1] for p in c); i = max(range(len(c)), key=lambda i: (c[i][1] < z + .1) * 1e6 + c[i][0]); c = c[i:] + c[:i]; n = (-f[3], f[2], 0); k.sweep([k.on(f, s, 0, h) for s, h in c], [(a - .4, b * deep) for a, b in CASING_(w)], mat, n)
def window(k, f, m, w, z0, z1, round_=True, pane="pane_day", trim="white", sash="iron_sea", nx=None, step=58, sill=True, key=True, tw=9):
    """a window seen from outside, nothing behind it: pane, bars in one piece, frame, sill on two brackets, keystone"""
    p = arched(m, w, z0, z1) if round_ else rect(m - w / 2, z0, m + w / 2, z1); sp = z1 - w / 2 if round_ else z1; k.plate(f, p, .2, 1.2, pane, at=(m + w / 2, z1), fit=(w, z1 - z0)); nx = nx or max(2, round(w / 42)); B = [rect(m - w / 2 + w * i / nx - 1.3, z0, m - w / 2 + w * i / nx + 1.3, sp) for i in range(1, nx)] + [rect(m - w / 2, z - 1.3, m + w / 2, z + 1.3) for z in [z0 + (sp - z0) * i / max(1, round((sp - z0) / step)) for i in range(1, max(1, round((sp - z0) / step)))]] + [p.difference(p.buffer(-4))]
    if round_: B += [rect(m - w / 2, sp - 2.5, m + w / 2, sp + 2.5), Point(m, sp).buffer(w * .22).difference(Point(m, sp).buffer(w * .22 - 2.6))] + [LineString([(m + w * .21 * math.cos(a), sp + w * .21 * math.sin(a)), (m + w * .5 * math.cos(a), sp + w * .5 * math.sin(a))]).buffer(1.3, cap_style=2) for a in [math.pi * i / 6 for i in range(1, 6)]]
    k.plate(f, unary_union(B).intersection(p), 1.2, 3.4, sash); frame(k, f, p, tw, trim, 1.5)
    if sill: k.box_on(f, m - w / 2 - tw - 4, m + w / 2 + tw + 4, 0, 8, z0 - 7, z0 + .4, trim); [k.box_on(f, s - 4, s + 4, 0, 6, z0 - 20, z0 - 6.5, trim) for s in (m - w / 2 - 2, m + w / 2 + 2)]
    if key: k.plate(f, [(m - 7, z1 - 3), (m + 7, z1 - 3), (m + 10, z1 + 20), (m - 10, z1 + 20)], 0, 7, trim)
def pilaster(k, f, s, w, z0, z1, d=7, mat="white", foot=None):
    """foot, shaft with a raised field, capital"""
    k.box_on(f, s - w / 2 - 4, s + w / 2 + 4, 0, d + 3, z0 - .6, z0 + 40, foot or mat); k.box_on(f, s - w / 2, s + w / 2, 0, d, z0 + 39.5, z1 - 20, mat); k.box_on(f, s - w / 2 + 6, s + w / 2 - 6, d - .5, d + 1.6, z0 + 54, z1 - 38, mat)
    for a, b, c in ((2, -30, -25), (3, -20.5, -12), (7, -12.5, -6), (10, -6.5, 0)): k.box_on(f, s - w / 2 - a, s + w / 2 + a, 0, d + a, z1 + b, z1 + c, mat)
def skin(k, f, a, b, z0, z1, holes, mat, d=1., plinth=("blocks", 62)):
    """the surface of a wall without its doors, and a plinth of stone. Doors: [(s0, s1, head)]"""
    D = unary_union([rect(p, -1, q, h) for p, q, h in holes]) if holes else Polygon(); k.plate(f, rect(a, z0, b, z1 - 3).difference(D), 0, d, mat, wall=True)
    if plinth:
        c = sorted([a, b, *[v + e for p, q, _ in holes for v, e in ((p, -9), (q, 9))]])
        for p, q in zip(c[::2], c[1::2]): p, q = p - 5 * (p == a), q + 5 * (q == b); k.box_on(f, p, q, 0, 5, 0, plinth[1], plinth[0]); k.sweep([k.on(f, q, 0, plinth[1]), k.on(f, p, 0, plinth[1])], [(0, 0), (-6.5, 0), (-6.5, 4), (-4, 6), (0, 6)], "white")
def around(k, x0, y0, x1, y1, z, prof, mat):        # a moulding around a house: on the left of the way is the open air, so it runs with the clock
    k.sweep([(x0, y0, z), (x0, y1, z), (x1, y1, z), (x1, y0, z)], prof, mat, closed=True)
def door(k, f, m, w, h, trim="white", fan=True):
    """frame around a real door. fan = (height) a round window above it, one shape with the door"""
    frame(k, f, rect(m - w / 2, 0, m + w / 2, h), 10, trim, 1.6); k.box_on(f, m - w / 2 - 14, m + w / 2 + 14, 0, 7, h + 9, h + 14, trim)
def vault(k, x0, x1, y0, y1, z, rise, mat, n=24, cap=NODRAW, over=0, drop=0):
    """a barrel roof along x"""
    m, r = -(y0 + y1) / 2, (y1 - y0) / 2 + over; full(k, E_(x0), [(m - r, z - drop), (m + r, z - drop), *([(m + r, z)] if drop else []), *[(m + r * math.cos(math.pi * i / n), z + rise * math.sin(math.pi * i / n)) for i in range(0 if not drop else 1, n + (not drop))], *([(m - r, z)] if drop else [])][0 if drop else 2:], 0, x1 - x0, cap, mat)
def bow(k, x0, x1, y0, y1, z, rise, w, mat, n=24, over=0):
    """a rib that lies on a barrel roof, w high"""
    m, r = -(y0 + y1) / 2, (y1 - y0) / 2 + over; A = lambda e: [(m + (r + e) * math.cos(math.pi * i / n), max(z + .5, z + (rise + e) * math.sin(math.pi * i / n))) for i in range(n + 1)]; full(k, E_(x0), A(w) + A(-4)[::-1], 0, x1 - x0, mat)
def urn(k, x, y, z, mat="white", s=1.): k.lathe(x, y, z - .2, [(7 * s, 0), (7 * s, 3 * s), (3 * s, 5 * s), (3 * s, 8 * s), (9 * s, 14 * s), (12 * s, 22 * s), (11 * s, 27 * s), (14 * s, 30 * s), (14 * s, 32 * s), (9 * s, 34 * s), (4 * s, 41 * s), (0, 44 * s)], mat, 10)
def flag(k, x, y, z, h, mat="coral", yaw=0, r=2.): 
    """a mast with a pennant and a ball"""
    k.cyl(x, y, z - 2, z + h, r, "iron_white", 6); k.ball(x, y, z + h + r, r * 2, "gilded", 8, 6); c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); f = (x, y, c, s); full(k, f, [(r - .8, z + h - 30), (r - .8, z + h - 2), (62, z + h - 12), (62, z + h - 20)], -.5, .5, mat)
def bulbs(k, pts, r=3, mat="lit", n=6):
    for p in pts: k.ball(*p, r, mat, n, 4)
def line(a, b, step): n = max(1, round(math.dist(a, b) / step)); return [tuple(u + (v - u) * i / n for u, v in zip(a, b)) for i in range(n + 1)]
def sag(a, b, d, n=10): return [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n, a[2] + (b[2] - a[2]) * i / n - 4 * d * (i / n) * (1 - i / n)) for i in range(n + 1)]
# ---------------------------------------------------------------- RAILWAY STATION: brick and ivory like the old stations of Sao Paulo. The one thing: the clock tower, in the axis of the west gate
SX0, SY0, SX1, SY1, ST = -4016, 2684, -384, 4316, 516; SD = (-3270, -2170, -1070)
def portal(k, f, m, w, h, top, words=None):
    """the front of an entrance: ivory stone around door and round window, pilasters, a curved gable"""
    W = w / 2 + 92; fan = arched(m, w, h + 26, h + 26 + w * .62, h=w * .5); k.plate(f, unary_union([rect(m - W, 0, m + W, top), Polygon([(m - W, top - 1), (m + W, top - 1), *arc(m, top - W * .55, W * 1.141, 28.8, 151.2, 14)])]).difference(rect(m - w / 2, -1, m + w / 2, h)).difference(fan), 1, 9, "ivory")
    door(k, (f[0] - f[3] * 9, f[1] + f[2] * 9, f[2], f[3]), m, w, h); g = (f[0] - f[3] * .9, f[1] + f[2] * .9, f[2], f[3]); window(k, g, m, w, h + 26, h + 26 + w * .62, True, "lit_soft", nx=6, step=40, sill=False, key=False, tw=11) if False else None
    sp = h + 26 + w * .12; k.plate(f, fan, .9, 2.2, "lit_soft"); B = [LineString([(m, sp), (m + w * math.cos(a), sp + w * math.sin(a))]).buffer(1.8, cap_style=2) for a in [math.pi * i / 10 for i in range(1, 10)]] + [Point(m, sp).buffer(r).difference(Point(m, sp).buffer(r - 4)) for r in (w * .16, w * .33)] + [rect(m - w / 2, sp - 2, m + w / 2, sp + 2), fan.difference(fan.buffer(-5))]; k.plate(f, unary_union(B).intersection(fan), 2.2, 5, "iron_sea"); frame(k, (f[0] - f[3] * 9, f[1] + f[2] * 9, f[2], f[3]), fan, 10, "white", 1.4)
    for s in (-1, 1): pilaster(k, (f[0] - f[3] * 8.5, f[1] + f[2] * 8.5, f[2], f[3]), m + s * (W - 26), 36, 0, top - 2, 5, "white", "blocks")
    R = W * 1.141; C = arc(m, top - W * .55, R, 28.8, 151.2, 14); k.sweep([k.on(f, s, 9, z) for s, z in C], [(2, -2), (-10, -2), (-10, 3), (-13, 5), (-13, 10), (2, 10)][::-1], "white", (-f[3], f[2], 0)); k.box_on(f, m - W - 8, m + W + 8, 8, 20, top - 8, top + 2, "white")
def station(k):
    with one(k):
        holes = {"S": [(-d - 130, -d + 130, 180) for d in SD], "N": [(-1500, -1240, 180)], "E": [(-3560, -3300, 180)], "W": []}
        for n, f, a, b in (("S", S_(SY0), -SX1, -SX0), ("N", N_(SY1), SX0, SX1), ("E", E_(SX1), -SY1, -SY0), ("W", W_(SX0), SY0, SY1)): skin(k, f, a, b, 0, ST, holes[n], "brick")
        around(k, SX0, SY0, SX1, SY1, ST - 2, EAVES, "white"); f = S_(SY0)
        for d in SD: portal(k, f, -d, 260, 180, 452)
        for a, b in ((-3048, -2392), (-1948, -1292)):        # two groups of three windows between the portals
            for i in range(4): pilaster(k, f, -(a + (b - a) * i / 3), 34, 62, ST - 24, 7, "ivory")
            for i in range(3): m = -(a + (b - a) * (i + .5) / 3); window(k, f, m, 120, 112, 400); k.plate(f, Polygon(circ(m, 448, 17)), 0, 4, "white"); k.plate(f, Polygon(circ(m, 448, 11)), 3.8, 6, "seamid")
        for m in (-3760, -3610): window(k, f, -m, 104, 112, 380)
        [pilaster(k, f, -x, 34, 62, ST - 24, 7, "ivory") for x in (-3992, -3685, -3520)]
        window(k, f, 780, 90, 112, 380)
        f = N_(SY1)
        for i in range(13):
            m = SX0 + 150 + 278 * i
            if not -1660 < m < -1080: window(k, f, m, 110, 112, 380)
            pilaster(k, f, m + 139, 30, 62, ST - 24, 6, "ivory") if i < 12 and not -1560 < m + 139 < -1180 else None
        portal(k, f, -1370, 260, 180, 430); f = E_(SX1); portal(k, f, -3430, 260, 180, 452)
        [window(k, f, -y, 120, 112, 400) for y in (3080, 3790, 3990, 4190)]; [pilaster(k, f, -y, 34, 62, ST - 24, 7, "ivory") for y in (3170, 3690, 3890, 4090, 4292)]; f = W_(SX0); [window(k, f, 2830 + 268 * i, 120, 112, 400) for i in range(6)]; [pilaster(k, f, 2708 + 264 * i, 34, 62, ST - 24, 7, "ivory") for i in range(7)]
    with one(k):        # two halls of iron and glass
        for y0, y1 in ((SY0 + 50, 3500), (3500, SY1 - 50)):
            vault(k, SX0 + 40, SX1 - 300, y0, y1, ST, 300, "north_glass"); m, r = (y0 + y1) / 2, (y1 - y0) / 2
            for i in range(15): x = SX0 + 34 + (SX1 - 300 - SX0 - 46) * i / 14; bow(k, x, x + 12, y0, y1, ST, 300, 10, "iron_white")
            for a in (30, 60, 120, 150): y, z = m + r * math.cos(math.radians(a)), ST + 300 * math.sin(math.radians(a)); k.tube([(SX0 + 36, y, z), (SX1 - 302, y, z)], 4, "iron_white", 6)
            k.box((SX0 + 60, m - 46, ST + 290), (SX1 - 330, m + 46, ST + 326), "iron_white"); hip(k, SX0 + 50, m - 58, SX1 - 320, m + 58, ST + 325.5, 34, "roof_sea")
            for f, s in ((W_(SX0 + 40), 1), (E_(SX1 - 300), -1)): k.plate(f, [(s * m + (r - 2) * math.cos(math.pi * i / 24), ST + 298 * math.sin(math.pi * i / 24)) for i in range(25)], 0, 4, "ivory"); window(k, (f[0] - f[3] * 4, f[1], f[2], f[3]), s * m, 420, ST + 40, ST + 264, nx=8, sill=False)
        k.box((SX0 + 60, 3490, ST), (SX1 - 320, 3510, ST + 26), "steel"); hip(k, SX1 - 290, SY0 + 260, SX1 - 4, SY1 - 10, ST + 4, 120, "roof_clay")
        around(k, SX0, SY0, SX1, SY1, ST, [(0, 0), (4, 0), (4, 34), (7, 36), (7, 42), (-16, 42), (-16, 0)], "ivory"); [urn(k, x, SY0 + 5, ST + 42) for x in (-4010, -3685, -3520, -3048, -2830, -2610, -2392, -1948, -1730, -1510, -1292, -850)]
    tower(k)
def tower(k):
    """224 wide, its front stands in the plane of the station wall. Shaft, belfry, clock on four sides, steep roof"""
    x, y, r = -504, SY0 + 106, 112; z0, z1, z2 = ST, 1010, 1180
    with one(k):
        for f, c in ((S_(SY0), -x), (E_(SX1), -y)):        # its foot on the facade
            [pilaster(k, f, c + s * 91, 38, 0, ST - 24, 9, "ivory", "blocks") for s in (-1, 1)]; window(k, f, c, 92, 110, 420)
        k.box((x - r, y - r, z0 - 2), (x + r, y + r, z1), "brick"); R = lambda q: (x - q, y - q, x + q, y + q)
        for s in (-1, 1): [k.box((x + s * (r - 18) - 22, y + t * (r - 18) - 22, z0), (x + s * (r - 18) + 22, y + t * (r - 18) + 22, z1 - 3), "ivory") for t in (-1, 1)]
        around(k, *R(r), z0 + 44, [(0, 0), (8, 0), (8, 8), (5, 12), (0, 12)], "white"); around(k, *R(r), 742, BELT, "white"); around(k, *R(r), z1 - 4, EAVES, "white")
        for f, c in ((S_(y - r), -x), (N_(y + r), x), (E_(x + r), -y), (W_(x - r), y)):
            window(k, f, c, 62, 590, 720, key=True); k.plate(f, Polygon(circ(c, 872, 88, 36)), 0, 5, "ivory"); k.plate(f, Polygon(circ(c, 872, 84, 36)).difference(Polygon(circ(c, 872, 74, 36))), 4.8, 9, "sea"); k.plate(f, Polygon(circ(c, 872, 74.2, 36)), 4.8, 6, "porcelain")
            T = lambda a, p, q, w: LineString([(c - p * math.sin(math.radians(a)), 872 + p * math.cos(math.radians(a))), (c - q * math.sin(math.radians(a)), 872 + q * math.cos(math.radians(a)))]).buffer(w, cap_style=2); [k.plate(f, T(30 * i, 58, 70, 2.6 if i % 3 else 4), 5.8, 7, "ink") for i in range(12)]; k.plate(f, unary_union([T(305, -8, 40, 3.4), T(54, -12, 62, 2.2), Point(c, 872).buffer(6)]), 5.8, 9, "ink")        # ten to nine... the night of the raid: 22:09
        k.box((x - 92, y - 92, z1 - 2), (x + 92, y + 92, z1 + 16), "ivory"); around(k, *R(r), z1, [(0, 0), (6, 0), (6, 8), (-20, 8), (-20, 0)], "white")
        for s in (-1, 1):
            for t in (-1, 1): k.box((x + s * 78 - 15, y + t * 78 - 15, z1 + 15), (x + s * 78 + 15, y + t * 78 + 15, z2 - 1), "ivory")
        for f, c in ((S_(y - 92), -x), (N_(y + 92), x), (E_(x + 92), -y), (W_(x - 92), y)): full(k, f, rect(c - 64, 1090, c + 64, z2 - 1).difference(arched(c, 112, 1000, 1166)), -20, -2, "ivory"); full(k, f, rect(c - 62, z1 + 42, c + 62, z1 + 47), -13, -9, "iron_sea"); [full(k, f, rect(c - 54 + 12 * i, z1 + 15, c - 52 + 12 * i, z1 + 43), -12, -10, "iron_sea") for i in range(10)]
        k.lathe(x, y, 1076, [(36, 0), (34, 5), (26, 14), (21, 36), (14, 48), (5, 53), (5, 104)], "brass_old", 16); k.box((x - 92, y - 92, z2 - 2), (x + 92, y + 92, z2 + 2), "ivory"); around(k, x - 92, y - 92, x + 92, y + 92, z2 - 2, EAVES, "white"); hip(k, x - 108, y - 108, x + 108, y + 108, z2 + 1.8, 40, "roof_clay"); hip(k, x - 84, y - 84, x + 84, y + 84, z2 + 10, 170, "roof_clay"); flag(k, x, y, z2 + 168, 70, "coral", 20)
# ---------------------------------------------------------------- SHOOTING CLUB: a hunting lodge with a saw of clay roofs, a big timber gable in the middle
CX0, CY0, CX1, CY1, CT = -16, 2684, 3916, 4416, 436
def gable(k, x0, x1, y0, y1, z, h, over=26, mat="roof_clay", thick=12, face="ivory"):
    """roof with its ridge along y and a wall in both ends"""
    m = -(x0 + x1) / 2; w = (x1 - x0) / 2; g = h / w; f = S_(y1 + over); t = thick; full(k, f, [(m - w, z), (m, z + h), (m + w, z), (m + w, z + t), (m, z + h + t), (m - w, z + t)], 0, y1 - y0 + 2 * over, "walnut_dark", mat)
    for f, c in ((S_(y0), m), (N_(y1), -m)): full(k, f, [(c - w, z + .45), (c + w, z + .45), (c + w, z + .5), (c, z + h + .5), (c - w, z + .5)], -14, 1.5, face)
def club(k):
    with one(k):
        D = (430, 3130); n = 12; w = (CX1 - CX0) / n; holes = {"S": [(-d - 130, -d + 130, 180) for d in D], "N": [(1000, 1260, 180)], "W": [(3300, 3560, 180)], "E": []}
        for n_, f, a, b in (("S", S_(CY0), -CX1, -CX0), ("N", N_(CY1), CX0, CX1), ("E", E_(CX1), -CY1, -CY0), ("W", W_(CX0), CY0, CY1)): skin(k, f, a, b, 0, CT, holes[n_], "facade")
        around(k, CX0, CY0, CX1, CY1, CT - 4, [(0, -16), (3, -15), (4, -9), (9, -6), (9, 0), (0, 0)], "white"); mid = (CX0 + 4 * w, CX0 + 8 * w)
        for i in range(n):
            a = CX0 + w * i; m = a + w / 2
            for f, c in ((S_(CY0), -m), (N_(CY1), m)):
                hs = [(p + q) / 2 for p, q, _ in holes["S" if f[1] == CY0 else "N"]]
                if any(abs(c - h) < 200 for h in hs): h = min(hs, key=lambda h: abs(c - h)); door(k, f, h, 260, 180); k.plate(f, [(h - 160, 206), (h + 160, 206), (h, 290)], 0, 10, "white"); k.plate(f, [(h - 120, 212), (h + 120, 212), (h, 275)], 9.8, 12, "sea"); (window(k, f, c, 150, 300, 410, False, step=60, key=False) if False else None)
                elif 4 <= i < 8: window(k, f, c, 170, 100, 372, sash="iron_sea")
                else: window(k, f, c, 160, 100, 360)
            if not 4 <= i < 8:
                gable(k, a, a + w, CY0, CY1, CT, 128)
                for f, c in ((S_(CY0), -m), (N_(CY1), m)): k.plate(f, Polygon(circ(c, CT + 52, 26)), 1.5, 3, "sea"); k.plate(f, Polygon(circ(c, CT + 52, 30)).difference(Polygon(circ(c, CT + 52, 22))), 1.5, 6, "white"); k.plate(f, unary_union([rect(c - 24, CT + 50, c + 24, CT + 54), rect(c - 2, CT + 28, c + 2, CT + 76)]), 2.8, 4.6, "white")
        for i in range(n + 1):
            x = CX0 + w * i; x = min(max(x, CX0 + 20), CX1 - 20)
            for f, c, hh in ((S_(CY0), -x, holes["S"]), (N_(CY1), x, holes["N"])): (pilaster(k, f, c, 36, 62, CT - 18, 7, "white") if not any(p - 34 < c < q + 34 for p, q, _ in hh) else None)
        for f, L, hh in ((W_(CX0), [CY0 + 20 + 282 * i for i in range(7)], holes["W"]), (E_(CX1), [-CY1 + 20 + 282 * i for i in range(7)], [])):
            for s in L: (pilaster(k, f, s, 36, 62, CT - 18, 7, "white") if not any(p - 34 < s < q + 34 for p, q, _ in hh) else None)
            for s in L[:-1]: (window(k, f, s + 141, 150, 100, 360) if not any(p - 90 < s + 141 < q + 90 for p, q, _ in hh) else None)
        door(k, W_(CX0), 3430, 260, 180)
        # the big gable: half timbered, letters, antlers of wood
        a, b = mid; m = (a + b) / 2; h = 330; gable(k, a - 10, b + 10, CY0 - 8, CY1 + 8, CT, h, 44, thick=16); W = (b - a) / 2 + 10; at = lambda q: CT + h * (1 - abs(q) / W)
        for f, c in ((S_(CY0 - 8), -m), (N_(CY1 + 8), m)):
            T = [LineString([(c - W + 30, CT + 8), (c, at(0) - 6), (c + W - 30, CT + 8)]).buffer(9, join_style=2, cap_style=2), rect(c - W + 20, CT, c + W - 20, CT + 16), rect(c - W * .52, CT + 150, c + W * .52, CT + 164), rect(c - 7, CT + 150, c + 7, at(0) - 4)] + [rect(c + q - 6, CT + 8, c + q + 6, at(q) - 6) for q in (-520, -400, 400, 520, -290, 290)] + [LineString([(c + s * p, CT + 10), (c + s * q, CT + 150)]).buffer(6, cap_style=2) for s in (-1, 1) for p, q in ((396, 300), (290, 210))] + [LineString([(c + s * 8, CT + 168), (c + s * 110, CT + 250)]).buffer(6, cap_style=2) for s in (-1, 1)]; G = Polygon([(c - W + 6, CT), (c + W - 6, CT), (c, at(0) - 2)]); k.plate(f, unary_union(T).intersection(G), 1.3, 6, "walnut")
            k.box_on(f, c - 262, c + 262, 1, 8, CT + 34, CT + 132, "sea"); k.plate(f, rect(c - 270, CT + 26, c + 270, CT + 140).difference(rect(c - 258, CT + 38, c + 258, CT + 128)), 1, 12, "white")
        f = S_(CY0 - 8); [k.sweep([k.on(f, -m + s * (W + 4), 40, CT - 20), k.on(f, -m, 40, CT - 20 + h + 3 * 0 + 24 * 0)], [(-10, 0), (10, 0), (10, 5), (-10, 5)], "white", (0, -1, 0)) for s in ()]
        # lantern on the ridge with a weather cock
        y = (CY0 + CY1) / 2 - 300; z = CT + h; k.box((m - 62, y - 62, z - 40), (m + 62, y + 62, z + 40), "white"); [k.box((m + s * 48 - 8, y + t * 48 - 8, z + 39), (m + s * 48 + 8, y + t * 48 + 8, z + 120), "white") for s in (-1, 1) for t in (-1, 1)]; k.box((m - 40, y - 40, z + 39), (m + 40, y + 40, z + 119), "sea"); k.box((m - 66, y - 66, z + 119), (m + 66, y + 66, z + 128), "white"); hip(k, m - 76, y - 76, m + 76, y + 76, z + 127.8, 84, "roof_sea"); flag(k, m, y, z + 208, 50, "gilded", 200)
    label(k, "SHOOTING CLUB", S_(CY0 - 8), -m, 8.6, CT + 83, 270, 78); label(k, "SHOOTING CLUB", N_(CY1 + 8), m, 8.6, CT + 83, 90, 78)
def label(k, words, f, s, d, z, face, size, color="246 232 200 255"): x, y, _ = k.on(f, s, d, 0); k.text(words, x, y, z, face, size, color)
# ---------------------------------------------------------------- CARNIVAL HALL: a striped barrel over an arcade. The one thing: the sun with the face in its gable, towards fair and circus
KX0, KY0, KX1, KY1, KT = -2416, 4734, 2016, 6966, 716
def carnival(k):
    KH = {"S": [(-d - 130, -d + 130, 180) for d in (-1370, 1030)], "E": [(-5960, -5700, 180)], "N": [], "W": []}; n = 16; w = (KX1 - KX0) / n; rise = 500
    with one(k):
        for n_, f, a, b in (("S", S_(KY0), -KX1, -KX0), ("N", N_(KY1), KX0, KX1), ("E", E_(KX1), -KY1, -KY0), ("W", W_(KX0), KY0, KY1)): skin(k, f, a, b, 0, KT, KH[n_], "facade")
        around(k, KX0, KY0, KX1, KY1, KT - 4, EAVES, "white"); around(k, KX0, KY0, KX1, KY1, 470, BELT, "coral")
        for f, lo, hi, N, hh in ((S_(KY0), -KX1, -KX0, n, KH["S"]), (N_(KY1), KX0, KX1, n, []), (E_(KX1), -KY1, -KY0, 8, KH["E"]), (W_(KX0), KY0, KY1, 8, [])):
            q = (hi - lo) / N; hs = [(a + b) / 2 for a, b, _ in hh]
            for i in range(N + 1): s = min(max(lo + q * i, lo + 25), hi - 25); (pilaster(k, f, s, 40, 62, 462, 9, "white"), pilaster(k, f, s, 34, 484, KT - 26, 7, "white")) if not any(abs(s - h) < 244 for h in hs) else pilaster(k, f, s, 34, 484, KT - 26, 7, "white")
            for i in range(N):
                m = lo + q * (i + .5); near = [h for h in hs if abs(m - h) < q / 2 + 130]; window(k, f, m, q - 120, 528, 672, False, step=70, sill=False, nx=4, key=False, tw=7)
                if not near: window(k, f, m, q - 104, 84, 430, pane="pane_day", step=70)
            for h in hs: portal(k, f, h, 260, 180, 440)
    with one(k):
        for i in range(n): vault(k, KX0 - 20 + (KX1 - KX0 + 40) * i / n, KX0 - 20 + (KX1 - KX0 + 40) * (i + 1) / n, KY0, KY1, KT, rise, "north_cloth_coral" if i % 2 else "north_cloth", 32, over=16)
        for i in range(n + 1): x = KX0 - 26 + (KX1 - KX0 + 40) * i / n; bow(k, x, x + 12, KY0, KY1, KT, rise, 9, "white", 32, over=16)
    with one(k):
        m = (KY0 + KY1) / 2; R = (KY1 - KY0) / 2
        for f, c, s in ((E_(KX1 + 20), -m, 0), (W_(KX0 - 20), m, 0)):
            half = Polygon([(c + (R + 10) * math.cos(math.pi * i / 32), KT + (rise - 6) * math.sin(math.pi * i / 32)) for i in range(33)]); k.plate(f, half, 0, 4, "ivory"); z = KT + 4
            for i in range(13):        # rays of the sun
                a0, a1 = math.pi * (i + .14) / 13, math.pi * (i + .86) / 13; L = lambda a, q: (c + R * q * math.cos(a), z + rise * q * math.sin(a)); k.plate(f, [L(a0, .46), L(a1, .46), L(a1, .9), L((a0 + a1) / 2, .95), L(a0, .9)], 3.8, 9, ("coral", "ochre", "seamid")[i % 3])
            O = lambda q, n=40: Polygon([(c + R * q * math.cos(math.pi * i / n), z + rise * q * math.sin(math.pi * i / n) * 1.0) for i in range(n + 1)]); k.plate(f, O(.42).difference(O(.385)), 3.8, 14, "white"); k.plate(f, O(.386), 3.8, 8, "ochre"); e = rise * .386
            for s in (-1, 1): k.plate(f, affinity.scale(Point(c + s * 120, z + 92).buffer(34), 1, .8), 7.8, 11, "white"); k.plate(f, Point(c + s * 116, z + 90).buffer(15), 10.8, 13, "ink"); k.plate(f, affinity.scale(Point(c + s * 210, z + 46).buffer(26), 1, .8), 7.8, 10, "rose"); k.plate(f, LineString([(c + s * 76, z + 130), (c + s * 120, z + 146), (c + s * 166, z + 128)]).buffer(7), 7.8, 11, "walnut")
            k.plate(f, [(c - 20, z + 52), (c + 20, z + 52), (c, z + 108)], 7.8, 16, "coral"); k.plate(f, unary_union([LineString([(c + 100 * math.cos(a), z + 48 - 34 * math.sin(a)) for a in [math.pi * i / 12 for i in range(13)]]).buffer(7)]), 7.8, 12, "wine"); bulbs(k, [k.on(f, c + (R - 26) * math.cos(math.pi * i / 36), 6, KT + (rise - 26) * math.sin(math.pi * i / 36)) for i in range(1, 36)], 7)
        # the sign on the south eaves: a board on an iron frame, seen from the hotel over the station
        x0, x1, zb = -700, 300, KT + 70; f = S_(KY0 - 2); [k.box((x - 5, KY0 - 2, KT - 2), (x + 5, KY0 + 8, KT + 240), "iron") for x in (x0 + 60, x0 + 360, x1 - 360, x1 - 60)]; [k.tube([(x, KY0 + 4, KT + 220), (x, KY0 + 210, KT + 262)], 4, "iron", 6) for x in (x0 + 60, x1 - 60)]; b = unary_union([rect(-x1, zb, -x0, zb + 160), Polygon(arc(200, zb - 40, 330, 20, 160, 16))]); full(k, f, b, 0, 8, "coral"); k.plate(f, b.buffer(1.5).difference(b.buffer(-14)), 7.6, 12, "white"); g = b.buffer(-7).exterior; bulbs(k, [k.on(f, *(lambda p: (p.x, 13, p.y))(g.interpolate(i / 64, normalized=True))) for i in range(64)], 5)
    label(k, "CARNIVAL HALL", S_(KY0 - 2), 200, 8.6, zb + 84, 270, 170)
# ---------------------------------------------------------------- SNAKE HOUSE: a round palm house, white ribs, a glass dome with a lantern. The one thing: the dome
def snake(k):
    cx, cy, top = -4350, 150, 616; P = house.facades(k.gray)["SNAKE HOUSE OUT"][0]; W = house.elevation(k.gray, P, 0, top, "north", True)
    with one(k):
        for w in W:
            f, L = w["f"], w["length"]; D = [h for h in w["holes"] if h[2] < 5 and h[4] == "open"]; a = math.degrees(math.atan2((w["a"][1] + w["b"][1]) / 2 - cy, (w["a"][0] + w["b"][0]) / 2 - cx))
            if D: s0, s1 = D[0][:2]; k.plate(f, rect(0, 0, L, top - 3).difference(rect(s0, -1, s1, 150)), 0, 1, "ivory", wall=True); k.plate(f, rect(s0 + .5, 196, s1 - .5, 480), 1, 2, "pane_day", at=(s1, 480), fit=(s1 - s0, 284)); k.plate(f, unary_union([rect(s0, z - 2, s1, z + 2) for z in (198, 250, 302, 354, 406, 478)] + [rect(s0 + (s1 - s0) * i / 4 - 2, 196, s0 + (s1 - s0) * i / 4 + 2, 480) for i in range(1, 4)]), 2, 4.5, "iron_white"); k.box_on(f, max(0, s0 - 8), s1 + 8, 1, 12, 150, 192, "sea"); continue
            k.plate(f, rect(0, 0, L, 66), 0, 5, "blocks"); k.box_on(f, 0, L, 0, 8, 66, 74, "white"); k.plate(f, rect(0, 74, L, top - 3), 0, 1, "ivory", wall=True); window(k, f, L / 2, L - 52, 92, 500, nx=5, step=62, sill=False, tw=8)
            k.plate(f, Polygon(circ(L / 2, 552, 15)), 1, 4, "seamid")
        for w in W:        # a pilaster on every corner of the 32
            x, y = w["a"]; d = math.hypot(x - cx, y - cy); u = ((x - cx) / d, (y - cy) / d); yaw = math.degrees(math.atan2(u[1], u[0])); near = abs(y - 386) < 2 and x > cx
            for r, z0, z1, wd in ((7, -.5, 65.2, 34), (5, 64.8, 540, 24), (8, 539.5, 556, 32)):
                if near and z0 < 190: continue
                k.box((x + u[0] * (r / 2 - 4) - r / 2 - 4, y + u[1] * (r / 2 - 4) - wd / 2, z0), (x + u[0] * (r / 2 - 4) + r / 2 + 4, y + u[1] * (r / 2 - 4) + wd / 2, z1), "white", yaw=yaw)
        C = lambda r, z, n=32, o=0: [(cx + r * math.cos(2 * math.pi * (i + o) / n), cy + r * math.sin(2 * math.pi * (i + o) / n), z) for i in range(n)]; R = 1208
        k.sweep(C(R, top - 4), [(-a, b) for a, b in EAVES], "white", closed=True)
        # a low ring of green tiles, then the glass: both lie on rings, so that the panes of the roof stay free (radius 700)
        k.sweep(C(R + 10, top), [(0, 0), (0, 8), (444, 150), (444, 126), (20, 0)], "roof_sea", closed=True, smooth=None); k.sweep(C(770, top - 1), [(0, 0), (16, 0), (16, 186), (0, 186)], "white", closed=True); k.sweep(C(778, top + 180), [(0, 0), (0, 14), (26, 14), (26, 0)], "white", closed=True)
        dome = [(764 * math.cos(math.radians(a)), top + 190 + 330 * math.sin(math.radians(a))) for a in range(0, 81, 8)]
        for (r0, z0), (r1, z1) in zip(dome, dome[1:]): k.sweep(C(r0, z0), [(0, 0), (r0 - r1, z1 - z0), (r0 - r1 + 1, z1 - z0 - 1.5), (1, -1.5)], "glass_sea", closed=True, smooth=None)
        for i in range(32): a = 2 * math.pi * i / 32; k.tube([(cx + r * math.cos(a), cy + r * math.sin(a), z) for r, z in dome], 5 if i % 2 else 9, "iron_white", 6)
        [k.tube(C(r, z), 4.5, "iron_white", 6, closed=True) for r, z in dome[2:-1:2]]; r, z = dome[-1]; k.lathe(cx, cy, z - 8, [(r + 12, 0), (r + 12, 12), (r - 20, 16), (r - 20, 90), (r + 4, 92), (r + 4, 102), (r * .7, 138), (r * .25, 156), (8, 162), (8, 176), (16, 188), (8, 200), (0, 232)], "roof_sea", 24); [full(k, (cx, cy, math.cos(a), math.sin(a)), rect(r - 26, z + 6, r - 8, z + 84), -5, 5, "iron_white") for a in [2 * math.pi * i / 16 for i in range(16)]]
        for i in range(0, 32, 2): x, y, _ = C(R + 6, 0)[i]; urn(k, x, y, top, s=1.3)
        # the porch: a round roof on two snakes of iron
        x = -3146; y0, y1 = 210, 390
        for y in (y0 - 22, y1 + 22): k.tube([(x - 14, y, 150), (x + 34, y, 160), (x + 84, y, 196)], 5, "iron_sea", 8); k.ball(x + 84, y, 196, 8, "gilded", 8, 6)
        full(k, E_(x - 10), swell(-300, 124, 195.5, 60), 0, 104, "stripe_awning", "sea"); k.plate(E_(x + 94), swell(-300, 116, 199, 53), -.2, 2, "ivory")
    k.hide_text("SNAKE HOUSE"); label(k, "SNAKE HOUSE", E_(x + 94), -300, 2.6, 219, 0, 40, "30 92 86 255")
# ---------------------------------------------------------------- WATER TOWERS: two iron towers, coral and sea (two teams). The gray round columns stay what they are, this is their dress
def towers(k):
    for x, band, num in ((-2300, "iron_coral", "1"), (-1700, "iron_sea", "2")):
        y = 1715; P = lambda r, a, z: (x + r * math.cos(math.radians(a)), y + r * math.sin(math.radians(a)), z); ring = lambda r, z, n=32: [P(r, 360 * i / n, z) for i in range(n)]
        with one(k):
            k.lathe(x, y, 0, [(154, 0), (154, 12), (150, 15), (126, 15.5)], "blocks", 32); k.cyl(x, y, 13.8, 1062, 123, "iron_white", 32)
            for i in range(8): a = 22.5 + 45 * i; k.tube([P(133, a, 15), P(133, a, 1070)], 8, band, 8); k.lathe(*P(133, a, 14.4), [(14, 0), (14, 7), (10, 12), (8, 14)], "iron", 8)
            for j in range(6):
                z = 20 + 174 * j; k.sweep(ring(122, z + 170), [(0, 0), (-16, 0), (-16, 12), (0, 12)], band, closed=True)
                for i in range(8): a = 22.5 + 45 * i; [k.tube([P(133, a + (0 if s else 45), z + 4), P(127.5, a + 22.5, z + 86 + s * 5), P(133, a + (45 if s else 0), z + 168)], 2.6, "iron", 6) for s in (0, 1)]; k.ball(*P(128, a + 22.5, z + 88), 8, "brass_old", 8, 6)
            for i in range(16): a = 11.25 + 22.5 * i; k.tube([P(125, a, 1000), P(150, a, 1048), P(214, a, 1094)], 5, band, 6)
            k.lathe(x, y, 1050, [(124, 0), (150, 16), (222, 44), (233, 52), (233, 256), (246, 260), (246, 268), (236, 272), (190, 312), (120, 346), (44, 362), (44, 372), (30, 374), (30, 410), (52, 412), (52, 418), (30, 436), (8, 446), (8, 476), (16, 488), (8, 500), (0, 520)], "iron_sea", 40); k.lathe(x, y, 1172, [(232, 0), (236, 1), (236, 66), (232, 67)], "iron_white" if num == "2" else "iron_coral", 40)
            for z in (1113, 1164, 1246, 1296): k.sweep(ring(232, z, 40), [(0, 0), (-5, 0), (-5, 7), (0, 7)], "brass_old", closed=True)
            for i in range(20): a = 18 * i + 4.5; k.box_on((*P(233, a, 0)[:2], math.sin(math.radians(a)), -math.cos(math.radians(a))), -2, 2, 0, 3, 1100, 1300, "iron_sea")
            k.sweep(ring(250, 1106, 40), [(-26, 0), (18, 0), (18, 5), (-26, 5)], "iron", closed=True); [k.tube([P(273, 360 * i / 20, 1110), P(273, 360 * i / 20, 1146)], 1.6, band, 6) for i in range(20)]; [k.tube(ring(273, z, 40), 1.6, band, 6, closed=True) for z in (1128, 1146)]; [k.tube([P(232, 360 * i / 20 + 9, 1108 - 46), P(270, 360 * i / 20 + 9, 1107)], 3, "iron", 6) for i in range(0)]
            for s in (-7, 7): k.tube([(x + s, y - 149, 150), (x + s, y - 149, 1060), (x + s, y - 226, 1108)], 1.5, "iron", 6)
            k.many([((x - 7, y - 149.6, 156 + 14 * i), (x + 7, y - 148.4, 157.2 + 14 * i)) for i in range(64)], "iron"); [k.box((x - 8.5, y - 150, z), (x + 8.5, y - 132, z + 3), "iron") for z in (196, 540, 890)]
        for s, f in ((-1, 270), (1, 90)): k.text(num, x, y + s * 237, 1205, f, 80, "30 60 58 255" if num == "2" else "246 236 214 255")
def board(k, x, y, words, mat, z0=200, z1=300, size=74, both=True):
    """the signs of the gray map (post 16 x 16, board 520 x 8) as real ones: iron post, two braces, wooden board, bulbs along the edge"""
    with one(k):
        k.box((x - 8, y - 8, 0), (x + 8, y + 8, z0 + 2), "iron_sea", 1); k.box((x - 11, y - 11, 0), (x + 11, y + 11, 16), "iron_sea", 2); k.box((x - 260, y - 4, z0), (x + 260, y + 4, z1), mat)
        for s in (-1, 1): k.tube([(x + s * 6, y, z0 - 74), (x + s * 62, y, z0 - 34), (x + s * 120, y, z0 + 1)], 3, "iron_sea", 8); k.ball(x + s * 62, y, z0 - 34, 5, "gilded", 8, 6)
        for f, c in ((S_(y - 4), -x), (N_(y + 4), x)): k.plate(f, rect(c - 264, z0 - 4, c + 264, z1 + 4).difference(rect(c - 250, z0 + 10, c + 250, z1 - 10)), -3.5, 5, "white"); bulbs(k, [k.on(f, *p) for z in (z0 + 3, z1 - 3) for p in [(c - 250 + 500 * i / 16, 5, z) for i in range(17)]], 3.2)
    label(k, words, S_(y - 4), -x, .8, (z0 + z1) / 2, 270, size); label(k, words, N_(y + 4), x, .8, (z0 + z1) / 2, 90, size)
# ---------------------------------------------------------------- FAIRGROUND. The one thing: the white wheel, 1400 high, behind the free square
WX, WY, WZ, WR = 3375, 6930, 776, 590
def wheel(k):
    P = lambda r, a, y: (WX + r * math.cos(a), WY + y, WZ + r * math.sin(a)); n = 16; A = [2 * math.pi * i / n for i in range(n)]
    with one(k, False):
        for s in (-1, 1):
            y = s * 44
            for r, q in ((WR, 6), (WR - 76, 4)): k.tube([P(r, 2 * math.pi * i / 64, y) for i in range(64)], q, "iron_white", 6, closed=True)
            k.tube([P(300, 2 * math.pi * i / 32, y * 1.0) for i in range(32)], 3, "iron_sea", 6, closed=True)
            for i, a in enumerate(A):
                k.tube([P(46, a, s * 52), P(300, a, y), P(WR, a, y)], 4, "iron_white", 6); b = a + math.pi / n; k.tube([P(WR, a, y), P(WR - 76, b, y), P(WR, a + 2 * math.pi / n, y)], 2.4, "iron_sea", 6); k.tube([P(52, a, s * 52), P(300, b, y), P(52, a + 2 * math.pi / n, s * 52)], 1.8, "iron_white", 6)
            bulbs(k, [P(WR + 5, 2 * math.pi * (i + .5) / 64, y) for i in range(64)], 5); bulbs(k, [P(300, 2 * math.pi * (i + .5) / 32, y + s * 3) for i in range(32)], 4)
            # the star on the hub
            k.plate(S_(WY - 58) if s < 0 else N_(WY + 58), Polygon([(s * WX + (104 if i % 2 else 52) * math.sin(math.pi * i / 16), WZ + (104 if i % 2 else 52) * math.cos(math.pi * i / 16)) for i in range(32)]), -6, 3, "coral"); k.plate(S_(WY - 58) if s < 0 else N_(WY + 58), Polygon(circ(s * WX, WZ, 46, 28)), 2.8, 8, "gilded")
        k.tube([(WX, WY - 108, WZ), (WX, WY + 108, WZ)], 15, "iron", 14); k.tube([(WX, WY - 58, WZ), (WX, WY + 58, WZ)], 55, "iron_sea", 20)
        for a in A: k.tube([P(WR - 76, a + math.pi / n, -44), P(WR - 76, a + math.pi / n, 44)], 3, "iron_white", 6)
        for s in (-1, 1):        # two A-shaped frames, the axle lies in a block on top of each
            Q = lambda e, t: (WX + e * (300 - 288 * t), WY + s * (122 - 32 * t), 40 + (WZ - 46) * t)
            for e in (-1, 1): k.tube([Q(e, 0), Q(e, 1)], (15, 11), "iron_white", 10); k.lathe(*Q(e, 0)[:2], 39.5, [(30, 0), (30, 6), (20, 14)], "iron_sea", 12)
            for t in (.2, .42, .64, .82): k.tube([Q(-1, t), Q(1, t)], 5, "iron_white", 8)
            for t, u in ((.2, .42), (.42, .64), (.64, .82)): k.tube([Q(-1, t), Q(1, u)], 3, "iron_sea", 6); k.tube([Q(1, t), Q(-1, u)], 3, "iron_sea", 6)
            k.box((WX - 30, WY + s * 90 - 14, WZ - 30), (WX + 30, WY + s * 90 + 14, WZ + 26), "iron_sea", 3)
        for e in (-1, 1):
            for t in (.2, .42): a = WX + e * (300 - 288 * t); k.tube([(a, WY - 122 + 32 * t, 40 + (WZ - 46) * t), (a, WY + 122 - 32 * t, 40 + (WZ - 46) * t)], 4, "iron_white", 6)
        k.box((WX - 128, WY - 148, 9.5), (WX + 128, WY - 93, 17.5), "planks_white")
        for x0, x1 in ((WX - 146, WX - 64), (WX + 64, WX + 146)): k.rail([(x0, WY - 90, 34), (x1, WY - 90, 34)], "iron_sea", 36, "iron", 9)
    for e in (-1, 1): [k.box((WX + e * 300 - 36, WY + s * 122 - 36, 0), (WX + e * 300 + 36, WY + s * 122 + 36, 40), "blocks", 2, solid=True) for s in (-1, 1)]
    k.box((WX - 150, WY - 92, 0), (WX + 150, WY + 70, 34), "planks", 1, solid=True); k.box((WX - 130, WY - 150, 0), (WX + 130, WY - 92, 17), "planks", 1, solid=True)
    for i, a in enumerate(A): k.prop("mi_north_gondola", *P(WR, a, 0), 0, 1., tint=("255 255 255", "255 226 190", "196 236 228")[i % 3])
    k.box((WX - 42, WY - 42, 54), (WX + 42, WY + 42, 120), "materials/tools/toolsplayerclip", solid=True)        # the lowest cabin stops people
    k.lamp(WX, WY - 80, WZ, 5000, 1100, "255 226 186")
def string(k, pts, d=34, every=46, poles=(), h=270):
    """bulbs on a cable from pole to pole, nothing ends in the air"""
    for a, b in zip(pts, pts[1:]): L = sag(a, b, d, max(4, round(math.dist(a, b) / every))); k.tube(L, 1, "iron", 5); [k.ball(p[0], p[1], p[2] - 4, 4, ("lit", "lit", "lit_coral", "lit", "lit_sea")[i % 5], 6, 4) for i, p in enumerate(L[1:-1])]
def pole(k, x, y, h, pennant=None):
    """striped mast of the fair: thin, people stop at it"""
    k.cyl(x, y, 0, h, 4.5, "iron_white", 8, solid=True); k.lathe(x, y, 0, [(6.9, 0), (6.9, 10), (5.6, 14), (5.6, 26), (4.2, 30)], "iron_sea", 10); k.lathe(x, y, h - 3, [(4, 0), (9, 4), (9, 7), (4, 11), (7, 17), (0, 26)], "gilded", 8)
    if pennant: k.plate((x, y, 1, 0), [(3.5, h - 52), (3.5, h - 12), (64, h - 32)], -.6, .6, pennant)
def fair(k):
    x0, y0, x1, y1 = 2310, 4762, 4440, 6742; gx = 3500
    with one(k, False):
        P = [(x0, y0), (x0, 5330), (x0, 6060), (x0, y1), (2950, y1), (3800, y1), (x1, y1), (x1, 6080), (x1, 5420), (x1, y0), (4110, y0), (gx + 292, 4748)]; Q = [(x0, y0), (2770, y0), (gx - 292, 4748)]
        for i, (x, y) in enumerate(P[:-1] + Q[1:-1]): pole(k, x, y, 262, ("coral", "seamid", "ochre")[i % 3])
        H = lambda L: [(x, y, 268 if (x, y) not in ((gx + 292, 4748), (gx - 292, 4748)) else 300) for x, y in L]; string(k, H(P)); string(k, H(Q))
        # the gate around the gray post: two small towers with striped hats, a fan of rays above the board
        for s in (-1, 1):
            x = gx + s * 306; k.box((x - 34, 4716, 0), (x + 34, 4784, 30), "blocks", 1.5); k.box((x - 29, 4721, 29.5), (x + 29, 4779, 330), "sea", 1); k.box((x - 37, 4713, 329), (x + 37, 4787, 341), "white", 1.5); k.lathe(x, 4750, 340.5, [(48, 0), (46, 4), (30, 30), (14, 66), (4, 96), (4, 118), (9, 126), (0, 138)], "iron_coral", 16)
            for f, c in ((S_(4721), -x), (N_(4779), x)): k.plate(f, rect(c - 22, 46, c + 22, 316).difference(rect(c - 16, 52, c + 16, 310)), -.5, 3, "ochre"); k.plate(f, [(c + (18 if i % 2 else 7) * math.sin(math.pi * i / 8), 230 + (18 if i % 2 else 7) * math.cos(math.pi * i / 8)) for i in range(16)], -.5, 3, "ochre"); bulbs(k, [k.on(f, c + e * 24.5, 2, z) for e in (-1, 1) for z in range(56, 320, 22)], 3)
        fan = lambda r, a0=12, a1=168: [(gx * 1 + r * math.cos(math.radians(a0 + (a1 - a0) * i / 24)), 296 + r * .62 * math.sin(math.radians(a0 + (a1 - a0) * i / 24))) for i in range(25)]
        f = N_(4750); half = Polygon(fan(252, 0, 180)); k.plate(f, half, -5, 5, "coral")
        for d0, d1 in ((4.8, 8), (-8, -4.8)):
            k.plate(f, half.buffer(1).difference(half.buffer(-10)), *((4.5, 8) if d0 > 0 else (-8, -4.5)), "white"); k.plate(f, unary_union([Polygon([(gx, 297), (gx + 236 * math.cos(math.radians(a)), 297 + 146 * math.sin(math.radians(a))), (gx + 236 * math.cos(math.radians(a + 9)), 297 + 146 * math.sin(math.radians(a + 9)))]) for a in range(4, 176, 18)]).difference(Point(gx, 297).buffer(62)), *((4.8, 7) if d0 > 0 else (-7, -4.8)), "ochre"); k.plate(f, Polygon(circ(gx, 297, 58, 28)).intersection(rect(0, 296.5, 9999, 999)), *((4.1, 7.5) if d0 > 0 else (-7.5, -4.1)), "seamid")
        bulbs(k, [(gx + 248 * math.cos(math.radians(a)), 4750 + s * 9.5, 297 + 154 * math.sin(math.radians(a))) for a in range(6, 180, 8) for s in (-1, 1)], 4)
        # floor: a border of stone, in the middle a rose of the winds, both flat
        k.floor(rect(x0 - 8, y0 - 10, x1 + 8, y1 + 6).difference(rect(x0 + 60, y0 + 58, x1 - 60, y1 - 62)), 0, "flags", up=1.5); c = (3375, 5752); k.floor(Point(c).buffer(330, 12).difference(Point(c).buffer(296, 12)), 0, "flags", up=1.5)
        for a0, r, m in ((0, 286, "terracotta"), (45, 200, "slate_floor")): k.floor(unary_union([Polygon([c, (c[0] + r * .24 * math.cos(math.radians(a - 45)), c[1] + r * .24 * math.sin(math.radians(a - 45))), (c[0] + r * math.cos(math.radians(a)), c[1] + r * math.sin(math.radians(a))), (c[0] + r * .24 * math.cos(math.radians(a + 45)), c[1] + r * .24 * math.sin(math.radians(a + 45)))]) for a in range(a0, 360 + a0, 90)]).buffer(0), 0, m, up=1.5 if a0 == 0 else 1.9)
    for s in (-1, 1): k.box((gx + s * 306 - 34, 4716, 0), (gx + s * 306 + 34, 4784, 340), "materials/tools/toolsplayerclip", solid=True)
    board(k, gx, 4750, "FAIRGROUND", "sea"); TW = ("255 255 255", "255 232 200", "214 240 232")
    for i, (x, y, a) in enumerate(((2500, 4486, 90), (2810, 4486, 90), (3180, 4486, 90), (3640, 4486, 90), (4716, 5060, 180), (4716, 5330, 180), (4716, 6330, 180), (2720, 6880, 270), (4010, 6866, 270))): k.prop("mi_north_booth", x, y, 0, a + (i % 3 - 1) * 1.5, 1., tint=TW[i % 3])
    k.prop("mi_north_carousel", 4690, 5820, 0, 12); k.lamp(4690, 5740, 190, 900, 420)
    for x, y in ((2990, 4488), (3830, 4488), (4716, 5195)): k.prop("painted_wooden_bench", x, y, 0, 90 if y < 4500 else 180)
    for x, y, a in ((2660, 4474, 8), (4720, 6450, 96), (2590, 6890, 4)): k.prop("wooden_crate_02", x, y, 0, a); k.prop("wooden_crate_01", x + 4, y - 2, 18.2, a + 24)
    for x, y in ((3500, 4738), (x0 + 30, 5330), (x1 - 30, 5420), (x0 + 30, 6060)): k.lamp(x, y, 262 if y != 4738 else 200, 700, 500)
# ---------------------------------------------------------------- CIRCUS: a great striped tent over the free square, held by four masts outside of it: no pole stands in the middle
TX, TY = -3700, 5650
def circus(k):
    road = house.places(k.gray)["ROAD"][0].buffer(60); sq = rect(TX - 700, TY - 700, TX + 700, TY + 700).buffer(245, 12).difference(road); n = 32; EDGE, TOP, R0 = 410, 1000, 96
    def rho(a, s=sq): return max(math.dist(p, (TX, TY)) for p in s.exterior.intersection(LineString([(TX, TY), (TX + 3000 * math.cos(a), TY + 3000 * math.sin(a))]).buffer(.5)).envelope.exterior.coords)
    A = [2 * math.pi * i / n + math.pi / n * 0 for i in range(n)]; E = [(TX + rho(a) * math.cos(a), TY + rho(a) * math.sin(a)) for a in A]; m = 9
    def P(i, t): a = A[i % n]; x, y = E[i % n]; u = 1 - t; return (x * u + (TX + R0 * math.cos(a)) * t, y * u + (TY + R0 * math.sin(a)) * t, EDGE + (TOP - EDGE) * (.34 * t + .66 * t ** 3.0))
    with one(k, False):
        for i in range(n):        # one gore = one closed piece of cloth, 2 thick
            mat = "north_cloth_coral" if i % 2 else "north_cloth"; T = [j / m for j in range(m + 1)]; up = [[P(i, t), P(i + 1, t)] for t in T]; lo = [[(x, y, z - 2) for x, y, z in r] for r in up]; F = []; c = ((A[i] + math.pi / n), 0); rad = (-math.cos(c[0]), -math.sin(c[0]), 0); tan = (-math.sin(c[0]), math.cos(c[0]), 0)
            def face(w, want): q = unit(cross(tuple(b - a for a, b in zip(w[0], w[1])), tuple(b - a for a, b in zip(w[0], w[2])))); q = q if dot(q, want) > 0 else tuple(-v for v in q); F.append((q, w, 0, k.uv(q, mat, w[0])))
            for j in range(m): a, b, c_, d = up[j][0], up[j][1], up[j + 1][1], up[j + 1][0]; face([a, b, c_, d], (0, 0, 1)); a, b, c_, d = lo[j][0], lo[j][1], lo[j + 1][1], lo[j + 1][0]; face([a, b, c_, d], (0, 0, -1)); [face([up[j][e], up[j + 1][e], lo[j + 1][e], lo[j][e]], tuple(v * (1 if e else -1) for v in tan)) for e in (0, 1)]
            face([up[0][0], up[0][1], lo[0][1], lo[0][0]], tuple(-v for v in rad)); face([up[-1][0], up[-1][1], lo[-1][1], lo[-1][0]], rad); k.mesh(F, [mat], False, .9)
            a, b = E[(i + 1) % n], E[i]; L = math.dist(a, b); f = (*a, (b[0] - a[0]) / L, (b[1] - a[1]) / L); f = f if (-f[3] * (a[0] - TX) + f[2] * (a[1] - TY)) > 0 else (*b, -f[2], -f[3]); q = max(1, round(L / 62))        # the edge that hangs down, with scallops
            for j in range(q): s0, s1 = L * j / q, L * (j + 1) / q; k.plate(f, [(s0 + .2, EDGE - .5), (s0 + .2, EDGE - 42), *[((s0 + s1) / 2 - (s1 - s0 - .4) / 2 * math.cos(math.pi * g / 8), EDGE - 42 - 20 * math.sin(math.pi * g / 8)) for g in range(1, 8)], (s1 - .2, EDGE - 42), (s1 - .2, EDGE - .5)], -1, .6, "coral" if (i + j) % 2 else "white")
            k.box_on(f, 0, L, -1.5, 2.2, EDGE - 46, EDGE - 41, "gilded")
        k.tube([P(i, 0) for i in range(n)], 4, "iron_sea", 6, closed=True); k.sweep([P(i, 1) for i in range(n)], [(-6, -8), (4, -8), (4, 8), (-6, 8)], "iron_sea", closed=True)
        # the lantern in the middle: open below, so that daylight falls into the ring
        for i in range(0, n, 4): x, y, z = P(i, 1); k.cyl(x, y, z, z + 76, 4, "iron_white", 6)
        k.lathe(TX, TY, TOP + 74, [(128, 0), (128, 5), (84, 26), (40, 62), (8, 92), (5, 94), (5, 180), (11, 190), (0, 204)], "iron_coral", 16); k.plate((TX, TY, 1, 0), [(4, TOP + 196), (4, TOP + 246), (96, TOP + 221)], -.6, .6, "ochre")
        for i in range(0, n, 2):        # poles below every second seam, each with its rope and peg
            x, y = E[i]; a = A[i]; h = EDGE + 2; k.lathe(x, y, 0, [(10, 0), (10, 6), (6, 10), (6, 64), (7.5, 67), (6, 70), (5, h - 6), (8, h - 4), (8, h), (3, h + 4), (3, h + 20), (6, h + 26), (0, h + 34)], "iron_white", 8)
            g = next((g for g in (190, 150, 110, 80) if not road.buffer(-48).contains(Point(x + g * math.cos(a), y + g * math.sin(a)))), 60); q = (x + g * math.cos(a), y + g * math.sin(a)); k.tube([(x, y, h + 8), (*q, 6)], 1.1, "linen", 5); k.tube([(q[0] + 3 * math.cos(a), q[1] + 3 * math.sin(a), 13), (q[0] - 2 * math.cos(a), q[1] - 2 * math.sin(a), -4)], 1.8, "walnut", 6)
            if i % 8 != 4 or True:        # curtains, tied to the poles in the middle
                u = (-math.sin(a), math.cos(a)); ix, iy = x - 13 * math.cos(a), y - 13 * math.sin(a); k.lathe(ix, iy, 8, [(15, 0), (17, 30), (12, 110), (6, 148), (6, 156), (13, 196), (22, 290), (28, EDGE - 14)], "velvet_coral" if i % 4 else "velvet_sea", 10, squash=1.35, yaw=math.degrees(a) ); k.lathe(ix, iy, 154, [(7.5, 0), (8.5, 3), (8.5, 7), (7.5, 10)], "gilded", 10, squash=1.35, yaw=math.degrees(a))
        # four lattice masts, a cable from each to the lantern, two to the ground
        for a in (45, 135, 225, 315):
            b = math.radians(a); r = rho(b) + 46; x, y = TX + r * math.cos(b), TY + r * math.sin(b); H = 1230; C = [(x + s * 15, y + t * 15) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; [k.tube([(*c, 8), (*c, H)], 2.6, "iron_sea", 6) for c in C]; zz = [20 + 60 * j for j in range(21)]
            for e in range(4): k.tube([(*(C[e] if j % 2 else C[(e + 1) % 4]), z) for j, z in enumerate(zz)], 1.5, "iron_sea", 5)
            k.box((x - 26, y - 26, 0), (x + 26, y + 26, 9), "blocks", 1); k.box((x - 17.5, y - 17.5, EDGE + 2), (x + 17.5, y + 17.5, EDGE + 14), "iron_sea", 1); k.box((x - 19, y - 19, H - 2), (x + 19, y + 19, H + 6), "iron_sea", 1); flag(k, x, y, H + 5, 90, "coral", 20, 2.5); i = round(a / 360 * n); e = P(i, 1); k.tube([(x, y, H), (e[0], e[1], TOP + 6)], 2, "iron", 6); e = E[i]; k.tube([(x, y, EDGE + 8), (e[0], e[1], EDGE)], 2, "iron", 6)
            k.box((x - 18, y - 18, 0), (x + 18, y + 18, 130), "materials/tools/toolsplayerclip", solid=True)
        # the ring: sand, a flat red border with white stars. Nothing higher than a carpet, the place stays free
        c = Point(TX, TY); k.floor(c.buffer(520, 12), 0, "sand", up=1.5); k.floor(c.buffer(556, 12).difference(c.buffer(520.5, 12)), 0, "coral", up=1.7)
        for i in range(24): a = 2 * math.pi * i / 24; k.floor(Polygon([(TX + 538 * math.cos(a) + (13 if j % 2 == 0 else 5.4) * math.cos(a + math.pi * j / 5), TY + 538 * math.sin(a) + (13 if j % 2 == 0 else 5.4) * math.sin(a + math.pi * j / 5)) for j in range(10)]), 0, "white", up=2.1)
        string(k, [(E[i][0] - 7 * math.cos(A[i]), E[i][1] - 7 * math.sin(A[i]), EDGE - 24) for i in (*range(0, n, 2), 0)], 40, 60)
    board(k, TX, 4700, "CIRCUS TENT", "wine")
    for i in range(0, n, 2): k.cyl(E[i][0] - 8 * math.cos(A[i]), E[i][1] - 8 * math.sin(A[i]), 0, 130, 18, "materials/tools/toolsplayerclip", 8, solid=True)
    k.lamp(TX, TY, TOP - 40, 9000, 1500) if False else None
    for i in (2, 10, 18, 26): a = A[i]; x, y = E[i]; q = Point(x, y).distance(c); k.lamp(x - 40 * math.cos(a), y - 40 * math.sin(a), EDGE - 62, 2600, 900)
    for x, y, a, t in ((-3960, 4376, 0, "255 255 255"), (-3430, 4376, 0, "210 236 226"), (-2472, 6250, 90, "255 240 214")): k.prop("mi_north_wagon", x, y, 0, a, tint=t)
    H = "models/props/de_inferno/hay_bails"; [k.prop(H, x, y, 1, a, solid=True) for x, y, a in ((-3690, 4362, 90), (-3640, 4364, 94), (-2462, 6060, 0))]; k.prop(H, -3668, 4363, 19.6, 86, solid=True); k.prop("wine_barrel_01", -3590, 4362, 0, 20); k.prop("treasure_chest", -3200, 4366, 0, 78); k.prop("wooden_bucket_01", -3555, 4350, 0, 0)
# ---------------------------------------------------------------- BROKEN BRIDGE: the rain took it on the 29th. The one thing: two stone stumps that look at each other over the fall
def bridge(k):
    x0, y0, x1, y1 = 3700, 760, 5340, 2060; B0, B1 = 1290, 1530; R = random.Random(4)
    k.rock([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], -700, -58, "rock", 84, 92, 7, closed=True)
    with one(k, False):
        for a, b in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):        # cut stones along the edge, a lip on top
            L = math.dist(a, b); u = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); f = (*a, *u); k.box_on(f, 0, L, 0, 5, -72, -7, "ashlar"); k.box_on(f, 5, L - 5, 0, 10, -7, -.6, "blocks")
        for s, X in ((1, x0), (-1, x1)):        # s = where the bridge goes to
            Q = lambda d, z: (X + s * d, z); f = N_(B0) if s else None; pier = [(0, -690), (62, -690), (62, -452), (74, -446), (74, -430), (62, -424), (66, -300), (76, -190), (96, -100), (124, -58), (160, -40), (172, -33), (0, -33)]
            k.plate(N_(B0 + 10), [Q(d - 2 if d == 0 else d, z) for d, z in pier], -(B1 - B0 - 20), 0, "ashlar") if False else k.plate((0, B0 + 10, 1, 0), [Q(-2 if d == 0 else d, z) for d, z in pier], 0, B1 - B0 - 20, "ashlar")
            k.box((X - s * 2, B0 + 6, -34), (X + s * 158, B1 - 6, -.2), "cobble", solid=True)        # the deck: whoever gets over the barrier stands on stone, not in the air
            for y in (B0 + 4, B1 - 10):        # the ring of the arch on both faces: wedge stones
                V = [(66, -300), (69, -262), (74, -210), (83, -150), (96, -100), (112, -74), (130, -54)]; [k.plate((0, y, 1, 0), [Q(*a), Q(*b), Q(b[0] - 19, b[1] + 10), Q(a[0] - 19, a[1] + 10)], 0, 6.2, "blocks" if i % 2 else "terrace") for i, (a, b) in enumerate(zip(V, V[1:]))]
            # broken end: stones of different length, bent rails of iron that reach into the air but start in the stone
            for i in range(8): y = B0 + 12 + (B1 - B0 - 24) * i / 8; d = R.uniform(4, 34); k.box((X + s * 150, y + .6, -30 + R.uniform(-3, 0)), (X + s * (172 + d), y + 25, -1.4), "blocks", 1.5)
            for y in (B0 + 50, B1 - 50): k.tube([(X + s * 154, y, -14), (X + s * 200, y, -14), (X + s * 236, y + 3, -24), (X + s * 254, y + 4, -44)], 3, "rust", 6)
            for y in (B0 + 11, B1 - 11): k.rail([(X + s * 8, y, .2), (X + s * 128, y, .2)], "white", 36, "stone", base="white")
            for y in (B0 - 3, B1 + 3):        # four pillars with lanterns, they stand on the bank
                k.box((X - s * 34 - 22, y - 22, 0), (X - s * 34 + 22, y + 22, 16), "blocks", 1.5); k.box((X - s * 34 - 18, y - 18, 15.5), (X - s * 34 + 18, y + 18, 104), "white", 1); k.box((X - s * 34 - 24, y - 24, 103.5), (X - s * 34 + 24, y + 24, 112), "white", 2); lantern(k, X - s * 34, y, 111.6)
            # the barrier of the police: trestles, striped planks, a lamp, a sign
            bx = X - s * 30
            for y in (B0 + 44, (B0 + B1) / 2, B1 - 44): [k.tube([(bx + e * 15, y, 0), (bx, y, 46)], 2.4, "planks_old", 6) for e in (-1, 1)]
            for z in (24, 42): [k.box((bx + s * 2, B0 + 20 + (B1 - B0 - 40) * i / 10, z), (bx + s * 6, B0 + 20 + (B1 - B0 - 40) * (i + 1) / 10, z + 9), "coral" if i % 2 else "white") for i in range(10)]
            m = (B0 + B1) / 2; f = W_(bx - 2.5) if s > 0 else E_(bx + 2.5); k.box((bx - 2.5, m - 62, 50), (bx + 2.5, m + 62, 98), "ivory", .5); k.plate(f, rect(*sorted((f[3] * m - 62, f[3] * m + 62)), 0, 0) if False else rect(f[3] * m - 62, 50, f[3] * m + 62, 98).difference(rect(f[3] * m - 58, 54, f[3] * m + 58, 94)), -.3, .8, "coral"); [k.tube([(bx, m + e * 40, 40), (bx, m + e * 40, 52)], 2.4, "planks_old", 6) for e in (-1, 1)]
            k.box((bx - 11, B0 + 22, 0), (bx + 11, B1 - 22, 52), "materials/tools/toolsplayerclip", solid=True); [k.box((X - s * 34 - 20, y - 20, 0), (X - s * 34 + 20, y + 20, 112), "materials/tools/toolsplayerclip", solid=True) for y in (B0 - 3, B1 + 3)]
        # water: out of a dark mouth in the north wall, down, and away to the lake under the south wall
        fx = 4560; g = Point(fx, y1 - 92).buffer(1); w = 130
        for dx, ww, dd in ((0, w, 0), (-44, 46, 9), (50, 40, 12)): C = [(y1 - 40, -128), (y1 - 92 - dd, -131), (y1 - 108 - dd, -150), (y1 - 116 - dd, -220), (y1 - 120 - dd, -420), (y1 - 124 - dd, -697)]; k.sweep([(fx + dx, y, z) for y, z in C], [(-ww / 2, -1.5), (ww / 2, -1.5), (ww / 2, 1.5), (-ww / 2, 1.5)], "north_fall", (0, -1, 0) if False else (0, -.7, .7), smooth=.9)
        m_ = arched(-fx, 190, -138, -58 + 22); k.plate(S_(y1 - 88), m_.buffer(0), -60, .5, "black"); V = [(-fx + 104 * math.cos(math.pi * i / 9), -131 + 104 * math.sin(math.pi * i / 9)) for i in range(10)]; c = (-fx, -131); [k.plate(S_(y1 - 86), [(c[0] + (q[0] - c[0]) * .9, c[1] + (q[1] - c[1]) * .9), (c[0] + (p[0] - c[0]) * .9, c[1] + (p[1] - c[1]) * .9), (c[0] + (p[0] - c[0]) * 1.22, c[1] + (p[1] - c[1]) * 1.22), (c[0] + (q[0] - c[0]) * 1.22, c[1] + (q[1] - c[1]) * 1.22)], -70, 6, "blocks" if i % 2 else "ashlar") for i, (p, q) in enumerate(zip(V, V[1:]))]
        river = LineString([(4560, 1985), (4540, 1800), (4420, 1560), (4470, 1260), (4640, 1020), (4660, 800)]).buffer(150, 6).intersection(rect(x0 + 40, y0 + 30, x1 - 40, y1 - 30)); k.floor(river.buffer(46), -700, "pebbles", up=1.2) if False else None; k.slab(river, -699.5, -696, "water")
    for x, y, a, s in ((4330, 1985, 10, 1.5), (4770, 1975, 130, 1.8), (4880, 880, 40, 1.9), (4450, 850, 200, 1.5), (3830, 1700, 80, 1.3), (5225, 1120, 20, 1.6)): k.prop("boulder_01", x, y, -712, a, s, solid=False)
    for x, face in ((x0 - 32.5 - 0, 180), (x1 + 32.5, 0)): k.text("PERIGO", x + (-1 if face else 1), 1410, 82, face, 27, "168 48 34 255"); k.text("BRIDGE OUT", x + (-1 if face else 1), 1410, 63, face, 21, "40 30 24 255")
    for x in (x0 - 34, x1 + 34): [k.lamp(x, y, 128, 260, 300) for y in (B0 - 3, B1 + 3)] if x < 4000 else None
def lantern(k, x, y, z):
    """a small lantern on a pillar: foot, glass that shines, four bars, hat"""
    k.lathe(x, y, z, [(10, 0), (10, 2), (4, 5), (4, 9), (9, 12), (9, 13)], "iron_sea", 8); k.lathe(x, y, z + 12.8, [(7, 0), (9, 20)], "lit", 8); [k.tube([(x + 7.6 * c, y + 7.6 * s, z + 12), (x + 9.8 * c, y + 9.8 * s, z + 33)], .8, "iron_sea", 5) for c, s in ((1, 0), (0, 1), (-1, 0), (0, -1))]; k.lathe(x, y, z + 32.6, [(12, 0), (12, 2), (6, 9), (2, 13), (3.4, 17), (0, 21)], "iron_sea", 8)
# ---------------------------------------------------------------- GRAND PRIX ROAD: kerbs in the bends, white lines, a banner over the start
def road(k):
    import plans; C = plans.ring(k.gray.RACE, 12); C = C + C[:1]; ring = LineString(C); L = ring.length; at = lambda d: ring.interpolate(d % L); n = round(L / 74)
    def off(d, o): a, b = at(d - 6), at(d + 6); l = math.dist((a.x, a.y), (b.x, b.y)); p = at(d); return (p.x - (b.y - a.y) / l * o, p.y + (b.x - a.x) / l * o)
    turn = []
    for i in range(n): d = L * (i + .5) / n; a, b, c = at(d - 170), at(d), at(d + 170); t = math.degrees(abs((math.atan2(c.y - b.y, c.x - b.x) - math.atan2(b.y - a.y, b.x - a.x) + math.pi) % (2 * math.pi) - math.pi)); turn.append(t)
    bend = [max(turn[(i + j) % n] for j in (-1, 0, 1)) > 5.5 for i in range(n)]
    with one(k, False):
        for i in range(n):
            a, b = L * i / n, L * (i + 1) / n
            for s in (-1, 1):
                if bend[i]: k.slab(Polygon([off(a, s * 158), off(b, s * 158), off(b, s * 179), off(a, s * 179)]), .6, 3, "coral" if i % 2 else "white")
                else: k.slab(Polygon([off(a, s * 168), off(b, s * 168), off(b, s * 176), off(a, s * 176)]), .6, 1.6, "white")
            if i % 3 == 0 and not any(abs(off(a, 0)[0] - 150) < 130 and off(a, 0)[1] < 2600 for _ in (0,)): k.slab(Polygon([off(a, -3.5), off(b, -3.5), off(b, 3.5), off(a, 3.5)]), .6, 1.6, "white")
        for i in range(0, n, 3):        # white stones at the outside of the bends
            if bend[i]: o = -212 if Polygon(C).exterior.is_ccw else 212; x, y = off(L * i / n, o); (k.lathe(x, y, 0, [(8, 0), (9, 4), (8, 12), (4, 16), (0, 17)], "white", 8) if y > 2300 or True else None)
        # the start: a chequered line, a beam of iron over the road with the banner
        x, a, b = 150, 2236, 2642; k.floor((x - 32, 2256, x + 32, 2606), 0, "checker_black", up=1.9)
        for y in (a, b): k.box((x - 9, y - 9, 0), (x + 9, y + 9, 14), "blocks", 1); k.cyl(x, y, 13, 352, 6, "iron_white", 10); k.ball(x, y, 357, 10, "gilded", 10, 6); [k.cyl(x, y, z, z + 26, 6.4, "iron_coral", 10) for z in (60, 130, 200)]
        for z in (262, 342): k.tube([(x, a, z), (x, b, z)], 4, "iron_white", 8)
        k.tube([(x, a + (b - a) * i / 14, 262 if i % 2 else 342) for i in range(15)], 2, "iron_white", 6); k.box((x - 3.5, a + 30, 268), (x + 3.5, b - 30, 336), "coral"); [k.box_on(f, c - 170, c + 170, 3, 4.5, z, z + 4, "white") for f, c in ((E_(x), -2439), (W_(x), 2439)) for z in (274, 326)]
    for f, c, face in ((E_(150), -2439, 0), (W_(150), 2439, 180)): label(k, "GRAND PRIX", f, c, 4.3, 302, face, 58)
    with one(k, False):        # boards with arrows at the outside of the sharpest bends
        o = -236 if Polygon(C).exterior.is_ccw else 236; last = -99
        for i in range(n):
            if turn[i] < 16 or i - last < 5: continue
            last = i; d = L * (i + .5) / n; x, y = off(d, o); u = off(d + 20, o); l = math.dist((x, y), u); t = ((u[0] - x) / l, (u[1] - y) / l); f = (x, y, *t) if o < 0 else (x, y, -t[0], -t[1])
            if k.gray.WORLD.buffer(-60).contains(Point(x, y)): [k.box_on(f, s - 3, s + 3, -7, -1, 0, 84, "iron_white") for s in (-44, 44)]; k.box_on(f, -64, 64, -1.2, 2, 34, 82, "white"); [k.plate(f, [(e, 40), (e + 14, 40), (e + 30, 58), (e + 14, 76), (e, 76), (e + 16, 58)], 1.8, 3, "coral") for e in (-52, -14, 24)]
# ---------------------------------------------------------------- the hedge with its two gates, the paving between the halls
GX = ((-600, -400), (900, 1100))
def hedge(k):
    spans = ((-5900, -655), (-345, 845), (1155, 5600))
    for n, (a, b) in enumerate(spans):
        N = max(1, round((b - a) / 1060))
        for i in range(N): p, q = a + (b - a) * i / N, a + (b - a) * (i + 1) / N; k.rock([(p, 2195), (p, 2225), (q, 2225), (q, 2195)], -6, 264, "hedge", 9, 45, 3 * n + i, closed=True, out=1)
    with one(k):
        for a, b in spans:
            k.slab((a, 2194, b, 2226), 259.5, 270, "hedge"); N = max(1, round((b - a) / 530))
            for i in range(N + 1):
                x = min(max(a + (b - a) * i / N, a + 30), b - 30)
                if i in (0, N) and a > -5900 and b < 5600 or (i == N and b == -655) or (i == 0 and a == 1155): continue
                k.box((x - 32, 2180, 0), (x + 32, 2240, 34), "blocks", 1.5); k.box((x - 26, 2182, 33.5), (x + 26, 2238, 286), "ivory", 1); [k.plate(f, rect(c - 17, 60, c + 17, 262).difference(rect(c - 13, 64, c + 13, 258)), -.4, 1.6, "white") for f, c in ((S_(2182), -x), (N_(2238), x))]; k.box((x - 34, 2176, 285.5), (x + 34, 2244, 296), "white", 2)
                if i % 2: urn(k, x, 2210, 296, s=1.35)
                else: k.lathe(x, 2210, 295.8, [(9, 0), (9, 4), (5, 7), (15, 14), (20, 24), (20, 31), (15, 41), (6, 48), (0, 49)], "ivory", 12)
        for a, b in GX:        # the gates: one thick portal through the hedge, seen the same from both sides
            m = (a + b) / 2; o = rect(-99.5, -1, 99.5, 127.5); p = unary_union([rect(-158, 0, 158, 268), Polygon([(-112, 267), (112, 267), *arc(0, 150, 162, 46.3, 133.7, 16)])]).difference(o); full(k, (m, 2182, 1, 0), p, 0, 56, "ivory")
            for f in ((m, 2182, -1, 0), (m, 2238, 1, 0)):
                for s in (-1, 1): k.box_on(f, s * 132 - 24, s * 132 + 24, 0, 5, 0, 36, "blocks"); k.box_on(f, s * 132 - 17, s * 132 + 17, 0, 4, 35.5, 212, "white"); k.box_on(f, s * 132 - 22, s * 132 + 22, 0, 7, 211.5, 222, "white")
                frame(k, f, rect(-99.5, 0, 99.5, 127.5), 9, "white", 1.4); k.box_on(f, -166, 166, 0, 9, 222, 232, "white"); k.box_on(f, -162, 162, 0, 6, 231.5, 240, "white"); k.box_on(f, -96, 96, 0, 3, 158, 208, "sea"); k.plate(f, rect(-100, 154, 100, 212).difference(rect(-94, 160, 94, 206)), 0, 5, "gilded"); T = arc(0, 150, 162, 46.3, 133.7, 16); k.sweep([k.on(f, s, 0, z) for s, z in T], [(2, -3), (-8, -3), (-8, 2), (-10, 4), (-10, 8), (2, 8)][::-1], "white", (-f[3], f[2], 0)); k.plate(f, Polygon(circ(0, 276, 19)), 0, 4, "seamid")
            k.box((m - 166, 2176, 232), (m + 166, 2244, 240), "white") if False else None; [urn(k, m + s * 138, 2210, 268, s=1.2) for s in (-1, 1)]
    for a, b in GX:
        m = (a + b) / 2
        for y, face in ((2182 - 3.6, 270), (2238 + 3.6, 90)): k.text("NORTH GROUNDS", m, y, 183, face, 30, "246 226 180 255")
    for y, a, xs in ((2236, 90, (-800, -690, -250, 730, 1290, 2450, 3330, -1900, -3100)), (2184, 270, (-760, -240, 760, 1260, -1400, -2650))):
        for i, x in enumerate(xs): k.prop("models/anubis/foliage/ivy02a_flowers0" + str(1 + i % 2), x, y, 262 - 7 * (i % 3), a, 1.25 + .15 * (i % 2), solid=False)
def paved(k):
    """where the halls stand on cobbles. horizon.py leaves its gravel out here"""
    halls = unary_union([rect(SX0, SY0, SX1, SY1), rect(CX0, CY0, CX1, CY1), rect(KX0, KY0, KX1, KY1)]); R = house.places(k.gray)["ROAD"][0].buffer(1); way = unary_union([rect(SX0, 2600, CX1, SY0 + 2), rect(SX1, 2600, CX0, KY0), rect(KX0 - 60, SY1, CX1, KY0), rect(KX1, CY1, 2299.5, KY1), rect(KX1, CY1, CX1, 4749.5), rect(KX0 - 60, KY0, KX0, KY1)]).difference(halls.buffer(.2)).difference(R); F = house.places(k.gray)["FAIR"][0]; way = way.difference(F); return way
def paving(k):
    way = paved(k); rim = way.difference(way.buffer(-26, join_style=2))
    own = lambda p: [affinity.translate(t, -37, -37) for t in house.tiles(affinity.translate(p, 37, 37))]        # other seams than the lawn has
    with one(k):
        for t in own(way.difference(rim)): k.floor(t, 0, "cobble", up=1.5)
        for t in own(rim): k.floor(t, 0, "flags", up=1.5)
        for x, y in ((-200, 4560),): [k.floor(Point(x, y).buffer(r0, 10).difference(Point(x, y).buffer(r1, 10)), 0, m, up=2) for r0, r1, m in ((120, 108, "terracotta"), (70, 1, "calcada"))]
        k.floor((3534, 1110, 3699, 1710), 0, "cobble", up=1.5); k.floor((5341, 1110, 5500, 1710), 0, "cobble", up=1.5)
        for a, b in GX: k.floor(rect(a, 2194.2, b, 2300).difference(house.places(k.gray)["ROAD"][0].buffer(.1)), 0, "flags", up=1.75)        # under the gate and up to the road
    L = (((-384 + 26, 3000), 0), ((-384 + 26, 4000), 0), ((-42, 3000), 180), ((-42, 4000), 180), ((-2000, 4342), 90), ((-900, 4342), 90), ((500, 4442), 90), ((1700, 4442), 90))
    for (x, y), a in L: k.prop("street_lamp_01", x, y, 0, a + 90); k.lamp(x + 24 * math.cos(math.radians(a)), y + 24 * math.sin(math.radians(a)), 132, 700, 520)
    for x, y, a in ((-384 + 22, 2900, 0), (-38, 2860, 180), (-384 + 22, 4120, 0), (-38, 3760, 180), (-2240, 4338, 90), (-700, 4338, 90), (1450, 4438, 90)): k.prop("painted_wooden_bench", x, y, 0, a)
def plan(k):
    k.hide_text("FAIRGROUND", "CIRCUS TENT", "WATER TOWERS", "RAILWAY STATION", "SHOOTING CLUB", "CARNIVAL HALL", "SNAKE HOUSE")
    for x in (-2300, -1700): k.hide(x - 232, 1480, x + 232, 1950, 0, 1301)
    for x, y in ((3500, 4750), (-3700, 4700), (-2000, 1290)): k.hide(x - 262, y - 12, x + 262, y + 12, 0, 301)
def build(k):
    only = os.environ.get("NORTH_ONLY", "").split(); [f(k) for f in (station, club, carnival, snake, towers, fair, wheel, circus, bridge, road, hedge, paving) if not only or f.__name__ in only]        # NORTH_ONLY="fair wheel": a fast look at a part
    board(k, -2000, 1290, "WATER TOWERS", "sea"); label(k, "RAILWAY STATION", S_(SY0), 2170, 9.6, 468, 270, 52, "44 88 84 255")
