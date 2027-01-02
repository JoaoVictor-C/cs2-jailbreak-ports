"""The Palm Court and the winter garden. Own models: models/palmcourt.py"""
import math, random
from shapely.geometry import LineString, Point, Polygon, box as rect
from shapely.ops import unary_union
import shapely.affinity as aff
from kit import *; import gray, house
from layout import E as E_, TURN
# ================================================================ PALM COURT: noon after the raid. The pianist left in the middle of a song, the sun still comes through the iron palms onto the Eye. ONE thing: the roof of iron leaves and the Eye below it
BOX = ((-620, -760, -131), (1335, 420, 720))
VIEWS = {"door": (-90, 285, 64, -14, 262, 100), "eye": (-205, -190, 64, 6, 40, 95), "garden_door": (405, -330, 64, -10, 150, 100), "link": (-520, -70, 64, -10, 8, 100), "gallery": (60, 325, 240, 20, 245, 100), "up": (0, 0, 40, -84, 90, 100), "piano": (-395, -140, 64, 4, 242, 85), "garden": (450, -300, 64, -2, -18, 95), "stairs": (*E_(900, -190), 64, 0, 40, 90), "garden_back": (*E_(1420, 20), 64, 0, 165, 95), "above": (330, -500, 470, 38, 128, 95)}
STYLES = {"WINTER GARDEN": dict(floor="checker_sea", floor_turn=TURN, wall="sealight", ceiling="white", dado=("azulejo_sea", 40), rail="white", skirt="marble_sea", sash="iron_sea", casing="white", cornice=("white", .8), step="marble", bars=(4, 4)),
    "PALM COURT": dict(floor="marble", wall="ivory", ceiling="ceiling", dado=("azulejo_sea", 30), rail="white", skirt="marble_sea", cornice=("white", 1.5), casing_w=8.4, bars=(3, 7), sash="iron_sea", step="marble")}
LIT = {"PALM COURT", "WINTER GARDEN"}
X0, Y0, X1, Y1 = -540, -540, 420, 304; OUT, TOP = 15, 290        # axis of the posts in front of the wall, height of the collar
S, N, W, E = (0, Y0, 1, 0), (0, Y1, -1, 0), (X0, 0, 0, -1), (X1, 0, 0, 1)        # the four walls as frames: s = x, -x, -y, y
ROOF = (-440, -440, 320, 200); MID = (-60, -120); EYE = 150
# the iron palms: wall, place along it, crown, what carries it. Corners: crown, place, yaw
PALMS = [(N, 270, "70_127", "post"), (N, 130, "70_70", "post"), (N, -10, "103_70", "post"), (N, -215, "95_103", "post"), (E, 80, "90_104", "corbel"), (E, -100, "90_90", "post"), (E, -280, "122_90", "corbel"), (S, -325, "100_80", "post"), (S, -165, "80_165", "post"), (S, 165, "165_120", "post"), (W, 355, "76_85", "corbel"), (W, 203, "66_76", "corbel"), (W, 70, "71_66", "corbel"), (W, -72, "53_71", "post"), (W, -177, "56_53", "corbel")]
CORNERS = [("85_100", X0 + OUT, Y0 + OUT, 45), ("120_122", X1 - OUT, Y0 + OUT, 135), ("104_95", X1 - OUT, Y1 - OUT, 225), ("127_56", X0 + OUT, Y1 - OUT, 315)]
GLOBES = {(N, 270), (N, -10), (N, -215), (E, -100), (S, -325), (S, -165), (S, 165), (W, -72)}
POTS = [(-400, -400, "urban", 20), (-430, 210, "small1", 205), (300, 230, "urban", 150), (300, -60, "areca", 0), (-250, -470, "areca2", 40), (-300, 130, "small2", 100)]
V = "models/props/de_dust/hr_dust/foliage/"; TREE = dict(urban=("models/props_foliage/urban_palm01", .86), small1=(V + "palm_tree_small_01", 1.), small2=(V + "palm_tree_small_02", .8), areca=("models/props_foliage/mall_small_palm01_cluster_medium", .9), areca2=("models/props_foliage/mall_small_palm01_cluster_medium", .78))
yaw = lambda f: math.degrees(math.atan2(f[2], -f[3]))        # where a wall looks to
def plan(k):
    for x, y, *_ in POTS: k.hide(x - 64, y - 64, x + 64, y + 64, 0, 130 if y != 130 else 129, mats=("trim", "wood")); k.hide(x - 64, y - 64, x + 64, y + 64, 129, 230, mats=("garden",), clip=False)        # pot and trunk still stop people, the leaves do not
    k.hide(-382, -332, -208, -158, 0, 40, mats=("sofa",)); k.hide(178, 148, 302, 192, 0, 40, mats=("sofa",))
    k.hide(660, -252, 724, -158, -5, -3, mats=("step",))        # the lowest step of the stairs: stairs_carpet draws it, twice would flicker at its ends
    gray.FRONTS[:] = [q for q in gray.FRONTS if q[:2] != (90, -540)]        # these false windows of the south wall lie on top of the real glass windows
def arch_(a, b, z0, z1): r = (b - a) / 2; return Polygon([(a, z0), (b, z0), *[((a + b) / 2 + r * math.cos(math.pi * i / 16), z1 - r + r * math.sin(math.pi * i / 16)) for i in range(17)]])
under = lambda p: p.buffer(-1.2, join_style=2)        # the frame lies inside the outline, the field ends below it
def frame(k, f, p, mat="white", d=.3, w=1., closed=True):
    """a moulding along the outline of a field on a wall"""
    c = list(shapely.geometry.polygon.orient(p).exterior.coords)[:-1]; k.sweep([k.on(f, s, d, z) for s, z in c], [(-x * .55 * w, y * .9 * w) for x, y in CASING_(8.4)], mat, (-f[3], f[2], 0), closed=True)
def trellis(k, f, a, b, z0, z1, back="sealight", step=15):
    """white lattice in an arch on the wall"""
    q_ = arch_(a, b, z0, z1); p = under(q_); k.plate(f, p, .1, .7, back); h = z1 - z0; L = [LineString([(a + i * step, z0), (a + i * step + h, z1)]).buffer(.8, cap_style=2) for i in range(-int(h / step) - 1, int((b - a) / step) + 2)]
    bars_(k, f, [q.intersection(p) for q in L], .7, 1.5, "white"); bars_(k, f, [aff.scale(q, -1, 1, origin=((a + b) / 2, 0)).intersection(p) for q in L], 1.4, 2.2, "white"); frame(k, f, q_)
def bars_(k, f, L, d0, d1, mat):
    """many flat bars on a wall as one mesh. They must not touch each other"""
    F = []; n = (-f[3], f[2], 0); P = lambda c, d: k.on(f, c[0], d, c[1])
    for p in (q for p in L for q in polys(p) if q.area > 4):
        c = list(shapely.geometry.polygon.orient(p.convex_hull.simplify(.02)).exterior.coords)[:-1]; F += [(n, [P(q, d1) for q in c], 0, k.uv(n, mat)), (tuple(-v for v in n), [P(q, d0) for q in c], 0, k.uv(n, mat))]
        for a, b in zip(c, c[1:] + c[:1]): l = math.dist(a, b); m = (f[2] * (b[1] - a[1]) / l, f[3] * (b[1] - a[1]) / l, -(b[0] - a[0]) / l); F.append((m, [P(a, d0), P(b, d0), P(b, d1), P(a, d1)], 0, k.uv(m, mat)))
    k.mesh(F, [mat])
def tiles_(k, f, a, b, z0, z1): p = arch_(a, b, z0, z1); k.plate(f, under(p), .1, .9, "azulejo_sea", at=(a, z1)); q = p.buffer(-4); k.plate(f, q.difference(p.buffer(-5.4)), .9, 1.3, "brass"); frame(k, f, p)
def roof(k):
    """glazing bars like the web of a leaf: round the middle of the glass, so that the sun draws them on the floor"""
    x0, y0, x1, y1 = ROOF; c = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; k.sweep([(*p, 512) for p in c], [(5, -9), (5, 5.8), (.2, 5.8), (.2, -.1), (-10, -.1), (-10, -3), (-6, -5), (-4, -8), (-1, -9)], "iron_white", closed=True); bar = lambda w, h: [(-w, 0), (w, 0), (w, h), (-w, h)]
    out = rect(x0 + 4, y0 + 4, x1 - 4, y1 - 4).exterior
    for i in range(24):
        a = 2 * math.pi * (i + .5) / 24; u = (math.cos(a), math.sin(a)); q = LineString([MID, (MID[0] + u[0] * 900, MID[1] + u[1] * 900)]).intersection(out); k.sweep([(MID[0] + u[0] * 57, MID[1] + u[1] * 57, 504), (q.x, q.y, 504)], bar(1.5, 12.5), "iron_white")
    for s, w, z in ((.78, 1.1, 506), (.56, 1.1, 506), (.35, 1.1, 506)):
        g = lambda v, n: math.copysign(abs(v) ** n, v); k.sweep([(MID[0] + 380 * s * g(math.cos(t), .72 + .28 * (1 - s)), MID[1] + 320 * s * g(math.sin(t), .72 + .28 * (1 - s)), z) for t in [2 * math.pi * i / 72 for i in range(72)]], bar(w, 10), "iron_white", closed=True)
    k.sweep([(MID[0] + 58 * math.cos(t), MID[1] + 58 * math.sin(t), 501) for t in [2 * math.pi * i / 48 for i in range(48)]], bar(3, 15.5), "iron_white", closed=True); k.lathe(*MID, 500, [(0, -7), (3, -4), (7, 0), (9, 3), (9, 15)], "brass", 20)
    for i in range(8): a = math.radians(45 * i); k.sweep([(MID[0] + math.cos(a) * 8, MID[1] + math.sin(a) * 8, 504), (MID[0] + math.cos(a) * 56, MID[1] + math.sin(a) * 56, 504)], bar(1., 10), "iron_white")
def eye(k):
    """round glass in the floor, an iris of brass below it, rays of sea and black marble around it"""
    ring = lambda a, b, n=16: Point(0, 0).buffer(b, n).difference(Point(0, 0).buffer(a, n)); field = rect(X0 + 58, Y0 + 58, X1 - 58, Y1 - 58)
    k.floor(ring(EYE + .2, 159), 0, "brass", up=1.6); k.floor(ring(159, 172), 0, "marble_black", up=1.4); k.floor(ring(172, 174.5), 0, "brass", up=1.6)
    for i in range(32):
        a = 2 * math.pi * i / 32; u = (math.cos(a), math.sin(a)); v = (-u[1], u[0]); far = LineString([(0, 0), (u[0] * 900, u[1] * 900)]).intersection(field.exterior); L = math.hypot(far.x, far.y) - 9; kind = 0 if i % 4 == 0 else 1 if i % 2 == 0 else 2; r0 = 177; r1 = min(L, (430, 330, 232)[kind]); w = (17, 14, 3.4)[kind]; m = r0 + (r1 - r0) * .3; P = lambda r, s: (u[0] * r + v[0] * s, u[1] * r + v[1] * s)
        k.floor(Polygon([P(r0, -w * .35), P(m, -w), P(r1, 0), P(m, w), P(r0, w * .35)]), 0, ("marble_sea", "marble_black", "brass")[kind], turn=math.degrees(a), up=1.4)
    b = lambda d: rect(X0 + d, Y0 + d, X1 - d, Y1 - d)
    for d0, d1, m, u in ((26, 29, "brass", 1.6), (29, 53, "marble_sea", 1.4), (53, 56, "brass", 1.6)): k.floor(b(d0).difference(b(d1)), 0, m, up=u)
    k.slab(Point(0, 0).buffer(149.8, 8).difference(Point(0, 0).buffer(147, 8)), -129, -9, "mosaic_sea"); k.slab(Point(0, 0).buffer(147.2, 8).difference(Point(0, 0).buffer(145, 8)), -27, -21, "lit_soft"); [k.slab(Point(0, 0).buffer(147.4, 8).difference(Point(0, 0).buffer(143.6, 8)), z, z + 2.5, "brass") for z in (-30, -20.5, -128)]
    for i in range(12): a = math.radians(30 * i); k.tube([((46 + 102 * t) * math.cos(a + .7 * t), (46 + 102 * t) * math.sin(a + .7 * t), -15) for t in [j / 10 for j in range(11)]], 1.5, "brass", 8)
    for r, q in ((46, 2.2), (98, 1.2)): k.tube([(r * math.cos(t), r * math.sin(t), -15) for t in [2 * math.pi * i / 48 for i in range(48)]], q, "brass", 8, closed=True)
    for a in (90, 210, 330): k.lamp(138 * math.cos(math.radians(a)), 138 * math.sin(math.radians(a)), -24, 700, 420, "255 214 160")
def court(k):
    for f, s, c, what in PALMS:
        x, y, _ = k.on(f, s, OUT, 0); k.prop("mi_palmcourt_" + what, x, y, 0, yaw(f)); k.prop("mi_palmcourt_crown_" + c, x, y, TOP, yaw(f), solid=False, probed=False)
        if (f, s) in GLOBES: k.prop("mi_palmcourt_globe", x, y, 128, yaw(f)); k.lamp(*k.on(f, s, OUT + 14, 142), 520, 420, "255 226 186")
    for c, x, y, a in CORNERS: k.prop("mi_palmcourt_post", x, y, 0, a); k.prop("mi_palmcourt_corner_" + c, x, y, TOP, a, probed=False)
    # ---- north: the gallery of the lobby opens into the court, below it two arches of lattice
    k.sweep([(260, Y1, 176), (260, Y1, 400), (-400, Y1, 400), (-400, Y1, 176)], [(x, y) for x, y in CASING_(10)], "white", (0, -1, 0)); k.sweep([(-414, Y1 + .3, 176), (274, Y1 + .3, 176)], [(0, -13), (-1.5, -12), (-3, -8), (-6, -6), (-8.5, -5), (-8.5, -.1), (0, -.1)], "white")
    for m in (-200, -60): trellis(k, N, -m - 50, -m + 50, 33.5, 150); planter(k, m, Y1 - 11, 270)
    tiles_(k, N, -388, -292, 33.5, 270)
    # ---- west: behind the piano painted tiles, over the way to the rooms two quiet fields
    tiles_(k, W, 243, 357, 33.5, 184)
    for a, b, c, d in ((-56, 54, 172, 276), (86, 188, 172, 276), (-214, -88, 138, 228), (382, 486, 46, 184)): frame(k, W, rect(a, c, b, d))
    trellis(k, E, -76, 54, 33.5, 184)
    frame(k, E, rect(-537.4, 35.4, -503.4, 224.6)); frame(k, W, rect(-303.9, 211.4, -225.4, 314.6))        # narrow windows in the corners: too close to the wall for the frames of the house
    for f, a, b in ((S, -506, -478), (S, 350, 384)): frame(k, f, rect(a, 46, b, 276))
    k.prop("mi_palmcourt_clock", *k.on(S, 0, .2, 300), 90)
    # ---- palms, seats, the piano
    R = random.Random(4)
    for x, y, t, a in POTS:
        m, q = TREE[t]; k.prop("mi_palmcourt_pot", x, y, 0, R.randrange(360), solid=False); k.prop(m, x, y, 23.4, a, q, solid=False)
        for i in range(0 if "areca" in t else 3): b = math.radians(a + 120 * i); k.prop("models/props/de_inferno/hr_i/flower_set_a/flower_set_a_leaf", x + 18.5 * math.cos(b), y + 18.5 * math.sin(b), 22.6, R.randrange(360), .42, solid=False)
    k.prop("mi_palmcourt_sofa", -270, -310, 0, 90, solid=False); k.prop("mi_palmcourt_sofa", -360, -215, 0, 0, .915, solid=False); k.prop("mi_palmcourt_sofa", 240, 170, 0, 270, solid=False)
    k.prop("mi_palmcourt_table", -353, -293, 0, 10); k.prop("antique_ceramic_vase_01", -357, -297, 30, 30); k.prop("brass_vase_04", -346, -288, 30, 0)
    px, py = X0 + 4 + 37, -300; k.prop("mi_palmcourt_piano", px, py, 0, 0); k.prop("mi_palmcourt_stool", px + 50, py + 3, 0, 12)
    k.prop("mi_palmcourt_peacock", X1 - 24, -11, 0, 176); k.prop("mi_palmcourt_peacock", 352, -506, 0, 118); k.prop("vintage_suitcase", 284, Y0 + 10, 0, 90)        # somebody is ready to leave
def planter(k, x, y, a):
    """iron trough with ferns against a wall, 72 long, its back at the wall"""
    k.prop("mi_palmcourt_trough", x, y, 0, a); u = (-math.sin(math.radians(a)), math.cos(math.radians(a))); R = random.Random(int(x + y))
    for i, (n, q) in enumerate((("taro/taro_leaf_plant_2", .5), ("generic/generic_leaf_plant_1", .28), ("taro/taro_leaf_plant_2", .42))): s = (i - 1) * 23; k.prop("models/cs_italy/foliage/" + n, x + u[0] * s, y + u[1] * s, 20.6, R.randrange(360), q * R.uniform(.9, 1.1), solid=False)
# ================================================================ WINTER GARDEN: two guests were playing chess until three in the night, nobody has turned off the fountain. ONE thing: the stairs on painted tiles with the lion that still spits water
FINE = ["WALK THROUGH: people run through iron_sea (213 x 395 x 90)",        # the roof ribs: their lowest point is 168 above this floor (the check measures from the floor 176 of the bedrooms)
    "WALK THROUGH: people run through white (85 x 47 x 132)",        # a frame flat on the wall, 2 thick
    'LETTERS: "LIFT"',        # belongs to the lobby
    "FLICKERS: white and marble, 273"]        # measured: the white side of the stairs lies 2.4 in front of the steps, the check rounds slanted directions
U_, V_ = (math.cos(math.radians(TURN)), math.sin(math.radians(TURN))), (-math.sin(math.radians(TURN)), math.cos(math.radians(TURN)))        # along the wing and across it
SG, NG, FL = (*E_(0, -252), *U_), (*E_(0, 192), -U_[0], -U_[1]), (*E_(0, 98), -U_[0], -U_[1])        # south wall (s = u), north wall and side of the stairs (s = -u)
WG, EG = (436, 0, 0, -1), (1314, 0, 0, 1)
RIBS = ((640, 192), (815, 90), (1030, 90), (1240, 192), (1400, None)); CEIL = 272
across = lambda u: (*E_(u, 0), *V_)        # an upright plane across the wing: s = v
def rib(k, u, v1):
    """iron rib under the ceiling with open work brackets"""
    v0 = -252.6; e = v1 + .6 if v1 else (1314 - u * U_[0]) / V_[0]; shape = [rect(v0, 260, e, CEIL - .1)]
    for s, a in ((1, v0), (-1, e)) if v1 == 192 else ((1, v0),):
        L = 88; c = Polygon([(a, 262), (a, 182), *[(a + s * L * (1 - math.cos(math.pi / 2 * i / 14)), 182 + 79 * math.sin(math.pi / 2 * i / 14)) for i in range(1, 15)], (a + s * L, 262)]); shape += [c.difference(c.buffer(-3.6)), *[Point(a + s * x, z).buffer(q + 3).difference(Point(a + s * x, z).buffer(q)) for x, z, q in ((18.5, 242.5, 11.6), (43, 251.5, 4.6))]]; k.plate(across(u), rect(min(a, a + s * 4), 168, max(a, a + s * 4), 184), -5, 5, "iron_sea")
        k.plate(across(u), rect(min(a, a + s * 6), 184, max(a, a + s * 6), 187), -6, 6, "iron_sea")
    k.plate(across(u), unary_union(shape), -2.2, 2.2, "iron_sea"); k.plate(across(u), rect(v0, 257.5, e, 260), -5, 5, "iron_sea")
def quad_(u0, v0, u1, v1): return Polygon([E_(u0, v0), E_(u1, v0), E_(u1, v1), E_(u0, v1)])
def garden(k):
    for u, v1 in RIBS: rib(k, u, v1)
    k.slab(quad_(786, 88, 1206, 97), 257, 271.9, "iron_sea")        # the beam at the open side of the stairs
    for (a, _), (b, _) in zip(RIBS, RIBS[1:]):        # the sky of milk glass between the ribs
        a, b, v0, v1 = a + 5.4, b - 5.4, -150, 30; n = round((b - a) / 42); k.slab(quad_(a, v0, b, v1).difference(quad_(a + 5, v0 + 5, b - 5, v1 - 5)), 264, 271.9, "iron_sea"); k.slab(quad_(a + 4, v0 + 4, b - 4, v1 - 4), 269.4, 271.6, "lit_soft")
        for i in range(1, n): u = a + (b - a) * i / n; k.slab(quad_(u - 1, v0 + 4.5, u + 1, v1 - 4.5), 266, 269.6, "iron_sea")
        for i in (1, 2, 3): v = v0 + (v1 - v0) * i / 4; k.slab(quad_(a + 4.5, v - 1, b - 4.5, v + 1), 266.5, 269.7, "iron_sea")
        k.lamp(*E_((a + b) / 2, -60), 244, 1500, 620, "255 236 206")
    # ---- the stairs are open below, like in the gray map: on the wall behind them painted tiles and the fountain
    line = lambda u: (u - 700) / 14 * 8; hi = 1203.3; k.plate(FL, Polygon([(-hi, line(hi) - 21), (-hi, line(hi) - 1), (-702, 1.2), (-702, .2), (-700 - 21 * 1.75, .2)]), .4, 2.4, "white"); k.plate(FL, Polygon([(-hi, line(hi) - 19), (-hi, line(hi) - 16.3), (-729, .2), (-734, .2)]), -93.6, -.6, "white")
    k.stairs_carpet(E_(700, 98), U_, 92, 0, 288, "carpet_sea", inset=16); tiles = Polygon([(-1436, 40), (-1436, 262), (-hi, 262), (-hi, line(hi) - 20), (-774, 40)]); k.plate(NG, tiles, .2, 1.4, "azulejo_sea")
    k.rail([(*E_(706 + 112 * i, 101.5), 8.4 + 64 * i) for i in range(5)], "iron_sea", 34, "iron", 7, cap="walnut")
    a = arch_(-1162, -1058, 44, 190); k.plate(NG, under(a), 1, 2.2, "marble_sea"); frame(k, NG, a, d=2); x, y, _ = k.on(NG, -1110, 2, 0); k.prop("mi_palmcourt_basin", x, y, 0, TURN - 90); k.plate(NG, Point(-1110, 92).buffer(15, 10), 2.2, 4, "marble"); k.prop("lion_head", *k.on(NG, -1110, 6.5, 83), TURN - 90, 1.2)
    for s in (-1184, -1036): k.prop("h_sconce", *k.on(NG, s, .6, 128), TURN - 90); k.lamp(*k.on(NG, s, 20, 134), 420, 320, "255 226 186")
    for u, v, q in ((792, 160, .8), (812, 128, .6), (838, 168, 1.)): k.prop("models/cs_italy/foliage/generic/generic_leaf_plant_1", *E_(u, v), 0, u, .5 * q, solid=False)
    # ---- plants in rows, lattice, tables for the board games
    def tr(f, s): k_ = k.on(f, s, 11, 0); planter(k, k_[0], k_[1], yaw(f))
    for u in (694, 812, 1102, 1178): tr(SG, u)
    for c in (1292, 1408): trellis(k, SG, c - 48, c + 48, 43.5, 176); tr(SG, c)
    trellis(k, WG, 32, 126, 43.5, 176); tr(WG, 79); trellis(k, NG, -590, -494, 43.5, 176)
    for u, v, n, seed in ((1290, 140, 3, 1), (540, 128, 3, 2), (1482, -205, 2, 3)): games(k, u, v, n, seed)
    k.prop("h_sconce", *k.on(NG, -960, .2, 222), TURN - 90); k.lamp(*k.on(NG, -960, 20, 228), 450, 420, "255 226 186")
    for u, v in ((815, 46), (1030, -170), (1240, 52)): k.prop("models/props/de_inferno/hr_i/hanging_flowers/hanging_flowers_a", *E_(u, v), 257.6 - 53, u, solid=False)
def games(k, u, v, n, seed):
    """a table with a board game and its chairs, all turned to the table"""
    R = random.Random(seed); x, y = E_(u, v); a0 = TURN + (0, 90, 35)[seed % 3]; k.prop("mi_palmcourt_table", x, y, 0, R.randrange(120))
    for i in range(n): a = a0 + 360 / max(n, 2) * i + R.uniform(-8, 8) if n == 2 else a0 + 120 * i + R.uniform(-8, 8); q = R.uniform(26, 31); k.prop("mi_palmcourt_chair", x + q * math.cos(math.radians(a)), y + q * math.sin(math.radians(a)), 0, a + 180 + R.uniform(-9, 9))
    k.prop("chess_set" if seed < 3 else "brass_goblets", x, y, 30, a0 + 4)
def build(k): roof(k); eye(k); court(k); garden(k)
