"""The lake side: terrace, lake walk, sports lawn, water, jetty, Sugarloaf and the cable car.
Story: the last guests wanted to see the Sugarloaf once more: a game of chess and a bottle stand on the terrace, the swan boats wait at the jetty, the cabin still runs.
To remember: the granite dome with its split behind a lake full of white swans. Ivory stone, sea green, clay; accent coral."""
import math, random
import numpy as np, shapely
from shapely.geometry import LineString, Point, Polygon, box as rect
from shapely.ops import unary_union
import kit as K, house
from kit import CASING_, NODRAW, CLIP, unit, cross
T = lambda src, color, units, **k: dict(src=src, color=color, units=units, px=1024, rough=(1, 0), **k)
MATERIALS = dict(lake_leaf=T("leafy_grass", "#56782f", 60, keep=.1, contrast=1.3), lake_pad=T("leafy_grass", "#4f8a4a", 50, keep=.05, contrast=.6), lake_lilac=T("leafy_grass", "#a585c9", 60, contrast=.9), lake_granite=dict(T("worn_rock_natural_01", "#857e75", 900, contrast=1.7), px=2048))
BOX = ((-5900, -7000, -800), (5600, 320, 5000)); W_, LAWN, TER = -288, -224, -64        # water, lawn and lake walk, terrace
VIEWS = {"terrace": (0, -690, 0, -6, -100), "lawn": (-2900, -2950, -160, -4, 42), "walk": (-300, -1400, -160, 2, -62), "jetty": (680, -2450, -160, 0, 122), "station": (-420, -900, 0, 4, 222), "rock": (-200, -4180, 364, 12, 88), "air": (-3900, -5600, 1500, 22, 52), "pavilion": (-2100, -1350, -160, 0, 105),
    "mouths": (1900, -2350, -235, -3, 62), "club": (-2480, -1000, -160, 2, 40), "corner": (-1230, -1230, -160, -4, 48), "split": (-200, -4800, 364, -6, -62), "shore": (-250, -2330, -220, 6, 150)}
STYLES = {"TERRACE": dict(floor=None), "LOW": dict(floor=None)}; TAKES = {"water"}
RAIL_SOLID = True        # the balustrades stop people like a real one (36 high, one can jump over). False: only to look at
CARA, CARB = (-700, -1146, -64), (-200, -4008, 300); CABLE = 152        # height of the cable over the floor of the cabin
STAIRS = ((-450, -150, -1060, -1340, TER, LAWN), (-3350, -3050, -700, -1092, 0, LAWN), (300, 600, -2000, -2210, LAWN, -340))        # x0, x1, top y, foot y, z
def cable(y): t = (y - CARA[1]) / (CARB[1] - CARA[1]); return (CARA[0] + 500 * t, y, CARA[2] + 364 * t + CABLE)
FINE = ["water stands in an opening",        # the lake reaches into the three ways of the boat cave, people swim and wade here
    "run through lake_bed",        # flowers, 16 high: a step is 18
    "run through lake_vase",        # 41 up on a post that is solid itself, only the leaves stand over
    "run through lit_soft (17 x 17 x 17)",        # lamps under the snake house, 147 above the lawn (the check takes the floor of another room, -96)
    "run through lake_stone",        # only those at the shore: solid they would be a step from the lake up to the lawn. All others are solid
    '"OLD BATHS"', '"HOTEL  MIRAGEM"', '"CABINS"']        # words of the hotel, not of this area
# ---------------------------------------------------------------- tools
def batch(k, make):
    """many parts as few meshes: everything that make() builds and that has the same kind"""
    L = []; k.mesh = lambda F, M, solid=False, smooth=None, weld=.01: L.append((F, [k.mat(m) for m in M], solid, smooth)); G = {}
    try: make()
    finally: del k.mesh
    def put(Q, solid, smooth):
        M = list(dict.fromkeys(m for _, mm in Q for m in mm))
        try: k.mesh([(n, p, M.index(mm[i]), *t) for F, mm in Q for n, p, i, *t in F], M, solid, smooth)
        except ValueError as e: (put(Q[:len(Q) // 2], solid, smooth), put(Q[len(Q) // 2:], solid, smooth)) if len(Q) > 1 else print("batch:", e, Q[0][1], [round(v) for v in Q[0][0][0][1][0]])
    for F, M, solid, smooth in L: G.setdefault((solid, smooth), []).append((F, M))
    for (solid, smooth), Q in G.items():
        for i in (range(0, len(Q), 400) if not solid else range(len(Q))): put(Q[i:i + 400] if not solid else [Q[i]], solid, smooth)
def offs(P, d):
    """the same way, d to the left"""
    N = [(-(b[1] - a[1]) / math.dist(a, b), (b[0] - a[0]) / math.dist(a, b)) for a, b in zip(P, P[1:])]; out = []
    for i, p in enumerate(P): a, b = N[max(0, i - 1)], N[min(i, len(N) - 1)]; q = 1 + a[0] * b[0] + a[1] * b[1]; out.append((p[0] + (a[0] + b[0]) / q * d, p[1] + (a[1] + b[1]) / q * d))
    return out
def balustrade(k, P, h=38, bay=118, ends=(True, True), vases=0, mat="white"):
    """stone railing along P = [(x, y, z)] on the floor. vases = every n-th post carries flowers"""
    posts = []
    def make():
        for n, (a, b) in enumerate(zip(P, P[1:])):
            l = math.dist(a[:2], b[:2]); m = max(1, round(l / bay)); at = lambda t: tuple(x + (y - x) * t for x, y in zip(a, b)); u = ((b[0] - a[0]) / l, (b[1] - a[1]) / l); yaw = math.degrees(math.atan2(u[1], u[0])); s = (b[2] - a[2]) / l
            posts.extend((at(i / m), yaw) for i in range(0 if n == 0 else 1, m + 1))
            for i in range(m):
                e = 6.6 / l; p, q = at(i / m + e), at((i + 1) / m - e); up = lambda w, z: (w[0], w[1], w[2] + z); k.sweep([up(p, -1 - 8 * abs(s)), up(q, -1 - 8 * abs(s))], [(-5.5, 0), (5.5, 0), (5.5, 5 + 8 * abs(s)), (4.4, 6 + 8 * abs(s)), (-4.4, 6 + 8 * abs(s)), (-5.5, 5 + 8 * abs(s))], mat); k.sweep([up(p, h - 5), up(q, h - 5)], [(-4.6, 0), (4.6, 0), (6, 1.4), (6, 3.8), (5, 5), (-5, 5), (-6, 3.8), (-6, 1.4)], mat); c = max(1, round((l / m - 14) / 14)); d = 5 + 4 * abs(s)
                for j in range(c): w = at((i + (7 + (l / m - 14) * (j + .5) / c) / (l / m)) / m); k.lathe(*up(w, 0), [(3, d - 1), (3, 7.5 + (d - 5)), (1.7, 10 + (d - 5)), (3.5, 15), (2.9, 19), (1.6, 25), (2.9, 29), (2.9, h - 5 + 3 * abs(s) + .4)], mat, 8)
            if RAIL_SOLID: k.sweep([at(-7 / l), at(1 + 7 / l)], [(-7, 0), (7, 0), (7, h - 2), (-7, h - 2)], CLIP, solid=True)
        for (p, yaw) in posts: x, y, z = p; k.box((x - 7, y - 7, z - 3), (x + 7, y + 7, z + h + .5), mat, .8, yaw); k.box((x - 8.4, y - 8.4, z + h + .5), (x + 8.4, y + 8.4, z + h + 3.5), mat, 1, yaw); k.box((x - 8, y - 8, z - 2), (x + 8, y + 8, z + 6), mat, .8, yaw)
    batch(k, make)
    for i, (p, yaw) in enumerate(posts):
        if vases and i % vases == 0: k.prop("mi_vase", p[0], p[1], p[2] + h + 3.5, yaw + 40 * i % 90, .96 + .04 * (i % 3), solid=False, probed=True)
    return posts
def masonry(k, a, b, z0, z1, bays, arch=(.66, .72), face="ashlar", cap=True, holes=(), fill="rubble", ivy=(), at=None):
    """a retaining wall from a to b, the open air on the LEFT: plinth, pilasters, blind arches, cornice. holes = bays that are really open"""
    l = math.dist(a, b); f = (*a, (b[0] - a[0]) / l, (b[1] - a[1]) / l); h = z1 - z0; at = at or [l * i / bays for i in range(bays + 1)]; n = (-f[3], f[2], 0); open_ = [rect(*q) for q in holes]; cut = unary_union([p.buffer(.5, join_style=2) for p in open_]) if open_ else Polygon()
    def make():
        k.plate(f, rect(0, z0, l, z1).difference(cut), 0, 1.2, face, at=(0, z1), wall=True); k.plate(f, rect(0, z0 + .5, l, z0 + 16).difference(cut), 1.1, 7, "blocks", at=(0, z1))
        for s in at:
            s = min(max(s, 14.2), l - 14.2); k.box_on(f, s - 12, s + 12, 1, 9.5, z0 + 2, z1 - 13.5, "facade"); k.box_on(f, s - 14, s + 14, 1, 11.9, z0 - .5, z0 + 22, "blocks"); k.box_on(f, s - 14, s + 14, 1, 11.5, z1 - 22, z1 - 12.5, "white")
        for s0, s1 in zip(at, at[1:]):
            w = s1 - s0; r = (w * arch[0] - 20) / 2; m = (s0 + s1) / 2; top = z0 + 16 + (h - 34) * arch[1] / .72; real = next((q for q in holes if q[0] < m < q[2]), None)
            if real: r, m, top = (real[2] - real[0]) / 2, (real[0] + real[2]) / 2, real[3]
            r_ = min(r, h * .42); sp = top - r_; c = [(m + r * math.cos(math.radians(t)), sp + r_ * math.sin(math.radians(t))) for t in range(0, 181, 12)]; foot = z0 + (0 if real else 15.5)
            if real: k.arch(f, m - r, m + r, sp, top, "blocks", -14, 1.3)
            else: k.plate(f, Polygon([(m + r, foot), *c, (m - r, foot)]).buffer(3, join_style=2).intersection(rect(0, foot, l, z1)), 1.1, 1.9, fill)
            k.sweep([k.on(f, s, 1, z) for s, z in [(m + r, foot), *c, (m - r, foot)]], [(x, y * 1.6) for x, y in CASING_(11)], "white", n); k.box_on(f, m - 7, m + 7, 1, 8.5, top + .4 if real else top - 2.6, top + 15.4, "white")
        if cap: k.sweep([(*k.on(f, s, 1, 0)[:2], z1 - 1) for s in (0, l)], [(0, -13), (8.6, -12), (9.3, -8), (11, -6), (12.2, -1.5), (12.2, 2), (0, 2)], "white")
    batch(k, make)
    for s, z, q in ivy: x, y, _ = k.on(f, s, 1.5, 0); k.prop(f"models/de_anubis/foliage/ivy02{q}_flowers01.vmdl", x, y, z, math.degrees(math.atan2(n[1], n[0])), 1.1, solid=False)
    return f
def hip(k, x0, y0, x1, y1, z, h, over=12, mat="roof_clay", under="white", ridge=None):
    """a hipped roof over a rectangle, its eaves at z"""
    X0, Y0, X1, Y1 = x0 - over, y0 - over, x1 + over, y1 + over; d = min(X1 - X0, Y1 - Y0) / 2; lx = X1 - X0 >= Y1 - Y0; mx, my = (X0 + X1) / 2, (Y0 + Y1) / 2; A, B = ((X0 + d, my, z + h), (X1 - d, my, z + h)) if lx else ((mx, Y0 + d, z + h), (mx, Y1 - d, z + h)); C = [(X0, Y0, z), (X1, Y0, z), (X1, Y1, z), (X0, Y1, z)]; one = math.dist(A, B) < 1; tops = [(A, B), (B,), (B, A), (A,)] if lx else [(A,), (A, B), (B,), (B, A)]; F = [((0, 0, -1), C, 1, k.uv((0, 0, -1), under))]
    for i in range(4):
        a, b = C[i], C[(i + 1) % 4]; t = tops[i]; w = [a, b, *([A] if one else t[::-1])]; n = unit(cross(tuple(q - p for p, q in zip(w[0], w[1])), tuple(q - p for p, q in zip(w[0], w[2])))); n = tuple(-v for v in n) if n[2] < 0 else n; F.append((n, w, 0, k.uv(n, mat, a)))
    k.mesh(F, [mat, under]); k.slab(rect(X0 - 3, Y0 - 3, X1 + 3, Y1 + 3).difference(rect(X0 + 8, Y0 + 8, X1 - 8, Y1 - 8)), z - 7, z + 2.2, "white"); [k.tube([(c[0], c[1], z + 2), (p[0], p[1], p[2] + .5)], 3.4, mat, 7) for c, p in zip(C, [A, B, B, A] if lx else [A, A, B, B])]
    if not one: k.tube([A, B], 3.8, mat, 7)
    return A, B
def temple(k, x, y, z, r=110, h=150, foot=60):
    """eight columns under a sea green dome"""
    def make():
        k.lathe(x, y, z - foot, [(r + 26, 0), (r + 26, foot - 1), (r + 24, foot + 1)], "marble", 32); k.lathe(x, y, z + .8, [(r - 22, 0), (r - 22, .8)], "marble_sea", 32); k.lathe(x, y, z + 1.4, [(r - 30, 0), (r - 30, .8)], "marble", 32)
        C = [(x + r * math.cos(t), y + r * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 33)[:-1]]; k.sweep([(*c, z + h - .4) for c in C], [(-10, 0), (-10, 20), (-15, 22), (-17, 28), (12, 28), (12, 0)], "white", closed=True)
        D = [(r + 9, h + 27)] + [((r + 5) * math.cos(t), h + 30 + (r * .78) * math.sin(t)) for t in np.linspace(0, 1.36, 9)]; k.lathe(x, y, z, D, "roof_sea", 32); e = D[-1]; k.lathe(x, y, z + e[1] - 1, [(e[0] + 2, 0), (e[0] + 2, 5), (e[0] * .7, 9), (e[0] * .7, 22), (e[0] + 1, 24), (e[0] * .8, 32), (3, 42), (4, 47), (1, 66), (0, 72)], "gilded", 16)
        for i in range(8): a = math.radians(45 * i + 22.5); k.tube([(x + (q + 1) * math.cos(a), y + (q + 1) * math.sin(a), z + w) for q, w in D[1:]], 1.7, "white", 6)
    batch(k, make); [batch(k, lambda: k.column(x + r * math.cos(a), y + r * math.sin(a), z + .8, z + h, 7, "white", n=12)) for a in [math.radians(45 * i + 22.5) for i in range(8)]]
def lampp(k, x, y, z, light=True): k.prop("mi_lamp", x, y, z, 0 if light else 90); light and k.lamp(x, y, z + 158, 500, 420, "255 226 186")
def trees(k, L, z):
    for n, (x, y, s) in enumerate(L): k.prop(("mi_tree_a", "mi_tree_b", "mi_jacaranda")[n % 3] if s > 0 else "models/de_anubis/foliage/palm_tree_0%d.vmdl" % (n % 3 + 1), x, y, z, 77 * n % 360, abs(s), tint=("255 255 255", "225 235 205", "255 255 255")[n % 3], solid=None if s > 0 else False)
def ground(k, shape, z, top=-345):
    """open ground without steps and blocks that stand on it. Not house.places: there the stairs deep under the ground cut holes as well"""
    g = k.gray; return shape.difference(unary_union([p.buffer(.4) for p, a, b, m in g.SOLID if top < b and b <= 1 and m == "step" and a > -420 or a <= z + 1 and b > z + 1 and b < 400 and a > -760]))
# ---------------------------------------------------------------- the terrace
EDGE = [(1314, -1250), (800, -1250), (560, -1060), (-880, -1060), (-1000, -900), (-1000, -700)]        # outside is on the left
def terrace(k):
    """one game is still going on: white wins in two moves, nobody came back to do it"""
    z = TER; P = ground(k, k.gray.TERR, z); edge = LineString(EDGE); rim = P.intersection(edge.buffer(30, cap_style=2, join_style=2)); in1 = P.difference(rim); line = in1.intersection(edge.buffer(40, cap_style=2, join_style=2)); field = in1.difference(line); cx, cy, c = 330, -812, 44; B = rect(cx - 4 * c, cy - 4 * c, cx + 4 * c, cy + 4 * c); R = (-20, -860); rose = Point(*R).buffer(128, 24); big = B.buffer(22, join_style=2)
    k.floor(rim, z, "marble"); k.floor(line, z, "marble_sea"); [k.floor(q, z, "terrace") for q in house.tiles(field.difference(big).difference(rose), 700)]; k.floor(big.difference(B.buffer(8, join_style=2)), z, "marble"); k.floor(B.buffer(8, join_style=2).difference(B), z, "marble_sea")
    cells = [rect(cx + (i - 4) * c, cy + (j - 4) * c, cx + (i - 3) * c, cy + (j - 3) * c) for i in range(8) for j in range(8)]; batch(k, lambda: [k.floor(q.buffer(-.15, join_style=2), z, "marble_sea" if (n // 8 + n) % 2 == 0 else "marble", up=.9) for n, q in enumerate(cells)])
    # wind rose: the long arm shows the way to the stairs and the lake
    k.floor(rose.difference(rose.buffer(-9)), z, "marble_sea"); star = lambda r, q, a0: [Polygon([R, (R[0] + q * math.cos(t - s * math.pi / 4), R[1] + q * math.sin(t - s * math.pi / 4)), (R[0] + r * math.cos(t), R[1] + r * math.sin(t))]) for i in range(4) for t in [a0 + i * math.pi / 2] for s in (1, -1)]; S1, S2 = star(112, 26, 0), star(80, 30, math.pi / 4); s1 = unary_union(S1).buffer(.05); k.floor(rose.buffer(-9).difference(unary_union([s1, *S2]).buffer(.1)), z, "marble")
    for n, q in enumerate(S1): k.floor(q.buffer(-.1), z, ("marble_sea", "terracotta")[n % 2], up=1.1)
    for n, q in enumerate(S2): k.floor(q.difference(s1).buffer(-.1), z, ("marble_black", "marble_wall")[n % 2], up=1.1)
    at = lambda i, j: (cx + (i - 3.5) * c, cy + (j - 3.5) * c, z + 1)
    for s, L in (("w", "king 6 0 pawn 5 1 pawn 6 1 pawn 7 2 rook 4 0 queen 6 4 knight 4 4 pawn 2 2"), ("b", "king 7 7 pawn 6 6 pawn 7 5 rook 3 7 bishop 1 6 pawn 0 5 pawn 2 4")):
        w = L.split(); [k.prop("mi_chess_" + w[i], *at(int(w[i + 1]), int(w[i + 2])), 90 if s == "w" else 270, .92, tint="255 250 236" if s == "w" else "62 120 110") for i in range(0, len(w), 3)]
    [k.prop("mi_chess_" + n, cx - 4 * c - 42, cy + 130 - 36 * i, z + 1, 20 * i, .92, tint=t) for i, (n, t) in enumerate((("rook", "255 250 236"), ("knight", "62 120 110"), ("pawn", "62 120 110"), ("pawn", "255 250 236")))]
    for n, x, y, a in (("a", -900, -770, 0), ("a", -660, -700, 70), ("b", -500, -880, 200), ("a", 900, -1130, 30), ("b", 1000, -960, 300), ("a", 1170, -1125, 110)): k.prop("mi_set_" + n, x, y, z + 1, a)
    # railing. Gaps: the stairs and the cabin
    I = offs(EDGE, -9); I[0] = (1305, I[0][1]); I[-1] = (I[-1][0], -707); E3 = lambda L: [(*p, z + .9) for p in L]; y = I[2][1]; balustrade(k, E3([*I[:3], (-143, y)]), vases=3); balustrade(k, E3([(-457, y), (-592, y)]), vases=1); balustrade(k, E3([(-808, y), *I[3:]]), vases=2)
    for s in (-1, 1):        # cheeks beside the steps from the Palm Court
        k.box((s * 141, -668, z), (s * 155, -555, 3), "marble", 1, solid=True); k.box((s * 139.5, -676, z), (s * 156.5, -658, 8), "white", 1, solid=True); k.prop("mi_vase", s * 148, -667, 8, 30 * s, 1, solid=False, probed=True)
    for x in (-470, 470): k.prop("models/de_anubis/foliage/palm_tree_small_01.vmdl", x * .87, -598, z + 24, x, 1.15, solid=False) if x < 0 else None; planter(k, x * .87, -598, z) if x < 0 else None
    # the walls below it, seen from the lawn and the lake
    low = LAWN; masonry(k, EDGE[1], EDGE[0][:0] + EDGE[2], low - 70, z, 2, cap=True); masonry(k, EDGE[0], EDGE[1], W_ - 6, z, 3, ivy=((90, z - 20, "a"), (420, z - 24, "b"))); masonry(k, EDGE[2], (-143, -1060), low, z, 5, ivy=((130, z - 22, "a"), (560, z - 20, "c"))); masonry(k, (-457, -1060), EDGE[3], low, z, 3, ivy=((215, z - 20, "a"),)); k.plate(masonry(k, EDGE[3], EDGE[4], low, z, 1), rect(0, low, math.dist(EDGE[3], EDGE[4]), z), 0, 12, CLIP, solid=True); masonry(k, EDGE[4], EDGE[5], low, z, 1)
def planter(k, x, y, z, r=24): batch(k, lambda: (k.lathe(x, y, z + .5, [(r * .72, 0), (r * .78, 3), (r * .74, 5), (r * .95, 20), (r * 1.08, 22), (r * 1.08, 26), (r * .96, 26), (r * .9, 22.5), (0, 22.6)], "white", 20), k.lathe(x, y, z + 20, [(r * .885, 0), (r * .885, 4.4), (r * .5, 5.4), (0, 5.8)], "earth", 20))); k.box((x - r * .7, y - r * .7, z), (x + r * .7, y + r * .7, z + 24), CLIP, solid=True)
# ---------------------------------------------------------------- stairs: railings beside the steps
def stairs(k):
    for n, (x0, x1, y0, y1, z0, z1) in enumerate(STAIRS):
        for s, x in ((-1, x0), (1, x1)):
            x += s * 7.2; w = max(z1, W_ - 8); P = [(x, y0 - 8, z0 + .5), (x, y1 - 14, z1 + .5)]; q = (y0 - y1) * (z0 - w) / (z0 - z1); P = P if n < 2 else [P[0], (x, y0 - q * .8, z0 - (z0 - z1) * .8 * q / (y0 - y1))]
            k.slab(rect(x - 6.5, P[1][1] - 7, x + 6.5, y0), z1 - 20, z1 + .4, "white") if n == 2 else None; cheek(k, x, P[0], P[1], min(z1, P[1][2]) - 10); balustrade(k, P, vases=0); e = P[1]; (k.prop("mi_vase", x, e[1], e[2] + 41.5, 10, 1.15, solid=False, probed=True) if n < 2 else None)
def cheek(k, x, a, b, z):
    """the stone under a sloping railing, as wide as its foot"""
    f = (x - 6.5, a[1], 0, -1); k.plate(f, Polygon([(0, z), (a[1] - b[1] + 8, z), (a[1] - b[1] + 8, b[2] - .3), (a[1] - b[1], b[2] - .3), (0, a[2] - .3)]), -13, 0, "ashlar", "white")
# ---------------------------------------------------------------- lawn, lake walk, paths
PITCH = rect(-3510, -3005, -790, -1355); WALK = rect(-500, -2000, 780, -1340)
def low(k):
    z = LAWN; A = ground(k, k.gray.LOW, z); way = lambda *q, w=46: LineString(q).buffer(w, 6)
    paths = unary_union([way((-3200, -1150), (-2900, -1215), (-1100, -1215), (-700, -1330), (-440, -1560)), way((-300, -1330), (-300, -1400), w=150), way((-2330, -1215), (-2330, -900), w=60), way((-3200, -1060), (-3200, -1150), w=90)]).difference(WALK); paths = paths.difference(PITCH.buffer(40)); under = Point(-4350, 150).buffer(1204, 48).intersection(A)
    walk = WALK.intersection(A); field = walk.buffer(-26, join_style=2); k.floor(walk.difference(field), z, "granite"); [k.floor(q, z, "calcada", turn=90) for q in house.tiles(field)]; p = paths.intersection(A); k.floor(p.difference(p.buffer(-7)), z, "granite"); k.floor(p.buffer(-7), z, "gravel"); k.floor(under, z, "flagstone")
    rest = A.difference(unary_union([WALK, paths, under, PITCH]).buffer(.05)); [k.floor(q, z, "lawn") for q in house.tiles(rest)]
    for i in range(16): w = 2720 / 16; k.floor(rect(-3510 + w * i, -3005, -3510 + w * (i + 1), -1355), z, ("lawn_light", "lawn")[i % 2], up=1.02)
    # white lines
    cx, cy = PITCH.centroid.coords[0]; x0, y0, x1, y1 = PITCH.buffer(-60, join_style=2).bounds; ln = lambda *q: LineString(q).buffer(2.6, cap_style=2, join_style=2); ring = lambda x, y, r: Point(x, y).buffer(r + 2.6, 24).difference(Point(x, y).buffer(r - 2.6, 24)); F = rect(x0, y0, x1, y1); L = [F.exterior.buffer(2.6, join_style=2), ln((cx, y0), (cx, y1)), ring(cx, cy, 210), Point(cx, cy).buffer(9)]
    for s, x in ((1, x0), (-1, x1)): L += [ln((x, cy - 420), (x + s * 380, cy - 420), (x + s * 380, cy + 420), (x, cy + 420)), ln((x, cy - 190), (x + s * 130, cy - 190), (x + s * 130, cy + 190), (x, cy + 190)), Point(x + s * 260, cy).buffer(7), ring(x + s * 260, cy, 200).intersection(rect(*sorted((x + s * 380, x + s * 700)), 0, 0) if 0 else rect(min(x + s * 380, x + s * 700), cy - 300, max(x + s * 380, x + s * 700), cy + 300))]
    for q in house.tiles(unary_union(L), 1400): k.floor(q, z, "white", up=1.5)
def banks(k):
    """where the lawn ends in the lake: grass, then pebbles, down into the water"""
    R = np.random.default_rng(4); E = [(-5900, -3200), (-500, -3200), (-500, -3024)]; n1, n2 = 60, 3; S = [(-5900 + 5400 * i / n1, -3200, 0, -1) for i in range(n1)] + [(-500, -3200, .71, -.71)] + [(-500, -3200 + 176 * i / n2, 1, 0) for i in range(1, n2 + 1)]; G = []
    for i, (x, y, a, b) in enumerate(S): w = 60 + 55 * (.5 + .5 * math.sin(i * .55) * math.cos(i * .21)) + 18 * R.random(); G.append([(x - a * 5, y - b * 5, LAWN + 1.3)] + [(x + a * w * q, y + b * w * q, LAWN + h + R.uniform(-2, 2) * (q < .9)) for q, h in ((.3, -3), (.62, -20), (.84, -48), (1.05, -72), (1.35, -92))] + [(x - a * 5, y - b * 5, LAWN - 92)])
    F = []; M = ["lawn", "pebbles", NODRAW]; m = len(G[0])
    for p, q in zip(G, G[1:]):
        for j in range(m):
            e = (j + 1) % m
            for t in ([p[j], q[j], q[e]], [p[j], q[e], p[e]]): n = unit(cross(tuple(v - u for u, v in zip(t[0], t[1])), tuple(v - u for u, v in zip(t[0], t[2])))); c = 0 if j < 3 else 1 if j < 5 else 2; n = tuple(-v for v in n) if (n[2] < 0) == (j < m - 2) else n; F.append((n, t, c, ((1, 0, 0, 0), (0, -1, 0, 0), *k.units("lawn" if c == 0 else "pebbles"))))
    for r, s in ((G[0], -1), (G[-1], 1)): F.append(((s, 0, 0) if s < 0 else (0, 1, 0), r, 2))
    k.mesh(F, M, smooth=.6, weld=.005)
    # the walls around the harbour: stone with a flat edge
    for a, b in (((780, -1230), (780, -2000)), ((780, -2000), (760, -2000)), ((600, -2000), (-500, -2000)), ((-500, -2000), (-500, -3030))): quay(k, a, b)
def quay(k, a, b):
    l = math.dist(a, b); f = (*a, (b[0] - a[0]) / l, (b[1] - a[1]) / l); hole = rect(300 - 15, 0, 0, 0) if 0 else None; n = max(1, round(l / 190)); gaps = [(0, 300)] if a == (600, -2000) else []; free = rect(0, W_ - 10, l, LAWN + .6)
    if gaps: free = rect(315, W_ - 10, l, LAWN + .6)
    s0 = free.bounds[0]; batch(k, lambda: (k.plate(f, free, 0, 2, "ashlar", at=(0, LAWN), wall=True), k.sweep([(*k.on(f, s, 0, 0)[:2], LAWN - 8) for s in (s0, l)], [(-14, 9.2), (6, 9.2), (7, 8), (7, 1), (6, 0), (-.1, 0), (-.1, 8.6), (-14, 8.6)], "granite"), [k.box_on(f, s - 10, s + 10, 1.9, 6, W_ - 8, LAWN - 7.9, "blocks") for s in np.linspace(s0 + 12, l - 12, max(2, n + 1))] if l > 60 else None))
def signs(k):
    """boards behind the words at the two buttons of the cable car"""
    k.box((-664, -1063.6, 3), (-588, -1060.2, 23), "walnut", .6); k.box((-144, -4093.8, 367), (-68, -4090.4, 387), "walnut", .6)
def walk(k):
    """the lake walk: black and white waves of stone like at the sea in Rio"""
    z = LAWN + 1.2; balustrade(k, [(279, -1990, z), (-489, -1990, z)], vases=3); balustrade(k, [(771, -1990, z), (771, -1262, z)], vases=3)
    for x, y in ((-470, -1368), (-130, -1368), (755, -1368), (-470, -1960)): lampp(k, x, y, LAWN + 1)
    trees(k, [(190, -1210, -1), (420, -1195, -1.05), (665, -1232, -.95)], LAWN + .5); [k.prop("mi_bed", x, y, LAWN + .5, a, s, solid=False) for x, y, a, s in ((130, -1215, 90, 1), (245, -1230, 10, 1.1), (360, -1215, 60, 1), (480, -1205, 150, 1.1), (620, -1245, 30, 1), (-95, -1092, 0, .8), (180, -1092, 4, 1), (440, -1092, 2, 1), (-520, -1092, 0, 1), (-800, -1092, 3, 1))]
    for x in (185, 480): k.prop("painted_wooden_bench", x, -1318, LAWN + 1, 270)
# ---------------------------------------------------------------- the wall of the high ground, the pavilion, the trees
def cliff(k):
    z = LAWN; masonry(k, (-1000, -700), (-1960, -700), z, 0, 4, ivy=((120, -24, "a"), (600, -20, "c"))); masonry(k, (-2700, -700), (-3036, -700), z, 0, 1, ivy=((100, -22, "b"),)); masonry(k, (-3364, -700), (-3500, -700), z, 0, 1, arch=(.8, .72))
    k.rock([(-3500, -700), (-5895, -700)], z - 2, -17, "rock", deep=34, cell=75, seed=3); balustrade(k, [(-1006, -692, .9), (-3036, -692, .9)], vases=4); balustrade(k, [(-3364, -692, .9), (-3478, -692, .9)])
    # the snake house reaches over the lawn: here it stands on an arcade
    c, r, n = (-4350, 150), 1193, 10; a0, a1 = [math.radians(v) for v in (225.9, 314.1)]; A = [a0 + (a1 - a0) * i / n for i in range(n + 1)]; Q = [(c[0] + r * math.cos(a), c[1] + r * math.sin(a)) for a in A]
    def arcade():
        for p, q in zip(Q, Q[1:]):
            l = math.dist(p, q); f = (*q, (p[0] - q[0]) / l, (p[1] - q[1]) / l); w = l / 2; s = [(w - (w - 17) * math.cos(t), -96 + 62 * math.sin(t)) for t in np.linspace(0, math.pi, 17)]; k.plate(f, Polygon([(3, -96), *s, (l - 3, -96), (l - 3, -16.2), (3, -16.2)]), -11, 11, "ashlar", "white"); k.sweep([k.on(f, a, 11, b) for a, b in s[::-1]], [(x, y) for x, y in CASING_(9)], "white", (-f[3], f[2], 0))
        k.sweep([(c[0] + 1207 * math.cos(t), c[1] + 1207 * math.sin(t), -6) for t in np.linspace(a1 + .012, a0 - .012, 40)], [(0, -14), (6, -13), (8, -8), (13, -5), (14, 0), (14, 4), (0, 4)], "white")
    batch(k, arcade); [batch(k, lambda: (k.column(x, y, z + 20, -95, 13, "white", n=14), k.box((x - 22, y - 22, z), (x + 22, y + 22, z + 20.5), "blocks", 1))) for x, y in Q[1:-1]]; [k.box((x - 21, y - 21, z), (x + 21, y + 21, -96), CLIP, solid=True) for x, y in Q[1:-1]]
    for x in (-4750, -4350, -3950): k.tube([(x, -860, -15), (x, -860, -58)], .6, "iron", 6); k.cyl(x, -860, -17.5, -15.5, 5, "iron", 12); k.cyl(x, -860, -60, -57, 9, "iron_sea", 14); k.ball(x, -860, -68, 8.5, "lit_soft", 14, 8); k.lamp(x, -860, -84, 900, 620)
def pavilion(k):
    """the sports club: the score of yesterday's match is still on the board, the police is losing"""
    x0, x1, y0, y1, z = -2700, -1960, -856, -701, LAWN; f = (x1, y1 + 1, -1, 0); l = x1 - x0; X = [x0 + 20 + (l - 40) * i / 6 for i in range(7)]
    def make():
        k.plate(f, rect(0, z + 3, l, -73), 0, 3, "ivory", wall=True); k.plate(f, rect(0, z + 3.5, l, z + 58), 2.9, 4, "tile_sea", at=(0, z + 58)); k.box_on(f, 0, l, 3, 6, z + 58, z + 62, "walnut")
        m = l / 2; k.box_on(f, m - 78, m + 78, 2.8, 6, z + 62.3, z + 128, "walnut"); k.box_on(f, m - 72, m + 72, 5.9, 6.6, z + 67, z + 123, "ink"); k.box_on(f, m - 72, m + 72, 6, 10, z + 62.5, z + 65, "walnut")
    def roof():
        for y in (y0,): k.box((x0 + 2, y - 12, -92.2), (x1 - 2, y + 12, -74), "white", 1)
        for x in (x0 + 20, x1 - 20): k.box((x - 9, y0 + 12, -90), (x + 9, y1 - .5, -74.2), "white")
        k.slab(rect(x0 + 2, y0 + 12.2, x1 - 2, y1 - 2), -76, -73.7, "planks_white"); hip(k, x0, y0 - 6, x1, y1 - 20, -72, 62, 14)
    batch(k, roof); batch(k, make); k.slab(rect(x0 - 14, y0 - 18, x1 + 14, y1), z + 1.1, z + 3.4, "terrazzo", "marble"); [k.box((x - 8, y1 - 7, z + 3.2), (x + 8, y1 + .2, -89.5), "white") for x in (x0 + 20, x1 - 20)]; [(batch(k, lambda: k.column(x, y0, z + 3.3, -92, 9, "white", n=14)), k.box((x - 12, y0 - 12, z), (x + 12, y0 + 12, -92), CLIP, solid=True)) for x in X]; xm, yf = (x0 + x1) / 2, y1 + 1 - 7.3; k.text("YESTERDAY", xm, yf, z + 113, 270, 20, "235 232 220 255"); k.text("GUESTS  3 : 1  POLICE", xm, yf, z + 90, 270, 27, "245 240 226 255"); k.text("SPORTS CLUB", xm, y0 - 13, -83, 270, 22)
    for x in (x0 + 110, x1 - 110): k.prop("painted_wooden_bench", x, y1 - 14, z + 3.4, 270)
    for i, x in enumerate((x0 + 195, x1 - 195)): k.prop("lifebuoy", x, y1 + 1 - 3 - 3.05, z + 72, 270)
    [k.prop("football", x, y, z + 3.4, a) for x, y, a in ((x0 + 200, y1 - 22, 20), (x0 + 218, y1 - 30, 100), (x0 + 207, y1 - 42, 200))]; k.prop("wooden_crate_01", x1 - 200, y1 - 20, z + 3.4, 92); k.prop("Megaphone_01", x1 - 200, y1 - 20, z + 17.1, 250)
    for x in (X[1], X[3], X[5]): x += 0; k.cyl(x, -780, -78.5, -76, 5, "brass", 12); k.tube([(x, -780, -78), (x, -780, -96)], .6, "brass", 6); k.ball(x, -780, -103, 8, "lit_soft", 14, 8); k.lamp(x, -780, -118, 800, 420)
    [k.prop("mi_bed", x, y0 - 62, z + .5, a, 1, solid=False) for x, a in ((x0 + 80, 4), (x0 + 190, -3), (x1 - 80, 2), (x1 - 190, -5))]; planter(k, xm - 92, y0 - 46, z + 1); planter(k, xm + 92, y0 - 46, z + 1); [k.prop("models/de_anubis/foliage/palm_tree_small_03.vmdl", xm + s * 92, y0 - 46, z + 24, 70 * s, 1, solid=False) for s in (-1, 1)]
def grove(k):
    z = LAWN + .5; R = random.Random(5); trees(k, [(-5650, -1250, 1.15), (-5250, -1600, 1), (-5600, -2050, 1.2), (-5050, -2250, 1.1), (-5450, -2650, 1), (-4800, -2850, 1.15), (-4650, -1500, .95), (-4350, -2100, 1.05), (-4100, -2750, 1), (-5750, -3000, 1), (-4000, -1450, .9)], z); trees(k, [(-3800, -3090, -1), (-3620, -1240, -1.05), (-1700, -1120, -1), (-1250, -1110, -1.08), (-680, -2950, -1), (-640, -1500, -.95)], z)
    for i, x in enumerate(range(-3350, -700, 440)): k.prop("mi_flag_" + ("coral", "sea")[i % 2], x, -3110, z, 335 + 6 * (i % 3))
    B = ["models/foliage/trees/hedge/foliage_hedge_1.vmdl", "models/props/de_dust/hr_dust/foliage/olive_tree_01.vmdl"]; [k.prop(B[0], -3640, -2900 + 152 * i + (60 if i > 0 else 0), z, 90 + R.choice((0, 180)), 1, solid=False) for i in range(1, 9)]; [k.prop(B[1], x, y, z, R.uniform(0, 360), s, solid=False) for x, y, s in ((-4500, -2600, 1.1), (-4250, -1750, 1), (-5300, -2950, 1.1), (-3900, -2350, 1))]
    for x in (-2800, -1830, -1380): lampp(k, x, -1152, LAWN + 1)
    for x in (-1560, -1000): k.prop("painted_wooden_bench", x, -1140, z, 270)
    # two tiles of the animal lottery hang here: a stone for each
    k.box((-3713, -3036, LAWN), (-3693.2, -2964, LAWN + 92), "ashlar", 1, solid=True); k.box((-3717, -3040, LAWN + 92), (-3689, -2960, LAWN + 100), "white", 2, solid=True); k.slab(Polygon([(-978.8, -1036), (-890, -1036), (-930, -964), (-978.8, -964)]), LAWN, LAWN + 92, "ashlar", solid=True); k.slab(Polygon([(-983, -1040), (-888, -1040), (-928, -960), (-983, -960)]), LAWN + 92, LAWN + 100, "white", solid=True)
# ---------------------------------------------------------------- the lake
def water(k):
    import gray as b; W = b.U([b.WATER, b.pl("cave").intersection(rect(2000, -1650, 2500, -900)), *[rect(x, -1717, x + 200, -1649) for x in (1750, 2150, 2550)]]); [k.slab(q, W_ - 1, W_, "water", bottom=NODRAW) for q in house.tiles(W, 4096)]
    # the foot of the salon stands in the lake: arches over the three ways into the boat cave
    X = 3762; masonry(k, (X, -1716), (1314, -1716), W_ - 6, 0, 6, arch=(.58, .36), holes=[(X - x - 200, W_ - 7, X - x, -170) for x in (2550, 2150, 1750)], fill="blocks", at=[0, 512, 912, 1312, 1712, 2112, 2448]); masonry(k, (1314, -1716), (1314, -1258), W_ - 6, 0, 1, arch=(.5, .4), fill="blocks")
    k.rock([(5595, 300), (X, 300)], W_ - 12, -1, "rock", deep=46, cell=95, seed=8); k.rock([(X, 262), (X, -1690)], W_ - 12, -1, "rock", deep=30, cell=95, seed=9)
def jetty(k):
    """the swans wait in a row, one got away"""
    z = LAWN; post = lambda x, y, h=18: (k.cyl(x, y, -346, z + h, 5.5, "planks_dark", 10), k.cyl(x, y, z + h, z + h + 2, 6.6, "white", 10, .6)); P = [(594, y) for y in (-2212, -2332, -2416, -2506)] + [(766, y) for y in (-2130, -2250, -2370, -2484)] + [(x, -2666) for x in (606, 760, 930, 1094)] + [(1106, -2496), (930, -2484), (594, -2654)]
    batch(k, lambda: [post(*p, h=30 if i % 2 else 18) for i, p in enumerate(P)]); E = [[(600, -2212), (600, -2660), (1100, -2660), (1100, -2490), (760, -2490), (760, -2004)]]
    batch(k, lambda: [k.sweep([(*p, z - 21.5) for p in e], [(-1, 0), (1.6, 0), (1.6, 20), (-1, 20)][::1] if 0 else [(-1.6, 0), (1, 0), (1, 20), (-1.6, 20)], "planks_dark") for e in E] + [k.box((602, y - 4, z - 27), (758, y + 4, z - 19), "planks_dark") for y in range(-2060, -2640, -120)] + [k.box((x - 4, -2656, z - 27), (x + 4, -2494, z - 19), "planks_dark") for x in (800, 930, 1060)])
    sag = lambda a, b, d: [tuple(p + (q - p) * t / 8 - (d * 4 * t / 8 * (1 - t / 8) if i == 2 else 0) for i, (p, q) in enumerate(zip(a, b))) for t in range(9)]; batch(k, lambda: [k.tube(sag((*a, z + 13), (*b, z + 13), 9), 1, "canvas", 6) for a, b in zip(P[8:11], P[9:12])] + [k.tube(sag((*a, z + 13), (*b, z + 13), 10), 1, "canvas", 6) for a, b in ((P[4], P[5]), (P[5], P[6]), (P[6], P[7]))])
    lampp(k, 775 - 32, -2600, z); lampp(k, 1078, -2640, z); k.prop("lifebuoy", 1064, -2640 + 8, z + 50, 90) if 0 else None
    for x, y, a in ((494, -2290, 178), (490, -2374, 184), (498, -2460, 176)): k.prop("mi_swan", x, y, W_, a); k.tube(sag((x + 82, y, W_ + 27), (594, y + (-42 if y > -2400 else -46) if y < -2300 else -2332, z + 9), 5), .7, "canvas", 5)
    for x, y, a, s in ((880, -2330, 20, 1), (60, -2700, 215, 1), (-1300, -3900, 160, 1.25), (3300, -2300, 250, 1.1)): k.prop("mi_swan", x, y, W_, a, s)
    R = random.Random(9); L = [(-410, -2110), (-300, -2230), (-420, -2290), (-130, -2100), (-390, -2460), (900, -1390), (1050, -1340), (1200, -1420), (980, -1560), (860, -1760), (-700, -3420), (-1100, -3380), (-3100, -3420), (-4700, -3400), (1500, -1850), (3300, -1880), (3950, -1000), (4000, 60)]
    for x, y in L: k.prop("mi_lilies", x, y, W_ + .15, R.uniform(0, 360), R.uniform(.85, 1.3), solid=False, probed=False)
    for x, y in ((-470, -2050), (-460, -2170), (-468, -2380), (-200, -2035), (820, -1290), (1280, -1290), (-560, -3290), (-1900, -3300), (-3250, -3310), (-4300, -3300), (3810, 220), (4400, 230), (3800, -1500)): k.prop("mi_reeds", x, y, W_, R.uniform(0, 360), R.uniform(.9, 1.35), solid=False)
    for x, y, s in ((-476, -2170, 1.1), (-465, -2260, 1.1), (840, -1380, 1.8), (1270, -1500, 2), (1240, -1690, 1.3), (-1500, -3310, 1.8), (-2700, -3320, 2), (-3700, -3320, 1.7), (3840, 120, 3), (3830, -700, 2.5), (4650, 225, 3)): k.prop("mi_stone_" + R.choice("abc"), x, y, W_ - 5 * s, R.uniform(0, 360), s, solid=False, probed=False)
def islet(k, x, y, r, seed):
    """a small island: pebbles, grass, something on it. Gives the height of its top"""
    n = 28; R = [1 + .16 * math.sin(2 * a + seed) + .1 * math.sin(3 * a + 2 * seed) for a in [2 * math.pi * i / n for i in range(n)]]; H = [(1.16, -26), (1, 5), (.9, 17), (.6, 29), (.3, 34)]; G = [[(x + r * q * R[i] * math.cos(2 * math.pi * i / n), y + r * q * R[i] * math.sin(2 * math.pi * i / n), W_ + h) for i in range(n)] for q, h in H]; F = []
    for j, (a, b) in enumerate(zip(G, G[1:])):
        for i in range(n):
            e = (i + 1) % n
            for t in ([a[i], a[e], b[e]], [a[i], b[e], b[i]]): v = unit(cross(tuple(q - p for p, q in zip(t[0], t[1])), tuple(q - p for p, q in zip(t[0], t[2])))); v = tuple(-c for c in v) if v[2] < 0 else v; F.append((v, t, int(j > 0), ((1, 0, 0, 0), (0, -1, 0, 0), 90, 90)))
    for i in range(1, n - 1): F += [((0, 0, 1), [G[-1][0], G[-1][i], G[-1][i + 1]], 1, ((1, 0, 0, 0), (0, -1, 0, 0), 90, 90)), ((0, 0, -1), [G[0][0], G[0][i], G[0][i + 1]], 2)]
    k.mesh(F, ["pebbles", "lawn", NODRAW], smooth=.6, weld=.005); return W_ + 34
def islets(k):
    x, y = -2500, -4850; z = islet(k, x, y, 330, 1); temple(k, x, y, z + 3, 88, 128, 40); trees(k, [(x - 235, y + 40, .8), (x + 190, y - 130, .9), (x - 60, y - 245, .85)], z - 14); trees(k, [(x + 225, y + 70, -.8)], z - 10)
    for a in range(20, 360, 60): a_ = math.radians(a); k.prop("mi_reeds", x + 345 * math.cos(a_), y + 340 * math.sin(a_), W_, a, 1.1, solid=False) if a % 80 == 20 else k.prop("mi_stone_" + "abc"[a % 3], x + 335 * math.cos(a_), y + 335 * math.sin(a_), W_ - 6, a, 1.8, probed=False)
    x, y = 3700, -3700; z = islet(k, x, y, 240, 4); trees(k, [(x - 60, y + 20, -1.05), (x + 70, y - 40, -.9), (x + 10, y + 90, -.8)], z - 6); trees(k, [(x + 128, y - 95, .6)], z - 9); [k.prop("mi_stone_a", x + 250 * math.cos(a), y + 245 * math.sin(a), W_ - 6, 60 * a, 2, probed=False) for a in (.3, 1.9, 3.4, 5)]
# ---------------------------------------------------------------- the Sugarloaf
C_ = (-200, -5300)
def radius(t, z):
    """the granite dome. t = direction, z = height"""
    u = min(1, max(0, (z + 300) / 4860)); r = 1014 + 590 * (1 - u ** 2.3) ** .8; side = lambda a, w: math.exp(-(((t - math.radians(a) + math.pi) % (2 * math.pi) - math.pi) / w) ** 2)
    r += 300 * side(196, .5) * max(0, 1 - ((z + 300) / 2700) ** 2) ** .7 + 170 * side(330, .45) * max(0, 1 - ((z + 300) / 3600) ** 2) ** .6 - 60 * side(268, .5) * (1 - u)        # shoulders in the west and the east
    w = min(1, (4560 - z) / 900) if z < 4560 else 0; r += w * (34 * math.sin(3 * t + z * .0011) + 20 * math.sin(7 * t + 1.3) - 24 * abs(math.sin(8.5 * t + .4 * math.sin(z * .002))) + 16 * math.sin(z * .0043 + 4 * t)); r += 190 * max(0, (-150 - z) / 150) ** 1.4        # a beach at its foot
    n = side(90, .36); return max(1012, r * (1 - n) + n * (1235 + 430 * max(0, (262 - z) / 562) ** 1.1)) if z <= 262 else max(1012, r + n * min(0, 1235 - r) * max(0, 1 - (z - 262) / 700))        # in the north the cabin arrives: nothing may stand out there
def loaf(k):
    Z = [-312, -250, -190, -110, 0, 130, 262, 400, 560, 740, 940, 1150, 1370, 1600, 1840, 2080, 2320, 2560, 2800, 3030, 3250, 3460, 3660, 3840, 4000, 4140, 4260, 4360, 4440, 4500, 4548]; east = [math.radians(a) for a in range(90 - 25, 90 - 336, -5)]; cols = [("x", 302), *[("t", a) for a in east], ("x", -302), ("x", -150), ("x", 0), ("x", 150)]; n = len(cols); notch = range(n - 4, n); m = len(Z) - 1
    def at(c, z, r=None):
        if c[0] == "t": r = r or radius(c[1], z); return (C_[0] + r * math.cos(c[1]), C_[1] + r * math.sin(c[1]), z)
        r = r or radius(math.pi / 2 - math.asin(c[1] / 1150), z); return (C_[0] + c[1], C_[1] + math.sqrt(r * r - c[1] ** 2), z)
    P = [[at(c, z) for z in Z] for c in cols]; Q = [[at(c, z, 984) for z in Z] for c in cols]; F = []; run = [0]; keep = lambda i, j: 0 <= j < m and not (i % n in notch and j >= 6)
    for i in range(n): run.append(run[-1] + math.dist(P[i][6][:2], P[(i + 1) % n][6][:2]))
    def tri(w, out, mat, uv=None): v = unit(cross(tuple(q - p for p, q in zip(w[0], w[1])), tuple(q - p for p, q in zip(w[0], w[2])))); v = tuple(-c for c in v) if sum(a * b for a, b in zip(v, out)) < 0 else v; F.append((v, w, mat, uv or k.uv(v, "rock")))
    for i in range(n):
        e = (i + 1) % n
        for j in range(m):
            if not keep(i, j): continue
            a, b, c, d = P[i][j], P[e][j], P[e][j + 1], P[i][j + 1]; mid = ((a[0] + b[0]) / 2 - C_[0], (a[1] + b[1]) / 2 - C_[1], 0); l = math.dist(a[:2], b[:2]); q = (run[i + 1] - run[i]) / l; U = ((b[0] - a[0]) / l * q, (b[1] - a[1]) / l * q, 0); uv = ((*U, run[i] - U[0] * a[0] - U[1] * a[1]), (0, 0, -.36, 0), 900, 900); mt = 1 if Z[j + 1] < -100 and i not in notch else 0; uv = uv if not mt else ((1, 0, 0, 0), (0, -1, 0, 0), *k.units("forest"))
            for t in (([a, b, c], [a, c, d]) if (i + j) % 2 else ([a, b, d], [b, c, d])): tri(t, (mid[0], mid[1], 300), mt, uv)
            a, b, c, d = Q[i][j], Q[e][j], Q[e][j + 1], Q[i][j + 1]; top = Z[j] >= 4500; tri([a, b, c], (-mid[0], -mid[1], 0), 0 if top else 2); tri([a, c, d], (-mid[0], -mid[1], 0), 0 if top else 2)
            for o, L in (((i, j + 1), [P[i][j + 1], P[e][j + 1], Q[e][j + 1], Q[i][j + 1]]), ((i, j - 1), [P[i][j], P[e][j], Q[e][j], Q[i][j]])):
                if not keep(*o): up = 1 if o[1] > j else -1; tri(L[:3], (0, 0, up), 3 if up > 0 else 2); tri([L[0], L[2], L[3]], (0, 0, up), 3 if up > 0 else 2)
            for o, c in ((i - 1, i), (e, e)):
                if not keep(o, j): s = -1 if P[c][j][0] > C_[0] else 1; L = [P[c][j], P[c][j + 1], Q[c][j + 1], Q[c][j]]; tri(L[:3], (s, 0, 0), 3); tri([L[0], L[2], L[3]], (s, 0, 0), 3)
    k.mesh(F, ["lake_granite", "forest", NODRAW, "rock"], smooth=.9, weld=.005)
    # forest at its foot and in the ledges
    R = random.Random(3); on = lambda a, z, d=0: (lambda t: (C_[0] + (radius(t, z) + d) * math.cos(t), C_[1] + (radius(t, z) + d) * math.sin(t)))(math.radians(a))
    for i, a in enumerate((8, 24, 40, 118, 133, 150, 166, 184, 202, 222, 325, 345)): x, y = on(a + R.uniform(-3, 3), -215); k.prop(("mi_tree_a", "mi_tree_b", "mi_jacaranda", "mi_tree_b")[i % 4], x, y, -222, 50 * i, R.uniform(.9, 1.25), solid=False, tint=("255 255 255", "215 230 195")[i % 2])
    for i, a in enumerate((60, 76, 104, 126, 176, 212)): x, y = on(a, -238); k.prop("mi_stone_" + "abc"[i % 3], x, y, -262, 70 * i, R.uniform(2.2, 3.6), probed=False)
    for i in range(14): a = R.choice((R.uniform(112, 250), R.uniform(-30, 66))); z = R.uniform(300, 1500); x, y = on(a, z, 4); k.prop("models/props/de_dust/hr_dust/foliage/agave_plant_0%d.vmdl" % (i % 3 + 1), x, y, z - 4, R.uniform(0, 360), R.uniform(1.8, 3), solid=False)
def split(k):
    """inside the rock: the game climbs up here, so the walls stay flat"""
    P = [(-500, -4352), (-500, -4730), (-800, -4730), (-800, -5870), (400, -5870), (400, -4730), (100, -4730), (100, -4352)]; [k.plate((*a, (b[0] - a[0]) / l, (b[1] - a[1]) / l), rect(.2, 300.5, l - .2, 4499), 0, 2, "lake_granite", wall=True) for a, b in zip(P, P[1:]) for l in [math.dist(a, b)]]
    for x, y, s in ((-800, -5000, 1), (-800, -5600, 1), (400, -5000, -1), (400, -5600, -1)): k.box((x + s * 1, y - 6, 400), (x + s * 17, y + 6, 424), "iron_sea", 1); k.tube([(x + s * 15, y, 410), (x + s * 30, y, 414), (x + s * 34, y, 424)], 1.2, "iron_sea", 6); k.ball(x + s * 34, y, 431, 8, "lit_soft", 14, 8); k.lamp(x + s * 52, y, 436, 2200, 1100)
def summit(k):
    """who comes up here may make a last wish"""
    z = 4500; temple(k, -200, -6090, z + 1, 104, 140, 2); R = random.Random(8)
    for a, d in ((200, 900), (222, 930), (246, 925), (292, 925), (318, 920), (342, 900), (20, 880), (160, 890), (45, 900), (135, 905)): t = math.radians(a); k.prop("models/de_anubis/foliage/palm_tree_small_0%d.vmdl" % R.choice((1, 3)) if a % 3 else "models/props/de_dust/hr_dust/foliage/olive_tree_01.vmdl", C_[0] + d * math.cos(t), C_[1] + d * math.sin(t), z, 40 * a, R.uniform(.9, 1.3), solid=False)
# ---------------------------------------------------------------- the cable car
def station(k):
    """lower station: a clay roof on white columns, half over the terrace, half over the lake side"""
    x0, x1, y0, y1, e = -862, -538, -1262, -1034, 112; z = TER + 1
    def make():
        for x in (x0, x1): k.box((x - 9, y0 - 9, e - 16.2), (x + 9, y1 + 9, e - 2), "white", 1)
        for y in (y0, y1): k.box((x0 + 9, y - 8, e - 15), (x1 - 9, y + 8, e - 2), "white", 1)
        k.slab(rect(x0 - 6, y0 - 6, x1 + 6, y1 + 6), e - 2.5, e - .5, "planks_sea"); A, B = hip(k, x0, y0, x1, y1, e + 2, 104, 16); m = [(p + q) / 2 for p, q in zip(A, B)]; k.lathe(m[0], m[1], m[2] - 2, [(5, 0), (6, 6), (3, 10), (5, 18), (1, 34), (0, 36)], "gilded", 12)
        # the cables run over a wheel and end in an iron yoke that hangs from the roof beams
        X, Y, Zc = cable(-1052); [k.box((X + s * 24 - 3, Y - 3, Zc - 6), (X + s * 24 + 3, Y + 3, e - 1.5), "iron_sea", .5) for s in (-1, 1)]; k.box((X - 27, Y - 4, Zc - 4), (X + 27, Y + 4, Zc + 4), "iron_sea", 1)
    batch(k, make); pier = lambda x, y: (k.box((x - 17, y - 17, LAWN), (x + 17, y + 17, TER), "ashlar", 1), k.box((x - 20, y - 20, LAWN), (x + 20, y + 20, LAWN + 18), "blocks", 1.5), k.box((x - 20, y - 20, TER - .5), (x + 20, y + 20, TER + 6), "white", 1.5)); [(y == y0 and batch(k, lambda: pier(x, y)), batch(k, lambda: k.column(x, y, h, e - 16, 9, "white", n=16)), k.box((x - 12, y - 12, h), (x + 12, y + 12, e - 16), CLIP, solid=True), y == y0 and k.box((x - 17, y - 17, LAWN), (x + 17, y + 17, TER), CLIP, solid=True)) for x in (x0, x1) for y, h in ((y0, TER + 6), (y1, z))]; a, b = cable(-1052), cable(-4420); batch(k, lambda: [k.tube([(a[0] + s, a[1] - abs(s) * 0, a[2]), (b[0] + s, b[1], b[2])], r, "iron", 7) for s, r in ((0, 1.7), (-16, .9), (16, .9))]); k.text("CABLE CAR", (x0 + x1) / 2, y1 + 9.2, e - 8.5, 90, 20); f = (x1, y1, -1, 0)
    for s in (-1, 1): x = -700 + s * 110; k.tube([(x, -1148, e - 2.6), (x, -1148, e - 16)], .6, "brass", 6); k.ball(x, -1148, e - 23, 8, "lit_soft", 14, 8); k.lamp(x, -1148, e - 40, 700, 420)
def upper(k):
    """upper station: a steel beam across the mouth of the rock holds the cables"""
    y = -4420; z = cable(y)[2]; X = (-502, 102)
    def make():
        for q in (-10, 10):
            for h in (-16, 10): k.box((X[0], y + q - 2.5, z + h), (X[1], y + q + 2.5, z + h + 6), "iron_sea", .6)
            [k.tube([(X[0] + 604 * i / 12, y + q, z + (-12 if i % 2 else 12)), (X[0] + 604 * (i + 1) / 12, y + q, z + (12 if i % 2 else -12))], 1.5, "iron_sea", 6) for i in range(12)]
        x = cable(y)[0]; k.box((x - 24, y - 9, z - 8), (x + 24, y + 9, z + 8), "iron_coral", 1); [k.box((a - 2 if a < 0 else a - 10, y - 20, z - 26), (a + 10 if a < 0 else a + 2, y + 20, z + 26), "iron", 1) for a in X]
        for x in (-470, -335, -200, -65, 70): k.box((x - 5, -4312, 262 - 3), (x + 5, -4092, 280.2), "planks_dark")        # beams between the rock and the jetty
        k.sweep([(-500, -4300, 279), (-500, -4090, 279), (100, -4090, 279), (100, -4300, 279)], [(0, 0), (2, 0), (2, 22.4), (0, 22.4)], "planks_dark")
    batch(k, make); [rail(k, [(x, -4306, 300), (x, -4097, 300), (x2, -4097, 300)]) for x, x2 in ((-493, -290), (93, -96))]; lampp(k, -474, -4296, 300); lampp(k, 74, -4296, 300); k.text("SUGARLOAF", -200, y + 13.2, z + 1, 90, 24)
def rail(k, P): [batch(k, lambda: k.rail([a, b], "iron_sea", 38, posts=n == 0)) for n, (a, b) in enumerate(zip(P, P[1:]))]; [k.sweep([a, b], [(-2, 0), (2, 0), (2, 38), (-2, 38)], CLIP, solid=True) for a, b in zip(P, P[1:]) if RAIL_SOLID]
def cabin(k):
    """coral and ivory, open at both ends, hangs on one cable. People stand on the floor of the map (160 x 160)"""
    x, y, z = CARA; B = lambda a, b, *q, **w: k.box((x + a[0], y + a[1], z + a[2]), (x + b[0], y + b[1], z + b[2]), *q, **w)
    for s in (-1, 1):
        lo, hi = sorted((s * 74, s * 80)); B((lo, -80, -12), (hi, 80, 44), "iron_coral", 1, solid=True); B((lo - 1, -81, 43.5), (hi + 1, 81, 47), "walnut", 1); B((lo - .6, -80.6, 14), (hi + .6, 80.6, 17), "iron_white", .5); B((lo - .6, -80.6, 32), (hi + .6, 80.6, 35), "iron_white", .5)
        for t in (-77, -26, 26, 77): B((s * 77 - 2.4, t - 2.4, 46), (s * 77 + 2.4, t + 2.4, 103), "iron_white", .6)
        f = (x + s * 77, y - s * 80, 0, s); [k.plate(f, Polygon([(a + 2, 103), (a + 2, 86), *[(a + 26 - 24 * math.cos(t), z * 0 + 86 + 14 * math.sin(t)) for t in np.linspace(.01, 3.13, 11)], (a + 50, 86), (a + 50, 103)]), -1.4, 1.4, "iron_white") if 0 else None for a in (3, 54, 105)]
        for t in (-1, 1): q = sorted((s * 74, s * 62)); B((q[0], t * 80 - (t > 0) * 3, -12), (q[1], t * 80 + (t < 0) * 3, 44), "iron_coral", .8); B((q[0], t * 78.6 - 2.4, 43.5), (q[1], t * 78.6 + 2.4, 47), "walnut", .8)
    for t in (-1, 1): B((-74, min(t * 77, t * 81), 97), (74, max(t * 77, t * 81), 104), "iron_white", .8); B((-80, min(t * 80, t * 83), -13), (80, max(t * 80, t * 83), -1), "iron_coral", 1)
    for i, (w, h0, h1, m) in enumerate(((88, 103, 107, "iron_white"), (84, 106.5, 112, "iron_coral"), (70, 111.5, 116, "iron_coral"), (50, 115.5, 119, "iron_coral"))): B((-w, -w, h0), (w, w, h1), m, 1.5)
    for s in (-1, 1): B((s * 12 - 2.5, -5, 118), (s * 12 + 2.5, 5, CABLE - 2), "iron_sea", .6); B((-14, s * 22 - 3, 118), (14, s * 22 + 3, 124), "iron_sea", .6)
    B((-15, -30, CABLE - 13), (15, 30, CABLE - 5.5), "iron_sea", 1); [k.tube([(x + a, y + s * 20, z + CABLE + 3.4 + s * -2.5), (x + b, y + s * 20, z + CABLE + 3.4 + s * -2.5)], 5, "iron", 12) for s in (-1, 1) for a, b in ((-3, 3),)]; [B((a, s * 20 - 2, CABLE - 7), (a + 2, s * 20 + 2, CABLE + 6), "iron_sea") for s in (-1, 1) for a in (-6, 4)]; k.ball(x, y, z + 100, 5, "lit_soft", 12, 6)
RIDES = {"cable": cabin}
def build(k): [f(k) for f in (terrace, stairs, low, banks, walk, cliff, pavilion, signs, grove, water, jetty, islets, loaf, split, summit, station, upper)]
