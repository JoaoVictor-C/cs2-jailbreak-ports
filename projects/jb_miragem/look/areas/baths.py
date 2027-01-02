"""OLD BATHS and THE POOL: the yard of the prisoners. Roman bath meets Art Deco: sea green tiles, white iron under glass, a lion in the sun.
OLD BATHS: in the night they let the water out of the pool, so that nobody could hide in it. Only the lion still pours. To remember: the lion in his sun of mosaic, on the axis of the pool.
THE POOL: 48 people now walk where the lanes were. To remember: the same sun on the floor, around the drain."""
import math, random, sys
import shapely
from shapely.geometry import LineString, Point, Polygon, box as rect
from shapely.ops import unary_union as U
from kit import CASING_, PICTURE, RAIL, arc
X0, X1, Y0, Y1, TOP = -2900, -900, -560, 560, 560; PX0, PY0, PX1, PY1, DEEP = -2420, -400, -1220, 170, -96; POOL = rect(PX0, PY0, PX1, PY1)
FS, FN, FW, FE = (0, Y0, 1, 0), (0, Y1, -1, 0), (X0, -115, 0, -1), (X1, 0, 0, 1)        # the walls: s = x, -x, -115 - y, y
RIBS = [-2770 + 360 * i for i in range(6)]; WINS = [-2590 + 360 * i for i in range(5)]; ROOMS = [-2775, -2499, -2228, -1776, -1530, -1307]; OPEN2 = (-2499, -1530); PASS = (-2092, -1922)
FINE = ["run through baths_baths_ladder"]        # the thin rails of the pool ladders: nobody shall get stuck on the edge
BOX = ((-2912, -590, -110), (-893, 590, 600))
VIEWS = {"face": (-2790, -150, 170, -4, 160), "door": (-930, -175, 64, 2, 180), "lion": (-2560, -60, 64, -12, 196), "pool": (-1480, 60, -32, -10, 200), "east": (-2760, 330, 64, -4, 338), "balcony": (-1010, 420, 240, 14, 205), "south": (-1700, 330, 64, -10, 250), "north": (-1850, -500, 64, -8, 75), "above": (-950, -520, 530, 32, 150)}
STYLES = {"OLD BATHS": dict(floor="marble", step="marble", wall="ivory", ceiling="coffer", dado=("tile_sea", 150), fit=62, skirt="marble_sea", rail="white", cornice=("white", 1.), casing=None, jamb="white"), "THE POOL": dict(floor="baths_pool", wall="tile_mid", step="marble", plain=True)}
LIT = {"OLD BATHS"}
MATERIALS = dict(baths_pool=dict(src="rounded_square_tiled_wall", color="#a9d3c6", units=48, px=1024, rough=(.4, 0), contrast=.8), baths_waves=dict(draw="calcada", a="#ece3cf", b="#2f7a71", units=256, px=2048), baths_water=dict(draw="flat", color="#dcf3ec", alpha=.5, rough=(0, .05)))
DIGITS = {"1": [[(.15, .75), (.5, 1), (.5, 0)]], "2": [[(0, .8), (.15, .97), (.5, 1), (.85, .97), (1, .75), (.9, .5), (0, 0), (1, 0)]], "3": [[(0, 1), (1, 1), (.45, .6), (.85, .52), (1, .3), (.85, .05), (.5, 0), (.1, .04), (0, .18)]], "4": [[(.75, 0), (.75, 1), (0, .3), (1, .3)]], "5": [[(.95, 1), (.1, 1), (.05, .55), (.5, .62), (.9, .52), (1, .3), (.85, .05), (.5, 0), (0, .08)]], "6": [[(.8, 1), (.3, .75), (.05, .35), (.15, .08), (.5, 0), (.85, .08), (1, .3), (.85, .52), (.5, .58), (.1, .45)]]}
def plan(k):
    k.hide(-2710, 290, -1370, 410, 0, 20, ("linen",)); k.hide(-2570, -510, -2490, -430, 0, 95); k.hide(-2905, -65, -995, 480, 170, 215, ("rail",)); k.hide_text("OLD BATHS", "SILENCE")
ring = lambda c, a, b, n=24: Point(c).buffer(b, n).difference(Point(c).buffer(a, n))
def arched(w, spring, z0=0, n=20): return Polygon([(w, z0), *arc(0, spring, w, 0, 180, 2 * n), (-w, z0)])
def sun(c, r, R, n, inside, share=.5, turn=0.): return U([Polygon([(c[0] + q * math.cos(a), c[1] + q * math.sin(a)) for q, a in ((r, t - w / 2), (R, t - w / 2), (R, t + w / 2), (r, t + w / 2))]) for i in range(n) for w in [2 * math.pi / n * share] for t in [2 * math.pi * (i + turn) / n]]).intersection(inside)
def along(k, f, pts, prof, mat, closed=False, d=0): return k.sweep([k.on(f, s, d, z) for s, z in pts], prof, mat, (-f[3], f[2], 0), closed=closed)        # a moulding on a wall. Way with the opening on its LEFT when the profile is (-away, out)
def around(k, f, a, b, lo, hi, w=8.4, mat="white", door=False, d=0):
    """frame of a window or door"""
    along(k, f, [(b, lo), (b, hi), (a, hi), (a, lo)], [(-x, y) for x, y in CASING_(w)], mat, d=d); k.box_on(f, a - w - 1.4, b + w + 1.4, 0, 4, hi + w - .2, hi + w + 2, mat)
    if not door: k.box_on(f, a - w - 2, b + w + 2, 0, 5.5, lo - 3, lo + .3, mat)
def globe(k, f, s, z, d=0, lm=320): x, y, _ = k.on(f, s, d, 0); k.prop("mi_baths_globe", x, y, z, math.degrees(math.atan2(f[2], -f[3])), .86); k.lamp(*k.on(f, s, d + 24, z + 8), lm, 340, WARM)
WARM = "255 226 186"
# ---------------------------------------------------------------- the glass roof: six iron arches from wall to wall, rings in the corners, bars under the glass
RISE, HALF = 138, 556; R_ = (HALF ** 2 + RISE ** 2) / (2 * RISE); ZC = 540 - R_; under = lambda y: ZC + math.sqrt(R_ ** 2 - y * y)
def roof(k):
    curve = [(y, under(y)) for y in [-HALF + 2 * HALF * i / 32 for i in range(33)]]
    line = LineString(curve); web = [line.buffer(3, cap_style=2), rect(-HALF, 547, HALF, 551)]; y = HALF - 2
    for s in (-1, 1):
        y = HALF - 3
        while y > 130:
            r = 20.
            for _ in range(30): c = y - r; r = (549 - under(c) - 0) / 2 * .97
            y -= 2 * r - 1; web.append(ring((s * (y + r - .5), 549 - r), r - 2.2, r + 1.2, 10)); q = (s * (y + r - .5), 549 - r)
            if r > 30: web.append(ring(q, r * .42, r * .42 + 2.4, 8)); web += [LineString([(q[0] + r * .42 * math.cos(a), q[1] + r * .42 * math.sin(a)), (q[0] + r * math.cos(a), q[1] + r * math.sin(a))]).buffer(1.1, cap_style=2) for a in [math.pi / 4 * i for i in range(8)]]
    web = U(web).intersection(rect(-HALF - 1, 380, HALF + 1, 551))
    for x in RIBS: k.plate((x, 0, 0, 1), web, -2, 2, "iron_white"); k.sweep([(x, y, z) for y, z in curve], [(-3.4, -6), (-3.4, 6), (-.4, 6), (-.4, -6)][::-1], "iron_white", (1, 0, 0)); k.box((x - 6, -HALF, 551), (x + 6, HALF, 555), "iron_white")
    for y in (-400, -250, -100, 50, 200): k.box((X0 + 1, y - 4, 541), (X1 - 1, y + 4, 550.6), "iron_white"); k.box((X0 + 1, y - 1.2, 536), (X1 - 1, y + 1.2, 541.2), "iron_white")
    k.many([((x - 1.3, -402, 550.2), (x + 1.3, 202, 555.6)) for i in range(40) for x in [-2700 + 20 + 40 * i] if min(abs(x - r) for r in RIBS) > 8], "iron_white")
    for lo, hi in (((-2712, -412, 548), (-1088, -400.5, 558.9)), ((-2712, 200.5, 548), (-1088, 212, 558.9)), ((-2712, -400.4, 548), (-2700.5, 200.4, 558.9)), ((-1099.5, -400.4, 548), (-1088, 200.4, 558.9))): k.box(lo, hi, "white")
    for x in RIBS:
        for f, s in ((FS, x), (FN, -x)):        # the capitals the arches stand on
            for w, d, a, b in ((32, 15, 372, 380), (35, 19, 379.8, 390), (39, 24, 389.8, 402)): k.box_on(f, s - w, s + w, 0, d, a, b, "white")
        k.plate(FS, rect(x - 34, 1, x + 34, 24), 0, 17, "marble_sea", solid=True); k.box_on(FS, x - 32, x + 32, 0, 15, 23.8, 30, "white"); k.plate(FS, rect(x - 29, 29.8, x + 29, 372.2), 0, 11, "ivory", solid=True); [k.box_on(FS, x + q - 4.5, x + q + 4.5, 10.8, 13.4, 40, 364, "white") for q in (-17, 0, 17)]
        for i, (w, d, a, b) in enumerate(((29, 12, 360, 372.2), (23, 9.4, 347, 360.2), (16, 6.8, 335, 347.2), (9, 4.4, 324, 335.2))): k.box_on(FN, -x - w, -x + w, 0, d, a, b, "white")
        k.ball(x, Y1 - 3, 323, 4, "brass", 12, 6)
    for x in RIBS[1:5]:
        for y in (-300, 330):
            z = under(y); k.tube([(x, y, z - 2), (x, y, 412)], .8, "brass", 8); k.lathe(x, y, z - 8, [(1, 0), (3.6, 1), (4, 6.5)], "brass", 14); k.prop("mi_baths_pendant", x, y, 411.6); k.lamp(x, y, 364, 1300, 900, WARM)
# ---------------------------------------------------------------- the walls
def walls(k):
    for f, a, b in ((FS, X0, X1), (FN, -X1, -X0)):        # a frieze of painted tiles high on the long walls
        k.box_on(f, a + .5, b - .5, 0, 1, 466, 498, "azulejo_sea"); [k.sweep([k.on(f, a + .5, 0, z), k.on(f, b - .5, 0, z)], [(p, q * 1.6) for p, q in PICTURE], "white") for z in (465, 499)]
    gable = [(y, under(y)) for y in [-HALF + 2 * HALF * i / 32 for i in range(33)]]
    for f, o in ((FW, -115), (FE, 0)):        # the arch of the iron again on both ends
        G = [((o - y) if f is FW else y, z) for y, z in gable]; G = G[::-1] if f is FW else G; k.plate(f, Polygon([*G, (G[-1][0], 547), (G[0][0], 547)]), 0, 1, "sealight", wall=True); along(k, f, G, [(-4, 0), (-4, 3), (-1, 5), (2, 5), (5, 2), (5, 0)], "white")
    for x in WINS:        # five high windows to the lake, round heads, with a fan of iron bars
        a, b, r = x - 110, x + 110, 110; c = k.arch(FS, a, b, 330, 441.5, "white", -5.2, .4, 24); way = [(b, 60), *c[::-1], (a, 60)]; along(k, FS, way, [(-p, q) for p, q in CASING_(10)], "white")
        k.box_on(FS, a - 14, b + 14, 0, 8, 56, 60.4, "marble"); k.box_on(FS, x - 9, x + 9, 0, 7, 437, 463.6, "white")
        H = Point(x, 330).buffer(112, 20).intersection(rect(a, 330, b, 440)); q = [rect(a, 60, a + 4, 440), rect(b - 4, 60, b, 440), rect(a, 60, b, 65), rect(a, 436, b, 440), rect(a, 327, b, 333), ring((x, 330), 34, 37, 16).intersection(H), ring((x, 330), 106, 112, 24).intersection(rect(a, 330, b, 440)), *[rect(a + 55 * i - (1.8 if i == 2 else 1), 62, a + 55 * i + (1.8 if i == 2 else 1), 330) for i in (1, 2, 3)], *[rect(a + 1, z - 1, b - 1, z + 1) for z in (128, 194, 261)], *[LineString([(x + 35 * math.cos(t), 330 + 35 * math.sin(t)), (x + 110 * math.cos(t), 330 + 109 * math.sin(t))]).buffer(1, cap_style=2) for t in [math.pi * i / 6 for i in range(1, 6)]]]
        k.plate(FS, U(q), -10.7, -5.4, "iron_white"); k.prop("mi_baths_radiator", x, Y0, 1, 90)
    for i, x in enumerate(RIBS): globe(k, FS, x, 212, 13.2) if i in (1, 2, 3, 4) else None
    for x in ROOMS:        # the windows of the guests: open ones above, shutters where nobody lives
        s = -x; around(k, FN, s - 50, s + 50, 46, 130); around(k, FN, s - 50, s + 50, 222, 306, d=0)
        if x not in OPEN2:        # the bars of real windows come from the side of the rooms
            k.box_on(FN, s - 50.5, s + 50.5, 0, .8, 221.6, 306.5, "sea")
            for q in (-25.2, 25.2): B = rect(s + q - 24.6, 222.6, s + q + 24.6, 305.6); k.plate(FN, B.difference(B.buffer(-4.4, join_style=2)).union(rect(s + q - 24, 262, s + q + 24, 266)), .7, 3, "iron_sea"); k.many([((x - q - 20, Y1 - 2.2, z), (x - q + 20, Y1 - .9, z + 2.6)) for z in [227.6 + 3.5 * j for j in range(10)] + [267 + 3.5 * j for j in range(10)]], "iron_sea"); k.ball(x - q + math.copysign(18.4, q), Y1 - 3.6, 264, 1, "brass", 8, 6)
    for z, h in ((1, 140), (177, 316)): around(k, FN, -PASS[1], -PASS[0], z, h, 8.4, door=True)
    for i in range(5):        # fields between the corbels, the middle one speaks
        m = -(RIBS[i] + 180); Q = [(m - 128, 340), (m + 128, 340), (m + 128, 446), (m - 128, 446)]; along(k, FN, Q, [(0, 0), (0, 2.4), (3, 3), (5, 1), (5, 0)], "white", True); k.box_on(FN, m - 124, m + 124, 0, .8, 344, 442, "sealight")
        if i == 2: k.text("SILENCE", -m, Y1 - 1.8, 396, 270, 84)
        else: k.plate(FN, sun((m, 393), 15, 30, 16, rect(m - 99, 344, m + 99, 442)).union(Point(m, 393).buffer(11, 8)), .7, 1.5, "white"); [k.box_on(FN, m + q * 72 - 36, m + q * 72 + 36, .7, 1.5, 393 + e, 394.6 + e, "white") for q in (-1, 1) for e in (-6, 0, 6)]
# ---------------------------------------------------------------- the one thing: the lion in his sun, on the axis of the pool
def picture_lamp(k, f):
    """a brass arm out of the keystone with a long shade: it shines on the face of the lion"""
    k.tube([k.on(f, 0, 30, 396), k.on(f, 0, 48, 404), k.on(f, 0, 66, 402), k.on(f, 0, 74, 390)], 1.3, "brass", 10); k.sweep([k.on(f, -20, 74, 386), k.on(f, 20, 74, 386)], [(-5, -4), (-6, -3.4), (-3.6, 4), (0, 6), (3.6, 4), (6, -3.4), (5, -4)], "brass"); k.box(k.on(f, -18, 70.4, 380.6), k.on(f, 18, 77.6, 382.4), "lit"); k.lamp(*k.on(f, 0, 76, 360), 700, 420, WARM)
def lion(k):
    f = FW; C = (0, 172); IN, OUT = arched(140, 250), arched(172, 250); k.plate(f, IN.buffer(1).intersection(rect(-200, 1, 200, 999)), 0, 5, "mosaic_sea", wall=True); k.plate(f, OUT.difference(IN).intersection(rect(-200, 1, 200, 999)), 0, 24, "marble", "white", solid="default")
    k.plate(f, sun(C, 66, 400, 32, IN.buffer(-.2).intersection(rect(-200, 30, 200, 999)), .5, .5), 4.9, 5.9, "mosaic"); k.plate(f, ring(C, 58, 67, 32), 4.9, 7.4, "brass"); k.plate(f, Point(C).buffer(58.2, 32), 4.9, 6.4, "gilded")
    for w, prof in ((140, [(-4, 0), (-4, 2), (-1, 3.4), (.4, 2), (.4, 0)]), (172, [(-.4, 0), (-.4, 2.4), (-3, 4), (-7, 3), (-8, 0)][::-1])): along(k, f, [(w, 1), *arc(0, 250, w, 0, 180, 40), (-w, 1)], [(-a if w == 140 else -a, b) for a, b in prof], "white", d=23.9)
    k.plate(f, arched(163, 250).difference(arched(151, 250)).intersection(rect(-200, 26, 200, 999)), 23.9, 24.7, "azulejo_sea"); [k.plate(f, rect(s * 156 - 19, 1, s * 156 + 19, 26), 0, 27.4, "marble_sea", solid=True) for s in (-1, 1)]
    k.plate(f, Polygon([(-10, 384), (10, 384), (16, 436), (-16, 436)]), 0, 31, "marble"); k.plate(f, Polygon([(-5, 390), (5, 390), (9, 429), (-9, 429)]), 30.8, 32.4, "gilded")
    for w, d, a, b in ((22, 22, 82, 94.2), (28, 30, 94, 106.2), (34, 38, 106, 118.2), (40, 46, 118, 130)): k.box_on(f, -w, w, 4, d, a, b, "marble")
    k.box_on(f, -40.6, 40.6, 45.8, 46.8, 126, 128, "brass"); x, y, _ = k.on(f, 0, 23.6, 0); k.prop("lion_head", x, y, 129.8, 0, 4.4, solid=False, probed=False)
    k.box_on(f, -17, 17, 45.6, 56, 119.4, 121, "brass"); [k.box_on(f, s * 16 - 1, s * 16 + 1, 45.6, 56, 120.8, 124, "brass") for s in (-1, 1)]; W = [(44, 121.6), (55, 121.7), (59, 119), (63, 108), (66.4, 90), (69.4, 65), (72, 26)]
    k.sweep([k.on(f, 0, d, z) for d, z in W], [(-.5, -14.6), (.5, -14.6), (.5, 14.6), (-.5, 14.6)], "baths_water", (0, 1, 0))
    E = lambda a, b, e=4: shapely.transform(Point(0, 0).buffer(1, 24), lambda p: p * (a, b)).intersection(rect(-200, e, 200, 200)); flat = lambda p: shapely.transform(p, lambda q: __import__("numpy").column_stack((f[0] + q[:, 1], f[1] - q[:, 0])))
    k.slab(flat(E(118, 100).difference(E(108, 90))), 1, 31, "marble", "mosaic_sea", solid="default"); k.slab(flat(E(121, 103).difference(E(105.5, 87.5))), 30.8, 35.5, "marble"); k.slab(flat(E(119.4, 101.4, 3).difference(E(112, 94))), 24, 26.4, "brass"); k.slab(flat(E(119.6, 101.6, 3).difference(E(112, 94))), .8, 6, "marble_sea")
    k.slab(flat(E(108.2, 90.2)), .9, 14, "mosaic_sea", solid=True); k.slab(flat(E(108.3, 90.3)), 25, 26, "water_pool", "water_pool"); [k.slab(shapely.transform(ring((0, 0), r, r + 1.4, 12), lambda q: q * (.8, 1.15) + k.on(f, 0, 73, 0)[:2]), 25.9, 26.5, "white") for r in (12, 19)]
    x, y, _ = k.on(f, -62, 52, 0); k.prop("rubber_duck_toy", x, y, 24.6, 35, .8, solid=False); [globe(k, f, s, 206) for s in (-204, 204)]; picture_lamp(k, f)
    for s in (305, -305):        # on both sides a painted arch over a bench
        Q = arched(64, 200, 50); G = shapely.affinity.translate(Q, s, 0); k.plate(f, G, 0, 5, "azulejo_sea", "white"); along(k, f, [(p + s, q) for p, q in [(64, 50), *arc(0, 200, 64, 0, 180, 24), (-64, 50)]], [(-p, q) for p, q in CASING_(9)], "white", d=2); k.box_on(f, s - 76, s + 76, 0, 9, 45, 50.4, "marble")
        x, y, _ = k.on(f, s, 10, 0); k.prop("mi_baths_bench", x, y, 1, 0)
# ---------------------------------------------------------------- the end with the door: the clock is the sun over the mountains
def east(k):
    f = FE; a, b = -250, -100; m = -175; around(k, f, a, b, 1, 150, 12, door=True); k.box_on(f, a - 16, b + 16, 0, 5, 166, 198, "marble_sea"); k.box_on(f, a - 19, b + 19, 0, 8, 197.8, 203, "white"); k.box_on(f, a - 17, b + 17, 0, 6.4, 163, 166.2, "white"); k.text("OLD BATHS", X1 - 6, m, 182, 180, 30)
    C = (m, 336); L = Point(m, 262).buffer(150, 24).intersection(rect(-400, 262, 400, 500)); k.plate(f, L, 0, 1.4, "sealight"); k.plate(f, sun(C, 50, 300, 28, L.buffer(-.2), .5), 1.3, 2.2, "white"); hill = lambda h, t: Polygon([(m - 149, 261 + t), *[(m + x, 262 + h(x)) for x in range(-150, 151, 5)], (m + 149, 261 + t)]).buffer(0).intersection(L.buffer(-.2).union(rect(m - 149, 261 + t, m + 149, 264))); g = lambda x, c, w, h: h * math.exp(-abs((x - c) / w) ** 2.6)
    k.plate(f, hill(lambda x: 8 + g(x, -96, 34, 42) + g(x, 92, 40, 34) + g(x, 20, 50, 12), .2), 2.1, 3.2, "seamid"); k.plate(f, hill(lambda x: 5 + g(x, -58, 19, 46) + g(x, -22, 22, 20) + g(x, 120, 30, 26), .5), 3.1, 4.2, "sea"); k.plate(f, hill(lambda x: 7 + 2.6 * math.sin(x / 6.5), .8), 4.1, 5.2, "mosaic")
    along(k, f, [(m + 150, 262), *arc(m, 262, 150, 0, 180, 36)[1:-1], (m - 150, 262)], [(-p, q * 1.8) for p, q in CASING_(11)], "white"); k.box_on(f, m - 166, m + 166, 0, 9, 255, 262.4, "white"); [k.box_on(f, m + s * 120 - 6, m + s * 120 + 6, 0, 7, 240, 255.2, "white") for s in (-1, 0, 1)]; k.prop("mi_baths_clock", X1 - 1.9, m, 336, 180, .86); [globe(k, f, s, 200) for s in (-292, -72)]
    around(k, f, 110, 200, 216, 310); around(k, f, 250, 316, 177, 288, 6, door=True)
    k.box_on(f, -551, -293, 0, 3, 12, 117, "azulejo_sea"); along(k, f, [(-292, 11), (-292, 118), (-552, 118), (-552, 11)], [(0, 0), (0, 4.4), (-3, 5.4), (-6, 4), (-6, 0)], "white"); 
    for y in (-506, -422, -338): k.prop("mi_baths_shower", X1 - 3, y, 1, 180); k.lathe(X1 - 25, y, .9, [(9, 0), (9, .9), (1.4, 1.2)], "brass", 20)
    for y in (-464, -380): k.box((X1 - 34, y - 2, 1), (X1 - 2.8, y + 2, 78), "marble", .6, solid=True); k.box((X1 - 35, y - 2.8, 77.8), (X1 - 2.8, y + 2.8, 80), "brass")
# ---------------------------------------------------------------- balcony and stairs
def balcony(k):
    edge = [(-1000, 250.5, 176), (-1000, 470, 176), (X0, 470, 176)]; k.sweep(edge, [(0, -17), (3, -16.6), (3.6, -13), (6, -11), (6, -2), (7.6, -1), (7.6, 1.2), (0, 1.2)], "white"); k.ceiling(U([rect(X0, 470.2, -900, Y1), rect(-999.8, 250.2, -900, Y1)]), 160, "ceiling")
    k.rail([(-1003, 251, 177), *[(-1003, 472 - 3 if i == 1 else 361, 177) for i in range(2)], *[(x, 469, 177) for x in range(-1190, -2850, -190)], (-2897, 469, 177)], "iron_sea", 36, "iron", 7, cap="brass"); k.rail([(-995, -51, 9), (-995, 96, 93), (-995, 247, 177)], "iron_sea", 36, "iron", 7, cap="brass")
    f = (-1000, 0, 0, 1); z = lambda y, q: max(1, (y + 58) * 8 / 14 - q); k.plate(f, Polygon([(-38, 1), (249.8, 1), (249.8, z(249.8, 10)), (-38, z(-38, 10) + .3)]), 0, 1.4, "tile_sea"); k.plate(f, Polygon([(-52, 1), (-38, 1), (249.8, z(249.8, 11)), (249.8, z(249.8, 1)), (-52, z(-52, 1) + .2)]), 0, 2.6, "white")
    k.plate(FE, Polygon([(-57.8, 1), (249.5, 1), (249.5, 176), (236, 177.6), (-57.8, 11)]), 1, 15.9, "white", solid=True); H = [(X1 - 6, y, (y + 58) * 8 / 14 + 42) for y in (-46, 50, 146, 238)]; k.tube([H[0], H[-1]], 1.2, "brass", 10); [k.tube([(x, y, z), (X1 - .5, y, z - 3)], .7, "brass", 8) for x, y, z in [(X1 - 6, y, (y + 58) * 8 / 14 + 41.6) for y in (-43, 50, 143, 235)]]
    for x in (-2637, -2363, -2138, -1876, -1653, -1418, -1216): k.prop("mi_baths_bracket", x, Y1 - .9, 159, 270)
    for x in (-2500, -2250, -1777, -1535, -1317, -1080): k.prop("mi_baths_pendant", x, 508, 158.8, 0, .46); k.lamp(x, 508, 138, 260, 330, WARM)
# ---------------------------------------------------------------- the floor and the pool
def floors(k):
    Z = lambda d: POOL.buffer(d, join_style=2); k.slab(Z(18).difference(Z(-3)), -4, 2, "marble_wall" if False else "white", "white")
    a, b = Z(18).bounds, Z(82).bounds
    for P, t, at in (([(a[0], a[1]), (b[0], b[1]), (b[2], b[1]), (a[2], a[1])], 0, (0, b[1], 0)), ([(a[2], a[3]), (b[2], b[3]), (b[0], b[3]), (a[0], a[3])], 0, (0, a[3], 0)), ([(a[0], a[3]), (b[0], b[3]), (b[0], b[1]), (a[0], a[1])], 90, (b[0], 0, 0)), ([(a[2], a[1]), (b[2], b[1]), (b[2], b[3]), (a[2], a[3])], 90, (a[2], 0, 0))): k.floor(Polygon(P), 0, "baths_waves", t, 1.6, at)
    for d, e in ((82, 88), (96, 98)): k.floor(Z(e).difference(Z(d)), 0, "mosaic_sea", up=1.6)
    room = rect(X0, Y0, X1, Y1); k.floor(room.buffer(-36, join_style=2).difference(room.buffer(-44, join_style=2)).difference(rect(-1003, -58, X1, 250)), 0, "mosaic_sea", up=1.6)
    for i in range(6):        # lanes: a line on the floor, a cross on the wall at the end, a number on the edge
        y = PY1 - 95 * (i + .5); k.floor(U([rect(-2372, y - 5, -1470, y + 5), rect(-2382, y - 20, -2371, y + 20), rect(-1471, y - 20, -1460, y + 20)]).difference(Point(-1800, -110).buffer(112, 24)), DEEP, "tile_sea", up=1.6); k.plate((PX0, y, 0, -1), U([rect(-5, -94, 5, -36), rect(-17, -46, 17, -36), rect(-17, -88, 17, -78)]), 0, 1, "tile_sea")
        n = str(i + 1); k.floor(U([LineString([(PX0 - 14 + 11 * v, y + 4 - 8 * u) for u, v in s]).buffer(1.3, 4) for s in DIGITS[n]]), 0, "sea", up=2.6) if n in DIGITS else None
    c = (-1800, -110); k.floor(sun(c, 64, 102, 24, Point(c).buffer(102, 24)), DEEP, "mosaic_sea", up=1.6); k.floor(ring(c, 103, 111), DEEP, "tile_sea", up=1.6); k.floor(ring(c, 56, 62), DEEP, "brass", up=2)
    for f, a, b in (((0, PY0, 1, 0), PX0, PX1), ((0, PY1, -1, 0), -PX1, -PX0), ((PX0, 0, 0, -1), -PY1, -PY0)): k.box_on(f, a + .2, b - .2, 0, .8, -22, -6, "azulejo_sea"); k.box_on(f, a + .2, b - .2, 0, 1.5, -24, -21.8, "white")
    n = 12; h = 96 / n; k.many([((PX1 - 20 * i - 19.4, PY0 + 2, -h * i - h - 1 + 1), (PX1 - 20 * i - 15.4, PY1 - 2, -h * i - h + .8)) for i in range(n - 1)], "tile_sea")
    for y, s in ((PY0, 1), (PY1, -1)):
        H = [(PX1 + 10, y + s * 7, 32), (PX1 - 12, y + s * 7, 30), (PX1 - 222, y + s * 7, -58), (PX1 - 238, y + s * 7, -62)]; k.tube([(PX1 + 10, y - s * 9, 2), (PX1 + 10, y - s * 9, 32), H[0]][:0] + H + [(PX1 - 238, y + .5 * s, -62)], 1.2, "brass", 10); k.tube([(PX1 + 10, y + s * 7, 32), (PX1 + 10, y + s * 7, 1)], 1.2, "brass", 10); k.tube([(PX1 - 117, y + s * 7, -14), (PX1 - 117, y + .5 * s, -14)], .8, "brass", 8)
        k.text("2.4 m", -2200, y + s * 1.3, -50, 90 if s > 0 else 270, 30, "240 232 212 255"); k.prop("mi_baths_ladder", -2310, y, 2, 90 * s, 1 if s > 0 else 1.03)        # two sizes: check_place can not put two equal lines into FINE
# ---------------------------------------------------------------- what the guests left
def things(k):
    for x, v in ((-2680, "a"), (-2580, "d"), (-2440, "b"), (-1680, "b"), (-1580, "a"), (-1400, "c")): k.prop("mi_baths_lounger_" + v, x, 350, 1, 270, solid=False)
    k.prop("mi_baths_guard", -2530, -470, 1, 0, solid=False)
    k.prop("mi_baths_lockers", X0 + 1, 384, 1, 0); k.prop("mi_baths_lockers", -1130, Y1 - 1, 1, 270); k.prop("mi_baths_towels", X1 - 1, 470, 1, 180)
    for x in (-2363, -1653): k.prop("mi_baths_hooks", x, Y1 - 1, 84, 270); k.prop("mi_baths_bench", x, Y1 - 11, 1, 90)
    for x, y, p, s, a in ((-2866, -526, "models/props/de_dust/hr_dust/foliage/palm_tree_small_02", .9, 40), (-934, -526 + 999, "", 0, 0), (-1030, 220, "models/props/de_dust/hr_dust/foliage/fan_palm_02", 1.1, 100)):
        if p: k.prop("mi_baths_tub", x, y, 1); k.prop(p, x, y, 22, a, s, solid=False)
def build(k):
    import shapely.affinity
    for f in (roof, walls, lion, east, balcony, floors, things): f(k)
