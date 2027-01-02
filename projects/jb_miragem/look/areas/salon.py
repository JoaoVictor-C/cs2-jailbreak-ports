"""GRAND SALON, STAGE, CINEMA.
Frames f = (x, y, ux, uy): s runs along a wall against the clock, d = out of the wall. A model on a wall looks along d, and its +y goes AGAINST s."""
import math, sys
from shapely import affinity
from shapely.geometry import LineString, Point, Polygon, box as rect
from shapely.ops import unary_union as U
from kit import CASING_, CORNICE, RAIL, CLIP, arc
import house
BOX = ((1312, -1745, -6), (3765, 2150, 720))
VIEWS = {"salon": (1400, -640, 64, -9, -6), "great": (1700, -1250, 64, -32, 35, 100), "stage": (2560, -700, 64, -3, 0), "west": (3100, -380, 64, -5, 192), "north": (2000, -1420, 64, -6, 62), "band": (2960, -1260, 64, 4, 28), "cinema": (1640, 1232, 64, -7, 0), "cinema_back": (3300, 1500, 64, -6, 190)}
SALON = dict(floor="parquet_dark", wall="sealight", upper="sealight", dado=("panel_ivory", 60), fit=60, rail=None, skirt="white", casing=None, cornice=("white", 1.6), ceiling="ceiling", jamb="white", step="marble")
STYLES = {"GRAND SALON": SALON, "STAGE": dict(floor="planks", wall="sea", ceiling="ink", plain=True, casing=None), "CINEMA": dict(floor="carpet_wine", wall="wine", ceiling="wine", plain=True, casing=None, jamb="walnut_dark")}
FINE = ["WALK THROUGH people run through salon_salon_drape",        # cloth in front of a flat wall, 18 deep: it gives way, the wall behind it stops people
    "WALK THROUGH people run through salon_salon_stage", "WALK THROUGH people run through salon_salon_cine",        # the same: curtains. Those of the cinema stand behind the clip of the screen
    "WALK THROUGH people run through salon_salon_balcony", "run through salon_salon_loge",
    "parquet and walnut_dark, 97", "parquet and walnut_dark, 84", "walnut_dark and parquet, 97", "walnut_dark and parquet, 84",        # the edges of the wooden star inside the floor, less than one unit high
    "roof_clay and gilded"]        # only in a check of the salon alone: then the roof of the neighbour is the plain one        # hangs 170 above the floor of the salon (the check takes the floor of the floor above)
NEAR = {"n_table": (1700, -1500, 64, 14, 222), "n_west": (1560, 60, 64, 4, 200), "n_band": (3060, -1000, 64, 12, -8), "n_piano": (3080, -560, 64, 8, 45), "n_loge": (3100, -100, 64, -38, 45), "n_win": (1750, -1560, 64, -20, 250), "n_seat": (1700, 1330, 64, 12, 200), "n_apron": (3300, 1000, 64, 0, 50)}; VIEWS.update(NEAR if any(a.startswith("n_") for a in sys.argv) else {})
LIT = {"GRAND SALON", "STAGE", "CINEMA"}
WARM, CREAM = "255 226 186", "255 236 208"
S, E, N, W = (1330, -1700, 1, 0), (3330, -1700, 0, 1), (3330, 300, -1, 0), (1330, 300, 0, -1)        # salon
CX, CY = 2330, -700
norm = lambda f: (-f[3], f[2], 0)
def on(k, f, name, s, d, z, size=1., turn=0, **o): x, y, z = k.on(f, s, d, z); return k.prop(name, x, y, z, math.degrees(math.atan2(f[2], -f[3])) + turn, size, **o)
def at(k, f, s, d, z, lm, reach, color=WARM): k.lamp(*k.on(f, s, d, z), lm, reach, color)
def frame(k, f, pts, w, mat, closed=False, prof=None): k.sweep([k.on(f, s, 0, z) for s, z in pts], prof or [(-a, b) for a, b in CASING_(w)], mat, norm(f), closed=closed)
def dome(c, r, spring, top, n=18): return [(c + r * math.cos(math.pi * i / n), spring + (top - spring) * math.sin(math.pi * i / n)) for i in range(n + 1)]        # from high s to low s
ring = lambda p, w: p.difference(p.buffer(-w, join_style=2))
def sun(r0, r1, n, a0=0., a1=360., w=.5, short=.72, c=(0, 0)):
    """rays like a fan, every second one shorter"""
    out = []
    for i in range(n): a = math.radians(a0 + (a1 - a0) * (i + .5) / n); h = math.radians((a1 - a0) / n * w / 2); q = r1 * (1 if i % 2 == 0 else short); out.append(Polygon([(c[0] + r * math.cos(b), c[1] + r * math.sin(b)) for r, b in ((r0, a - h), (q, a - h * .35), (q, a + h * .35), (r0, a + h))]))
    return out
def group(k, f, L, d0, d1, mat):
    """many flat pieces on a wall"""
    for p in L: k.plate(f, p, d0, d1, mat, wall=True)
def arched(k, f, c, half=130, lo=60, spring=392, top=520, kind="mirror", drapes=False):
    """a tall round window of the ball room. kind = window (the gray glass is there), mirror, or a material"""
    a, b = c - half, c + half; way = dome(c, half, spring, top); shape = Polygon([(a, lo), *way[::-1], (b, lo)])
    nx, nz = (4, 6) if half > 100 else (2, 4); B = [rect(a + 2 * half * i / nx - 1.1, lo, a + 2 * half * i / nx + 1.1, spring) for i in range(1, nx)] + [rect(a, z - 1.1, b, z + 1.1) for i in range(1, nz + 1) for z in [lo + (spring - lo) * i / nz]] + [LineString([(c, spring), (c + 300 * math.cos(t), spring + 300 * math.sin(t))]).buffer(1.1, cap_style=2) for t in [math.pi * i / 6 for i in range(1, 6)]] + [ring(Point(c, spring).buffer(half * .42, 12), 2.2).intersection(rect(a, spring, b, top))]
    if kind == "window": k.arch(f, a, b, spring, top - .4, "white", -16, 0, 18); k.plate(f, U(B + [ring(shape.buffer(.6), 4.6)]).intersection(shape.buffer(.6)), -10.8, -5.2, "iron_sea")
    else: k.plate(f, shape.buffer(2.5, join_style=2), .1, 1.3, kind, wall=True); k.plate(f, U(B).intersection(shape), 1.3, 2.6, "gilded", wall=True) if kind == "mirror" else None
    frame(k, f, [(b, lo), *way, (a, lo)], 14 if half > 100 else 10, "white"); w = 14 if half > 100 else 10
    k.plate(f, [(c - 9, top - 2), (c + 9, top - 2), (c + 15, top + 26), (c - 15, top + 26)], 0, 6, "gilded", wall=True); k.ball(*k.on(f, c, 6, top + 13), 6, "white", 12, 8)        # keystone
    k.box_on(f, a - w - 2, b + w + 2, 0 if kind != "window" else -4, 6.5, lo - 5, lo + .4, "white")
    if drapes: q = half / 130; z = top - 518 * q; on(k, f, "mi_salon_drape_l", b, 3.4, z, q, solid=False); on(k, f, "mi_salon_drape_r", a, 3.4, z, q, solid=False)
def pilaster(k, f, s, lamp=True):
    k.box_on(f, s - 31, s + 31, 0, 7.5, .5, 62, "white"); k.box_on(f, s - 33, s + 33, 0, 9.5, 62, 66, "white"); k.box_on(f, s - 25, s + 25, 0, 5, 66, 538, "white"); q = rect(s - 19, 76, s + 19, 528); k.plate(f, ring(q, 1.6), 5, 5.9, "gilded", wall=True); k.plate(f, q.buffer(-4, join_style=2), 5, 5.5, "ivory", wall=True)
    on(k, f, "mi_salon_capital", s, .2, 536.4); on(k, f, "mi_salon_sconce", s, 5.2, 170, 1.7) if lamp else None
def balcony(k, f, c, z, size=.55):
    """a box of the theatre in front of a round niche with curtains"""
    h = 132 * size; top = z + 520 * size; arched(k, f, c, h, z + 2, z + 396 * size, top, "damask_coral"); on(k, f, "mi_salon_balcony", c, .2, z, h / 72 * .84); on(k, f, "mi_salon_loge_l", c + h, 2.6, z, h / 72, solid=False); on(k, f, "mi_salon_loge_r", c - h, 2.6, z, h / 72, solid=False)
    k.lathe(*k.on(f, c, 1.3, z + 200 * size), [(0, -9), (5, -6), (6.5, 0), (5, 6), (0, 9)], "lit", 12); k.cyl(*k.on(f, c, 1.3, 0)[:2], z + 200 * size + 7, z + 200 * size + 16, 2, "gilded", 8)
def set_table(k, x, y, turn, b=False, chairs=(20, 110, 200, 290), out=None):
    """a table with its chairs: every chair looks at the table. out = number of the chair somebody pushed back"""
    k.prop("mi_salon_table" + ("_b" if b else ""), x, y, 1, turn)
    for i, a in enumerate(chairs): r, e = (60, 24) if i == out else (45, 0); t = math.radians(a + turn); k.prop("mi_salon_chair", x + r * math.cos(t), y + r * math.sin(t), 1, a + turn + 180 + e + (i * 37 % 11 - 5))
def palm(k, x, y, turn, size=1.): k.prop("h_planter", x, y, 1, turn, 1.7); k.prop("models/props/de_dust/hr_dust/foliage/palm_tree_small_03", x, y, 1 + 14.6 * 1.7, turn, 1.35 * size, solid=False)
# ================================================================ GRAND SALON
# The band stopped in the middle of the last waltz, when the police came in. To remember: the great chandelier under its golden sun.
def salon(k):
    for c in (220, 580, 940, 1300, 1660): arched(k, S, c, kind="window", drapes=True)
    for s in (45, 400, 760, 1120, 1480): pilaster(k, S, s)
    pilaster(k, S, 1852); pilaster(k, S, 1950, False)
    # north: mirrors, a door, a box above it. s = 3330 - x
    for c in (310, 670, 1390, 1750): arched(k, N, c)
    for s in (130, 490, 850, 1210, 1570, 1930): pilaster(k, N, s, s not in (130, 1930))
    door(k, N, 930, 1130, 150); balcony(k, N, 1030, 244)
    # west: the entrance from the hotel, a small door. s = 300 - y
    for c in (1480, 1840): arched(k, W, c)
    arched(k, W, 255); arched(k, W, 615, lo=150); door(k, W, 570, 660, 112, 9); [pilaster(k, W, s) for s in (435, 805, 1305, 1660)]
    door(k, W, 860, 1250, 190); balcony(k, W, 1055, 282, .5); [k.plate(W, ring(rect(c - 50, 226, c + 50, 540), 2), .1, 1.4, "gilded", wall=True) for c in (905, 1205)]
    # east: the stage
    for c in (262, 1738): balcony(k, E, c, 234); [k.plate(E, ring(rect(c + q * 126 - 32, 84, c + q * 126 + 32, 540), 2), .1, 1.4, "gilded", wall=True) for q in (-1, 1)]; k.plate(E, ring(rect(c - 76, 84, c + 76, 156), 2), .1, 1.4, "gilded", wall=True)
    for s in (55, 470, 1530, 1945): pilaster(k, E, s, s in (470, 1530))
    proscenium(k); mouldings(k); ceiling(k); floor(k); furniture(k)
def door(k, f, a, b, h, w=12):
    frame(k, f, [(b, 1), (b, h), (a, h), (a, 1)], w, "white"); k.box_on(f, a - w - 2, b + w + 2, 0, 6, h + w, h + w + 3, "gilded")
def proscenium(k):
    way = [(1450, 1), (1450, 460), (550, 460), (550, 1)]; frame(k, E, way, 0, "gilded", prof=[(.7, 0), (.7, 5), (-3, 8), (-9, 8), (-11, 5), (-11, 0)]); frame(k, E, way, 0, "white", prof=[(-11, 0), (-11, 9), (-14, 11), (-22, 11), (-26, 7), (-31, 7), (-31, 0)])
    c = (1000, 486); group(k, E, sun(20, 74, 19, 4, 176, .62, .74, c), .2, 9, "gilded"); k.plate(E, Polygon([(c[0] + 27 * math.cos(t), c[1] + 27 * math.sin(t)) for t in [2 * math.pi * i / 28 for i in range(28)]]), .2, 13, "gilded", wall=True); k.plate(E, Point(c).buffer(22, 8), 13, 14, "coral", wall=True)
    M = Polygon([(-13, -12), (-13, 12), (-7, 12), (0, 1), (7, 12), (13, 12), (13, -12), (7.5, -12), (7.5, 3), (0, -8), (-7.5, 3), (-7.5, -12)]); k.plate(E, affinity.translate(M, *c), 14, 15.4, "gilded", wall=True)
    for i in range(5): on(k, E, "mi_salon_swag", 640 + 180 * i, -18.5, 460)
    for i in range(1, 5): on(k, E, "mi_salon_jabot", 550 + 180 * i, -9, 460)
    for s in [636 + 44 * i for i in range(4)] + [1232 + 44 * i for i in range(4)]: on(k, E, "mi_salon_foot", s, -22, 49, turn=180)
    k.stairs_carpet((3260, -900), (1, 0), 400, 0, 40, "carpet_sea", inset=70, rods="brass")
def mouldings(k):
    P = [(1330, -1700), (3330, -1700), (3330, 300), (1330, 300)]; k.sweep([(*p, 572) for p in P], [(0, 0), (14, 0), (14, 9), (15.5, 10), (15.5, 20), (18, 22), (18, 25), (0, 25)], "white", closed=True, wall=True)
    k.sweep([(*p, 618) for p in P], [(0 if q[0] == 0 else q[0] + 9, q[1]) for q in CORNICE(1.6)], "white", closed=True, wall=True); k.sweep([(*p, 618) for p in P], [(5, -.2), (11, -.2), (11, 3), (5, 3)], "lit_soft", closed=True)        # light behind the cornice
    for f in (S, E, N, W):
        k.plate(f, rect(.7, 617, 1999.3, 681), 0, .7, "sea", wall=True)
        for ph in (0, math.pi): k.plate(f, LineString([(s, 650 + 11 * math.sin(s * 2 * math.pi / 125 + ph)) for s in range(0, 2001, 6)]).buffer(1.5, cap_style=2, join_style=2).intersection(rect(2, 620, 1998, 678)), .7 + .5 * (ph > 0), 1.8 + .4 * (ph > 0), "gilded", wall=True)        # the waves of the house
    # the rail of the panels, whole between all frames and pilasters
    for f, L in ((S, ((0, 14), (76, 74), (1792, 1821), (1883, 1919), (1981, 2000))), (E, ((0, 24), (86, 439), (1561, 1914), (1976, 2000))), (N, ((0, 99), (161, 162), (1898, 1899), (1961, 2000))), (W, ((0, 60), (1984, 2000)))):
        for a, b in L:
            if b - a > 4: k.sweep([k.on(f, s, 0, 60) for s in (a, b)], [(d + (1 if d else 0), z) for d, z in RAIL], "white")
def ceiling(k):
    """coffers around a round sky with a golden sun"""
    Z = 699; cells = [(i, j) for i in range(-2, 3) for j in range(-2, 3) if max(abs(i), abs(j)) == 2]; H = lambda i, j, r=150: rect(CX + i * 340 - r, CY + j * 340 - r, CX + i * 340 + r, CY + j * 340 + r); C = Point(CX, CY).buffer(480, 16)
    k.slab(rect(CX - 870, CY - 870, CX + 870, CY + 870).difference(U([H(*c) for c in cells])).difference(C), Z - 26, Z + .4, "white")
    k.sweep([(CX + a * 870, CY + b * 870, Z) for a, b in ((-1, -1), (-1, 1), (1, 1), (1, -1))], CORNICE(1.5), "white", closed=True, wall=True)
    for i, j in cells:
        k.ceiling(H(i, j, 149.9), Z, "sealight"); k.sweep([(CX + i * 340 + a * 150, CY + j * 340 + b * 150, Z - 1) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], CORNICE(.9), "white", closed=True, wall=True); k.slab(ring(H(i, j, 153), 2), Z - 27.4, Z - 26, "gilded")
        if abs(i) + abs(j) < 4: k.lathe(CX + i * 340, CY + j * 340, Z - 1, [(0, -9), (7, -8), (10, -4.5), (22, -6.5), (30, -4), (33, -1), (34, .4)], "gilded", 16)
    ro = lambda r, n=64: [(CX + r * math.cos(2 * math.pi * i / n), CY + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
    k.ceiling(Polygon(ro(479)), Z, "sea"); k.sweep([(*p, Z - 1) for p in ro(480)], CORNICE(1.7), "white", closed=True, wall=True); k.slab(Polygon(ro(492), [ro(483)]), Z - 28, Z - 26, "gilded"); k.slab(Polygon(ro(452), [ro(446)]), Z - 4, Z - .9, "gilded")
    for p in sun(118, 428, 40, w=.66, short=.7, c=(CX, CY)): k.slab(p, Z - 4, Z - .7, "gilded")
    k.slab(Polygon(ro(128, 40)), Z - 7, Z - .5, "white"); k.slab(Polygon(ro(120, 40), [ro(112, 40)]), Z - 9, Z - 7, "gilded"); k.lathe(CX, CY, Z - 7, [(0, -12), (22, -12), (40, -5), (70, -6), (78, -2), (80, .5)], "gilded", 32)
    k.prop("mi_salon_chandelier", CX, CY, Z - 17, 0, 1.06); k.lamp(CX, CY, 492, 13000, 1900, WARM); k.lamp(CX, CY, 604, 6000, 1100, WARM)
    for i in (-2, 2):
        for j in (-2, 2): x, y = CX + i * 340, CY + j * 340; k.prop("mi_salon_chandelier", x, y, Z - 1, 20 * i, .66); k.lamp(x, y, 558, 7000, 1500, WARM)
def floor(k):
    Q = lambda r: rect(CX - r, CY - r, CX + r, CY + r); Z = 1
    k.floor(Q(812).difference(Q(800)), Z, "brass", up=.45); k.floor(Q(800).difference(Q(752)), Z, "walnut_dark", up=.45); k.floor(Q(752).difference(Q(746)), Z, "brass", up=.45)
    disc = lambda r: Point(CX, CY).buffer(r, 24); k.floor(Q(746).difference(disc(520)), Z, "parquet_diag", up=.45); k.floor(disc(520).difference(disc(512)), Z, "brass", up=.45); k.floor(disc(512).difference(disc(452)), Z, "rosewood", up=.45); k.floor(disc(452).difference(disc(446)), Z, "brass", up=.45); k.floor(disc(446), Z, "oak", up=.45)
    for n, r, a0, u in ((8, 300, 22.5, .8), (4, 400, 45, 1.15), (4, 440, 0, 1.5)):        # compass of wood: every point has a light and a dark side
        for i in range(n):
            a = math.radians(a0 + 360 * i / n); e = math.pi / max(n, 4) * .999; r1 = 92 if n == 4 else 120; tip = (CX + r * math.cos(a), CY + r * math.sin(a))
            for q, m in ((1, "walnut_dark"), (-1, "parquet")): k.floor(Polygon([(CX, CY), tip, (CX + r1 * math.cos(a + q * e), CY + r1 * math.sin(a + q * e))]), Z + .35, m, up=u, turn=a * 57.3)
    for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):        # fans in the corners
        c = Point(CX + a * 746, CY + b * 746); K = Q(745.9); k.floor(c.buffer(190, 16).difference(c.buffer(184, 16)).intersection(K), Z + .35, "brass", up=.5); k.floor(c.buffer(184, 16).intersection(K), Z + .35, "rosewood", up=.5)
        a0 = math.degrees(math.atan2(-b, -a)); [k.floor(p, Z + .8, "oak", up=.5) for p in sun(30, 168, 7, a0 - 42, a0 + 42, .7, .99, (c.x, c.y))]
def furniture(k):
    set_table(k, 1552, -1598, 0, out=1); set_table(k, 1912, -1604, 40, True, (20, 130, 250)); set_table(k, 2632, -1600, 15, False, (20, 110, 200), 2); set_table(k, 2990, -1602, 70, True)
    set_table(k, 1600, 196, 30, True, (20, 110, 290), 1); set_table(k, 1948, 200, 0); set_table(k, 2662, 200, 55, False, (20, 130, 250), 0); set_table(k, 3020, 198, 10, True)
    set_table(k, 1432, -1362, 25, False, (20, 110, 290), 0)
    palm(k, 1384, -1646, 0); palm(k, 3268, -1640, 100); palm(k, 1386, -1010, 200, .8); palm(k, 1386, -498, 300, .8)
    k.prop("mi_salon_piano", 3222, -404, 1, 180); k.prop("mi_salon_drums", 3281, -1046, 1, 180); k.prop("mi_salon_bass", 3327.6, -1190, .4, 180)
    for i, y in enumerate((-962, -1044, -1126)): k.prop("mi_salon_stand", 3180 + (4, 0, 6)[i], y, 1, 180 + (4, 0, -5)[i]); k.prop("mi_salon_chair", 3219, y + (2, -3, 4)[i], 1, 180 + (6, -9, 3)[i])
    for f, s in ((S, 400), (S, 1120), (S, 1852), (N, 490), (N, 1570), (W, 435), (W, 1305), (W, 1660)): at(k, f, s, 46, 205, 420, 420)
    [at(k, f, s, 30, z, 500, 420) for f, s, z in ((N, 1030, 354), (W, 1055, 382), (E, 262, 344), (E, 1738, 344))]
# ================================================================ STAGE
# The scenery of the last show is still lit: Rio at sunset, painted on wood. To remember: the sun behind the Sugarloaf.
def stage(k):
    F = (3746, -1200, 0, 1); x0, x1, z0, z1 = .5, 999.5, 48, 560; A = rect(x0, z0 + 1, x1, z1 - 1); n = [0]
    def layer(shape, mat, turn=0):
        d = .1 + .72 * n[0]; n[0] += 1; k.plate(F, shape.intersection(A) if hasattr(shape, "intersection") else shape, d if n[0] > 1 else .1, d + .72, mat, wall=True)
    top = lambda f, lo=z0: Polygon([(0, lo), *[(s, f(s)) for s in range(0, 1001, 10)], (1000, lo)])
    c = (590, 268); wave = lambda h, a, l, p=0.: lambda s: h + a * math.sin(s * 2 * math.pi / l + p)
    layer(A, "seamid"); layer(top(wave(470, 10, 640)), "sealight"); layer(top(wave(405, 9, 560, 1)), "rose"); layer(top(wave(345, 8, 700, 2)), "coral"); layer(top(wave(292, 6, 500, 3)), "ochre")
    layer(U(sun(60, 560, 26, -6, 186, .5, .8, c)), "ochre"); layer(Point(c).buffer(92, 24), "gilded"); layer(Point(c).buffer(84, 24), "lit_soft")
    peak = lambda s0, h, w, p=2.: lambda s: h * math.exp(-abs((s - s0) / w) ** p)
    layer(top(lambda s: 196 + max(peak(150, 190, 120, 1.5)(s), peak(330, 90, 110)(s), peak(900, 120, 150)(s), 20 + 8 * math.sin(s / 40))), "seamid")
    sugar = lambda s: max(peak(752, 232, 74, 2.7)(s), peak(628, 88, 62, 2.4)(s), peak(872, 54, 90)(s)); layer(top(lambda s: 168 + sugar(s)).difference(rect(0, 0, 1000, 168)), "sea")
    layer(U([LineString([(628, 255.5), (690, 312), (752, 399.5)]).buffer(1, cap_style=2), rect(676, 292, 694, 302)]), "ink")        # the cable car
    layer(top(wave(180, 2, 90)), "seamid"); layer(U([LineString([(s, z + 3 * math.sin(s / 14 + z)) for s in range(int(c[0] - w), int(c[0] + w) + 1, 6)]).buffer(h) for z, w, h in ((170, 96, 2.4), (158, 74, 2.6), (145, 84, 2.8), (131, 52, 3), (117, 62, 3.2))]), "lit_soft")
    # the foreground stands a little in front: beach with the waves of Copacabana and palms
    beach = lambda s: 92 + 16 * math.cos(s * 2 * math.pi / 1000) + 5 * math.sin(s / 60); k.plate(F, top(beach), 10.4, 12, "white", side="white", wall=True); k.box_on(F, 1, 999, .1, 10.6, 49.2, 54, "ink")
    for z in (56, 72): k.plate(F, LineString([(s, z + 5 * math.sin(s * 2 * math.pi / 90)) for s in range(4, 997, 8)]).buffer(4.2, cap_style=2, join_style=2).intersection(rect(1, 49.3, 999, 92)), 12, 12.6, "ink", wall=True)
    def tree(s, lean, h, r):
        P = [(s + lean * (t ** 1.8), 60 + h * t) for t in [i / 10 for i in range(11)]]; e = P[-1]; L = [Polygon([(x - 7 + 3 * i / 10, z) for i, (x, z) in enumerate(P)] + [(x + 7 - 3 * i / 10, z) for i, (x, z) in reversed(list(enumerate(P)))])]
        for a in (-62, -30, -4, 24, 52, 82, 112, 140, 168, 196, 228): t = math.radians(a); Q = [(e[0] + r * q * math.cos(t) * .95, e[1] + r * q * math.sin(t) * .62 - r * .5 * q * q) for q in [i / 8 for i in range(9)]]; w = [1.5, 7, 9, 9.5, 9, 7.5, 5.5, 3, .4]; L.append(Polygon([(x, z + v * .5) for (x, z), v in zip(Q, w)] + [(x, z - v) for (x, z), v in reversed(list(zip(Q, w)))]).buffer(0))
        return U(L + [Point(e).buffer(9, 6)])
    trees = U([tree(96, 70, 330, 128), tree(60, -14, 250, 104), tree(925, -62, 300, 120)]).intersection(rect(1, 58, 999, 556)); k.plate(F, trees, 12.8, 14, "ink", wall=True)
    # curtains on their rail, borders under the ceiling, painted wings at both ends
    k.tube([(3361, -1199.8, 473), (3361, -200.2, 473)], 1.6, "brass", 8); [k.box((3359.5, y - 1.5, 473), (3362.5, y + 1.5, 559.5), "brass") for y in (-1030, -700, -370)]
    k.prop("mi_salon_stage_l", 3373, -204.5, 49, 180); k.prop("mi_salon_stage_r", 3373, -1195.5, 49, 180)
    for x, z in ((3478, 478),): k.slab((x, -1199.6, x + 4, -200.4), z, 559.4, "velvet_sea"); k.slab((x - .8, -1199.6, x + 4.8, -200.4), z - 5, z, "gilded")
    for x in (3544,): [k.box((x, a, 560 - 22), (x + 5, b, 559.4), "iron") for a, b in ((-1199.6, -200.4),)]; [pot(k, x + 2.5, y, 538) for y in (-1000, -800, -600, -400)]
    for y in (-800, -600): k.lamp(3562, y, 502, 5500, 900, CREAM)
    [k.lamp(3366, y, 62, 2200, 700, WARM) for y in (-998, -402)]
def pot(k, x, y, z):
    """a small lamp of the theatre under its bar"""
    k.cyl(x, y, z - 9, z, 1, "iron", 8); k.lathe(x, y, z - 27, [(7, 0), (7.4, 1), (6, 12), (2, 18.4)], "iron", 12); k.cyl(x, y, z - 27.8, z - 26.8, 5.6, "lit", 12)
# ================================================================ CINEMA
# The film had just ended when the lights went on: FIM is still on the screen. To remember: the golden arches that run towards it.
CS, CE, CN, CW = (1500, 332, 1, 0), (3500, 332, 0, 1), (3500, 2132, -1, 0), (1500, 2132, 0, -1); LEDGE = 330; XS = 3410
def tunnel(o, low=LEDGE, R=230, n=10):
    """inside of a shell in the cut of the hall, (s on the screen wall, height)"""
    return Polygon([(o, low), (1800 - o, low), *[(1800 - o - R + R * math.cos(t), 699 - o - R + R * math.sin(t)) for t in [math.pi / 2 * i / n for i in range(n + 1)]], *[(o + R - R * math.sin(t), 699 - o - R + R * math.cos(t)) for t in [math.pi / 2 * i / n for i in range(n + 1)]]])
def cinema(k):
    L = (XS - 1500) / 5; full = rect(.2, LEDGE, 1799.8, 699.4); off = lambda i: 10 + 13 * i
    for i in range(5):
        x = 1500 + L * (i + 1); f = (x, 332, 0, 1); hole = tunnel(off(i)); k.plate(f, full.difference(hole.union(rect(off(i), LEDGE - 9, 1800 - off(i), LEDGE + 9))), .1, L - .1, ("rose", "ivory")[i % 2])
        if i: k.plate(f, tunnel(off(i) - 7, LEDGE + 1).difference(tunnel(off(i) - 2.5, LEDGE - 9)), L - .6, L + 1.2, "lit_soft"); k.plate(f, tunnel(off(i) - 2.4, LEDGE + 1).difference(tunnel(off(i) + .8, LEDGE - 9)), L - .6, L + 2, "gilded")        # a line of light on every step
        for q in (-1, 1): saucer(k, 1500 + L * (i + .5), 1232 + q * 380, 699 - off(i))
        for g, t in ((CS, 0), (CN, 1)): a, b = (L * i, L * (i + 1)) if not t else (2000 - L * (i + 1), 2000 - L * i); k.box_on(g, a + .1, b - .1, 0, off(i) + 5, LEDGE - 8, LEDGE - .2, "gilded")
    walls(k); screen(k); back(k)
def saucer(k, x, y, z): k.lathe(x, y, z, [(0, -15), (26, -14.5), (30, -12), (30, -9.5), (44, -9), (47, -6.5), (47, -4), (62, -3.5), (64, -1.5), (64, .4)], "gilded", 28); k.lathe(x, y, z, [(0, -19), (18, -17.5), (25, -14.2)], "lit", 24); k.lamp(x, y, z - 46, 4200, 1300, WARM)
def walls(k):
    L = (XS - 1500) / 5
    for g, f in enumerate((CS, CN)):
        X = (lambda s: s) if f is CS else (lambda s: 2000 - s); span = lambda a, b: (min(X(a), X(b)), max(X(a), X(b))); doors = [(700, 900)] if f is CS else []
        free = [(0, 688), (912, XS - 1500)] if doors else [(0, XS - 1500)]
        for a, b in free: a, b = span(a, b); m = max(1, round((b - a) / 68)); k.plate(f, rect(a + .1, 14, b - .1, 146), 0, 1.6, "panel_dark", at=(-a, 146), fit=((b - a) / m, 132), wall=True); k.box_on(f, a + .1, b - .1, 0, 3, 1, 14, "walnut_dark"); k.box_on(f, a + .1, b - .1, 0, 4, 146, 151, "gilded")
        for j, c in enumerate((214, 240, 266)):        # three waves of gold, higher and higher towards the screen
            amp = lambda x: 5 + 32 * (x / 1910) ** 1.4; P = [(X(x), c + amp(x) * math.sin(x / (84 + 20 * x / 1910) + j * .35)) for x in range(2, XS - 1500, 9)]; k.plate(f, LineString(P).buffer(3.4 - j * .7, cap_style=2, join_style=2), 0, 1.2 + j * .4, ("gilded", "ochre", "gilded")[j], wall=True)
        for i in range(5):
            s = X(L * (i + .5)) if not (doors and i == 2) else X(L * 2.5 + 40)
            if doors and i == 1: s = X(L * 1.5 + 40)
            k.box_on(f, s - 19, s + 19, 0, 5, 1, LEDGE - 8, "walnut_dark"); k.box_on(f, s - 15, s + 15, 5, 6.4, 20, LEDGE - 14, "walnut"); on(k, f, "mi_salon_deco", s, 6.3, 240, 1.25)
    cdoor(k, CS, 700, 900, 150)
def cdoor(k, f, a, b, h): frame(k, f, [(b, 1), (b, h), (a, h), (a, 1)], 12, "gilded"); k.box_on(f, a - 14, b + 14, 0, 7, h + 12, h + 17, "walnut_dark")
def screen(k):
    """four arches of gold inside each other, a line of light behind every edge, in the middle the screen. Seen from the hall s runs to the LEFT: letters are mirrored"""
    f = CE; Z = 40.2; D = 90
    k.slab([(3499.8, 332.2), (3499.8, 2131.8), (XS, 2131.8), *[(XS - 34 * math.sin(math.pi * i / 20), 2131.8 - 1799.6 * i / 20) for i in range(1, 20)], (XS, 332.2)], .2, 40, "walnut_dark", solid=True)
    k.slab((XS + 1, 332.2, 3499.8, 2131.8), 40, 699, CLIP, solid=True)        # nobody climbs into the picture
    way = [(XS, 332.4), *[(XS - 34 * math.sin(math.pi * i / 20), 332.2 + 1799.6 * i / 20) for i in range(1, 20)], (XS, 2131.6)]
    for z, h, m in ((32, 5, "gilded"), (20, 3, "gilded"), (26.5, 2.4, "lit_soft"), (1, 9, "gilded")): k.sweep([(*p, z) for p in way], [(-.5, 0), (1.6, 0), (1.6, h), (-.5, h)], m)
    hole = lambda j, g=0, lo=Z - 9: Polygon([(900 - (800 - 64 * j) + g, lo), (900 + (800 - 64 * j) - g, lo), *dome(900, 800 - 64 * j - g, 250, 652 - 40 * j - g, 30)]); full = rect(.2, Z, 1799.8, 699)
    for j in range(4):
        d = D - 16 * j; k.plate(f, full.difference(hole(j)), d - 15.9, d, ("ivory", "rose", "ivory", "gilded")[j]); k.plate(f, hole(j, -5).difference(hole(j, .8)).intersection(full), d - .5, d + 1.5, "gilded")
        if j < 3: k.plate(f, hole(j, 1.4).difference(hole(j, 6)).intersection(full), d - 16, d - 14.6, "lit_soft")
    for q in range(-9, 10):        # rays on the first arch, as if the light came from the screen
        a = math.radians(90 + q * 9.4); P = [(900 + r * math.cos(a) * 1.28, 250 + r * math.sin(a) * .74) for r in (660, 900)]; k.plate(f, LineString(P).buffer(4, cap_style=2).intersection(rect(2, 250, 1798, 690)).difference(hole(0, -7)), D - .5, D + 2, "gilded")
    k.plate(f, rect(300, Z, 1500, 660), 0, 1, "velvet_wine", wall=True); k.plate(f, rect(496, 76, 1304, 484), 1, 2.4, "ink"); k.plate(f, rect(510, 90, 1290, 470), 2.4, 3.4, "lit_soft")
    T = lambda P, u: Polygon([(900 - u - x, 205 + z) for x, z in P]); F_ = [(0, 0), (34, 0), (34, 62), (88, 62), (88, 92), (34, 92), (34, 120), (100, 120), (100, 150), (0, 150)]; M_ = [(0, 0), (30, 0), (30, 92), (70, 26), (110, 92), (110, 0), (140, 0), (140, 150), (108, 150), (70, 84), (32, 150), (0, 150)]
    for P, u in ((F_, -170), ([(0, 0), (34, 0), (34, 150), (0, 150)], -38), (M_, 30)): k.plate(f, T(P, u), 3.4, 4, "ink")
    for z, h, w in ((392, 3, 260), (382, 1.5, 230), (168, 3, 260), (178, 1.5, 230)): k.box_on(f, 900 - w, 900 + w, 3.4, 4, z - h, z + h, "ink")
    k.tube([k.on(f, s, 13, 482) for s in (1490, 310)], 1.5, "brass", 8); on(k, f, "mi_salon_cine_l", 1480, 2, Z); on(k, f, "mi_salon_cine_r", 320, 2, Z)
    k.lamp(3476, 1232, 280, 4200, 1100, CREAM); [k.lamp(3374, y, 58, 1500, 620, WARM) for y in (760, 1704)]
    for i, r in enumerate(range(520, 1900, 230)):        # the floor: rings of light carpet like waves that leave the screen
        C = Point(XS, 1232); A = rect(1500.5, 332.5, XS, 2131.5); k.floor(C.buffer(r + 70, 24).difference(C.buffer(r, 24)).intersection(A), 1, "carpet_sea", up=.5); k.floor(C.buffer(r, 24).difference(C.buffer(r - 7, 24)).intersection(A), 1, "ochre", up=.5)
def poster(k, f, s, z, kind, words):
    """a film poster 84 x 126 in a golden frame, painted in four colors"""
    A = rect(s - 42, z, s + 42, z + 126); I = A.buffer(-.4, join_style=2); q = 1.2; M = lambda p: affinity.translate(affinity.scale(p, q, q, origin=(0, 0)), s, z).intersection(I); back, a, b, c = (("sealight", "coral", "sea", "ochre"), ("ochre", "ink", "wine", "white"), ("ink", "gilded", "coral", "white"))[kind]; k.plate(f, A.buffer(1, join_style=2), 0, 1.6, back, wall=True); frame(k, f, [(s + 42, z), (s + 42, z + 126), (s - 42, z + 126), (s - 42, z)], 6, "gilded", True)
    if kind == 0: k.plate(f, M(Point(-6, 64).buffer(21, 12)), 1.6, 2.1, a, wall=True); k.plate(f, M(Polygon([(-40, 18), (-40, 26), (-20, 44), (-8, 40), (12, 74), (24, 50), (40, 30), (40, 18)])), 2.1, 2.6, b, wall=True)
    if kind == 1: k.plate(f, M(Polygon([(-24, 24), (24, 24), (19, 60), (13, 82), (-13, 82), (-19, 60)])), 1.6, 2.1, a, wall=True); k.plate(f, M(Point(0, 62).buffer(10, 10)), 2.1, 2.6, c, wall=True); k.plate(f, M(rect(-30, 21, 30, 28)), 2.1, 2.6, b, wall=True)        # the night train
    if kind == 2: group(k, f, [M(p) for p in sun(13, 52, 16, c=(0, 62))], 1.6, 2.1, a); k.plate(f, M(Point(0, 62).buffer(11, 10)), 1.6, 2.4, b, wall=True)
    k.plate(f, M(rect(-40, 0, 40, 18)), 1.6, 3, c, wall=True); k.text(words, *k.on(f, s, 3.8, z + 11), math.degrees(math.atan2(f[2], -f[3])), 19, "40 26 20 255")
def back(k):
    f = CW
    for a, b in ((0, 558), (746, 1800)): m = round((b - a) / 68); k.plate(f, rect(a + .1, 14, b - .1, 146), 0, 1.6, "panel_dark", at=(-a, 146), fit=((b - a) / m, 132), wall=True); k.box_on(f, a + .1, b - .1, 0, 3, 1, 14, "walnut_dark"); k.box_on(f, a + .1, b - .1, 0, 4, 146, 151, "gilded")
    cdoor(k, f, 572, 732, 150); c = (900, 372); room = tunnel(off_(0) + 2, 312)
    for p in sun(120, 1000, 25, 3, 177, .5, .999, c): k.plate(f, p.intersection(room), 0, 1.4, "ochre", wall=True)
    k.box_on(f, 11, 1789, 0, 4, 304, 311, "gilded"); k.plate(f, rect(760, 312, 1040, 432), 0, 9, "walnut_dark", wall=True); k.plate(f, ring(rect(766, 318, 1034, 426), 3), 9, 10, "gilded", wall=True)        # the room of the projector, its beam spreads over the wall
    for s, w in ((812, 15), (900, 24), (988, 15)): k.plate(f, rect(s - w, 352, s + w, 352 + 1.5 * w), 9, 9.7, "lit_soft", wall=True); k.plate(f, ring(rect(s - w - 5, 347, s + w + 5, 357 + 1.5 * w), 5), 9, 12, "gilded", wall=True)
    for i, (s, t) in enumerate(((140, 0), (300, 2), (460, 1), (860, 1), (1060, 0), (1260, 2), (1460, 1), (1660, 0))): poster(k, f, s, 165, t, ("LUA DE MAIO", "O TREM DA SERRA", "NOITE DE GALA")[t])
    for x in (1500, 1541): [k.prop("mi_salon_seat", x - .8, y, 1) for y in [400 + 108 * i for i in range(9) if i != 4] + [1664 + 108 * i for i in range(4)]]
off_ = lambda i: 10 + 13 * i
def build(k): salon(k); stage(k); cinema(k)
