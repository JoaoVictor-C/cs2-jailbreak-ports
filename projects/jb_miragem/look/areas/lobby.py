"""LOBBY, LINK, LUGGAGE and the cage lift.
LOBBY: "Check-out morning that never came: the trunks stand packed at the foot of the stairs, all the keys still hang on the wall." One thing: the grand stairs in red below the golden palm (chandelier), with the daylight of the Palm Court behind.
LINK: "The guests of sixty years looked at these pictures on the way to their bath." One thing: the light in the ceiling above the painted lakes.
LUGGAGE: "Everybody's suitcases, and nobody comes to fetch them." One thing: the wall of suitcases, one of them coral."""
import math, random
from shapely.geometry import Point, Polygon, LineString, box as rect
from shapely.ops import unary_union as U
from shapely.affinity import rotate, translate
BOX = ((-900, -280, -20), (460, 1262, 540))
VIEWS = {"door": (40, 1008, 64, -12, 246, 100), "stairs": (-140, 440, 240, 8, 75, 100), "desk": (40, 800, 64, -8, 12), "west": (250, 700, 64, -12, 165, 100), "gallery": (-480, 980, 240, 10, -48, 100), "under": (-480, 360, 64, -2, 60), "link": (-600, 40, 64, -6, 216, 100), "luggage": (-720, 1036, 64, 4, 80, 100)}
PAINT = lambda c: dict(src="beige_wall_001", color=c, units=96, px=512, rough=(.9, 0), contrast=.8)
MATERIALS = dict(lobby_dawn=PAINT("#f0d3a2"), lobby_mist=PAINT("#d3decb"), lobby_far=PAINT("#8fbab0"))        # the colors of the painted landscapes
STYLES = {"LOBBY": dict(floor="checker_sea", wall="ivory", upper="sealight", picture=(458, "gilded"), dado=("panel_walnut", 64), skirt="walnut", rail="walnut", casing="walnut", sash="walnut", jamb="white", cornice=None),
    "LINK": dict(floor="calcada", wall="sealight", dado=("panel_ivory", 56), skirt="white", rail="white", casing="white", jamb="white", cornice=("white", .8)),
    "LUGGAGE": dict(floor="planks", wall="ivory", dado=("sea", 52), rail="sea", skirt="walnut", casing="walnut", jamb="white", cornice=None)}
FINE = ["IN A DOOR white", "IN A DOOR marble_sea", "IN A DOOR brass",        # columns and rail in the wide opening between gallery and Palm Court: a rail stood there in the gray map, nobody walks through (all doors are checked: nothing else is listed)
    "WALK THROUGH people run through lobby_lobby_sconce", "WALK THROUGH people run through white (661",        # hang 110 above the floor of the gallery (the check takes the floor of another room, 288)
    "WALK THROUGH people run through lobby_lobby_torch",        # the lamp on the post of the stairs: the gray curb below it stops people
    "WALK THROUGH people run through lobby_lobby_desk",        # an L: the check also counts the place of the porter behind it
    "fern_plant_2 is inside palm_tree", "lobby_lobby_pot is inside palm_tree",        # they grow in the same pot
    '"OLD BATHS"', '"CABINS"', '"BIG BELL"']        # labels of the baths and the police post, seen through my box
LIT = {"LOBBY", "LINK", "LUGGAGE"}
WARM = "255 226 186"; S, E, N, W = (-540, 320, 1, 0), (420, 320, 0, 1), (420, 1024, -1, 0), (-540, 1024, 0, -1); YAW = {S: 90, E: 180, N: 270, W: 0}        # the four walls of the lobby: s along the wall. S: x + 540, E: y - 320, N: 420 - x, W: 1024 - y
GAL = 177; STAIR = (-140, 600); M = (40, 868)        # floor of the gallery, place of the chandelier, star in the floor
yaw = lambda f: round(math.degrees(math.atan2(f[2], -f[3]))) % 360
MITRE = dict(join_style=2, mitre_limit=3); circle = lambda x, y, r, n=40: [(x + r * math.cos(2 * math.pi * i / n), y + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
def plan(k):
    H = k.hide; gone = {("PALM COURT", 115), ("MIDNIGHT CLUB", 418.5), ("RESTAURANT", 418.5), ("RECEPTION", 411), ("CHECK-IN ANY TIME.  NO CHECK-OUT.", 295)}; k.gray.TEXT[:] = [t for t in k.gray.TEXT if (t[0], t[1]) not in gone or t[:2] == ("RESTAURANT", 418.5) and t[2] < 320]        # only these, hide_text would take the same words in other areas
    H(-545, 300, 425, 1030, 176, 213, ["rail"]); H(-545, 320, 425, 1030, 0, 161, ["trim"]); H(-385, 735, -245, 905, 0, 39); H(-450, 900, -310, 1040, 0, 200); H(140, 890, 280, 1030, 0, 200); H(-185, 785, -95, 835, 0, 45); H(-270, 420, -10, 730, 0, 31, ["trim"])
    H(195, 422, 305, 526, 0, 341); H(305, 527, 315, 535, 0, 71, ["wood"]); H(177, 411, 187, 421, 175, 241, ["wood"]); H(285, 699, 421, 1001, 0, 141, ["wood", "trim"]); H(299, 759, 311, 773, 49, 59, ["shine"], False); H(407, 711, 413, 1000, 60, 141, ["shine"], False); H(-884, 1026, -556, 1244, 0, 75, ["wood"])
def build(k): R = random.Random(4); hall(k); ceiling(k); walls(k); gallery(k); stairs(k); lift(k); reception(k); guests(k); link(k); luggage(k, R)
# ---------------------------------------------------------------- pieces that are used more than once
def along(k, f, a, b, z, prof, mat): k.sweep([k.on(f, a, 0, z), k.on(f, b, 0, z)], prof, mat, wall=True)
def ring(k, f, pts, prof, mat, d=0): k.sweep([k.on(f, s, d, z) for s, z in pts], prof, mat, (-f[3], f[2], 0), closed=True)        # a frame on a wall, pts against the clock seen from the room's left: its profile grows inwards
def head(a, b, z0, z1, rise, n=16): m, r = (a + b) / 2, (b - a) / 2; return [(b, z0), *[(m + r * math.cos(math.pi * i / n), z1 - rise + rise * math.sin(math.pi * i / n)) for i in range(n + 1)], (a, z0)]        # outline with a round top
FRAME = [(0, 0), (0, 2.6), (1.6, 3.2), (3, 2.4), (4.4, 2.6), (5.4, 1.4), (5.4, 0)]; THIN = [(0, 0), (0, 1.5), (1.2, 1.9), (2.2, 1.1), (2.4, 0)]
def framed(k, f, pts, mat, frame="gilded", d=.6, prof=FRAME, **q): k.plate(f, Polygon(pts).buffer(.8, **MITRE), d - .3, d + .6, mat, **q) if mat else None; ring(k, f, pts, [(-a, b) for a, b in prof], frame, d)
def pilaster(k, f, s, z0, z1, w=22, mat="white"):
    """flat pillar with foot, two ribs and a capital of palm leaves"""
    k.box_on(f, s - w / 2, s + w / 2, .2, 5, z0, z1 - 30, mat); k.box_on(f, s - w / 2 - 1.5, s + w / 2 + 1.5, .1, 6.6, z0, z0 + 12, mat); k.box_on(f, s - w / 2 - .7, s + w / 2 + .7, .15, 5.8, z0 + 12, z0 + 15, mat); [k.box_on(f, s + q - 1, s + q + 1, 4.8, 5.7, z0 + 20, z1 - 36, mat) for q in (-6, 0, 6)]; k.prop("mi_lobby_capital", *k.on(f, s, .3, z1 - 32.4), yaw(f))
def sconce(k, f, s, z, d=0, lm=260): k.prop("mi_lobby_sconce", *k.on(f, s, d, z), yaw(f)); k.lamp(*k.on(f, s, d + 20, z + 12), lm, 300, WARM)
def pendant(k, x, y, z, lm=520, reach=420, color=WARM): k.prop("mi_lobby_pendant", x, y, z, 15); k.lamp(x, y, z - 36, lm, reach, color)
def landscape(k, f, shape, d, seed, palms=True):
    """a painted view as relief of colored plaster: dawn, sun, three rows of mountains, the lake, palms. Every layer .35 in front of the last"""
    R = random.Random(seed); a, z0, b, z1 = shape.bounds; w, h = b - a, z1 - z0; L = [0]; n = 26
    def layer(p, mat): p = p.intersection(shape.buffer(1.8 - L[0] * .45, **MITRE)).buffer(0); k.plate(f, p, d + L[0] - .5, d + L[0], mat) if not p.is_empty else None; L[0] += .35
    def ridge(base, amp, peaks): F = [(R.uniform(.5, 1.6), R.uniform(0, 6)) for _ in range(3)]; return Polygon([(a - 5, z0 - 5), *[(a + w * i / n, z0 + h * (base + amp * (sum(math.sin(q * i / n * 6 + o) for q, o in F) / 4) + max([0] + [t * max(0, 1 - ((i / n - c) / s) ** 2) ** .5 for c, t, s in peaks]))) for i in range(n + 1)], (b + 5, z0 - 5)])
    layer(shape.buffer(3), "lobby_dawn"); c = R.uniform(.3, .7); sx, sz = a + w * c, z0 + h * .62; rays = U([Polygon([(sx, sz), (sx + 2 * h * math.cos(t - .05), sz + 2 * h * math.sin(t - .05)), (sx + 2 * h * math.cos(t + .05), sz + 2 * h * math.sin(t + .05))]) for t in [math.pi * i / 10 for i in range(-1, 12)]]); layer(U([rays.difference(Point(sx, sz).buffer(w * .13)), Point(sx, sz).buffer(w * .145).difference(Point(sx, sz).buffer(w * .125))]), "ivory"); layer(Point(sx, sz).buffer(w * .1), "gilded")
    layer(ridge(.46, .09, []), "lobby_mist"); q = .3 if c > .5 else .72; layer(ridge(.3, .07, [(q, .33, .1), (q + (.17 if q < .5 else -.17), .17, .12)]), "lobby_far"); layer(ridge(.24, .07, [(1 - q, .1, .22)]), "seamid"); layer(rect(a - 5, z0 - 5, b + 5, z0 + h * .2), "sealight"); layer(U([rect(a + w * x, z0 + h * y, a + w * (x + l), z0 + h * y + max(.7, h * .005)) for x, y, l in ((.14, .16, .34), (.52, .125, .3))]), "ivory")
    P = [ridge(.06, .05, [])]
    for x, t, e in (((.14, .5, .1), (.27, .36, -.06), (.88, .44, -.12)) if palms else ()):
        x, t = a + w * x, h * t; u = min(w * .2, h * .16); top = (x + w * e * .5, z0 + t); P.append(LineString([(x, z0), (x + w * e * .12, z0 + t * .5), top]).buffer(max(.8, w * .008)))
        for g in (-28, 14, 52, 90, 128, 166, 208): g += R.uniform(-8, 8); r = math.radians(g); m_ = (top[0] + u * .6 * math.cos(r), top[1] + u * .6 * math.sin(r) + u * .1); e_ = (top[0] + u * math.cos(r), top[1] + u * math.sin(r) - u * .22); v = u * .09; P.append(Polygon([top, (m_[0] - v * math.sin(r), m_[1] + v * math.cos(r)), e_, (m_[0] + v * math.sin(r), m_[1] - v * math.cos(r))]).buffer(.05))
    layer(U(P).buffer(.35, 2).simplify(.12), "sea")
def rug(k, x0, y0, x1, y1, z, mat, scale=1., up=1.7, turn=0): k.floor((x0, y0, x1, y1), z, mat, turn, up, (x0, y1, 0), scale)
# ---------------------------------------------------------------- the floor and the star in it
def hall(k):
    room = rect(-540, 320, 420, 1024); k.floor(room.buffer(-.5).difference(room.buffer(-15)), 0, "marble_sea", up=1.4); k.floor(room.buffer(-15.1).difference(room.buffer(-19)), 0, "brass_old", up=1.5); x, y = M; C = lambda r: Point(x, y).buffer(r, 16)
    for p, m, u in ((C(106).difference(C(97)), "marble_black", 1.5), (C(97.1).difference(C(94)), "brass", 1.7), (C(94.1), "marble", 1.5), (C(74).difference(C(71)), "marble_sea", 1.9)): k.floor(p, 0, m, up=u)
    P = lambda a, r: (x + r * math.sin(math.radians(a)), y + r * math.cos(math.radians(a)))
    for i in range(8):        # eight rays, every ray half dark and half light: the old star of the sailors
        r = 92 if i % 2 == 0 else 62
        for s in (-1, 1): k.floor(Polygon([(x, y), P(45 * i, r), P(45 * i + 22.5 * s, 25)]), 0, ("marble_black" if s > 0 else "ochre") if i % 2 == 0 else ("marble_sea" if s > 0 else "sealight"), up=2.2)
    k.floor(C(9), 0, "brass", up=2.6)
# ---------------------------------------------------------------- the ceiling: beams, coffers, the round field with the chandelier
def ceiling(k):
    from kit import CORNICE
    X, Y, t = (-320, 40, 230), (420, 780), 12; cx, cy = STAIR
    for x in X: k.box((x - t, 319.5, 484), (x + t, 1024.5, 511.9), "white")
    xs, ys = [-540, *X, 420], [320, *Y, 1024]
    for y in Y: [k.box((a + (t - .5 if a in X else -.5), y - t, 485), (b - (t - .5 if b in X else -.5), y + t, 511.9), "white") for a, b in zip(xs, xs[1:])]
    for a, b in zip(xs, xs[1:]):
        for c, d in zip(ys, ys[1:]):
            x0, y0, x1, y1 = a + (t if a in X else 0), c + (t if c in Y else 0), b - (t if b in X else 0), d - (t if d in Y else 0); k.sweep([(x0, y0, 511.9), (x1, y0, 511.9), (x1, y1, 511.9), (x0, y1, 511.9)], CORNICE(1.5), "white", closed=True, wall=True)
            if (a, c) == (-320, 420): continue
            g = 24; k.sweep([(x0 + g, y0 + g, 511), (x1 - g, y0 + g, 511), (x1 - g, y1 - g, 511), (x0 + g, y1 - g, 511)], [(0, .5), (0, -2), (1.6, -2.8), (3.4, -1.6), (3.4, .5)], "gilded", closed=True) if min(x1 - x0, y1 - y0) > 70 else None
    k.ceiling(Point(cx, cy).buffer(141, 16), 512, "sealight", down=2); [k.sweep([(*p, 511.5) for p in circle(cx, cy, r, 48)], q, m, closed=True) for r, q, m in ((146, [(-7, .4), (-7, -3), (-4, -6.4), (2, -7), (6, -4), (6, .4)], "white"), (137, [(-1.6, 0), (-1.2, -2.6), (1.2, -2.6), (1.6, 0)], "gilded"))]
    for i in range(24): a = 2 * math.pi * i / 24; u = lambda r, e: (cx + r * math.cos(a + e), cy + r * math.sin(a + e)); r = 126 if i % 2 else 96; k.slab(Polygon([u(36, -.05), u(r * .7, -.045), u(r, 0), u(r * .7, .045), u(36, .05)]), 508.9, 510.5, "gilded" if i % 2 else "white")
    k.prop("mi_lobby_rose", cx, cy, 510.2); k.prop("mi_lobby_chandelier", cx, cy, 509); [k.lamp(cx + 62 * math.cos(a), cy + 62 * math.sin(a), 322, 1700, 900, WARM) for a in (math.pi / 2, math.pi * 7 / 6, math.pi * 11 / 6)]
# ---------------------------------------------------------------- the walls above
def walls(k):
    from kit import SKIRT, RAIL
    for f, L in ((W, (226, 414, 602)), (E, (14, 150, 286, 478, 692))): [pilaster(k, f, s, GAL, 454) for s in L]
    for f, s in ((S, 126), (S, 814), (E, 14)): pilaster(k, f, s, GAL, 454) if f is S else None
    for s in (510, 690, 250): pilaster(k, N, s, 0, 454)        # between the high windows
    for f, a, b in ((W, 211, 704), (S, 0, 138), (S, 802, 960), (E, 0, 301), (N, 840, 960), (W, 0, 14)):        # wood at the foot of the gallery walls
        n = max(1, round((b - a) / 40)); k.plate(f, rect(a, GAL, b, GAL + 32), .05, 1, "panel_walnut", fit=((b - a) / n, 32), at=(-a, GAL + 32)); along(k, f, a, b, GAL, [(x + .9 if x else 0, z) for x, z in SKIRT], "walnut"); along(k, f, a, b, GAL + 32, [(x + .8 if x else 0, z) for x, z in RAIL], "walnut")
    for f, a, b, mat in ((W, 243, 397, 1), (W, 431, 585, 2), (E, 31, 133, "mirror"), (E, 167, 269, "mirror")):        # two painted lakes in the west, two mirrors in the east: the daylight comes back from them
        p = head(a + 10, b - 10, 226, 432, (b - a - 20) / 2); framed(k, f, p, mat if mat == "mirror" else None); landscape(k, f, Polygon(p).buffer(0), 1.1, mat) if mat != "mirror" else None
        if mat == "mirror": m = (a + b) / 2; [k.box_on(f, m + q - .7, m + q + .7, 1.1, 2.4, 227, 428, "gilded") for q in (-17, 17)]; [k.box_on(f, a + 11, b - 11, 1.1, 2.2, z, z + 1.4, "gilded") for z in (290, 352)]
    for f, a, b in ((W, 24, 204), (E, 310, 456)): framed(k, f, [(b - 8, 318), (b - 8, 440), (a + 8, 440), (a + 8, 318)], "damask_cream", "gilded", at=(0, 440))        # above the two doors
    for f, a, b in ((S, 18, 110), (S, 832, 942), (N, 852, 948)): framed(k, f, head(a, b, 226, 432, 30), "damask_cream", "gilded", at=(0, 432))
    framed(k, N, [(80, 210), (80, 440), (16, 440), (16, 210)], "damask_cream", "gilded", at=(0, 440))
    for s in (114, 302, 490): sconce(k, W, s + 300 if 0 else s, 0) if 0 else None
    [sconce(k, W, s, 300, 5.2) for s in (226, 414, 602)]; [sconce(k, E, s, 300, 5.2) for s in (150, 286, 478, 692)]; [sconce(k, S, s, 300, 5.2) for s in (126, 814)]
    # the three arches and the small one to the Palm Court
    B = (-400, -240, -40, 110, 260); o = [(a + 540 + (5 if i == 0 else 4.4), b + 540 - (5 if i == 3 else 4.4), 90 if b - a > 180 else 76) for i, (a, b) in enumerate(zip(B, B[1:]))]; wall = rect(139.5, 300, 800.5, 400.4)
    for a, b, h in o: wall = wall.difference(Polygon(head(a, b, 290, 302 + h, h)))
    k.plate(S, wall, -15.8, -.3, "white"); [k.sweep([k.on(S, *q[:1], -.4, q[1]) for q in head(a, b, 302, 302 + h, h)[1:-1]], [(-x, y) for x, y in ((0, 0), (0, 2), (1.6, 2.8), (3, 1.8), (4.2, 1.6), (4.2, 0))], "gilded", (0, 1, 0)) for a, b, h in o]
    [k.column(x, 312, GAL, 302, 5.2, "marble_sea", "white", "gilded") for x in B[1:-1]]; [k.box_on(S, a, b, -15.8, .8, 176.2, 302, "white") for a, b in ((139.5, 145), (795, 800.5))]; k.box_on(S, 139.5, 800.5, -15.5, 1.6, 174, 177.4, "marble")
    [framed(k, S, [(b, 414), (b, 444), (a, 444), (a, 414)], None, "white", 0, THIN) for a, b in ((160, 365), (435, 780))]
    k.prop("mi_lobby_clock", *k.on(S, 400, .6, 431), 90)
    for a, b in ((100, 210), (550, 660), (720, 830), (290, 470)):        # the high windows: round heads, rod, curtains
        k.arch(N, a, b, 395, 440, "white", -5.4, -.3)
        if b - a < 120: k.tube([k.on(N, a - 15, 7.4, 447), k.on(N, b + 15, 7.4, 447)], 1.3, "brass", 10); [(k.ball(*k.on(N, s, 7.4, 447), 2.6, "brass", 10, 6), k.tube([k.on(N, s + e, .3, 447), k.on(N, s + e, 7.4, 447)], .9, "brass", 8)) for s, e in ((a - 15, 3), (b + 15, -3))]; k.prop("mi_lobby_curtain_r", *k.on(N, b + 11, 3, 6), 270, 1.04); k.prop("mi_lobby_curtain_l", *k.on(N, a - 11, 3, 6), 270, 1.04)
    k.box_on(N, 276, 484, .1, 3, 153, 176, "walnut"); k.box_on(N, 272, 488, .1, 5, 176, 179, "walnut"); k.text("BOM DIA", *k.on(N, 380, 4.2, 164.5), 270, 30)
# ---------------------------------------------------------------- the gallery
def gallery(k):
    T = lambda p, m: k.ceiling(p, 160, "panel_ivory"); T(rect(-539.9, 320.1, 419.9, 419.9), "tin"); T(rect(-539.9, 420, -420.1, 1023.9), "tin"); T(rect(300.1, 420, 419.9, 780), "tin")
    k.floor(U([rect(-539, 321, 419, 419.5), rect(-539, 419, -420.5, 1023), rect(300.5, 419, 419, 789.5)]), 176, "parquet")
    rug(k, -512, 338, 392, 402, 176, "runner", .5, 1.6, 90); rug(k, -512, 402.1, -448, 1012, 176, "runner", .5, 1.6); rug(k, 328, 402.1, 392, 778, 176, "runner", .5, 1.6); rug(k, -204, 402.1, -76, 420, 176, "runner", 1, 1.6)
    edge = [(0, -16.4), (1.4, -16.2), (1.8, -14), (1.8, -7), (2.6, -5.8), (4, -3), (4, .8), (3.4, 1.4), (0, 1.5)]; E_ = ([(-420, 1023.9), (-420, 420), (-271, 420)], [(-9, 420), (196, 420)], [(300, 527), (300, 790), (419.9, 790)])
    for p in E_: k.sweep([(*q, 176) for q in p], edge, "white", wall=True); k.sweep([(q[0], q[1], 166) for q in p], [(1.7, -1), (2.5, -.8), (2.5, .8), (1.7, 1)], "gilded")
    k.box((196, 419.9, 159.8), (304, 420.8, 177.2), "white"); k.box((296.6, 416.4, GAL - .2), (303.4, 420.6, GAL + 37), "gilded", .5); k.box((299.2, 420.9, 159.8), (300.1, 526.9, 177.2), "white")
    for lo, hi in (((-441, 411, 147), (-427, 1024.4, 160)), ((-540.4, 397, 146.8), (420.4, 411, 160)), ((307, 411, 147), (321, 776, 160)), ((307, 776, 146.9), (420.4, 790, 160))): k.box(lo, hi, "white")        # beams on the columns
    [k.column(x, y, 1, 146.9, 9.2, "marble_sea", "white", "white") for x, y in ((-434, 640), (-434, 800), (-434, 404), (-290, 404), (314, 560), (314, 774), (150, 404))]
    [k.prop("mi_lobby_console", -427.3, y, 159.6, 0, .34) for y in range(440, 1020, 40)]; [k.prop("mi_lobby_console", 307.3, y, 159.6, 180, .34) for y in range(548, 780, 40)]; [k.prop("mi_lobby_console", x, 410.7, 159.6, 90, .34) for x in (*range(-400, -270, 40), 0, 40, 80, 120, 160)]
    line = lambda a, b, n: [tuple(p + (q - p) * i / n for p, q in zip(a, b)) for i in range(n + 1)]
    k.rail([(x, y, GAL - .6) for x, y in line((-422, 1021), (-422, 418), 5) + line((-422, 418), (-271, 418), 1)[1:]]); k.rail([(x, 418, GAL - .6) for x in (-8, 94, 197)]); k.rail([(x, y, GAL - .6) for x, y in line((302, 528), (302, 788), 2) + [(417, 788)]]); k.rail([(x, 310, 177.3) for x in (-392, -248)]); k.rail([(x, 310, 177.3) for x in (-232, -48)]); k.rail([(x, 310, 177.3) for x in (-32, 102)]); k.rail([(x, 310, 177.3) for x in (118, 252)])
    for x, y in ((-487, 520), (-487, 720), (-487, 910), (-390, 358), (-140, 358), (115, 358), (366, 480), (366, 700)): pendant(k, x, y, 159)
    for s, t, m, c in ((160, "RESTAURANT", "sea", "214 172 96 255"), (307, "MIDNIGHT CLUB", "ink", "255 122 84 255")): k.box_on(E, s - 54, s + 54, .2, 2, 142, 156, "brass"); k.box_on(E, s - 52.5, s + 52.5, 1.5, 2.6, 143.2, 154.8, m); k.text(t, *k.on(E, s, 3.4, 149), 180, 25, c)        # names over the two doors in the east
    sconce(k, N, 905, 100)
    for x, y, t, r in ((115, 340, "PALM COURT", 52), (-390, 340, "PALM COURT", 52)): k.box((x - r, y - 1, 143), (x + r, y + 1, 155), "sea", .3); k.box((x - r - 1, y - 1.3, 142), (x + r + 1, y + 1.3, 143.2), "brass"); k.text(t, x, y + 2, 149, 90, 25); [k.tube([(x + q, y, 154.5), (x + q, y, 159.5)], .5, "brass", 6) for q in (-40, 40)]
# ---------------------------------------------------------------- the grand stairs
def pier(k, x, y, z, h):
    k.box((x - 7.5, y - 7.5, z), (x + 7.5, y + 7.5, z + 6), "marble", .6); k.box((x - 6.3, y - 6.3, z + 6), (x + 6.3, y + 6.3, z + h - 4), "marble", .5); k.box((x - 7.8, y - 7.8, z + h - 4), (x + 7.8, y + 7.8, z + h), "marble", .9)
    k.prop("mi_lobby_torch", x, y, z + h - .2); k.lamp(x, y, z + h + 72, 300, 340, WARM)
def stairs(k):
    k.stairs_carpet((-259.8, 728), (0, -1), 239.6, 0, 176, "runner", inset=56)
    for f, flip, x in (((-259.5, 420, 0, 1), False, -264.5), ((-20.5, 728, 0, -1), True, -15.5)):
        P = [(0, .2), (307.7, .2), (307.7, 183), (294, 183), (0, 15)]; Q = lambda p: [(s if flip else 308 - s, z) for s, z in p]; way = Q([(0, 15), (294, 183), (307, 183)]); k.plate(f, Polygon(Q(P)), 0, 10, "marble"); k.box_on(f, .3, 307.7, 9.5, 11.5, .3, 10, "marble_sea")
        t = Polygon(Q([(64, 20), (292, 20), (292, 150.3)])); c = list(t.exterior.coords)[:-1]; k.plate(f, t, 9.6, 10.4, "marble_sea"); k.sweep([k.on(f, *q[:1], 9.9, q[1]) for q in c], [(a if t.exterior.is_ccw else -a, b) for a, b in THIN], "gilded", (-f[3], f[2], 0), closed=True)
        cap = [(-6, -2), (6, -2), (6.8, -1), (6.8, 1), (6, 1.8), (-6, 1.8), (-6.8, 1), (-6.8, -1)]; k.sweep([k.on(f, s, 5, z + .5) for s, z in way], cap, "marble"); k.rail([(x, 720, 21.9), (x, 627, 75), (x, 531, 129.9), (x, 434, 185.3), (x, 424, 185.3)], h=31, posts=False); pier(k, x, 723, .9, 57); pier(k, x, 418, 176.6, 42)
    b = (-10.5, 419.9, -1, 0); k.plate(b, rect(0, 0, 259, 159.9), .1, 1, "ivory"); n = 4; k.plate(b, rect(0, 0, 259, 64), .9, 1.8, "panel_walnut", fit=(259 / n, 64), at=(0, 64)); from kit import SKIRT, RAIL; along(k, b, 0, 259, 0, [(x + 1.5 if x else 0, z) for x, z in SKIRT], "walnut"); along(k, b, 0, 259, 64, [(x + 1.5 if x else 0, z) for x, z in RAIL], "walnut"); p = [(209, 76), (209, 138), (50, 138), (50, 76)]; framed(k, b, p, None, d=1); landscape(k, b, Polygon(p).buffer(0), 1.5, 5)        # behind the stairs
# ---------------------------------------------------------------- the lift: a golden cage
def lunette(k, y, z, h):
    """arch with rays between two posts of the cage"""
    m = 250; k.tube([(m + 45.5 * math.cos(math.pi * i / 14), y, z + (h - 4) * math.sin(math.pi * i / 14)) for i in range(15)], 1, "gilded", 8); k.box((204, y - 1, z + h - 2), (296, y + 1, z + h), "gilded", .3); k.box((204, y - 1, z - 2), (296, y + 1, z), "gilded", .3)
    [k.tube([(m + 9 * math.cos(a), y, z + 7 * math.sin(a)), (m + 44.8 * math.cos(a), y, z + (h - 4.5) * math.sin(a))], .6, "gilded", 6) for a in [math.pi * i / 6 for i in range(1, 6)]]; k.tube([(m + 9.5 * math.cos(math.pi * i / 10), y, z + 7.5 * math.sin(math.pi * i / 10)) for i in range(11)], .9, "gilded", 6)
def lift(k):
    for x in (201.5, 298.5):
        for y in (426.5, 518.5): k.box((x - 3.6, y - 3.6, .8), (x + 3.6, y + 3.6, 9), "gilded", .7); k.lathe(x, y, 9, [(2.9, 0), (2.9, 2), (2.2, 4), (2.2, 160), (3, 162), (3, 168), (2.2, 170), (2.2, 308), (3.4, 313), (3.4, 318)], "gilded", 14)
        [k.prop("mi_lobby_grille", x, 472.5, z, 0) for z in (3, 109, 215)]; [k.box((x - 1.5, 429, z), (x + 1.5, 516, z + 2.2), "gilded", .3) for z in (.9, 106.9, 212.9, 318.9)]; k.box((x + (4 if x < 250 else -5), 471, 1), (x + (5 if x < 250 else -4), 474, 326.5), "iron")        # rail the cabin runs on
    lunette(k, 518.5, 124, 34); lunette(k, 518.5, 284, 36); lunette(k, 426.5, 290, 30)
    for z0, z1, o in ((326, 330, 1), (330, 337, -1), (337, 340.5, 2.5)): k.box((197 - o, 422 - o, z0), (303 + o, 523 + o, z1), "gilded", .6)
    for i in range(16): a = 2 * math.pi * i / 16; u = lambda r, z: (250 + r * 1.05 * math.cos(a), 472.5 + r * math.sin(a), z); k.tube([u(46, 339.8), u(45, 352), u(38, 366), u(25, 377), u(9, 384)], .9, "gilded", 6)
    [k.tube([(250 + r * 1.05 * math.cos(2 * math.pi * i / 24), 472.5 + r * math.sin(2 * math.pi * i / 24), z) for i in range(24)], q, "gilded", 6, closed=True) for r, z, q in ((46, 340.5, 1.4), (38, 366, .9))]; k.lathe(250, 472.5, 382, [(10, 0), (11, 2), (8, 4), (3, 6), (2.4, 9), (5, 13), (5, 17), (1.6, 22), (.9, 30), (0, 36)], "gilded", 16)
    for x0, y0, y1, z, t, y_, f in ((310, 527, 534, .9, 90, 536, 90), (182, 413, 420, GAL - .4, 86, 410.7, 270)): k.box((x0 - 4, y0, z), (x0 + 4, y1, z + t), "walnut", .5); q = z + t - 10 if f == 90 else 252; q = 80 if f == 90 else q; e = (y1 - 2, y1 + .8) if f == 90 else (y0 - 1.2, y0 + 1); k.box((x0 - 13, e[0], q - 6), (x0 + 13, e[1], q + 6), "sea", .2); k.ball(x0, (y0 + y1) / 2, z + t + 2.4, 3, "brass", 12, 6)
def cage(k):
    """the cabin, built where the ride starts (floor 205..295 x 426..514, its top at 6)"""
    k.box((207, 428, 5.9), (293, 512, 6.7), "carpet_wine"); [k.lathe(x, y, 5.5, [(1.6, 0), (1.6, 3), (1.1, 5), (1.1, 100), (1.8, 104)], "brass", 10) for x in (208, 292) for y in (430, 510)]
    for x, s in ((208, 1), (292, -1)): k.box((x - .8, 431, 6), (x + .8, 509, 42), "walnut", .3); k.tube([(x, 430, 46), (x, 510, 46)], 1.1, "brass", 8); [k.box((x + s * .7, 434 + 26 * i, 11), (x + s * 1.5, 456 + 26 * i - .5, 38), "rosewood", .4) for i in range(3)]; k.many([((x - .4, 431 + 7.9 * i, 46.5), (x + .4, 431.8 + 7.9 * i, 108)) for i in range(1, 10)], "brass")
    k.box((205, 427, 108), (295, 513, 113), "walnut", .8); k.box((207, 429, 113), (293, 511, 115), "brass", .5); k.lathe(250, 470, 114.5, [(40, 0), (36, 5), (24, 10), (8, 13), (3, 14), (3, 18), (0, 21)], "brass_old", 20); k.lathe(250, 470, 97, [(0, 0), (6, 2), (8.5, 6), (8.5, 9), (4, 11.5)], "lit_soft", 16)
RIDES = {"cage": cage}
# ---------------------------------------------------------------- reception
def reception(k):
    from kit import CORNICE, SKIRT
    k.plate(E, U([rect(364, 64, 703.9, 159.8), rect(470.2, 150, 703.9, 176.5)]), .4, 2, "walnut"); [k.box_on(E, s - 6, s + 6, 1.8, 7, 1, 148, "walnut") for s in (372, 689)]; k.box_on(E, 364, 703.8, 1.8, 5, 141, 160 - .2, "walnut"); along(k, E, 471, 703.8, 177.5, [(a + (1.9 if a else 0), b) for a, b in CORNICE(1.25)], "walnut")
    [k.prop("h_keyrack", *k.on(E, y - 320, 1.8, 66), 180, .95) for y in (776.5, 923.5)]; k.box_on(E, 380, 681, 1.9, 9, 60, 66.3, "walnut"); k.text("RECEPTION", *k.on(E, 575, 6.2, 150.5), 180, 32)
    p = head(498, 674, 194, 440, 60); framed(k, E, p, None); landscape(k, E, Polygon(p).buffer(0), 1.1, 7)
    k.prop("mi_lobby_desk", 309, 846, .8, 0, .985, probed=False); z = 50; k.prop("mi_lobby_bell", 305, 766, z, 0, 1.5); k.text("CHECK-IN ANY TIME.  NO CHECK-OUT.", 295, 846, 28, 180, 26) if 0 else None
    [sconce(k, E, s, 112, 7, 340) for s in (372, 689)]
    for y, a in ((736, 180), (936, 172)): k.prop("h_lamp_desk", 312, y, z, a); k.lamp(300, y, z + 17, 240, 240, WARM)
    k.prop("h_ledger", 311, 850, z, 176); k.prop("CashRegister_01", 372, 967, 48.4, 90, .8); k.prop("antique_ceramic_vase_01", 310, 890, z, 0, .9); k.prop("vintage_grandfather_clock_01", 372, 1010.5, .9, 270)
# ---------------------------------------------------------------- seats, trunks, plants
def palm(k, x, y, a, size, kind=1): k.prop("mi_lobby_pot", x, y, .9, a); k.prop("models/props/de_dust/hr_dust/foliage/palm_tree_small_0" + str(kind), x, y, 24, a, size); k.prop("models/cs_italy/foliage/fern/fern_plant_2", x + 14, y - 11, 27.5, a + 60, .9)
def guests(k):
    rug(k, -400, 712, -236, 912, 0, "rug_sea", 1.1, 1.9, 90) if 0 else rug(k, -398, 716, -206, 844, 0, "rug_sea", 1, 1.9); k.prop("mi_lobby_sofa", -315, 880, .9, 270); k.prop("mi_lobby_sofa_small", -360, 790, 1.8, 0); k.prop("mi_lobby_table", -285, 810, 1.8, 90 if 0 else 0); k.prop("h_ledger", -292, 806, 18, 30, .7); k.prop("tea_set_01", -272, 816, 18, 80, .8)
    palm(k, -380, 970, 20, 1.2, 3); palm(k, 210, 960, 200, .95)
    k.prop("mi_lobby_trunk_a", -140, 810, .9, 270); k.prop("mi_lobby_trunk_open", -158, 810, 22.8, 270); k.prop("mi_lobby_hatbox", -117, 808, 22.8, 30)
    k.prop("ClassicConsole_01", *k.on(W, 464, 16.5, .9), 0); k.prop("brass_candleholders", *k.on(W, 464, 15, 38.2), 0, .7); p = head(434, 494, 74, 138, 26); framed(k, W, p, "mirror")
    for f, s, w, q in ((W, 340, 54, 11), (W, 560, 54, 12), (S, 330, 66, 13), (S, 470, 66, 14), (S, 820, 90, 15)): p = [(s + w / 2, 84), (s + w / 2, 134), (s - w / 2, 134), (s - w / 2, 84)]; framed(k, f, p, None); landscape(k, f, Polygon(p).buffer(0), 1.1, q)
# ---------------------------------------------------------------- the link
LS, LE, LN, LW = (-884, -260, 1, 0), (-556, -260, 0, 1), (-556, 74, -1, 0), (-884, 74, 0, -1)
def picture(k, f, s, z, w, h, seed): p = [(s + w / 2, z - h / 2), (s + w / 2, z + h / 2), (s - w / 2, z + h / 2), (s - w / 2, z - h / 2)]; framed(k, f, p, None); landscape(k, f, Polygon(p).buffer(0), 1.1, seed)
def link(k):
    x0, y0, x1, y1 = -820, -183, -620, -3; k.slab((x0 - 1, y0 - 1, x1 + 1, y1 + 1), 166, 169.9, "lit_soft"); P = [(x0, y0, 169.9), (x1, y0, 169.9), (x1, y1, 169.9), (x0, y1, 169.9)]; k.sweep(P, [(4, 0), (4, -5), (2, -6.5), (2, -9), (-3, -11), (-9, -9), (-12, -4), (-12, 0)], "white", closed=True)        # a window of light in the ceiling
    [k.box((x, y0 + 1, 162), (x + 2, y1 - 1, 166.6), "white", .3) for x in (-771, -721, -671)]; [k.box((x0 + 1, y, 162.5), (x1 - 1, y + 2, 166.5), "white", .3) for y in (-124, -64)]; [k.lamp(x, -93, 146, 1100, 620, "255 240 214") for x in (-775, -665)]
    for s, q in ((74, 21), (164, 22), (254, 23)): picture(k, LS, s, 104, 66, 56, q)
    picture(k, LW, 84, 104, 110, 62, 24); picture(k, LN, 68, 104, 84, 56, 25); [sconce(k, LS, s, 104, 0, 240) for s in (119, 209)]
    k.prop("mi_lobby_sofa_small", -720, -234, .9, 90, solid=True); k.box((-874, 42, .9), (-850, 66, 5), "marble_sea", .6, solid=True); k.box((-872, 44, 5), (-852, 64, 40), "marble", .6, solid=True); k.box((-874, 42, 40), (-850, 66, 43), "marble_sea", .6, solid=True); k.prop("marble_bust_01", -862, 54, 43, 315, 1.1)
# ---------------------------------------------------------------- the luggage room
UN, UE, UW = (-556, 1244, -1, 0), (-556, 1026, 0, 1), (-884, 1244, 0, -1); CASES = dict(a=(28, 18, 8), b=(24, 16, 7), c=(32, 20, 10), d=(20, 14, 6.5))
def shelf(k, f, a, b, z, deep=23):
    k.box_on(f, a, b, 0, deep, z - 2, z, "oak"); k.box_on(f, a, b, 0, 1, z - 7, z - 2, "oak")
    for s in (a + 10, *([(a + b) / 2] if b - a > 150 else []), b - 10): k.tube([k.on(f, s, .6, z - 14), k.on(f, s, deep - 3, z - 1.6)], .6, "iron", 6); k.tube([k.on(f, s, .6, z - 15), k.on(f, s, .6, z - 1.6)], .6, "iron", 6)
def fill(k, f, a, b, z, R, high=30):
    """suitcases side by side: most stand with the handle up, some lie on each other"""
    s = a + 2; last = ""
    while True:
        n = R.choice([c for c in "aabbcc" if c != last]); L, w, h = CASES[n]; last = n
        if s + L + 1 > b: break
        m = s + L / 2 + .5
        if R.random() < .7: k.prop("mi_lobby_case_" + n, *k.on(f, m, h + R.uniform(2, 6), z + w / 2 + .5), yaw(f) + R.uniform(-2, 2), tilt=(-90, 0))
        else: k.prop("mi_lobby_case_" + n, *k.on(f, m, 11.4, z + .3), yaw(f) + R.uniform(-2, 2)); (k.prop("mi_lobby_case_b", *k.on(f, m, 11.2, z + h + .9), yaw(f) + R.uniform(-5, 5)) if n != "b" and h + 8 < high else None)
        s += L + R.uniform(2, 7)
def luggage(k, R):
    for z in (90, 126): shelf(k, UN, 0, 328, z); fill(k, UN, 4, 324, z, R)
    k.box((-884, 1042, .9), (-861, 1172, 92), "materials/tools/toolsplayerclip.vmat", solid=True)
    for z in (8, 44, 80, 116): k.box((-883.5, 1043, z - 2), (-861, 1171, z), "oak"); fill(k, UW, 75, 199, z, R)
    [k.box((x - 1.5, y - 1.5, .9), (x + 1.5, y + 1.5, 140), "oak", .3) for x in (-882, -861) for y in (1043.5, 1170.5)]
    for n, x, y, z, a in (("b", -835, 1205, .9, 270), ("f", -840, 1200, 40.9, 270), ("c", -765, 1210, .9, 270), ("d", -605, 1200, .9, 270), ("e", -615, 1095, .9, 180)): k.prop("mi_lobby_trunk_" + n, x, y, z, a)
    k.prop("mi_lobby_case_d", -765, 1208, 31.2, 255); k.prop("mi_lobby_case_a", -603, 1198, 61.1, 262); k.prop("mi_lobby_hatbox", -617, 1085, 35, 20); k.prop("hand_truck", -576, 1042, .9, 180); [pendant(k, x, 1110, 159, 900, 460, "255 236 208") for x in (-800, -640)]
