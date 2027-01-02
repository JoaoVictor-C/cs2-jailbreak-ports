"""RESTAURANT, KITCHEN, LAUNDRY, HOTEL BAR. The wing is turned by -28 degrees: E(u, v) = its own coordinates, walls come as frames from k.walls().
The morning after the raid: the tables are laid, nobody came to breakfast."""
import math, random, sys
from kit import *; import house, gray; from layout import E, TURN
from shapely.geometry import Point, Polygon, LineString, box as rect; from shapely.ops import unary_union
BOX = ((420, -480, -12), (1330, 1042, 290))
def eye(u, v, pitch, yaw, *fov): return (*E(u, v), 64, pitch, yaw + TURN, *fov)
VIEWS = {"garden": eye(700, 232, -7, 117), "palm": eye(345, 330, 0, 24), "east": eye(855, 575, 0, 196), "mural": eye(470, 480, -12, 128), "kitchen": eye(1240, 420, -18, 210), "kitchen_west": eye(905, 372, -14, -18), "laundry": eye(1115, 484, -12, 128), "laundry_back": eye(950, 678, -12, -38), "bar": (1020, 985, 64, 3, -130), "bar_south": (985, 412, 64, 3, 47)}
MATERIALS = {f"restaurant_{n}": dict(src="beige_wall_001", color=c, units=96, px=512, rough=(.9, 0), contrast=.5) for n, c in dict(sky="#cfe2d8", haze="#f1dfbd", dawn="#eecb9b", far="#a5c7bb", mid="#6fa698", near="#3f8478", dark="#1d5148", lake="#86c3b9", cloud="#faf3e2").items()}
MATERIALS["restaurant_frost"] = dict(draw="flat", color="#e4f2e6", glow=1.15)        # milk glass with the day behind it
STYLES = {"RESTAURANT": dict(floor="parquet", floor_turn=TURN, wall="sealight", upper="sealight", dado=None, rail=None, skirt="white", cornice=None, casing="white", casing_w=9, ceiling="white"),
    "KITCHEN": dict(floor="checker_black", floor_turn=TURN, floor_scale=.6, wall="ivory", dado=("tile_white", 164), rail="sea", skirt="marble_black", cornice=("white", .6), casing="white", ceiling="white"),
    "LAUNDRY": dict(floor="terracotta", floor_turn=TURN, wall="ivory", dado=("tile_mid", 78), rail="white", skirt="marble_sea", cornice=("white", .6), casing="white", ceiling="white"),
    "HOTEL BAR": dict(floor="parquet_dark", wall="damask_sea", dado=("panel_walnut", 62), skirt="walnut_dark", rail="walnut", cornice=("walnut_dark", .7), casing="walnut", ceiling="tin")}
FINE = ["restaurant_restaurant_urn is inside fan_palm",        # a palm stands in its pot
    "people run through white (105 x 57 x 165)", "people run through white (55 x 31 x 165)", "people run through gilded", "people run through panel_ivory"]        # flat on the turned wall (1 to 6 deep), the check measures the upright box around it
LIT = {"RESTAURANT", "KITCHEN", "LAUNDRY", "HOTEL BAR"}
WARM, DAY = "255 226 186", "232 244 234"
TABLES = ((520, 330), (680, 330), (520, 560), (700, 540), (440, 440), (610, 450), (820, 300), (600, 250), (800, 620), (600, 640), (330, 600))        # as in gray.py
PANEL = [(0, 0), (0, 1.1), (1.2, 1.7), (2.4, 1.3), (3.2, .5), (3.2, 0)]; FRAME = [(0, 0), (0, 2.6), (1.4, 3.4), (3.4, 2.2), (5, 2.4), (6, .8), (6, 0)]
# ---------------------------------------------------------------- helpers
def near(a): a = (a + 180) % 360 - 180; return a
def put(k, n, u, v, z=0, a=0, **q): return k.prop(n, *E(u, v), z, near(a + TURN), **q)
def bx(k, u0, v0, u1, v1, z0, z1, mat, bevel=0, **q): x, y = E((u0 + u1) / 2, (v0 + v1) / 2); a, b = abs(u1 - u0) / 2, abs(v1 - v0) / 2; return k.box((x - a, y - b, z0), (x + a, y + b, z1), mat, bevel, yaw=TURN, **q)
def facing(f): return math.degrees(math.atan2(f[2], -f[3]))        # the way a wall looks
def hang(k, n, f, s, z, d=0, **q): x, y, z = k.on(f, s, d, z); return k.prop(n, x, y, z, facing(f), **q)
def up(f): return (-f[3], f[2], 0)
def outline(k, f, pts, prof, mat, d=0, closed=True):
    """a moulding around pts = [(s, z)] on a wall, the profile goes OUT from the outline"""
    p = Polygon(pts); pts = list(pts) if p.exterior.is_ccw else list(pts)[::-1]; k.sweep([k.on(f, s, d, z) for s, z in pts], [(a, b) for a, b in prof], mat, up(f), closed=closed)
def arched(a, b, z0, spring, n=18): m, r = (a + b) / 2, (b - a) / 2; return [(b, z0)] + [(m + r * math.cos(math.pi * i / n), spring + r * math.sin(math.pi * i / n)) for i in range(n + 1)] + [(a, z0)]
def pilaster(k, f, s, top, z0=0, w=15, d=3.2, mat="white"):
    """flutes, foot, gilded capital under the cornice"""
    a, b = s - w / 2, s + w / 2; flute = [rect(a + 2.4 + i * (w - 4.8) / 3 + .7, z0 + 20, a + 2.4 + (i + 1) * (w - 4.8) / 3 - .7, top - 17) for i in range(3)]; k.box_on(f, a, b, 0, d - 1, z0, top, mat); k.plate(f, rect(a, z0 + .1, b, top - .1).difference(unary_union(flute)), d - 1.1, d, mat)
    k.box_on(f, a - 1.4, b + 1.4, 0, d + 1.6, z0, z0 + 11, mat); k.box_on(f, a - .8, b + .8, 0, d + .9, z0 + 11, z0 + 14, mat); k.box_on(f, a - 1, b + 1, 0, d + 1, top - 15, top - 13, "gilded"); P = Polygon([(a + .5, top - 13.2), (b - .5, top - 13.2), (b + .6, top - 9), (b + 3, top - 5), (a - 3, top - 5), (a - .6, top - 9)]); k.plate(f, P, 0, d + 1.4, mat); k.box_on(f, a - 3.6, b + 3.6, 0, d + 2.6, top - 5.2, top + .5, mat); k.box_on(f, s - 2, s + 2, d, d + 2.2, top - 12, top - 6.4, "gilded")
def milk_window(k, f, a, b, z0, spring, deep=2.4):
    """an arched window of milk glass to the winter garden: the daylight of the restaurant"""
    o = arched(a, b, z0, spring); m, r = (a + b) / 2, (b - a) / 2; k.plate(f, Polygon(o), .2, .8, "restaurant_frost"); S = []; n = max(2, round((b - a) / 30)); T = lambda p, q: S.append(LineString([p, q]).buffer(.9, cap_style=2))
    for i in range(1, n): s = a + (b - a) * i / n; T((s, z0), (s, spring))
    for i in range(1, max(2, round((spring - z0) / 42))): z = z0 + (spring - z0) * i / max(2, round((spring - z0) / 42)); T((a, z), (b, z))
    T((a, spring), (b, spring)); S.append(Point(m, spring).buffer(r * .36).difference(Point(m, spring).buffer(r * .36 - 2)).intersection(rect(a, spring, b, spring + r))); [T((m + r * .35 * math.cos(t), spring + r * .35 * math.sin(t)), (m + (r + .5) * math.cos(t), spring + (r + .5) * math.sin(t))) for t in [math.pi * i / 6 for i in range(1, 6)]]
    k.plate(f, unary_union(S).intersection(Polygon(o).buffer(.4)), .7, deep, "white"); outline(k, f, o, FRAME, "white"); (k.box_on(f, a - 9, b + 9, 0, 5.5, z0 - 4, z0 + .6, "white") if z0 > 20 else None)
def mirror(k, f, a, b, z0, spring): o = arched(a, b, z0, spring); k.plate(f, Polygon(o), .2, 1, "mirror"); outline(k, f, o, FRAME, "gilded"); outline(k, f, arched(a + 7, b - 7, z0 + 7, spring), [(0, 0), (.9, 0), (.9, 1.4), (0, 1.4)], "gilded")
def dome(x, c, w, h, e=2.3): t = abs(x - c) / w; return h * (1 - t ** e) ** .75 if t < 1 else 0
def hills(a, b, base, peaks, n=60): X = [a + (b - a) * i / n for i in range(n + 1)]; return Polygon([(a, -5)] + [(x, base + max(dome(x, *p) for p in peaks)) for x in X] + [(b, -5)])
def leaf_palm(s, z, h, lean=0, size=17):
    """the outline of a palm"""
    top = (s + lean, z + h); P = [Polygon([(s - 1.5, z), (s + 1.5, z), (top[0] + .8, top[1]), (top[0] - .8, top[1])])]
    for a in (-20, 12, 45, 78, 105, 138, 170, 202):
        t = math.radians(a); c = [(top[0] + size * q * math.cos(t), top[1] + size * q * math.sin(t) * .8 - size * .62 * q * q) for q in (0, .25, .5, .75, 1)]; up_ = [(x, y + w) for (x, y), w in zip(c, (.5, 1.7, 1.8, 1.2, 0))]; lo = [(x, y - w) for (x, y), w in zip(c, (.5, 1.1, 1.3, .9, .2))]; P.append(Polygon(up_ + lo[::-1]).buffer(0))
    return unary_union(P)
def picture(k, f, m, z0, w, h, kind, frame="gilded"):
    """a small painting of the mountains, layer over layer"""
    R = rect(m - w / 2, z0, m + w / 2, z0 + h); B = lambda i: R.buffer(.16 * i, join_style=2); at = lambda q, r: (m + w * (q - .5), z0 + h * r); L = lambda p, i, mat: [k.plate(f, q.simplify(.06), .3, 1 + i * .45, mat, wall=True) for q in polys(p.intersection(B(i)).buffer(.12, join_style=2).buffer(-.1, join_style=2).intersection(B(i)))]; hl = lambda base, P: Polygon([(x, z) for x, z in [(m - w / 2 + (w) * i / 40, z0 + h * base + max(dome(i / 40, c, ww, hh * h) for c, ww, hh in P)) for i in range(41)]] + [(m + w / 2 + 3, z0 + h * base), (m + w / 2 + 3, z0 - 3), (m - w / 2 - 3, z0 - 3), (m - w / 2 - 3, z0 + h * base)]).buffer(0)
    L(R, 0, ("restaurant_haze", "restaurant_sky", "restaurant_dawn")[kind]); L(Point(*at((.3, .7, .5)[kind], .66)).buffer(h * (.13, .1, .2)[kind]), 1, ("coral", "gilded", "restaurant_cloud")[kind]); L(hl(.3, ((.2, .25, .3), (.6, .2, .42), (.9, .22, .25))[:: 1 if kind else -1]), 2, "restaurant_far"); L(hl(.24, (((.75, .16, .45), (.45, .3, .14)), ((.25, .15, .5), (.55, .3, .16)), ((.5, .5, .24), (.9, .2, .3)))[kind]), 3, "restaurant_mid"); L(rect(m - w / 2 - 3, z0 - 3, m + w / 2 + 3, z0 + h * .25), 4, "restaurant_lake")
    for i in range(3): a = at(.2 + .22 * i, .17 - .05 * i); L(LineString([a, (a[0] + w * .2, a[1])]).buffer(.45), 5, "restaurant_cloud")
    L(hl(.02, ((0, .5, .2),) if kind != 1 else ((1, .55, .22),)), 6, "restaurant_dark"); s, z = at(.16 if kind != 1 else .84, .12); L(leaf_palm(s, z, h * .4, 2, h * .2), 7, "restaurant_dark"); outline(k, f, list(R.exterior.coords)[:-1], [(0, 0), (0, 2.6), (1.2, 3.6), (2.8, 2.4), (4, 2.8), (4.6, 0)], frame)
# ================================================================ RESTAURANT: one thing = the painted view of the mountains behind a white arcade
def restaurant(k):
    W = k.walls("RESTAURANT"); S, O, N, P = [w["f"] for w in W]; room = k.space("RESTAURANT")["p"]; TOP = 258
    for w in W[:2] + W[3:] + [dict(W[2], holes=W[2]["holes"] + [(288, W[2]["length"], 0, 272, "x")])]:        # panelled foot of the walls, the arcade brings its own
        for a, b, lo, hi in house.solid_parts(w, 0, 46):
            a, b = a + (9 if any(abs(a - h[1]) < .1 for h in w["holes"]) else 0), b - (9 if any(abs(b - h[0]) < .1 for h in w["holes"]) else 0)
            if b - a < 8: continue
            n = max(1, round((b - a) / 50)); k.plate(w["f"], rect(a, lo, b, hi), 0, 1, "panel_ivory", at=(-a, 46), fit=((b - a) / n, 46), wall=True); k.sweep([k.on(w["f"], a, 1, 46), k.on(w["f"], b, 1, 46)], RAIL, "white")
    ceiling_(k, room, TOP); floor_(k, room)
    # ---- the wall to the winter garden: milk glass, below it the cold buffet
    [pilaster(k, S, s, TOP - 12) for s in (16, 214, 397, 482)]; milk_window(k, S, 62, 168, 66, 166); milk_window(k, S, 415, 465, 66, 194); milk_window(k, S, 247, 367, 156, 160); hang(k, "mi_restaurant_buffet_a", S, 115, 0, .2)
    # ---- the wall to the kitchen: clock, mirror, painting
    [pilaster(k, O, s, TOP - 12) for s in (16, 74, 200, 334, 468)]; hang(k, "mi_restaurant_clock", O, 137, 182); mirror(k, O, 226, 308, 66, 176); picture(k, O, 401, 84, 92, 74, 0); hang(k, "mi_restaurant_sconce", O, 200, 118, 3.2); hang(k, "mi_restaurant_sconce", O, 334, 118, 3.2)
    panel(k, O, 27, 61, 62, 232); panel(k, O, 354, 448, 176, 232)
    # ---- between lobby and Palm Court: the warm buffet below a mirror
    [pilaster(k, P, s, TOP - 12) for s in (141, 283, 511)]; mirror(k, P, 168, 256, 68, 172); hang(k, "mi_restaurant_buffet_b", P, 212, 0, .2); milk_window(k, P, 343, 451, 172, 176); panel(k, P, 30, 114, 154, 232); [hang(k, "mi_restaurant_sconce", P, s, 118, 3.2) for s in (141, 283)]
    # ---- beside the door to the bar
    pilaster(k, N, 14, TOP - 12), pilaster(k, N, 92, TOP - 12); picture(k, N, 53, 82, 48, 78, 1); k.box_on(N, 107, 161, 0, 1.6, 146, 172, "ink"); outline(k, N, [(107, 146), (161, 146), (161, 172), (107, 172)], [(0, 0), (0, 2), (1.6, 1.6), (1.6, 0)], "brass"); panel(k, N, 168, 270, 154, 232)
    arcade(k, N, TOP)
    # ---- tables. Chairs look at their table (+x = front), some were pushed back in a hurry
    R = random.Random(4); kind = "abacabacabc"
    for i, (u, v) in enumerate(TABLES):
        put(k, "mi_restaurant_table_" + kind[i], u, v, 0, (0, 180)[i % 2], solid=False)
        for s in (-1, 1): put(k, "mi_restaurant_chair", u + s * (48 + R.uniform(-2, 2)), v + R.uniform(-2, 2), .17, (180 if s > 0 else 0) + R.choice((-16, -5, 0, 4, 9, 20)), solid=False)
    for u, v, a, z in ((834, 226, 40, 1.05), (860, 672, 200, 1.1), (404, 228, 0, .9)): palm(k, u, v, a, z)
    # ---- light: three chandeliers, the day through the milk glass, shells of opal
    for u, v, s in ((470, 450, 1.1), (694, 450, 1.1), (302, 562, .95)): x, y = E(u, v); k.prop("mi_restaurant_chandelier", x, y, TOP + .2, 11, s); k.lamp(x, y, TOP - 62 * s, 2600, 900, WARM)
    for f, s, z, lm in ((S, 115, 140, 1500), (S, 440, 140, 700), (S, 307, 186, 700), (P, 397, 200, 700)): k.lamp(*k.on(f, s, 24, z), lm, 620, DAY)
    for f, s, d in ((O, 200, 3.2), (O, 334, 3.2), (P, 141, 3.2), (P, 283, 3.2), (N, 425, 10), (N, 609, 10)): k.lamp(*k.on(f, s, d + 16, 131), 330, 320, WARM)
def panel(k, f, a, b, z0, z1): outline(k, f, [(a, z0), (b, z0), (b, z1), (a, z1)], PANEL, "white")
def palm(k, u, v, a, s): put(k, "mi_restaurant_urn", u, v, 0, 0); put(k, "models/props/de_dust/hr_dust/foliage/fan_palm_01", u, v, 18.6, a, size=1.5 * s)
def ceiling_(k, room, z):
    """white beams in both directions of the wing, sea green fields between them"""
    inner = room.buffer(-20, join_style=2); C = []
    for i in range(7):
        for j in range(4): u, v = 806 - 112 * i, 282 + 112 * j; c = Polygon([E(u + a * 48, v + b * 48) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]).intersection(inner); (C.append(c) if c.geom_type == "Polygon" and c.area > 2500 and c.buffer(-14).area > 300 else None)
    k.slab(room.difference(unary_union(C)), z, 271.8, "white"); cove = [(0, 0), (0, 3), (1.6, 3.2), (2.2, 6), (4.6, 7.6), (5.4, 11), (7.5, 12), (7.5, 13.6), (0, 13.6)]
    for c in C: q = shapely.geometry.polygon.orient(c); k.ceiling(q.buffer(-7, join_style=2), 271.6, "sealight"); k.sweep([(*p, z + .1) for p in list(q.exterior.coords)[:-1]], cove, "white", closed=True)
    k.sweep([(*p, z + .1) for p in list(shapely.geometry.polygon.orient(room).exterior.coords)[:-1]], CORNICE(1.15), "white", closed=True, wall=True)
def floor_(k, room):
    """a border of stone: ivory, a dark green line, then the wood"""
    a, b, c = room.buffer(-.4), room.buffer(-26, join_style=2), room.buffer(-33, join_style=2); k.floor(a.difference(b), 0, "marble", TURN, up=1.4); k.floor(b.difference(c), 0, "marble_sea", TURN, up=1.5)
def arcade(k, f, top):
    """three arches, behind them Serra, lake and sea at dawn in painted plaster, one layer .6 in front of the other"""
    A = ((298, 416), (434, 600), (618, 736)); SP = 150; holes = [Polygon(arched(a, b, 24, SP, 24)) for a, b in A]; see = unary_union(holes).buffer(1); D = 10; WH = "white"; k.plate(f, rect(288, 0, 745, top - 12).difference(unary_union(holes)), .1, D, WH, side=WH)
    k.plate(f, rect(405, 234, 531, 271), .2, .8, "sealight")        # the stairs to the guest floor left a hole up here
    i = [0]
    def L(p, mat, step=1): i[0] += step; p = p.intersection(see.buffer(.16 * i[0], join_style=2)); [k.plate(f, q, .2, .6 + .55 * i[0], mat, wall=True) for q in polys(p)]
    full = rect(290, 0, 744, 240); X = (290, 744); L(full, "restaurant_sky"); L(hills(*X, 118, ((420, 150, 16), (620, 200, 24))), "restaurant_haze"); sun = Point(486, 121); L(sun.buffer(52), "restaurant_haze"); L(hills(*X, 98, ((500, 120, 16), (330, 90, 8))).union(sun.buffer(39)), "restaurant_dawn"); L(sun.buffer(26), "gilded")
    L(unary_union([LineString([(a, z), (b, z)]).buffer(w) for a, b, z, w in ((540, 592, 178, 3.4), (556, 606, 171, 2.6), (446, 486, 196, 3), (434, 470, 190, 2.2), (318, 366, 168, 3.2), (344, 392, 161.5, 2.4), (632, 690, 158, 3), (664, 724, 151.5, 2.3))]), "restaurant_cloud")
    L(hills(*X, 62, ((322, 40, 34), (372, 34, 52), (408, 46, 36), (452, 26, 44), (548, 34, 66), (566, 10, 92), (590, 40, 52), (650, 44, 64), (700, 30, 44), (735, 40, 58)), 110), "restaurant_far"); L(hills(*X, 56, ((340, 52, 30), (404, 40, 22), (522, 60, 22), (600, 48, 36), (676, 38, 46), (728, 34, 26)), 90), "restaurant_mid")
    L(rect(290, 0, 744, 66), "restaurant_lake"); L(hills(290, 744, 40, ((452, 27, 82, 2.6), (425, 30, 40), (486, 26, 32))).intersection(rect(392, 60, 514, 240)), "restaurant_near")        # the Sugarloaf
    L(unary_union([LineString([(a, z), (a + l, z)]).buffer(.7) for a, l, z in ((470, 46, 56), (488, 30, 52.5), (462, 22, 48), (520, 40, 47), (306, 40, 57), (340, 30, 52), (632, 44, 56), (690, 36, 51))]), "restaurant_cloud")
    hill = hills(*X, 22, ((300, 70, 44), (360, 50, 20), (590, 84, 52), (668, 80, 30), (742, 60, 52))); L(hill, "restaurant_dark")
    # the hotel on its hill, and the cable to the rock with the coral cabin
    hz = 70; house_ = unary_union([rect(556, hz - 12, 612, hz + 14), rect(566, hz + 10, 590, hz + 22), rect(572, hz + 20, 582, hz + 33), Polygon([(570.5, hz + 33), (583.5, hz + 33), (577, hz + 40)])]); L(house_, "restaurant_cloud"); L(unary_union([rect(s, z, s + 2.6, z + 5) for s in range(560, 608, 6) for z in (hz - 5, hz + 5)] + [rect(575.6, hz + 23, 578.4, hz + 29)]), "gilded")
    wire = [(454 + (572 - 454) * t, 120 + (hz + 22 - 120) * t - 26 * t * (1 - t)) for t in [q / 12 for q in range(13)]]; L(LineString(wire).buffer(.35), "ink", 0); c = wire[5]; L(LineString([c, (c[0], c[1] - 4)]).buffer(.4).union(rect(c[0] - 4.4, c[1] - 10, c[0] + 4.4, c[1] - 3.4).buffer(.8)), "coral")
    L(unary_union([leaf_palm(s, z, h, l, q) for s, z, h, l, q in ((316, 52, 62, 6, 26), (336, 48, 40, -5, 20), (724, 56, 66, -8, 27), (704, 44, 38, 4, 19), (640, 48, 34, 5, 17))]), "restaurant_dark")
    for (a, b), n in zip(A, "sls"):
        o = arched(a, b, 24, SP, 24); m = (a + b) / 2; k.sweep([k.on(f, s, D, z) for s, z in o], [(-q, e) for q, e in ((0, 0), (0, 1.4), (1, 2.2), (3, 1.6), (5, 2.2), (5.8, .8), (5.8, 0))], WH, up(f)); r = (b - a) / 2; k.plate(f, Polygon([(m - 4, SP + r - 1), (m + 4, SP + r - 1), (m + 6.5, SP + r + 11), (m - 6.5, SP + r + 11)]), D, D + 4, "gilded"); hang(k, "mi_restaurant_balustrade_" + n, f, m, 23.6, 6); k.box_on(f, a - 1, b + 1, .2, D - .4, 20, 23.9, WH)
    for s in (425, 609): k.box_on(f, s - 9, s + 9, D, D + 2.4, SP - 3, SP + 2, WH); k.box_on(f, s - 4.5, s + 4.5, D, D + 1.2, 30, SP - 10, "sealight"); hang(k, "mi_restaurant_sconce", f, s, 118, D + 1.2)
    k.slab(Polygon([k.on(f, s, d, 0)[:2] for s, d in ((288, 0), (745, 0), (737, 15), (288, 15))]), .2, 244, CLIP, solid=True)        # smooth to run along
    k.box_on(f, 287.5, 745.5, D, D + 2, 0, 11, WH); k.box_on(f, 288, 745, D, D + 1, 11, 13, WH); k.box_on(f, 288, 745, D, D + 1, 238, 240, "gilded")
# ================================================================ KITCHEN: one thing = the copper hood over the iron range
def kitchen(k):
    S, O, N, W = [w["f"] for w in k.walls("KITCHEN")]; put(k, "mi_restaurant_range", 1070, 320, 0, 90, solid=False); put(k, "mi_restaurant_hood", 1070, 320, 272, 90)
    put(k, "mi_restaurant_worktable", 952, 459.4, 0, -90, solid=False); put(k, "mi_restaurant_sink", 1230, 208.9, 0, 90, solid=False); put(k, "mi_restaurant_dresser", 1230, 209, 70, 90); put(k, "mi_restaurant_coldroom", 942, 208.9, 0, 90)
    for u, v in ((935, 300), (1215, 290), (1165, 400), (1010, 405)): x, y = E(u, v); k.prop("mi_restaurant_enamel", x, y, 272, 0); k.lamp(x, y, 160, 1150, 620, "255 234 204")
    for v in (-50, 50): k.lamp(*E(1070 + v, 320), 118, 320, 260, WARM)
    for u in (985, 1155, 1300): k.slab(Polygon([E(a, b) for a, b in ((u - 7, 208), (u + 7, 208), (u + 7, 460), (u - 7, 460))]).intersection(k.space("KITCHEN")["p"]), 260, 271.9, "white")
    P = [k.on(N, s, 5, 226) for s in (1, 346)]; k.tube(P, 1.7, "copper", 10); [k.box_on(N, s - 1.2, s + 1.2, 0, 5.4, 223.4, 228.6, "brass") for s in (30, 120, 210, 320)]; k.tube([k.on(N, 292, 5, 226), k.on(N, 292, 5, 132), k.on(N, 292, 1, 128)], 1.2, "copper", 8)
    k.plate(S, rect(128, 74, 224, 138), .8, 1.5, "azulejo_sea", at=(0, 138), wall=True); outline(k, S, [(128, 74), (224, 74), (224, 138), (128, 138)], [(0, 1), (0, 2.2), (4, 2.2), (4, 1)], "tile_sea")
    for u0, v0, u1, v1, a, b in ((907, 208, 977, 220, 0, 108), (1178, 208, 1282, 221, 69, 134)): bx(k, u0, v0, u1, v1, a, b, CLIP, solid=True)        # cold room door, shelf
    board(k, W, 207, 74, 62, 46); put(k, "wooden_crate_02", 1034, 220.5, 0, 0); put(k, "wooden_crate_02", 1036, 220.5, 18.2, 3, size=.92, solid=False); put(k, "wooden_crate_02", 1086, 220.5, 0, 0)
    [put(k, "models/food/vegetables/cabbage01a", u, v, z, a) for u, v, z, a in ((1072, 220, 21.7, 20), (1083, 222, 21.7, 140), (1094, 219, 21.7, 250))]
    put(k, "metal_jug", 1124, 220, 0, 30, size=2.1, solid=True); put(k, "metal_jug", 1142, 219, 0, 200, size=1.9, solid=True); put(k, "wine_barrel_01", 1229, 443, 0, 10); put(k, "models/props/de_dust/hr_dust/dust_flour_sack/dust_flour_sack_stack_02", 1160, 443, 0, 90, solid=True)
def board(k, f, m, z, w, h):
    """the black board with the breakfast of the first of May"""
    k.box_on(f, m - w / 2, m + w / 2, 1, 2.2, z, z + h, "ink"); outline(k, f, [(m - w / 2, z), (m + w / 2, z), (m + w / 2, z + h), (m - w / 2, z + h)], [(0, 1), (0, 3), (2.4, 3), (2.4, 1)], "oak"); a = facing(f)
    for i, (t, q) in enumerate((("1 DE MAIO", 11), ("PAPAYA, ORANGE", 8), ("CHEESE BREAD", 8), ("COFFEE", 8))): k.text(t, *k.on(f, m, 2.9, z + h - 8 - 10 * i), a, q, "240 234 214 255")
# ================================================================ LAUNDRY: one thing = the mountain of linen under the chute, sheets on lines above
def laundry(k):
    S, O, N, W = [w["f"] for w in k.walls("LAUNDRY")]; room = k.space("LAUNDRY")["p"]; put(k, "mi_restaurant_linen", 1012, 632, 0, 20, solid=False); put(k, "mi_restaurant_hamper", 1085, 665, 0, 0, solid=False); put(k, "mi_restaurant_washers", 896.9, 625, 0, 0, solid=False)
    hang(k, "mi_restaurant_linenshelf", S, 54, 0, 2.2, solid=True); hang(k, "mi_restaurant_ironing", S, 265, 0, 2.2, solid=True)
    hole = Polygon([E(u, v) for u, v in ((980, 600), (1044, 600), (1044, 664), (980, 664))]); k.slab(hole.buffer(5, join_style=2).difference(hole.buffer(.6, join_style=2)), 237, 272, "steel"); k.slab(hole.buffer(6.4, join_style=2).difference(hole.buffer(.4, join_style=2)), 234, 237.6, "brass"); k.slab(hole.buffer(9, join_style=2).difference(hole.buffer(4.6, join_style=2)), 268, 271.9, "white")
    for v, things in ((532, (("sheet", 975), ("sheet_stripe", 1042), ("sheet", 1112))), (578, (("towels", 950), ("sheet_stripe", 1108)))):
        b = LineString([E(880, v), E(1300, v)]).intersection(room); p, q = b.coords[0], b.coords[-1]; k.tube([(*p, 192), (*q, 192)], .35, "canvas", 6); [k.prop("mi_restaurant_" + n, *E(u, v), 192, 90 + TURN) for n, u in things]
        for (x, y), d in ((p, 0), (q, 1)): a = math.radians(TURN); k.ball(x, y, 192, 1.6, "brass", 10, 6)
    for u, v in ((935, 555), (1080, 555)): x, y = E(u, v); k.prop("mi_restaurant_enamel", x, y, 272, 0); k.lamp(x, y, 160, 1150, 560, "255 234 204")
    hang(k, "industrial_wall_lamp", N, 108, 104, 2.7); k.lamp(*k.on(N, 108, 20, 113), 700, 340, WARM)
    a, b = k.on(N, 20, 3.4, 99), k.on(N, 84, 3.4, 99); k.tube([a, b], .55, "brass", 8); [(k.tube([k.on(N, s, .2, 99), k.on(N, s, 3.4, 99)], .5, "brass", 6), k.ball(*k.on(N, s, 3.4, 99), 1, "brass", 8, 6)) for s in (20, 84)]; hang(k, "mi_restaurant_towels", N, 52, 99, 3.4)
# ================================================================ HOTEL BAR: one thing = the wall of bottles with the brass sun
def bar(k):
    S_ = {round(facing(w["f"])) % 360: w["f"] for w in k.walls("HOTEL BAR")}; W = S_[0]; k.prop("mi_restaurant_counter", 1192, 700, 0, 180, solid=False); k.prop("mi_restaurant_backbar", 1298.9, 700, 0, 180, solid=True); [k.prop("mi_restaurant_stool", 1150, y, 0, y, solid=False) for y in range(550, 880, 62)]
    for x, y, a in ((900, 500, 200), (900, 700, 100), (930, 900, 320)): k.prop("mi_restaurant_bartable", x, y, 0, a, solid=False); t = math.radians(a); k.lamp(x - 7 * math.cos(t), y - 7 * math.sin(t), 52, 260, 260, WARM)
    for y in (534, 714, 894): k.prop("mi_restaurant_banquette", 829, y, 0, 0, solid=True)
    for i, (y, w) in enumerate(((534, 84), (714, 84), (894, 84))): picture(k, W, 1024 - y, 70, w, 50, i, "walnut")
    for y in (452, 624, 804, 976): hang(k, "mi_restaurant_sconce", W, 1024 - y, 92); (k.lamp(852, y, 104, 300, 300, WARM) if y in (452, 624, 804, 976) else None)
    for y in (452, 556, 660, 764, 868, 972): k.box((828, y - 5, 150), (1300, y + 5, 159.8), "walnut", .6)
    for x in (948, 1120): k.box((x - 4, 400, 152.6), (x + 4, 1024, 159.7), "walnut", .5)
    for y in (600, 712, 824): k.prop("mi_restaurant_globe", 1192, y, 160, 0); k.lamp(1180, y, 118, 1000, 560, WARM)
    for x, y in ((890, 608), (890, 816), (1034, 504), (1034, 712), (1034, 920)):        # bowls of milk glass in the fields of the ceiling
        k.lathe(x, y, 149, [(0, 0), (6, 1.2), (11, 4.6), (12.4, 8)], "lit_soft", 24); k.lathe(x, y, 156.4, [(13.2, 0), (13.8, 1), (13.8, 3.5)], "brass", 24); k.lathe(x, y, 147, [(0, 0), (1.3, .9), (.8, 2.4)], "brass", 10); k.lamp(x, y, 136, 1300, 620, WARM)
    q = S_[90]; picture(k, q, 250, 74, 100, 54, 2, "walnut"); [hang(k, "mi_restaurant_sconce", q, s, 92) for s in (160, 340)]; [k.lamp(*k.on(q, s, 20, 104), 300, 300, WARM) for s in (160, 340)]; picture(k, S_[270], 100, 74, 96, 54, 1, "walnut"); picture(k, S_[270], 392, 74, 84, 54, 0, "walnut")
    for y in (588, 812): k.lamp(1272, y, 96, 420, 260, WARM)
    k.floor(rect(968, 574, 1136, 826), 0, "rug_sea", 90, up=1.4, at=(968, 574, 0), scale=252 / 192); k.prop("CashRegister_01", 1194, 648, 48, 0, .8, solid=True); k.prop("models/cs_italy/props/radio/vintage_radio_1", 1196, 866, 48, 180, 1.3)
def passage(k):
    """the short way from the restaurant into the bar: walnut, a brass light under the ceiling"""
    for f, l in (((860.1, 400, 0, -1), 73), ((959.9, 274, 0, 1), 126)): n = max(1, round(l / 62)); k.plate(f, rect(0, 1.2, l, 129.9), 0, 1, "panel_walnut", at=(0, 130), fit=(l / n, 130), wall=True)
    k.lathe(910, 345, 121.5, [(0, 0), (5, 1.2), (8.5, 4.4), (9.4, 7)], "lit_soft", 20); k.lathe(910, 345, 127.4, [(10.4, 0), (11, .8), (11, 2.5)], "brass", 20); k.lamp(910, 345, 108, 600, 420, WARM)
def thresholds(k):
    """marble in the openings of the wing (house.rooms leaves them out: it thinks they belong to the guest floor above)"""
    for u0, v0, u1, v1 in ((620, 192, 760, 208), (880, 300, 896, 390), (1010, 460, 1100, 476)): k.floor(Polygon([E(*p) for p in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))]), 0, "marble_sea", TURN, up=1.4)
    room = k.space("RESTAURANT")["p"].buffer(1.5, join_style=2); [k.slab(p.difference(room), a, b, "carpet_wine") for p, a, b in STEPS]        # the steps of the stairs to the guest floor, without the corner that came through our wall
STEPS = [(p, a, b) for p, a, b, m in gray.SOLID if a == 176 and m in ("carpet", "floor") and p.intersects(next(q for q in gray.SPACE if q["n"] == "RESTAURANT")["p"])]
def plan(k):
    for p, a, b in STEPS: k.hide(0, 0, 0, 0, (a + b) / 2 - 1, (a + b) / 2 + 1, poly=p)
    k.dark.append((rect(860, 270, 960, 404), 0, 130))
    for u, v in TABLES: q = lambda a, b, c, d: Polygon([E(u + a, v + b), E(u + c, v + b), E(u + c, v + d), E(u + a, v + d)]); [k.hide(0, 0, 0, 0, -1, 31, poly=q(*w)) for w in ((-27, -27, 27, 27), (-63, -15, -35, 15), (35, -15, 63, 15))]
    for a in ((980, 300, 1160, 340), (904, 410, 1000, 456), (1160, 210, 1300, 240), (980, 600, 1044, 664), (1060, 640, 1110, 690), (900, 560, 940, 690)): u0, v0, u1, v1 = a; k.hide(0, 0, 0, 0, -1, 41, poly=Polygon([E(u0 - 1, v0 - 1), E(u1 + 1, v0 - 1), E(u1 + 1, v1 + 1), E(u0 - 1, v1 + 1)]))
    k.hide(1170, 510, 1210, 890, -1, 49); k.hide(1286, 538, 1302, 862, 20, 131); k.hide(1137, 537, 1163, 873, -1, 31); [k.hide(x - 26, y - 26, x + 26, y + 26, -1, 31) for x, y in ((900, 500), (900, 700), (930, 900))]
def build(k): thresholds(k); restaurant(k); kitchen(k); laundry(k); passage(k); bar(k)
