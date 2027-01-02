"""The inside of the four halls in the north: RAILWAY STATION, SHOOTING CLUB, CARNIVAL HALL, SNAKE HOUSE. Every hall: first its roof (the big shape), then the ONE thing, then walls and floor.
The middle of each hall stays free for its game (GAMES in ../layout.py): nothing solid there, and nothing above the floor lower than the game is high. Everything solid stands at the walls."""
import math, os, random, sys
from shapely.geometry import LineString, Point, Polygon, box as rect
from shapely.ops import unary_union as U
from kit import NODRAW, CLIP, arc, unit, cross, dot
from house import wall_frame
BOX = ((-5600, -1100, -20), (3960, 7000, 740))
VIEWS = {"station": (-460, 3430, 64, 2, 176), "station_train": (-1180, 3560, 64, -1, 156), "station_west": (-2500, 3250, 64, -6, 172), "station_south": (-2900, 3960, 64, 0, 300),
    "club_east": (2300, 3650, 64, -2, 358), "club_west": (1100, 3150, 64, -4, 158), "club": (60, 3430, 64, -3, 10),
    "carnival": (1040, 4800, 64, -6, 128), "carnival_west": (600, 5300, 64, -8, 168), "carnival_south": (-900, 6500, 64, -4, 290), "snakes": (-3190, 300, 64, -3, 184), "snakes_up": (-4200, 700, 64, -32, 240), "snakes_floor": (-3700, 150, 420, 42, 180)}
STYLES = {
    "RAILWAY STATION": dict(floor="terrazzo", wall="ivory", dado=("tile_sea", 76), rail="white", skirt="marble_sea", cornice=None, ceiling="white", casing="white"),
    "SHOOTING CLUB": dict(floor="planks", floor_turn=90, wall="ivory", dado=("panel_walnut", 84), fit=72, rail="walnut", skirt="walnut", cornice=None, ceiling="planks", casing="walnut", plain=False),
    "CARNIVAL HALL": dict(floor="planks_white", wall="ivory", dado=("planks_sea", 110), rail="white", skirt="sea", cornice=None, ceiling="ivory", casing="white"),
    "SNAKE HOUSE": dict(floor="mosaic", wall="tile_mid", dado=None, skirt="marble_sea", cornice=None, ceiling="white", casing="white", plain=False)}
LIT = set(STYLES)
FINE = ["people run through iron_white",        # the ribs of the snake house begin 282 above its floor (the check measures from a floor of the hotel at 176)
    "people run through halls_halls_arm", "people run through halls_halls_sun",        # lamps and sun, 176 and more above the floor
    "people run through marble_sea (22 x 22 x 22)",        # the foot of a rib, flat on the wall: nobody shall get stuck on it
    "FLICKERS: walnut and seamid, 20 ", "FLICKERS: marble_black and mosaic_sea, 25 ", "FLICKERS: iron_sea and white, 106 ", "FLICKERS: iron_sea and white, 40 ", "FLICKERS: white and iron_white, 22 ",        # measured: 3 to 16 units apart. The check compares sloped faces with slightly different directions by their distance to the middle of the map
    '"OLD BATHS"', '"LIFT"', '"RECEPTION"', '"HOTEL MIRAGEM"', '"HOTEL  MIRAGEM"', '"CABINS"', '"BIG BELL"']        # words of the hotel, seen through my big box
MATERIALS = {        # daylight behind glass (the roofs of these halls are solid), and the cloth of a tent with the sun on it
    "halls_day": dict(draw="flat", color="#dcecea", glow=.62), "halls_dusk": dict(draw="flat", color="#cfe3da", glow=.4),
    "halls_tent_ivory": dict(src="hessian_230", color="#f3e7cd", units=40, px=512, rough=(1, 0), contrast=.5, glow=.18), "halls_tent_coral": dict(src="hessian_230", color="#d2593f", units=40, px=512, rough=(1, 0), contrast=.5, glow=.18)}
DAYLIGHT, WARM = "255 244 226", "255 214 160"; SOLID_CLIP = CLIP
# ================================================================ tools
def whole(faces, weld):
    """the same test as meshgen.mesh, at once: the kit wants to know now that a shape touches itself, not when the big mesh is made"""
    near, V, half = {}, [], {}
    def vid(p):
        c = [math.floor(x / .05) for x in p]
        for j in (j for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1) for j in near.get((c[0] + x, c[1] + y, c[2] + z), ())):
            if max(abs(a - b) for a, b in zip(p, V[j])) < weld: return j
        V.append(p); near.setdefault(tuple(c), []).append(len(V) - 1); return len(V) - 1
    for n, pts, *_ in faces:
        q = list(pts); N = [0, 0, 0]
        for a, b in zip(q, q[1:] + q[:1]): v = cross(a, b); N = [x + y for x, y in zip(N, v)]
        q = q[::-1] if dot(N, n) < 0 else q; L = [vid(x) for x in q]; L = [a for a, b in zip(L, L[-1:] + L[:-1]) if a != b]
        if len(L) < 3: continue
        for e in zip(L, L[1:] + L[:1]):
            if e in half: raise ValueError("edge used twice in the same direction")
            half[e] = 1
    if any((b, a) not in half for a, b in half): raise ValueError("mesh is not closed")
class together:
    """many small things of one material that stand near each other become ONE mesh (a hall has thousands of bars, books and bulbs). check_place.py (and HALLS_SPLIT=1) gets every part alone: a merged mesh would hide what floats, and its big box looks like something people walk through"""
    def __init__(self, k, cell=1300): self.k, self.cell, self.L = k, cell, {}
    def __enter__(self): self.old = self.k.mesh; self.k.mesh = self.old if os.environ.get("HALLS_SPLIT") or "check_place" in sys.argv[0] else self.mesh
    def mesh(self, faces, materials, solid=False, smooth=None, weld=.01):
        if solid not in (False, None, "none"): return self.old(faces, materials, solid, smooth, weld)
        p = [q for f in faces for q in f[1]]
        if self.k.far(p): return None
        if len(faces) > 900: return self.old(faces, materials, solid, smooth, weld)
        whole(faces, weld); self.L.setdefault((tuple(materials), smooth, weld, *[int((min(q[i] for q in p) + max(q[i] for q in p)) / 2 // self.cell) for i in (0, 1)]), []).append(faces); return -1
    def flush(self, parts, key):
        try: self.old([f for q in parts for f in q], list(key[0]), False, key[1], key[2])
        except ValueError:        # two of them touch in an edge: halves
            if len(parts) == 1: raise
            self.flush(parts[::2], key); self.flush(parts[1::2], key)
    def __exit__(self, *e):
        self.k.mesh = self.old
        if e[0] is None:
            for key, P in self.L.items():
                n = 0; now = []
                for q in P:
                    now.append(q); n += len(q)
                    if n > 2500: self.flush(now, key); now, n = [], 0
                if now: self.flush(now, key)
def skin(k, A, B, mat, grain=(1, 0, 0), smooth=.8, back=NODRAW):
    """a curved sheet: A, B = grids of points [i][j], A is the side people see, B the back of it"""
    F = []; n, m = len(A) - 1, len(A[0]) - 1; mid = lambda w: tuple(sum(p[i] for p in w) / len(w) for i in range(3)); run = [0]
    for j in range(m): run.append(run[-1] + math.dist(A[0][j], A[0][j + 1]))
    def tri(w, to, s, j=0):
        for t in ((w[0], w[1], w[2]), (w[0], w[2], w[3])):
            v = cross(tuple(b - a for a, b in zip(t[0], t[1])), tuple(b - a for a, b in zip(t[0], t[2])))
            if dot(v, v) < 1e-4: continue
            v = unit(v); v = tuple(-x for x in v) if dot(v, to) < 0 else v
            if s: F.append((v, list(t), s)); continue
            g = unit(tuple(a - v[i] * dot(grain, v) for i, a in enumerate(grain))); q = unit(cross(g, v)); e = A[0][j]; e2 = A[0][j + 1]; q = tuple(-x for x in q) if dot(q, tuple(b - a for a, b in zip(e, e2))) < 0 else q; W, H = k.units(mat); F.append((v, list(t), 0, ((*g, 0), (*q, run[j] - dot(q, e)), W, H)))
    for i in range(n):
        for j in range(m):
            a = [A[i][j], A[i + 1][j], A[i + 1][j + 1], A[i][j + 1]]; b = [B[i][j], B[i + 1][j], B[i + 1][j + 1], B[i][j + 1]]; d = tuple(x - y for x, y in zip(mid(a), mid(b))); tri(a, d, 0, j); tri(b, tuple(-x for x in d), 1)
    c = mid([A[0][0], A[n][m], A[0][m], A[n][0]])
    for L, out in (([(i, 0) for i in range(n + 1)], (0, -1)), ([(i, m) for i in range(n + 1)], (0, 1)), ([(0, j) for j in range(m + 1)], (-1, 0)), ([(n, j) for j in range(m + 1)], (1, 0))):
        for (i, j), (x, y) in zip(L, L[1:]): w = [A[i][j], A[x][y], B[x][y], B[i][j]]; o = (i - out[0], j - out[1]); tri(w, tuple(a - b for a, b in zip(A[i][j], A[o[0]][o[1]])), 1)
    return k.mesh(F, [mat, back], False, smooth)
def super_(c, half, z0, rise, n, N=32, a0=0., a1=1.):
    """a basket arch (between an ellipse and a box): [(s, z)], a0 to a1 = the part of it, 0 = left foot, 1 = right foot"""
    out = []
    for i in range(N + 1): a = math.pi * (a0 + (a1 - a0) * i / N); co, si = math.cos(a), max(0, math.sin(a)); out.append((c - half * math.copysign(abs(co) ** (2 / n), co), z0 + rise * si ** (2 / n)))
    return out
def at_len(P, t):
    """points of a line at equal steps"""
    L = LineString(P); return [L.interpolate(v, True).coords[0] for v in t]
def girder(k, x, line, mat, deep=34, wide=12, step=48, chord=7, web=2.6, base=-1e9, f=None, upto=1e5):
    """an iron arch of two bands with a zigzag between them, one mesh. line = its upper edge [(s, z)], it stands across the hall at x"""
    f = f or (x, 0, 0, 1); P = Polygon([*line, (line[-1][0], line[-1][1] - 400), (line[0][0], line[0][1] - 400)]).buffer(0); ins = lambda d: P.buffer(-d, join_style=2); keep = rect(-1e5, max(base, min(q[1] for q in line)), upto, 1e5)
    a = P.difference(ins(chord)); b = ins(deep - chord * .8).difference(ins(deep)); up = LineString(line); n = max(4, int(up.length / step / 2) * 2); lo = ins(deep - chord * .5).exterior; W = []
    for i in range(n + 1): p = up.interpolate(i / n, True); W.append((p.x, p.y) if i % 2 == 0 else lo.interpolate(lo.project(p)).coords[0])
    z = LineString(W).buffer(web, cap_style=2).intersection(P).difference(ins(deep - chord * .4)); k.plate(f, U([a, b, z]).intersection(keep).simplify(.25), -wide / 2, wide / 2, mat)
def window(k, f, a, b, z0, spring, top, mat="iron_sea", glass="halls_day", nx=3, nz=3, frame="white", w=9, fan=True, d=0.):
    """a false window with daylight behind it: pane, one net of bars, a frame with sill"""
    m, r = (a + b) / 2, (b - a) / 2; head = [(m + r * math.cos(math.pi * i / 16), spring + (top - spring) * math.sin(math.pi * i / 16)) for i in range(17)]; P = Polygon([(a, z0), (b, z0), *head]).buffer(0); k.plate(f, P, d + .2, d + 1, glass, wall=True); B = []
    for i in range(1, nx): s = a + (b - a) * i / nx; B.append(LineString([(s, z0), (s, spring if fan else top)]).buffer(1.3, cap_style=2, join_style=2))
    for i in range(1, nz + 1): z = z0 + (spring - z0) * i / nz; B.append(LineString([(a, z), (b, z)]).buffer(2.2 if i == nz else 1.2, cap_style=2, join_style=2))
    if fan:
        q = .42; B.append(Polygon([(m + r * q * math.cos(math.pi * i / 12), spring + (top - spring) * q * math.sin(math.pi * i / 12)) for i in range(13)]).exterior.buffer(1.3, cap_style=2, join_style=2))
        for i in range(1, 6): c, s = math.cos(math.pi * i / 6), math.sin(math.pi * i / 6); B.append(LineString([(m + r * q * c, spring + (top - spring) * q * s), (m + r * 1.1 * c, spring + (top - spring) * 1.1 * s)]).buffer(1.3, cap_style=2, join_style=2))
    k.plate(f, U([*B, P.exterior.buffer(3, join_style=2)]).intersection(P.buffer(.6) if frame else P).simplify(.15), d + 1, d + 3.4, mat)
    if frame: k.plate(f, P.buffer(w, join_style=1).difference(P).intersection(rect(a - 99, z0, b + 99, top + 99)), d, d + 4.5, frame); k.box_on(f, a - w - 4, b + w + 4, 0, d + 8, z0 - 6, z0 - .1, frame)
def clock(k, f, s, z, r, d=0., time=(10, 8), ring="brass", face="porcelain"):
    """a big clock on a wall"""
    C = lambda q, n=48: Point(s, z).buffer(q, n // 4); k.plate(f, C(r * 1.16), d, d + 5, "walnut_dark"); k.plate(f, C(r * 1.13).difference(C(r)), d + 5, d + 9, ring); k.plate(f, C(r), d + 5, d + 6, face)
    way = lambda a, q: (s - q * math.sin(a), z + q * math.cos(a)); T = [LineString([way(math.pi * i / 30, r * (.9 if i % 5 else .78)), way(math.pi * i / 30, r * .95)]).buffer(r * (.006 if i % 5 else .022), cap_style=2) for i in range(60)]; k.plate(f, U([*T, C(r * .71).difference(C(r * .695))]), d + 6, d + 6.8, "ink")
    h, m = math.pi * 2 * (time[0] + time[1] / 60) / 12, math.pi * 2 * time[1] / 60; k.plate(f, Polygon([way(h + .9, r * .05), way(h + .06, r * .42), way(h, r * .55), way(h - .06, r * .42), way(h - .9, r * .05), way(h + math.pi, r * .12)]), d + 7.2, d + 8.2, "ink"); k.plate(f, Polygon([way(m + 1, r * .035), way(m + .025, r * .7), way(m, r * .88), way(m - .025, r * .7), way(m - 1, r * .035), way(m + math.pi, r * .2)]), d + 8.6, d + 9.6, "ink"); k.plate(f, C(r * .06), d + 5.5, d + 11, ring)
def frame_of(k, name):
    """the four walls of a hall: south, east, north, west. s runs from the left corner (seen from outside: against the clock), so south = west > east"""
    x0, y0, x1, y1 = k.space(name)["p"].bounds; return dict(s=(x0, y0, 1, 0), e=(x1, y0, 0, 1), n=(x1, y1, -1, 0), w=(x0, y1, 0, -1))
# ================================================================ RAILWAY STATION. The last train to Rio still waits since the bridge fell, its lamps are burning. THE ONE THING: the sea green engine with its three coaches under the iron roof
SX0, SX1, SY0, SY1 = -4000, -400, 2700, 4300; SB = [-3820 + 1100 / 3 * i for i in range(10)]; RAILS_Y = 4231; S_ARCH = dict(c=3500, half=798, z0=250, rise=243, n=2.5)
def station(k):
    W = frame_of(k, "RAILWAY STATION"); line = super_(**S_ARCH, N=36); doors_s = ((-3400, -3140), (-2300, -2040), (-1200, -940))
    # ---- the roof: iron arches, daylight in the middle, white boards at both sides
    for x in SB: girder(k, x, line, "iron_sea")
    X = [SX0 + .5, *SB, SX1 - .5]
    for a0, a1, mat, N in ((0, .2, "planks_white", 8), (.2, .8, "halls_day", 16), (.8, 1, "planks_white", 8)):
        I = super_(**S_ARCH, N=N, a0=a0, a1=a1); O = [(s, z + (6 if .1 < (a0 + a1) / 2 < .9 and mat == "halls_day" else 0)) for s, z in I]
        for p, q in ((SX0 + .3, -2780), (-2780, -1560), (-1560, SX1 - .3)): skin(k, [[(x, s, z) for s, z in I] for x in (p, q)], [[(x, s + (-3 if s < 3000 else 3 if s > 4000 else 0), min(499.5, z + 4)) for s, z in I] for x in (p, q)], mat)
    for s, z in at_len(line, [.07, .14, .215, .29, .36, .43, .5, .57, .64, .71, .785, .86, .93]): big = abs(s - 3500) in (0,) or abs(z - 400) < 30; k.box((SX0 + 1, s - 3, z - 13), (SX1 - 1, s + 3, z - 4), "iron_sea")
    glass = super_(**S_ARCH, N=14, a0=.2, a1=.8)
    for a, b in zip(X, X[1:]):        # thin bars between the arches
        n = max(1, round((b - a) / 92))
        for i in range(1, n): x = a + (b - a) * i / n; k.sweep([(x, s, z) for s, z in glass], [(-1.5, -4), (1.5, -4), (1.5, 0), (-1.5, 0)], "iron_sea", (0, 0, 1)) if False else k.tube([(x, s, z - 2) for s, z in glass], 1.5, "iron_sea", 4)
    for i, x in enumerate(SB):        # feet of the arches: pilasters, and brackets with a curl where a door is in the way
        for side, f, s, y in (("s", W["s"], x - SX0, 1), ("n", W["n"], SX1 - x, -1)):
            shut = any(a - 24 < x < b + 24 for a, b in (doors_s if side == "s" else ((-1500, -1240),)))
            k.plate(f, rect(s - 20, 0 if not shut else 196, s + 20, 232), .1, 9, "white"); k.box_on(f, s - 27, s + 27, .1, 15, 232, 246, "white"); k.box_on(f, s - 23, s + 23, .1, 12, 224, 232.3, "brass")
            if not shut: k.box_on(f, s - 24, s + 24, .1, 11.5, 0, 22, "marble_sea"); k.box_on(f, s - 13, s + 13, 9, 10.2, 96, 214, "seamid")
    # ---- windows between them
    for a, b in zip(X, X[1:]):
        m = (a + b) / 2
        if b - a < 300: continue
        for f, s, doors in ((W["s"], m - SX0, doors_s), (W["n"], SX1 - m, ((-1500, -1240),))):
            if any(p < m + 90 and q > m - 90 for p, q in doors): continue
            window(k, f, s - 92, s + 92, 104, 176, 236, nx=4, nz=2, w=8)
    # ---- the two ends: a fan of glass over the whole hall, the clock in the west
    for key, c in (("w", 800), ("e", 800)):
        f = W[key]; r = 560; z0 = 238; P = Polygon([(c - r, z0), (c + r, z0), *super_(c, r, z0, 205, 2.3, 32)[::-1]]).buffer(0); k.plate(f, P, .2, 1, "halls_day", wall=True); hub = (c, z0 - 120); B = [P.exterior.buffer(5)]
        B += [LineString([hub, (hub[0] + 900 * math.cos(math.pi * i / 20), hub[1] + 900 * math.sin(math.pi * i / 20))]).buffer(3 if i % 2 else 1.6) for i in range(1, 20)]; B += [Polygon([(c - r * q, z0 - 5), (c + r * q, z0 - 5), *super_(c, r * q, z0, 205 * q, 2.3, 32)[::-1]]).exterior.buffer(2.4) for q in (.72, .42)]
        k.plate(f, U(B).intersection(P.buffer(.6)), 1, 5.6, "iron_sea"); k.plate(f, P.buffer(13).difference(P), .1, 6, "white"); k.box_on(f, c - r - 24, c + r + 24, .1, 14, z0 - 16, z0 - .2, "white"); k.box_on(f, c - r - 18, c + r + 18, .1, 9, z0 - 26, z0 - 16, "white")
    clock(k, W["w"], 800, 330, 92, 6, (10, 8))
    # ---- the floor: a platform between two old tracks that were paved over, and the real track with its bed
    bed = rect(SX0 + 1, 4166, -1560, SY1 - 1); k.floor(bed, 0, "pebbles", up=1.5); k.many([((x, 4184, 1.6), (x + 15, 4278, 4.6)) for x in range(-3980, -1580, 42)], "planks_old")
    for y in (RAILS_Y - 29, RAILS_Y + 29): k.sweep([(SX0 + 2, y, 4.6), (-1590, y, 4.6)], [(-3, 0), (3, 0), (.8, 1.4), (.8, 3.4), (1.6, 4.2), (1.6, 5.8), (-1.6, 5.8), (-1.6, 4.2), (-.8, 3.4), (-.8, 1.4)], "steel", smooth=None)
    k.box((SX0 + 1, 4152, .1), (-1560, 4166, 2.6), "marble"); k.floor((SX0 + 1, 4136, SX1 - 1, 4146), 0, "coral", up=1.3)
    for y in (3190, 3810):
        k.floor((SX0 + 1, y - 62, SX1 - 1, y + 62), 0, "cobble", up=1.5)
        for s in (-32, 32): k.box((SX0 + 1, y + s - 5, .1), (SX1 - 1, y + s + 5, 1.7), "slate_floor"); k.box((SX0 + 1, y + s - 2, .1), (SX1 - 1, y + s + 2, 2.1), "steel")
        for s in (-74, 74): k.floor((SX0 + 1, y + s - 7, SX1 - 1, y + s + 7), 0, "marble_sea", up=1.4)
    for x0, x1 in ((-3880, -520),): ring = rect(x0, 3300, x1, 3700); k.floor(ring.difference(ring.buffer(-34, join_style=2)), 0, "checker_sea", up=1.3)
    # ---- the train
    k.prop("mi_halls_engine", -1845, RAILS_Y, 10.4, 0); [k.prop("mi_halls_coach" if i != 1 else "mi_halls_coach_red", x, RAILS_Y, 10.4, 0) for i, x in enumerate((-2355, -2850, -3345))]
    for x in SB[:-1]: k.floor((x - 9, 3336, x + 9, 3664), 0, "marble_sea", up=1.25)        # the rhythm of the roof again on the floor
    k.box((-1606, 4190, .1), (-1590, 4272, 8), "iron", .5); [k.box((-1604, y - 5, 8), (-1594, y + 5, 44), "iron", .6) for y in (4202, 4260)]; k.box((-1612, 4186, 28), (-1603.5, 4276, 46), "iron_coral", 1); k.box((-1614, 4186, .1), (-1588, 4276, 47), CLIP, solid=True)        # end of the track
    # ---- ticket office below the clock
    f = W["w"]; k.plate(f, rect(560, .2, 1040, 40), 0, 44, "panel_walnut", "walnut", solid=True, fit=(60, 40), at=(-560, 40)); k.plate(f, rect(554, 40, 1046, 44), 0, 50, "marble", solid=True); G = [(600 + 100 * i, 680 + 100 * i) for i in range(5)] and [(590, 680), (710, 800), (800 + 0, 890), (920, 1010)]
    O = [Polygon([(a, 50), (b, 50), *[((a + b) / 2 + 45 * (b - a) / 90 * math.cos(math.pi * i / 12), 104 + 30 * math.sin(math.pi * i / 12)) for i in range(13)]]).buffer(0) for a, b in ((582, 672), (696, 786), (814, 904), (928, 1018))]; k.plate(f, rect(560, 44, 1040, 158).difference(U(O)), 20, 27, "walnut"); k.plate(f, rect(561, 44.2, 1039, 157), .2, 1.2, "lit_soft", wall=True); k.box((SX0, 3259, 44), (SX0 + 26, 3741, 160), CLIP, solid=True)
    for o in O: x0, z0, x1, z1 = o.bounds; k.plate(f, U([o.exterior.buffer(1.6), *[LineString([(x0 + (x1 - x0) * i / 9, 60), (x0 + (x1 - x0) * i / 9, 160)]).buffer(.5) for i in range(1, 9)], LineString([(x0, 60), (x1, 60)]).buffer(1), LineString([(x0, 104), (x1, 104)]).buffer(1)]).intersection(o), 21, 24, "brass"); k.plate(f, o.buffer(3).difference(o.buffer(.1)), 27, 28.5, "brass")
    for s in (560, 1040): k.box_on(f, s - 6, s + 6, .2, 31, 44, 158, "walnut")
    k.box_on(f, 550, 1050, .2, 36, 158, 184, "walnut"); k.box_on(f, 544, 1056, .2, 42, 184, 190, "walnut"); k.box_on(f, 575, 1025, 36, 37, 161, 181, "sea"); k.text("BILHETES    TICKETS", SX0 + 38, 3500, 171, 0, 20)
    # ---- departures: no train goes any more
    f = W["e"]; k.plate(f, rect(150, 92, 470, 204), .2, 5, "walnut"); k.plate(f, rect(158, 100, 462, 178), 5, 6, "black"); [k.box_on(f, 158, 462, 6, 7, 100 + 15.6 * i - .4, 100 + 15.6 * i + .4, "brass") for i in range(1, 5)]; k.box_on(f, 144, 476, .2, 8, 204, 209, "walnut"); k.text("PARTIDAS   DEPARTURES", SX1 - 6.5, 3010, 191, 180, 18)
    for i, (a, b, c) in enumerate((("21:40", "PETROPOLIS", "LEFT"), ("22:10", "RIO DE JANEIRO", "DELAYED"), ("23:05", "SAO PAULO", "CANCELLED"), ("00:20", "OURO PRETO", "CANCELLED"), ("06:00", "MIRAGEM", "NO BRIDGE"))): z = 170.4 - 15.6 * i; [k.text(w, SX1 - 7.2, y, z, 180, 13, "240 226 190 255" if w != c or i == 0 else "240 130 96 255") for w, y in ((a, 3138), (b, 3026), (c, 2910))]
    for i, (s, kind) in enumerate(((1010, 0), (1130, 1), (1250, 2))): poster(k, f, s, 92, 92, 116, kind)
    # ---- on the south side people waited
    for m in (-3637, -2903, -2537, -1803, -1437): k.prop("mi_halls_bench", m + random.Random(m).uniform(-6, 6), SY0 + 4, 0, 90)
    k.prop("mi_halls_trolley", -2720 + 62, SY0 + 27, 0, 83) if False else None; k.prop("mi_halls_trolley", -3690, 4250 - 1400, 0, 0) if False else None; k.prop("mi_halls_trolley", -430, 4090, 0, 176); k.prop("mi_halls_trolley", -3965, 2960, 0, 4)
    kiosk(k, W["s"], -860 - SX0, -552 - SX0)
    for a, b, f, s in ((-3270, 0, W["s"], 730), (-2170, 0, W["s"], 1830), (-1070, 0, W["s"], 2930), (0, 0, W["n"], 970)): k.plate(f, rect(s - 84, 200, s + 84, 228), .1, 4, "walnut"); k.plate(f, rect(s - 80, 204, s + 80, 224), 4, 5, "sea"); x, y, _ = k.on(f, s, 6, 0); k.text("MIRAGEM" if f is W["n"] else "HOTEL", x, y, 214, 90 if f is W["s"] else 270, 19, "239 228 204 255")
    # ---- lamps: globes on the pilasters, every second one gives light. The daylight comes from the glass
    for i, x in enumerate(SB):
        for key, y, yaw in (("s", SY0 + 9, 90), ("n", SY1 - 9, 270)):
            if key == "n" and i == 7 or (key == "n" and x < -2000 and i % 2): continue
            k.prop("mi_halls_arm", x, y, 168 if not any(a - 24 < x < b + 24 for a, b in doors_s) else 210, yaw)
            if i % 3 == 1 and key == "s": k.lamp(x, y + 24, 152, 420, 420, WARM)
    for x in (-3600, -2900, -2200, -1500, -800): k.lamp(x, 3500, 474, 3000, 1900, DAYLIGHT)
    k.lamp(-1672, RAILS_Y, 140, 500, 420, WARM)
def poster(k, f, s, z, w, h, kind):
    """a travel poster in a walnut frame, painted in flat colors: 0 the lake with the rock, 1 the hotel in the sun, 2 the cable car"""
    a, b = s - w / 2, s + w / 2; c = rect(a, z, b, z + h); k.plate(f, rect(a - 4, z - 4, b + 4, z + h + 4), .1, 2, "walnut"); L = lambda p, d, m: k.plate(f, p.intersection(c.buffer((2.4 - d) * .65, join_style=2)), .6, d, m)
    hill = lambda x, r, q, z0: Polygon([(x - r * 1.3, z0), *[(x - r * math.copysign(abs(math.cos(t)) ** .7, math.cos(t)), z0 + q * math.sin(t) ** .8) for t in [math.pi * i / 20 for i in range(21)]], (x + r * 1.3, z0)]).buffer(0); z1 = z + 20
    L(c, 2.4, ("sealight", "ochre", "rose")[kind]); L(Point(s + w * (.2, -.18, 0)[kind], z + h * .74).buffer(w * (.13, .2, .3)[kind]), 2.8, ("gilded", "coral", "ivory")[kind]); L(hill(s + w * .3, w * .34, h * .4, z1 - 1), 3.2, "seamid"); L(hill(s - w * .2, w * .25, h * .58, z1 - .5), 3.6, "sea")
    if kind == 2: L(LineString([(a, z + h * .5), (b, z + h * .86)]).buffer(.7), 4, "ink"); L(rect(s + 4, z + h * .48, s + 26, z + h * .6).buffer(2), 4.4, "coral"); L(rect(s + 14, z + h * .6, s + 15.5, z + h * .71), 4.2, "ink")
    if kind == 1: L(U([rect(a + 12, z1, b - 12, z1 + 26), rect(s - 10, z1, s + 10, z1 + 42), Polygon([(s - 14, z1 + 42), (s + 14, z1 + 42), (s, z1 + 54)])]), 4.2, "ivory"); L(U([rect(a + 17 + 9 * i, z1 + 8, a + 21 + 9 * i, z1 + 18) for i in range(7)]), 4.6, "sea")
    L(rect(a, z, b, z1 + 2), 5, ("sea", "coral", "sea")[kind]); x, y, _ = k.on(f, s, 6, 0); k.text(("MIRAGEM", "GRANDE HOTEL", "SUGARLOAF")[kind], x, y, z + 11, round(math.degrees(math.atan2(f[2], -f[3]))) % 360, (16, 11, 13)[kind], "239 228 204 255")
def awning(k, f, a, b, z, out, drop=26, mats=("coral", "ivory"), n=10, d0=0.):
    """a striped awning on a wall: every stripe with its hanging scallop"""
    w = (b - a) / n; th = 1.6; L = math.hypot(out, drop)
    for m in (0, 1):
        F = []
        for i in range(m, n, 2):
            s0, s1 = a + w * i + .05, a + w * (i + 1) - .05; A = [k.on(f, s, d, h) for s, d, h in ((s0, d0, z), (s1, d0, z), (s1, d0 + out, z - drop), (s0, d0 + out, z - drop))]; k.mesh(prism(k, A, (0, 0, -th), mats[m]), [mats[m]]); g = [k.on(f, s, d0 + out - 1, h)[:3] for s, h in [(s0, z - drop - .6), (s1, z - drop - .6), *[((s0 + s1) / 2 + (s1 - s0) / 2 * math.cos(math.pi * j / 8), z - drop - 9 - 5 * math.sin(math.pi * j / 8)) for j in range(9)]]]
            k.plate(f, Polygon([(s0, z - drop - .4), *[((s0 + s1) / 2 - (s1 - s0) / 2 * math.cos(math.pi * j / 8), z - drop - 8 - 5 * math.sin(math.pi * j / 8)) for j in range(9)], (s1, z - drop - .4)]), d0 + out - 1.4, d0 + out, mats[m])
def prism(k, A, v, mat):
    """a flat quad A made thick along v"""
    B = [tuple(a + b for a, b in zip(p, v)) for p in A]; n = unit(cross(tuple(b - a for a, b in zip(A[0], A[1])), tuple(b - a for a, b in zip(A[0], A[2])))); n = n if dot(n, v) < 0 else tuple(-x for x in n); F = [(n, A, 0, k.uv(n, mat, A[0])), (tuple(-x for x in n), B, 0, k.uv(tuple(-x for x in n), mat, A[0]))]; c = [sum(p[i] for p in A + B) / 8 for i in range(3)]
    for i in range(4): w = [A[i], A[(i + 1) % 4], B[(i + 1) % 4], B[i]]; m = unit(cross(tuple(b - a for a, b in zip(w[0], w[1])), tuple(b - a for a, b in zip(w[0], w[2])))); o = [sum(p[j] for p in w) / 4 - c[j] for j in range(3)]; m = m if dot(m, o) > 0 else tuple(-x for x in m); F.append((m, w, 0, k.uv(m, mat, w[0])))
    return F
def kiosk(k, f, a, b):
    """papers, coffee and sweets, left in a hurry. 88 deep, against the wall"""
    y = f[1]; X = lambda s: f[0] + s; k.plate(f, rect(a, .2, b, 40), 0, 84, "panel_sea", "sea", fit=((b - a) / 5, 40), at=(-a, 40), solid=True); k.plate(f, rect(a - 4, 40, b + 4, 43.5), 0, 90, "walnut", solid=True); k.box((X(a), y, 43), (X(b), y + 80, 156), CLIP, solid=True); k.plate(f, rect(a + 1, 43.6, b - 1, 148), .3, 5, "planks_white")
    for s in (a + 4, b - 4): k.box_on(f, s - 3.5, s + 3.5, 74, 81, 43.5, 150, "sea"); k.box_on(f, s - 2.5, s + 2.5, 5, 74, 140, 148, "sea"); k.box_on(f, s - 2.5, s + 2.5, 5, 9, 43.5, 140, "sea")
    k.box_on(f, a - 2, b + 2, .3, 84, 148, 156, "sea"); awning(k, f, a - 14, b + 14, 176, 104, 30); [k.plate(f, Polygon([(s, 156), (s + 2, 156), (s + 2, 174), (s, 174)]), 1, 20, "sea") for s in (a + 2, b - 4)]; k.box_on(f, a - 14, b + 14, .2, 2.6, 170, 180, "sea"); k.box_on(f, a + 50, b - 50, 84, 86, 149, 155.6, "sea")
    R = random.Random(5); T = ("coral", "seamid", "ochre", "ivory", "sealight", "rose", "walnut")
    for j, z in enumerate((70, 94, 118)):
        k.box_on(f, a + 8, b - 8, 5, 17, z - 1.6, z, "walnut"); s = a + 14
        while s < b - 26: w = R.uniform(8, 14); h = R.uniform(8, 15); k.box_on(f, s, s + w, 6, R.uniform(10, 15), z, z + h, R.choice(T)); s += w + R.choice((.6, .8, 1.4, 9))
    for i in range(6): s = a + 26 + 30 * i; h = R.uniform(1.6, 5); k.box_on(f, s, s + 19, 58, 83, 43.5, 43.5 + h, "paper"); k.box_on(f, s + 2, s + 17, 74, 80, 43.5 + h, 43.9 + h, "ink")
    k.prop("CashRegister_01", X(b - 50), y + 52, 43.5, 90, .8, solid=False); k.prop("brass_pot_01", X(b - 92), y + 60, 43.5, 30, 1.2, solid=False)
# ================================================================ SHOOTING CLUB. The police took all guns away in the night, only their shapes are left on the green cloth. THE ONE THING: the old shooting gallery in the east, a painted bay with wooden animals on rails below a hundred bulbs
CX0, CX1, CY0, CY1 = 0, 3900, 2700, 4400; PX = [261.25 + 337.5 * i for i in range(11)]
def club(k):
    W = frame_of(k, "SHOOTING CLUB"); D = dict(s=((300, 560), (3000, 3260)), n=((1000, 1260),))
    # ---- timber: a post, a knee and a beam in every bay. The game below is 400 high, so the beams lie above 400 and only the knees at the walls come down
    for x in PX:
        f = (x, CY0, 0, 1); knee = lambda c, q: Polygon([(c, 236), (c + q * 11, 236), *[(c + q * (98 - 87 * math.cos(math.radians(a)) ** .8), 262 + 130 * math.sin(math.radians(a)) ** 1.25) for a in range(0, 91, 9)], (c + q * 98, 400.5), (c, 400.5)]).buffer(0)
        k.box((x - 11, CY0 + .2, 400), (x + 11, CY1 - .2, 418.8), "walnut")
        for c, q in ((.2, 1), (1699.8, -1)):
            B = knee(c, q); k.plate(f, B.difference(B.buffer(-9.5, join_style=2).buffer(-1).buffer(1)), -7, 7, "walnut")
            w = W["s"] if q > 0 else W["n"]; s = x - CX0 if q > 0 else CX1 - x; k.box_on(w, s - 12, s + 12, .1, 11, .2, 236, "walnut"); k.box_on(w, s - 15, s + 15, .1, 14, 228, 238, "walnut"); k.box_on(w, s - 15, s + 15, .1, 13, .1, 14, "walnut")
            k.prop("mi_halls_lantern", x, (CY0 if q > 0 else CY1) + q * 86, 394.5 - 1.5, 30 * (x % 7)); (k.lamp(x, (CY0 if q > 0 else CY1) + q * 86, 318, 900, 700, WARM) if (round((x - PX[0]) / 337.5) + (q > 0)) % 4 == 1 else None)
    for y in (3060, 3190, 3910, 4040): k.box((CX0 + .2, y - 7, 404), (CX1 - .2, y + 7, 418.5), "walnut")
    for a, b in zip([CX0 - 11, *PX], [*PX, CX1 + 11]):        # a lantern of glass runs along the middle
        x0, x1 = a + 11.3, b - 11.3; k.slab((x0, 3197.3, x1, 3902.7), 416.5, 417.5, NODRAW, bottom="halls_day"); n = max(1, round((x1 - x0) / 54)); k.many([((x0 + (x1 - x0) * i / n - 1, 3197.3, 412), (x0 + (x1 - x0) * i / n + 1, 3902.7, 416.4)) for i in range(1, n)], "walnut"); k.many([((x0, 3197 + 706 * i / 4 - 1.6, 409), (x1, 3197 + 706 * i / 4 + 1.6, 411.8)) for i in (1, 2, 3)], "walnut")
    for x in (600, 1500, 2400, 3300): k.lamp(x, 3550, 400, 7000, 1900, DAYLIGHT)
    # ---- the walls between the posts
    X = [0, *PX, CX1]; R = random.Random(8)
    for key in "sn":
        f = W[key]
        for i, (a, b) in enumerate(zip(X, X[1:])):
            m = (a + b) / 2 if key == "s" else CX1 - (a + b) / 2
            if b - a < 300: continue
            k.box_on(f, m - 155, m + 155, .1, 6, 226, 236, "walnut"); S = lambda s, z, s1, z1, w=5: LineString([(s, z), (s1, z1)]).buffer(w, cap_style=2)        # half timber up to the roof
            k.plate(f, U([S(m - 60, 235, m - 60, 400), S(m + 60, 235, m + 60, 400), S(m - 150, 238, m - 62, 396, 4), S(m + 150, 238, m + 62, 396, 4), S(m - 60, 318, m + 60, 318, 4)]).intersection(rect(m - 156, 235.5, m + 156, 399)), .1, 5, "walnut")
            if any(p < (a + b) / 2 + 100 and q > (a + b) / 2 - 100 for p, q in D[key]): continue
            if i % 2 == (key == "n"): window(k, f, m - 74, m + 74, 104, 150, 208, "walnut", nx=4, nz=1, frame="walnut", w=7); k.prop("mi_halls_bench", *k.on(f, m + R.uniform(-5, 5), 3.5, 0), 90 if key == "s" else 270)
            else: trophies(k, f, m, i + (key == "n"), R)
    # ---- floor: lanes, and a border of dark wood
    hall = rect(CX0 + 1, CY0 + 1, CX1 - 1, CY1 - 1); k.floor(hall.difference(hall.buffer(-96, join_style=2)), 0, "parquet_dark", up=1.4); k.floor(hall.buffer(-96, join_style=2).difference(hall.buffer(-104, join_style=2)), 0, "sea", up=1.5); k.floor(U([*[rect(x - 8, CY0 + 105, x + 8, CY1 - 105) for x in PX], *[rect(CX0 + 105, y - 8, CX1 - 105, y + 8) for y in (3196, 3904)]]), 0, "parquet_dark", up=1.35)
    gallery(k, W["e"], 210, 1440); lodge(k, W["w"])
def trophies(k, f, m, i, R):
    """what hangs between two posts: round targets, or a board with pennants"""
    for s, z, r in (((m - 78, 168, 34), (m + 4, 158, 44), (m + 88, 172, 30)) if i % 4 < 2 else ((m - 52, 160, 44), (m + 54, 166, 38))):
        for j, (q, c) in enumerate(((1, "ivory"), (.8, "coral"), (.6, "ivory"), (.4, "coral"), (.16, "gilded"))): k.plate(f, Point(s, z).buffer(r * q, 10), .1 if j == 0 else 2 + .5 * j, 2.5 + .5 * j, c)
        k.plate(f, Point(s, z).buffer(r * 1.1, 10).difference(Point(s, z).buffer(r * 1.001, 10)), .1, 5, "walnut"); H = [Point(s + r * .7 * R.uniform(-1, 1), z + r * .7 * R.uniform(-1, 1)).buffer(.8, 2) for _ in range(7)]; k.plate(f, U(H), 3, 5.1, "ink")
def ell(x, z, a, b, turn=0):
    import shapely.affinity as A; return A.rotate(A.scale(Point(x, z).buffer(1, 10), a, b), turn)
def animal(kind): return {m: neat(p) for m, p in animal_shape(kind).items()}
def neat(p): return p.buffer(.4, 2).buffer(-.4, 2).simplify(.3)
def animal_shape(kind):
    """wooden animals: {part: shape}, they stand on z = 0, looking to +s, about 60 wide"""
    leg = lambda s, t, w=5, h=18: Polygon([(s, h), (s + w, h), (t + w * .7, 0), (t, 0)])
    if kind == "capybara": return dict(oak=U([ell(0, 26, 27, 15), ell(25, 37, 14, 9.5, 12), rect(18, 28, 36, 38).buffer(3), ell(16, 47, 3.4, 4), leg(-22, -21), leg(-13, -14), leg(9, 9), leg(17, 18)]).buffer(2).buffer(-2), ink=U([ell(29, 41, 1.6, 1.6), ell(38, 36, 1.6, 2)]))
    if kind == "toucan": return dict(ink=U([ell(-6, 26, 12, 20, 18), Polygon([(-14, 14), (-4, 16), (-18, -2), (-27, 2)]), ell(3, 46, 10, 10)]).buffer(1), ivory=ell(6, 40, 6.6, 8, 20), coral=Polygon([(10, 53), (22, 55), (36, 50), (43, 38), (40, 37), (30, 42), (11, 42)]).buffer(1.6), lit_sea=ell(4.5, 48.5, 2.2, 2.2))
    if kind == "jaguar": S = [ell(-20 + 10 * i, 32 + 4 * (i % 2), 3.2, 2.4) for i in range(5)]; return dict(ochre=U([ell(-2, 30, 27, 10), ell(28, 42, 10.5, 9), ell(22, 51, 3.4, 4), ell(33, 51, 3.4, 4), ell(36, 39, 6, 4.6), rect(14, 30, 26, 42).buffer(3), leg(-26, -30, 7, 26), leg(-16, -12, 6, 24), leg(12, 18, 6, 26), leg(19, 29, 6, 28), LineString([(-26, 33), (-38, 30), (-44, 40), (-40, 50)]).buffer(2.6)]).buffer(1.6).buffer(-1.6), ink=U([*S, ell(-15, 26, 2.6, 2), ell(-3, 25, 2.6, 2), ell(8, 26, 2.6, 2), ell(31, 44, 1.5, 1.5), ell(40.5, 41, 1.8, 1.5)]))
    if kind == "heron": return dict(ivory=U([ell(-6, 40, 17, 8.5, 14), LineString([(6, 44), (14, 54), (8, 64), (14, 74)]).buffer(2.8), ell(15, 75, 5.4, 4)]).buffer(1.2).buffer(-1.2), coral=U([Polygon([(19, 77), (19, 72.6), (36, 73)]), LineString([(-6, 34), (-6, 0)]).buffer(1.1), LineString([(0, 34), (4, 18), (0, 0)]).buffer(1.1)]), ink=ell(16.5, 76, 1, 1))
    if kind == "fish": return dict(seamid=U([ell(0, 16, 24, 11), Polygon([(-18, 16), (-36, 29), (-31, 16), (-36, 3)]), Polygon([(-6, 25), (8, 25), (-4, 34)])]).buffer(1), ivory=U([rect(-8, 7, -5, 25), rect(2, 7, 5, 25)]), ink=ell(15, 18, 1.8, 1.8))
def gallery(k, f, a, b):
    """the painted bay, 58 deep, its opening framed by bulbs"""
    m = (a + b) / 2; z0, z1 = 46, 300; A = lambda p: (p,); O = Polygon([(a + 40, z0), (b - 40, z0), (b - 40, 236), *[(m + (b - a - 80) / 2 * math.cos(math.pi * i / 24), 236 + 64 * math.sin(math.pi * i / 24)) for i in range(1, 24)], (a + 40, 236)]); k.plate(f, rect(a + 2, z0 + .2, b - 2, 330), .2, 1.6, "sealight", wall=True)
    L = lambda p, d0, d1, mat: k.plate(f, neat(p).intersection(rect(a + 3, z0 - 1, b - 3, 320)), d0, d1, mat); hill = lambda x, r, h, e=.7: Polygon([(x - r * 1.25, z0 - 1), *[(x - r * math.copysign(abs(math.cos(t)) ** e, math.cos(t)), z0 + 20 + h * math.sin(t) ** .85) for t in [math.pi * i / 24 for i in range(25)]], (x + r * 1.25, z0 - 1)]).buffer(0)
    sun = (m + 190, 222); L(Point(sun).buffer(58, 12), 1, 2, "ochre"); L(Point(sun).buffer(44, 12), 2, 3, "coral"); [L(U([ell(x + 30 * i, z + 7 * (i % 2), 26, 11) for i in range(n)]), 1.2, 2.2, "ivory") for x, z, n in ((a + 150, 250, 4), (m - 120, 272, 3), (b - 190, 248, 3))]
    L(U([hill(a + 180, 190, 90), hill(m + 40, 260, 80), hill(b - 160, 210, 100)]), 4, 6, "seamid"); L(U([hill(m - 190, 92, 190, .6), hill(m - 330, 140, 92), hill(b - 330, 170, 76)]), 9, 11, "sea"); L(U([ell(a + 60 + 52 * i, 62, 40, 24 + 9 * math.sin(i * 2.1)) for i in range(24)]), 15, 17, "hedge")
    R = random.Random(4); row = [("heron", "toucan", "heron", "jaguar", "toucan", "heron", "toucan"), ("capybara", "jaguar", "capybara", "capybara", "jaguar", "capybara")]
    import shapely.affinity as AF
    for j, (d, z, K) in enumerate(((23, 112, row[0]), (35, 76, row[1]))):        # the rails: behind a strip of grass, every animal on its carrier
        k.box_on(f, a + 3, b - 3, d - 1.5, d + 5.9, z - 5, z, "brass_old"); L(Polygon([(a, z0 - 1), (b, z0 - 1), *[(b - (b - a) * i / 60, z - 6 + (7 if i % 2 else 0) + 3 * math.sin(i)) for i in range(61)]]).buffer(0), d + 5.5, d + 7, ("felt", "lawn")[j])
        for i, n in enumerate(K):
            s = a + 110 + (b - a - 220) * (i + .5) / len(K) + R.uniform(-14, 14); q = -1 if j else 1; size = 1.15
            for t, (c, p) in enumerate(animal(n).items()): k.plate(f, AF.translate(AF.scale(p, q * size, size, origin=(0, 0)), s, z - 1), d + (0 if t == 0 else 2 - .3 * t), d + 2 + .7 * t, c)
            if n in ("toucan", "capybara", "jaguar"): x, z_ = s - q * 4, z + 31; [k.plate(f, Point(x, z_).buffer(r, 8), d + (1.5 if e == 0 else 3.6 + .5 * e), d + 4.2 + .5 * e, c) for e, (r, c) in enumerate(((8, "ivory"), (5.4, "coral"), (2.4, "ivory")))]
    for j, (z, c) in enumerate(((58, "seamid"),)):        # waves in front, and fishes
        L(Polygon([(a, z0 - 1), (b, z0 - 1), *[(b - (b - a) * i / 120, z + 5 * math.sin(i * math.pi / 3)) for i in range(121)]]).buffer(0), 46, 48, c)
    # ---- the front: counter, frame with bulbs, sign
    k.plate(f, rect(a - 14, .2, b + 14, 42), 0, 62, "panel_sea", "sea", fit=((b - a + 28) / 20, 42), at=(-a + 14, 42), solid=True); k.plate(f, rect(a - 18, 42, b + 18, 46), 0, 67, "walnut", solid=True); P = rect(a - 14, 46, b + 14, 352).difference(O); k.plate(f, P, 52, 58, "ivory", "ivory"); k.box((CX1 - 58, f[1] + a - 14, 46), (CX1, f[1] + b + 14, 350), CLIP, solid=True)
    k.plate(f, O.buffer(5).difference(O).intersection(rect(a, 46, b, 400)), 58, 60.5, "gilded"); k.plate(f, O.buffer(26, join_style=1).difference(O.buffer(21, join_style=1)).intersection(rect(a, 46, b, 400)), 58, 59.6, "coral")
    for s, q in ((a - 14, 1), (b + 14, -1)): k.box_on(f, min(s, s + q * 5), max(s, s + q * 5), .2, 52, 46, 352, "ivory")
    k.box_on(f, a - 20, b + 20, .2, 64, 352, 360, "walnut"); ring = O.buffer(13, join_style=1).exterior; n = int(ring.length / 26); B = [ring.interpolate(i / n, True) for i in range(n)]; B = [p for p in B if p.y > 52]
    [k.plate(f, U([Point(p).buffer(2.9, 2) for p in B[i:i + 40]]), 57.5, 62, "lit") for i in range(0, len(B), 40)]
    k.plate(f, rect(m - 210, 304, m + 210, 347).buffer(4, join_style=1).buffer(0), 57.2, 61, "coral"); x, y, _ = k.on(f, m, 62, 0); k.text("TIRO AO ALVO", x, y, 326, 180, 40, "246 230 190 255"); k.plate(f, rect(m - 214, 300, m + 214, 352).difference(rect(m - 207, 307, m + 207, 345)), 61, 62.4, "gilded") if False else None
    for s in (a + 250, m, b - 250): k.lamp(*k.on(f, s, 64, 278), 900, 560, WARM); k.box_on(f, s - 6, s + 6, 52, 64, 283, 290, "brass") if False else None
    for i in range(3): k.prop("mi_halls_popgun", *k.on(f, (a + 300, m + 40, b - 180)[i], 58, 46.1), (100, 78, 96)[i])
def lodge(k, f):
    """the west end: a chimney of field stones with two leather chairs, and the empty gun boards"""
    c = 380; r = 74; O = Polygon([(c - r, 9), (c + r, 9), (c + r, 52), *[(c + r * math.cos(math.pi * i / 16), 52 + 34 * math.sin(math.pi * i / 16)) for i in range(1, 16)], (c - r, 52)]); k.plate(f, rect(c - 150, .2, c + 150, 112).difference(O), 0, 62, "rubble"); k.box((CX0, CY1 - c - 150, 0), (62, CY1 - c + 150, 112), CLIP, solid=True); k.plate(f, O.buffer(1), .2, 3, "brick_dark"); k.plate(f, Polygon([(c - 116, 122), (c + 116, 122), (c + 84, 190), (c + 84, 419), (c - 84, 419), (c - 84, 190)]), .2, 46, "rubble"); k.plate(f, O.buffer(14, join_style=1).difference(O.buffer(.2)).intersection(rect(0, 9, 999, 200)), 62, 65, "ashlar"); k.box_on(f, c - 164, c + 164, .1, 72, 112, 122, "walnut"); k.box_on(f, c - 170, c + 170, .2, 104, .1, 8.5, "flagstone"); k.box((CX0, CY1 - c - 170, 0), (104, CY1 - c + 170, 8.4), CLIP, solid=True)
    for i, (s, d, z, q) in enumerate(((c, 30, 15, 0), (c - 4, 42, 14, 6), (c + 3, 36, 24, -8))): p, e = [k.on(f, s + t * 42, d + t * q, z) for t in (-1, 1)]; k.tube([p, e], 5.4, "bark", 8)
    [k.box_on(f, c + s - 2, c + s + 2, 18, 54, 8.5, 10.5, "iron") for s in (-34, 0, 34)]; k.plate(f, U([Polygon([(c + s - 9, 20), (c + s + 9, 20), (c + s + 3, 30 + h * .4), (c + s + 1, 26 + h)]) for s, h in ((-34, 18), (-14, 30), (6, 36), (26, 24), (40, 14))]).buffer(1.2), 30, 33, "lit_coral"); k.lamp(*k.on(f, c, 58, 40), 700, 520, "255 150 80")
    animal_ = animal("jaguar"); import shapely.affinity as AF; k.plate(f, rect(c - 74, 226, c + 74, 340), 46, 49, "seamid"); [k.plate(f, AF.translate(AF.scale(p, 1.35, 1.35, origin=(0, 0)), c + 2, 242), 48.6 - .3 * t, 51.5 + t, m) for t, (m, p) in enumerate(animal_.items())]; k.plate(f, rect(c - 78, 222, c + 78, 344).difference(rect(c - 70, 230, c + 70, 336)), 49, 52, "brass")
    k.floor((112, CY1 - c - 130, 250, CY1 - c + 130), 1.5, "rug_coral", 90, up=1); [k.prop("GreenChair_01", 196, CY1 - c + y, 2.5, a, 1.15) for y, a in ((-84, 158), (78, 196))]; k.prop("round_wooden_table_02", 214, CY1 - c - 4, 2.5, 0, .8); k.prop("vintage_oil_lamp", 214, CY1 - c - 4, 2.5 + 29.37 * .8, 40, .6)
    # the gun boards: green cloth, the shape of every gun in darker cloth
    for s0, s1 in ((1170, 1390), (1420, 1640)):
        k.plate(f, rect(s0, 90, s1, 216), .2, 5, "walnut"); k.plate(f, rect(s0 + 7, 97, s1 - 7, 209), 5, 6, "felt"); k.box_on(f, s0 - 5, s1 + 5, .2, 9, 216, 222, "walnut")
        for i in range(4):
            z = 113 + 26 * i; gun = U([Polygon([(s0 + 22, z - 7), (s0 + 24, z + 3), (s0 + 62, z + 4), (s0 + 62, z - 1), (s0 + 50, z - 2), (s0 + 46, z - 8), (s0 + 42, z - 8), (s0 + 42, z - 2)]), rect(s0 + 60, z + .5, s1 - 22, z + 3.4), rect(s0 + 60, z - 2, s0 + 120, z + 1)]); k.plate(f, gun, 6, 6.5, "ink"); k.plate(f, U([rect(s0 + x, z - 4.4, s0 + x + 3, z - 2.2) for x in (74, 150)]), 6, 11, "brass")
    k.plate(f, rect(1150, 288, 1660, 372), .1, 5, "walnut"); k.plate(f, rect(1158, 296, 1652, 364), 5, 6, "sea"); k.text("CLUBE DE TIRO", 7.2, CY1 - 1405, 330, 0, 62)
    for s in (620, 790, 960): k.plate(f, rect(s - 62, 236, s + 62, 340), .1, 4, "walnut"); [k.plate(f, AF.translate(AF.scale(p, 1.25, 1.25, origin=(0, 0)), s, 246), .6, 6 + t, m) for t, (m, p) in enumerate(animal(("toucan", "capybara", "heron")[(s - 620) // 170]).items())]
    k.text("TAKEN BY THE POLICE", 10.4, CY1 - 1405, 232, 0, 15); k.plate(f, rect(1300, 224, 1510, 240), .2, 9, "walnut")
# ================================================================ CARNIVAL HALL. The parade of 1946 was forbidden with the casinos: the floats sleep under cloth. THE ONE THING: the great macaw with open wings in the middle of the north side, between the sun in the west and the moon in the east
KX0, KX1, KY0, KY1 = -2400, 2000, 4750, 6950; TX = [-1970 + 400 * i for i in range(10)]; T_ARCH = dict(c=5850, half=1098, z0=300, rise=391, n=3.3)
def carnival(k):
    W = frame_of(k, "CARNIVAL HALL"); R = random.Random(21); line = super_(**T_ARCH, N=44); X = [KX0 + .5, *TX, KX1 - .5]; D = dict(s=((-1500, -1240), (900, 1160)), n=())
    # ---- a striped tent over iron arches
    for x in TX: girder(k, x, line, "iron_sea", deep=40, wide=12, step=60, chord=8, web=3)
    strip = 0
    for a, b in zip(X, X[1:]):
        for h in (0, 1):
            xs = [a + (b - a) * (h / 2 + q / 6) for q in range(4)]; sag = lambda x: 11 * math.sin(math.pi * (x - a) / (b - a)); I = [[(x, s, z - sag(x) * min(1, (z - 300) / 200)) for s, z in super_(**T_ARCH, N=30)] for x in xs]; skin(k, I, [[(x, s + (-.8 if s < 5000 else .8 if s > 6700 else 0), min(699.4, z + 3)) for x, s, z in r] for r in I], ("halls_tent_coral", "halls_tent_ivory")[strip % 2], grain=(0, 1, 0)); strip += 1
    for key, L in (("s", KX1 - KX0), ("n", KX1 - KX0)):
        f = W[key]; n = 88; w = (L - 1) / n; E = lambda z0, z1, r: U([rect(.5, z1, L - .5, 302), *[Point(.5 + w * (i + .5), z0).buffer(w * r, 6) for i in range(n)], rect(.5, z0, L - .5, z1 + 1)]); k.plate(f, E(282, 290, .495), 3, 6, "coral"); k.plate(f, rect(.5, 292, L - .5, 298), 6, 7.4, "gilded"); k.box_on(f, .5, L - .5, .1, 3, 262, 302, "white")
        for x in TX:
            s = x - KX0 if key == "s" else KX1 - x; k.plate(f, rect(s - 22, 110 * 0, s + 22, 262), .1, 10, "white"); k.box_on(f, s - 27, s + 27, .1, 16, 261.6, 303, "sea"); k.box_on(f, s - 30, s + 30, .1, 19, 296, 304, "gilded"); k.box_on(f, s - 26, s + 26, .1, 12.5, 0, 20, "sea"); k.plate(f, U([Polygon([(s, z - 24), (s + 13, z), (s, z + 24), (s - 13, z)]) for z in (140, 190)]), 10, 11.4, "coral")
            if key == "s" or abs(x + 170) > 300: k.prop("mi_halls_arm", x, f[1] + (10 if key == "s" else -10), 236, 90 if key == "s" else 270)
    # ---- the two ends: rays around the sun and the moon
    for key, name, c, z0, mat, size in (("w", "mi_halls_sun", 1100, 418, "halls_tent_coral", 1.12), ("e", "mi_halls_moon", 1100, 432, "halls_dusk", 1.16)):
        f = W[key]; G = Polygon([(2, 300), (2198, 300), *[(s - KY0, z - 2) for s, z in super_(**T_ARCH, N=40)][::-1]]).buffer(0); k.plate(f, G, .1, 1, "ivory", wall=True)
        k.plate(f, U([Polygon([(c, z0), (c + 1600 * math.cos(math.radians(a)), z0 + 1600 * math.sin(math.radians(a))), (c + 1600 * math.cos(math.radians(a + 7.5)), z0 + 1600 * math.sin(math.radians(a + 7.5)))]) for a in range(0, 360, 15)]).difference(Point(c, z0).buffer(90)).intersection(G), 1, 2, mat if key == "w" else "sealight", wall=True)
        k.box_on(f, .5, 2199.5, .1, 9, 291.6, 302.4, "gilded"); k.box_on(f, .5, 2199.5, .1, 5, 262, 292, "white"); k.prop(name, *k.on(f, c, 9 if key == "w" else 9, z0), 0 if key == "w" else 180, size)
    # ---- bulbs and little flags from arch to arch, all above the game
    for y in (5480, 6220):
        B = []
        for a, b in zip([KX0 + .5, *TX], [*TX, KX1 - .5]): P = [(a + (b - a) * i / 14, y, 652 - 30 * math.sin(math.pi * i / 14)) for i in range(15)]; k.tube(P, .8, "ink", 4); B += [((x - 2.6, y - 2.6, z - 8), (x + 2.6, y + 2.6, z - .5)) for x, _, z in P[1:-1]]
        k.many(B, "lit")
    f = (KX0, 5850, 1, 0); F = {0: [], 1: [], 2: []}
    for a, b in zip([KX0 + .5, *TX], [*TX, KX1 - .5]):
        z = lambda t: 651 - 26 * math.sin(math.pi * t); k.tube([(a + (b - a) * i / 10, 5850, z(i / 10)) for i in range(11)], .6, "ivory", 4); n = 14
        for i in range(n): t0, t1 = (i + .08) / n, (i + .92) / n; s0, s1 = [a - KX0 + (b - a) * t for t in (t0, t1)]; F[i % 3].append(Polygon([(s0, z(t0)), ((s0 + s1) / 2, z((t0 + t1) / 2) - 23), (s1, z(t1))]))
    for i, m in enumerate(("coral", "gilded", "seamid")): k.plate(f, U(F[i]), -.3, .3, m)
    for i, x in enumerate((-1970, -1370, -770, -170, 430, 1030, 1630)): k.lamp(x, (5480, 6220)[i % 2], 640, 11000, 2200, DAYLIGHT)
    # ---- the floats
    y = KY1 - 112; float_(k, -170, y, 480, 190, 46, "coral", "ivory"); k.lathe(-170, y - 6, 46, [(104, 0), (104, 3), (98, 5), (98, 20), (102, 22), (102, 27)], "gilded", 40, squash=.8); k.prop("mi_halls_macaw", -170, y + 8, 73, 270, 1.13); k.box((-330, KY1 - 196, 46), (-10, KY1 - 2, 400), CLIP, solid=True)
    [k.prop("mi_halls_arm", x, KY1 - 10, 236, 270) for x in ()]; [k.lamp(x, KY1 - 210, z, 1600, 800, WARM) for x, z in ()]
    for x, c, a in ((-330, "coral", 0), (-10, "coral", 1)): k.cyl(x, y - 74, 46, 56, 8, "ink", 12); k.cyl(x, y - 74, 56, 58, 7, "lit", 12); k.lamp(x, y - 88, 82, 1100, 620, WARM)
    k.prop("mi_halls_cloth_a", -980, KY1 - 108, 0, 2); k.prop("mi_halls_cloth_b", 740, KY1 - 110, 0, -3); k.prop("mi_halls_cloth_c", -2270, 6420, 0, 88, 1.15)
    float_(k, 1580, KY1 - 104, 270, 170, 40, "seamid", "ivory"); k.prop("mi_halls_fruit", 1580, KY1 - 100, 40, 262, 1.02)
    for x, q, z, a in ((-1790, 52, -1, 0), (-1752, 58, -1, 20), (-1716, 50, -1, 50), (-1772, 88, -1, 70), (-1770, 56, 33.3, 10), (-1560, 50, -1, 0), (-1526, 74, -1, 44)): k.prop("mi_halls_drum", x, KY1 - q, z, a)
    for x, yy, a in ((-2352, 5240, 0), (-2346, 5276, 30), (-2318, 5252, 60)): k.prop("mi_halls_drum", x, yy, -1, a)
    # ---- the south side: where the dancers dressed
    f = W["s"]; s_ = lambda x: x - KX0
    for x in (-970, -170, 1430): dressing(k, f, s_(x), R)
    for x in (-1770, -570, 630): window(k, f, s_(x) - 92, s_(x) + 92, 132, 178, 246, nx=4, nz=2, w=8)
    for x, yaw in ((-1770, 1), (-570, -2), (630, 2)): k.prop("mi_halls_costumes", x + 6 * yaw, KY0 + 24, 0, 90 + yaw)
    for x, z, n, t in ((230, 176, "a", 0), (150, 150, "b", 0), (312, 156, "b", 0), (-1078, 168, "b", 0), (-862, 164, "a", 0), (-278, 166, "a", 0), (-62, 170, "b", 0), (1322, 170, "a", 0), (1538, 166, "b", 0)): k.prop("mi_halls_mask_" + n, x, KY0 + .3, z, 90, 1.05)
    f = W["w"]; [k.prop("mi_halls_mask_" + "ab"[i % 2], KX0 + 1.2, yy, 176, 0, 1.5) for i, yy in enumerate((5050, 5330, 6370, 6650))]; f = W["e"]; [k.prop("mi_halls_mask_" + "ba"[i % 2], KX1 - 1.2, yy, 176, 180, 1.5) for i, yy in enumerate((5050, 5330, 6370, 6560))]
    # ---- floor: planks with a border of diamonds
    hall = rect(KX0 + 1, KY0 + 1, KX1 - 1, KY1 - 1); I = lambda d: hall.buffer(-d, join_style=2); k.floor(I(150).difference(I(214)), 0, "checker_wine", 45, up=1.3); k.floor(I(144).difference(I(150)), 0, "gilded", up=1.4); k.floor(I(214).difference(I(220)), 0, "gilded", up=1.4)
def float_(k, x, y, l, w, h, c, trim):
    """a float: dark wheels behind a skirt with garlands and bulbs, floor on top. Solid"""
    P = rect(x - l / 2 + w * .3, y - w / 2 + w * .3, x + l / 2 - w * .3, y + w / 2 - w * .3).buffer(w * .3, 8); k.slab(P.buffer(-10), .1, 7, "black"); k.slab(P, 7, h - 4, c); k.slab(P.buffer(4), h - 4, h, "gilded"); k.slab(P.buffer(2.5), 6.6, 11, "gilded"); f = (x - l / 2, y - w / 2, -1, 0); k.slab(P, 0, h, CLIP, solid="default")
    L = l - w * .6; f = (x + L / 2, y - w / 2, -1, 0); n = round(L / 44); a = L / n; k.plate(f, U([Polygon([(a * i + a / 2 + a / 2 * math.cos(t), h - 5 - 15 * math.sin(t)) for t in [math.pi * j / 10 for j in range(11)]]).difference(Polygon([(a * i + a / 2 + a * .4 * math.cos(t), h - 4.9 - 9 * math.sin(t)) for t in [math.pi * j / 10 for j in range(11)]])) for i in range(n)]), .1, 2, trim); k.plate(f, U([Point(a * i, h - 7).buffer(2.6, 3) for i in range(1, n)]), 2, 6, "lit")
def dressing(k, f, s, R):
    """table, mirror with bulbs, a stool pulled out"""
    k.plate(f, rect(s - 66, 27, s + 66, 31), 1, 27, "walnut"); [k.plate(f, rect(s + q * 62 - 3, .2, s + q * 62 + 3, 27), 3, 25, "walnut") for q in (-1, 1)]; k.plate(f, rect(s - 59, 17, s + 59, 27), 20, 24, "panel_walnut", "walnut", fit=(118 / 3, 10), at=(-s + 59, 27)); x, y, _ = k.on(f, s, 0, 0); k.box((x - 66, y, 0), (x + 66, y + 27, 31), CLIP, solid=True); [k.plate(f, rect(s + q * 39 - 3, 21, s + q * 39 + 3, 23), 24, 25.4, "brass") for q in (-1, 0, 1)]
    k.plate(f, rect(s - 50, 31, s + 50, 112), 4.4, 9, "walnut"); k.plate(f, rect(s - 40, 41, s + 40, 102), 9, 9.8, "mirror"); ring = rect(s - 45, 36, s + 45, 107).exterior; n = 22; k.plate(f, U([Point(ring.interpolate(i / n, True)).buffer(2.2, 2) for i in range(n)]), 9, 12.6, "lit")
    for i in range(6): q = s - 50 + 20 * i + R.uniform(-4, 4); h = R.uniform(3, 8); k.cyl(*k.on(f, q, 17 + R.uniform(-3, 4), 0)[:2], 31, 31 + h, R.uniform(1.4, 2.8), R.choice(("coral", "gilded", "ivory", "seamid")), 10, .4)
    k.prop("wooden_stool_01", *k.on(f, s + R.uniform(-16, 16), 42, 0), R.uniform(0, 90))
# ================================================================ SNAKE HOUSE. A glass house for the snakes of Brazil. THE ONE THING: the great tiled serpent in its basin, and its brother of mosaic in the floor that bites its own tail
CX, CY, CR = -4350, 150, 1192; door = rect(-3200, 220, -3130, 380)
def snakes(k):
    at = lambda a, r, z=0: (CX + r * math.cos(a), CY + r * math.sin(a), z); A = [2 * math.pi * i / 32 for i in range(32)]; C = lambda r: Polygon([at(a, r)[:2] for a in A]); R = random.Random(31); rows = [(s, z) for s, z in [(492 - 490 * max(0, math.cos(t)) ** (2 / 2.2), 300 + 286 * math.sin(t) ** (2 / 2.2)) for t in [math.pi / 2 * i / 14 for i in range(15)]]]
    # ---- ribs from the wall to the round opening, glass between them, the net below the glass of the dome
    for i, a in enumerate(A):
        f = (*at(a, CR)[:2], -math.cos(a), -math.sin(a)); girder(k, 0, [*rows, (900, 586)], "iron_white", deep=30, wide=9, step=42, chord=6.5, web=2.4, f=f, upto=496); x, y, _ = at(a, CR - 9); z = 0 if not door.buffer(13).contains(Point(x, y)) else None
        if z is None: continue        # above the door the rib stands on the wall
        k.cyl(x, y, 0, 300, 7, "iron_white", 12); k.lathe(x, y, 0, [(11, 0), (11, 16), (7.2, 22)], "marble_sea", 12); k.lathe(x, y, 282, [(7.2, 0), (11, 12), (11, 20)], "iron_white", 12)
    for q in range(8):
        B = [A[(q * 4 + j) % 32] for j in range(5)]; skin(k, [[at(a, CR - s - .4, z) for s, z in rows] for a in B], [[at(a, CR - s - .1, z + (3 if s > 30 else .5)) for s, z in rows] for a in B], "halls_day", grain=(0, 0, 1))
    for i in (4, 7, 10, 12): s, z = rows[i]; k.tube([at(a, CR - s - 2, z - 3) for a in A], 2.4, "iron_white", 6, closed=True)
    ring = [at(a, 700, 599.8)[:3] for a in A]; k.sweep(ring, [(-14, -36), (4, -36), (8, -30), (8, 0), (-14, 0)], "iron_white", closed=True); k.sweep(ring, [(8, -25), (10, -25), (10, -19), (8, -19)], "brass", closed=True)
    for i in range(0, 32, 2): a = A[i]; k.tube([at(a, 692, 588), at(a, 62, 592)], 3 if i % 4 == 0 else 1.8, "iron_white", 6)
    for r in (480, 270): k.tube([at(a, r, 589.5) for a in A], 2, "iron_white", 6, closed=True)
    k.lathe(CX, CY, 566, [(0, 0), (10, 4), (22, 14), (64, 22), (66, 30), (0, 31)], "brass", 24)
    # ---- walls: tiles, above them tall windows
    for w in k.walls("SNAKE HOUSE"):
        if w["holes"] or w["length"] < 200: continue
        window(k, w["f"], w["length"] / 2 - 66, w["length"] / 2 + 66, 136, 214, 276, "iron_white", nx=3, nz=2, w=7)
    # ---- beds of plants in the west, north and south, two small ones beside the door. Nobody walks in them
    sq = lambda n: {"w": rect(-9e3, -9e3, CX - 880, 9e3), "e": rect(CX + 880, -9e3, 9e3, 9e3), "n": rect(-9e3, CY + 880, 9e3, 9e3), "s": rect(-9e3, -9e3, 9e3, CY - 880)}[n]; sector = lambda a: Polygon([(CX, CY), *[(CX + 2e3 * math.cos(math.radians(a + d)), CY + 2e3 * math.sin(math.radians(a + d))) for d in range(-33, 34, 3)]]); pool = Point(CX - 1020, CY).buffer(150, 12); beds = []
    for n, a in (("w", 180), ("n", 90), ("s", 270), ("e", 0)):
        b = C(1174).intersection(sq(n)).intersection(sector(a)); b = b.difference(rect(-9e3, 90, 9e3, 510)) if n == "e" else b; b = b.buffer(-30).buffer(30, 4); k.slab(b, 0, 250, CLIP, solid="default"); b = b.difference(pool.buffer(.5)) if n == "w" else b
        for p in getattr(b, "geoms", [b]): k.slab(p.difference(p.buffer(-12)), .1, 20, "blocks"); k.slab(p.buffer(1.5).difference(p.buffer(-13.5)), 20, 24, "marble_sea"); k.slab(p.buffer(-12), .1, 16, "earth"); beds.append((n, p.buffer(-30)))
    plants(k, beds, R)
    x, y = CX - 1020, CY; P = [(x + 150 * math.cos(2 * math.pi * i / 40), y + 150 * math.sin(2 * math.pi * i / 40), 0) for i in range(40)]; k.sweep(P, [(0, .1), (14, .1), (14, 30), (0, 30)], "tile_sea", closed=True); k.sweep(P, [(-2.5, 30), (16.5, 30), (16.5, 32), (14, 35), (0, 35), (-2.5, 32)], "marble", closed=True); k.slab(Polygon([(CX - 1020 + 136.5 * math.cos(2 * math.pi * i / 40), y + 136.5 * math.sin(2 * math.pi * i / 40)) for i in range(40)]), .1, 25, "water_pool"); k.prop("mi_halls_serpent", x - 6, y, -6, 0, 1.14)
    # ---- the glass boxes in the corners, globes above them
    for q in range(4):
        for d, j in ((38, 0), (52, 1)): a = math.radians(90 * q + d); k.prop("mi_halls_terrarium", *at(a, 1160 if 90 * q + d != 322 else 1160), math.degrees(a) + 180)
        a = A[8 * q + 4]; k.prop("mi_halls_arm", *at(a, CR - 16.5, 190), math.degrees(a) + 180); k.lamp(*at(a, CR - 44, 168), 700, 620, WARM)
    for q in range(4): a = math.pi / 2 * q; k.lamp(*at(a, 664, 572), 1700, 1500, DAYLIGHT)
    # ---- the snake of mosaic: a wave around the middle, its mouth at its tail
    T = [math.radians(8 + 338 * i / 260) for i in range(261)]; way = [(CX + (610 + 74 * math.sin(9 * t)) * math.cos(t), CY + (610 + 74 * math.sin(9 * t)) * math.sin(t)) for t in T]; wide = lambda i: 42 * min(1, .1 + 2.6 * i / 260) * (1 - .25 * max(0, (i - 225) / 35))
    body = lambda q, a=0, b=260: U([LineString(way[i:i + 2]).buffer(max(1, wide(i) + q), 6) for i in range(a, b)]).simplify(.6); hd = math.degrees(math.atan2(way[-1][1] - way[-4][1], way[-1][0] - way[-4][0])); import shapely.affinity as AF; hx, hy = way[-1]; head = AF.rotate(U([ell(hx + 20, hy, 74, 50), ell(hx + 66, hy, 44, 32)]), hd, origin=(hx, hy)); w = U([body(7), head.buffer(7)]).simplify(.5)
    k.floor(w, 0, "marble_black", up=1.3); inner = U([body(0), head]).simplify(.5); k.floor(inner, 0, "mosaic_sea", up=1.5); dia = []
    for i in range(14, 250, 9): a = math.atan2(way[i + 1][1] - way[i][1], way[i + 1][0] - way[i][0]); c, s = math.cos(a), math.sin(a); q = wide(i) * .62; dia.append(Polygon([(way[i][0] + c * u - s * v, way[i][1] + s * u + c * v) for u, v in ((q * 1.05, 0), (0, q), (-q * 1.05, 0), (0, -q))]))
    k.floor(U(dia), 0, "terracotta", up=1.65); k.floor(U([p.buffer(-9) for p in dia if p.area > 900]), 0, "mosaic", up=1.8); eye = [AF.rotate(ell(hx + 40, hy + q * 24, 11, 8), hd, origin=(hx, hy)) for q in (-1, 1)]; k.floor(U(eye), 0, "ochre", up=1.8); k.floor(U([e.centroid.buffer(4) for e in eye]), 0, "marble_black", up=2)
    for r0, r1, m in ((846, 866, "marble_sea"), (396, 408, "marble_sea"), (240, 252, "marble_sea")): k.floor(Point(CX, CY).buffer(r1, 24).difference(Point(CX, CY).buffer(r0, 24)), 0, m, up=1.3)
    sun = [(CX + r * math.cos(2 * math.pi * i / 32), CY + r * math.sin(2 * math.pi * i / 32)) for i in range(32) for r in ((228 if i % 4 == 0 else 160 if i % 2 == 0 else 70),)]; k.floor(Polygon(sun), 0, "marble_sea", up=1.3); k.floor(Point(CX, CY).buffer(58, 12), 0, "terracotta", up=1.6)
FOL = "models/props/de_dust/hr_dust/foliage/"; PLANTS = {"tall": [(FOL + "palm_tree_small_02", .9), (FOL + "palm_tree_small_01", 1.05), ("models/de_inferno/imported/imported_interior_plant_palm_large_healthy_ragdoll", 1.5)], "mid": [(FOL + "banana_plant_02", 1.5), (FOL + "banana_plant_01", 1.7), (FOL + "fan_palm_02", 1.2), (FOL + "palm_tree_small_06", 1.1)], "low": [("models/cs_italy/foliage/fern/fern_plant_1", 1.2), ("models/cs_italy/foliage/hosta/hosta_plant_1", 1.3), (FOL + "agave_plant_04", 1.1), ("models/cs_italy/foliage/fern/fern_plant_2", 1.2), (FOL + "fan_palm_03", 1.)]}
def plants(k, beds, R):
    """high at the wall, low at the edge, in groups"""
    for n, p in beds:
        x0, y0, x1, y1 = p.bounds; done = []
        for kind, count, lo, hi, gap in (("tall", 4, 1030, 1095, 250), ("mid", 7, 985, 1100, 105), ("low", 11, 900, 1010, 74)):
            c = max(2, round(count * p.area / 2.6e5)) if p.area < 2.5e5 else count; tries = 0
            while c and tries < 400:
                tries += 1; x, y = R.uniform(x0, x1), R.uniform(y0, y1); r = math.hypot(x - CX, y - CY)
                if not (lo < r < hi) or not p.contains(Point(x, y)) or any(math.hypot(x - a, y - b) < (gap if t == kind else 62) for a, b, t in done) or (n == "w" and math.hypot(x - CX + 1020, y - CY) < 215): continue
                m, s = R.choice(PLANTS[kind]); s *= R.uniform(.88, 1.12); k.prop(m, x, y, 14.5, R.uniform(0, 360), s, solid=False); done.append((x, y, kind)); c -= 1
def plan(k): pass
def build(k):
    for hall in (station, club, carnival, snakes):
        with together(k): hall(k)
