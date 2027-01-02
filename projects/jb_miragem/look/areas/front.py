"""front: the face of the hotel. Every outside wall and roof, and the arrival court.
Story: the last taxis left in the night, the lamps of the sign still burn, nobody switched off the fountain. THE ONE THING: the entrance under its curved gable with the stopped clock, seen from the gate of the court.
Ivory and white, sea green iron, clay roofs, brass; accent coral (awnings, carpet, flowers)."""
import math
import shapely, shapely.affinity
from shapely.geometry import LineString, MultiPoint, Point, Polygon, box as rect
from shapely.ops import unary_union as U
import house
from kit import CASING_, BELT, arc, polys, unit, cross
from meshgen import normal
from stone import pieces
BOX = ((-2990, -1790, -235), (3810, 2240, 1420))
VIEWS = {"trunks": (-40, 1230, 64, 12, 222), "east": (700, 1300, 64, -8, 290), "gate": (960, 2190, 64, -7, 237), "gate_west": (-480, 2190, 64, -8, 300), "door": (40, 1560, 64, -12, 270), "cinema": (760, 1300, 64, -10, 15), "wing": (-1500, 1900, 64, -5, 255), "terrace": (-300, -1250, 0, -14, 70), "lake": (900, -3400, 60, -6, 100), "air": (-700, 2900, 1700, 36, 292)}
PLAIN = dict(dado=None, rail=None, eaves=None, skirt=None, casing=None, cornice=None, sash=None)        # the kit draws its base over doors and windows of houses, so this file does all of it
HOUSES = ("MAIN HOUSE", "BELVEDERE", "GUEST WING", "BATHS", "PALM COURT HOUSE", "POST HOUSE", "LINK HOUSE", "OLD WING", "SALON", "STAGE HOUSE", "CINEMA HOUSE")
STYLES = {**{n: PLAIN for n in HOUSES}, "COURT": dict(floor=None)}
TAKES = {"fronts", "roofs"}
W_ = "white"
MATERIALS = dict(front_ivory=dict(src="painted_plaster_wall", color="#e6cf9f", units=150, px=1024, rough=(1, 0), contrast=.8))        # a warmer ivory than the mouldings, or white on white disappears in the sun
FINE = ["people run through front_ivory", "people run through ashlar",        # skin and base of whole houses, one mesh goes around the house: the gray wall is 0 to 3 behind it
    "people run through iron_sea", "people run through marble_sea",        # bars, sills and frames of windows and doors, at most 14 out of a wall that stops people
    "people run through white", "through front_front_awning",        # balustrades on roofs and on the canopy, awnings 296 above the ground. The columns have clips
    '"OLD BATHS"', '"LIFT"', '"RECEPTION"', '"CABINS"', '"BIG BELL"',        # gray letters inside the houses, they belong to baths, lobby and rooms
    "iron_sea and white, ", "white and iron_sea, "]        # round window heads: looked at the numbers, the two faces are 2.7 apart. The check measures from the middle of the map, so nearly parallel faces seem to meet
# ================================================================ tools
def skin(k, w, parts, d, mat, less):
    """one plate over all these rectangles of a wall. Its edges end a bit before doors and corners (less), or they flicker with the sides of the openings"""
    p = U([rect(a - .02, lo - .02, b + .02, hi + .02) for a, b, lo, hi in parts if b - a > 1]).buffer(-.02 - less, join_style=2); (k.plate(w["f"], p, 0, d, mat, wall=True) if not p.is_empty else None)
def paint(k, W, z, top):
    """the warm color of the walls, as a thin skin (the kit paints all houses the same)"""
    one(k, lambda: [skin(k, w, house.solid_parts(w, z, top - 1), .3, "front_ivory", .4) for w in W])
def ids(faces): return [[(round((p[0] + .0044) * 100), round((p[1] + .0044) * 100), round((p[2] + .0044) * 100)) for p in f[1]] for f in faces]
def closed(L):
    """the same test as in meshgen: every edge has two faces, no corner where two bodies only touch"""
    half = {}; L = [[a for a, b in zip(l, l[-1:] + l[:-1]) if a != b] for l in L]
    for l in L:
        for a, b in zip(l, l[1:] + l[:1]): half[a, b] = half.get((a, b), 0) + 1
    return all(v == 1 and half.get((b, a)) == 1 for (a, b), v in half.items())
def one(k, make):
    """everything make() builds becomes as few meshes as possible (round and flat things apart). Parts that share a corner go into different ones, the map can not hold them in one"""
    got = []; old = k.__dict__.get("mesh"); real = k.mesh
    def catch(faces, materials, solid=False, smooth=None, weld=.01):
        if k.far([p for f in faces for p in f[1]]): return
        faces = [(f[0] if sum(a * b for a, b in zip(normal(f[1]), f[0])) >= 0 else f[0], f[1] if sum(a * b for a, b in zip(normal(f[1]), f[0])) >= 0 else f[1][::-1], *f[2:]) for f in faces]; I = ids(faces)
        if not closed(I): raise ValueError("mesh is not closed")
        got.append((faces, materials, smooth, {p for l in I for p in l}))
    k.mesh = catch
    try: make()
    finally: k.__dict__.pop("mesh"); (k.__dict__.__setitem__("mesh", old) if old else None)
    for s in {q[2] for q in got}:
        bins = []
        for faces, ms, sm, V in got:
            if sm != s: continue
            wide = {(x + a, y + b, z + c) for x, y, z in V for a in (-1, 0, 1) for b in (-1, 0, 1) for c in (-1, 0, 1)}; q = next((q for q in bins if q[2].isdisjoint(wide) and len(q[0]) < 5000), None)
            if q is None: q = [[], [], set()]; bins.append(q)
            [q[1].append(m) for m in ms if m not in q[1]]; q[0] += [(f[0], f[1], q[1].index(ms[f[2]]), *f[3:]) for f in faces]; q[2] |= V
        for F, M, _ in bins:
            try: real(F, M, False, s)
            except ValueError as e: print("PROBLEM front: a mesh is broken:", e, [round(v) for v in F[0][1][0]])
def elevation(k, name):
    """the outside walls with everything that opens or hides them"""
    F = house.facades(k.gray); p, z, top = F[name]; z = 704 if name == "BELVEDERE" else z; W = house.elevation(k.gray, p, z, top, "me", True, [(o, a, b + (30 if b >= top else 0), "covered") for m, (o, a, b) in F.items() if m != name])
    for w in W:
        f = w["f"]
        if min(abs(f[2]), abs(f[3])) > .1: w["f"] = (f[0] - f[3] * .8, f[1] + f[2] * .8, *f[2:])        # slanting walls are not exact: a bit in front of them
        if name == "MAIN HOUSE" and f[2] > .99 and w["length"] > 1500: w["holes"] = [*w["holes"], (0, 16.1, 0, 176, "covered")]        # the luggage room has a thicker wall and stands in front of both houses
        if name == "GUEST WING" and f[3] < -.99: w["holes"] = [*w["holes"], (0, 220.2, 0, 176, "covered")]
    paint(k, W, z, top); return W, z, top
def real(w):
    """doors and windows of a wall, every one once: [(a, b, low, high, glass?)]"""
    H = {}
    for a, b, lo, hi, kind in w["holes"]:
        if kind in ("open", "pane") and b - a > 20 and not any(o[4] == "covered" and o[0] < b - 2 and o[1] > a + 2 and o[3] > lo + 2 for o in w["holes"]): H[round(a), round(b), round(lo), round(hi)] = (a, b, lo, hi, kind == "pane")
    return sorted(H.values())
S = lambda f, x, y: (x - f[0]) * f[2] + (y - f[1]) * f[3]        # place along a wall
yaw = lambda f: math.degrees(math.atan2(f[2], -f[3]))        # where it looks to
def put(k, name, f, s, z, size=1., d=0, **q): return k.prop("mi_front_" + name, *k.on(f, s, d, z), yaw(f), size, **q)
def head(a, b, spring, n=20): m, r = (a + b) / 2, (b - a) / 2; return [(m + r * math.cos(math.pi * i / n), spring + r * math.sin(math.pi * i / n)) for i in range(n + 1)]
FRAMES = []
def cut(W, more=7):
    """the walls, with the frames of windows and doors as openings too: the stones of the base end under them"""
    out = []
    for w in W:
        f = w["f"]; H = [(S(f, x, y) - h - more, S(f, x, y) + h + more, lo, hi, "frame") for x, y, ux, uy, h, lo, hi in FRAMES if ux * f[2] + uy * f[3] > .99 and abs((x - f[0]) * f[3] - (y - f[1]) * f[2]) < 5]; out.append(dict(w, holes=[*w["holes"], *(h for h in H if h[0] < w["length"] and h[1] > 0)]))
    return out
def bigwindow(k, f, a, b, lo, hi, false=False, sill=True, mat="iron_sea", key=True):
    """a tall window with a round head, real (glass deep in the wall) or only a picture. Bars as the rooms have them, so both lie behind each other"""
    w = b - a; r = w / 2; spring = hi - r; m = (a + b) / 2; c = head(a, b, spring); shape = Polygon([(a, lo), (b, lo), *c]); n = (-f[3], f[2], 0); P = lambda s, z: k.on(f, s, 0, z); nx, nz = max(1, round(w / 44)), max(1, round((hi - lo) / 54)); L = []
    for i in range(1, nx): L.append(LineString([(a + w * i / nx, lo), (a + w * i / nx, spring)]).buffer(1.5 if 2 * i == nx else .9, cap_style=2))
    L += [LineString([(a, lo + (hi - lo) * i / nz), (b, lo + (hi - lo) * i / nz)]).buffer(.9, cap_style=2) for i in range(1, nz) if lo + (hi - lo) * i / nz < spring - 12] + [LineString([(a, spring), (b, spring)]).buffer(2, cap_style=2), LineString(head(m - r * .42, m + r * .42, spring)).buffer(1.1)]
    L += [LineString([(m + r * .42 * math.cos(t), spring + r * .42 * math.sin(t)), (m + r * math.cos(t), spring + r * math.sin(t))]).buffer(.9, cap_style=2) for t in (math.pi * i / 6 for i in range(1, 6))]; net = [shape.buffer(.25).difference(shape.buffer(-2.7)), *(q.intersection(shape.buffer(-1)) for q in L)]
    def make():
        if false: k.plate(f, shape.buffer(2), .1, .6, "pane_day", at=(b, hi), fit=(w, hi - lo), wall=True); [k.plate(f, q, .5, 2.4 - .1 * (i % 3), mat) for i, q in enumerate(net)]
        else: k.plate(f, Polygon([*c, (a, hi + .3), (b, hi + .3)]), -5.4, .55, W_); [k.plate(f, q, -5, -3 - .1 * (i % 3), mat) for i, q in enumerate(net)]
        k.sweep([P(b, lo), *[P(*q) for q in c], P(a, lo)], [(x, y * 1.5) for x, y in CASING_(9)], W_, n)
        for s in (-1, 1): q = m + s * (r + 5); k.box_on(f, q - 6.6, q + 6.6, 0, 7, spring - 7, spring + 1, W_); k.box_on(f, q - 5.4, q + 5.4, 0, 5.6, lo, lo + 14, W_)
        if key: k.plate(f, [(m - 5, hi - 2), (m + 5, hi - 2), (m + 8, hi + 16), (m - 8, hi + 16)], 0, 8.4, W_)
        if sill: k.box_on(f, a - 15, b + 15, 0, 9, lo - 5, lo + .6, W_); k.box_on(f, a - 11, b + 11, 0, 5.5, lo - 11, lo - 4.6, W_)
    one(k, make); FRAMES.append((*k.on(f, m, 0, 0)[:2], f[2], f[3], r, lo - 5, hi))
def doorway(k, f, a, b, hi, mat="marble_sea", w=9, z0=.1):
    """frame around a real door, with a flat roof on two consoles"""
    n = (-f[3], f[2], 0); P = lambda s, z: k.on(f, s, 0, z); k.sweep([P(b, z0), P(b, hi), P(a, hi), P(a, z0)], [(x, y * 1.4) for x, y in CASING_(w)], mat, n); one(k, lambda: (k.box_on(f, a - w - 4, b + w + 4, -1, 9, hi + w - .6, hi + w + 4, W_), k.box_on(f, a - w - 1, b + w + 1, -1, 6, hi + w + 3.6, hi + w + 8, W_))); FRAMES.append((*k.on(f, (a + b) / 2, 0, 0)[:2], f[2], f[3], (b - a) / 2 + w - 7.6, -1, hi + w))
def pilaster(k, f, s, z0, z1, w=34, capital=True, mat=W_, d=6):
    """flat column: foot, shaft with raised fillets, capital of palm leaves (a model), all on the wall"""
    q = w / 36; c = z1 - 40 * q if capital else z1 - 10; h = w / 2
    def make():
        k.box_on(f, s - h - 3.4, s + h + 3.4, 0, d + 4, z0, z0 + 30, mat); k.box_on(f, s - h - 2, s + h + 2, 0, d + 2.6, z0 + 29.8, z0 + 35, mat); k.box_on(f, s - h, s + h, 0, d, z0 + 34.6, c + .4, mat); g = (w - 6) / 7
        for i in range(4): a = s - h + 3 + 2 * i * g; k.box_on(f, a, a + g, d - .5, d + 1.5, z0 + 42, c - 9, mat)
        if capital: k.box_on(f, s - h - 1.2, s + h + 1.2, 0, d + 2.4, c - 5, c - 2, mat)
        else: k.box_on(f, s - h - 2, s + h + 2, 0, d + 2, c - .2, c + 4, mat); k.box_on(f, s - h - 4, s + h + 4, 0, d + 4.4, c + 3.8, z1, mat)
    one(k, make); (put(k, "capital", f, s, c, q) if capital else None)
ENT = lambda h, d=13: [(0, 0), (d - 2, 0), (d - 2, h * .2), (d, h * .22), (d, h * .42), (d + 1.6, h * .46), (d - 3, h * .5), (d - 3, h * .74), (d, h * .78), (d + 3, h * .86), (d + 8, h * .9), (d + 8, h), (0, h)]        # beam on pilasters: two steps, a flat band, a cornice
TOPPING = [(0, -24), (2.5, -23), (3.5, -16), (6, -14), (6, -9.4), (15, -6), (16, -3), (18, 0), (18, 3.6), (0, 3.6)]
def band(k, W, z, prof, mat=W_):
    """a moulding along every wall that is free at this height"""
    lo, hi = z + min(q[1] for q in prof), z + max(q[1] for q in prof); [k.sweep([(*p, z) for p in way], prof, mat, closed=c, wall=True) for way, c in house.runs(W, lo + .2, hi - .2)]
def teeth(k, W, z, mat=W_, step=17, d=(5, 11)):
    """small blocks under a cornice"""
    def make():
        for w in W:
            for a, b, lo, hi in house.solid_parts(w, z - 7, z):
                if hi - lo > 6 and b - a > 30: n = max(1, round((b - a) / step)); [k.box_on(w["f"], a + (b - a) * (i + .5) / n - 4, a + (b - a) * (i + .5) / n + 4, *d, z - 7, z, mat) for i in range(n)]
    one(k, make)
def foot(k, W, h=60, mat="ashlar", d=3, z=0, cap=True):
    """base of big stones. Call it after the windows"""
    W = cut(W)
    one(k, lambda: [skin(k, w, house.solid_parts(w, z, z + h), d, mat, .2) for w in W])
    if cap:
        def make(): [k.box_on(w["f"], a + .2, b - .2, 0, d + 2.4, z + h - .3, z + h + 4, W_) for w in W for a, b, lo, hi in house.solid_parts(w, z + h - 4, z + h + 4) if hi - lo > 7.5 and b - a > 1]
        one(k, make)
def corners(k, W, z0, z1, mat="ashlar", outer=True):
    """long and short stones at the free corners of a house"""
    def make():
        for w in W:
            L = w["length"]
            for s, t in ((0, 1), (L, -1)):
                for i in range(int((z1 - z0) / 26)):
                    z = z0 + 26 * i; l = 34 if i % 2 else 24; a, b = sorted((s, s + t * l))
                    if not any(h[0] < b - 1 and h[1] > a + 1 and h[2] < z + 25 and h[3] > z + 1 for h in w["holes"]): k.box_on(w["f"], a - (3 if t > 0 else 0), b + (3 if t < 0 else 0) - .05, 0, 3 - .02 * (t > 0), z, z + 24, mat)
    one(k, make)
def balustrade(k, a, b, z, mat=W_, h=40, pier=170, ends=(True, True), close=15):
    """a stone rail on a roof edge from a to b (x, y): square little columns, piers with a ball"""
    l = math.dist(a, b); u = ((b[0] - a[0]) / l, (b[1] - a[1]) / l); f = (*a, *u); n = max(1, round(l / pier)); step = l / n
    def make():
        for i in range(n + 1):
            if (i == 0 and not ends[0]) or (i == n and not ends[1]): continue
            s = min(max(step * i, 9), l - 9); k.box_on(f, s - 9, s + 9, -9, 9, z - 4, z + h + 1, mat); k.box_on(f, s - 11, s + 11, -11, 11, z + h + .8, z + h + 5, mat); k.lathe(*k.on(f, s, 0, z + h + 4.6), [(5, 0), (3, 3), (3.4, 4), (7, 9), (7.6, 13), (6, 17), (2, 20), (0, 23)], mat, 10)
        for i in range(n):
            s0, s1 = step * i, step * (i + 1); k.box_on(f, s0, s1, -6, 6, z - 4, z + 6, mat); k.box_on(f, s0, s1, -7, 7, z + h - 7, z + h - 1, mat); m = max(1, round((step - 22) / close))
            for j in range(m): s = s0 + 11 + (step - 22) * (j + .5) / m; (k.lathe(*k.on(f, s, 0, z + 5.6), [(2.8, 0), (1.6, 3), (3.4, 8), (1.4, 15), (1.3, 18), (2.6, h - 12.4)], mat, 8) if close < 15 else (k.box_on(f, s - 2, s + 2, -2, 2, z + 5.8, z + h - 6.8, mat), k.box_on(f, s - 3.6, s + 3.6, -3.6, 3.6, z + 11, z + 19, mat)))
    one(k, make)
# ---------------------------------------------------------------- roofs
def halfplane(p, a, b, c):
    """the part of a polygon where a x + b y + c >= 0"""
    if p.is_empty: return p
    l = math.hypot(a, b)
    if l < 1e-9: return p if c >= 0 else Polygon()
    a, b, c = a / l, b / l, c / l; x0, y0 = -a * c, -b * c; q = 30000; return p.intersection(Polygon([(x0 - b * q, y0 + a * q), (x0 + b * q, y0 - a * q), (x0 + b * q + a * q, y0 - a * q + b * q), (x0 - b * q + a * q, y0 + a * q + b * q)]))
def grown(pts, overs):
    """a convex outline, every side moved out by its own distance. 0 = ends at a house: half a unit inside, not in the plane of its wall"""
    p = list(shapely.geometry.polygon.orient(Polygon(pts)).exterior.coords)[:-1]; n = len(p); L = []
    for i in range(n): a, b = p[i], p[(i + 1) % n]; l = math.dist(a, b); nx, ny = (b[1] - a[1]) / l, -(b[0] - a[0]) / l; L.append((nx, ny, nx * a[0] + ny * a[1] + (overs[i] or -.5)))
    return [((c1 * b2 - c2 * b1) / (a1 * b2 - a2 * b1), (a1 * c2 - a2 * c1) / (a1 * b2 - a2 * b1)) for (a1, b1, c1), (a2, b2, c2) in ((L[i - 1], L[i]) for i in range(n))]
def sheet(k, poly, g, t, mat, under=W_):
    """a sloping plate: top at g = (a, b, c): z = a x + b y + c, t thick"""
    Z = lambda p: g[0] * p[0] + g[1] * p[1] + g[2]; n = unit((-g[0], -g[1], 1))
    for p in polys(shapely.set_precision(poly, .05)):
        p = shapely.geometry.polygon.orient(p.simplify(.1)); F = []
        if p.area < 30: continue
        for w in pieces(p): F += [(n, [(*a, Z(a)) for a in w], 0, k.uv(n, mat)), (tuple(-v for v in n), [(*a, Z(a) - t) for a in w], 1, k.uv((0, 0, -1), under))]
        for ring in (p.exterior, *p.interiors):
            c = list(ring.coords)
            for a, b in zip(c, c[1:]): l = math.dist(a, b); nn = ((b[1] - a[1]) / l, -(b[0] - a[0]) / l, 0); F.append((nn, [(*a, Z(a) - t), (*b, Z(b) - t), (*b, Z(b)), (*a, Z(a))], 0, k.uv(nn, mat)))
        try: k.mesh(F, [mat, under])
        except ValueError as e: print("front roof:", e, [round(v) for v in p.centroid.coords[0]])
def hip(k, parts, z, slope=.42, cap=1e9, mat="roof_clay", flat="terracotta", ridge=6.5, t=7):
    """hipped roof over convex outlines (they may overlap: the higher one wins, so valleys come by themselves). z = lower edge of the eaves"""
    F = []
    for i, pts in enumerate(parts):
        Q = shapely.geometry.polygon.orient(Polygon(pts)); c = list(Q.exterior.coords); D = []
        for a, b in zip(c, c[1:]): l = math.dist(a, b); nx, ny = -(b[1] - a[1]) / l, (b[0] - a[0]) / l; D.append((nx, ny, -nx * a[0] - ny * a[1]))
        for d in D:
            p = halfplane(Q, *(-v for v in (d[0], d[1], d[2] - cap / slope)))
            for e in D:
                if e is not d: p = halfplane(p, e[0] - d[0], e[1] - d[1], e[2] - d[2])
            if p.area > 30: F.append([i, p, (d[0] * slope, d[1] * slope, d[2] * slope + z + t)])
        p = Q
        for d in D: p = halfplane(p, d[0], d[1], d[2] - cap / slope)
        if p.area > 30: F.append([i, p, (0, 0, z + t + cap)])
    for q in F:
        for o in F:
            if o[0] == q[0] or not o[1].intersects(q[1]): continue
            e = .01 if o[0] < q[0] else -.01; g = [a - b for a, b in zip(o[2], q[2])]; q[1] = q[1].difference(halfplane(o[1], g[0], g[1], g[2] + e).buffer(.02))
    one(k, lambda: [sheet(k, p, g, t, flat if g[0] == g[1] == 0 else mat) for i, p, g in F])
    Z = lambda g, x, y: g[0] * x + g[1] * y + g[2]; R = []
    for i, p, g in F:
        for s in polys(p):
            c = list(shapely.geometry.polygon.orient(s).exterior.coords)
            for a, b in zip(c, c[1:]):
                l = math.dist(a, b)
                if l < 24: continue
                m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); o = ((b[1] - a[1]) / l, -(b[0] - a[0]) / l)
                for j, q, h in F:
                    if h is g or not q.buffer(.3).contains(Point(m[0] + o[0], m[1] + o[1])) or abs(Z(h, *m) - Z(g, *m)) > 1: continue
                    if Z(h, m[0] + o[0] * 9, m[1] + o[1] * 9) + Z(g, m[0] - o[0] * 9, m[1] - o[1] * 9) < 2 * Z(g, *m) - 1 and not any(math.dist(m, r[0]) < 3 for r in R): n = max(1, round(l / 26)); R.append((m, [(a[0] + (b[0] - a[0]) * v / n, a[1] + (b[1] - a[1]) * v / n, Z(g, a[0] + (b[0] - a[0]) * v / n, a[1] + (b[1] - a[1]) * v / n) - 1) for v in range(n + 1)]))
    for _, P in R:        # the tiles on the ridge go a bit over its ends
        for a, b in ((0, 1), (-1, -2)): l = math.dist(P[a], P[b]); P[a] = tuple(u + (u - v) * 1.3 / l for u, v in zip(P[a], P[b]))
    one(k, lambda: [k.tube(P, [ridge * (1 if v % 2 else .84) for v in range(len(P))], mat, 8) for m, P in R])
def chimney(k, x, y, z0, z1, w=34, d=26): one(k, lambda: (k.box((x - w / 2, y - d / 2, z0), (x + w / 2, y + d / 2, z1), "facade"), k.box((x - w / 2 - 4, y - d / 2 - 4, z1 - 12), (x + w / 2 + 4, y + d / 2 + 4, z1 - 5), W_), k.box((x - w / 2 - 2.5, y - d / 2 - 2.5, z1 - .3), (x + w / 2 + 2.5, y + d / 2 + 2.5, z1 + 4), W_), [k.lathe(x + s * w * .25, y, z1 + 3.8, [(6, 0), (5, 3), (4.6, 15), (6, 16), (6, 19), (4, 19.5)], "terracotta", 10) for s in (-1, 1)]))
# ---------------------------------------------------------------- letters with bulbs
LINES = dict(H=(.5, [[(0, 0), (0, 1)], [(.5, 0), (.5, 1)], [(0, .5), (.5, .5)]]), O=(.5, [[(0, .22), (0, .78), (.06, .93), (.18, 1), (.32, 1), (.44, .93), (.5, .78), (.5, .22), (.44, .07), (.32, 0), (.18, 0), (.06, .07), (0, .22)]]), T=(.48, [[(.24, 0), (.24, 1)], [(-.02, 1), (.5, 1)]]), E=(.42, [[(0, 0), (0, 1)], [(0, 1), (.42, 1)], [(0, .5), (.36, .5)], [(0, 0), (.42, 0)]]), L=(.4, [[(0, 0), (0, 1)], [(0, 0), (.42, 0)]]), N=(.5, [[(0, 0), (0, 1), (.5, 0), (.5, 1)]]), C=(.5, [[(.5, .76), (.44, .93), (.32, 1), (.18, 1), (.06, .93), (0, .78), (0, .22), (.06, .07), (.18, 0), (.32, 0), (.44, .07), (.5, .24)]]), M=(.62, [[(0, 0), (0, 1), (.31, .34), (.62, 1), (.62, 0)]]), I=(.0, [[(0, 0), (0, 1)]]),
    R=(.48, [[(0, 0), (0, 1)], [(0, 1), (.3, 1), (.42, .94), (.48, .82), (.48, .68), (.42, .56), (.3, .5), (0, .5)], [(.26, .5), (.5, 0)]]), A=(.56, [[(0, 0), (.28, 1), (.56, 0)], [(.09, .3), (.47, .3)]]), G=(.5, [[(.5, .78), (.44, .93), (.32, 1), (.18, 1), (.06, .93), (0, .78), (0, .22), (.06, .07), (.18, 0), (.32, 0), (.44, .07), (.5, .22), (.5, .46), (.28, .46)]]))
def sign(k, f, s0, z, words, H, d0, d1, mat="white", face="iron_coral", gap=.3, bulbs=True, t=.125):
    """letters from s0 to the right (the eye sees s from right to left). They stand with their feet on z. Gives back where it ends"""
    x = 0; B = []; h = H * (1 - t); G = []
    for c in words:
        if c == " ": x += .34; continue
        w, L = LINES[c]; P = lambda q: (s0 - (x + t / 2 + q[0]) * H, z + t / 2 * H + q[1] * h); p = U([LineString([P(q) for q in l]).buffer(t / 2 * H, cap_style=3 if len(l) == 2 and c != "A" else 2, join_style=2, mitre_limit=2) for l in L]).intersection(rect(-1e5, z, 1e5, z + H)); G.append(p)
        for l in L: g = LineString([P(q) for q in l]); n = max(1, round(g.length / (H * .135))); B += [g.interpolate(i / n, True).coords[0] for i in range(n + 1)]
        x += w + t + gap * .5
    one(k, lambda: [(k.plate(f, p, d0, d1, mat), k.plate(f, p.buffer(-.022 * H), d1 - .2, d1 + .5, face) if H > 20 else None) for p in G]); keep = []
    for b in B: keep += [b] if all(math.dist(b, o) > H * .09 for o in keep) else []
    if bulbs: one(k, lambda: [k.ball(*k.on(f, s, d1 + 1.4, q), H * .021, "lit", 6, 4) for s, q in keep])
    return s0 - (x - gap * .5) * H
# ================================================================ the houses
def main_house(k):
    """north: the entrance with giant pilasters in the middle, a stone ground floor with arches under the guest rooms in the east, the tower at the end"""
    W, z, top = elevation(k, "MAIN HOUSE"); N = next(w for w in W if w["f"][2] > .99 and w["length"] > 1500); f = N["f"]; X = lambda x: S(f, x, 0)
    for a, b in ((-410, -300), (-240, -130), (210, 320), (380, 490)): bigwindow(k, f, X(a), X(b), 24, 440, false=a == 380)
    bigwindow(k, f, X(-50), X(130), 190, 440); doorway(k, f, X(-50), X(130), 140, "marble_sea", 11, 1.5)
    for x in (-440, -270, -90, 170, 350, 520): pilaster(k, f, X(x), 0, 500)
    c = [k.on(f, X(x), 0, 500)[:2] for x in (-556, 540)]; k.sweep([(*c[0], 500), (*c[1], 500)], ENT(38), W_); one(k, lambda: [k.box_on(f, X(x) - 4, X(x) + 4, 9.5, 14.5, 520.5, 528.5, W_) for x in range(-546, 536, 18)])
    for x in (-355, -185, 40, 265, 435): put(k, "arched", f, X(x), 562)
    # the east part
    skin(k, N, [(X(541), X(1000), 63.3, 178), (X(1100), X(1316.3), 63.3, 178), (X(999), X(1101), 120, 178)], 3, "ashlar", .2)
    k.sweep([(*k.on(f, X(541), 0, 0)[:2], 184), (*k.on(f, X(1316), 0, 0)[:2], 184)], BELT, W_, wall=True)
    for x in (588, 731, 875, 1205): bigwindow(k, (f[0], f[1] + 3, 1, 0), X(x) - 42, X(x) + 42, 24, 148, false=True, key=False)
    F3 = (f[0], f[1] + 3, 1, 0); doorway(k, F3, X(1000), X(1100), 120, "marble_sea", 8, 1.5)
    k.plate(f, rect(X(1004), 139, X(1096), 173), 2.6, 5, "sea"); k.plate(f, rect(X(1001.5), 136.5, X(1098.5), 175.5).difference(rect(X(1005), 140, X(1095), 172)), 2.9, 6, "brass"); k.text("BAR", 1050, f[1] + 6, 156, 90, 40)
    for x in (588, 1164): put(k, "frame", f, X(x), 216)
    for x in (731, 875): put(k, "window", f, X(x), 216)
    for x in (588, 731, 875): put(k, "awning", f, X(x), 344)
    for x in (588, 875): put(k, "window", f, X(x), 400)
    for x in (731, 1164): put(k, "balcony", f, X(x), 400)
    for x in (588, 731, 875, 1164): put(k, "arched", f, X(x), 562)
    one(k, lambda: [k.box_on(f, X(x) - 10, X(x) + 10, 0, 3.4, 190, 678, W_) for x in (660, 803, 955)])
    T = [dict(N, holes=[*N["holes"], (0, X(1040), 0, 704, "covered")])]; corners(k, [dict(T[0], holes=[*T[0]["holes"], (0, X(1100), 0, 704, "covered")])], 191, 680)
    band(k, W, 704, TOPPING); teeth(k, W, 694)
    # south side: above the Palm Court, and the false windows that look into it
    q = next(w for w in W if w["f"][2] < -.99); [put(k, "arched", q["f"], S(q["f"], x + 42, 0), 562) for x in (-500, -350, -200, -50, 100, 250)]
    E_ = next(w for w in W if w["f"][3] < -.99 and abs(w["f"][0] - 1316) < 2); [put(k, "window", E_["f"], S(E_["f"], 0, y), z_) for y in (560, 752, 944) for z_ in (222, 400)]; [put(k, "arched", E_["f"], S(E_["f"], 0, y), 562) for y in (370, 560, 752, 944)]; corners(k, [dict(E_, holes=[*E_["holes"], (200, 2000, 0, 704, "covered")])], 64.4, 680)
    parapet(k); hip(k, [[(-555.5, 282), (440, 282), (440, 1024), (-555.5, 1024)], grown([(436, 552), (1316, 84), (1316, 1024), (436, 1024)], [16, 20, 0, 0])], 701, .42, 130)
    for x in (-420, -250, 300, 470, 620, 770): k.prop("mi_front_dormer", x, 960, 735, 90, .8)
    for x, y in ((-380, 560), (300, 560), (900, 640)): chimney(k, x, y, 730, 905)
    foot(k, W)
def parapet(k):
    """balustrade, the curved gable with the clock that stopped, the big letters"""
    y = 1029; balustrade(k, (-146, y), (-548, y), 707, pier=134); balustrade(k, (1032, y), (226, y), 707, pier=134)
    f = (-556.1, 1029, 1, 0); m = 596.1; B = U([rect(m - 168, 704, m + 168, 738), rect(m - 128, 730, m + 128, 756), Polygon([(m - 126, 750), (m - 104, 772), (m - 84, 800), (m - 78, 830), (m + 78, 830), (m + 84, 800), (m + 104, 772), (m + 126, 750)]), Point(m, 822).buffer(78, 16), Point(m - 140, 752).buffer(17, 8), Point(m + 140, 752).buffer(17, 8)]).buffer(.1)
    k.plate(f, B, -10, 10, "facade", W_); rim = B.buffer(4, join_style=1).difference(B.buffer(-6, join_style=1)).intersection(rect(0, 707.7, 3000, 1000)); k.plate(f, rim, -12, 14, W_); k.plate(f, B.buffer(-13).difference(B.buffer(-16)).intersection(rect(0, 714, 3000, 1000)), 9.5, 11.5, W_)
    for s in (-1, 1): k.plate(f, Point(m + s * 140, 752).buffer(6, 8), 9.5, 14, W_)
    c = (m, 826); rays = Polygon([(c[0] + r * math.cos(t), c[1] + r * math.sin(t)) for i in range(48) for r, t in (((64, 54, 47, 54)[i % 4] if i % 8 < 4 else (58, 52, 47, 52)[i % 4], 2 * math.pi * i / 48),)]); k.plate(f, rays, 9.8, 11.6, "gilded"); k.plate(f, Point(c).buffer(46, 12), 11.4, 13.4, "brass"); k.plate(f, Point(c).buffer(41, 12), 13.2, 14, "porcelain")
    hand = lambda a, l, w: LineString([(c[0] + 6 * math.sin(a), c[1] - 6 * math.cos(a)), (c[0] - l * math.sin(a), c[1] + l * math.cos(a))]).buffer(w); tick = lambda i: LineString([(c[0] + r * math.sin(i * math.pi / 6), c[1] + r * math.cos(i * math.pi / 6)) for r in ((32 if i % 3 else 28), 38)]).buffer(1.6 if i % 3 else 2.2, cap_style=2)
    one(k, lambda: [k.plate(f, q, 13.9, d, "black") for q, d in [(tick(i), 14.6) for i in range(12)] + [(hand(math.radians(125), 24, 1.6), 15.2), (hand(math.radians(60), 34, 1.1), 15.5), (Point(c).buffer(3), 16)]])        # ten past four
    k.lathe(40, 1029, 903.4, [(13, 0), (13, 4), (8, 7), (6, 12), (8, 15), (15, 24), (15, 30), (10, 38), (4, 43), (5, 46), (0, 52)], W_, 14)
    # letters: H at the left for people in the court, that is in the east
    g = (-556.1, 1016, 1, 0); a = S(g, 1006, 0); e = sign(k, g, a, 772, "HOTEL MIRAGEM", 112, -4, 4, gap=.31); L = [a + 6, e - 6]
    def frame():
        for z_, r in ((769, 3), (832, 2)): k.box_on(g, L[1], L[0], -8 if r == 2 else -4, -4.2 if r == 2 else 4, z_ - r, z_ + (r if r == 2 else 3.2), "iron_sea")
        for i in range(10): s = L[1] + 8 + (L[0] - L[1] - 16) * i / 9; x, y_, _ = k.on(g, s, -6, 0); k.box((x - 2, y_ - 2, 700), (x + 2, y_ + 2, 833), "iron_sea"); k.tube([(x, y_ - 1, 828), (x, y_ - 62, 731)], 1.4, "iron_sea", 6)
    one(k, frame)
    g = (440, 296, -1, 0); a = S(g, -290, 0); e = sign(k, g, a, 764, "HOTEL MIRAGEM", 92, -4, 4, gap=.31)        # the same to the lake
    def back():
        k.box_on(g, e - 6, a + 6, -4, 4, 758, 764.2, "iron_sea")
        for i in range(8): s = e + 8 + (a - e - 16) * i / 7; x, y_, _ = k.on(g, s, 0, 0); k.box((x - 2, y_ - 2, 700), (x + 2, y_ + 2, 759), "iron_sea"); k.tube([(x, y_ + 1, 758), (x, y_ + 50, 731)], 1.4, "iron_sea", 6)
    one(k, back)
def tower(k):
    """belvedere: a closed floor with one arch to every side, above it an open room on eight piers, a small sea green dome"""
    W, z, top = elevation(k, "BELVEDERE"); corners(k, W, 712, 906)
    for w in W: bigwindow(k, w["f"], 138 - 46, 138 + 46, 748, 900, false=True); k.plate(w["f"], rect(40, 722, 236, 734), 0, 2.5, W_)
    band(k, W, 936, TOPPING); teeth(k, W, 926); C = (1178, 902); z = 939.6; R = 112; F = [(C[0] + a, C[1] + b, *u) for a, b, u in ((-R, R, (1, 0)), (R, R, (0, -1)), (R, -R, (-1, 0)), (-R, -R, (0, 1)))]
    k.slab((C[0] - 134, C[1] - 134, C[0] + 134, C[1] + 134), 938, 943, "terracotta", W_)
    for i, f in enumerate(F):        # every side: a plate with three arches. Two sides go around the corner, two stand between them
        L = 2 * R; e = 18 * (i % 2); body = rect(e, 942.6, L - e, 1091.6).difference(U([Polygon([(s - w, 942), (s + w, 942), *head(s - w, s + w, h, 14)]) for s, w, h in ((L / 2, 40, 1034), (30 + 11, 13, 1040), (L - 41, 13, 1040))])); k.plate(f, body, -18, 0, "facade")
        one(k, lambda: [k.box_on(f, s - w, s + w, -19.5, 2, h - 6, h, W_) for s, w, h in ((14, 14.8, 1040), (63, 9.8, 1034), (L - 63, 9.8, 1034), (L - 14, 14.8, 1040))]); c = head(L / 2 - 40, L / 2 + 40, 1034); k.sweep([k.on(f, *(c[0][0], 0), 1034), *[k.on(f, s, 0, q) for s, q in c[1:-1]], k.on(f, c[-1][0], 0, 1034)], [(x, y) for x, y in CASING_(6)], W_, (-f[3], f[2], 0))
        k.box_on(f, L / 2 - 39.8, L / 2 + 39.8, -12, -7, 974, 978, W_); one(k, lambda: [k.box_on(f, L / 2 - 36 + 9 * i - 1.6, L / 2 - 36 + 9 * i + 1.6, -11, -8, 942.8, 974.2, W_) for i in range(9)])
    k.slab((C[0] - R + 16, C[1] - R + 16, C[0] + R - 16, C[1] + R - 16), 1086, 1091, "planks_white", W_); ring = [(C[0] + a * R, C[1] + b * R, 1112) for a, b in ((-1, 1), (1, 1), (1, -1), (-1, -1))]; k.slab((C[0] - R, C[1] - R, C[0] + R, C[1] + R), 1091.6, 1113, "facade", W_); k.sweep(ring, TOPPING, W_, closed=True, wall=True)
    for a in (-1, 1):
        for b in (-1, 1): k.lathe(C[0] + a * 112, C[1] + b * 112, 1115.4, [(9, 0), (9, 5), (5, 8), (5, 11), (10, 18), (11, 24), (8, 31), (3, 35), (0, 42)], W_, 12)
    k.lathe(*C, 1115, [(104, -2.6), (104, 5), (98, 7), (98, 24), (102, 26), (102, 31), (96, 33)], W_, 32); k.lathe(*C, 1147, [(97 * math.cos(math.radians(t)), 84 * math.sin(math.radians(t))) for t in range(0, 80, 9)], "roof_sea", 32)
    one(k, lambda: [k.tube([(C[0] + 98 * math.cos(math.radians(t)) * math.cos(a), C[1] + 98 * math.cos(math.radians(t)) * math.sin(a), 1147 + 85 * math.sin(math.radians(t))) for t in range(0, 80, 9)], 2.2, W_, 6) for a in (math.pi * i / 6 for i in range(12))])
    k.lathe(*C, 1226, [(26, 0), (26, 5), (20, 7), (17, 12), (17, 26), (22, 28), (22, 31), (14, 40), (6, 48), (3, 52), (2, 60), (6, 64), (6, 68), (1.6, 73), (1, 108), (0, 110)], "gilded", 16)
    k.ball(*C, 1060, 11, "lit_soft", 14, 8); k.tube([(*C, 1087), (*C, 1070)], 1.2, "brass", 8); k.lamp(*C, 1046, 2200, 620)
def wing(k):
    """guest wing: stone ground floor, two floors between flat pilasters, clay roof. Long: the rhythm of the rooms is broken by balconies"""
    W, z, top = elevation(k, "GUEST WING"); N = next(w for w in W if w["f"][2] > .99); f = N["f"]; X = lambda x: S(f, x, 0); axes = [-2765, -2489, -2198, -1907, -1626, -1340]; more = [-1130, -900, -670]
    free = [w for w in W if w["f"][2] > .99 or w["length"] > 400 and abs(w["f"][3]) > .99]
    for w in free:
        skin(k, w, house.solid_parts(w, 63.3, 178), 3, "ashlar", .2)
    band(k, free, 184, BELT); R3 = (f[0], f[1] + 3, 1, 0)
    for i, x in enumerate(axes): put(k, "frame84", R3, X(x), 46); put(k, "frame84" if i in (0, 3, 5) else "window", f, X(x), 222); put(k, "balcony" if i in (1, 4) else "window", f, X(x), 400 if i in (1, 4) else 386)
    for x in more: bigwindow(k, R3, X(x) - 42, X(x) + 42, 24, 148, false=True, key=False); put(k, "window", f, X(x), 222); put(k, "window", f, X(x), 386)
    for x in (-2627, -2343, -2052, -1766, -1483, -1235, -1015, -785): pilaster(k, f, X(x), 190, 520, 28, False, d=4)
    corners(k, free, 191, 520); band(k, W, 544, TOPPING); teeth(k, W, 534)
    for w in free:
        if w["f"][2] > .99: continue
        g = w["f"]; west = g[0] < -2000
        for h in real(w): square(k, (g[0] - 3 * (h[2] < 100), *g[1:]), *h[:4])
        if not west: g0 = (-540, 1260, 0, -1); k.slab((-557, 1040.3, -533, 1267), 175.6, 185, W_); bigwindow(k, (-537, 1260, 0, -1), 110 - 42, 110 + 42, 24, 148, false=True, key=False); w0 = dict(f=g0, length=219.7, holes=[]); one(k, lambda: [k.plate(g0, rect(a, lo, b, hi), 0, 3, "ashlar", wall=True) for a, b, lo, hi in house.solid_parts(cut([w0])[0], 0, 175.8)]); k.box_on(f, X(-556), X(-537), 0, 3, 0, 175.8, "ashlar")        # the luggage room has a thicker wall than the house
        for y in ((665, 1135) if west else (1150,)):
            [put(k, "window", g, S(g, 0, y), z_) for z_ in (222, 386)]; (put(k, "window", (g[0] - 3, *g[1:]), S(g, 0, y), 50) if west else None)
        if west: put(k, "window", g, S(g, 0, 910), 386)
    hip(k, [grown([(-2916, 576), (-1160, 576), (-1160, 1260), (-2916, 1260)], [0, 0, 24, 24]), grown([(-1400, 806), (-556, 806), (-556, 1260), (-1400, 1260)], [0, 24, 24, 0])], 541, .42, 136)
    for x in (-2627, -2343, -1766, -1483, -900): k.prop("mi_front_dormer", x, 1190, 572, 90, .9)
    for x in (-2500, -1700, -1000): chimney(k, x, 1000, 590, 745)
    foot(k, W)
def square(k, f, a, b, lo, hi):
    """plain frame around a real window"""
    n = (-f[3], f[2], 0); P = lambda s, z: k.on(f, s, 0, z); k.sweep([P(b, lo), P(b, hi), P(a, hi), P(a, lo)], [(x, y * 1.4) for x, y in CASING_(8)], W_, n); one(k, lambda: (k.box_on(f, a - 13, b + 13, 0, 8, lo - 4.4, lo + .4, W_), k.box_on(f, a - 11, b + 11, 0, 7, hi + 7.6, hi + 12, W_)))
def baths(k):
    """a Roman bath from outside: five arches to the lake, a vault of iron ribs over the glass"""
    W, z, top = elevation(k, "BATHS"); Sx = next(w for w in W if w["f"][2] < -.99); f = Sx["f"]; X = lambda x: S(f, x, 0)
    for a, b, lo, hi, g in real(Sx): bigwindow(k, f, a, b, lo, hi)
    for x in (-2865, -2746, -2410, -2050, -1690, -1330, -994, -930): pilaster(k, f, X(x), 0, 500, 34)
    A = next(w for w in W if w["f"][3] > .99); g = A["f"]
    for y in (-360, 0, 360): bigwindow(k, g, S(g, 0, y) - 90, S(g, 0, y) + 90, 60, 420, false=True)
    for y in (-535, -180, 180, 535): pilaster(k, g, S(g, 0, y), 0, 500, 34)
    free = [Sx, A]; band(k, free, 500, ENT(30)); band(k, W, 576, TOPPING); teeth(k, free, 566)
    balustrade(k, (-900, -565), (-2905, -565), 579, pier=182); balustrade(k, (-2905, -565), (-2905, 560), 579, pier=182, ends=(False, True)); k.floor(rect(-2892, -552, -890, 566).difference(rect(-2712, -412, -1088, 212)), 576, "terracotta", up=2)
    vault(k, -2700, -400, -1100, 200, 578, 190, 10)
    foot(k, W)
def vault(k, x0, y0, x1, y1, z, rise, n):
    """iron ribs like a barrel over a flat glass roof, closed gables, a lantern along the top"""
    m = (y0 + y1) / 2; h = (y1 - y0) / 2; P = lambda t, x: (x, m - h * math.cos(t), z + 8 + rise * math.sin(t)); T = [math.pi * i / 14 for i in range(15)]; c = [(x0 - 8, y0 - 8), (x1 + 8, y0 - 8), (x1 + 8, y1 + 8), (x0 - 8, y1 + 8)]
    for a, b in ((rect(x0 - 12, y0 - 12, x1 + 12, y0), 0), (rect(x0 - 12, y1, x1 + 12, y1 + 12), 0), (rect(x0 - 12, y0 + .1, x0, y1 - .1), 0), (rect(x1, y0 + .1, x1 + 12, y1 - .1), 0)): k.slab(a, z - 3, z + 12, W_)
    one(k, lambda: [k.tube([P(t, x0 + (x1 - x0) * i / n) for t in T], 3.4 if i in (0, n) else 2.6, "iron_white", 6) for i in range(n + 1)]); one(k, lambda: [k.tube([P(t, x0), P(t, x1)], 1.3, "iron_white", 6) for t in T[1:-1] if abs(t - math.pi / 2) > .1])
    for x, s in ((x0, 1), (x1, -1)):        # gables: a fan
        f = (x, m, 0, s); R = [LineString([(0, z + 10), (h * math.cos(t), z + 8 + rise * math.sin(t))]).buffer(1.3) for t in T[1:-1]] + [LineString([(h * q * math.cos(t), z + 8 + rise * q * math.sin(t)) for t in T]).buffer(1.5) for q in (.35, .7)]; k.plate(f, U(R), -1.4, 1.4, "iron_white")
    t = z + 8 + rise; f = (x0, m, 1, 0); L = x1 - x0; k.box((x0 - 4, m - 16, t - 5), (x1 + 4, m + 16, t + 1), "iron_white"); one(k, lambda: [k.box((x0 + L * i / n - 1.5, m + s * 13 - 1.5, t + .8), (x0 + L * i / n + 1.5, m + s * 13 + 1.5, t + 23), "iron_white") for i in range(n + 1) for s in (-1, 1)])
    r = [(x0 - 8, m), (x1 + 8, m)]; k.sweep([(*r[0], t + 22), (*r[1], t + 22)], [(-20, 0), (20, 0), (0, 12)], "roof_sea"); [k.lathe(x, m, t + 32, [(3, 0), (2, 4), (4, 9), (1, 15), (0, 24)], "gilded", 10) for x in (x0 - 3, x1 + 3)]
def palm_house(k):
    """the glass hall in the middle: a door of three arches to the terrace, above the roof a light pavilion of ribs with a small sea green crown"""
    W, z, top = elevation(k, "PALM COURT HOUSE"); w = next(w for w in W if w["f"][2] < -.99); f = w["f"]; X = lambda x: S(f, x, 0)
    for a, b, lo, hi, g in real(w): bigwindow(k, f, a, b, lo, hi) if g else doorway(k, f, a, b, hi, "marble_sea", 7.5)
    fan(k, f, X(0), 196, 120)
    for x in (-515, -167, 167, 358): pilaster(k, f, X(x), 0, 476, 32)
    band(k, [w], 476, ENT(28)); band(k, W, 528, TOPPING); teeth(k, [w], 518); balustrade(k, (424, -545), (-544, -545), 531, pier=162); balustrade(k, (-544, -545), (-544, 292), 531, pier=168, ends=(False, True)); k.floor(rect(-534, -534, 430, 302).difference(rect(-452, -452, 332, 212)), 528, "terracotta", up=2)
    x0, y0, x1, y1 = -440, -440, 320, 200; c = ((x0 + x1) / 2, (y0 + y1) / 2); q = 34; z = 530; rise = 150
    for a in (rect(x0 - 12, y0 - 12, x1 + 12, y0), rect(x0 - 12, y1, x1 + 12, y1 + 12), rect(x0 - 12, y0 + .1, x0, y1 - .1), rect(x1, y0 + .1, x1 + 12, y1 - .1)): k.slab(a, z - 3, z + 12, W_)
    def P(a, b, t): u = math.sin(t); return (a + (c[0] + max(-q, min(q, a - c[0])) - a) * (1 - math.cos(t)), b + (c[1] + max(-q, min(q, b - c[1])) - b) * (1 - math.cos(t)), z + 8 + rise * u)
    T = [math.pi / 2 * i / 8 for i in range(9)]; E = [(x0 + (x1 - x0) * i / 6, y) for i in range(7) for y in (y0, y1)] + [(x, y0 + (y1 - y0) * i / 5) for i in range(1, 5) for x in (x0, x1)]; one(k, lambda: [k.tube([P(a, b, t) for t in T], 2.3, "iron_white", 6) for a, b in E])
    for t in T[2:8:2]: k.tube([P(a, b, t) for a, b in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], 1.4, "iron_white", 6, closed=True, smooth=None)
    t = z + 8 + rise; k.slab((c[0] - 42, c[1] - 42, c[0] + 42, c[1] + 42), t - 4, t + 2, "iron_white"); one(k, lambda: [k.cyl(c[0] + 34 * math.cos(a), c[1] + 34 * math.sin(a), t + 1.6, t + 36, 2.2, W_, 8) for a in (math.pi * i / 4 for i in range(8))]); k.lathe(*c, t + 35, [(44, 0), (44, 5), (40, 7), (36, 20), (26, 33), (12, 41), (5, 44), (4, 52), (6, 56), (1, 62), (0, 84)], "roof_sea", 24)
    foot(k, W)
def fan(k, f, m, z, r):
    """half a sun over a door"""
    c = head(m - r, m + r, z); shape = Polygon([*c]); L = [LineString([(m + r * .3 * math.cos(t), z + r * .3 * math.sin(t)), (m + r * math.cos(t), z + r * math.sin(t))]).buffer(1.1, cap_style=2) for t in (math.pi * i / 10 for i in range(1, 10))] + [LineString(head(m - r * v, m + r * v, z)).buffer(1.2) for v in (.3, .66)]; n = (-f[3], f[2], 0); P = lambda q: k.on(f, q[0], 0, q[1])
    k.plate(f, shape.buffer(1), .1, .6, "pane_day", at=(m + r, z + r), fit=(2 * r, r), wall=True); one(k, lambda: [k.plate(f, q, .5, 2.6 - .1 * (i % 3), "iron_sea") for i, q in enumerate([shape.buffer(.3).difference(shape.buffer(-2.7)), *(q.intersection(shape.buffer(-1)) for q in L)])]); k.sweep([P(q) for q in c], [(x, y * 1.5) for x, y in CASING_(10)], W_, n); k.box_on(f, m - r - 16, m + r + 16, 0, 9, z - 7, z + .4, W_); k.plate(f, [(m - 5, z + r - 2), (m + 5, z + r - 2), (m + 9, z + r + 18), (m - 9, z + r + 18)], 0, 9, W_)
def small_houses(k):
    """link, police post, old wing over garden and kitchen"""
    W, z, top = elevation(k, "LINK HOUSE"); band(k, W, 186, TOPPING); w = next((w for w in W if w["f"][2] < -.99), None); f = w["f"]
    for x in (-800, -720, -640): bigwindow(k, f, S(f, x, 0) - 26, S(f, x, 0) + 26, 40, 140, false=True, key=False)
    foot(k, W); balustrade(k, (-556, -266), (-884, -266), 189, pier=164); k.floor((-884, -254, -556, 74), 186, "terracotta", up=2)
    W, z, top = elevation(k, "POST HOUSE"); band(k, W, 392, TOPPING); hip(k, [[(-884, 50), (-556, 50), (-556, 806), (-884, 806)]], 389, .36, 60); w = next(w for w in W if w["f"][2] < -.99); [put(k, "window", w["f"], S(w["f"], x, 0), 226) for x in (-800, -660)]
    W, z, top = elevation(k, "OLD WING"); w = next(w for w in W if w["f"][2] < -.5); f = w["f"]
    for a, b, lo, hi, g in real(w): bigwindow(k, f, a, b, lo, hi, key=lo < 100) if g else doorway(k, f, a, b, hi)
    foot(k, W); L = w["length"]
    k.sweep([(*k.on(f, 20, 0, 0)[:2], 268), (*k.on(f, L - 4, 0, 0)[:2], 268)], BELT, W_, wall=True); band(k, [w], 524, TOPPING); teeth(k, [w], 514)
    hip(k, [grown([(437, -535), (437, 569), (1314, 102), (1314, -1002)], [22, 0, 0, 0])], 521, .4, 120)
def salon(k):
    """the ball room: five giant windows to the lake"""
    W, z, top = elevation(k, "SALON"); w = next(w for w in W if w["f"][2] < -.99); f = w["f"]; X = lambda x: S(f, x, 0)
    for a, b, lo, hi, g in real(w): bigwindow(k, f, a, b, lo, hi)
    for x in (1367, 1730, 2090, 2450, 2810, 3172, 3296): pilaster(k, f, X(x), 0, 596, 40)
    free = [w]; band(k, free, 596, ENT(40)); E_ = next(w for w in W if w["f"][3] > .99); g = E_["f"]; A = next(w for w in W if w["f"][3] < -.99); h = A["f"] 
    for y in (-1360,): bigwindow(k, g, S(g, 0, y) - 110, S(g, 0, y) + 110, 60, 500, false=True)
    for y in (-1660, -1540, -1180, -1060): pilaster(k, g, S(g, 0, y), 0, 596, 40)
    for y in (-1470, 70): bigwindow(k, h, S(h, 0, y) - 110, S(h, 0, y) + 110, 60, 500, false=True)
    for y in (-1660, -1290, -120, 260): pilaster(k, h, S(h, 0, y), 0, 596, 40)
    band(k, [A, E_], 596, ENT(40)); band(k, W, 716, TOPPING); teeth(k, [w, A, E_], 706)
    for q, n, L0 in ((w, 11, 0),): [k.plate(q["f"], rect(s - 38, 652, s + 38, 680), 0, 2.5, W_) for s in [q["length"] * (i + .5) / n for i in range(n)]]
    hip(k, [grown([(1314, -1716), (3346, -1716), (3346, 316), (1314, 316)], [24, 24, 0, 24])], 713, .42, 270); [chimney(k, x, y, 900, 1060, 44, 34) for x, y in ((1800, -1100), (2900, -350))]
    foot(k, W); W, z, top = elevation(k, "STAGE HOUSE"); foot(k, W); band(k, W, 576, TOPPING); E_ = next(w for w in W if w["f"][3] < -.99); corners(k, [q for q in W if not (q["f"][3] > .9)], 64.4, 550); [put(k, "window", E_["f"], S(E_["f"], 0, y), z_, 1.2) for y in (-1040, -820, -580, -360) for z_ in (160, 360)]; hip(k, [grown([(3346, -1216), (3762, -1216), (3762, -184), (3346, -184)], [24, 24, 24, 0])], 573, .42, 90)
def cinema(k):
    """the cinema beside the court: the same house in the newest fashion of 1940: stepped tower, fins, a marquee full of bulbs"""
    W, z, top = elevation(k, "CINEMA HOUSE"); w = next(w for w in W if w["f"][3] > .99); f = w["f"]; Y = lambda y: S(f, 0, y)
    for y in (420, 630, 840, 1050, 1905, 2070): bigwindow(k, f, Y(y) - 50, Y(y) + 50, 120, 500, false=True, key=False)
    for y in (344, 525, 735, 945, 1155, 1800, 1988): pilaster(k, f, Y(y), 0, 590, 30, False, d=5)
    band(k, [dict(w, holes=[*w["holes"], (Y(1270), Y(1690), 500, 720, "covered")])], 590, ENT(26, 11)); band(k, [dict(w, holes=[*w["holes"], (Y(1268), Y(1692), 500, 720, "covered")]), *[q for q in W if q is not w]], 716, TOPPING)
    c = Y(1480)
    for i, (h, d, t) in enumerate(((210, 7, 760), (150, 12, 810), (88, 17, 862))): k.plate(f, rect(c - h, 64.4 if i == 0 else 232, c - 62 if i == 0 else c + h, t), 0, d, "facade", W_) if i else (k.plate(f, U([rect(c - h, 64.4, c - 100, t), rect(c + 100, 64.4, c + h, t), rect(c - 100.1, 170, c + 100.1, t)]), 0, d, "facade", W_)); k.box_on(f, c - h - 3, c + h + 3, 0 if i else 0, d + 3, t - .2, t + 7, W_); k.box_on(f, c - h - .6, c + h + .6, .5, d + 1.2, t - 26, t - 20, "seamid")
    one(k, lambda: [k.box_on(f, c + s - 4, c + s + 4, 16.6, 24, 262, 800 + (30 if s == 0 else 0), W_) for s in (-60, -30, 0, 30, 60)]); one(k, lambda: [k.box_on(f, c + s - 5, c + s + 5, 16.6, 18, 270, 790, "lit_soft") for s in (-45, -15, 15, 45)]); k.slab(rect(1478, 1390, 1640, 1570), 700, 840, "facade", W_)
    k.plate(f, rect(c - 104, 176, c + 104, 226), 6.5, 9, "sea"); k.plate(f, rect(c - 107, 173, c + 107, 229).difference(rect(c - 103, 177, c + 103, 225)), 6.9, 10.4, "brass")
    sign(k, f, c + 78, 184, "CINEMA", 34, 8.8, 11.4, "white", "white", .5)
    M = rect(1398, 1370, 1478, 1590); k.slab(M, 157, 173, "ivory", W_); k.sweep([(1484, 1590, 158), (1398, 1590, 158), (1398, 1370, 158), (1484, 1370, 158)][::-1], [(-.1, 0), (3, 0), (3, 2), (1.4, 3), (1.4, 12), (3, 13), (3, 16), (-.1, 16)], "coral"); beads(k, [(1393.8, 1378 + 12 * i, 165) for i in range(18)], 2.2); beads(k, [(x, y, 156.6) for x in range(1412, 1480, 22) for y in range(1386, 1580, 22)], 2.6)
    for s in (-1, 1): k.tube([(1402, 1480 + s * 100, 173), (1476.4, 1480 + s * 100, 250)], 1.4, "brass", 8); k.ball(1476.8, 1480 + s * 100, 250, 4, "brass", 10, 6)
    for s in (-1, 1): k.plate(f, rect(c + s * 122 - 15, 84, c + s * 122 + 15, 148), 6.6, 8, "walnut"); k.plate(f, rect(c + s * 122 - 12, 87, c + s * 122 + 12, 145), 7.9, 8.5, "lit_sea" if s < 0 else "paper")
    k.lamp(1440, 1480, 130, 1300, 620)
    for q in W:
        if q is w: continue
        g = q["f"]; L = q["length"]; n = round(L / 290); parts = [round(L * (i + .5) / n) for i in range(n)]
        for s in parts:
            if not any(h[0] < s + 70 and h[1] > s - 70 for h in q["holes"]): bigwindow(k, g, s - 50, s + 50, 120, 500, false=True, key=False)
        for i in range(n + 1):
            s = min(max(L * i / n, 20), L - 20); (pilaster(k, g, s, 0, 590, 30, False, d=5) if not any(h[0] < s + 20 and h[1] > s - 20 for h in q["holes"]) else None)
        band(k, [q], 590, ENT(26, 11))
    hip(k, [grown([(1496, 316), (3516, 316), (3516, 2148), (1496, 2148)], [0, 24, 24, 0])], 713, .42, 250)
    foot(k, W)
def beads(k, P, r, mat="lit"): one(k, lambda: [k.ball(*p, r, mat, 6, 4) for p in P])
# ================================================================ the court
CLIP = "materials/tools/toolsplayerclip"
def canopy(k):
    """white columns carry a flat roof full of bulbs; brass letters, coral carpet to the door"""
    x0, y0, x1, y1 = -120, 1040.2, 200, 1290; c = (x0 + x1) / 2
    for x in (-111, 191):
        for y in (1125, 1281): k.column(x, y, .2, 148, 9, W_); k.box((x - 10, y - 10, 0), (x + 10, y + 10, 140), CLIP, solid=True)
    k.slab((x0 + 2, y0, x1 - 2, y1 - 2), 147.6, 166, "planks_white", W_); way = [(x1, y0, 148), (x1, y1, 148), (x0, y1, 148), (x0, y0, 148)]; k.sweep(way, [(0, 0), (0, 21), (-6, 21), (-6, 19.5), (-4, 17), (-2, 15.6), (-2, 5), (-4, 3.6), (-4, 0)], W_) ; k.sweep(way, [(-1.9, 6), (-2.9, 6), (-2.9, 14.6), (-1.9, 14.6)], "seamid")
    N = (x0, y1 + 2.9, 1, 0)
    sign(k, N, 160 + 82, 154.2, "HOTEL MIRAGEM", 8.4, -.4, 1, "gilded", "gilded", 1.5, False, .16)
    balustrade(k, (x1 - 8, y1 - 8), (x0 + 8, y1 - 8), 168.6, h=34, pier=152, close=11); [balustrade(k, a, b, 168.6, h=34, pier=116, ends=(e, not e), close=11) for a, b, e in (((x0 + 8, y1 - 8), (x0 + 8, y0 + 8), False), ((x1 - 8, y0 + 8), (x1 - 8, y1 - 8), True))]
    for i in range(3):        # fields under the roof, each with bulbs in its frame
        a, b = y0 + 8 + i * 80, y0 + 82 + i * 80; F = rect(x0 + 24, a, x1 - 24, b); k.slab(F.difference(F.buffer(-5, join_style=2)), 144.6, 147.8, "brass"); q = F.buffer(-12, join_style=2).exterior; n = round(q.length / 21); beads(k, [(*q.interpolate(j / n, True).coords[0], 146.2) for j in range(n)], 2.4)
        k.lathe(c, (a + b) / 2, 139.5, [(0, 0), (9, 1.5), (13, 5), (14, 8.2)], "lit_soft", 16); k.lamp(c, (a + b) / 2, 128, 900, 480)
    k.floor((40 - 56, 1046, 40 + 56, 1352), 0, "coral", up=2.2, side="coral"); [k.floor((40 + s * 50 - 2, 1046.5, 40 + s * 50 + 2, 1351.5), 1.6, "gilded", up=1) for s in (-1, 1)]
    for s in (-1, 1): k.prop("h_sconce", 40 + s * 104, 1040.2, 96, 90); k.lamp(40 + s * 104, 1062, 104, 260, 300)
def court(k):
    """ground: waves of Rio inside a border, a round drive of cobbles for the cars, dark lines between them"""
    p, z = house.places(k.gray)["COURT"]; p = p.union(rect(-540, 1040.45, 1316, 1061)).union(rect(1315, 1390, 1483.6, 1570)).union(rect(-600, 2139, -400, 2195)).union(rect(900, 2139, 1100, 2195)).buffer(0); F = (330, 1640); drive = U([Point(F).buffer(330, 24), LineString([(-500, 2260), (-480, 2120), (-380, 1990), (-120, 1830), (80, 1760)]).buffer(85), LineString([(1000, 2260), (1000, 2130), (960, 2010), (800, 1840), (600, 1770)]).buffer(85)]).intersection(p); ring = Point(F).buffer(172, 24); path = U([rect(-30 - 70, 1040, 110 + 70, 1400), rect(1000 - 24, 1040, 1124, 1100), rect(1240, 1390, 1483.6, 1570)]).intersection(p)
    edge = p.difference(p.buffer(-46, join_style=2)); line = lambda q, w: q.buffer(w, 12).difference(q); field = p.difference(U([drive.buffer(9), edge.buffer(7, join_style=2), path.buffer(7, join_style=2)]))
    dark = p.difference(U([drive, edge, path, field])); drive = drive.difference(U([ring, edge, path])); edge = edge.difference(path); hole = Point(F).buffer(149, 12)
    for q, m, s in ((field, "calcada", 1.5), (drive, "cobble", 1.), (edge, "flags", 1.), (path, "marble", 1.), (ring.difference(hole).intersection(p), "marble_sea", 1.), (dark, "granite", 1.)): [k.floor(shapely.affinity.translate(c, 37, 41), 0, m, scale=s, up=1.6) for c in house.tiles(shapely.affinity.translate(q, -37, -41))]        # cut at other places than the lawn
    for q in ((-49.7, 1023.7, 129.7, 1040.5), (1000.3, 1020.3, 1099.7, 1040.5), (1483.7, 1400.3, 1499.7, 1559.7)): k.floor(q, 0, "marble_sea", up=1.5)        # thresholds: in the doors of lobby, bar and cinema the lawn looked through
def garden(k):
    """palms, lamps, fountain, beds along the walls, and what people left behind"""
    k.prop("mi_front_fountain", 330, 1640, .6, 0); k.lamp(330, 1640, 60, 500, 420, "190 255 240")
    for i, (x, y) in enumerate(((-300, 1180), (420, 1180), (760, 1160), (-460, 1500))): k.lathe(x, y, 1, [(27, 0), (29, 2), (29, 5), (26, 7), (27, 21), (30.5, 23), (30.5, 27), (25, 27), (24, 23)], "marble", 24); k.prop("models/props_foliage/tree_palm_dust", x, y, 20, 70 * i, .62 + .04 * (i % 3))
    for x, y in ((-200, 1400), (700, 1420), (40, 1900), (980, 1800)): k.prop("mi_front_lantern", x, y, .8, 35); k.box((x - 11, y - 11, 0), (x + 11, y + 11, 150), CLIP, solid=True); k.lamp(x, y, 178, 1400, 700)
    beds(k); story(k)
V_ = "models/"; HEDGE, AGAVE, HOSTA, CLIMB, PINK = V_ + "de_overpass/foliage/hedge/hedge_128a_low", V_ + "props/de_dust/hr_dust/foliage/agave_plant_02", V_ + "cs_italy/foliage/hosta/hosta_plant_1", V_ + "anubis/foliage/ivy02a_flowers01", V_ + "props_foliage/urban_bush02"
def bed(k, a, b, deep=36):
    """flower bed along a wall, from a to b with the wall on the right hand: kerb, earth, a cut hedge at the wall, other plants in front. People walk through it"""
    l = math.dist(a, b); f = (*a, (b[0] - a[0]) / l, (b[1] - a[1]) / l); t = math.degrees(math.atan2(f[3], f[2])); w = lambda s0, d0, s1, d1: Polygon([k.on(f, s, d, 0)[:2] for s, d in ((s0, d0), (s1, d0), (s1, d1), (s0, d1))]); R = k.R
    k.slab(w(.5, .5, l - .5, deep), .2, 8, W_); k.slab(w(5, 3.4, l - 5, deep - 5), 7, 8.8, "earth"); n = max(1, round((l - 10) / 58)); q = (l - 10) / n / 77 * .5 * 2
    for i in range(n): k.prop(HEDGE, *k.on(f, 5 + (l - 10) * (i + .5) / n, 12, 0)[:2], 8, t + 180 * (i % 2), .39)
    for i in range(max(1, round(l / 74))): s = 5 + (l - 10) * (i + .5) / max(1, round(l / 74)) + R.uniform(-9, 9); k.prop((AGAVE, HOSTA, PINK)[i % 3], *k.on(f, s, 30.5, 0)[:2], 8.4, R.uniform(0, 360), (.42, .62, .24)[i % 3])
def beds(k):
    y = 1040.3
    for a, b in ((-234, -534), (980, 232), (1300, 1126)): bed(k, (b, y), (a, y)) if a > b else bed(k, (a, y), (b, y))
    for a, b in ((330, 1268), (1692, 2120)): bed(k, (1483.7, a), (1483.7, b))
def story(k):
    """the last guests left their luggage, a car nobody came for, two glasses on the rim of the fountain"""
    k.prop("treasure_chest", -196, 1056, .9, 90); k.prop("vintage_suitcase", -150, 1051, .9, 84); k.prop("vintage_suitcase", -192, 1057, 25, 97, .8); k.prop("covered_car", -502, 1158, 1, 90, .96)
    k.prop("brass_goblets", 330 - 99, 1640 + 99, 28.6, 40, .8)
def plan(k):
    k.gray.TEXT[:] = [t for t in k.gray.TEXT if t[:3] not in (("BAR", 1050, 1042), ("CINEMA", 1482, 1480))]        # both have their own boards here
    k.hide(-121, 1041, 201, 1292, -1, 170); k.hide(1399, 1369, 1485, 1591, 157, 173); k.hide(170, 1480, 490, 1800, -1, 100); k.hide_text("HOTEL"); [k.hide(x - 70, y - 70, x + 70, y + 70, -1, 260) for x, y in ((-300, 1180), (420, 1180), (760, 1160), (-460, 1500))]; [k.hide(x - 14, y - 14, x + 14, y + 14, -1, 160) for x, y in ((-200, 1400), (700, 1420), (40, 1900), (980, 1800))]; k.dark.append((rect(-560, 1100, 1330, 2200), 120, 300))
def build(k):
    FRAMES.clear()
    for make in (main_house, tower, wing, baths, palm_house, small_houses, salon, cinema, canopy, court, garden): make(k)
