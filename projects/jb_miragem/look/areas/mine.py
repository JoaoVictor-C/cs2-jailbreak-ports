"""The old gem mine of Minas Gerais, far below the hotel: lift hall, big shaft, crystal cave, stone slides, engine shed, gem cathedral, old tunnel. On the last night the guests came down in evening dress to choose a stone.
Colors: red earth, old timber, sea green iron. Accent: the stones (sea green, violet, amber), every one shines."""
import math
import numpy as np, shapely, shapely.affinity
from shapely.geometry import Point, Polygon, box as rect
from shapely.ops import unary_union
from kit import CLIP, NODRAW, arc, cross, dot, normal, unit
BOX = ((-5760, -7610, -7110), (2710, 3310, -470))
F0, LX, LY = -1500, -1250, -372        # the floor of the mine, the lift
VIEWS = dict(hall=(-420, 250, -1436, -6, 207), crystal=(70, -210, -1436, 4, 14), cathedral=(-3240, 0, -1436, -9, 180), shed=(-1000, 960, -1436, -6, 112), shaft=(-1810, 60, -1436, 4, 184), slides=(-1000, -1870, -1436, 14, 248), dropper=(-2400, -340, -1700, 78, 90), tunnel=(-2850, -1500, -690, 24, 90),
    altar=(-5350, -260, -1436, -12, 152), bench=(-1420, 540, -1436, 14, 130))
T = lambda src, color, units=200, px=1024, rough=(1, 0), **k: dict(src=src, color=color, units=units, px=px, rough=rough, **k)
GEM = dict(sea=("#37c9b2", "#14776f", "#a5f4e4"), violet=("#9257d8", "#4c2591", "#d5b4ff"), amber=("#f09a35", "#a8520f", "#ffd894"))
MATERIALS = dict(mine_rock=T("rock_face_03", "#8d7a66", 420, 2048, contrast=1.15), mine_rock_red=T("rock_face", "#80594a", 380, 2048, contrast=1.3), mine_rock_sea=T("dark_rock_02", "#5a6a68", 460, 2048, (.55, 0)), mine_rock_wet=T("rock_boulder_dry", "#7f8a84", 900, 2048, (.5, 0), contrast=1.2), mine_rock_pale=T("rock_boulder_dry", "#b9a890", 640, 2048), mine_moss=T("mossy_rock", "#66783f", 520, 2048, keep=.4),
    mine_earth=T("red_laterite_soil_stones", "#7d5a46", 190, 2048, keep=.3), mine_iron_sea=T("green_metal_rust", "#2f6f66", 80, 512, (1, .05), contrast=.8), mine_iron_red=T("green_metal_rust", "#9a3b28", 80, 512, (1, .05), contrast=.8), mine_rope=T("hessian_230", "#8f8170", 24, 512, contrast=1.2), mine_fall=T("black_walnut_veneer_01", "#7fa9a6", 420, 1024, (.3, .05), contrast=5, glow=.03), mine_eye=dict(draw="flat", color="#dff4ff", glow=2.4), mine_foam=T("rock_boulder_dry", "#a9c6c2", 300, 512, (.5, 0), glow=.03),
    **{f"mine_gem_{c}{s}": T("dark_rock", q[i], 420, 1024, (.3, .03), contrast=.55, glow=g) for c, q in GEM.items() for i, (s, g) in enumerate((("", .55), ("_deep", .4), ("_pale", .75)))})
STYLES = {"MINE HALL": dict(floor="mine_earth", wall="mine_rock_red", ceiling="mine_rock_red"), "BIG SHAFT": dict(floor="flagstone", wall="mine_rock", ceiling="mine_rock"), "DROPPER": dict(wall="mine_rock"), "CRYSTAL CAVE": dict(floor="mine_rock_sea", step="planks_old", wall="mine_rock_sea", ceiling="mine_rock_sea", plain=True), "STONE SLIDES": dict(floor="mine_rock_wet", wall="mine_rock_wet", ceiling="mine_rock_wet", plain=True),
    "ENGINE SHED": dict(floor="cobble", wall="brick", ceiling="corrugated", plain=True), "GEM CATHEDRAL": dict(floor="flagstone", wall="mine_rock_pale", ceiling="mine_rock_pale", plain=True), "OLD TUNNEL": dict(floor="flagstone", step="flagstone", wall="mine_rock_red", ceiling="mine_rock_red", plain=True), "MINE LIFT": dict(wall="mine_rock_red", ceiling="mine_rock_red", plain=True)}
LIT = {"MINE HALL", "BIG SHAFT", "DROPPER", "CRYSTAL CAVE", "STONE SLIDES", "ENGINE SHED", "GEM CATHEDRAL", "OLD TUNNEL", "MINE LIFT"}
WARM, SEA, VIOLET, AMBER, COOL = "255 226 186", "150 255 234", "204 168 255", "255 196 124", "206 244 240"; GLOW = dict(sea=SEA, violet=VIOLET, amber=AMBER); W = "planks_old"
# ================================================================ rock
TAB = np.random.default_rng(7).random((32, 32, 32)); fade = lambda t: t * t * (3 - 2 * t); clamp = lambda v, a=0., b=1.: max(a, min(b, v)); ramp = lambda v, a, b: fade(clamp((v - a) / (b - a)))
def noise(x, y, z, s, seed=0):
    """soft noise 0 to 1, lumps of the size s, the same at the same place of the map: two rock faces that meet fit"""
    p = (x / s + seed * 3.71 + 900, y / s + seed * 1.37 + 900, z / s + seed * 5.13 + 900); i = [int(v) for v in p]; f = [fade(v - j) for v, j in zip(p, i)]; r = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): r += TAB[(i[0] + a) % 32, (i[1] + b) % 32, (i[2] + c) % 32] * (f[0] if a else 1 - f[0]) * (f[1] if b else 1 - f[1]) * (f[2] if c else 1 - f[2])
    return r
def lumps(x, y, z, big):
    """0 to 1: big bulges, broken into flat layers with sharp edges"""
    v = .5 * noise(x, y, z, big) + .32 * noise(x, y, z * 1.6, big * .45, 1) + .18 * noise(x, y, z * 1.6, big * .2, 2); v = clamp((v - .5) * 1.7 + .5); q = v * 5; return (.45 * v + .55 * (int(q) + ramp(q - int(q), .25, .75)) / 5)
def cuts(a, b, at, cell):
    """corners of a grid from a to b that hit all the heights or places `at`"""
    P = sorted({a, b, *[v for v in at if a + 2 < v < b - 2]}); out = [a]
    for p, q in zip(P, P[1:]): n = max(1, round((q - p) / cell)); out += [p + (q - p) * i / n for i in range(1, n + 1)]
    return out, set(P)
def skin(k, G, B, UV, keep, mat, top=None, smooth=None, size=20, solid=False):
    """a rough sheet from a grid of points G, closed by the grid B behind it (never seen). top = second material for the faces that look up"""
    n, m = len(G), len(G[0]); w, h = k.units(mat); M = [mat, NODRAW] + ([top] if top else [])
    def tri(p, t):
        e, f = [tuple(b - a for a, b in zip(p[0], q)) for q in p[1:]]; nn = cross(e, f); l = math.sqrt(dot(nn, nn)) or 1; nn = tuple(v / l for v in nn); g = cross(f, nn), cross(nn, e); d = dot(e, g[0]) or 1; u = []
        for c in (0, 1): a, b = (t[1][c] - t[0][c]) / d, (t[2][c] - t[0][c]) / d; v = tuple(a * x + b * y for x, y in zip(*g)); u.append((*v, t[0][c] - dot(v, p[0])))
        return nn, (u[0], u[1], w, h)
    e, f, o = (tuple(y - x for x, y in zip(B[0][0], q)) for q in (B[1][0], B[0][1], G[0][0])); flip = dot(cross(e, f), o) < 0; way = lambda p: p[::-1] if flip else p        # the same turn for all, also where the rock leans over
    for a in range(0, n - 1, size):
        for b in range(0, m - 1, size):
            todo = [{(i, j) for i in range(a, min(n - 1, a + size)) for j in range(b, min(m - 1, b + size)) if keep(i, j)}]
            while todo:
              C = todo.pop(); F = []
              for i, j in C:
                  c = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
                  for t in (((0, 1, 2), (0, 2, 3)) if (i + j) % 2 else ((0, 1, 3), (1, 2, 3))):
                      q = way([c[x] for x in t]); p = [G[x][y] for x, y in q]; nn, uv = tri(p, [UV[x][y] for x, y in q]); F.append((nn, p, 2 if top and nn[2] > .5 else 0, uv)); p = [B[x][y] for x, y in q[::-1]]; F.append((normal(p), p, 1))
                  for (p, q), o in (((c[0], c[1]), (i, j - 1)), ((c[1], c[2]), (i + 1, j)), ((c[2], c[3]), (i, j + 1)), ((c[3], c[0]), (i - 1, j))):
                      if o in C: continue
                      r = way([G[q[0]][q[1]], G[p[0]][p[1]], B[p[0]][p[1]], B[q[0]][q[1]]]); F.append((normal(r), r, 0 if 0 <= o[0] < n - 1 and 0 <= o[1] < m - 1 and not keep(*o) else 1))
              try: k.mesh(F, M, solid, smooth, .005) if F else None
              except ValueError as e:        # two corners fell together: cut it and try again
                if len(C) < 2: print("skin:", e, G[a][b]); continue
                c = 0 if len({q[0] for q in C}) > 1 else 1; q = sorted({x[c] for x in C}); q = q[len(q) // 2]; todo += [{x for x in C if x[c] < q}, {x for x in C if x[c] >= q}]
def cliff(k, f, L, z0, z1, depth, cell, mat, holes=(), top=None, smooth=None, solid=False, stop=0):
    """a rock face on a wall. depth(s, z) = how far it stands out. holes = [(s0, s1, low, high)]. solid = it stops people itself, stop = an invisible smooth wall as thick as the rock is at the shoulders, so that nobody gets caught on it"""
    S, s_ = cuts(0, L, [v for h in holes for v in h[:2]], cell); Z, z_ = cuts(z0, z1, [v for h in holes for v in h[2:]], cell); G, B, U = [], [], []
    for i, s in enumerate(S):
        g, u, run = [], [], 0
        for j, z in enumerate(Z):
            x, y, _ = k.on(f, s, 0, z); free = s not in s_ and 0 < i < len(S) - 1, z not in z_; a = s + (noise(x, y, z, 90, 5) - .5) * cell * .7 * free[0]; b = z + (noise(x, y, z, 90, 6) - .5) * cell * .7 * free[1]; d = max(.6, depth(s, z)); d = min(d, 7) if any(h[0] - 90 <= s <= h[1] + 90 and h[3] - 60 <= z <= h[3] + 90 for h in holes) else d; d = min(d, 5) if any(h[0] - 1 <= s <= h[1] + 1 and h[2] - 1 <= z <= h[3] + 1 for h in holes) else d; p = k.on(f, a, d, b); run += math.dist(p, g[-1]) if g else 0; g.append(p); u.append((a, -run))
        G.append(g); U.append(u); B.append([k.on(f, s, 0, z) for z in Z])
    skin(k, G, B, U, lambda i, j: 0 <= i < len(S) - 1 and 0 <= j < len(Z) - 1 and not any(h[0] <= (S[i] + S[i + 1]) / 2 <= h[1] and h[2] <= (Z[j] + Z[j + 1]) / 2 <= h[3] for h in holes), mat, top, smooth, solid=solid)
    if stop: [clip(k, f, a, b, stop, z0) for a, b in zip([0, *[h[1] + 16 for h in holes]], [*[h[0] - 16 for h in holes], L]) if b - a > 1]
def sky(k, area, z, drop, cell, mat, holes=(), smooth=None):
    """a rough ceiling. drop(x, y) = how far it hangs down. area = shapely shape, holes = [(x0, y0, x1, y1)]"""
    x0, y0, x1, y1 = area.bounds; X, x_ = cuts(x0, x1, [v for h in holes for v in h[::2]], cell); Y, y_ = cuts(y0, y1, [v for h in holes for v in h[1::2]], cell)
    G = [[(x, y, z - max(.6, drop(x, y))) if not any(h[0] - 1 <= x <= h[2] + 1 and h[1] - 1 <= y <= h[3] + 1 for h in holes) else (x, y, z - 2) for y in Y] for x in X]; B = [[(x, y, z) for y in Y] for x in X]
    skin(k, G, B, [[(x, y) for y in Y] for x in X], lambda i, j: 0 <= i < len(X) - 1 and 0 <= j < len(Y) - 1 and area.intersects(rect(X[i], Y[j], X[i + 1], Y[j + 1]).buffer(-1)) and not any(h[0] <= (X[i] + X[i + 1]) / 2 <= h[2] and h[1] <= (Y[j] + Y[j + 1]) / 2 <= h[3] for h in holes), mat, None, smooth)
def clip(k, f, a, b, d, z): k.plate(f, rect(a, z, b, z + 108), 0, d, CLIP, solid=True)
def holes_of(w): return [(h[0], h[1], h[2], h[3]) for h in w["holes"]]
BRIGHT = dict(hall=5.5, shaft=3., dropper=1.7, crystals=4., slides=5., shed=2.6, cathedral=1.8, tunnel=3., lift=3.); NOW = [1.]        # people must see each other everywhere
def light(k, x, y, z, lumens, reach, color): k.lamp(x, y, z, lumens * NOW[0], reach, color)
# ================================================================ timber, rails, doors, lamps
def bar(k, a, b, w, h, mat=W):
    """a beam between two points, w wide, h high, the grain runs along it"""
    d = unit(tuple(q - p for p, q in zip(a, b))); s = unit(cross(d, (0, 0, 1) if abs(d[2]) < .95 else (1, 0, 0))); u = cross(s, d); P = lambda e, i, j: tuple(e[c] + s[c] * i * w / 2 + u[c] * j * h / 2 for c in range(3)); F = []
    for n, q in ((s, [(a, 1, -1), (b, 1, -1), (b, 1, 1), (a, 1, 1)]), (tuple(-v for v in s), [(a, -1, -1), (b, -1, -1), (b, -1, 1), (a, -1, 1)]), (u, [(a, -1, 1), (b, -1, 1), (b, 1, 1), (a, 1, 1)]), (tuple(-v for v in u), [(a, -1, -1), (b, -1, -1), (b, 1, -1), (a, 1, -1)]), (d, [(b, -1, -1), (b, 1, -1), (b, 1, 1), (b, -1, 1)]), (tuple(-v for v in d), [(a, -1, -1), (a, 1, -1), (a, 1, 1), (a, -1, 1)])): F.append((n, [P(*c) for c in q], 0, k.uv(n, mat, a, grain=d if n not in (d,) else None)))
    return k.mesh(F, [mat])
def track(k, a, b, z, ends=()):
    """rails along x or y, 28 wide, 3 high (everybody walks over them), sleepers flat in the earth"""
    ax = abs(b[0] - a[0]) > abs(b[1] - a[1]); (x0, y0), (x1, y1) = (min(a[0], b[0]), min(a[1], b[1])), (max(a[0], b[0]), max(a[1], b[1])); n = max(1, round(max(x1 - x0, y1 - y0) / 30)); S = []
    for i in range(n): t = (i + .5) / n; c = (x0 + (x1 - x0) * t, y0 + (y1 - y0) * t); S.append(((c[0] - (5 if ax else 23), c[1] - (23 if ax else 5), z - .5), (c[0] + (5 if ax else 23), c[1] + (23 if ax else 5), z + 2.1)))
    k.many(S, "planks_dark"); [k.box((x0 - (0 if ax else -s * 14 + 1.2), y0 + (s * 14 - 1.2 if ax else 0), z + 2), (x1 + (0 if ax else s * 14 + 1.2), y1 + (s * 14 + 1.2 if ax else 0), z + 4.4), "steel") for s in (-1, 1)]
def bend(k, c, r, a0, a1, z):
    """rails around a corner"""
    for s in (-1, 1): k.sweep([(*p, z + 2) for p in arc(*c, r + s * 14, a0, a1, 18)], [(-1.2, 0), (1.2, 0), (1.2, 2.4), (-1.2, 2.4)], "steel")
    n = max(2, round(r * math.radians(abs(a1 - a0)) / 30))
    for i in range(n): a = math.radians(a0 + (a1 - a0) * (i + .5) / n); x, y = c[0] + r * math.cos(a), c[1] + r * math.sin(a); k.box((x - 23, y - 5, z - .5), (x + 23, y + 5, z + 2.1), "planks_dark", yaw=math.degrees(a))
def portal(k, f, a, b, z, h, words="", deep=9):
    """timber frame around an opening on a wall, nothing of it stands in the way. words on a board above it"""
    for s, t in ((a - 16, a + .5), (b - .5, b + 16)): k.box_on(f, s, t, -1, deep, z, z + h + .6, W)
    if deep > 14: [k.plate(f, rect(s, z, t, z + 108), 0, deep - .5, CLIP, solid=True) for s, t in ((a - 15, a - .5), (b + .5, b + 15))]
    k.box_on(f, a - 31.5, b + 31.5, -1, deep + 3, z + h - .7, z + h + 17, W); m = (a + b) / 2
    for s in (-1, 1): p, q = k.on(f, m + s * ((b - a) / 2 + 8), deep + 1, z + h - 46), k.on(f, m + s * ((b - a) / 2 + 26), deep + 1, z + h + 2); bar(k, p, q, 5, 7)
    if words: l = len(words) * 11 + 26; k.box_on(f, m - l / 2, m + l / 2, 2, deep + 1.5, z + h + 16.5, z + h + 50, "planks_dark"); g = math.degrees(math.atan2(f[2], -f[3])); k.text(words, *k.on(f, m, deep + 2.4, z + h + 33), round(g) % 360, 34)
def lantern(k, x, y, z, face, lm=900, reach=700, color=WARM):
    """on a wall or a post, face = the way it looks"""
    a = math.radians(face); k.prop("mi_mine_lantern", x, y, z, face); light(k, x + 27 * math.cos(a), y + 27 * math.sin(a), z, lm, reach, color)
def on_wall(k, f, s, d, z, lm=900, reach=700, color=WARM): x, y, _ = k.on(f, s, d, z); lantern(k, x, y, z, round(math.degrees(math.atan2(f[2], -f[3]))) % 360, lm, reach, color)
def pendant(k, x, y, z, lm=6000, reach=1500, size=1., color=WARM): k.prop("mi_mine_lamp", x, y, z, 0, size); light(k, x, y, z - 72 * size, lm, reach, color)
def gem(k, kind, color, x, y, z, yaw=0, size=1., tilt=(0, 0), **q): return k.prop(f"mi_mine_{kind}_{color}", x, y, z, yaw, size, tilt=tilt, **q)
def low(z, z0=F0): return ramp(z, z0 + 90, z0 + 210)        # rock stays flat where shoulders are: the gray wall is what people bump into
# ================================================================ the rooms
def hall(k):
    """MINE HALL. The lift brings the guests, the stones go up. The one thing: the lift tower with its great wheel, pulled by the steam winch"""
    Z = F0; cx = -1000
    for w in k.walls("MINE HALL"):
        f = w["f"]; H = holes_of(w); cliff(k, f, w["length"], Z, -1000, lambda s, z: 4 + 9 * lumps(*k.on(f, s, 0, z), 130) + low(z) * (74 * lumps(*k.on(f, s, 0, z), 260) + 60 * ramp(z, -1180, -1000)), 62, "mine_rock_red", H, stop=13)
        for h in H: x, y, _ = k.on(f, (h[0] + h[1]) / 2, 0, 0); portal(k, f, h[0], h[1], Z, 140, "CRYSTAL CAVE" if x > -310 else "BIG SHAFT" if x < -1690 else "ENGINE SHED" if y > 0 else "STONE SLIDES")
    sky(k, rect(-1700, -700, -300, 700), -1000, lambda x, y: 16 + 46 * lumps(x, y, 0, 240), 88, "mine_rock_red", [(LX - 80, LY - 80, LX + 80, LY + 80)])
    for y in (-540, -190, 190, 540): k.prop("mi_mine_truss", cx, y, Z); [k.box((cx + s * 676, y - 13, Z), (cx + s * 700, y + 13, Z + 378), CLIP, solid=True) for s in (-1, 1)]
    for x, y in ((-650, 190), (-1350, 190), (-650, -190), (-1000, -540)): pendant(k, x, y, Z + 380.5, 7000, 1500)
    # the tower: four posts beside the shaft, open below 122
    R = "mine_iron_red"; c = 88
    for sx in (-1, 1):
        for sy in (-1, 1): x, y = LX + sx * c, LY + sy * c; k.box((x - 5, y - 5, Z), (x + 5, y + 5, -998), R, .8, solid=True); k.box((x - 9, y - 9, Z), (x + 9, y + 9, Z + 3), "iron", .4)
    for h in (126, 250, 374, 484):
        for s in (-1, 1): k.box((LX - c + 4.5, LY + s * c - 3, Z + h), (LX + c - 4.5, LY + s * c + 3, Z + h + 9), R, .6); k.box((LX + s * c - 3, LY - c + 4.5, Z + h), (LX + s * c + 3, LY + c - 4.5, Z + h + 9), R, .6)
    for lo, hi in ((135, 250), (259, 374), (383, 484)):
        for s in (-1, 1):
            for t in (-1, 1): bar(k, (LX - t * (c - 4), LY + s * (c + t), Z + lo), (LX + t * (c - 4), LY + s * (c + t), Z + hi), 1.6, 5, R); bar(k, (LX + s * (c + t), LY - t * (c - 4), Z + lo), (LX + s * (c + t), LY + t * (c - 4), Z + hi), 1.6, 5, R)
    lantern(k, LX + c + 5, LY + c, Z + 112, 0, 1500, 700)
    # the wheel hangs beside it. One rope comes from the winch, the other goes up through the rock
    X, Y, V = LX - 182, LY, -1116; k.prop("mi_mine_wheel", X, Y, V); [k.box((X - 6, Y + s * 22 - 3, V - 12), (X + 6, Y + s * 22 + 3, -1004), "iron", .6) for s in (-1, 1)]; k.prop("mi_mine_winch", -1600, LY, Z); dx, dz = X + 1600, V - (Z + 38); l = math.hypot(dx, dz); a = math.atan2(dz, dx) - math.acos(-(94 - 20) / l); n = (math.cos(a), math.sin(a))
    k.tube([(-1600 + 20 * n[0], Y, Z + 38 + 20 * n[1]), (X + 94 * n[0], Y, V + 94 * n[1]), *[(X + 94 * math.cos(b), Y, V + 94 * math.sin(b)) for b in np.linspace(a, 0, 8)[1:]], (X + 94, Y, -1002)], 1.4, "mine_rope", 8)
    # rails: a cross with a turning plate, and the siding with the last loads
    k.cyl(cx, 0, Z - 2, Z + 1.6, 78, "plate", 32); k.lathe(cx, 0, Z + 1.5, [(70, 0), (70, .9), (66, .9)], "iron", 32); [k.box((cx - 70, s * 14 - 1.2, Z + 2), (cx + 70, s * 14 + 1.2, Z + 4.4), "steel") for s in (-1, 1)]
    track(k, (-1800, 0), (cx - 78, 0), Z); track(k, (cx + 78, 0), (214, 0), Z); track(k, (cx, 78), (cx, 1010), Z); track(k, (cx, -1896), (cx, -78), Z); bend(k, (-800, 360), 360, -90, 0, Z); track(k, (-440, 360), (-440, 676), Z)
    [k.prop("mi_mine_cart", -440, y, Z + 3.9, 90) for y in (502, 570.5, 639)]; k.box((-470, 676, Z), (-410, 694, Z + 34), W, 1, solid=True)
    # where the stones were sorted: bench at the north wall, the finest on black cloth, two glasses still there
    x0, x1, y0, y1 = -1610, -1400, 646, 690; k.box((x0, y0, Z + 31), (x1, y1, Z + 35), W, .6, solid=True); [k.box((x, y, Z), (x + 7, y + 7, Z + 31.5), W, .6) for x in (x0 + 6, x1 - 13) for y in (y0 + 3, y1 - 10)]; k.box((x0 + 8, y0 + 6, Z + 9), (x1 - 8, y1 - 6, Z + 11.5), W, .4); k.box((x0 + 40, y0 + 4, Z + 34.9), (x0 + 120, y1 - 6, Z + 35.5), "velvet_wine")
    for i, c_ in enumerate(("sea", "violet", "amber")): gem(k, "gems", c_, x0 + 55 + 26 * i, y0 + 22, Z + 35.4, 40 * i, .16)
    k.prop("h_lamp_desk", x0 + 20, y0 + 20, Z + 35, 250); k.prop("brass_goblets", x1 - 40, y0 + 18, Z + 35, 20); k.prop("wooden_crate_02", x1 + 34, 676, Z, 90); k.prop("wooden_crate_01", x1 + 32, 677, Z + 18.2, 96); k.prop("wooden_stool_01", x0 + 92, y0 - 16, Z, 90); k.prop("Barrel_01", x0 - 26, 672, Z)
def shaft(k):
    """BIG SHAFT. Nobody ever heard a stone hit the ground. The one thing: the square hole, 5600 deep, under a roof of beams like an umbrella"""
    Z, R, cx = F0, 640, -2400; rim = lambda a: R * math.cos(math.radians(5.625)) / math.cos(math.radians((a % 11.25) - 5.625)) - .5; far = 2 * math.pi * R; gap = [(-8.1, 8.1, Z, Z + 140), (171.9, 188.1, Z, Z + 140), (217.9, 231.4, Z, -1150)]
    A, _ = cuts(-16.875, 343.125, [v for g in gap for v in g[:2]], 5.625); V, v_ = cuts(Z, -1150, [Z + 140], 58); G, B, U = [], [], []
    for a in A:
        r = math.radians(a); c, s = math.cos(r), math.sin(r); g, u = [], []
        for z in V: q = any(h[0] - .1 <= a <= h[1] + .1 and z <= h[3] + 1 for h in gap); x, y = cx + R * c, R * s; d = 1 if q else 3 + 9 * lumps(x, y, z, 130) + low(z) * 62 * lumps(x, y, z, 240); g.append((cx + (rim(a) - d) * c, (rim(a) - d) * s, z)); u.append((a / 360 * far, -z))
        G.append(g); U.append(u); B.append([(cx + rim(a) * c, rim(a) * s, z) for z in V])
    G[-1], B[-1] = G[0], B[0]; skin(k, G, B, U, lambda i, j: 0 <= i < len(A) - 1 and 0 <= j < len(V) - 1 and not any(h[0] < (A[i] + A[i + 1]) / 2 < h[1] and (V[j] + V[j + 1]) / 2 < h[3] for h in gap), "mine_rock")
    for a in np.arange(0, 360, 11.25):        # the smooth wall before the rock
        if not any(g[0] < a + 11 and g[1] > a + .2 or g[0] < a - 349 for g in gap): p, q = [(cx + (R - .3) * math.cos(math.radians(v)), (R - .3) * math.sin(math.radians(v))) for v in (a, a + 11.25)]; l = math.dist(p, q); clip(k, (*p, (q[0] - p[0]) / l, (q[1] - p[1]) / l), 1, l - 1, 11, Z)
    sky(k, Point(cx, 0).buffer(R), -1150, lambda x, y: 8 + 16 * lumps(x, y, 0, 200), 107, "mine_rock")
    for i in range(16): a = 11.25 + 22.5 * i; r = math.radians(a); k.prop("mi_mine_rib", cx + 634 * math.cos(r), 634 * math.sin(r), Z, a + 180); k.box((cx + 626 * math.cos(r) - 10, 626 * math.sin(r) - 10, Z), (cx + 626 * math.cos(r) + 10, 626 * math.sin(r) + 10, Z + 300), CLIP, yaw=a, solid=True)
    k.cyl(cx, 0, -1186, -1150, 74, W, 16, 2); k.cyl(cx, 0, -1190, -1185, 78, "iron", 16, 1); pendant(k, cx, 0, -1190, 14000, 1500, 1.5)
    for s, n in ((1, "MINE HALL"), (-1, "GEM CATHEDRAL")):
        f = (cx + s * 634, -s * 130, 0, s); portal(k, f, 40, 220, Z, 140, n, 20); q = (11.25 if s > 0 else 191.25); lantern(k, cx + 618.6 * math.cos(math.radians(q)), 618.6 * math.sin(math.radians(q)), Z + 104, q + 180, 1500, 700)
    # the edge of the hole: a flat iron band, yellow stone before it, so that everybody sees where the floor ends
    hole = rect(-2780, -380, -2020, 380); ring = lambda a, b: hole.buffer(b, join_style=2).difference(hole.buffer(a, join_style=2)); stair = rect(-2902, -460, -2798, -206); k.floor(ring(.5, 12).difference(stair), Z, "iron", up=2); k.floor(ring(12, 44).difference(stair), Z, "ochre", up=1.6); k.floor(ring(44, 52).difference(stair), Z, "iron", up=2)
def dropper(k):
    """DROPPER. Rings of light lead down, first warm like the lamps, then sea green, violet and amber: the stones are near"""
    x0, y0, x1, y1 = -2780, -380, -2020, 380; top, low_ = F0, -7100; W4 = [(x0, y0, 1, 0), (x1, y0, 0, 1), (x1, y1, -1, 0), (x0, y1, 0, -1)]; glow = [("lit", WARM)] * 3 + [("mine_gem_sea_pale", SEA)] * 2 + [("mine_gem_violet_pale", VIOLET)] * 2 + [("mine_gem_amber_pale", AMBER)] * 2
    for i, f in enumerate(W4): cliff(k, f, 760, low_, top - 1, lambda s, z: 1.5 + 6 * lumps(*k.on(f, s, 0, z), 300) * (z < top - 20), 152, "mine_rock")
    for x, y in ((x0, y0), (x1 - 13, y0), (x1 - 13, y1 - 13), (x0, y1 - 13)): k.box((x + .2, y + .2, low_), (x + 12.8, y + 12.8, top - .5), W)
    for n, (m, c) in enumerate(glow):
        z = -2050 - 600 * n
        for a, d, lo, hi, mat in ((12.6, 12.4, 0, 22, W), (14, 9, -7, .5, m), (12.6, 11, -15, -6.5, "iron")): k.many([tuple(zip(*map(sorted, zip(k.on(f, a, .5, z + lo), k.on(f, 760 - a, d, z + hi))))) for f in W4], mat)
        light(k, *k.on(W4[n % 4], 380, 34, z - 4), 11000, 1300, c)
    k.floor((x0, y0, x1, y1), low_, "mine_gem_violet_deep", up=6); [gem(k, "gem", "violet" if i % 2 else "amber", x, y, low_ + 5, 70 * i, .55) for i, (x, y) in enumerate(((-2690, -290), (-2110, -290), (-2110, 290), (-2690, 290)))]
def crystals(k):
    """CRYSTAL CAVE, the one thing of the whole underground: a cut geode as big as a house in the east wall, fans of crystals along the sides, dark water that doubles them"""
    Z, top = -1700, -700; cy, cz = 0, -1180; ell = lambda x, z: math.hypot(x / 760, z / 400)
    for w in k.walls("CRYSTAL CAVE"):
        f, L = w["f"], w["length"]; x, y = f[0] + f[2] * L / 2, f[1] + f[3] * L / 2; side = "E" if x > 2690 else "W" if x < 10 else "N"
        def depth(s, z):
            p = k.on(f, s, 0, z); v = lumps(*p, 420)
            if side == "E": e = ell(p[1] - cy, z - cz); return 2 + 27 * v * ramp(e, 1.02, 1.12) + 150 * ramp(z, -860, -700) * ramp(e, 1.1, 1.3)
            if side == "W": q = ramp(abs(p[1]), 300, 420) if z < -1290 else 1; return 4 + 8 * v + q * 90 * v * ramp(z, Z + 90, Z + 260) + 130 * ramp(z, -960, -700)
            return 6 + 8 * v + ramp(z, Z + 90, Z + 240) * 120 * v + 240 * ramp(z, -1000, -700)
        cliff(k, f, L, Z, top, depth, 118, "mine_rock_sea", holes_of(w), solid="default"); [portal(k, f, h[0], h[1], F0, 140, "MINE HALL") for h in holes_of(w)]
    edge = lambda x, y: min(x, 2700 - x, 1400 - abs(y)); drop = lambda x, y: 8 + 62 * lumps(x, y, 0, 420) + 130 * ramp(-edge(x, y), -170, 0); sky(k, rect(0, -1400, 2700, 1400), top, drop, 150, "mine_rock_sea")
    # the geode: bands of agate, each a little deeper in the wall than the one around it
    f = next(w["f"] for w in k.walls("CRYSTAL CAVE") if w["f"][0] > 2690); s0 = lambda y: (y - f[1]) * f[3]; sh = lambda q: Polygon([(s0(cy) + 760 * q * (1 + .1 * (noise(9 * math.cos(a), 9 * math.sin(a), 0, 4, 3) - .5) + .035 * (1 - q) * math.sin(9 * a)) * math.cos(a), cz + 400 * q * (1 + .1 * (noise(9 * math.cos(a), 9 * math.sin(a), 0, 4, 3) - .5) + .035 * (1 - q) * math.sin(9 * a)) * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 73)[:-1]])
    Q = [(1.1, "mine_rock_pale"), (1., "mine_gem_amber_deep"), (.985, "mine_rock_pale"), (.95, "mine_gem_sea_deep"), (.9, "mine_gem_sea"), (.84, "mine_gem_sea_pale"), (.82, "mine_gem_sea_deep"), (.78, "mine_gem_violet_pale"), (.74, "mine_gem_violet"), (.6, "mine_gem_violet_deep")]
    for i, (q, m) in enumerate(Q): p = sh(q); k.plate(f, p.difference(sh(Q[i + 1][0]).buffer(-3)) if i + 1 < len(Q) else p, .2, 29 - 2.6 * i, m)
    R = k.R
    for i in range(34): a = 2.4 * i; q = .68 * math.sqrt((i + .5) / 34); gem(k, "gems", ("violet", "violet", "sea", "violet", "amber")[i % 5] if q > .3 else "amber", 2697, cy + 760 * q * math.cos(a), cz + 400 * q * math.sin(a), 180, R.uniform(.34, .5), (90, 0))
    for y in (-300, 300): light(k, 2668, y * .9, cz - 20, 14000, 2200, VIOLET if y < 0 else AMBER)
    # fans of crystals in the strips beside the place of the game
    for i, (x, s, c, q) in enumerate(((470, 1, "violet", .85), (1080, 1, "sea", 1.2), (1700, 1, "amber", .95), (2210, 1, "sea", .85), (430, -1, "sea", 1.), (1020, -1, "amber", .9), (1640, -1, "violet", 1.2), (2260, -1, "sea", .9))):
        gem(k, "fan", c, x, s * (1398 - 78 * q), Z, 0 if s < 0 else 180, q); light(k, x, s * (1398 - 78 * q - 54 * q - 12), Z + 170 * q, 12000, 1900, GLOW[c]) if i not in (3, 5) else None
    for x, y, c, q in ((66, 620, "amber", .6), (70, -560, "violet", .62), (2610, 1306, "violet", .85), (2610, -1306, "amber", .85), (760, 1330, "amber", .55), (2000, 1330, "violet", .5)): gem(k, "gem", c, x, y, Z, 37 * x, q)
    for x, y, c, q in ((620, 300, "sea", .9), (1400, -250, "amber", 1.), (2050, 420, "violet", .9), (1250, 800, "sea", .8), (1900, -760, "sea", .8), (700, -700, "violet", .8)): gem(k, "gems", c, x, y, top - drop(x, y) + 3, 50 * x, q, (180, 0))
    for x, y, c in ((800, 1310, "sea"), (1950, 1310, "violet"), (1330, -1310, "sea"), (2350, -1310, "amber")): gem(k, "fan", c, x, y, top - 90, 0, .55, (180, 0))
    light(k, 1400, -250, top - drop(1400, -250) - 118, 16000, 2200, AMBER)
    k.floor(rect(0, -1400, 2700, 1400).difference(rect(-1, -301, 221, 301)), Z, "water", up=3)
    # the platform: planks, a frame of timber in front, two lanterns at the door
    k.floor((0, -300, 220, 300), F0, "planks", up=1.5, turn=90); k.box((214, -299, F0 - 20), (226, -190.5, F0 + 1.2), W, .6); k.box((220.2, -189, F0 - 20), (228, 300, F0 + 1.4), W, .6)
    for y in (-186, -68, 60, 180, 292): k.box((220.2, y - 7, Z), (227, y + 7, F0 - 19), W, .6)
    for a, b in ((-68, 60), (60, 180), (180, 292)): bar(k, (224, a + 6, F0 - 150), (224, b - 6, F0 - 26), 5, 9); k.box((221, a + 7, F0 - 166), (227, b - 7, F0 - 154), W, .5)
    [lantern(k, 1, y, F0 + 112, 0, 3000, 900) for y in (-150, 150)]
def slides(k):
    """STONE SLIDES. The river of the mountain took this part back. The one thing: the great waterfall opposite the platform"""
    Z, top = -3400, -900; falls = {"S": (-1700, 760), "W": (-4300, 420), "E": (-4600, 340)}
    for w in k.walls("STONE SLIDES"):
        f, L = w["f"], w["length"]; x, y = f[0] + f[2] * L / 2, f[1] + f[3] * L / 2; side = "E" if x > 1190 else "W" if x < -5590 else "N" if y > -1510 else "S"
        def depth(s, z):
            p = k.on(f, s, 0, z); v = lumps(*p, 950); at = p[0] if side in "NS" else p[1]; d = 30 + 420 * v * (.45 + .55 * noise(*p, 260, 4)) + 360 * ramp(z, -1250, -900)
            if side == "N": q = ramp(max(abs(at + 1000) - 640, 0), 0, 260) if z > -1760 else 1; d = (6 + 6 * v) * (1 - q) + d * q
            if side in falls: c, b = falls[side]; d -= 130 * (1 - ramp(abs(at - c), b * .4, b * .75))
            return d
        cliff(k, f, L, Z, top, depth, 290, "mine_rock_wet", holes_of(w), "mine_moss", solid="default"); [portal(k, f, h[0], h[1], F0, 140, "MINE HALL") for h in holes_of(w)]
        if side in falls:        # three strands, each leaves the rock at another height
            c, b = falls[side]; m0 = abs(c - (f[0] if side == "S" else f[1]))
            for e, wide, lip in ((-.27, .34, -1250), (.1, .46, -1130), (.4, .2, -1420)):
                m = m0 + e * b; S = np.linspace(m - b * wide / 2, m + b * wide / 2, 9); V = [Z + 1, *np.linspace(Z + 160, lip, 13)]; G, B, U = [], [], []
                for i, s in enumerate(S):
                    q = math.sin(math.pi * i / 8); own = [max(depth(m + (s - m) * (.7 if z > -1900 else 1), v) for v in (z, z - 150)) for z in V]; g = [o + 6 + 34 * q + 60 * (1 - ramp(z, Z, Z + 700)) + 22 * noise(s, z * .2, 0, 60) if j < 13 else max(4, o - 50) for j, (o, z) in enumerate(zip(own, V))]; w_ = [(s - m) * (1 + .5 * (1 - ramp(z, Z, Z + 900)) - .25 * ramp(z, lip - 500, lip)) + m for z in V]
                    G.append([k.on(f, p, d, z) for p, d, z in zip(w_, g, V)]); B.append([k.on(f, p, max(1, d - 30 if j < 13 else d - 6), z) for j, (p, d, z) in enumerate(zip(w_, g, V))]); U.append([(-z * .6, p * 1.0) for p, z in zip(w_, V)])
                skin(k, G, B, U, lambda i, j: 0 <= i < 8 and 0 <= j < 13, "mine_fall", smooth=.5)
            for i in range(7): s = m0 + (i - 3) * b * .17; p = k.on(f, s, depth(s, Z) + 150 + 60 * noise(s, 0, 0, 40), Z); k.lathe(*p, [(100 + 30 * (i % 3), -3), (84, 26 + 9 * (i % 2)), (40, 44 + 8 * (i % 3)), (0, 50 + 8 * (i % 3))], "mine_foam", 9, .6, squash=.7, yaw=40 * i)
    eyes = ((-1700, -6900, 330), (-4000, -4300, 300)); drop = lambda x, y: 4 + (20 + 280 * lumps(x, y, 0, 900)) * ramp(min(math.hypot(x - a, y - b) - r for a, b, r in eyes), -40, 360); sky(k, rect(-5600, -7600, 1200, -1500), top, drop, 290, "mine_rock_wet")
    for a, b, r in eyes: k.slab(Polygon([(a + r * (.62 + .5 * noise(i, a, 0, 2)) * math.cos(i * math.pi / 9), b + r * (.62 + .5 * noise(i, a, 0, 2)) * math.sin(i * math.pi / 9)) for i in range(18)]), top - 12, top - 1, "mine_eye"); light(k, a, b, top - 40, 90000, 5200, COOL)        # the daylight falls in through two holes
    for x, y, c, q in ((-2500, -7180, "sea", 1.5), (-900, -7160, "sea", 1.2), (-5150, -4700, "violet", 1.3), (760, -5000, "amber", 1.3)): gem(k, "gem", c, x, y, Z, x, q); light(k, x + 40 * q, y + 18 * q, Z + 170 * q, 26000, 2800, GLOW[c])
    [lantern(k, x, -1501, F0 + 112, 270, 3000, 900) for x in (-1120, -880)]; k.box((-1600, -1908, F0 - 22), (-400, -1900.2, F0 + 1.4), W, .8); k.floor((-1600, -1900, -400, -1500), F0, "planks_old", up=1.5)
    for x in range(-1560, -400, 224): k.box((x - 8, -1907, F0 - 139), (x + 8, -1900.2, F0 - 21), W, .8); k.floor((-5600, -7600, 1200, -1500), Z, "water", up=3)
def shed(k):
    """ENGINE SHED. The last train of gems never left. The one thing: the locomotive, sea green and brass, at the north wall. Windows with lamps behind them, so that the workers forgot how deep they were"""
    Z, top = F0, -650
    for w in k.walls("ENGINE SHED"):
        f, L = w["f"], w["length"]; n = 6; b = L / n; H = holes_of(w); [portal(k, f, h[0], h[1], Z, 140, "MINE HALL", 10.5) for h in H]; k.box_on(f, 0, L, 0, 7, Z + 330, Z + 346, "granite"); k.box_on(f, 0, L, 0, 11, Z + 346, Z + 353, "granite"); k.box_on(f, 0, L, 0, 8, -770, -752, "granite")
        for lo, hi in ((Z, Z + 24),): [k.box_on(f, p, q, 0, 7, lo, hi, "granite") for p, q in ([(0, L)] if not H else [(0, H[0][0] - 16), (H[0][1] + 16, L)])]
        for i in range(n + 1): s = clamp(b * i, 20, L - 20); k.box_on(f, s - 20, s + 20, 0, 9, Z + 24, -770, "brick_dark"); k.box_on(f, s - 25, s + 25, 0, 14, Z + 322, Z + 358, "granite")
        for i in range(n):
            m = b * (i + .5); r = 88; z0, z1 = Z + 400, Z + 560; sh = lambda e: Polygon([(m - r - e, z0 - e), (m + r + e, z0 - e), *[(m + (r + e) * math.cos(a), z1 + (r + e) * math.sin(a)) for a in np.linspace(0, math.pi, 15)]]); g = unary_union([rect(m + x - 1.6, z0 - 4, m + x + 1.6, z1 + r) for x in (-58, -29, 0, 29, 58)] + [rect(m - r, z - 1.6, m + r, z + 1.6) for z in range(int(z0) + 40, int(z1) + 80, 40)]).intersection(sh(0)); k.plate(f, sh(0), .2, 1.6, "lit_soft"); k.plate(f, unary_union([g, sh(5).difference(sh(0).buffer(-4))]), 1.4, 5, "iron"); k.plate(f, sh(22).difference(sh(4)), 0, 7, "brick_dark"); k.box_on(f, m - r - 30, m + r + 30, 0, 12, z0 - 30, z0 - 20, "granite")
            if not (H and H[0][0] < m + 130 and H[0][1] > m - 130): sh = lambda e: Polygon([(m - 130 - e, Z + 24), (m + 130 + e, Z + 24), *[(m + (130 + e) * math.cos(a), Z + 170 + (130 + e) * math.sin(a)) for a in np.linspace(0, math.pi, 15)]]); k.plate(f, sh(16).difference(sh(0)), 0, 5, "brick_dark")
    for i in range(5): k.prop("mi_mine_steel", -1400, 1300 + 400 * i, -760)
    for x in (-2000, -800): [pendant(k, x, y, -760, 15000, 2200, 2.) for y in (1700, 2500)]
    # the train at the north wall
    y = 3212; k.floor((-2640, y - 62, -400, y + 62), Z, "granite", up=1.4); k.many([((x - 6, y - 52, Z - .5), (x + 6, y + 52, Z + 2.4)) for x in range(-2600, -400, 34)], "planks_dark"); [k.box((-2620, y + s * 38.4 - 1.8, Z + 2), (-420, y + s * 38.4 + 1.8, Z + 5), "steel") for s in (-1, 1)]; k.prop("mi_mine_loco", -1180, y, Z - 1.75, 0, 1.35); [k.prop("mi_mine_cart", -1452 - 172 * i, y, Z + 3.65, 180 * (i % 2), 2.7) for i in range(4)]; [lantern(k, x, 3299.6, Z + 230, 270, 4500, 1300) for x in (-1500, -880)]; track(k, (-1000, 1010), (-1000, 1236), Z)
def cathedral(k):
    """GEM CATHEDRAL. The miners cut it at night, for Santa Barbara. The one thing: the rose window of crystal above the altar, and the eye in the vault"""
    Z, top = F0, -600; x0, x1, h = -5750, -3150, 1300; vault = lambda y: -1060 + 430 * math.sqrt(max(0, 1 - (y / h) ** 2)); cz = -1010
    for w in k.walls("GEM CATHEDRAL"):
        f, L = w["f"], w["length"]; x = f[0] + f[2] * L / 2; side = "W" if x < x0 + 10 else "E" if x > x1 - 10 else "N"
        def depth(s, z):
            p = k.on(f, s, 0, z); v = lumps(*p, 320); q = 4 + 9 * v + low(z) * 90 * v
            return 2 + 4 * v + (q - 2) * ramp(math.hypot(p[1], z - cz), 350, 440) * (ramp(abs(p[1]), 560, 700) if z < cz else 1) if side == "W" else q
        cliff(k, f, L, Z, top if side != "N" else -1000, depth, 104, "mine_rock_pale", holes_of(w), stop=13); [portal(k, f, a, b, Z, 140, "BIG SHAFT") for a, b, *_ in holes_of(w)]
    sky(k, rect(x0, -h, x1, h), top, lambda x, y: -600 - vault(y) + 46 * lumps(x, y, 0, 300), 130, "mine_rock_pale")
    w = next(w for w in k.walls("GEM CATHEDRAL") if w["f"][0] < x0 + 10 and abs(w["f"][3]) > .5); f = w["f"]; s0 = abs(f[1]); S = rose(300); at = lambda q: shapely.affinity.translate(q, s0, cz); P = "mine_rock_pale"
    k.plate(f, at(S["stone"]), .3, 24, "ashlar"); k.sweep([k.on(f, s0 + 300 * math.cos(a), 0, cz + 300 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 49)[:-1]], [(-16, 0), (-16, 20), (-8, 31), (4, 31), (12, 24), (12, 0)], "ashlar", (1, 0, 0), closed=True)
    for n, m in (("even", "mine_gem_sea"), ("odd", "mine_gem_violet"), ("dots", "mine_gem_amber"), ("heart", "mine_gem_amber_pale"), ("ring", "mine_gem_sea_pale")): [k.plate(f, q, .3, 8, m) for q in [at(S[n].buffer(1.5))]]
    light(k, x0 + 34, 0, cz, 22000, 2600, "226 232 255")
    # columns cut out of the rock, ribs that cross in the vault
    X = [x0 + 130 + 468 * i for i in range(6)]; e = 1238; arch = lambda y: -1086 + 430 * math.sqrt(max(0, 1 - (y / (e + 1)) ** 2)); YS = [e * math.sin(a) for a in np.linspace(-math.pi / 2, math.pi / 2, 29)]
    for x in X:
        for s in (-1, 1): k.column(x, s * e, Z, -1076, 34, P, "ashlar", "ashlar", 12); k.cyl(x, s * e, Z + 1, -1100, 29, P, 8, solid=True)
        k.sweep([(x, y, arch(y)) for y in YS], [(-15, -15), (-4, -19), (4, -19), (15, -15), (15, 15), (-15, 15)][::1], "ashlar", (1, 0, 0), smooth=None)
    for a, b in zip(X, X[1:]):
        for s in (-1, 1): k.tube([(a + (b - a) * (.5 + s * y / e / 2), y, arch(y) + 3) for y in YS], 10, "ashlar", 6)
    mid = (X[2] + X[3]) / 2; k.lathe(mid, 0, -690, [(96, 0), (108, 5), (112, 18), (104, 46)], "ashlar", 24); k.cyl(mid, 0, -693, -689.4, 92, "mine_gem_sea_pale", 24); gem(k, "gem", "sea", mid, 0, -692, 20, .5, (180, 0)); light(k, mid, 0, -905, 26000, 2600, "236 246 255")
    # the altar: three low steps, a saint, pipes of basalt like an organ, candles that were lit last night
    for i in range(3): k.slab((x0 + .2, -300 + 44 * i, x0 + 250 - 44 * i, 300 - 44 * i), Z + 8 * i, Z + 8 * i + 8, "ashlar", solid=True)
    ax = x0 + 62; k.box((ax - 26, -26, Z + 24), (ax + 26, 26, Z + 88), "ashlar", 2, solid=True); k.box((ax - 31, -31, Z + 24), (ax + 31, 31, Z + 32), "ashlar", 1.5); k.box((ax - 31, -31, Z + 84), (ax + 31, 31, Z + 91), "ashlar", 1.5); k.prop("gothic_statue", ax, 0, Z + 91, 0, .95)
    for s in (-1, 1): gem(k, "gem", "amber", ax - 4, s * 118, Z + 24, 30 * s, .42); [k.lathe(x0 + 26, s * (338 + 41 * i), Z, [(23, 0), (21, 150 + 26 * i), (20, 190 + 52 * i - 6 * i * (i > 5)), (14, 200 + 52 * i - 6 * i * (i > 5))], "rock_dark", 6, .2, solid=True, yaw=30 + 7 * i) for i in range(8)]
    C = [(x0 + 130 + 11 * (i % 3), y) for i, y in enumerate(range(-190, 191, 20)) if abs(y) > 30]; H = [7 + 9 * noise(y, 0, 0, 3) for _, y in C]; k.many([((x - 1.6, y - 1.6, Z + 23.9), (x + 1.6, y + 1.6, Z + 24 + h)) for (x, y), h in zip(C, H)], "porcelain"); k.many([((x - .6, y - .6, Z + 24 + h), (x + .6, y + .6, Z + 27.5 + h)) for (x, y), h in zip(C, H)], "lit"); light(k, x0 + 146, 0, Z + 48, 5000, 900, AMBER)
    for i, (a, b) in enumerate(zip(X, X[1:])):
        for s in (-1, 1): c = ("sea", "violet", "amber")[(i + (s > 0)) % 3]; y = s * 1254; gem(k, "fan", c, (a + b) / 2, y, Z, 0 if s < 0 else 180, .5); light(k, (a + b) / 2, y - s * 42, Z + 130, 9000, 1100, GLOW[c]) if i in (1, 3) else None
    S = rose(860); g = lambda q, d=0: shapely.affinity.translate(q.buffer(d), mid, 0)
    for n, m in (("even", "marble_sea"), ("odd", "marble_black"), ("dots", "terracotta"), ("heart", "marble_sea"), ("ring", "marble_black")): k.floor(g(S[n]), Z, m, up=2)
    k.floor(g(S["stone"], -.5), Z, "flags", up=1.6)
def rose(R):
    """the shapes of the rose window, radius R around 0. The floor shows the same rose"""
    q = R / 300; disc = lambda r, x=0, y=0, n=12: Point(x, y).buffer(r * q, n); u = lambda r, a: (r * q * math.cos(a), r * q * math.sin(a)); pet = lambda a: Polygon([u(112, a), *[u(112 + 92 * t, a + s * .15 * math.sin(math.pi * .5 * t) ** .8) for s, t in ((-1, .25), (-1, .5), (-1, .75), (-1, 1))], *[u(204 + 48 * math.sin(b), a + .15 * math.cos(b) * -1) for b in np.linspace(0, math.pi, 11)[1:-1]], *[u(112 + 92 * t, a + .15 * math.sin(math.pi * .5 * t) ** .8) for t in (1, .75, .5, .25)]]).buffer(0)
    A = [2 * math.pi * i / 12 for i in range(12)]; S = dict(even=unary_union([pet(a) for a in A[::2]]), odd=unary_union([pet(a) for a in A[1::2]]), dots=unary_union([disc(11, *u(256, a + math.pi / 12)) for a in A]), heart=disc(44, n=8), ring=disc(96, n=16).difference(disc(58, n=16)).difference(unary_union([rect(-R, -4 * q, R, 4 * q), rect(-4 * q, -R, 4 * q, R)] + [shapely.affinity.rotate(rect(-R, -4 * q, R, 4 * q), 45 * i, origin=(0, 0)) for i in (1, 3)])))
    S["stone"] = disc(296, n=24).difference(unary_union(list(S.values()))); return S
def tunnel(k):
    """OLD TUNNEL. The way the miners went every morning, before there was a lift: timber frames, and a lamp where it gets dark"""
    n = 118; h = 940 / n
    for i in range(5, 100, 10): k.prop("mi_mine_set", -2850, -1860 + 14 * i + 7, -560 - h * (i + 1), 0)
    [lantern(k, -2899.8, -1860 + 14 * i + 7, -560 - h * (i + 1) + 112, 0, 1400, 800) for i in (10, 30, 50, 70, 90)]
    for x in (-2886, -2740, -2596): [k.box((x - 5, y, -560), (x + 5, y + 6, -442), W, .7) for y in (-1959.8, -1866.2)]; k.box((x - 6, -1959.8, -442.5), (x + 6, -1860.2, -430.2), W, .8)
    [lantern(k, -1089.8, y, F0 + 108, 0, 2000, 800) for y in (-880, -1320)]        # the way to the slides
    lantern(k, -2680, -1959.8, -462, 90, 2000, 600)
def lift(k):
    """the shaft of the lift: iron rings, rails for the cabin, lamps flat in the wall"""
    z0, z1 = -1000, -480; W4 = [(LX - 80, LY - 80, 1, 0), (LX + 80, LY - 80, 0, 1), (LX + 80, LY + 80, -1, 0), (LX - 80, LY + 80, 0, -1)]
    for i, f in enumerate(W4):
        for z in range(z0 + 30, z1 - 20, 120): k.box_on(f, 2, 158, .2, 1.8, z, z + 8, "iron")
        if i in (0, 3): [k.box_on(f, s - 2.5, s + 2.5, .2, 2.4, z0 + 2, z1, "steel") for s in (62, 98)]
    for z in (-620, -860): k.box_on(W4[0], 72, 88, .2, 2, z - 20, z + 20, "lit"); light(k, LX, LY - 58, z, 2500, 700, WARM)
def cabin(k):
    """RIDES lift: a cage of iron and brass, open to the gate (north) and to the hall (east)"""
    Z = -480; R = "mine_iron_sea"; B = "brass_old"; c = 73
    for sx in (-1, 1):
        for sy in (-1, 1): k.box((LX + sx * c - 2.5, LY + sy * c - 2.5, Z), (LX + sx * c + 2.5, LY + sy * c + 2.5, Z + 114), R, .4); k.ball(LX + sx * c, LY + sy * c, Z + 126, 4, B, 10, 6)
    k.slab(rect(LX - 76.5, LY - 76.5, LX + 76.5, LY + 76.5), Z + 113.5, Z + 118, R); k.slab(rect(LX - 70, LY - 70, LX + 70, LY + 70), Z + 117.5, Z + 123, B); k.lathe(LX, LY, Z + 122.5, [(62, 0), (52, 9), (30, 16), (8, 20), (5, 26), (0, 27)], R, 20); k.cyl(LX, LY, Z + 110.5, Z + 114, 13, B, 18, 1); k.ball(LX, LY, Z + 108, 7, "lit", 12, 6)
    k.many([((LX + x - .8, LY - c - .8, Z + .2), (LX + x + .8, LY - c + .8, Z + 113.6)) for x in range(-63, 64, 9)], R); k.many([((LX - c - .8, LY + y - .8, Z + .2), (LX - c + .8, LY + y + .8, Z + 35)) for y in range(-63, 64, 9)], R)
    for z, m in ((34, B), (62, R)): k.box((LX - c + 2, LY - c - 1.6, Z + z), (LX + c - 2, LY - c + 1.6, Z + z + 3), m, .4)
    k.box((LX - c - 1.6, LY - c + 2, Z + 34), (LX - c + 1.6, LY + c - 2, Z + 37), B, .4)
    for s, (ax, ay) in (((0, 1), (1, 0)), ((1, 0), (0, 1))): k.box((LX + s[0] * c - (1 if s[0] else c - 2), LY + s[1] * c - (1 if s[1] else c - 2), Z + 102), (LX + s[0] * c + (1 if s[0] else c - 2), LY + s[1] * c + (1 if s[1] else c - 2), Z + 114), R, .3)
FINE = ["mine_rock_pale and mine_gem", *[f"{g} and mine_rock_pale" for g in ("mine_gem_sea", "mine_gem_sea_pale", "mine_gem_violet", "mine_gem_amber", "mine_gem_amber_pale")],        # rose window: the rock behind it is at most 6 thick, the crystal front lies at 8. The check compares planes that are not quite parallel (distance to the far origin), so it sees them as one
    "mine_rock and planks_old", "mine_rock and iron", "mine_rock and lit", "mine_rock and mine_gem", "planks_old and mine_rock,", "iron and mine_rock,", "lit and mine_rock,", "mine_gem_sea_pale and mine_rock,", "mine_gem_violet_pale and mine_rock,", "mine_gem_amber_pale and mine_rock,",        # dropper, the same: rock at most 7.5 thick, rings of light 9 to 12.4
    "people run through mine_mine_set",        # the posts lean flat on the walls of the old tunnel: its whole width of 100 stays free on purpose
    "IN THE WALL: mine_mine_gem", "IN THE WALL: mine_mine_fan",        # crystals: the lump of rock they grow from goes 12 into the floor and into the wall behind it
    "people run through mine_mine_truss",        # only its two posts stand on the floor, each has its own invisible block
    "people run through mine_fall", "people run through mine_foam"]        # water and spray in the lake of the slides: whoever falls in is brought back by the script
RIDES = {"lift": cabin}
def plan(k): k.hide(-2902, -430, -2798, -200, -1420, 0, mats=["rock"], clip=False); k.dark.append((rect(-1090, -1510, -910, -690), -1500, -1360))        # the rock over the last steps hung in the air of the big shaft, the ceiling there closes it
def build(k): [(NOW.__setitem__(0, BRIGHT[r.__name__]), r(k)) for r in (hall, shaft, dropper, crystals, slides, shed, cathedral, tunnel, lift)]
