"""Own models of the lobby, the link and the luggage room. One family: every lamp is a small golden palm with an opal globe, the chandelier is the big one. Names: k.prop("mi_lobby_...")"""
from kit import *
S = lambda a: math.sin(math.radians(a)); C = lambda a: math.cos(math.radians(a))
def leaf(k, at, way, long, wide, mat="brass", thick=.25):
    """one narrow blade, a flat kite with a ridge. way = direction (x, y, z) it grows to"""
    d = Vector(way).normalized(); u = d.cross(Vector((0, 0, 1))); u = (u if u.length > .1 else Vector((1, 0, 0))).normalized(); n = u.cross(d).normalized(); at = Vector(at); r = lambda t, w: [at + d * long * t + u * w, at + d * long * t + n * thick * 2, at + d * long * t - u * w, at + d * long * t - n * thick]
    return k.loft([[at], r(.35, wide / 2), [at + d * long - Vector((0, 0, long * .12))]], mat)
def frond(k, path, rib, n, long, wide, mat="brass", skip=.18):
    """a palm leaf: the stem along path, blades to both sides, shorter at both ends"""
    k.tube(path, [rib * (1 - .6 * i / (len(path) - 1)) for i in range(len(path))], mat, 6); m = len(path) - 1
    for i in range(n):
        t = skip + (1 - skip) * (i + .5) / n; a = t * m; j = min(int(a), m - 1); p = Vector(path[j]).lerp(Vector(path[j + 1]), a - j); d = (Vector(path[j + 1]) - Vector(path[j])).normalized(); u = d.cross(Vector((0, 0, 1))).normalized(); l = long * math.sin(math.pi * min(1, .25 + .75 * t)) ** .6 * (1 if t < .9 else .7) + long * .15
        for s in (-1, 1): leaf(k, p, d * .75 + u * s + Vector((0, 0, -.28)), l, wide, mat)
    leaf(k, path[-1], Vector(path[-1]) - Vector(path[-2]), long * .8, wide, mat)
def globe(k, at, r, up=True, mat="lit_soft"):
    """opal globe in a cup of leaves. up = it stands, else it hangs from at"""
    x, y, z = at; s = 1 if up else -1; n = len(k.parts); k.lathe([(.01, -.4), (r * .3, 0), (r * .62, r * .28), (r * .7, r * .52), (r * .3, r * .5), (.01, r * .45)], "brass", 12); k.ball((0, 0, r * 1.25), r, mat, 14, 8)
    for i in range(6): a = 60 * i; k.loft([[(r * .3 * C(a + q * w), r * .3 * S(a + q * w), z_) for q, z_ in ((-1, .1 * r), (1, .1 * r), (1, .02 * r), (-1, .02 * r))] if 0 else [(q * C(a + b), q * S(a + b), z_), (q * C(a - b), q * S(a - b), z_), ((q + .5) * C(a), (q + .5) * S(a), z_ - .2)] for q, b, z_ in ((r * .5, 12, r * .2), (r * .98, 17, r * .7), (r * 1.06, 10, r * 1.1), (r * 1.22, 2, r * 1.45)) for w in (0,)], "brass")
    [p.turn(x=0 if up else 180).move(x, y, z) for p in k.parts[n:]]
@model("lobby_chandelier", budget=16000, sharp=35)
def chandelier(k):
    """the golden palm. Origin = ceiling, hangs 250 down, 176 wide"""
    k.lathe([(.01, -9), (3, -9), (4, -6.5), (11, -5), (13, -2.5), (17, -1.5), (17.5, .5), (.01, .5)], "gilded", 28); k.tube([(0, 0, -8), (0, 0, -126)], 1.3, "brass", 10)
    for z in (-34, -60, -86): k.ball((0, 0, z), 2.6, "gilded", 12, 6, size=(1, 1, .8))
    k.lathe([(1, -224), (5, -219), (7, -212), (5, -206), (5.6, -200), (8.4, -190), (7, -178), (5, -168), (4.4, -160), (6, -156), (4.2, -152), (3.8, -138), (5.2, -134), (3.6, -130), (3.2, -122), (4.4, -118), (1, -114)], "gilded", 20)
    for n, R, z, top, drop, N, L, w, g in ((12, 84, -152, 26, 12, 13, 17, 3.1, 7.4), (8, 46, -124, 18, 6, 9, 11, 2.3, 5)):
        for i in range(n):
            a = 360 * i / n + (0 if n == 12 else 22.5); u = lambda r, h: (r * C(a), r * S(a), z + h); P = curve([u(3, 0), u(R * .3, top * .75), u(R * .62, top), u(R * .88, top * .55), u(R, -drop)], 9); frond(k, P, 1.25 if n == 12 else .9, N, L, w, "gilded" if n == 12 else "brass")
            if n == 12 or i % 2 == 0: x, y, h = P[-1]; k.tube([(x, y, h + 1), (x, y, h - 7)], .45, "brass", 6); globe(k, (x, y, h - 6.6), g, False)
    k.ring((0, 0, -196), 24, 1.1, "gilded", 32, 8); k.ring((0, 0, -214), 22.5, 1, "brass", 32, 8); k.lathe([(.01, -246), (2, -244), (1.2, -240), (3, -236), (.8, -231), (.01, -230)], "gilded", 14)
    k.lathe([(.01, -233), (8, -231), (15, -226), (20, -219), (22.2, -212), (22.2, -197), (20, -197), (.01, -199)], "lit_soft", 32)        # the bowl
    for i in range(8): a = 45 * i; k.tube(curve([(5.5 * C(a), 5.5 * S(a), -184), (14 * C(a), 14 * S(a), -181), (24 * C(a), 24 * S(a), -196)], 5), .7, "gilded", 6); k.tube(curve([(24 * C(a), 24 * S(a), -196), (23.3 * C(a), 23.3 * S(a), -214), (13 * C(a), 13 * S(a), -228.5), (1.5 * C(a), 1.5 * S(a), -233)], 7), .55, "gilded", 6)
@model("lobby_torch", budget=3000)
def torch(k):
    """lamp on the posts of the stairs: a small palm that carries a globe. 58 high"""
    k.box((0, 0, 1.2), (12, 12, 2.4), "brass", .5); k.lathe([(5, 2.2), (5, 3.4), (2.6, 5), (1.9, 8), (2.5, 9.4), (1.8, 11), (1.5, 24), (1.7, 30), (2.6, 31), (1.6, 33), (1.4, 42)], "brass", 16)
    for i in range(7): a = 360 * i / 7; frond(k, curve([(1.2 * C(a), 1.2 * S(a), 30.5), (5 * C(a), 5 * S(a), 36), (10 * C(a), 10 * S(a), 36.5), (13.5 * C(a), 13.5 * S(a), 31.5)], 6), .5, 6, 5.2, 1.5, "gilded")
    globe(k, (0, 0, 41.5), 6.6)
@model("lobby_sconce", budget=1600)
def sconce(k):
    """wall lamp, origin = its plate on the wall, 16 out"""
    k.lathe([(4.2, -.3), (4.2, .6), (3.4, 1.2), (1.3, 1.6), (.9, 2.6)], "brass", 20, turn=(0, 90, 0)); k.box((.5, 0, -7), (1.2, 2.6, 9), "brass", .4); k.ball((1.2, 0, -12), 1.5, "brass", 10, 6); k.tube(curve([(1.6, 0, 0), (6, 0, -3.4), (10.5, 0, -2.6), (11.5, 0, 2.4)], 8), .65, "brass", 8); globe(k, (11.5, 0, 2), 4.6)
    for s in (-1, 0, 1): frond(k, curve([(1, s * .5, 2), (1.8, s * 2.6, 8), (3, s * 6.4, 12), (5.4, s * 9.4, 12.2)] if s else [(1, 0, 2), (1.2, 0, 8), (2, 0, 14), (4.8, 0, 18)], 5), .42, 5, 4.4, 1.3, "gilded")
@model("lobby_pendant", budget=1500)
def pendant(k):
    """under the gallery. Origin = ceiling, 32 down"""
    k.lathe([(.01, -3), (1.4, -3), (4.6, -1.4), (5, .4), (.01, .4)], "brass", 20); k.tube([(0, 0, -2.6), (0, 0, -15)], .5, "brass", 8); k.ball((0, 0, -9), 1.2, "brass", 10, 6); globe(k, (0, 0, -14.6), 7.2, False)
    for i in range(6): a = 60 * i + 30; frond(k, curve([(.5 * C(a), .5 * S(a), -13), (4 * C(a), 4 * S(a), -11), (8 * C(a), 8 * S(a), -12), (10.5 * C(a), 10.5 * S(a), -15.5)], 5), .4, 4, 4, 1.3, "gilded")
def field(k, x, y, z, w, h, mat="walnut", inner="rosewood"):
    """a raised field in a frame, looks to -x. x = the face it lies on, y, z = its middle"""
    f = 2.6; [k.box((x - .5, y + s * (w - f) / 2, z), (1.6, f, h), mat, .5) for s in (-1, 1)]; [k.box((x - .45, y, z + s * (h - f) / 2), (1.5, w - 2 * f + .1, f), mat, .5) for s in (-1, 1)]
    k.loft([[(x - q, y + a * (w / 2 - f - e), z + b * (h / 2 - f - e)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for q, e in ((-.3, .3), (.05, .3), (.8, 2.6), (.85, 2.8))], inner)
@model("lobby_desk", budget=7000, sharp=40)
def desk(k):
    """reception. Exactly the gray blocks: body x 296..322, y 712..980, top 290..328, arm at y 954..980 to x 420. Origin = (309, 846, 0), the guest stands at -x"""
    L = 268; k.box((0, 0, 3), (24, L - 2, 6), "marble_black", .4); k.box((1, 0, 24.5), (22, L - 4, 39), "walnut", .2); n = 7; w = (L - 8) / n
    for i in range(n): y = -L / 2 + 4 + w * (i + .5); field(k, -10, y, 24, w - 6, 33)
    for i in range(n + 1): y = -L / 2 + 4 + w * i; k.box((-11, y, 24.5), (3.4, 4.4, 36.4), "walnut", .5); k.box((-11.4, y, 8.6), (4.4, 5.6, 4.4), "brass", .5); k.box((-11.6, y, 41), (4.6, 5.6, 3), "brass", .6)
    k.box((-.5, 0, 44), (27.6, L, 3), "walnut", .8); k.box((0, 0, 48), (37.6, L + 11.6, 4), "marble_sea", 1.3, 3); k.box((0, 0, 46), (30, L + 4, 1.4), "brass", .4)
    k.tube([(-18, -L / 2 + 4, 7.5), (-18, L / 2 - 4, 7.5)], 1, "brass", 12); [(k.tube([(-18, y, 7.5), (-15, y, 6.4), (-11, y, 5.2)], .6, "brass", 8), k.ball((-18, y, 7.5), 1.5, "brass", 12, 6)) for y in (-129, -65, 0, 65, 129)]
    k.box((62, 121, 23), (97, 24, 46), "walnut", .3); k.box((62.5, 121, 47.6), (98, 29, 3.2), "marble_sea", 1, 3); [k.box((14 + 24.4 * (i + .5), 132.6, 24), (19, 1.4, 32), "walnut", .5) for i in range(4)]
@model("lobby_bell", budget=900)
def bell(k): k.cyl((0, 0, 0), 2.6, .8, "walnut", 24, .2); k.lathe([(2.3, .7), (2.3, 1), (2.1, 1.7), (1.7, 2.3), (1, 2.8), (.3, 2.9)], "brass", 28); k.cyl((0, 0, 2.7), .2, .7, "brass", 8); k.ball((0, 0, 3.5), .45, "brass", 12, 6)
def sofa(k, L):
    """deep sofa with a round back, origin = middle of the floor, 40 deep, back to -x"""
    V = "velvet_sea"; k.box((1, 0, 6.4), (34, L - 6, 5.6), "walnut", .8); [k.lathe([(1, 0), (1.3, .6), (1.9, 3.9)], "brass", 10, (x, y, 0)) for x in (-14.5, 15.5) for y in (-L / 2 + 6, L / 2 - 6)]
    n = max(2, round(L / 40)); w = (L - 17) / n; [k.pillow((4, -L / 2 + 8.5 + w * (i + .5), 13.6), (31, w - .3, 10), V, n=24, square=.22) for i in range(n)]; [k.pillow((-12, -L / 2 + 8.5 + w * (i + .5), 26.5), (13, w - .3, 22), V, (0, -8, 0), n=24, square=.26) for i in range(n)]
    k.box((-17.4, 0, 22.5), (5, L - 5, 29), V, 2.2, 3); P = [(-17.4, -L / 2 + 3.4, 36.6), (-17.4, L / 2 - 3.4, 36.6)]; k.tube(P, 2.6, V, 12)
    for s in (-1, 1): y = s * (L / 2 - 4.6); k.box((.6, y, 14.8), (36, 6.6, 14), V, 2, 3); k.tube([(-17, y, 22.6), (17.6, y, 22.6)], 4.2, V, 14); k.cyl((17.5, y, 22.6), 3.2, 1, "walnut", 16, .3, (0, 90, 0)); k.ball((18.4, y, 22.6), 1, "brass", 10, 6)
    k.hull_box((0, 0, 19), (40, L, 38))
@model("lobby_sofa", budget=3600, sharp=50)
def sofa_long(k): sofa(k, 130); k.pillow((2, 44, 24.5), (6.5, 17, 16), "velvet_coral", (6, -24, 0), square=.4)
@model("lobby_sofa_small", budget=3000, sharp=50)
def sofa_small(k): sofa(k, 100)
@model("lobby_table", budget=1800)
def table(k):
    """low table 50 x 40 x 16"""
    E = [(24 * math.copysign(abs(C(a)) ** .6, C(a)), 19 * math.copysign(abs(S(a)) ** .6, S(a))) for a in range(0, 360, 12)]; k.plate([(x * 1.04, y * 1.05) for x, y in E], 1.6, "marble_sea", .4, (0, 0, 14.4)); k.plate(E, 2.2, "walnut", .4, (0, 0, 12.3)); k.plate([(x * .78, y * .78) for x, y in E], 1.4, "walnut", .3, (0, 0, 3.6))
    [k.lathe([(1, 0), (1.5, .7), (1.1, 3), (1.1, 11), (1.7, 12.6)], "brass", 12, (x * 16, y * 11, 0)) for x in (-1, 1) for y in (-1, 1)]
@model("lobby_pot", budget=2000, sharp=45)
def pot(k):
    """ribbed bowl of sea green glaze on a brass ring, 60 wide, 26 high, earth inside"""
    k.lathe([(19, 0), (20.5, .8), (20.5, 2.4), (18, 3.4)], "brass", 32); R = [(18, 3), (23.5, 7.5), (27, 13), (28.4, 19), (27.6, 22.6)]; k.loft([[(r * (1 + .025 * (1 if j % 2 else -1)) * C(j * 7.5), r * (1 + .025 * (1 if j % 2 else -1)) * S(j * 7.5), z) for j in range(48)] for r, z in R], "seamid"); k.lathe([(27.2, 22), (29.6, 23), (29.8, 25.2), (28.6, 26), (26.4, 25.4), (26, 23.6), (.01, 24.6)], "brass", 36); k.lathe([(25.9, 22.6), (25.9, 23.9), (14, 25.2), (.01, 25.8)], "earth", 28)
def trunk(k, X, Y, H, body="leather", trim="walnut", lid=.3, straps=2, open_=0):
    """travel trunk, exactly X x Y x H, front = +x, the lid opens around its back edge"""
    h = H * (1 - lid); k.box((0, 0, h / 2), (X - 1, Y - 1, h), body, .6); n = len(k.parts); k.box((0, 0, H - H * lid / 2 + .35), (X - 1, Y - 1, H * lid - 1), body, .8, 3)
    for s in (-1, 1):        # wooden edges, corners of brass
        k.box((s * (X / 2 - .9), 0, H - H * lid + 1.2), (1.9, Y - .2, 1.9), trim, .3); k.box((0, s * (Y / 2 - .9), H - H * lid + 1.2), (X - .4, 1.9, 1.8), trim, .3)
        [k.box((a * (X / 2 - 1.8), s * (Y / 2 - 1.8), H - 1.9), (4, 4, 4), "brass", .6) for a in (-1, 1)]
    for i in range(straps): y = Y * (-.27 + .54 * i / max(1, straps - 1)); k.box((0, y, H - .3), (X - 2, 2.2, .7), trim, .2); k.box((X / 2 - .5, y, H - H * lid / 2), (.9, 2.2, H * lid - .6), trim, .2)
    lidp = k.parts[n:]
    if open_: [p.move(X / 2, 0, -h).turn(y=-open_).move(-X / 2, 0, h) for p in lidp]
    for s in (-1, 1):
        k.box((s * (X / 2 - .9), 0, h - 1), (1.8, Y - .2, 1.9), trim, .3); k.box((0, s * (Y / 2 - .9), h - 1), (X - .4, 1.8, 1.8), trim, .3)
        [k.box((a * (X / 2 - 1.8), s * (Y / 2 - 1.8), 1.9), (4, 4, 4), "brass", .6) for a in (-1, 1)]
        k.tube([(-4, s * (Y / 2 - .7), h * .6), (-3, s * (Y / 2 + .2), h * .52), (3, s * (Y / 2 + .2), h * .52), (4, s * (Y / 2 - .7), h * .6)], .5, "leather", 6)
    for i in range(straps): y = Y * (-.27 + .54 * i / max(1, straps - 1)); k.box((X / 2 - .5, y, h / 2 - .6), (.9, 2.2, h - 2.6), trim, .2); k.box((X / 2, y, h - 2.4), (1, 3, 3.4), "brass", .3)
    k.box((X / 2 - .1, 0, h - 2), (.9, 4.4, 5), "brass", .3)
TRUNKS = dict(a=(40, 80, 22, "leather", "walnut", .32), b=(50, 70, 40, "leather_sea", "oak", .3), c=(40, 50, 30, "canvas", "leather", .34), d=(60, 70, 60, "leather", "oak", .25), e=(50, 70, 34, "leather_sea", "walnut", .3), f=(40, 40, 30, "leather", "oak", .35))
for q, (X, Y, H, a, b, l) in TRUNKS.items(): model("lobby_trunk_" + q, budget=1700)(lambda k, v=(X, Y, H, a, b, l): trunk(k, *v, straps=3 if v[1] > 60 else 2))
@model("lobby_trunk_open", budget=2600)
def trunk_open(k):
    """36 (y) x 32 x 16, not yet closed: shirts, a coral scarf over the edge"""
    trunk(k, 32, 36, 17, "canvas", "leather", .36, 2, 68); z = 10.9
    k.pillow((-2, -7, z + 1), (20, 15, 4.4), "linen", (0, 0, 4), square=.25); k.pillow((1, 8.5, z + .9), (22, 14, 3.8), "stripe_sea", (0, 0, -5), square=.25); k.pillow((-3, 0, z + 2.8), (14, 11, 3), "paper", (0, 0, 12), square=.2)
    k.loft([[(x, y - w, h), (x, y + w, h), (x - .5, y + w, h - .6), (x - .5, y - w, h - .6)] for x, y, w, h in ((2, 2, 2.5, z + 4), (8, 3, 3.4, z + 3.3), (14, 4, 3.2, z + 1.6), (17, 4.5, 2.9, z + .2), (17.5, 5, 3.3, 6), (17.6, 5.6, 3.9, 2.6))], "velvet_coral")
def suitcase(k, L, W, H, body, trim):
    """lying, handle to +x. W deep (x), L long (y), H thick"""
    k.box((0, 0, H / 2), (W, L, H), body, 1.4, 3); k.box((0, 0, H * .58), (W + .5, L + .5, .9), trim, .25)
    for s in (-1, 1): k.box((0, s * L * .29, H / 2), (W + .7, 1.9, H + .6), trim, .3); k.box((W / 2 + .5, s * L * .29, H * .58), (.7, 2.8, 2.6), "brass", .25); k.box((W / 2 + .3, s * L * .13, H * .5), (.9, 1.6, 1.6), "brass", .2); [k.box((a * (W / 2 - 1.1), s * (L / 2 - 1.1), H / 2), (3.2, 3.2, H + .3), trim, .8) for a in (-1, 1)]
    k.tube(curve([(W / 2 + .4, -L * .13, H * .5), (W / 2 + 2.4, -L * .1, H * .5), (W / 2 + 2.8, 0, H * .5), (W / 2 + 2.4, L * .1, H * .5), (W / 2 + .4, L * .13, H * .5)], 8), .55, trim, 7)
for q, v in dict(a=(28, 18, 8, "leather", "walnut_dark"), b=(24, 16, 7, "canvas", "leather"), c=(32, 20, 10, "leather_sea", "leather"), d=(20, 14, 6.5, "velvet_coral", "leather")).items(): model("lobby_case_" + q, budget=1300)(lambda k, v=v: suitcase(k, *v))
@model("lobby_hatbox", budget=900)
def hatbox(k): k.cyl((0, 0, 0), 9, 9, "stripe_sea", 28); k.cyl((0, 0, 7.8), 9.5, 3, "sea", 28, .4); k.tube([(-9.3, 0, 5), (-9.6, 0, 10.9), (0, 0, 11), (9.6, 0, 10.9), (9.3, 0, 5)], .35, "velvet_coral", 6)
@model("lobby_capital", budget=1500)
def capital(k):
    """capital of a flat pillar: three rows of palm leaves. 30 wide, 32 high, its back on the wall (x = 0), origin = lower middle"""
    k.box((3, 0, 1.4), (6.6, 25, 2.4), "white", .8, 3); k.box((2.6, 0, 14), (5.4, 21, 24), "white", .3)
    for z, n, w, h, o in ((2.4, 5, 4.5, 11, 4.4), (8, 4, 5, 13, 4.8), (14, 5, 4.8, 12, 5)):
        for i in range(n): y = (i - (n - 1) / 2) * w; k.loft([[(o + b, y + s * c, z + t) for s, b2, b in ((-1, 0, a), (0, 1, a + .9), (1, 0, a), (0, 0, a - 1.6))] for t, c, a in ((0, w * .34, 0), (h * .5, w * .52, .9), (h * .82, w * .4, 2.3), (h, w * .1, 4))], "white")
    for s in (-1, 1): k.scroll((6, s * 6.5, 15), 11, "white", (0, 0, 90 * s), 1.4, .11); k.box((3.4, s * 11.6, 23), (6, 3, 6), "white", .6)
    k.box((4, 0, 27.2), (9, 27, 2.4), "white", .7); k.box((4.6, 0, 30.3), (10.4, 30, 4.2), "white", 1, 3)
@model("lobby_console", budget=900)
def console(k):
    """scroll below the gallery, its back (x = 0) against a beam or wall, top at 0, 20 out, 26 high, 9 wide"""
    P = [(0, 0), (20, 0), (20, -3), (18.4, -6), (13, -8.4), (8.6, -12), (7, -17), (7, -21), (5, -25), (2, -26), (0, -26)][::-1]; k.plate([(x, z) for x, z in P], 7, "white", .5, (0, 3.5, 0), (90, 0, 0)); [k.cyl((14.6, 4.3 * 1, -4.6) if 0 else (14.8, s * 3.4, -4.4), 3, 1.1, "white", 16, .3, (-90 * s, 0, 0)) for s in (-1, 1)]; [k.cyl((4, s * 3.4, -21), 2.6, 1.1, "white", 16, .3, (-90 * s, 0, 0)) for s in (-1, 1)]; k.box((10.2, 0, .7), (21, 9, 1.6), "white", .4)
@model("lobby_rose", budget=5000)
def rose(k):
    """plaster flower of the ceiling around the chain, 76 wide, origin = ceiling"""
    k.lathe([(.01, -2.4), (12, -2.4), (14, -1.4), (15, 0), (.01, 0)], "white", 32); k.ring((0, 0, 0), 37, 1.5, "gilded", 48, 8)
    for i in range(16): a = 22.5 * i; n = len(k.parts); k.loft([[(x, -w, .3), (x, -w * .6, -t), (x, 0, -t - .8), (x, w * .6, -t), (x, w, .3)] for x, w, t in ((13, 1.6, .6), (20, 3.4, 2), (28, 4, 2.6), (33, 2.6, 2), (36, .4, .5))], "white"); [p.turn(z=a) for p in k.parts[n:]]
def curtain(k, side):
    """half a pair for the tall windows: 424 high (origin = its foot at the outer edge, on the wall), side = the way to the middle of the window (+1 = +y). It falls from the rod and is tied at 140"""
    n = 44; H = 424; out = []
    def line(z):
        t = z / H; tie = 140 / H; w = 30 - 15 * math.exp(-((t - tie) / .10) ** 2) + (9 * max(0, (t - tie) / (1 - tie)) ** 1.6 if t > tie else 3 * (1 - t / tie)); return w, 1.9 - .5 * math.exp(-((t - tie) / .06) ** 2)
    for z in (0, 30, 70, 100, 122, 134, 140, 146, 158, 180, 215, 260, 310, 360, 400, H):
        w, d = line(z); f = [(4.6 + d * math.sin(i / n * 2 * math.pi * 7 + .5 * math.sin(z * .013)) * (1 if 0 < i < n else .5), side * w * i / n) for i in range(n + 1)]; out.append([(x, y, z) for x, y in f] + [(x - .7, y, z) for x, y in f[::-1]])
    k.loft(out, "velvet_sea"); w = line(140)[0]; k.lathe([(1, -2), (1.06, -1), (1.06, 1), (1, 2)], "gilded", 20, (4.4, side * w / 2, 140), squash=1).size(1) if 0 else k.loft([[(4.4 + 3.6 * C(a) * q, side * w / 2 + (w / 2 + .9) * S(a) * q, 140 + h + 1.5 * S(a) * side) for q, h in ((1, -1.8), (1.06, 0), (1, 1.8), (.8, 1.8), (.8, -1.8))] for a in range(0, 360, 20)], "gilded", closed=True)
    k.ball((8, side * w * .35, 137), 1.5, "gilded", 10, 6); k.lathe([(.01, -15), (1.5, -14.5), (1.1, -6), (1.4, -4), (.7, 0)], "gilded", 12, (8.4, side * w * .35, 136)); k.tube([(0, side * 1, 146), (2.6, side * .6, 144), (4.4, side * .4, 141)], .5, "brass", 6)
@model("lobby_curtain_r", budget=3200, sharp=60)
def curtain_r(k): curtain(k, 1)
@model("lobby_curtain_l", budget=3200, sharp=60)
def curtain_l(k): curtain(k, -1)
@model("lobby_grille", budget=4200)
def grille(k):
    """one field of the lift cage: 87 wide (y), 104 high, flat in the plane x = 0, origin = lower middle"""
    M = "gilded"; W, H = 87, 104; [k.box((0, 0, z), (2, W, 2.4), M, .4) for z in (1.2, H - 1.2)]
    for i in range(8): y = -W / 2 + 6 + (W - 12) * i / 7; k.box((0, y, H / 2 if i not in (3, 4) else 16), (.9, .9, H - 3 if i not in (3, 4) else 28), "brass", .15)
    P = curve([(0, 0, 30), (0, 0, 52), (0, 0, 70)], 4); k.tube(P, [1.3, 1.2, 1.1, 1, .8], M, 8); k.ring((0, 0, 31), 4, .7, M, 20, 6, (0, 90, 0)); k.tube([(0, -32.5, 31), (0, 32.5, 31)], .7, M, 8)        # a palm in the middle
    for a in (-78, -46, -16, 16, 46, 78): L = 27; frond(k, curve([(0, 0, 69), (0, L * .5 * S(a), 69 + L * .5 * C(a) + 3), (0, L * .9 * S(a), 69 + L * .8 * C(a) + 1), (0, L * 1.08 * S(a), 66 + L * .8 * C(a) - 3)], 5), .6, 6, 7, 1.9, M) if 0 else flat_frond(k, a, L)
    for s in (-1, 1): k.scroll((0, s * 1, 34), 15, M, (0, 0, 90 * s), 1.5, .06); k.scroll((0, s * 17, 33), 12, M, (0, 0, 90 * s), 1.5, .06)
def flat_frond(k, a, L):
    """a leaf that stays in the plane of the grille"""
    P = curve([(0, 0, 69), (0, L * .5 * S(a), 70 + L * .55 * C(a) + 2), (0, L * 1.02 * S(a), 68 + L * .85 * C(a) - 5 * abs(S(a)))], 6); k.tube(P, [.8, .75, .7, .6, .5, .45, .3], "gilded", 6)
    for i in range(1, 6):
        p, d = P[i], (P[i + 1] - P[i - 1]).normalized(); u = Vector((0, -d.z, d.y))
        for s in (-1, 1): w = (d * .8 + u * s).normalized(); v = Vector((0, -w.z, w.y)); l = 7.5 - .7 * i; k.loft([[p + v * .2, p + Vector((.3, 0, 0)), p - v * .2, p - Vector((.3, 0, 0))], [p + w * l * .45 + v, p + w * l * .45 + Vector((.45, 0, 0)), p + w * l * .45 - v, p + w * l * .45 - Vector((.45, 0, 0))], [p + w * l]], "gilded")
@model("lobby_clock", budget=2500)
def clock(k):
    """round wall clock with a wreath, 44 wide, looks to +x, back on the wall. It stopped at twenty to five, the hour of the police"""
    F = (0, 90, 0); k.lathe([(17, -.3), (17.6, 1.4), (16.6, 2.6), (15, 3.2), (14, 2.4), (13.8, 1.6), (.01, 1.6)], "gilded", 40, turn=F); k.cyl((1.4, 0, 0), 13.6, .6, "porcelain", 40, turn=F)
    for i in range(12): a = 30 * i; k.box((2.15, 11.4 * S(a), 11.4 * C(a)), (.4, 1.1 if i % 3 else 1.8, 2.6 if i % 3 else 3.6), "ink", 0, turn=(-a, 0, 0))
    for l, w, a in ((7.4, 1.3, 140), (10.4, .9, 240)): k.box((2.5 if l > 8 else 2.35, l / 2 * S(a), l / 2 * C(a)), (.3, w, l), "ink", 0, turn=(-a, 0, 0))
    k.cyl((2, 0, 0), 1.1, 1, "brass", 14, .2, F)
    for s in (-1, 1):
        for i in range(9): a = 196 - 17 * i; r = 16.9; leaf(k, (1, s * r * S(a), r * C(a)), (.25, s * (-C(a) + .5 * S(a)), S(a) + .5 * C(a)), 9, 3, "gilded", .5)
    k.ball((1.4, 0, -19.6), 2.3, "gilded", 12, 6)
