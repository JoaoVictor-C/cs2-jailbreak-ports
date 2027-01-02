"""Own models of the Grand Salon, the stage and the cinema: what is soft, turned or carved. +x = front"""
from kit import *
TAU = 2 * math.pi
ease = lambda t: t * t * (3 - 2 * t)
def drape(k, side, W, top, tie, bottom, mat, folds=7, trim="gilded", tied=.24, foot=.42, deep=6., n=34, back=1.8, at=7):
    """a curtain pulled to one side. It hangs from top(u) (u = 0 at the frame, 1 in the middle of the window), is held together at the height tie and falls to bottom. side = 1: its frame lies at y = 0 and the cloth goes to +y"""
    U = [i / (n - 1) for i in range(n)]; V = [0, .05, .13, .24, .38, .52, .64, .73, .8, .84, .9, .96, 1]
    def point(u, v, off):
        q = min(1, v / .8); w = (tied + (1 - tied) * (1 - q) ** .62) if v <= .8 else tied + (foot - tied) * ease((v - .8) / .2) ** .7; z = top(u) + (tie - top(u)) * q if v <= .8 else tie + (bottom - tie) * (v - .8) / .2
        z -= (1 - abs(2 * q - 1)) * u * 26 if v <= .8 else 0; a = deep * (.45 + .55 * (1 - q)) if v <= .8 else deep * (.45 + .4 * (v - .8) / .2)        # the free edge hangs through
        return (at + off + a * math.sin(TAU * folds * u + 1.1 * v) + .3 * a * math.sin(TAU * folds * 2.3 * u + 4 * v), side * W * w * u, z)
    def part(V, m, grow=0): k.loft([[point(u, v, back / 2 + grow) for u in U] + [point(u, v, -back / 2 - grow) for u in U[::-1]] for v in V], m)
    part(V[:-1], mat); part([.962, .985, 1], trim, .25)
    w = W * tied; k.tube([(at + (deep * .7 + 2) * math.sin(a), side * (w / 2 + (w / 2 + 2.5) * -math.cos(a)), tie + 3 * math.cos(a)) for a in [TAU * i / 16 for i in range(16)]], 1.3, trim, 6, True)
    k.lathe([(.3, 0), (1.6, -1.5), (1.9, -4), (1, -5.5), (1.7, -7), (2.6, -17)][::-1], trim, 10, (at + deep * .7 + 3.4, side * w * .62, tie - 1)); return point
def arched(half, spring, rise): return lambda u: spring + rise * math.sqrt(max(0, 1 - ((1 - u) * .96) ** 2))
@model("salon_drape_l", budget=3000, sharp=70)
def drape_l(k): drape(k, 1, 124, arched(130, 392, 124), 176, 3, "velvet_coral")
@model("salon_drape_r", budget=3000, sharp=70)
def drape_r(k): drape(k, -1, 124, arched(130, 392, 124), 176, 3, "velvet_coral", folds=6.6)
loge = dict(W=68, top=lambda u: 218 + 64 * math.sqrt(max(0, 1 - ((1 - u) * .96) ** 2)), tie=122, bottom=39.5, mat="velvet_coral", folds=5, n=26, deep=4, at=5)        # for the boxes: ends behind their cushion
@model("salon_loge_l", budget=2400, sharp=70)
def loge_l(k): drape(k, 1, **loge)
@model("salon_loge_r", budget=2400, sharp=70)
def loge_r(k): drape(k, -1, **loge)
@model("salon_stage_l", budget=4200, sharp=70)
def stage_l(k): drape(k, 1, 300, lambda u: 424, 128, 1, "velvet_sea", 11, tied=.3, foot=.4, deep=9, n=66, at=12, back=3.6)
@model("salon_stage_r", budget=4200, sharp=70)
def stage_r(k): drape(k, -1, 300, lambda u: 424, 128, 1, "velvet_sea", 10.6, tied=.3, foot=.4, deep=9, n=66, at=12, back=3.6)
def swag(k, W, H, mat, trim="gilded", rows=5, n=18):
    """one bow of cloth between two points, top at z = 0"""
    M = rows * 4 + 1
    def p(t, j, off, drop=0):
        r = j / (M - 1); s = 1 - abs(2 * t - 1) ** 2.2; z = -r * (14 + (H - 14) * s) - drop; x = 6 + 5 * r * (1 - r) * 4 * s + 2.6 * math.sin(TAU * rows * r) * (.35 + .65 * s) + off; return (x, (t - .5) * W, z)
    T = [i / n for i in range(n + 1)]; k.loft([[p(t, j, .7) for j in range(M)] + [p(t, j, -.7) for j in range(M)][::-1] for t in T], mat)
    k.loft([[p(t, M - 1, 1.3, -1.5), p(t, M - 1, 1, 9), p(t, M - 1, -1, 9), p(t, M - 1, -1.3, -1.5)] for t in [.004 + .992 * t for t in T]], trim)
@model("salon_swag", budget=2600, sharp=75)
def swag_(k):
    swag(k, 180, 74, "velvet_sea")
@model("salon_jabot", budget=700, sharp=75)
def jabot(k):
    """the end of cloth between two bows, with rosette and tassel, top at z = 0"""
    Y = [i / 10 for i in range(11)]; x = lambda q: 3 * math.sin(q * 9.4); k.loft([[(x(q) + .8, (-10 + 20 * q) * (1 - .5 * t), -t * 92) for q in Y] + [(x(q) - .8, (-10 + 20 * q) * (1 - .5 * t), -t * 92) for q in Y[::-1]] for t in (0, .3, .7, 1)], "velvet_sea")
    k.ball((3.4, 0, -8), 5.5, "gilded", 12, 6, size=(.5, 1, 1)); k.lathe([(.01, -20), (3.4, -19), (2.4, -8), (1.2, -5), (2, -2), (1.2, 2)], "gilded", 10, (0, 0, -91))
@model("salon_cine_l", budget=4200, sharp=70)
def cine_l(k): drape(k, 1, 250, lambda u: 440, 150, 1, "velvet_wine", 10, tied=.3, foot=.42, deep=8, n=48, at=11)
@model("salon_cine_r", budget=4200, sharp=70)
def cine_r(k): drape(k, -1, 250, lambda u: 440, 150, 1, "velvet_wine", 9.6, tied=.3, foot=.42, deep=8, n=48, at=11)
@model("salon_chandelier", budget=15000, sharp=50)
def chandelier(k):
    """the great one: a crown, a skirt and a bowl of strings of crystal, 20 lamps. Origin at the ceiling, 270 wide, 172 high"""
    G, L = "gilded", "lit_soft"; k.lathe([(.01, -11), (4, -10), (7, -7), (15, -4), (20, -2.6), (22, 0)], G, 28); k.tube([(0, 0, -8), (0, 0, -40)], 1.6, G, 10); [k.ball((0, 0, z), 4, G, 14, 8, size=(1, 1, .8)) for z in (-18, -29)]
    def band(r, z, h, t=2.2, m=G, n=56): k.loft([[((r + d) * math.cos(a), (r + d) * math.sin(a), z + e) for d, e in ((0, 0), (t, .8), (t * .6, h * .5), (t, h - .8), (0, h), (-1, h), (-1, 0))] for a in [TAU * i / n for i in range(n)]], m, closed=True)
    band(30, -43, 7, 2.6, n=36); band(86, -101, 9, 3.4); band(56, -122, 4, 2, n=40); [k.tube([(0, 0, -40), (31 * math.cos(a), 31 * math.sin(a), -40)], .9, G, 6) for a in [TAU * i / 6 for i in range(6)]]
    def strings(n, r0, z0, r1, z1, sag, r=.95, m=L, seg=5, a0=0.):
        for i in range(n):
            a = TAU * (i + a0) / n; P = []
            for j in range(seg + 1): t = j / seg; q = r0 + (r1 - r0) * t ** (1 / sag); z = z0 + (z1 - z0) * t ** sag; P.append((q * math.cos(a), q * math.sin(a), z))
            k.tube(P, [r * .7] + [r] * (seg - 1) + [r * .7], m if i % 3 else "porcelain", 4)
    strings(48, 30, -42, 86, -93, .62); strings(40, 85, -100, 57, -119, 1.5, .9, seg=3); strings(28, 55, -121, 9, -152, 1.9, .95, seg=4); strings(20, 27, -43, 50, -90, .8, .8, a0=.5, seg=3)
    k.lathe([(.01, -172), (2.6, -168), (3.4, -164), (1.4, -159), (7, -155), (10.5, -152), (9, -149), (1, -146)], G, 18); k.ball((0, 0, -70), 15, "lit", 16, 10, size=(1, 1, 1.5))
    def arm(r0, z0, out, up):
        P = curve([(r0, 0, z0), (r0 + out * .4, 0, z0 - 13), (r0 + out * .85, 0, z0 - 10), (r0 + out, 0, z0 + up - 7), (r0 + out, 0, z0 + up)], 12); k.tube(P, [1.7 - .07 * i for i in range(len(P))], G, 6); x, z = r0 + out, z0 + up
        k.lathe([(.8, 0), (5.4, 2), (5.8, 3), (1.8, 3.2)], G, 12, (x, 0, z)); k.cyl((x, 0, z + 3), 1.5, 9, "porcelain", 8); k.lathe([(1, 0), (2.5, 3), (1.7, 6.5), (.01, 10)], "lit", 10, (x, 0, z + 12)); k.lathe([(.01, -9), (1.7, -5), (.01, 0)], L, 6, (x, 0, z))
    A = k.group(lambda: arm(88, -95, 42, 12)); k.again(A, *[(0, 0, 0, 360 * i / 14) for i in range(1, 14)]); B = k.group(lambda: arm(31, -39, 27, 10)); [p.turn(z=12) for p in B]; k.again(B, *[(0, 0, 0, 360 * i / 7) for i in range(1, 7)])
    for i in range(28): a = TAU * (i + .5) / 28; k.lathe([(.01, -10), (1.8, -6), (.01, 0)], L, 5, (87 * math.cos(a), 87 * math.sin(a), -101))
@model("salon_sconce", budget=2400, sharp=45)
def sconce(k):
    """three candles in front of a small golden sun. Origin on the wall"""
    k.plate([(r * math.cos(a) * .8, r * math.sin(a)) for i in range(32) for a in [TAU * i / 32] for r in [(13.5 if math.sin(a) < 0 else 15) if i % 2 == 0 else 8.5]], .8, "gilded", at=(.2, 0, 4), turn=(90, 0, 90)); k.ball((1, 0, 4), 6.4, "gilded", 18, 8, size=(.4, 1, 1)); k.lathe([(.01, -19), (1.6, -17), (.9, -14.5), (2.4, -11), (1.6, -6)], "gilded", 12, (2, 0, 0))
    for y, h, o in ((-11, 0, 8), (0, 3, 12), (11, 0, 8)):
        P = curve([(2, y * .15, -6), (o * .6, y * .5, -11), (o, y, -6), (o, y, h)], 10); k.tube(P, .8, "gilded", 6); k.lathe([(.5, 0), (3.1, 1.4), (3.3, 2.2), (1.1, 2.4)], "gilded", 12, (o, y, h)); k.cyl((o, y, h + 2), 1, 8, "porcelain", 8); k.lathe([(.7, 0), (1.9, 2.4), (1.3, 5), (.01, 8)], "lit", 10, (o, y, h + 10)); k.lathe([(.01, -6), (1, -3), (.01, 0)], "lit_soft", 6, (o, y, h))
@model("salon_capital", budget=2200, sharp=45)
def capital(k):
    """head of a flat pilaster, 52 wide below, 36 high, back at x = 0"""
    bell = lambda q, z, d: [(0, -q, z), (d, -q, z), (d, q, z), (0, q, z)]; k.loft([bell(25, 0, 5.4), bell(25.6, 10, 6), bell(28, 22, 8), bell(33, 30, 11)], "white"); k.box((6, 0, 1.4), (13, 55, 3.6), "gilded", .9); k.box((7, 0, 33.2), (15, 70, 5.4), "gilded", 1.2)
    def leaf(y, h, w, d): k.loft([[(d + o + b * 7 * t * t * t, y + s * w * f, 3 + h * t - (b * 3 if t == 1 else 0)) for s, o in ((-1, 0), (-.5, 1.2), (0, .5), (.5, 1.2), (1, 0), (0, -.9))] for t, f, b in ((0, .55, 1), (.3, 1, 1), (.65, .8, 1), (.88, .5, 1), (1, .12, 1))], "gilded")
    for y in (-18, 0, 18): leaf(y, 15, 8.4, 6.2)
    for y in (-9, 9): leaf(y, 23, 7, 6.6)
    for s in (-1, 1): k.tube([(8.5 + 2.5 * t, s * (33 - 8 * (1 - .78 * t) * math.cos(t * TAU * 1.35) - 5), 22 + 8 * (1 - .78 * t) * math.sin(t * TAU * 1.35)) for t in [i / 16 for i in range(17)]], [1.7 - .9 * i / 16 for i in range(17)], "gilded", 6)
@model("salon_balcony", budget=5000, sharp=45)
def balcony(k):
    """a box of the theatre, 200 wide. Origin on the wall, at its floor"""
    A = [math.radians(-90 + 180 * i / 24) for i in range(25)]; ring = lambda q, z, b=0: [(50 * q * math.cos(a) if math.cos(a) > 1e-6 else b, 100 * q * math.sin(a), z) for a in A]
    k.loft([ring(.12, -58), ring(.2, -52), ring(.42, -40), ring(.8, -18), ring(.95, -8), ring(.95, -5)], "white"); k.loft([ring(1, -5, -.4), ring(1.03, -3, -.4), ring(1, 0, -.4), ring(.93, 1.5, -.4)], "gilded"); k.loft([ring(.9, 1), ring(.95, 14), ring(.9, 34)], "white"); k.loft([ring(.95, 34, -.4), ring(1.01, 36, -.4), ring(1.01, 39, -.4), ring(.9, 40, -.4)], "gilded"); k.tube([(46 * math.cos(a), 92 * math.sin(a), 42) for a in A], 4, "velvet_coral", 8)
    for i in range(6):        # garlands
        a0, a1 = math.radians(-82 + 27.4 * i), math.radians(-82 + 27.4 * (i + 1)); P = [(49 * math.cos(a), 97.5 * math.sin(a), 28 - 13 * math.sin(math.pi * t)) for t in [j / 8 for j in range(9)] for a in [a0 + (a1 - a0) * t]]; k.tube(P, [.9 + 1.5 * math.sin(math.pi * j / 8) for j in range(9)], "gilded", 6)
    for i in range(7): a = math.radians(-82 + 27.4 * i); k.ball((48.5 * math.cos(a), 97 * math.sin(a), 29), 3.2, "gilded", 10, 6)
    for i in range(1, 8): a = math.radians(-90 + 22.5 * i); k.tube([(50 * q * math.cos(a), 100 * q * math.sin(a), z) for q, z in ((.16, -57), (.24, -51.5), (.45, -39.5), (.82, -17.5), (.965, -8))], [.8, 1, 1.4, 1.8, 1.5], "gilded", 6)
    k.lathe([(.01, -70), (3.4, -67), (4, -63), (2, -60), (7, -57)], "gilded", 12, (3, 0, 0), squash=1)
@model("salon_chair", budget=2000, sharp=45)
def chair(k):
    """light golden ball chair with a coral cushion"""
    G = "gilded"; S = 7.6
    for y in (-S, S): k.tube([(7.4, y, 0), (7.4, y, 9), (7.2, y, 17)], [.6, .85, .95], G, 7); k.tube([(-8.4, y * .95, 0), (-7.4, y * .95, 17), (-9, y * .92, 28), (-11, y * .9, 37)], [.6, .95, .8, .7], G, 7)
    for z in (5.5, 10): k.tube([(7.4, -S, z), (7.4, S, z)], .45, G, 6); [k.tube([(7.4, y, z + 1), (-7.9, y * .95, z + 1)], .45, G, 6) for y in (-S, S)]
    k.box((0, 0, 17.3), (17, 17.4, 1.5), G, .5); k.pillow((.2, 0, 19), (16, 16.4, 3.4), "velvet_coral", n=16, rows=6, square=.3)
    for z, x in ((24, -8.2), (34, -10.3), (36.6, -10.9)): k.tube([(x, -S * .92, z), (x - .6, 0, z + .2), (x, S * .92, z)], .6, G, 6)
    for y in (-4.5, -1.5, 1.5, 4.5): k.tube([(-8.6, y, 24), (-10.7, y, 34)], .38, G, 6)
    k.hull_box((-1, 0, 10), (18, 17, 20)); k.hull_box((-9.6, 0, 27), (4, 16, 20))
def table(k, glasses, lamp=True):
    n = 44; R = lambda z, a, i: (26.5 + (30 - z) * .16 + (1.9 * math.sin(a * 11) + .8 * math.sin(a * 5)) * (30 - z) / 30); rows = [[(R(z, a, i) * math.cos(a), R(z, a, i) * math.sin(a), z) for i in range(n) for a in [TAU * i / n]] for z in (.4, 8, 18, 27)]
    k.loft(rows + [[(26 * math.cos(TAU * i / n), 26 * math.sin(TAU * i / n), 29.8) for i in range(n)], [(24.8 * math.cos(TAU * i / n), 24.8 * math.sin(TAU * i / n), 30.4) for i in range(n)]], "cloth"); k.cyl((0, 0, 30.3), 15, .35, "velvet_coral", 28, .1)
    if lamp: k.lathe([(4, 30.6), (4, 31.2), (1.2, 32), (.6, 34), (.9, 37), (.5, 41)], "gilded", 14); k.lathe([(6.4, 39), (3.2, 47), (.01, 47.3)], "lit_soft", 18); k.ring((0, 0, 39), 6.4, .35, "gilded", 18, 5)
    for x, y, lying in glasses:
        g = k.group(lambda: k.lathe([(1.5, 0), (1.4, .25), (.25, .6), (.22, 3.6), (1.4, 4.4), (2.3, 5.4), (2.35, 6.4)], "glass_sea", 10)); [(p.turn(0, 97, 50).move(x, y, 32.9) if lying else p.move(x, y, 30.45)) for p in g]
    k.hull_cyl((0, 0, 0), 26, 30)
@model("salon_table", budget=1900, sharp=60)
def table_(k): table(k, ((18, 4, 0), (-8, 17, 0), (-15, -11, 0)))
@model("salon_table_b", budget=2400, sharp=60)
def table_b(k):
    table(k, ((19, -5, 1), (4, 19, 0)), False); k.lathe([(5, 30.6), (5.6, 32), (6.6, 40), (6.9, 40.4), (6.2, 40.4), (5.4, 37), (.01, 36.8)], "mirror", 18); [k.ring((0, s * 6.9, 38), 1.3, .3, "gilded", 12, 5, (0, 90, 0)) for s in (-1, 1)]; k.lathe([(1.7, 0), (1.9, .6), (1.9, 7), (.75, 10), (.6, 13.5), (.8, 13.7), (.8, 14.6)], "leather_sea", 12, (1, .5, 34), (14, 9, 0))
    for x, y, a in ((-16, 6, 20), (12, -16, 100)): k.cyl((x, y, 30.5), 4.4, .4, "porcelain", 16, .15)
    k.box((-10, -14, 31), (7, 5, 1), "gilded", .2, turn=(0, 0, 35))
@model("salon_piano", budget=6000, sharp=40)
def piano(k):
    """concert grand, 62 x 92, its lid opens to +x, the player sits at -y"""
    B = "black"; O = [(-30, -30), (30, -30), (30, -8), (28.5, 3), (23, 13), (15, 21), (9, 29), (6, 38), (0, 46), (-9, 49), (-20, 47.5), (-28, 42), (-30, 35)]; inner = [(x * .93 - 0, (y - 4) * .93 + 4) for x, y in O]
    k.plate(O, 2, B, .3, (0, 0, 27)); n = len(O)        # the rim: a wall around
    k.loft([[(a[0] * .99, a[1] * .994, 28.4), (a[0] * .99, a[1] * .994, 40), (b[0], b[1], 40), (b[0], b[1], 28.4)] for a, b in zip(O, inner)], B, closed=True); k.plate(inner, .8, "gilded", 0, (0, 0, 35)); k.box((-24, 8, 36.4), (1.5, 62, 1.4), "gilded", .3)
    k.box((0, -36.2, 30.2), (60.8, 13.6, 6.4), B, .5); [k.box((s * 28.4, -36.1, 35), (4.4, 13, 8), B, 1.2) for s in (-1, 1)]; k.box((0, -38.4, 33.6), (51, 7.4, 1.2), "porcelain", .15); k.box((0, -33.4, 35.6), (51.5, 2.2, 5), B, .3)
    for i in range(36):
        if i % 7 not in (2, 6): k.box((-24.8 + 50 / 36 * (i + 1), -36.8, 34.5), (.8, 4.4, .9), B)
    k.box((0, -25, 45.5), (30, .8, 10), B, .3, turn=(-14, 0, 0)); [k.box((x, -26.6, 46), (8.4, .2, 9.6), "paper", turn=(-14, 0, 0)) for x in (-4.4, 4.4)]
    lid = k.group(lambda: k.plate([(x + 30, y) for x, y in O if 1] , 1.1, B, .3)); [p.turn(0, -36, 0).move(-30, 0, 40.4) for p in lid]; k.tube([(25, 8, 39), (13.5, 7, 70.5)], .6, B, 6)
    for x, y in ((-23, -31), (23, -31), (-12, 38)): k.lathe([(1.5, 2), (1.6, 4), (2.4, 10), (2, 12), (3.4, 23), (3.8, 27.2)], B, 12, (x, y, 0)); k.ball((x, y, 1.5), 1.5, "gilded", 10, 6)
    for x in (-4, 4): k.tube([(x, -27, 27), (x * .8, -27, 12), (x * 1.2, -27, 5)], .8, B, 6)
    k.box((0, -28, 4.6), (12, 4.4, 2), B, .5); [k.box((x, -32, 3), (1.3, 6, .6), "gilded", .25) for x in (-3, 0, 3)]
    k.pillow((2, -58, 19), (28, 14, 4), "leather", square=.25); k.box((2, -58, 16.4), (27, 13, 2), B, .4); [k.tube([(2 + a * 11.5, -58 + b * 5, 16), (2 + a * 12.5, -58 + b * 5.6, 0)], [1.1, .7], B, 7) for a in (-1, 1) for b in (-1, 1)]
    k.hull([(x, y, z) for x, y in O for z in (0, 41)]); k.hull_box((0, -36, 20), (60, 14, 39)); k.hull_box((2, -58, 10), (28, 14, 20))
@model("salon_stand", budget=900, sharp=40)
def stand(k):
    """music desk of the orchestra, its painted front looks to +x"""
    def front(w, z0, z1, d, m, b=.3): k.plate([(-w, z0), (w, z0), (w, z1 - w * .5), (w * .8, z1 - w * .2), (w * .45, z1 - w * .04), (0, z1), (-w * .45, z1 - w * .04), (-w * .8, z1 - w * .2), (-w, z1 - w * .5)], d, m, b, turn=(90, 0, 90))
    front(13, 0, 42, 2, "sea"); n = len(k.parts); front(11.4, 2.4, 39.6, .5, "gilded", .1); front(10.8, 3, 38.9, .5, "white", .1); k.parts[n].move(2, 0, 0); k.parts[n + 1].move(2.3, 0, 0)
    for i in range(5): a = math.radians(18 + 36 * i); k.box((3.1, 11 * math.cos(a) * .62, 15 + 11 * math.sin(a)), (.6, 9, 1.2), "gilded", .1, turn=(90 - 90 + math.degrees(a), 0, 0))
    k.cyl((2.7, 0, 15), 4, .9, "coral", 20, .2, (0, 90, 0)); k.box((3.05, 0, 12), (.5, 19, 1), "sea"); k.box((3.05, 0, 9), (.5, 19, 1), "sea"); k.box((3.05, 0, 6), (.5, 19, 1), "sea")
    for s in (-1, 1): k.box((-5, s * 11.9, 19), (11, 1.4, 37.6), "sea", .2)
    k.box((-6, 0, 35), (13, 22.4, .9), "sea", .2, turn=(0, -24, 0)); k.box((-6.3, 1, 36), (9, 14, .25), "paper", turn=(0, -24, 4)); k.hull_box((-4, 0, 20), (13, 26, 40))
@model("salon_bass", budget=2600, sharp=45)
def bass(k):
    """double bass on its spike, leans back against the wall at x = 0"""
    half = [(0, 8), (8, 8.6), (11.6, 12), (13, 18), (11.5, 25), (8.2, 30), (7.6, 33), (9, 38), (10, 43), (8.6, 48), (4.5, 51), (2.2, 54), (1.6, 56)]; O = [(y, z) for y, z in half] + [(-y, z) for y, z in half[::-1][:-1]]; n = len(k.parts); k.plate(O, 7.6, "rosewood", 1.1, turn=(90, 0, 90), seg=2)
    k.box((6.6, 0, 62), (2.2, 2.6, 26), "walnut_dark", .6); k.box((8.6, 0, 56), (1.2, 2.4, 40), "black", .2); k.tube([(7, 0, 74), (6, 0, 78), (4.6, 0, 79), (4.4, 0, 77), (5.4, 0, 76.4)], [1.5, 1.3, 1, .9, .7], "walnut_dark", 8); k.box((10, 0, 28), (4.6, 7, .7), "oak", .2); k.box((8.6, 0, 16), (1, 4, 13), "black", .3); k.tube([(4, 0, 9), (4, 0, .2)], .5, "steel", 8)
    for y in (-.8, -.3, .3, .8): k.tube([(9.4, y * 1.5, 21), (12.3, y * 2, 28.4), (9.5, y, 75)], .09, "steel", 4)
    for s in (-1, 1): k.tube(curve([(7.9, s * 4.5, 23), (7.9, s * 5.6, 26), (7.9, s * 4.2, 29), (7.9, s * 5.2, 32.5)], 8), .35, "black", 5); [k.ball((6, s * 2.6, z), .9, "gilded", 8, 5) for z in (74, 77)]
    [p.turn(0, -7, 0).move(10.5, 0, 0) for p in k.parts[n:]]; k.hull_box((10, 0, 28), (12, 24, 56))
@model("salon_drums", budget=4200, sharp=45)
def drums(k):
    def drum(at, r, h, turn=(0, 0, 0), m="sea", lugs=8):
        n = len(k.parts); k.cyl((0, 0, 0), r, h, m, 18); [k.ring((0, 0, z), r + .3, .8, "gilded", 18, 4) for z in (0, h)]; k.cyl((0, 0, h), r - .5, .5, "porcelain", 18)
        for i in range(lugs): a = TAU * i / lugs; k.box(((r + .6) * math.cos(a), (r + .6) * math.sin(a), h / 2), (.8, .8, h * .84), "gilded", 0, turn=(0, 0, 360 * i / lugs))
        [p.turn(*turn).move(*at) for p in k.parts[n:]]
    drum((-9, 0, 14), 13, 17, (0, 90, 0)); k.plate(star(7, 3, 8), .3, "coral", at=(8.7, 0, 14), turn=(90, 0, 90)); drum((-14, 17, 20), 7.4, 6.5, (8, -6, 0)); drum((-12, -19, 6), 8.4, 15); drum((-2, -4, 29), 6, 8, (0, 12, 0), "sea", 6)
    for x, y, z, r, t in ((-2, 21, 41, 9.5, 12), (-6, -17, 46, 10.5, -10)): k.tube([(x, y, 1), (x, y, z)], .4, "steel", 6); [k.tube([(x, y, 7), (x + 7 * math.cos(a), y + 7 * math.sin(a), .4)], .35, "steel", 5) for a in (0, 2.1, 4.2)]; k.lathe([(r, 0), (r * .3, 1), (1.4, 1.8), (.01, 2)], "brass", 22, (x, y, z), (t, 6, 0)).mat
    for a in (.9, 3, 5.1): k.tube([(-12 + 9.2 * math.cos(a), -19 + 9.2 * math.sin(a), 15), (-12 + 9.6 * math.cos(a), -19 + 9.6 * math.sin(a), .1)], .45, "steel", 5)
    for a in (.5, 2.6, 4.7): k.tube([(-14, 17, 20), (-14 + 6 * math.cos(a), 17 + 6 * math.sin(a), .4)], .4, "steel", 5)
    k.cyl((-27, 0, 17), 6.5, 2.6, "velvet_coral", 18, .8); k.tube([(-27, 0, 17), (-27, 0, 4)], .8, "steel", 8); [k.tube([(-27, 0, 6), (-27 + 7 * math.cos(a), 7 * math.sin(a), .4)], .5, "steel", 5) for a in (0, 2.1, 4.2)]; k.hull_box((-10, 0, 15), (30, 46, 30))
@model("salon_foot", budget=300, sharp=45)
def foot(k):
    """footlight of the stage: a shell of brass, the lamp looks to +x (to the scene)"""
    k.loft([[(-4 * math.sin(b) * math.cos(0) * .9 - 0, 6.5 * math.cos(a) * math.sin(b) + 0, .3 + 8.5 * math.sin(a) * math.sin(b)) if 0 else (q * 1.5 - 5 * math.sin(math.pi * .5 * (1 - q)) + e, 7 * (.55 + .45 * q) * math.cos(a), .2 + 8.6 * (.6 + .4 * q) * math.sin(a)) for a in [math.pi * i / 10 for i in range(11)]] for q, e in ((0, 0), (.5, 0), (1, 0))], "gilded"); k.ball((1.6, 0, 3.6), 2.4, "lit", 10, 6)
@model("salon_seat", budget=6400, sharp=45)
def seat(k):
    """four seats of the cinema, 104 wide. Wine red velvet with channels, walnut arms with a brass edge. Back at x = 0, +x = to the screen"""
    def one():
        k.box((21, 0, 15.6), (19, 21.4, 5), "velvet_wine", 2.2, 2); k.box((20, 0, 12.2), (17, 20, 2), "walnut_dark", .5)
        for i, h in enumerate((33, 36.5, 38, 36.5, 33)): k.box((9.4 - h * .06, (i - 2) * 4.45, 14 + (h - 14) / 2 + .6), (5, 4.5, h - 14), "velvet_wine", 1.6, 2, (0, -9, 0))
        k.plate([(y, z) for y, z in ((-11.4, 12), (11.4, 12), (11.4, 33), (8, 36.8), (3, 38.6), (-3, 38.6), (-8, 36.8), (-11.4, 33))], 1.4, "walnut_dark", .4, (5.8, 0, 0), (90, 0, 90)).m
    A = k.group(one); [p.move(0, -39, 0) for p in A]; k.again(A, (0, 26, 0, 0), (0, 52, 0, 0), (0, 78, 0, 0))
    for i in range(5):
        y = (i - 2) * 26; k.plate([(5, 0), (27, 0), (27, 3), (18, 5), (17, 20), (27, 21), (28, 24.6), (4, 24.6)], 2.4, "iron", .3, (0, y + 1.2, 0), (90, 0, 0)); k.box((17, y, 25.4), (24, 3.2, 1.8), "walnut", .7); k.box((29.4, y, 25.4), (1, 3.4, 2), "brass", .4)
    k.hull_box((16, 0, 10), (24, 106, 20)); k.hull_box((6, 0, 27), (10, 106, 24))
@model("salon_deco", budget=1400, sharp=40)
def deco(k):
    """wall lamp of the cinema: steps of brass, three tubes of light. 74 high, origin = its middle on the wall"""
    for w, d, z0, z1 in ((20, 1.2, -32, 32), (15, 2.2, -38, 38), (8, 3.2, -44, 44)): k.box((d / 2 - (d - 1.2) * .2, 0, (z0 + z1) / 2), (d + (d - 1.2) * .4, w, z1 - z0), "gilded", .4)
    for y, h, r in ((-6.4, 24, 2.3), (0, 31, 3.1), (6.4, 24, 2.3)):
        k.cyl((5.2, y, -h), r, 2 * h, "lit", 12); [k.lathe([(r + .2, 0), (r + .9, .6), (r + .9, 2.4), (r * .7, 3.6), (.01, 5)] if s > 0 else [(.01, -5), (r * .7, -3.6), (r + .9, -2.4), (r + .9, -.6), (r + .2, 0)], "gilded", 12, (5.2, y, s * h)) for s in (-1, 1)]; k.ring((5.2, y, 0), r + .2, .5, "gilded", 12, 5)
