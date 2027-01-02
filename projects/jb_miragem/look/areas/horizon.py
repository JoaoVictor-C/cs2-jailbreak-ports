"""The edge of the world: nobody may see that the map ends. Lake, forest and granite mountains like the Serra dos Orgaos all around, and trees, paths and flower beds on the high ground.
The one thing: a lonely white chapel on a rock in the lake, over a small fishing town. It looks at the hotel, and nobody there knows yet what happened in the night.
How it is made: the gray wall (800 high) gets a cliff (on land) or a shore (in the lake) in front, one landscape (ground()) goes on behind it to +-15800, granite domes and forests stand in it."""
import math, random
import numpy as np, shapely
from shapely.geometry import LineString, Point, Polygon, box as rect
from shapely.ops import unary_union
from kit import *
BOX = ((-16000, -16000, -800), (16000, 16000, 7000))
FINE = ["treeline_02 is inside treeline_02",        # hills of trees that make one forest: they have to grow into each other
    "IN THE WALL treeline_02",        # their backs stand in the wall of the gray world and in the slope, only the crowns look out
    "horizon_cliff and rock, 17 square units",        # foot of the cliff, 240 under the lawn: nobody sees it
    *(f"{p} is inside" for p in ("banana_plant_02", "generic_leaf_plant_1", "taro_leaf_plant_2", "mall_grass_bush01", "tall_zebra_grass_01", "mall_bigleaves_plant01_medium", "flower_violet_2", "ground_tall_plant_flowers_01b")), "IN THE WALL generic_leaf_plant_1",        # bushes and flowers of one group: leaves between leaves
    *(f"{a} is inside {b}" for a in ("horizon_horizon_tree_gold", "horizon_horizon_tree_rose", "acacia01_leaves", "mall_tree_large01", "tree_small_beech_01", "tree_small_beech_05") for b in ("treeline_02", "horizon_horizon_tree_gold", "horizon_horizon_tree_rose", "acacia01_leaves", "mall_tree_large01", "tree_small_beech_01", "tree_small_beech_05")),        # only the crowns meet: garden() and shore_woods() keep the trunks 190 apart
    "IN THE WALL horizon_horizon_tree", "IN THE WALL acacia01_leaves",        # the row at the foot of the cliff: twigs that touch the rock (looked at all: no tree in a house)
    "run through acacia01_leaves",        # a tree like the others, far away on the shore
    "run through facade (26 x 26 x 82)"]        # chimneys on the roofs of the fishing town, on the far shore
VIEWS = {"foot": (-4300, -5500, -60, 2, 216), "wall": (5150, 5400, 64, 2, 40), "corner": (4700, -900, -120, 0, 20), "lowwall": (-5200, -1300, -160, 4, 190), "court": (700, 1250, 64, -8, 100), "terrace": (-300, -700, 0, -4, -50), "lake": (-700, -1900, -160, -6, 215), "north": (2150, 4560, 64, -8, 60), "cable": (-400, -2900, 300, 2, -62), "lawn": (-3400, -1700, -160, -8, 120), "west": (-2950, 1500, 64, -4, 190), "air": (1500, -1500, 3600, 24, 130)}
T = mats.T
MATERIALS = dict(
    horizon_cliff=T("cliff_side", "#857c6c", 760, 2048, contrast=.9, keep=.18), horizon_shore=T("worn_rock_natural_01", "#857f75", 500, 2048, contrast=1.3),
    horizon_granite1=T("worn_rock_natural_01", "#958e82", 1000, 2048, contrast=1.5), horizon_granite2=T("worn_rock_natural_01", "#a19f9a", 1000, 2048, contrast=1.1), horizon_granite3=T("worn_rock_natural_01", "#b1b8bb", 1000, 1024, contrast=.7),
    horizon_green1=T("aerial_grass_rock", "#5b7139", 700, 2048, contrast=1.2, keep=.1), horizon_green2=T("aerial_grass_rock", "#67805b", 1100, 2048, contrast=1.), horizon_green3=T("aerial_grass_rock", "#7f9a8c", 1600, 1024, contrast=.7), horizon_green4=T("aerial_grass_rock", "#9bb0b8", 2400, 1024, contrast=.5),
    horizon_petal_gold=T("leafy_grass", "#e9b52f", 46, 512, contrast=1.5, bump=1.5), horizon_petal_rose=T("leafy_grass", "#c987b8", 46, 512, contrast=1.5, bump=1.5))
X0, Y0, X1, Y1 = -5900, -7000, 5600, 7800; OUT = 15800; C0 = (-150, 400)
# ================================================================ numbers of the landscape
def wave(s, seed, *parts):
    """a soft line between about -1 and 1. parts = (length of the wave, weight)"""
    R = random.Random(seed); return sum(w * math.sin(2 * math.pi * s / l + R.uniform(0, 6.28)) for l, w in parts) / sum(w for _, w in parts)
def lump(x, y, size, seed): a = .9 + seed; return (math.sin(x / size + a * 3) * math.sin(y / size * 1.13 + a * 5) + .5 * math.sin(x / size * 2.3 + y / size * 1.7 + a) + .25 * math.sin(x / size * 4.1 - y / size * 4.7 + 2 * a)) / 1.4
soft = lambda t: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, t)))
def outside(x, y):
    """distance from the wall of the gray world: positive = behind it"""
    dx, dy = max(X0 - x, x - X1), max(Y0 - y, y - Y1); return math.hypot(max(dx, 0), max(dy, 0)) if max(dx, dy) > 0 else max(dx, dy)
def shore(x, y):
    """how far the land comes out of the wall into the lake"""
    if y > 300 or (x < 0 and y > -3250): return 0
    a = []
    if x - X0 < 2000: a.append((1000 + 220 * wave(y, 5, (2600, 1), (1100, .6))) * soft((-3250 - y) / 1100))
    if X1 - x < 2200: a.append((820 + 200 * wave(y, 6, (2300, 1), (900, .6)) + 560 * soft(1 - abs(y + 3900) / 1500)) * soft((200 - y) / 1900) + 20)
    if y - Y0 < 1500: a.append(900 + 130 * wave(x, 7, (2100, 1), (900, .5)) - 420 * soft(1 - abs(x + 200) / 1900))
    return max(a, default=0)
RIDGE = ((0, 812), (1500, None), (2600, 950), (4300, None), (5700, 1500), (7700, None), (9900, 1300))
def ground(x, y):
    d = outside(x, y); s = math.atan2(y - C0[1], x - C0[0]) * 9000
    if d <= 0:
        w = shore(x, y)
        if w < 30: return 812 if d > -5 else -760
        t = (d + w) / w; n = 26 * lump(x, y, 160, 3)
        return -430 + 190 * max(-1, t / .18) if t < .18 else -240 + 280 * max(0, (t - .18) / .42) ** 1.1 * (t < .6) + (280 * (t >= .6)) + 772 * max(0, (t - .6) / .4) ** 1.2 + n * soft((t - .28) * 5) * soft((1 - t) * 6)
    low = soft(1 - abs(math.degrees(math.atan2(y + 800, x)) + 47) / 14)        # a gap behind the chapel
    top = dict(zip((1500, 4300, 7700), (1330 + 330 * wave(s, 1, (9000, 1), (3700, .8), (1500, .3)) - 250 * low, 2250 + 600 * wave(s, 2, (11000, 1), (4300, .7), (1700, .3)) - 900 * low, 3300 + 800 * wave(s, 3, (14000, 1), (5100, .8), (2300, .4)) - 1100 * low)))
    for (a, h), (b, g) in zip(RIDGE, RIDGE[1:]):
        if d <= b: h, g = h or top[a], g or top[b]; return h + (g - h) * soft((d - a) / (b - a)) + 70 * lump(x, y, 420, 1) * soft(d / 700) * (1 + d / 4000)
    return 1300
# ================================================================ meshes with a picture laid along them
def face(a, b, c, mat, up, uvs, w=1., h=1.):
    """one triangle with a place on the picture for every corner"""
    P = [np.array(p, float) for p in (a, b, c)]; n = np.cross(P[1] - P[0], P[2] - P[0]); l = np.linalg.norm(n)
    if l < 1e-3: return None
    n = n / l if n @ np.array(up, float) >= 0 else -n / l; E = np.stack((P[1] - P[0], P[2] - P[0]), 1); I = E @ np.linalg.inv(E.T @ E); A = []
    for k in (0, 1): v = I @ np.array((uvs[1][k] - uvs[0][k], uvs[2][k] - uvs[0][k])); v = v if np.linalg.norm(v) > 1e-9 else np.array((1e-6, 0, 0)); A.append((*map(float, v), float(uvs[0][k] - v @ P[0])))
    return (tuple(map(float, n)), [tuple(map(float, p)) for p in P], mat, (*A, w, h))
TRI = []
def remember(G, n, m):
    for j in range(m - 1):
        for i in range(n): c = [G[j][i], G[j][(i + 1) % len(G[0])], G[j + 1][(i + 1) % len(G[0])], G[j + 1][i]]; TRI.extend([[c[x] for x in t] for t in (((0, 1, 2), (0, 2, 3)) if (i + j) % 2 else ((0, 1, 3), (1, 2, 3)))])
GRID = {}
def height(x, y, low=-9e9):
    """the real height of the land at a place (the highest triangle there)"""
    if not GRID:
        for i, t in enumerate(TRI):
            X, Y = [[int(v[c] // 500) for v in t] for c in (0, 1)]
            for p in range(min(X), max(X) + 1):
                for q in range(min(Y), max(Y) + 1): GRID.setdefault((p, q), []).append(t)
        for c in GRID: GRID[c] = np.array(GRID[c], float)
    t = GRID.get((int(x // 500), int(y // 500)))
    if t is None: return low
    a, b, c = t[:, 0], t[:, 1], t[:, 2]; d = (b[:, 1] - c[:, 1]) * (a[:, 0] - c[:, 0]) + (c[:, 0] - b[:, 0]) * (a[:, 1] - c[:, 1]); d[abs(d) < 1e-6] = 1e-6
    u = ((b[:, 1] - c[:, 1]) * (x - c[:, 0]) + (c[:, 0] - b[:, 0]) * (y - c[:, 1])) / d; v = ((c[:, 1] - a[:, 1]) * (x - c[:, 0]) + (a[:, 0] - c[:, 0]) * (y - c[:, 1])) / d; w = 1 - u - v; ok = (u > -1e-6) & (v > -1e-6) & (w > -1e-6); return float((u * a[:, 2] + v * b[:, 2] + w * c[:, 2])[ok].max()) if ok.any() else low
def skin(k, G, B, mat_of, M, uv, out, closed=False, smooth=.5):
    """a skin over rows of points G[j][i] and its back B (never seen). One mesh for every 24 x 24 squares. mat_of(middle, normal) = number in M, NODRAW comes last. uv(j, i) = place on the picture"""
    m, n = len(G), len(G[0]); U = [*M, NODRAW]; hid = len(M); N = n if closed else n - 1; remember(G, N, m) if out(G[0][:3])[2] == 1 else None
    nat = lambda p: np.cross(np.subtract(p[1], p[0]), np.subtract(p[2], p[0])); q = lambda X, j, i: X[j][i % n]; turn = sum(np.sign(nat([q(G, j, i), q(G, j, i + 1), q(G, j + 1, i + 1)]) @ np.array(out([q(G, j, i)]), float)) for j in range(0, m - 1, 2) for i in range(0, N, 5)) < 0
    for a in range(0, N, 24):
        for b in range(0, m - 1, 24):
            F = []; J, I = range(b, min(b + 24, m - 1)), range(a, min(a + 24, N))
            def hide(p): p = p[::-1] if turn else p; [F.append((tuple(map(float, nat(t))), t, hid)) for t in ([p] if len(p) == 3 else [[p[0], p[1], p[2]], [p[0], p[2], p[3]]])]
            for j in J:
                for i in I:
                    c = [(j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i)]
                    for t in (((0, 1, 2), (0, 2, 3)) if (i + j) % 2 else ((0, 1, 3), (1, 2, 3))):
                        t = t[::-1] if turn else t; p = [q(G, *c[x]) for x in t]; f = face(*p, 0, nat(p), [uv(*c[x]) for x in t]); mi = mat_of(np.mean(p, 0), f[0]); w, h = k.units(M[mi]); F.append((*f[:2], mi, (f[3][0], f[3][1], w, h))); r = [q(B, *c[x]) for x in t[::-1]]; F.append((tuple(map(float, nat(r))), r, hid))
            for i in I: hide([q(G, J[0], i + 1), q(G, J[0], i), q(B, J[0], i), q(B, J[0], i + 1)]); hide([q(G, J[-1] + 1, i), q(G, J[-1] + 1, i + 1), q(B, J[-1] + 1, i + 1), q(B, J[-1] + 1, i)])
            for j in J: hide([q(G, j, I[0]), q(G, j + 1, I[0]), q(B, j + 1, I[0]), q(B, j, I[0])]); hide([q(G, j + 1, I[-1] + 1), q(G, j, I[-1] + 1), q(B, j, I[-1] + 1), q(B, j + 1, I[-1] + 1)])
            try: k.mesh(F, U, False, smooth, .005)
            except ValueError as e: print("skin:", e, M[0], a, b)
# ================================================================ the landscape: rays from the middle to the edge, rows close together at the wall
def land(k):
    per = [(X1, Y0), (X1, Y1), (X0, Y1), (X0, Y0)]; R = []
    for a, b in zip(per, per[1:] + per[:1]): n = round(math.dist(a, b) / 230); R += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n)]
    def far(p): d = (p[0] - C0[0], p[1] - C0[1]); q = min((OUT * (1 if v > 0 else -1) - c) / v for v, c in zip(d, C0) if abs(v) > 1); return (C0[0] + d[0] * q, C0[1] + d[1] * q)
    E = [far(p) for p in R]; D = [0, .012, .03, .05, .075, .1, .13, .16, .2, .24, .28, .33, .38, .43, .48, .53, .58, .64, .7, .76, .82, .88, .94, 1]
    G = [[(x := p[0] + (e[0] - p[0]) * t, y := p[1] + (e[1] - p[1]) * t, ground(x, y) if t else 812.) for p, e in zip(R, E)] for t in D]; B = [[(x, y, 700. if z > 740 else z - 60) for x, y, z in r] for r in G]
    def mat(c, n): d = outside(c[0], c[1]); return (0 if d < 2000 else 1 if d < 5000 else 2 if d < 7600 else 3)
    L = [0]; [L.append(L[-1] + math.dist(a, b)) for a, b in zip(R, R[1:] + R[:1])]
    skin(k, G, B, mat, ["horizon_green1", "horizon_green2", "horizon_green3", "horizon_green4"], lambda j, i: G[j][i % len(R)][:2], lambda p: (0, 0, 1), closed=True)
    # the shores of the lake: the same landscape in front of the wall, from the bottom of the lake up to its top
    I = [i for i, p in enumerate(R) if p[1] <= 260 and not (p[0] < 0 and p[1] > -3300)]; I = [i for i in I if i >= len(R) // 2] + [i for i in I if i < len(R) // 2]
    def inner(p):
        """from the wall straight into the lake, in the corners slanting"""
        x = 1 if p[0] < X0 + 1 else -1 if p[0] > X1 - 1 else 0; y = 1 if p[1] < Y0 + 1 else 0; f = 1100
        sx = x or soft((X0 + f - p[0]) / f) * 1. or -soft((p[0] - X1 + f) / f); sy = y or soft((Y0 + f - p[1]) / f); return (sx, sy)
    S = []
    for t in (0, .06, .13, .2, .28, .36, .44, .5, .576, .656, .72, .8, .9, 1):
        row = []
        for i in I: p = R[i]; v = inner(p); w = max(40, shore(p[0] + 30 * v[0], p[1] + 30 * v[1])) * 1.25; x, y = p[0] + v[0] * w * t, p[1] + v[1] * w * t; row.append((x, y, 812. if t == 0 else max(-480., ground(x, y))))
        S.append(row)
    Q = [[(x, y, -700.) for x, y, z in r] for r in S]; V = [[0.] * len(I)]; [V.append([v + math.dist(a, b) for v, a, b in zip(V[-1], p, q)]) for p, q in zip(S, S[1:])]        # pictures as long as the slope
    skin(k, S, Q, lambda c, n: 2 if c[2] < -221.5 else 1 if n[2] < .2 else 0, ["horizon_green1", "horizon_cliff", "sand"], lambda j, i: ((I[i] - I[0]) * 230. if I[i] >= I[0] else (I[i] + len(R) - I[0]) * 230., V[j][i]), lambda p: (0, 0, 1))
# ================================================================ the cliff on land: flat where people can touch the wall, rough and hanging over above their heads
def cliff(k):
    P = [(X1, 300), (X1, Y1), (X0, Y1), (X0, -3330)]; S = []
    for a, b in zip(P, P[1:]): n = round(math.dist(a, b) / 130); S += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n)]
    S.append(P[-1]); Z = [-250, 0, 110, 200, 290, 380, 470, 560, 650, 740, 822]; G = []
    R = random.Random(4); rough = [[R.random() for _ in S] for _ in Z]
    def out(i): d = np.subtract(S[min(i + 1, len(S) - 1)], S[max(i - 1, 0)]); d = d / np.linalg.norm(d); a = (-d[1], d[0]); c = next((1 for q in P[1:-1] if math.dist(q, S[i]) < 1), 0); return (a[0] * 1.35, a[1] * 1.35) if c else a
    for j, z in enumerate(Z):
        row = []
        for i, p in enumerate(S): s = i * 130; n = out(i); big = .5 + .5 * wave(s + 60 * j, 11, (1900, 1), (800, .8), (370, .5)); led = soft(1.6 * wave(s + 400 * (j % 4), 20 + j, (1500, 1), (640, .8)) - .5); d = 3 + 9 * rough[j][i] if z < 150 else 18 + (65 + 9 * j) * big + 45 * rough[j][i] - 75 * led * (j % 2) * big; d = d * .7 if j == len(Z) - 1 else d; row.append((p[0] + n[0] * d, p[1] + n[1] * d, z + (0 if j < 3 else 50 * (rough[j][(i + 7) % len(S)] - .5) + (30 * big if j == len(Z) - 1 else 0))))
        G.append(row)
    G.append([(p[0], p[1], 826.) for p in S]); B = [[(p[0] - .5 * out(i)[0], p[1] - .5 * out(i)[1], min(r[i][2], 815.) if j < len(G) - 1 else 818.) for i, p in enumerate(S)] for j, r in enumerate(G)]
    skin(k, G, B, lambda c, n: 1 if n[2] > .55 else 0, ["horizon_cliff", "horizon_green1"], lambda j, i: (i * 130., -j * 105.), lambda p: (*out(min(range(len(S)), key=lambda i: math.dist(S[i], p[0][:2]))), .6))
# ================================================================ granite
def dome(k, x, y, top, rx, ry, mat, seed=1, yaw=0, base=None, p=2.6, q=1.9, lean=(0, 0), cap=.0, n=44, m=16, ribs=.07, green="horizon_green2"):
    """a mountain of one piece of granite. p, q = shape (p high: steep walls and a flat head). cap = how much of its head is green. The rain of a million years draws dark lines down its walls: the picture is pulled long"""
    base = (ground(x, y) if abs(x) < OUT and abs(y) < OUT else 1200) - 900 if base is None else base; h = top - base; R = random.Random(seed); ph = [R.uniform(0, 6.28) for _ in range(8)]; ca, sa = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); G = []; W = 2 * math.pi * (rx + ry) / 2; rep = max(2, round(W / 1500))
    for j in range(m + 1):
        t = math.sin(math.pi / 2 * j / m) if j < m else 1; r = max(.02, (1 - t ** p) ** (1 / q)) if j < m else .012; row = []
        for i in range(n):
            a = 2 * math.pi * i / n; f = r * (1 + ribs * (math.sin(3 * a + ph[0]) + .8 * math.sin(5 * a + ph[1] + t) + .5 * math.sin(11 * a + ph[2] + 2 * t) + .35 * math.sin(17 * a + ph[3])) + .05 * math.sin(7 * t + 2 * a + ph[4])); u, v = f * rx * math.cos(a) + lean[0] * t * t, f * ry * math.sin(a) + lean[1] * t * t; row.append((x + u * ca - v * sa, y + u * sa + v * ca, base + h * t + (.02 * h * math.sin(2 * a + ph[5]) * r * (t > .5))))
        G.append(row)
    remember(G, n, m + 1); lim = OUT + 150; G = [[(max(-lim, min(lim, a)), max(-lim, min(lim, b)), c) for a, b, c in r] for r in G]
    M = [mat, green]; F = []; w, hh = k.units(mat); gw, gh = k.units(green); uv = lambda j, i: (i / n * rep * w, -(G[j][i % n][2] - base) * .17)
    for j in range(m):
        for i in range(n):
            c = [(j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i)]
            for t in (((0, 1, 2), (0, 2, 3)) if (i + j) % 2 else ((0, 1, 3), (1, 2, 3))):
                P = [G[c[x][0]][c[x][1] % n] for x in t]; o = np.cross(np.subtract(P[1], P[0]), np.subtract(P[2], P[0])); f = face(*P, 0, o, [uv(*c[x]) for x in t])
                if not f: continue
                g = cap and f[0][2] > 1 - cap + .12 * math.sin(i * 1.3 + ph[6]); F.append((*f[:2], int(bool(g)), ((1, 0, 0, 0), (0, -1, 0, 0), gw, gh) if g else (*f[3][:2], w, hh)))
    F.append(((0, 0, 1), G[-1], 0, ((1, 0, 0, 0), (0, -1, 0, 0), w, hh))); F.append(((0, 0, -1), G[0], 2)); k.mesh(F, [*M, NODRAW], False, .35, .005)
DOMES = [        # x, y, top, radius x, y, kind, more. Two or three together make one mountain: head, shoulder, foot
    # north, seen from court and station: the organ pipes with the finger, and the great dome
    (-5500, 11200, 4400, 900, 800, 1, dict(seed=3, p=3.2, cap=.14, lean=(200, 0))), (-4000, 11400, 6500, 700, 620, 1, dict(seed=4, p=2.5, q=1.6, lean=(330, -150), ribs=.1)), (-3250, 11300, 4700, 640, 560, 1, dict(seed=24, p=2.3, lean=(-190, 0), ribs=.1)), (-2500, 11800, 5200, 560, 600, 1, dict(seed=5, p=2.6, lean=(-160, 0), ribs=.1)), (-1750, 11700, 3900, 760, 700, 1, dict(seed=6, p=2.3, cap=.16, lean=(-200, 0))),
    (2700, 11300, 6000, 1750, 1500, 1, dict(seed=8, p=2.9, q=1.7, yaw=12, cap=.18, lean=(-420, 0), n=56, m=20, ribs=.09)), (4300, 11000, 4300, 1500, 1200, 1, dict(seed=25, p=2.2, cap=.22, lean=(-500, 100), n=52)), (1300, 10900, 3100, 1100, 800, 1, dict(seed=26, p=2.2, cap=.25, lean=(300, 200))),
    (7400, 12600, 4700, 1500, 1300, 2, dict(seed=9, cap=.14, lean=(-300, 0))), (200, 14300, 5400, 1900, 1200, 3, dict(seed=10, lean=(500, 0))), (-8600, 13600, 5000, 2100, 1500, 3, dict(seed=11, lean=(600, 0))),
    # east
    (10600, 5600, 4300, 1700, 1900, 2, dict(seed=12, cap=.16, lean=(0, -500))), (11200, 300, 5000, 1500, 1400, 2, dict(seed=13, p=3., lean=(-200, 400), cap=.12)), (11000, 2100, 3600, 1300, 1400, 2, dict(seed=27, lean=(0, -500), cap=.2)), (14000, 3200, 5300, 1500, 2600, 3, dict(seed=14)), (13600, -4700, 4300, 1600, 2300, 3, dict(seed=15, lean=(0, 600))),
    # south, over the lake
    (7600, -13400, 3700, 2300, 1500, 3, dict(seed=16, yaw=20, lean=(500, 0))), (2700, -11600, 4300, 1150, 1100, 2, dict(seed=17, p=3., cap=.12, lean=(-250, 0))), (3900, -11900, 3000, 1100, 1000, 2, dict(seed=28, cap=.2, lean=(-300, 0))), (-3300, -12200, 5200, 1500, 1300, 2, dict(seed=18, p=2.5, lean=(400, 0), cap=.12)), (-4700, -11800, 3700, 1200, 1100, 2, dict(seed=29, cap=.2, lean=(350, 0))), (-7400, -13800, 4300, 2100, 1300, 3, dict(seed=19, lean=(500, 0))),
    # west
    (-11000, -6400, 4600, 1500, 1700, 2, dict(seed=20, cap=.12, lean=(0, 400))), (-11600, -600, 5400, 1500, 1600, 2, dict(seed=21, p=2.9, q=1.7, lean=(200, 400), cap=.14, ribs=.09)), (-11300, 1300, 3800, 1300, 1400, 2, dict(seed=30, lean=(100, -400), cap=.2)), (-14200, 3500, 5000, 1400, 2400, 3, dict(seed=22)), (-10900, 6900, 4500, 1400, 1500, 2, dict(seed=23, cap=.12, lean=(300, -300)))]
# ================================================================ forests: hills of trees of CS2 itself (240 triangles each): on the shores of the lake, over the edge of the wall, on the second row of mountains
HILL = "models/props/de_nuke/hr_nuke/foliage/treeline_02"        # 7678 wide, 1424 deep, 1480 high, looks to -y
def forest(k, x, y, size, yaw, sink=60):
    """x, y = the middle of its front line. It stands as deep as the lowest ground under this line"""
    a = math.radians(yaw); u, v = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a)); wet = outside(x, y) < 5; H = [height(x + u[0] * 3800 * size * c + v[0] * 20, y + u[1] * 3800 * size * c + v[1] * 20, -300 if wet else 9e9) for c in np.linspace(-1, 1, 17)]; z = max(-300, min((h for h in H if h < 9e8), default=800))        # on the lake: no land there = water
    k.prop(HILL, x + v[0] * 700 * size, y + v[1] * 700 * size, z - sink * size, yaw, size)
def forests(k):
    R = random.Random(7)
    for row, (d, size, step) in enumerate(((8, .58, 2350), (900, .8, 3600), (3400, 1.15, 5600))):
        L = LineString([(X0 - d, Y0 - d), (X1 + d, Y0 - d), (X1 + d, Y1 + d), (X0 - d, Y1 + d), (X0 - d, Y0 - d)]); n = round(L.length / step)
        for i in range(n):
            s = (i + .3 * R.uniform(-1, 1) + row * .4) % n / n * L.length; p = L.interpolate(s); q = L.interpolate((s + 50) % L.length); forest(k, p.x, p.y, size * R.uniform(.85, 1.2), math.degrees(math.atan2(q.y - p.y, q.x - p.x)) + 180 + R.uniform(-9, 9))
    # lake: two rows on the shore, the first with its foot in the water
    for x, y, z, a in ((-4880, -5400, .3, 86), (-5350, -5500, .46, 95), (-5050, -6200, .5, 128), (-3300, -6230, .44, 180), (-1900, -6550, .4, 182), (400, -6620, .36, 180), (2300, -6200, .42, 184), (-3900, -6700, .46, 176), (1500, -6700, .46, 180), (3000, -6650, .4, 178), (4950, -1950, .24, 276), (5330, -2450, .26, 270), (5470, -950, .2, 272), (5300, -3900, .3, 270)): forest(k, x, y, z, a, 40)
def shore_woods(k):
    """the steep upper half of the shore is forest, and on the lower half stand single trees with the foot in the slope"""
    for x, y, yaw, size in ((X0, -5750, 90, .33), (-4200, Y0, 180, .46), (-1700, Y0, 180, .42), (900, Y0, 180, .42), (3300, Y0, 180, .46), (X1, -6300, 262, .3), (X1, -2250, 270, .26)):
        a = math.radians(yaw); v = (math.sin(a), -math.cos(a)); w = max(shore(x + v[0] * 30, y + v[1] * 30), 200) * .5; forest(k, x + v[0] * w, y + v[1] * w, size, yaw, 90)
    R = random.Random(31); L = LineString([(X0 + 2, -3700), (X0 + 2, Y0 + 2), (X1 - 2, Y0 + 2), (X1 - 2, -900)]); s = 100; used = []        # the single trees
    while s < L.length:
        p, q = L.interpolate(s), L.interpolate(s + 5); v = (-(q.y - p.y) / 5, (q.x - p.x) / 5); w = shore(p.x + v[0] * 30, p.y + v[1] * 30) * R.uniform(.5, .88); c = (p.x + v[0] * w, p.y + v[1] * w); h = [height(c[0] + a, c[1] + b) for a in (-14, 14) for b in (-14, 14)]; s += R.uniform(230, 420)
        if min(h) > -215 and max(h) < 500 and math.dist(c, ROCK) > 1150 and all(math.dist(c, u) > 250 for u in HOUSES) and all(math.dist(c, u) > 210 for u in used): used.append(c); tree(k, R, *c, min(h) - 4, 1.15)
# ================================================================ the one thing: the chapel, and the town below it
class Lot:
    """many closed bodies as one mesh, built in their own directions: u = along the front, v = out of the front"""
    def __init__(s, k, x, y, z, yaw, size=1.): s.k, s.o, s.q = k, (x, y, z), size; a = math.radians(yaw); s.v, s.u = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a)); s.F = []; s.M = []
    def P(s, u, v, z): return (s.o[0] + s.q * (u * s.u[0] + v * s.v[0]), s.o[1] + s.q * (u * s.u[1] + v * s.v[1]), s.o[2] + s.q * z)
    def body(s, outline, v0, v1, mat, roof=None, flat=False):
        """outline in (u, z), pulled from v0 to v1. flat: outline in (u, v), pulled up. roof = material of everything that looks up"""
        L = list(outline); P = (lambda c, t: s.P(c[0], c[1], t)) if flat else (lambda c, t: s.P(c[0], t, c[1])); num = lambda m: s.M.index(m) if m in s.M else (s.M.append(m), len(s.M) - 1)[1]; m = np.mean([P(c, t) for c in L for t in (v0, v1)], 0); W = [[P(c, v0) for c in t] for t in pieces(Polygon(L))]; W += [[P(c, v1) for c in t] for t in pieces(Polygon(L))]; e = Polygon(L).exterior; c = list(e.coords); n_ = s.v + (0,) if not flat else (0, 0, 1)
        for i, w in enumerate(W): n = tuple((1 if i >= len(W) / 2 else -1) * a * (1 if v1 > v0 else -1) for a in n_); g = roof if roof and n[2] > .3 else mat; s.F.append((n, w, num(g), s.k.uv(n, g, w[0])))
        ccw = e.is_ccw
        for a, b in zip(c, c[1:]):
            d = (b[1] - a[1], a[0] - b[0]) if ccw else (a[1] - b[1], b[0] - a[0]); l = math.hypot(*d); d = (d[0] / l, d[1] / l); n = (s.u[0] * d[0] + s.v[0] * d[1], s.u[1] * d[0] + s.v[1] * d[1], 0) if flat else (s.u[0] * d[0], s.u[1] * d[0], d[1]); g = roof if roof and n[2] > .3 else mat; w = [P(a, v0), P(b, v0), P(b, v1), P(a, v1)]; s.F.append((n, w, num(g), s.k.uv(n, g, w[3])))
    def box(s, u0, u1, v0, v1, z0, z1, mat, roof=None): s.body([(u0, z0), (u1, z0), (u1, z1), (u0, z1)], v0, v1, mat, roof)
    def done(s): s.k.mesh(s.F, s.M)
ROCK = (4300, -5650); LOOK = math.degrees(math.atan2(400 - ROCK[1], -ROCK[0]))        # the chapel looks at the hotel
def chapel(k):
    dome(k, *ROCK, 1190, 1250, 1000, "horizon_shore", seed=33, yaw=LOOK, base=-700, p=1.6, q=1.55, cap=.34, green="horizon_green1", n=52, m=18, ribs=.06); dome(k, ROCK[0] + 620, ROCK[1] - 500, 700, 900, 800, "horizon_shore", seed=34, base=-700, p=2., q=1.7, cap=.34, green="horizon_green1")
def church(k):
    z = height(ROCK[0] + 60, ROCK[1] + 40) + 14; L = Lot(k, *ROCK, z, LOOK, 1.35); arch = lambda u, w, z0, zs, n=8: [(u - w, z0), (u + w, z0), *[(u + w * math.cos(math.pi * i / n), zs + w * math.sin(math.pi * i / n)) for i in range(n + 1)]]
    L.box(-330, 250, -470, 210, -260, 0, "blocks", "flags"); L.box(-337, 257, -477, 217, .6, 12, "white"); L.box(-322, 242, -462, 202, 12.5, 13.5, "flags")        # the terrace it stands on, down into the rock
    L.box(-130, 130, -430, -41, 13.5, 262, "facade"); L.body([(-150, 262), (150, 262), (0, 372)], -442, -41, "roof_clay")        # nave
    for s in (-1, 1): L.box(s * 131, s * 190, -400, -120 if s > 0 else -135.5, 13.5, 130, "facade"); L.body([(s * 131, 130), (s * 200, 130), (s * 131, 168)], -408, -112 if s > 0 else -128, "roof_clay"); [L.body(arch(s * 1, 1, 0, 1), 0, 1, "ink") if False else L.box(s * 190, s * 192, v - 16, v + 16, 50, 100, "ink") for v in (-340, -260, -180)]
    curve = lambda s: [(s * 158, 268), (s * 152, 292), (s * 128, 302), (s * 100, 312), (s * 86, 336), (s * 80, 366), (s * 60, 374), (s * 52, 398), (s * 28, 420)]; L.body([(-158, 13.5), (158, 13.5), *curve(1), (0, 428), *curve(-1)[::-1]], -40, 0, "white")        # the front with its curls
    for u in (-146, 146, -58, 58): L.box(u - 10, u + 10, .5, 7, 13.5, 262, "rose" if False else "blocks")
    L.box(-164, 164, .5, 12, 262.5, 274, "blocks"); L.body(arch(0, 40, 14, 130), .5, 4, "blocks"); L.body(arch(0, 31, 14, 124), 4.5, 7, "planks_sea"); L.body([(26 * math.cos(math.pi * i / 8), 222 + 26 * math.sin(math.pi * i / 8)) for i in range(16)], .5, 4, "blocks"); L.body([(19 * math.cos(math.pi * i / 8), 222 + 19 * math.sin(math.pi * i / 8)) for i in range(16)], 4.5, 6, "azulejo_sea")
    for u in (-102, 102): L.body(arch(u, 19, 160, 210), .5, 4, "blocks"); L.body(arch(u, 13, 166, 208), 4.5, 6, "ink")
    L.box(-4, 4, -24, -16, 428.5, 486, "iron"); L.box(-20, -4.3, -23, -17, 462, 469, "iron"); L.box(4.3, 20, -23, -17, 462, 469, "iron")
    # the tower at its side, with open arches for the bell
    u0, u1, v0, v1 = -290, -160, -135, -5; L.box(u0, u1, v0, v1, 13.5, 330, "white"); L.box(u0 - 8, u1 + 8, v0 - 8, v1 + 8, 330.5, 342, "blocks"); [L.box(a, a + 34, b, b + 34, 342.5, 440, "white") for a in (u0, u1 - 34) for b in (v0, v1 - 34)]; L.box(u0 - 8, u1 + 8, v0 - 8, v1 + 8, 440.5, 456, "blocks"); L.body(arch(-225, 16, 190, 240), v1 + .5, v1 + 5, "ink"); L.body([(u1 + .5, 0), (u1 + .5, 1), (u1 + 1, 0)], 0, 1, "white") if False else None; L.done()
    c = L.P((u0 + u1) / 2, (v0 + v1) / 2, 456.5); q = L.q; k.lathe(*c, [(66 * q, 0), (66 * q, 10 * q), (62 * q, 30 * q), (48 * q, 56 * q), (26 * q, 76 * q), (12 * q, 86 * q), (11 * q, 104 * q), (15 * q, 108 * q), (0, 128 * q)], "roof_sea", 16); k.box((c[0] - 3, c[1] - 3, c[2] + 122 * q), (c[0] + 3, c[1] + 3, c[2] + 172 * q), "brass"); k.box((c[0] - 2.6, c[1] - 17, c[2] + 150 * q), (c[0] + 2.6, c[1] + 17, c[2] + 156 * q), "brass", yaw=LOOK)
    b = L.P((u0 + u1) / 2, (v0 + v1) / 2, 385); k.lathe(*b, [(30, 0), (26, 8), (19, 30), (14, 48), (0, 56)], "brass_old", 14); k.cyl(b[0], b[1], b[2] + 54, L.P(0, 0, 441)[2], 3, "iron", 6)
    # the way of the pilgrims: white steps in turns from the chapel down to the boats
    W = [L.P(0, 214, 0)[:2]]; f, g = L.v, L.u
    for a, b in ((150, 190), (330, -230), (520, 210), (700, -160), (870, 60), (985, 40)): W.append((ROCK[0] + f[0] * a * 1.32 + g[0] * b, ROCK[1] + f[1] * a * 1.32 + g[1] * b))
    way = LineString(W[:1] + W[2:]); n = int(way.length / 46); S = Lot(k, 0, 0, 0, 0); last = None
    for i in range(n):
        p, q = way.interpolate((i + .5) * 46), way.interpolate(min(way.length, (i + .5) * 46 + 5)); h = height(p.x, p.y)
        if h < -284: last = (p.x, p.y); break
        a = math.atan2(q.y - p.y, q.x - p.x); c, e = math.cos(a), math.sin(a); S.body([(p.y + u * e + v * c, p.x + u * c - v * e) for u, v in ((-22.5, -46), (22.5, -46), (22.5, 46), (-22.5, 46))], h - 190, h + 9, "white", flat=True)
    S.done()
HOUSES = []
def town(k):
    """some white houses of fishermen on the slope, each one a bit turned, all look at the water"""
    R = random.Random(12); H = []; n = 0; L = None
    for row, (d, step) in enumerate(((0, 330), (330, 360), (650, 420))):
        y = -4850 + 90 * row
        while y < -2950:
            x = next((x for x in range(3700, 5600, 20) if height(x, y) > -232), None)
            if x is None: y += step; continue
            x += 60 + d + R.uniform(-40, 40); w, t, h = R.uniform(210, 290), R.uniform(170, 220), R.choice((120, 130, 215, 125)); yaw = 180 + R.uniform(-14, 14); c = [height(x + a, y + b) for a in (-t / 2, t / 2) for b in (-w / 2, w / 2)]
            if max(c) - min(c) < 330 and math.dist((x, y), ROCK) > 1150: HOUSES.append((x, y)); z = min(c) + (max(c) - min(c)) * .55; house_(k, x, y, z, yaw, w, t, h, max(c) - min(c) + 60, R); n += 1
            y += step * R.uniform(.9, 1.35)
    # the pier and two boats
    y = -3900; x0 = next(x for x in range(3700, 5600, 20) if height(x, y) > -250); L = Lot(k, x0 + 60, y, -262, 180); L.box(-30, 30, 0, 560, -8, 0, "deck"); [L.box(u - 5, u + 5, v, v + 10, -150, 22, "planks_dark") for v in (180, 360, 540) for u in (-36, 36)]; L.done()
def house_(k, x, y, z, yaw, w, t, h, deep, R):
    L = Lot(k, x, y, z, yaw); a, b = w / 2, t / 2; L.box(-a, a, -b, b, -deep, 8, "blocks"); L.box(-a + 4, a - 4, -b + 4, b - 4, 8.5, h, R.choice(("facade", "white", "facade", "ochre", "rose"))); r = R.uniform(48, 66); c = R.choice(("planks_sea", "planks_sea", "coral", "walnut"))
    for s in (-1, 1): L.body([(s * (b + 16), h - 8), (s * (b + 16), h - 1), (s * .2, h + r + 7), (s * .2, h + r)] if s > 0 else [(-b - 16, h - 1), (-b - 16, h - 8), (-.2, h + r), (-.2, h + r + 7)], 0, 1, "roof_clay") if False else None
    # the gables look to the sides: the roof is pulled along u
    G = Lot(k, x, y, z, yaw + 90); G.body([(-b - 16, h + .5), (b + 16, h + .5), (0, h + r)], -a - 10, a + 10, "facade", "roof_clay"); G.done(); n = max(2, round(w / 75)); d = R.randrange(n)
    for i in range(n):
        u = -a + w * (i + .5) / n
        for e, f in ((0, 0),) if h < 160 else ((0, 0), (100, 1)):
            if i == d and not f: L.box(u - 19, u + 19, b - 3.5, b - 1, 9, 88, c)
            else: L.box(u - 15, u + 15, b - 3.5, b - 1, 44 + e, 90 + e, "ink"); L.box(u - 29, u - 16, b - 3.5, b - .5, 42 + e, 92 + e, c); L.box(u + 16, u + 29, b - 3.5, b - .5, 42 + e, 92 + e, c)
    L.done()
    if R.random() < .5: q = L.P(a * .5, -b * .3, h + r * .3); k.box((q[0] - 13, q[1] - 13, q[2] - 20), (q[0] + 13, q[1] + 13, q[2] + 62), "facade")
# ================================================================ the high ground around the hotel: paths, trees in groups, flower beds. Nothing here stops people
V_ = "models/props/"; BEECH, BEECH2, MALL, ACACIA = V_ + "de_nuke/hr_nuke/foliage/tree_small_beech_05", V_ + "de_nuke/hr_nuke/foliage/tree_small_beech_01", "models/props_foliage/mall_tree_large01", "models/anubis/foliage/acacia01_leaves"; PALMS = ["models/de_anubis/foliage/palm_tree_0%d" % i for i in (1, 3, 4)]
LOWER = [("models/props_foliage/mall_bigleaves_plant01_medium", 1.25), (V_ + "de_dust/hr_dust/foliage/banana_plant_02", 1.7), ("models/cs_italy/foliage/taro/taro_leaf_plant_2", 1.1), ("models/props_foliage/mall_grass_bush01", 1.2), (V_ + "de_dust/hr_dust/foliage/tall_zebra_grass_01", .8), ("models/cs_italy/foliage/generic/generic_leaf_plant_1", 1.2)]
WAYS = [[(-545, 2060), (-900, 2105), (-1700, 2122), (-2500, 2112), (-2880, 2010), (-3010, 1700), (-3035, 1300), (-3030, 800), (-3035, 420), (-3060, 302), (-3140, 300)], [(-3035, 420), (-3030, 0), (-2960, -380), (-2900, -690)], [(-1370, 4318), (-1370, 4740)], [(1130, 4418), (1120, 4560), (1030, 4738)], [(-1370, 4525), (-600, 4540), (400, 4520), (1125, 4535)], [(-192, 2700), (-200, 3200), (-190, 3900), (-196, 4528)]]
def smooth_(q, n=8): import plans; r = [q[0]] + q + [q[-1]]; return [tuple(.5 * (2 * b[c] + (d[c] - a[c]) * t + (2 * a[c] - 5 * b[c] + 4 * d[c] - e[c]) * t * t + (3 * b[c] - a[c] - 3 * d[c] + e[c]) * t ** 3) for c in (0, 1)) for a, b, d, e in zip(r, r[1:], r[2:], r[3:]) for t in (i / n for i in range(n))] + [q[-1]]
GROVES = [(-5480, 1780, 330, 5), (-4700, 1830, 260, 4), (-3800, 1800, 300, 4), (-5680, -420, 200, 2), (-3560, -560, 170, 2), (-950, 1650, 220, 3), (4100, 520, 260, 3), (5050, 520, 300, 3), (-2000, 4640, 160, 2), (-1950, 4410, 200, 2), (-700, 4640, 160, 2), (-4350, 3050, 220, 3), (-4330, 4250, 260, 3), (400, 4640, 150, 2), (1750, 4600, 200, 3), (2160, 5100, 110, 1), (2160, 6500, 110, 1), (-1600, 7090, 120, 2), (100, 7090, 120, 1), (1400, 7090, 120, 2), (4680, 5300, 110, 1), (4680, 6200, 110, 1), (4300, 6960, 160, 2), (-5600, 7480, 260, 4), (5350, 7500, 200, 3), (5380, 2480, 190, 3), (-5600, 2480, 220, 3), (-4950, 6900, 200, 2), (-3600, 7000, 200, 2)]
def free_ground(k):
    """where trees may stand: lawn, far from houses, doors, stairs, road, games, secrets and paths"""
    import house; g = k.gray; A = house.places(g); inside = [p for p, *_ in house.facades(g).values()]; ways = [LineString(smooth_(w)) for w in WAYS]
    no = [w.buffer(110) for w in ways] + [p.buffer(190) for p in inside] + [rect(m[0] - s[0] / 2, m[1] - s[1] / 2, m[0] + s[0] / 2, m[1] + s[1] / 2).buffer(60) for _, m, s in g.GAMES.values() if m[2] > -100] + [p.buffer(150) for p, z0, z1, m in g.SOLID if m == "step" and z1 > -230] + [Point(q[0], q[1]).buffer(130) for l in g.TILES.values() for q in l if q[2] > -300] + [Point(x, y).buffer(330) for s, x, y, z, *_ in g.TEXT if z > 200] + [Point(x, y).buffer(90) for x, y, z in g.SMALL if z == 0] + [A["COURT"][0].buffer(120), A["FAIR"][0].buffer(40), A["CAMP"][0].buffer(40), g.CANYON.buffer(60)]
    return A["GROUND"][0].difference(unary_union(no)).difference(A["ROAD"][0].buffer(75)), A, ways
def tree(k, R, x, y, z, big=1., kind=None):
    m, s = kind or R.choice([(BEECH, 1.), (BEECH, 1.1), (MALL, 1.2), (MALL, 1.05), (BEECH2, 1.3), (ACACIA, 1.1), (R.choice(PALMS), 1.1)]); q = (R.uniform(0, 360), s * big * R.uniform(.88, 1.16)); c = R.choice(("255 255 235", "245 255 215", "255 250 225", "228 245 205")) if "mi_" not in m else "255 255 255"
    if m in PALMS and math.dist((x, y), (5422, 2582)) < 90: return        # this one stood in the crown of its neighbour
    k.prop(m, x, y, z - 6, *q, tint=c)
def garden(k):
    R = random.Random(21); free, A, ways = free_ground(k); lawn = A["GROUND"][0]; used = [b[:2] for b in BEDS if b[2]]; from areas import north; stone = north.paved(k).buffer(.5)
    for w in unary_union([w.buffer(56, cap_style=2) for w in ways]).buffer(.1).geoms if hasattr(unary_union([w.buffer(56, cap_style=2) for w in ways]), "geoms") else ():
        p = w.intersection(lawn.buffer(-.5)).difference(stone); [k.slab(q, .1, 1.6, "gravel") for q in polys(p.buffer(-6))]; [k.slab(q, .1, 3, "blocks") for q in polys(p.difference(p.buffer(-5.8)).intersection(unary_union(ways).buffer(56.2).difference(unary_union(ways).buffer(50.2)).buffer(.05)))]
    ok = lambda x, y, d, f=free: f.contains(Point(x, y)) and all(math.dist((x, y), q) > d for q in used)
    def under(x, y, n, r):
        for _ in range(n):
            a = R.uniform(0, 6.28); d = R.uniform(.45, 1) * r; p = (x + d * math.cos(a), y + d * math.sin(a))
            if free.contains(Point(p)): m, s = R.choice(LOWER); k.prop(m, *p, -1, R.uniform(0, 360), s * R.uniform(.8, 1.2))
    for i, (x, y, r, n) in enumerate(GROVES):
        got = 0
        for _ in range(60):
            a = R.uniform(0, 6.28); d = r * math.sqrt(R.random()); p = (x + d * math.cos(a), y + d * math.sin(a))
            if got < n and ok(*p, 210): used.append(p); tree(k, R, *p, 0, 1., ("mi_horizon_tree_" + ("gold" if i % 2 else "rose"), R.uniform(1., 1.25)) if got == 0 and i % 3 == 0 else None); under(*p, 3, 95); got += 1
    # at the foot of the cliff: one tree beside the other, so that nobody sees a wall
    L = LineString([(X1, 330), (X1, Y1), (X0, Y1), (X0, -3150)]); s = 120; low = A["LOW"][0].buffer(-60)
    while s < L.length - 100:
        p, q = L.interpolate(s), L.interpolate(s + 5); d = (q.x - p.x) / 5, (q.y - p.y) / 5; o = R.uniform(105, 165); c = (p.x - d[1] * o, p.y + d[0] * o); z = 0 if c[1] > -690 else -224; area = A["GROUND"][0].difference(A["ROAD"][0].buffer(50)) if z == 0 else low
        rare = R.random() < .07; far = (p.x - d[1] * 215, p.y + d[0] * 215); c = far if rare and area.contains(Point(far)) else c        # flowering trees are wide: further away from the rock
        if area.contains(Point(c)) and all(math.dist(c, u) > 190 for u in used) and not any(math.dist(c, (t[0], t[1])) < 160 for l in k.gray.TILES.values() for t in l): used.append(c); tree(k, R, *c, z, 1.22, ("mi_horizon_tree_" + R.choice(("gold", "rose")), 1.5) if rare else None)
        e = (p.x - d[1] * 62 + 150 * d[0], p.y + d[0] * 62 + 150 * d[1])
        if R.random() < .6 and area.contains(Point(e)): m, t = R.choice(LOWER); k.prop(m, *e, z - 1, R.uniform(0, 360), t * R.uniform(1, 1.5))
        s += R.uniform(250, 350)
    for x, y, rx, ry, w in BEDS: bed(k, R, x, y, rx, ry, w)
BEDS = [(-800, 1880, 130, 90, "mi_horizon_tree_rose"), (-2760, 1900, 110, 110, "palm"), (-3230, 560, 0, 0, ""), (-195, 4300, 70, 100, "")]
def bed(k, R, x, y, rx, ry, middle):
    """a flower bed: kerb of stone, earth, violets outside, tall flowers inside, one tree"""
    if not rx: return
    E = Polygon([(x + rx * math.cos(a), y + ry * math.sin(a)) for a in (2 * math.pi * i / 28 for i in range(28))]); k.slab(E.difference(E.buffer(-7)), .1, 6, "blocks"); k.slab(E.buffer(-7.2), .1, 4, "earth")
    if middle == "palm": k.prop(PALMS[1], x, y, 1, 40, 1.05)
    elif middle: k.prop(middle, x, y, 3, 70, 1.1)
    n = round((rx + ry) / 12)
    for i in range(n): a = 2 * math.pi * i / n; k.prop("models/foliage/flowers/violet/flower_violet_2", x + (rx - 32) * math.cos(a), y + (ry - 32) * math.sin(a), 3, R.uniform(0, 360), R.uniform(.9, 1.15))
    n = round((rx + ry) / 24)
    for i in range(n): a = 2 * math.pi * i / n + .3; k.prop("models/foliage/weeds/ground_tall_plant_flowers_01b", x + rx * .46 * math.cos(a), y + ry * .46 * math.sin(a), 3, R.uniform(0, 360), R.uniform(.55, .75))
def fence(k):
    """nobody swims into the hills and the rock of the chapel: an invisible wall stands along the water line"""
    W = k.gray.WATER.buffer(-12); c = 110; cells = [rect(x, y, x + c, y + c) for x in range(X0, X1, c) for y in range(Y0, 400, c) if W.contains(Point(x + c / 2, y + c / 2)) and (height(x + c / 2, y + c / 2) or -999) > -262]
    land_ = unary_union(cells).buffer(.1).simplify(c * .8); L = land_.boundary.intersection(W); n = 0
    for l in getattr(L, "geoms", [L]):
        for a, b in zip(l.coords, l.coords[1:]):
            d = math.dist(a, b)
            if d > 4: k.slab(LineString((a, b)).buffer(5, cap_style=3, join_style=2), -740, 1500, "materials/tools/toolsplayerclip.vmat", solid=True); n += 1
    return n
def build(k):
    TRI.clear(); GRID.clear(); HOUSES.clear(); land(k); cliff(k); chapel(k); fence(k); GRID.clear()
    for x, y, top, rx, ry, kind, more in DOMES: dome(k, x, y, top, rx, ry, f"horizon_granite{kind}", green=f"horizon_green{kind + 1}", **more)
    forests(k); church(k); town(k); shore_woods(k); garden(k)
