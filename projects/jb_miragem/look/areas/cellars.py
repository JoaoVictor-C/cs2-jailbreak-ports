"""Under the hotel: WINE CELLAR, BOILER ROOM, ICE CELLAR, BOAT CAVE, the stairs and short ways between them, top of the mine lift. Free places of games (maze, dodge course, the middle of the ice) stay empty."""
import math, random
from kit import *
BOX = ((-2960, -3060, -790), (2840, 800, 0))
LIT = {"WINE CELLAR", "BOILER ROOM", "ICE CELLAR", "BOAT CAVE", "SERVICE STAIRS", "SERVICE CORRIDOR", "CAVE STAIRS"}
VIEWS = {"wine": (-1010, -700, -496, 0, 184), "wine_maze": (-1150, -1985, -496, -4, 140), "boiler": (-1830, 250, -416, -2, -24), "boiler_w": (-1080, 190, -416, -2, 196), "ice": (0, -1530, -496, 12, 270), "ice_2": (-640, -2200, -696, -6, 320), "cave": (1790, -660, -206, 0, -38), "cave_2": (2660, -1500, -206, -4, 128), "stairs": (1000, -840, -496, -14, 0), "service": (-1300, 730, -185, 16, 180)}
STYLES = {
    "WINE CELLAR": dict(floor="flagstone", wall="rubble", ceiling="brick_dark", step="flagstone", jamb="blocks", plain=True),
    "BOILER ROOM": dict(floor="slate_floor", wall="brick_white", upper="brick_white", dado=("tile_wine", 96), rail="cellars_green", skirt="cellars_green", cornice=None, casing="cellars_green", casing_w=7, ceiling="concrete_wall", plain=False),
    "ICE CELLAR": dict(floor="granite", wall="tile_white", dado=("tile_sea", 66), ceiling="ceiling", step="granite", plain=True),
    "BOAT CAVE": dict(floor="cellars_rock", wall="cellars_rock", ceiling="cellars_rock", step="flagstone", plain=True),
    "SERVICE CORRIDOR": dict(floor="slate_floor", wall="brick_white", dado=("tile_sea", 60), ceiling="concrete_wall", step="slate_floor", plain=True), "SERVICE STAIRS": dict(wall="brick_white", ceiling="concrete_wall", step="slate_floor", plain=True),
    "CAVE STAIRS": dict(floor="flagstone", wall="rock_dark", ceiling="rock_dark", step="flagstone", plain=True)}
MATERIALS = dict(
    cellars_ice=dict(src="marble_01", color="#93cbdc", units=110, px=1024, rough=(.3, 0), contrast=1.6, glow=.16), cellars_fire=dict(src="red_laterite_soil_stones", color="#ff8a2a", units=46, px=512, rough=(1, 0), contrast=1.7, glow=2.6), cellars_sky=dict(draw="flat", color="#bfe6f2", glow=1.5),
    cellars_brick=dict(src="brick_wall_001", color="#a8644a", units=90, px=1024, keep=.25), cellars_rock=dict(src="dark_rock_02", color="#627773", units=180, px=2048, rough=(.4, 0), contrast=1.1), cellars_coal=dict(src="dark_rock_02", color="#1b1c1f", units=60, px=512, rough=(.6, 0), contrast=1.3), cellars_hemp=dict(src="hessian_230", color="#b59a6c", units=12, px=512), cellars_bottle=dict(draw="flat", color="#17301f", rough=(0, .1)), cellars_oak=dict(src="wood_planks", color="#8a5a34", units=70, px=1024, rough=(.8, 0), contrast=1.1), cellars_hide=dict(src="brown_leather", color="#e4d3ae", units=50, px=512, rough=(.8, 0), contrast=.8), cellars_enamel=dict(src="green_metal_rust", color="#1f6a60", units=80, px=512, rough=(.5, 0), contrast=.5),
    cellars_drum=dict(src="green_metal_rust", color="#3a3f42", units=80, px=512, rough=(.8, .05), contrast=.8), cellars_green=dict(src="green_metal_rust", color="#1f5148", units=80, px=512, rough=(.6, .05), contrast=.6), cellars_red=dict(src="green_metal_rust", color="#a3291f", units=80, px=512, rough=(.7, .05), contrast=.6), cellars_post=dict(src="weathered_planks", color="#5d4a38", units=60, px=512))

WARM, COLD, FIRE = "255 218 172", "196 230 255", "255 138 52"
BARREL = 32.9
FINE = ["FLOATS cellars_red, 25 x 1 x 31",        # the needle of the dial over the mine lift, held by the brass ball in its middle
    "run through iron (1601", "the next thing is 34 away",        # the girders below the vault, 230 above the floor. The glow of the fire in front of the boiler
    "IN A DOOR: water", "IN A DOOR: iron",                            # the gates to the lake: water stands in them, the third one has bars for ever (a solid gray block)
    "IN A DOOR: deck",                                                    # boards on the jetty, which reaches 10 into the wall of the gates
    "people run through cellars_rock (200 x", "people run through tile_white (170", "people run through brick_dark (14 x 110"]        # round heads of gates and passages, 90 and more above the floor, and the rock between the gates under water
def plan(k):
    k.hide(2180, -1410, 2320, -1090, -335, -265, {"boat"}); k.hide(2540, -1690, 2760, -1670, -341, -169, {"iron"}); k.hide(2120, -910, 2380, -895, -250, -165, {"iron"}); k.hide(2410, -912, 2430, -896, -271, -179, {"wood"}); k.hide(2710, -655, 2770, -605, -271, -265, {"wood"})
# ================================================================ tools of this area
def stop(k, x0, y0, x1, y1, z0, z1): k.slab((x0, y0, x1, y1), z0, z1, CLIP, solid=True)        # people bump into the model that stands here
def vault(k, a0, a1, b0, b1, z, rise, top, mat, along="x", n=8):
    """a shallow vault of bricks between two beams: it spans a0 to a1, runs from b0 to b1. z = its foot at the beams, top = flat upper side"""
    h = (a1 - a0) / 2; r = (h * h + rise * rise) / 2 / rise; t = math.asin(h / r); P = lambda a, b, q: (b, a, q) if along == "x" else (a, b, q); A = [-t + 2 * t * i / n for i in range(n + 1)]; C_ = [((a0 + a1) / 2 + r * math.sin(a), z + rise - r + r * math.cos(a)) for a in A]; C_[0], C_[-1] = (a0, z), (a1, z); F = []; w, e = k.units(mat); g = P(0, 1, 0); up = (0, 0, 1)
    for i in range(n):
        (p, u), (q, v) = C_[i], C_[i + 1]; m = (A[i] + A[i + 1]) / 2; N = P(-math.sin(m), 0, -math.cos(m)); d = unit(P(q - p, 0, v - u)); F += [(N, [P(p, b0, u), P(q, b0, v), P(q, b1, v), P(p, b1, u)], 0, ((*g, 0), (*d, -dot(d, P(p, 0, u)) + r * (A[i] + t)), w, e)), (up, [P(p, b0, top), P(q, b0, top), P(q, b1, top), P(p, b1, top)], 1)]
        for b, s in ((b0, -1), (b1, 1)): F.append((P(0, s, 0), [P(p, b, u), P(q, b, v), P(q, b, top), P(p, b, top)], 0, k.uv(P(0, s, 0), mat)))
    for a, s in ((a0, -1), (a1, 1)): F.append((P(s, 0, 0), [P(a, b0, z), P(a, b1, z), P(a, b1, top), P(a, b0, top)], 0, k.uv(P(s, 0, 0), mat)))
    k.mesh(F, [mat, NODRAW], smooth=.7)
def girder(k, x0, y0, x1, y1, z0, z1, mat, w=12, rivets=True):
    """a riveted I beam along x or y, z0 to z1 high"""
    X = x1 - x0 > y1 - y0; k.many([((x0, y0 - b, c), (x1, y0 + b, d)) if X else ((x0 - b, y0, c), (x0 + b, y1, d)) for b, c, d in ((w / 2, z0, z0 + 2), (1.2, z0 + 1.9, z1 - 1.9), (w / 2, z1 - 2, z1))], mat)
    L = x1 - x0 if X else y1 - y0; n = int(L // 24)
    if rivets: k.many([((x0 + (i + .5) * L / n - .9, y0 + s * w * .33 - .9, z0 - .7), (x0 + (i + .5) * L / n + .9, y0 + s * w * .33 + .9, z0 + .1)) if X else ((x0 + s * w * .33 - .9, y0 + (i + .5) * L / n - .9, z0 - .7), (x0 + s * w * .33 + .9, y0 + (i + .5) * L / n + .9, z0 + .1)) for i in range(n) for s in (-1, 1)], mat)
def pendant(k, x, y, zc, drop, lumens, reach, color=WARM):
    """enamel lamp on a rod, zc = the ceiling or the beam it hangs from"""
    k.lathe(x, y, zc - 2.5, [(1.5, 0), (3.6, .6), (4, 2.6)], "brass_old", 12); k.tube([(x, y, zc - 2), (x, y, zc - drop - 1.6)], .6, "brass_old", 8); k.prop("mi_cellars_pendant", x, y, zc - drop - .4, probed=False); k.lamp(x, y, zc - drop - 17, lumens, reach, color)
def bulkhead(k, x, y, z, yaw, lumens=0, reach=500, color=WARM):
    """ship lamp on a wall at (x, y)"""
    k.prop("mi_cellars_bulkhead", x, y, z, yaw, probed=False); a = math.radians(yaw); (k.lamp(x + 16 * math.cos(a), y + 16 * math.sin(a), z, lumens, reach, color) if lumens else None)
def pipe(k, P, r, mat, flange="iron", bend=3.):
    """a pipe along corners P with round bends and a collar at both ends and beside every bend"""
    Q = [P[0]]; col = [(P[0], P[1])]
    for a, b, c in zip(P, P[1:], P[2:]):
        u, v = unit([p - q for p, q in zip(a, b)]), unit([p - q for p, q in zip(c, b)]); R = min(bend * r, math.dist(a, b) * .45, math.dist(b, c) * .45); s, e = [tuple(q + R * w for q, w in zip(b, d)) for d in (u, v)]; Q += [tuple((1 - t) ** 2 * i + 2 * t * (1 - t) * j + t * t * l for i, j, l in zip(s, b, e)) for t in (0, .25, .5, .75, 1)]; col += [(s, a), (e, c)]
    Q.append(P[-1]); col.append((P[-1], P[-2])); k.tube(Q, r, mat, 12)
    for p, q in col: d = unit([b - a for a, b in zip(p, q)]); k.tube([tuple(a + e * w for a, w in zip(p, d)) for e in (-.2, 2.6)], r * 1.42, flange, 12)
def clamp(k, x, y, z, f, d, r, mat="iron"):
    """holds a pipe of radius r, d in front of a wall. f = direction the wall looks to"""
    a = math.radians(f); u, v = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a)); q = d + r + 1.4; c = [(x - u[0] * .5, y - u[1] * .5), (x + u[0] * q, y + u[1] * q)]; lo = [min(p[i] for p in c) - abs(v[i]) * 1.6 for i in (0, 1)]; hi = [max(p[i] for p in c) + abs(v[i]) * 1.6 for i in (0, 1)]
    k.box((*lo, z - r - 1.6), (*hi, z - r + .4), mat); e = (x + u[0] * (d + r + .4), y + u[1] * (d + r + .4)); k.box((e[0] - abs(u[0]) * .9 - abs(v[0]) * 1.5, e[1] - abs(u[1]) * .9 - abs(v[1]) * 1.5, z - r), (e[0] + abs(u[0]) * .9 + abs(v[0]) * 1.5, e[1] + abs(u[1]) * .9 + abs(v[1]) * 1.5, z + r * .7), mat)
def wall_of(k, room, f):
    """the longest wall of a room that looks to f, and where x or y lies on it"""
    n = {0: (1, 0), 90: (0, 1), 180: (-1, 0), 270: (0, -1)}[f]; w = max((w for w in k.walls(room) if abs(-w["f"][3] - n[0]) < .1 and abs(w["f"][2] - n[1]) < .1), key=lambda w: w["length"]); g = w["f"]; return g, w["length"], lambda v: (v - g[0]) * g[2] if abs(g[2]) > .5 else (v - g[1]) * g[3]
def arcade(k, room, f, marks, zf, spring, top, zc, mat, ring, pier, base, corner=12, deep=12, wide=34, skip=()):
    """blind arches on a wall: piers at marks (x or y), arches between them, a ring of another stone around every arch, above it a flat band to zc"""
    g, L, at = wall_of(k, room, f); S_ = sorted(at(m) for m in marks); E_ = [(0, corner)] + [(s - wide / 2, s + wide / 2) for s in S_] + [(L - corner, L)]
    for s0, s1 in E_[1:-1]:
        for a, b, d, z0, z1, m, solid in ((s0, s1, deep + 5, zf, top + 2, pier, True), (s0 - 3, s1 + 3, deep + 9, zf, zf + 9, base, False), (s0 - 2.5, s1 + 2.5, deep + 8.5, spring - 7, spring, base, False)): p, q = k.on(g, a, -.4, 0), k.on(g, b, d, 0); k.box((p[0], p[1], z0 + (.1 if z0 == zf else 0)), (q[0], q[1], z1), m, .8 if m == base else 0, solid=solid)
    for a, b in ((0, corner), (L - corner, L)): k.plate(g, rect(a, zf + .1, b, top), -.4, deep - .2, pier)
    for i, ((_, a), (b, _)) in enumerate(zip(E_, E_[1:])):
        if i in skip: continue
        c = k.arch(g, a, b, spring, top, mat, -.4, deep); k.sweep([k.on(g, s, deep - .3, z) for s, z in c], [(0, 0), (0, 2.2), (-9, 2.2), (-9, 0)], ring, (-g[3], g[2], 0))
    k.plate(g, rect(0, top + .2, L, zc), -.4, deep + 2.5, mat); return g, at
def tile_board(k, x, y, z, f):
    """the tiles of the animal lottery hang 8 in front of the wall: a walnut board carries them"""
    a = math.radians(f); u = (math.cos(a), math.sin(a)); p = [(x - 8.4 * u[0] - 27 * abs(u[1]), y - 8.4 * u[1] - 27 * abs(u[0])), (x - .2 * u[0] + 27 * abs(u[1]), y - .2 * u[1] + 27 * abs(u[0]))]; k.box((min(p[0][0], p[1][0]), min(p[0][1], p[1][1]), z + 33), (max(p[0][0], p[1][0]), max(p[0][1], p[1][1]), z + 71), "walnut", 1.2)
def kegs(k, x, y, z, yaw, rows=(3, 2, 1), R=random.Random(4)):
    """a pyramid of barrels, their heads look to yaw. (x, y) = middle of the front"""
    a = math.radians(yaw); u, v = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a)); w = 34.4 * rows[0]; P = lambda d, s, h=0: (x + u[0] * d + v[0] * s, y + u[1] * d + v[1] * s, z + h)
    for d in (-8, -36): p, q = P(d - 2, -w / 2 - 3, .1), P(d + 2, w / 2 + 3, 3.4); k.box(p, q, "walnut_dark", .4)
    for s in (-1, 1): p = P(-22, s * (w / 2 + .5)); k.box((p[0] - 15 * abs(u[0]) - 2.6 * abs(v[0]), p[1] - 15 * abs(u[1]) - 2.6 * abs(v[1]), z + .2), (p[0] + 15 * abs(u[0]) + 2.6 * abs(v[0]), p[1] + 15 * abs(u[1]) + 2.6 * abs(v[1]), z + 7), "walnut_dark", .5)
    for j, n in enumerate(rows):
        for i in range(n): s = (i - (n - 1) / 2) * 34.4; p = P(-22 + R.uniform(-1.5, 1.5) - (.5 if j else 0), s, 2.1 + j * 29); k.prop("mi_cellars_keg", *p, yaw + R.uniform(-.8, .8), tint=R.choice(("255 255 255", "238 226 214", "255 240 222")), probed=False)
    p, q = P(-44, -w / 2), P(0, w / 2); stop(k, min(p[0], q[0]), min(p[1], q[1]), max(p[0], q[0]), max(p[1], q[1]), z, z + 30 * len(rows) + 4)
# ================================================================ the wine cellar. Story: the best bottles were to go up for the ball, then the whistle of the police blew. The one thing: the Great Cask with the golden sun at the end of the way
def wine(k):
    Z, T = -560, -300; X0, Y0, X1, Y1 = -2560, -2060, -960, -576; S = -326; ys = [-800 - 1040 * i / 6 for i in range(7)]; edge = [Y1, *ys, Y0]
    for y in ys: girder(k, X0 - .5, y, X1 + .5, y, S - 8, T - .5, "iron", 14)
    for a, b in zip(edge[1:], edge): vault(k, a + (1.1 if a != Y0 else 0), b - (1.1 if b != Y1 else 0), X0, X1, S - 2, 20, T - 1.2, "cellars_brick")
    A = dict(zf=Z, spring=-392, top=-342, zc=S - 2.4, mat="cellars_brick", ring="brick_dark", pier="cellars_brick", base="blocks")
    arcade(k, "WINE CELLAR", 0, ys, **A); arcade(k, "WINE CELLAR", 180, ys, **A); arcade(k, "WINE CELLAR", 90, [-2360, -2160, -1960, -1760, -1560, -1360, -1160], **A); arcade(k, "WINE CELLAR", 270, [-2360, -2152, -1945, -1737, -1530, -1370, -1165], **A)
    q = rect(-2343, -1973, -1177, -807); k.floor(q.difference(q.buffer(-9, join_style=2)), Z, "brick_dark", up=1.5)        # a line of bricks around the maze
    k.prop("mi_cellars_great", X0 + 132, -690, Z, 0, probed=False)
    for i in range(6):
        y = (ys[i] + ys[i + 1]) / 2
        if i != 2: k.prop("mi_cellars_cask", X0 + 98, y, Z, 0, probed=False, tint=("255 255 255", "240 226 212", "", "255 238 220", "236 224 214", "250 244 236")[i])
    kegs(k, X0 + 48, (ys[2] + ys[3]) / 2, Z, 0); tile_board(k, -2552, -2000, Z, 0)
    for i in (0, 1, 3, 5): k.prop("mi_cellars_rack", X1 - 21.2, (ys[i] + ys[i + 1]) / 2, Z, 180, probed=False)
    kegs(k, X1 - 46, (ys[2] + ys[3]) / 2, Z, 180, (3, 2)); y = (ys[4] + ys[5]) / 2; [k.prop("wine_barrel_01", X1 - a, y + b, Z, c) for a, b, c in ((20, -34, 20), (21, 0, 75), (19, 34, 140))]; k.prop("mi_cellars_candles", X1 - 21, y, Z + BARREL)
    kegs(k, -2260, Y0 + 46, Z, 90); kegs(k, -1860, Y0 + 46, Z, 90, (3, 2)); kegs(k, -1460, Y0 + 46, Z, 90); [k.prop("mi_cellars_rack", x, Y0 + 21.2, Z, 90, probed=False) for x in (-2060, -1660, -1260)]
    # the tasting table, somebody has just counted the bottles
    x, y = -1841, Y1 - 30; k.prop("WoodenTable_01", x, y, Z, 90, 1.25); t = Z + 21.61 * 1.25; k.prop("mi_cellars_bottles", x - 24, y + 2, t, 80); k.prop("mi_cellars_candles", x + 4, y + 3, t); k.prop("h_ledger", x + 26, y - 2, t, 275); [k.prop("wooden_stool_01", x + a, y - 32, Z, b) for a, b in ((-22, 10), (30, 50))]
    k.prop("mi_cellars_rack", -2256, Y1 - 21.2, Z, 270, probed=False); k.prop("mi_cellars_rack", -2048, Y1 - 21.2, Z, 270, probed=False); k.prop("mi_cellars_rack", -1267, Y1 - 21.2, Z, 270, probed=False); [k.prop("wooden_crate_01", a, b, Z + c, d) for a, b, c, d in ((-1000, -806 + 84, 0, 0),) if False]
    kegs(k, -1640, Y1 - 46, Z, 270, (3, 2))
    for x, y, d, l in ((-2335, -690, 40, 9000), (-1790, -690, 40, 5000), (-1160, -690, 40, 5000), (-2395, -1233, 40, 5500), (-2395, -1753, 40, 5500), (-1085, -1233, 40, 5000), (-1085, -1753, 40, 5000), (-1760, -2015, 30, 4000), (-2060, -1407, 14, 9000), (-1460, -1407, 14, 9000)): pendant(k, x, y, T - 9 + (1 if d == 14 else 0) , d, l, 900)
# ================================================================ the boiler room. Story: nobody told the stoker that the hotel is closed, the fires still burn. The one thing: the two boilers with fire in their mouths
def boiler(k):
    Z, T = -480, -150; X0, Y0, X1, Y1 = -2760, -460, -1016, 340; G = "iron_sea"; xs = [-2530, -2300, -2070, -1885, -1700, -1540, -1365, -1190]
    for x in xs:
        y0 = -276 if x == -1190 else Y0; girder(k, x, y0 - .5, x, Y1 + .5, -178, T - .2, G)
        for y, s in ((y0, 1), (Y1, -1)):        # a column at the wall with a foot, and a knee under the beam
            if x == -1190 and s > 0: continue
            y_ = lambda d: y + s * d; k.many([((x - a, min(y_(b), y_(c)), Z + 4), (x + a, max(y_(b), y_(c)), -178.1)) for a, b, c in ((5, -.4, 3.), (1, 2.5, 6.1), (5, 6, 8))], G); k.box((x - 8, y_(-.8), Z + .1), (x + 8, y_(10.5), Z + 5.5), "cellars_green", .6); g = (x - 1.2, y, 0, 1) if s > 0 else (x + 1.2, y, 0, -1); k.plate(g, Polygon([(7, -222), (7, -177.6), (52, -177.6), (52, -181), (10, -224)]), -2.4, 0, G)
    for a, b in zip([X0, *xs], [*xs, X1]): vault(k, a + (1.3 if a != X0 else 0), b - (1.3 if b != X1 else 0), Y0, Y1, -173, 17, T - .8, "brick_white", "y")
    k.floor(rect(-1336, -184, -1184, 144), Z, "plate", up=1.4); q = rect(-2708, -448, -1392, 328); k.floor(q.difference(q.buffer(-7, join_style=2)), Z, "tile_wine", up=1.4)        # iron plates before the fires, a line around the course
    for y in (57, -97):
        k.prop("mi_cellars_boiler", X1 - 173, y, Z, 180, probed=False); k.cyl(-1035, y, Z + 184, T - .2, 13, "iron", 20); [k.cyl(-1035, y, h, h + 5, 14.6, "iron", 20) for h in (Z + 188, -230, T - 6)]
        pipe(k, [(-1099, y, Z + 209), (-1099, y, -212)], 5, "copper")
    pipe(k, [(-1099, -97, -212), (-1099, 322, -212), (X0 + 15, 322, -212), (X0 + 15, 322, -300)], 6, "copper", "brass_old"); k.tube([(-1099, 57, -214), (-1099, 57, -206)], 9, "brass_old", 12); k.tube([(-1099, -102, -212), (-1099, -92, -212)], 9, "brass_old", 12)
    pipe(k, [(X0 + 15, 324, -236), (-1191, 324, -236), (-1191, 324, -290), (-1191, 314, -330), (-1191, 314, Z + 45)], 4, "iron", "cellars_green")
    for x in xs[:-1]: [clamp(k, x, Y1 - 8, z, 270, d, r) for z, d, r in ((-212, 10, 6), (-236, 8, 4))]
    k.prop("mi_cellars_engine", -1115, 303.8, Z, 270, probed=False)
    # the west wall: everything comes together at the gauges
    k.prop("mi_cellars_gauges", X0, -60, Z + 128, 0, probed=False); pipe(k, [(X0 + 15, 322, -300), (X0 + 15, 322, -334), (X0 + 15, -380, -334), (X0 + 15, -380, Z + 1)], 6, "copper", "brass_old")
    for y in (200, 60, -200, -330): clamp(k, X0, y, -334, 0, 15, 6)
    for i, y in enumerate((130, 100, -210, -240)): pipe(k, [(X0 + 15, y, -334), (X0 + 15, y, Z + 1)], 4, "iron", "cellars_green"); k.prop("mi_cellars_valve", X0 + 16, y, Z + 52, 0); clamp(k, X0, y, Z + 82, 0, 15, 4)
    # the head of the mine lift: irons on its corners, a dial that shows how deep the cage is, the wheel of the rope
    for x in (-1346, -1154): k.many([((x - 1.2 if x < -1200 else x - 7, -276.5, Z + 9), (x + 7 if x < -1200 else x + 1.2, -274.6, -152)), ((x - 1.4, -285, Z + 9.1) if x < -1200 else (x - .5, -285, Z + 9.1), (x + .5, -275, -152.1) if x < -1200 else (x + 1.4, -275, -152.1))], G)
    g = (-1250, -276, -1, 0); k.plate(g, rect(-62, -350, 62, -322), -.3, 2.4, "walnut_dark"); k.sweep([k.on(g, a, 2.2, b) for a, b in ((60, -348), (60, -324), (-60, -324), (-60, -348))], [(0, 0), (0, 1), (1.6, 1), (1.6, 0)], "brass", (0, 1, 0), closed=True); k.text("MINE LIFT", -1250, -273, -336, 90, 46)
    half = lambda r, n=18: Polygon([(r * math.cos(math.pi * i / n), -306 + r * math.sin(math.pi * i / n)) for i in range(n + 1)] + [(-r, -309), (r, -309)]); k.plate(g, half(46), -.3, 2.6, "brass"); k.plate(g, half(41).buffer(-.5), 2.5, 3.2, "walnut_dark"); [k.plate(g, Polygon([(c * 30 - d * 1, -306 + d * 30 + c * 1), (c * 30 + d * 1, -306 + d * 30 - c * 1), (c * 37 + d * 1, -306 + d * 37 - c * 1), (c * 37 - d * 1, -306 + d * 37 + c * 1)]), 3.1, 3.8, "brass") for a in range(15, 181, 30) for c, d in [(math.cos(math.radians(a)), math.sin(math.radians(a)))]]; k.plate(g, Polygon([(-3, -306), (3, -306), (22, -276), (20.5, -275)]), 4, 4.8, "cellars_red"); k.ball(-1250, -272, -306, 4, "brass", 12, 8)
    # coal
    x0, x1, y0, y1 = -1357, -1212, 268, Y1 - 1; [k.box((x0, y0 - 3, Z + .1 + 12.2 * i), (x1, y0, Z + 12 + 12.2 * i), "planks_old", .4) for i in range(3)]
    for x in (x0, x1 - 3): [k.box((x, y0, Z + .1 + 12.2 * i), (x + 3, y1, Z + 12 + 12.2 * i), "planks_old", .4) for i in range(3)]; k.box((x - .6, y0 - 6, Z + .1), (x + 3.6, y0 - 2.6, Z + 44), "walnut_dark", .5)
    R = random.Random(2); k.hills(x0 + 3.1, y0 + .1, x1 - 3.1, y1, 11, lambda x, y: Z + 24 + 34 * ((y - y0) / 70) ** .8 * (1 - .5 * abs((x - (x0 + x1) / 2) / 72) ** 2) + R.uniform(-4, 4), "cellars_coal", bottom=Z + 1); stop(k, x0, y0 - 3, x1, y1, Z, Z + 46)
    k.prop("rusted_spade_01", x0 + 40, y0 - 8.4, Z + .6, 90, tilt=(-9, 0)) if False else None
    for x, y, d, l in ((-2415, -60, 9, 8000), (-1977, -60, 9, 8000), (-1620, -60, 9, 7000), (-1277, 190, 60, 6000), (-1277, -130, 60, 6000)): pendant(k, x, y, T - 1.6, d, l, 1100)
    bulkhead(k, X0, -60, Z + 178, 0, 2200, 600); k.lamp(-1222, -20, Z + 40, 5000, 620, FIRE)
# ================================================================ the ice cellar. Story: the swan for the last ball still waits for its waiters. The one thing: the swan of ice in its niche, under the cold light
def ice(k):
    Z, T = -760, -460; X0, Y0, X1, Y1 = -900, -3000, 900, -1500; xs = [-750, -450, -150, 150, 450, 750]; ys = [-1650, -1950, -2250, -2550, -2850]; A = dict(zf=Z, spring=-586, top=-506, zc=T - 1.2, mat="tile_white", ring="tile_mid", pier="tile_white", base="marble_sea")
    for f, m in ((0, ys), (180, ys), (90, xs)): arcade(k, "ICE CELLAR", f, m, **A)
    arcade(k, "ICE CELLAR", 270, xs, **A, skip=(3,))
    for x in xs: k.box((x - 9, Y0, -484), (x + 9, Y1, T - .2), "white")
    for y in ys: [k.box((a + 8.9, y - 9, -483.6), (b - 8.9, y + 9, T - .3), "white") for a, b in zip([X0 - 9, *xs], [*xs, X1 + 9])]
    for x, y in ((-600, -1800), (600, -1800), (0, -2400), (-600, -2400), (600, -2400), (0, -2925)):        # light wells of thick glass
        w, h = (100, 100) if y > -2900 else (100, 50); k.box((x - w, y - h, T - 3), (x + w, y + h, T - 1.3), "cellars_sky"); n = 4 if h == 100 else 2; k.many([((x - w + 2 * w * i / 4 - 2, y - h - 1, T - 7), (x - w + 2 * w * i / 4 + 2, y + h + 1, T - 2.8)) for i in range(1, 4)] + [((x - w - 1, y - h + 2 * h * i / n - 2, T - 6.6), (x + w + 1, y - h + 2 * h * i / n + 2, T - 2.9)) for i in range(1, n)], "iron_white")
        r = rect(x - w - 7, y - h - 7, x + w + 7, y + h + 7).difference(rect(x - w, y - h, x + w, y + h)); k.slab(r, T - 9, T - 1.2, "iron_white"); k.lamp(x, y, T - 30, 6000 if h == 100 else 5000, 1400, COLD)
    q = rect(X0 + 130, Y0 + 130, X1 - 130, Y1 - 130); k.floor(q.difference(q.buffer(-10, join_style=2)).difference(rect(-91, -1911, 91, -1500)), Z, "marble_sea", up=1.4)        # a line around the free middle
    # the swan
    k.plate((-900, Y0, 1, 0), Polygon([(766, Z + 66), (1034, Z + 66), (1034, -590), *[(900 + 134 * math.cos(math.radians(a)), -590 + 76 * math.sin(math.radians(a))) for a in range(10, 171, 10)], (766, -590)]), .2, 1.6, "mosaic_sea"); k.box((-62, Y0 - .2, Z + .1), (62, Y0 + 96, Z + 30), "marble_sea", 1.5, solid=True); k.box((-68, Y0 - .2, Z + .1), (68, Y0 + 102, Z + 7), "marble", 1.2); k.box((-66, Y0 - .2, Z + 30), (66, Y0 + 100, Z + 35), "marble", 1.4, solid=True); k.prop("mi_cellars_swan", 0, Y0 + 50, Z + 35, 62, 1.3, probed=False); k.text("BALL OF THE 1ST OF MAY", 0, Y0 + 97.4, Z + 19, 90, 15)
    # stacks at the walls
    for x, y, yaw, n in ((X0 + 14, -2100, 0, "a"), (X0 + 14, -2400, 0, "b"), (X0 + 14, -2700, 0, "a"), (X1 - 14, -1800, 180, "a"), (X1 - 14, -2100, 180, "b"), (X1 - 14, -2400, 180, "a")): a = math.radians(yaw); k.prop("mi_cellars_heap_" + n, x + 45 * math.cos(a), y, Z, yaw, probed=False)
    for x, n in ((-300, "b"), (300, "a")): k.prop("mi_cellars_heap_" + n, x, Y0 + 59, Z, 90, probed=False)
    k.prop("mi_cellars_sledge", -560, Y0 + 70, Z, 70, probed=False); k.prop("mi_cellars_sledge", X0 + 60, -1800, Z, 96, probed=False); k.prop("mi_cellars_sledge", X1 - 60, -2690, Z, -80, probed=False)
    for x, y, f in ((X0, -1760, 0), (X0, -1840, 0), (X1, -2660, 180), (X1, -2730, 180), (-640, Y0, 90), (-500, Y0, 90)): k.prop("mi_cellars_tongs", x, y, Z + 92, f)
    tile_board(k, 892, -2900, Z, 180)
    for x in (X0 + 66, X1 - 66):        # the rail with hooks, on rods from the beams
        k.box((x - 1.5, Y0 + 30, -566), (x + 1.5, Y1 - 30, -562), "steel"); [(k.tube([(x, y, -562.4), (x, y, -483)], .8, "iron", 8), k.box((x - 3, y - 3, -485.4), (x + 3, y + 3, -483.5), "iron")) for y in ys]; [k.prop("mi_cellars_hook", x, y, -566, 0) for y in ((-1740, -1775, -2020, -2330, -2470, -2790) if x < 0 else (-1720, -1905, -2180, -2215, -2610, -2760))]
# ================================================================ the boat cave. Story: one boat is left, its tank is full, only the gate is shut. The one thing: the mahogany boat in the daylight of the gate
def roof_rock(k, x0, y0, x1, y1, z, deep, mat, cell=62, seed=3):
    """the rough ceiling of a cave: hangs deeper beside the walls"""
    nx, ny = round((x1 - x0) / cell), round((y1 - y0) / cell); R = np.random.default_rng(seed); big = R.random((ny // 3 + 3, nx // 3 + 3)); X = [x0 + (x1 - x0) * i / nx for i in range(nx + 1)]; Y = [y0 + (y1 - y0) * j / ny for j in range(ny + 1)]; H = {}; F = []; w, e = k.units(mat)
    for i in range(nx + 1):
        for j in range(ny + 1): a, b = j / 3, i / 3; q, p = int(a), int(b); fy, fx = a - q, b - p; v = (big[q, p] * (1 - fx) + big[q, p + 1] * fx) * (1 - fy) + (big[q + 1, p] * (1 - fx) + big[q + 1, p + 1] * fx) * fy; d = min(X[i] - x0, x1 - X[i], Y[j] - y0, y1 - Y[j]); H[i, j] = float(z - 4 - deep * (.5 * v + .2 * R.random()) - deep * 1. * max(0, 1 - d / 210) ** 2)
    uv = ((1, 0, 0, 0), (0, 1, 0, 0), w, e)
    for i in range(nx):
        for j in range(ny):
            c = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]; F.append(((0, 0, 1), [(X[a], Y[b], z) for a, b in c], 1))
            for t in (((0, 1, 2), (0, 2, 3)) if (i + j) % 2 else ((0, 1, 3), (1, 2, 3))): q = [(X[c[s][0]], Y[c[s][1]], H[c[s]]) for s in t]; n = unit(cross(tuple(b - a for a, b in zip(q[0], q[1])), tuple(b - a for a, b in zip(q[0], q[2])))); F.append((tuple(-v for v in n) if n[2] > 0 else n, q, 0, uv))
    for (a, b), n in [(((i, j), (i + 1, j)), (0, s, 0)) for i in range(nx) for j, s in ((0, -1), (ny, 1))] + [(((i, j), (i, j + 1)), (s, 0, 0)) for j in range(ny) for i, s in ((0, -1), (nx, 1))]: F.append((n, [(X[a[0]], Y[a[1]], H[a]), (X[b[0]], Y[b[1]], H[b]), (X[b[0]], Y[b[1]], z), (X[a[0]], Y[a[1]], z)], 1))
    k.mesh(F, [mat, NODRAW], smooth=.5, weld=.005)
def cave(k):
    Z, J, T, W = -340, -270, -40, -288; X0, Y0, X1, Y1 = 1700, -1650, 2800, -600; M = "cellars_rock"; roof_rock(k, X0, Y0, X1, Y1, T - .2, 74, M)
    P = {"w": [(X0, Y1), (X0, -780)], "w2": [(X0, -900), (X0, Y0)], "n": [(X1, Y1), (X0, Y1)], "e": [(X1, Y0), (X1, Y1)]}
    for i, (n, (a, b)) in enumerate(P.items()): k.rock([a, b], J + 92, T - 2, M, 66, 52, 5 + i, out=13)
    k.rock([(X0, -780), (X0, -900)], J + 136, T - 2, M, 50, 50, 21, out=12); k.rock([(X0, Y0), (X1, Y0)], -166, T - 2, M, 60, 52, 31, out=10)        # above the door, above the gates
    for a, b in ((1700, 1750), (1950, 2150), (2350, 2550), (2750, 2800)): k.rock([(a, Y0), (b, Y0)], Z + .5, -150, M, 18, 26, int(a), out=4)
    # the wall of boards behind the jetty, with a shelf of walnut on top
    for (a, b), cut in ((P["w"], 0), (P["w2"], 0), (P["n"], 0), (P["e"], 0)):
        L = math.dist(a, b); g = (*a, (b[0] - a[0]) / L, (b[1] - a[1]) / L); k.plate(g, rect(.6, J + .1, L - .6, J + 90), -.4, 5, "planks_sea", turn=90); k.sweep([(*a, J + 90), (*b, J + 90)], [(0, -2), (8, -2), (10, 0), (10, 2), (9, 3.4), (0, 3.4)], "walnut"); k.sweep([(a[0] + (b[0] - a[0]) * .3 / L, a[1] + (b[1] - a[1]) * .3 / L, J), (b[0] - (b[0] - a[0]) * .3 / L, b[1] - (b[1] - a[1]) * .3 / L, J)], [(0, .1), (6.6, .1), (6.6, 7), (0, 8)], "walnut"); n = max(1, round(L / 104)); [k.box_on(g, L * i / n - 3.4, L * i / n + 3.4, 4.8, 7.6, J + 6, J + 88.4, "walnut") for i in range(1, n)]
    # jetty: boards, a strong edge, posts in the water
    k.floor(rect(X0, -900, X1, Y1), J, "deck", up=1.2); k.floor(rect(X0, Y0, 2000, -900.1), J, "deck", 90, up=1.2); k.floor(rect(2500, Y0, X1, -900.1), J, "deck", 90, up=1.2)
    for g, L in (((2000, -900, 0, -1), 750), ((2500, Y0, 0, 1), 750), ((2500, -900, -1, 0), 500)): g = (g[0], g[1], -g[2], -g[3]) if False else g; 
    for lo, hi, f in (((1999.6, Y0, 0), (2004, -904, 0), 0), ((2496, Y0, 0), (2500.4, -904, 0), 0), ((2000, -904, 0), (2500, -899.6, 0), 0)): k.box((lo[0], lo[1], J - 12), (hi[0], hi[1], J + 1.8), "walnut_dark", .8); k.box((lo[0] + .8 * (hi[0] - lo[0] < 9), lo[1] + .8 * (hi[1] - lo[1] < 9), Z + .2), (hi[0] - .8 * (hi[0] - lo[0] < 9), hi[1] - .8 * (hi[1] - lo[1] < 9), J - 11.8), "cellars_post")
    for x, y in [(2011, y) for y in (-1040, -1200, -1360, -1520, -1636)] + [(2489, y) for y in (-912, -1060, -1210, -1360, -1510, -1636)] + [(2155, -911), (2345, -911)]: k.prop("mi_cellars_bollard", x, y, J + .2, x % 50 * 7, probed=False)
    k.slab(rect(2000, -1684, 2500, -899), W - 1, W, "water"); [k.slab(rect(x, -1716, x + 200, Y0 if x == 2150 else Y0), W - 1, W - .02, "water") for x in (1750, 2550)]; k.slab(rect(2150, -1716, 2350, -1684), W - 1, W, "water")
    # the three gates to the lake: round heads, the third one with bars that never open
    for x in (1750, 2150, 2550): k.arch((x - 50, Y0 + 0, 1, 0), 50, 250, -214, -170.2, M, -79.5, 4)
    k.many([((2550 + 200 * (i + .5) / 17 - 1.3, -1682.3, Z), (2550 + 200 * (i + .5) / 17 + 1.3, -1679.7, -169)) for i in range(17)] + [((2549, -1684, h), (2751, -1678, h + 4)) for h in (Z + 8, -255, -182)], "iron")
    # the boat
    k.prop("mi_cellars_boat", 2250, -1250, W, 270, probed=False); [k.box((x - 3, -1100, J - 12), (x + 3, -904, J - 5.9), "walnut_dark", .5) for x in (2236, 2264)]; [k.prop("mi_cellars_bollard", x, y, J - 21, 30, probed=False) if False else k.cyl(x, y, Z, J - 6, 4.4, "cellars_post", 12) for x in (2236, 2264) for y in (-1085, -1000)]
    rope = lambda a, b, s: k.tube([(a[0] + (b[0] - a[0]) * i / 10, a[1] + (b[1] - a[1]) * i / 10, a[2] + (b[2] - a[2]) * i / 10 - s * (1 - (i / 5 - 1) ** 2)) for i in range(11)], .8, "cellars_hemp", 6); rope((2018, -1200, J + 5), (2216, -1112, J + 3.4), 11); rope((2482, -1210, J + 5), (2284, -1112, J + 3.4), 11)
    # the board at the edge, the post with the button
    for x in (2133, 2367): k.box((x - 4, -910, Z), (x + 4, -903.9, J + 108), "walnut_dark", .8); k.ball(x, -907, J + 110, 4, "brass", 12, 8)
    k.box((2130, -904, -244), (2370, -901, -170), "walnut", .6); k.sweep([(2134, -901, -240), (2134, -901, -174), (2366, -901, -174), (2366, -901, -240)], [(0, -.2), (0, 1), (2, 1), (2, -.2)], "brass", (0, 1, 0), closed=True); k.box((2414, -908, J), (2426, -900, J + 90), "walnut_dark", 1); k.box((2371.6, -903, -203), (2468.4, -899.7, -184), "walnut_dark", .6); k.box((2412.6, -909.4, J + 90), (2427.4, -898.6, J + 93), "brass", .8); k.box((2412.6, -909.4, J + 1), (2427.4, -898.6, J + 5), "brass", .8)
    # what the fishermen left, at the walls. The tackle box of the secret stands in the corner
    k.box((2716, -650, J + .4), (2764, -610, J + 4), "planks_old", .5); k.prop("metal_toolbox", 2740, -629, J + 4, 270, probed=False); k.prop("mi_cellars_net", 2560, Y1 - 5, J + 84, 270, probed=False); k.prop("mi_cellars_oars", 2060, Y1 - 5, J + 62, 270, probed=False); k.prop("lifebuoy", 2250, Y1 - 8.6, J + 46, 270); k.prop("mi_cellars_net", X1 - 5, -1120, J + 84, 180, probed=False); k.prop("mi_cellars_oars", X1 - 5, -1400, J + 60, 180, probed=False); k.prop("mi_cellars_anchor", X0 + 7, -1120, J + 1.2, 0, probed=False)
    for x, y, s in ((1724, -1440, 20), (1730, -1478, 70)): k.prop("barrel_03", x, y, J + 1.2, s)
    k.prop("wooden_crate_02", 1730, -1330, J + 1.2, 86); k.prop("wooden_crate_01", 1729, -1332, J + 19.4, 6); k.prop("mi_cellars_rope", 1748, -1380, J + 1.2, 0, probed=False); k.prop("mi_cellars_rope", 2770, -1260, J + 1.2, 50, probed=False); k.prop("wooden_bucket_01", 2776, -1232, J + 1.2, 30); k.prop("h_lantern", 0, 0) if False else None
    for x, y, f in ((2160, Y1, 270), (2665, Y1, 270), (X0, -1060, 0), (X1, -1000, 180)):        # storm lanterns on iron arms
        a = math.radians(f); u = (math.cos(a), math.sin(a)); q = lambda d, h: (x + u[0] * d, y + u[1] * d, J + h); k.tube([q(4, 84), q(8, 87) if False else q(12, 104), q(30, 112), q(34, 110), q(34, 106.6)], 1, "iron", 8); k.prop("mi_cellars_lantern", *q(34, 91), f, probed=False); k.lamp(*q(34, 99), 4200, 800, WARM)
    for x in (1850, 2250, 2650): k.lamp(x, -1706, -230, 14000 if x == 2250 else 10000, 1500, COLD)
    k.lamp(2110, -1480, W + 22, 4500, 900, "120 235 215")        # the light that the water throws back
# ================================================================ the ways
def ways(k):
    # service stairs: 60 steps down beside the baths. A hand rail, a pipe, ship lamps
    x0, y0, y1 = -900, 690, 770; D = 840; f = lambda d: -480 * d / D; side = lambda y, s, h, r, m: k.tube([(x0 - 8, y + s, f(8) + h), (x0 - D + 8, y + s, f(D - 8) + h)], r, m, 10); side(y0, 5, 38, 1.3, "brass"); side(y1, -6, 118, 3, "copper")
    for i in range(7): d = 60 + 120 * i; k.tube([(x0 - d, y0 - .5, f(d) + 33), (x0 - d, y0 + 5, f(d) + 33), (x0 - d, y0 + 5, f(d) + 37.4)], .6, "brass", 6); k.box((x0 - d - 1.6, y1 - 10, f(d) + 112), (x0 - d + 1.6, y1 + .5, f(d) + 115.4), "iron")
    for d in (210, 640): bulkhead(k, x0 - d, y0, f(d) + 100, 90, 2600, 700)
    for p, a, b, m in k.gray.SOLID:        # whitewash below the blocks of rock that are the ceiling of these stairs, and on their front
        X0_, Y0_, X1_, Y1_ = p.bounds
        if m == "rock" and -1745 < X0_ and X1_ < -965 and Y0_ == 690 and Y1_ == 770 and a > -300: k.box((X0_ + .1, 690.1, a - 2), (X1_ + (1.9 if a + 40 <= b else 0), 769.9, a - .1), "concrete_wall"); (k.box((X1_, 690.1, a), (X1_ + 1.9, 769.9, min(a + 38, b - .1)), "concrete_wall") if min(a + 38, b - .1) > a + 2 else None)
    pendant(k, -1789, 560, -350, 10, 1800, 560)
    for x, r, m in ((-1828, 5, "copper"), (-1816, 3, "iron")): k.tube([(x, 355.5, -364), (x, 770.5, -364)], r, m, 12); [k.box((-1840.5, y - 1.5, -364 - r - 2), (x + r + 1, y + 1.5, -364 - r + .3), "iron") if m == "copper" else None for y in (420, 560, 700)]
    # to the boats: frames of timber hold the rock, then the steps climb to the light
    for x in range(500, 1100, 145):
        for y in (-900, -780): s = 1 if y == -900 else -1; k.box((x - 5, y - .4 * s, -559.9), (x + 5, y + 7 * s, -441), "planks_old", .7)
        k.box((x - 6, -900.4, -441.4), (x + 6, -779.6, -431), "planks_old", .8)
    for x, z in ((935, -441), (645, -441)): k.tube([(x, -840, z - .2), (x, -840, z - 5)], .5, "iron", 6); k.prop("mi_cellars_lantern", x, -840, z - 21, 0, probed=False); k.lamp(x, -840, z - 13, 2600, 700, WARM)
    for x in (1240, 1460):
        h = -560 + 290 * (x - 1100) / 518; z = h + 128; k.box((x - 6, -900.4, z), (x + 6, -779.6, z + 11), "planks_old", .8); [k.box((x - 5, y - .4 * s, h - 12), (x + 5, y + 7 * s, z + .4), "planks_old", .7) for y, s in ((-900, 1), (-780, -1))]; k.tube([(x, -840, z + .3), (x, -840, z - 5)], .5, "iron", 6); k.prop("mi_cellars_lantern", x, -840, z - 21, 0, probed=False)
        k.lamp(x, -840, z - 13, 2600, 700, WARM)
    k.rock([(1100, -780), (1684, -780)][::-1], -262, -121, "rock_dark", 26, 46, 3, out=2) if False else None
    # from the boiler room and from the club to the wine, from the club to the ice
    bulkhead(k, -560 - 200, -640, -470, 270, 1500, 520); bulkhead(k, 90, -1240, -466, 180, 1700, 620)
    for x in (-900, -780, -660): w = [(x, y) for y in (-760, -640)]; [k.box((x - 7, y - .4 * s, -559.9), (x + 7, y + 5 * s, -430.4), "brick_dark") for (_, y), s in zip(w, (1, -1))]; k.arch((x - 7, -760, 0, 1), 5, 115, -470, -430.2, "brick_dark", -14, 0)
    for y in (-1400, -1240, -1080): [k.box((x - .4 * s, y - 7, -559.9), (x + 5 * s, y + 7, -430.4), "tile_white") for x, s in ((-90, 1), (90, -1))]; k.arch((90, y + 7, -1, 0), 5, 175, -480, -430.2, "tile_white", -14, 0)
def build(k): wine(k); boiler(k); ice(k); cave(k); ways(k)
