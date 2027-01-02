"""Own models of restaurant, kitchen, laundry and hotel bar.   python models_build.py restaurant [NAME,NAME]
+x = front. Tables 52 x 52 x 30 and chairs 26 x 28 fill exactly the invisible gray blocks. Hanging things: zero point at the ceiling, wall things: at the wall."""
import math, random
from kit import *
sin, cos, pi = math.sin, math.cos, math.pi
def put(k, n, x=0, y=0, z=0, a=0, tilt=0): [p.turn(y=tilt).turn(z=a).move(x, y, z) for p in k.parts[n:]]
def at(k, make, x, y, z, a=0, tilt=0): n = len(k.parts); make(); put(k, n, x, y, z, a, tilt)
def squircle(h, r, n):
    """corners of a square of 2h with round corners r, n points, and the direction out"""
    out = []
    for i in range(n):
        a = 2 * pi * i / n; c, s = cos(a), sin(a); q = h - r; e = 6; t = (abs(c) ** e + abs(s) ** e) ** (-1 / e); out.append((h * t * c, h * t * s, c, s))
    return out
# ---------------------------------------------------------------- china, glass, food
def plate(k, x, y, z, r=5, rim="sea"): k.lathe([(r * .55, 0), (r * .6, .3), (r * .98, .8), (r, 1), (r * .62, .62), (0, .58)], "porcelain", 20, (x, y, z)); k.ring((x, y, z + .95), r * .93, .13, rim, 20, 4, flat=.6)
def cup(k, x, y, z, a=0, full=True):
    n = len(k.parts); k.lathe([(1.5, 0), (2.9, .45), (3, .6), (1.3, .35), (0, .35)], "porcelain", 14); k.lathe([(.8, .3), (1, .6), (1.6, 1.5), (1.75, 2.4), (1.6, 2.4), (1.5, 2.1), (0, 2.1)], "porcelain", 14); k.tube([(1.5, 0, 2), (2.3, 0, 2.1), (2.4, 0, 1.4), (1.35, 0, 1)], .16, "porcelain", 5)
    if full: k.cyl((0, 0, 2.05), 1.45, .12, "walnut_dark", 12)
    put(k, n, x, y, z, a)
def tumbler(k, x, y, z, r=1.15, h=3.6): k.lathe([(r * .85, 0), (r, h), (r * .9, h), (r * .75, .35), (0, .35)], "glass", 12, (x, y, z))
def wine(k, x, y, z, h=7): k.lathe([(1.3, 0), (1.3, .12), (.2, .35), (.16, h * .45), (.6, h * .5), (1.25, h * .68), (1.25, h * .85), (1.05, h)], "glass", 12, (x, y, z))
def bottle(k, x, y, z, mat="glass_sea", h=11, r=1.55, cap="gilded", turn=(0, 0, 0), n_=10, label=True):
    n = len(k.parts); k.lathe([(r * .96, 0), (r, .3), (r, h * .55), (r * .78, h * .67), (r * .36, h * .78), (r * .33, h * .9)], mat, n_); k.cyl((0, 0, h * .9), r * .42, h * .1, cap, 6); (k.cyl((0, 0, h * .18), r + .12, h * .26, "paper", n_) if label else None); [p.turn(*turn).move(x, y, z) for p in k.parts[n:]]
def cutlery(k, x, y, z): k.box((x, y - 6.6, z + .1), (6.6, .5, .18), "steel", .07, 1); k.box((x, y + 6.6, z + .1), (6.8, .45, .18), "steel", .07, 1); k.box((x - 2.5, y - 6.6, z + .18), (1.8, .95, .3), "steel", .08, 1)
def fan(k, x, y, z, a):
    """a napkin folded like a fan"""
    n = len(k.parts); k.loft([[(0 + .5 * (i % 2), 3.4 * sin(t) * 1, .3 + 5 * cos(t)) for i in range(13) for t in [-1.15 + 2.3 * i / 12]] + [(.3, .5, 0), (.3, -.5, 0)], [(.35 + .5 * (i % 2), 3.4 * sin(t), .3 + 5 * cos(t)) for i in range(13) for t in [-1.15 + 2.3 * i / 12]] + [(.65, .5, 0), (.65, -.5, 0)]], "linen"); put(k, n, x, y, z, a)
def posy(k, x, y, z, seed=1):
    """small brass vase with coral flowers"""
    R = random.Random(seed); k.lathe([(1.2, 0), (1.3, .2), (.6, .8), (1.3, 2.3), (1.2, 3.6), (.7, 4.6), (.95, 5.2)], "brass", 12, (x, y, z))
    for i in range(7):
        a = i * 2.4; q = .6 + 1.5 * (i % 3) / 2; h = 9.5 + R.uniform(-1, 1.4) - q * .6; p = (x + q * 1.7 * cos(a), y + q * 1.7 * sin(a), z + h); k.tube([(x + .3 * cos(a), y + .3 * sin(a), z + 4.6), ((x + p[0]) / 2, (y + p[1]) / 2, z + h * .72), p], .1, "hedge", 4); k.lathe([(0, -.5), (.55, -.3), (1.25, .5), (.9, .55), (.5, .1), (0, .25)], "coral" if i % 3 else "velvet_coral", 8, p, (R.uniform(-25, 25), R.uniform(-25, 25), 0)); k.ball((p[0], p[1], p[2] + .3), .3, "gilded", 6, 4)
    for i in range(5): a = i * 1.257 + .5; k.loft([[(x + .5 * cos(a), y + .5 * sin(a), z + 4.9)], [(x + 2.2 * cos(a + .25), y + 2.2 * sin(a + .25), z + 7), (x + 2.2 * cos(a), y + 2.2 * sin(a), z + 7.25), (x + 2.2 * cos(a - .25), y + 2.2 * sin(a - .25), z + 7), (x + 2.2 * cos(a), y + 2.2 * sin(a), z + 6.9)], [(x + 4 * cos(a), y + 4 * sin(a), z + 6.3)]], "hedge")
def pot(k, x, y, z, mat="steel", a=0, s=1.):
    """coffee pot"""
    n = len(k.parts); k.lathe([(1.9 * s, 0), (2.3 * s, .5 * s), (2.1 * s, 3 * s), (1.5 * s, 5.5 * s), (1.6 * s, 6 * s), (1 * s, 6.7 * s), (.2 * s, 7 * s), (.45 * s, 7.5 * s), (0, 7.9 * s)], mat, 14); k.tube([(1.9 * s, 0, 2 * s), (3.2 * s, 0, 3.2 * s), (3.7 * s, 0, 5.6 * s)], [.55 * s, .4 * s, .3 * s], mat, 7); k.tube([(-1.5 * s, 0, 5.5 * s), (-3.1 * s, 0, 5.4 * s), (-3.3 * s, 0, 3 * s), (-2.1 * s, 0, 1.6 * s)], .28 * s, "walnut_dark", 6); put(k, n, x, y, z, a)
def cloche(k, x, y, z, r=7): k.lathe([(r * 1.16, 0), (r * 1.2, .35), (r, .55)], "steel", 24, (x, y, z)); k.lathe([(r, .5), (r * 1.02, .9), (r * .98, r * .32), (r * .78, r * .62), (r * .4, r * .82), (.5, r * .87), (.45, r * .95), (.95, r * 1.06), (0, r * 1.2)], "steel", 24, (x, y, z))
def loaf(k, x, y, z, a=0, l=11): n = len(k.parts); k.pillow((0, 0, 1.9), (l, 4.4, 3.8), "oak", n=12, rows=6, square=.75); [k.box((i * l / 5, 0, 3.72), (.35, 3, .3), "paper", .1, 1, (0, 0, 30)) for i in (-1, 0, 1)]; put(k, n, x, y, z, a)
def orange(k, x, y, z, r=1.45, mat="ochre"): k.ball((x, y, z + r), r, mat, 10, 7)
# ---------------------------------------------------------------- restaurant: table under its cloth, chair
def table(k, seed):
    R = random.Random(seed); N = 72; S = squircle(25.4, 8, N); ph = R.uniform(0, 6); rings = [[(x * q, y * q, 30) for x, y, *_ in S] for q in (.5, .97)]; rings.append([(x, y, 29.6) for x, y, *_ in S])
    for z, d in ((25, .5), (17, 1.1), (9, 1.7)):        # the cloth falls in folds, deeper to the hem, the corners hang a little lower and wider
        rings.append([(x + c * (d * (1 + sin(18 * 2 * pi * i / N + ph) * .75)), y + s * (d * (1 + sin(18 * 2 * pi * i / N + ph) * .75)), z - (1.9 * abs(sin(2 * (2 * pi * i / N))) ** 3 if z < 12 else 0)) for i, (x, y, c, s) in enumerate(S)])
    rings.append([(x * .9, y * .9, 9.4) for x, y, *_ in S]); rings.append([(x * .9, y * .9, 28.6) for x, y, *_ in S]); k.loft(rings, "cloth")
    k.box((0, 0, 27.5), (44, 44, 2), "walnut")
    for a in (-1, 1):
        for b in (-1, 1): k.cyl((a * 18, b * 18, .4), 1.1, 26.6, "walnut", 10, r2=1.6); k.cyl((a * 18, b * 18, 0), 1.25, 1.6, "brass", 10)
def setting(k, s, kind=0):
    a = 0 if s > 0 else 180; X = s * 15.5; plate(k, X, 0, 30, 5.2); plate(k, X, 0, 30.95, 3.6, "gilded"); cutlery(k, X, 0, 30); cup(k, X - s * 6.5, s * 7.6, 30, a + 40, kind == 1); tumbler(k, X - s * 7, -s * 5.2, 30)
    (fan(k, X, 0, 31.55, a) if kind == 0 else k.box((X + s * 1, -s * 10.6, 30.35), (7, 4.4, .6), "linen", .2, 1, (0, 0, 12)))
@model("restaurant_table_a", budget=6500, sharp=45)
def table_a(k): table(k, 1); setting(k, 1); setting(k, -1); posy(k, 0, 0, 30, 2); k.lathe([(1, 0), (1.1, 2), (.7, 2.6), (.75, 3)], "porcelain", 10, (1.5, 5.5, 30)); k.lathe([(1, 0), (1.1, 2), (.7, 2.6), (.75, 3)], "glass", 10, (-1.5, 6.5, 30)); plate(k, 0, -9.5, 30, 3.6); [k.pillow((x, y, z), (3.6, 1.9, 1.5), "oak", (0, 0, a), 10, 5, .8) for x, y, z, a in ((-1, -9, 31.3, 20), (1.2, -10.2, 31.3, -30), (.2, -9.4, 32.4, 70))]
@model("restaurant_table_b", budget=6500, sharp=45)
def table_b(k):
    """somebody had begun: coffee is poured, the newspaper lies open"""
    table(k, 5); setting(k, 1, 1); setting(k, -1); posy(k, -2, 1, 30, 7); pot(k, 4, -11, 30, "steel", 130); n = len(k.parts); k.loft([[(-5.5, y, .15 + (.55 if j == 1 else 0)) for j, y in enumerate((-8, 0, 8))] + [(-5.5, y, .32 + (.55 if j == 1 else 0)) for j, y in reversed(list(enumerate((-8, 0, 8))))], [(5.5, y, .15 + (.5 if j == 1 else 0)) for j, y in enumerate((-8, 0, 8))] + [(5.5, y, .32 + (.5 if j == 1 else 0)) for j, y in reversed(list(enumerate((-8, 0, 8))))]], "paper")
    [k.box((x, y, .52 + .28 * (1 - abs(y) / 8)), (.45 if x != -4.2 else 1.3, 5.6, .1), "ink", turn=(-4 if y > 0 else 4, 0, 0)) for y in (-4, 4) for x in (-4.2, -2, -1, 0, 1, 2, 3, 4)]; put(k, n, 2, 16, 30, 14)
@model("restaurant_table_c", budget=6500, sharp=45)
def table_c(k): table(k, 9); setting(k, 1); setting(k, -1); posy(k, 1, 2, 30, 11); pot(k, -3, 12, 30, "steel", 40); k.lathe([(1.6, 0), (4.6, 1.6), (4.9, 2.6), (4.6, 2.6), (1.4, .5), (0, .5)], "porcelain", 18, (0, -11, 30)); [orange(k, x, -11 + y, 30.5 + z) for x, y, z in ((-1.6, -.8, .2), (1.6, -.7, .2), (0, 1.7, .2), (0, 0, 2.2))]
def back(R, a0, a1, n, z0, z1, t, lean, x=0):
    """a curved back: rings along the bow, seen from above"""
    return [[(x + (R + q) * -cos(a) + R - lean * (z - z0) / (z1 - z0), (R + q) * sin(a), z) for q, z in ((0, z0), (t, z0), (t, z1), (0, z1))] for a in [math.radians(a0 + (a1 - a0) * i / n) for i in range(n + 1)]]
@model("restaurant_chair", budget=2800, sharp=42)
def chair(k):
    """walnut, sea green velvet, round back with brass line. Looks to +x"""
    for s in (-1, 1): k.tube([(10.4, s * 10.6, 0), (10.8, s * 10.9, 8), (10.6, s * 10.6, 15.5)], [.75, 1, 1.25], "walnut", 8); k.tube([(-13.2, s * 8.6, 0), (-11.4, s * 9.4, 8), (-10.8, s * 9.8, 16), (-11.6, s * 9.8, 26), (-13, s * 9.2, 35.5)], [.75, .95, 1.15, 1, .8], "walnut", 8); k.cyl((10.4, s * 10.6, 0), .95, 1.3, "brass", 8)
    k.plate([(x, y) for x, y, *_ in [(a * 1.0, b * .96, 0, 0) for a, b, *_ in squircle(12.2, 4, 28)]], 2.6, "walnut", .5, (0, 0, 14)); k.pillow((.2, 0, 17.5), (23.4, 22.4, 4.4), "velvet_sea", n=24, rows=8, square=.35); k.ring((0, 0, 16.5), 0.01, .01, "walnut", 3, 3) if False else None
    k.loft(back(24, -24, 24, 8, 30.5, 36.5, 1.5, 1.0, -13.2), "walnut"); k.loft(back(24, -22, 22, 8, 21, 30.9, 1.7, 1.2, -12.1), "velvet_sea"); k.loft(back(24, -24, 24, 8, 19.4, 21.3, 1.4, .2, -11.8), "walnut"); k.loft(back(24, -19, 19, 6, 33.2, 33.8, .6, 0, -12.9), "brass")
def side_body(k, L, D, H, n, wood="ivory", field="sealight", top="marble_sea"):
    """sideboard, its back at x = 0, looks to +x"""
    k.box((D / 2 - .5, 0, 2), (D - 3, L - 4, 4), "walnut_dark"); k.box((D / 2 - .5, 0, (H + 2) / 2), (D - 1.4, L - 2, H - 6), wood, .3, 1); k.box((D / 2, 0, H - .9), (D, L, 1.8), top, .5); w = (L - 6) / n
    for i in range(n + 1): k.box((D - .6, -L / 2 + 3 + i * w, (H + 2) / 2), (1.5, 2.6, H - 6), wood, .35, 1); k.box((D + .1, -L / 2 + 3 + i * w, H - 5), (.7, 1.7, 1.7), "brass", .2, 1)
    for i in range(n):
        y = -L / 2 + 3 + (i + .5) * w; k.box((D - 1, y, (H + 2) / 2), (.9, w - 5, H - 10), field, .25, 1); k.tube(arcs(y, (H + 2) / 2, w / 2 - 4.5, (H - 13) / 2, D - .45), .22, "brass", 5, True); k.ball((D + .3, y + (w / 2 - 6.2) * (-1 if i % 2 else 1), (H + 2) / 2), .75, "brass", 8, 6)
    k.hull_box((D / 2, 0, H / 2), (D, L, H))
def balustrade(k, L):
    """white balusters between two rails, L (y) long, 30 high, 8 deep, back at x = 0"""
    k.box((4, 0, 2), (8, L, 4), "white", .5, 1); k.box((4, 0, 27.6), (8.6, L, 4.6), "white", 1.1); n = round(L / 11.5)
    for i in range(n): k.lathe([(3, 3.8), (3, 6), (1.7, 7.5), (3.1, 12.5), (2.8, 16), (1.5, 20.5), (1.5, 22), (2.8, 23.4), (2.8, 25.6)], "white", 10, (4, L * ((i + .5) / n - .5), 0))
@model("restaurant_balustrade_s", budget=3500, sharp=45)
def bal_s(k): balustrade(k, 118)
@model("restaurant_balustrade_l", budget=5000, sharp=45)
def bal_l(k): balustrade(k, 166)
def arcs(y, z, a, b, x, r=2.5): return [(x, y + sx * (a - r + r * cos(t)), z + sz * (b - r + r * sin(t))) for sx, sz, T in ((1, 1, (0, 45, 90)), (-1, 1, (90, 45, 0)), (-1, -1, (0, 45, 90)), (1, -1, (90, 45, 0))) for t in [math.radians(q) for q in T]]
@model("restaurant_buffet_a", budget=14000, sharp=42)
def buffet_a(k):
    """the cold one: silver domes, tiers with cake, fruit"""
    side_body(k, 132, 26, 36, 4); k.box((13, 0, 36.1), (18, 124, .35), "cloth", .1, 1); z = 36.27
    cloche(k, 13, -48, z); cloche(k, 13, -29, z, 6)
    for q, r in ((.2, 8), (7.5, 6), (14, 4)): k.lathe([(0, q), (r, q + .35), (r * 1.02, q + .9), (r * .9, q + .6), (0, q + .55)], "porcelain", 22, (13, -6, z))
    k.cyl((13, -6, z + .3), .45, 19, "brass", 8); k.ring((13, -6, z + 20), 1.1, .25, "brass", 12, 5, (90, 0, 0))
    for r, h, n in ((6, .75, 11), (4.2, 8.05, 8), (2.5, 14.55, 5)): [k.box((13 + r * cos(2 * pi * i / n), -6 + r * sin(2 * pi * i / n), z + h + .85), (1.9, 1.9, 1.7), ("rose", "porcelain", "oak")[i % 3], .45, 2, (0, 0, 360 * i / n)) for i in range(n)]
    k.lathe([(3, 0), (3.2, .4), (1, 1.5), (1, 3), (7, 5.4), (8.2, 7.4), (7.7, 7.4), (6.4, 5.6), (0, 4.4)], "glass_sea", 20, (13, 18, z)); R = random.Random(3)
    for i in range(9): a = i * 2.4; q = (0 if i == 8 else 4.1); orange(k, 13 + q * cos(a), 18 + q * sin(a), z + (5.3 if q else 6), 1.9, ("ochre", "coral", "lawn", "ochre")[i % 4])
    for i, y in enumerate((36, 44)): loaf(k, 12 + i, y, z + .9, 80 - i * 12); 
    k.box((13, 40, z + .45), (14, 19, .9), "oak", .3); [plate(k, 14, 57, z + i * .75, 4.8) for i in range(7)]
@model("restaurant_buffet_b", budget=14000, sharp=42)
def buffet_b(k):
    """the warm one: coffee urns, cups, juice"""
    side_body(k, 120, 26, 36, 4); k.box((13, 0, 36.1), (18, 112, .35), "cloth", .1, 1); z = 36.27
    for y in (-43, -25): k.lathe([(4.6, 0), (5, .6), (3.2, 1.4), (3, 3), (5.4, 5.6), (6, 10), (5.6, 15), (4, 18), (4.3, 18.8), (2.5, 20.4), (.5, 21), (.9, 22), (0, 22.8)], "copper", 24, (12, y, z)); k.tube([(17.6, y, z + 6.4), (20, y, z + 6.4), (20.4, y, z + 5)], .5, "brass", 8); k.box((19.3, y, z + 7.6), (.5, 2, .8), "walnut_dark", .2, 1); [k.tube([(12, y + s * 5.6, z + 13.6), (12, y + s * 8, z + 13), (12, y + s * 7.6, z + 9), (12, y + s * 5.8, z + 8.6)], .4, "brass", 6) for s in (-1, 1)]; k.ring((12, y, z + 15.1), 5.55, .25, "brass", 24, 5)
    for i in range(10): cup(k, 9 + 7 * (i % 2), -9 + 7 * (i // 2), z, 30 * i, False)
    for i, y in enumerate((29, 36)): k.lathe([(2.4, 0), (2.9, 3), (2.1, 6.4), (1.5, 8.5), (1.9, 10), (1.6, 10), (1.2, 8.5), (0, 8)], "glass_amber" if i else "glass", 14, (12, y, z)); k.tube([(12 - 1.5, y, z + 9.4), (12 - 4.4, y, z + 8.5), (12 - 4.2, y, z + 4), (12 - 2.6, y, z + 2.6)], .3, "glass_amber" if i else "glass", 6)
    for i in range(6): tumbler(k, 9 + 4 * (i % 2), 43 + 4 * (i // 2), z)
@model("restaurant_chandelier", budget=7000, sharp=45)
def chandelier(k):
    """brass ring with 10 opal tulips, a glass bowl below. Zero point at the ceiling, 96 long"""
    k.lathe([(7, 0), (7, -1), (4.6, -2.2), (1.6, -3.4), (1, -5)][::-1], "brass", 20); k.cyl((0, 0, -64), .6, 60, "brass", 10)
    for z in (-24, -46): k.ball((0, 0, z), 1.7, "brass", 12, 8, size=(1, 1, .7))
    k.lathe([(.8, -96), (1.5, -95), (1, -93.6), (2, -92), (9, -89), (13.5, -84), (15, -79), (14.6, -79), (3, -80)], "lit_soft", 28); k.ring((0, 0, -79), 15, .7, "brass", 28, 6); k.lathe([(0, -97.6), (1.2, -96.8), (.8, -95.4)], "brass", 10)
    k.lathe([(1, -80), (3, -77), (3.6, -72), (2.4, -66), (1, -63)], "brass", 16); k.ring((0, 0, -66), 27, .95, "brass", 40, 6); k.ring((0, 0, -70), 27, .45, "brass", 40, 5)
    for i in range(10):
        a = 2 * pi * i / 10; c, s = cos(a), sin(a); k.tube([(r * c, r * s, z) for r, z in ((2.2, -73), (9, -77.5), (19, -75.5), (27, -70), (29.5, -66), (29.5, -63))], .5, "brass", 7); k.lathe([(.7, 0), (1.8, .5), (1.9, 1.1), (.8, 1.3)], "brass", 10, (29.5 * c, 29.5 * s, -63.4)); k.lathe([(1.1, 0), (2.5, 2), (2.9, 4.6), (2.6, 6.6), (3.5, 8.4), (3.1, 8.4), (2.1, 6), (0, 5.4)], "lit_soft", 12, (29.5 * c, 29.5 * s, -62.3))
        if i % 2 == 0: k.tube([(1 * c, 1 * s, -24), (12 * c, 12 * s, -36), (22 * c, 22 * s, -55), (27 * c, 27 * s, -66)], .28, "brass", 5)
@model("restaurant_sconce", budget=1500, sharp=40)
def sconce(k):
    """a shell of opal glass on a brass arm, wall = x 0, centre of the plate = z 0"""
    k.lathe([(2.6, 0), (2.6, .5), (1.6, 1)], "brass", 16, turn=(0, 90, 0)); k.lathe([(0, -8), (.9, -7.2), (.5, -6), (1.3, -4.5), (1.2, 1)], "brass", 12, (1.8, 0, 0)); k.box((1.4, 0, -1), (2.4, 2, 5), "brass", .3); n = 9
    k.loft([[(1.3 + (3.6 + 2.2 * q) * max(0, cos(t)) + .55 * (j % 2) * q, (3 + 6.5 * q) * sin(t), 1 + 10 * q + 2 * q * cos(t)) for j in range(2 * n + 1) for t in [-pi / 2 + pi * j / (2 * n)]] for q in (.02, .35, .7, 1)], "lit_soft"); k.ring((1.9, 0, .6), 2.9, .5, "brass", 16, 5, flat=1)
@model("restaurant_urn", budget=900, sharp=45)
def urn(k): """pot for the palms, sea green, 22 high"""; k.lathe([(8, 0), (8.4, .8), (7, 2), (7.4, 3), (11, 9), (12.4, 15), (12, 19), (12.9, 20), (13, 21.6), (12.2, 22), (11.2, 21), (10.8, 19)], "iron_sea", 28); k.cyl((0, 0, 18), 11, 1.2, "earth", 24); k.ring((0, 0, 15), 12.45, .4, "brass", 28, 5); k.hull_cyl((0, 0, 0), 11.5, 22)
@model("restaurant_clock", budget=1800, sharp=45)
def clock(k):
    """wall clock, 30 across. It stopped at the hour of the raid: ten past four"""
    k.lathe([(15.4, 0), (15.4, 1.2), (14, 2.6), (13.2, 2.6), (12.8, 1.3), (0, 1.3)], "walnut", 36, turn=(0, 90, 0)); k.lathe([(12.9, 1.2), (12.9, 1.6), (0, 1.6)], "porcelain", 36, turn=(0, 90, 0)); k.ring((2.5, 0, 0), 13.3, .4, "brass", 36, 6, (0, 90, 0))
    for i in range(12): a = 2 * pi * i / 12; k.box((1.7, 10.8 * sin(a), 10.8 * cos(a)), (.3, .8 if i % 3 else 1.3, 2.2), "ink", turn=(-360 * i / 12, 0, 0))
    for q, l, w in ((10 / 60, 9.6, .6), ((4 + 10 / 60) / 12, 6.4, .95)): a = 2 * pi * q; k.box((1.95 if w < .9 else 2.15, l / 2 * sin(a), l / 2 * cos(a)), (.22, w, l), "ink", turn=(-360 * q, 0, 0))
    k.ball((2.2, 0, 0), .8, "brass", 10, 6)
# ---------------------------------------------------------------- kitchen
def pan(k, r, d, l, mat="copper", a=0):
    """a pan that hangs on its handle from (0, 0, 0), flat to the side x"""
    k.lathe([(0, 0), (r * .86, 0), (r, d), (r * .95, d), (r * .82, .35), (0, .35)], mat, 20, (-d / 2, 0, -l - r), (0, 90, 0)); k.box((-d / 2 + d * .8, 0, -l / 2 - .7), (.45, 1.3, l + .8), "iron", .15, 1); k.ring((-d / 2 + d * .8, 0, -.5), .8, .2, "iron", 10, 5, (0, 90, 0)); k.tube([(-d / 2 + d * .8, 0, .1), (-d / 2 + d * .8 + .1, 0, 1.3), (0, 0, 1.7)], .18, "iron", 5)
def casserole(k, x, y, z, r, h, mat="copper", lid=True):
    k.lathe([(r * .96, 0), (r, .4), (r, h), (r * 1.05, h + .3), (r * .95, h + .3)] + ([] if lid else [(r * .93, h * .8), (0, h * .8)]), mat, 24, (x, y, z)); [k.tube([(x, y + s * r * .97, z + h * .8), (x + 1.4, y + s * (r + 1.7), z + h * .82), (x - 1.4 + 2.8 * 0, y + s * (r + 1.7), z + h * .82), (x - 1.6, y + s * r * .97, z + h * .8)], .3, "brass", 6) for s in (-1, 1)]
    if lid: k.lathe([(r * 1.02, h + .25), (r * 1.02, h + .8), (r * .6, h + 1.5), (.7, h + 1.8), (.5, h + 2.4), (1.1, h + 3), (0, h + 3.6)], mat, 24, (x, y, z))
@model("restaurant_range", budget=17000, sharp=40)
def kitchenrange(k):
    """the big iron range, 180 (y) x 40 x 36: ovens on both sides, brass rail, pots"""
    L, D, H = 180, 40, 36; k.box((0, 0, 2), (D - 6, L - 6, 4), "iron"); k.box((0, 0, 18.8), (D - 4, L - 4, 30), "iron_sea", .5, 1); k.box((0, 0, 34.6), (D, L, 2.8), "iron", .7)
    for s in (-1, 1):
        for i in range(5):
            y = (i - 2) * 35; n = len(k.parts); big = i % 2 == 0; k.box((D / 2 - 1.5, y, 14), (1.6, 29, 18), "iron_sea", .5); k.box((D / 2 - .5, y, 14), (.9, 22, 11.5), "iron", .3, 1); k.box((D / 2 - 1.5, y, 28), (1.5, 29, 6.5), "iron_sea", .4); [k.cyl((D / 2 - .9, y + q, 28), 1.5, 1.4, "brass", 12, .2, (0, 90, 0)) for q in ((-9, 0, 9) if big else (-5, 5))]
            k.tube([(D / 2 - .9, y - 10, 21.4), (D / 2 + 1, y - 10, 21.4), (D / 2 + 1, y + 10, 21.4), (D / 2 - .9, y + 10, 21.4)], .5, "brass", 8); [k.box((D / 2 - .9, y - 14.4, z), (1.8, 2.2, 1.4), "brass", .2, 1) for z in (8, 20)]; [p.turn(z=0 if s > 0 else 180) for p in k.parts[n:]]
        k.tube([(s * (D / 2 + 2.2), -L / 2 - 2.2, 32.4), (s * (D / 2 + 2.2), L / 2 + 2.2, 32.4)], .75, "brass", 10); [k.tube([(s * (D / 2 - 1), y, 33.6), (s * (D / 2 + 2.2), y, 32.4)], .5, "brass", 6) for y in (-88, -52, -17, 17, 52, 88)]; k.tube([(-D / 2 - 2.2, s * (L / 2 + 2.2), 32.4), (D / 2 + 2.2, s * (L / 2 + 2.2), 32.4)], .75, "brass", 10)
    for i in range(6):
        for x in (-9.5, 9.5): y = (i - 2.5) * 28; k.ring((x, y, 36.05), 7, .35, "steel", 20, 4); k.cyl((x, y, 35.5), 5.4, .75, "iron", 20, .2)
    z = 36.3; casserole(k, 9.5, -70, z, 7.5, 9); casserole(k, -9.5, -42, z, 8.4, 11); casserole(k, 9.5, -14, z, 6, 6, lid=False); k.ball((9.5, -14, z + 3.6), 2.2, "coral", 10, 6); casserole(k, -9.5, 14, z, 7, 5.6, "iron"); k.lathe([(7.6, 0), (9.2, 2), (8.9, 2), (7.3, .4), (0, .4)], "iron", 24, (9.5, 42, z)); k.box((9.5 + 2, 42 + 14, z + 1.9), (1.6, 11, .5), "iron", .2, 1, (0, 0, 8)); pot(k, -9.5, 70, z, "copper", 60, 1.5)
@model("restaurant_hood", budget=16000, sharp=40)
def hood(k):
    """copper hood over the range. Zero point at the ceiling, its lower edge 142 below (130 above the floor), pans on hooks along both long sides"""
    def ring(a, b, z): return [(x, y, z) for x, y in ((-a, -b), (a, -b), (a, b), (-a, b))]
    sect = [(26, 98, -142), (26.6, 98.6, -141), (26.6, 98.6, -133), (26, 98, -132)]; sl = [(26 - 15 * (1 - (1 - t) ** 1.9), 98 - 68 * (1 - (1 - t) ** 1.9), -132 + 62 * t) for t in [i / 8 for i in range(9)]]
    k.loft([ring(*q) for q in sect + sl[1:]] + [ring(11, 30, -1)], "copper"); inn = ring(24.4, 96.4, -142.2); k.box((0, 0, -141.6), (48.6, 192.6, .9), "iron")
    for z, a, b in ((-141.4, 26.8, 98.8), (-132.6, 26.6, 98.6)): k.tube([(-a, -b, z), (a, -b, z), (a, b, z), (-a, b, z)], .8, "brass", 8, True)
    for t in range(9): y = -88 + 22 * t; [k.ball((s * 26.6, y, -137), .7, "brass", 8, 5) for s in (-1, 1)]
    k.tube([(-11.3, -30.3, -66), (11.3, -30.3, -66), (11.3, 30.3, -66), (-11.3, 30.3, -66)], .8, "brass", 8, True); k.loft([ring(14, 33, -4), ring(14, 33, -.3)], "copper")
    for s in (-1, 1):
        k.tube([(s * 30, -94, -137), (s * 30, 94, -137)], .55, "brass", 8); [k.tube([(s * 26.2, y, -137), (s * 30.2, y, -137)], .5, "brass", 6) for y in (-90, -45, 0, 45, 90)]; R = random.Random(4 + s); y = -84
        for i, (r, d, l) in enumerate(((6.5, 2.4, 9), (5.2, 3.6, 7), (4.2, 3, 7.5), (7.4, 2.2, 10), (3.4, 3, 6.5), (5.8, 2.2, 9), (4.8, 4, 7), (6.8, 2.4, 9.5), (4, 2.6, 7))[:: s]):
            y += r + 2.2; n = len(k.parts)
            if abs(y - round(y / 45) * 45) < 1.4: y += 2
            pan(k, r, d, l, "copper" if i % 4 else "steel"); [p.turn(z=0 if s > 0 else 180).turn(x=R.uniform(-3, 3)).move(s * 30, y, -138.6) for p in k.parts[n:]]; y += r + 2.2
    for y in (-50, 50): k.cyl((0, y, -144), 5, 2, "brass", 16); k.cyl((0, y, -144.8), 4, 1.2, "lit_soft", 16)
@model("restaurant_worktable", budget=9000, sharp=42)
def worktable(k):
    """96 (y) x 46 x 36, back at x = 0: marble top, legs, shelf with baskets"""
    k.box((23, 0, 34.6), (46, 96, 2.8), "marble", .6); k.box((23, 0, 31), (40, 90, 4.6), "iron_sea", .3, 1); k.box((23, 0, 9), (40, 90, 1.6), "oak", .3, 1)
    for x in (5, 41):
        for y in (-43, 43): k.box((x, y, 15.3), (3.4, 3.4, 29.4), "iron_sea", .5, 1); k.cyl((x, y, 0), 2.1, 1, "brass", 10)
    for y in (-26, 0, 26): k.box((43.2, y, 31), (.8, 21, 3.6), "iron_sea", .2, 1); k.ball((44.1, y, 31), .9, "brass", 8, 6)
    z = 36; k.lathe([(3, 0), (3.4, .4), (7.4, 4.6), (7.9, 5), (7.3, 5), (3, 1), (0, 1)], "porcelain", 22, (16, -33, z)); k.pillow((16, -33, z + 4.2), (11, 11, 5), "linen", n=14, rows=6, square=.9); k.box((28, -12, z + .5), (15, 21, 1), "oak", .35); loaf(k, 27, -15, z + 1, 15, 12); loaf(k, 31, -8, z + 1, -5, 10)
    k.lathe([(0, -9), (.9, -8.8), (.7, -6.4), (1.5, -6), (1.5, 6), (.7, 6.4), (.9, 8.8), (0, 9)], "oak", 10, (34, 10, z + 1.5), (90, 0, 10)); k.pillow((21, 12, z + .8), (14, 12, 2), "linen", n=18, rows=6, square=.9); [k.lathe([(2.2, 0), (2.4, .4), (2.4, 6), (1.9, 6.8), (1.9, 7.2)], "porcelain", 12, (7, 2 + 6 * i, z)) for i in range(5)]; [k.cyl((7, 2 + 6 * i, z + 7.1), 2.1, .9, "oak", 12, .2) for i in range(5)]
    k.box((11, 38, z + 2), (12, 11, 4), "walnut", .4); k.lathe([(4.6, 4), (5.2, 6.6), (4.8, 6.6), (1, 5), (0, 5)], "brass", 16, (11, 38, z)); k.box((11, 38, z + 7.1), (.7, 11.6, .8), "brass", .2, 1); [orange(k, 30 + 3.4 * (i % 3), 30 + 3.3 * (i // 3) + .9 * (i % 2), z, 1.7, "coral") for i in range(7)]
    casserole(k, 22, -28, 9.8, 8, 9, "steel"); casserole(k, 20, -6, 9.8, 7, 7, "copper"); k.box((22, 24, 14.8), (22, 30, 10), "planks", .3, 1); k.pillow((22, 24, 20), (20, 27, 5), "ochre", n=14, rows=6)
@model("restaurant_sink", budget=7000, sharp=42)
def sink(k):
    """140 (y) x 30 x 36, back at x = 0: two stone sinks on tiled piers, brass taps, board with plates to dry"""
    k.box((14.5, 0, 2), (26, 136, 4), "marble_black"); k.box((14, 0, 16), (26, 138, 25), "tile_white"); k.box((26.7, 0, 27.6), (1.2, 138.8, 2.4), "tile_sea", .2, 1)
    for y in (-42, 4):
        k.loft([[(x, y + b, z) for x, b in ((15 - a, -c), (15 + a, -c), (15 + a, c), (15 - a, c))] for z, a, c in ((27, 12.5, 19.5), (28, 13.8, 20.8), (36, 14.8, 21.8), (36, 12.6, 19.6), (30.4, 11.6, 18.6))], "porcelain"); k.cyl((15, y, 30.3), 1.5, .35, "brass", 12); k.box((2.6, y, 47), (2, 14, 2), "brass", .5); k.tube([(3, y, 47.5), (3, y, 53), (7, y, 56), (11.5, y, 54.5), (12.5, y, 50)], .75, "brass", 8); k.tube([(0, y, 47), (2, y, 47)], 1, "brass", 8)
        for s in (-1, 1): k.cyl((3.6, y + s * 5.4, 47), .5, 2.4, "brass", 8, turn=(0, 90, 0)); k.box((6, y + s * 5.4, 47), (.8, 3.4, .8), "porcelain", .3, 1)
    k.box((15, 49, 35), (30, 42, 2), "oak", .4); [k.box((15, 36 + 3.3 * i, 36.2), (24, .9, .5), "oak", .1, 1) for i in range(9)]
    for i in range(7): k.lathe([(0, -.3), (4.6, 0), (4.8, .5), (3, .3), (0, .2)], "porcelain", 18, (14, 38.2 + 3.3 * i, 41), (82, 0, 0))
    k.box((15, -66, 34.8), (29.6, 6, 2), "oak", .4); k.box((12, 27.4, 35), (6, .6, 1), "oak") if False else None; k.pillow((9, -66.2, 36.8), (4.4, 3, 2.4), "ochre", n=10, rows=5); k.box((29.9, -24, 27.4), (.8, 12, 15), "linen", .3); k.box((30.1, -24, 22.6), (.9, 12.3, 1.3), "coral", .1, 1)
@model("restaurant_dresser", budget=12000, sharp=42)
def dresser(k):
    """wall shelf 100 wide, 62 high, 11 deep, for plates and jars. Back at x = 0, z = 0 its lower edge"""
    for y in (-49, 49): k.box((5.5, y, 31), (11, 2, 62), "iron_white", .3, 1)
    k.box((.7, 0, 31), (.9, 97, 60), "planks_sea"); k.box((6, 0, 62.6), (13, 104, 2.4), "iron_white", .6); k.box((5.4, 0, 1), (10.8, 97, 2), "iron_white", .3, 1); z = [2, 22, 42]
    for h in (21, 41): k.box((5.4, 0, h), (10.6, 97, 1.8), "iron_white", .3, 1); k.tube([(10.9, -48.6, h + 4), (10.9, 48.6, h + 4)], .3, "brass", 6)
    for i in range(9): k.lathe([(0, -.3), (5.6, 0), (6, .6), (3.8, .4), (0, .3)], "porcelain", 20, (3.3, -42 + 10.5 * i, 28.0), (0, 78, 0)); k.ring((3.9, -42 + 10.5 * i, 28.1), 5, .14, "sea", 20, 4, (0, 78, 0))
    for i in range(8): h = (9, 11, 9, 13)[i % 4]; k.lathe([(3.2, 0), (3.4, .4), (3.4, h * .8), (2.6, h * .9), (2.6, h)], ("porcelain", "glass", "glass_amber", "porcelain")[i % 4], 14, (5.6, -40 + 11.4 * i, 41.9)); k.cyl((5.6, -40 + 11.4 * i, 41.7 + h), 2.8, 1.2, "oak", 14, .2); k.box((9.05, -40 + 11.4 * i, 41.9 + h * .45), (.2, 3.4, 2.4), "paper")
    for i in range(3): casserole(k, 5.6, -36 + 19 * i, 2, 4.4, (6, 5, 4)[i], "copper")
    for i in range(3): k.lathe([(2 + i * .2, 0), (4.6, 3.6 + 0 * i), (4.3, 3.6), (1.6, .5), (0, .5)], "porcelain", 16, (5.8, 24, 2 + 1.5 * i))
    pot(k, 5.6, 38, 2, "steel", 70, 1.1)
    for i in range(7): k.tube([(7, -42 + 14 * i, .3), (7, -42 + 14 * i, -1.6), (8.2, -42 + 14 * i, -2), (8.4, -42 + 14 * i, -.9)], .2, "brass", 5)
@model("restaurant_coldroom", budget=3500, sharp=42)
def coldroom(k):
    """thick door of the cold room, shut. 66 x 108, wall = x 0"""
    k.box((1.6, 0, 54), (3.2, 70, 108), "walnut", .5); k.box((4.2, 0, 55), (3.6, 58, 98), "oak", .9); [k.box((6.3, 0, 55 + q), (.8, 54, 26), "steel", .3, 1) for q in (-32, 0, 32)]
    for z in (22, 88): k.box((6.9, 9, z), (1, 46, 4.6), "iron", .3, 1); k.cyl((5.4, 32, z - 5), 1.7, 10, "iron", 12, .3); [k.ball((7.5, y, z), .8, "brass", 8, 5) for y in (-10, 4, 18)]
    k.box((7.4, -22, 55), (2, 7, 12), "iron", .5); k.tube([(8, -22, 55), (10.6, -22, 55), (11, -18, 54), (11, -2, 50)], [1.2, 1.2, 1, .8], "brass", 10); k.lathe([(5, 0), (5, 1), (4.4, 1.5), (0, 1.5)], "brass", 24, (6.5, 0, 87 - 15), (0, 90, 0)); k.lathe([(4.2, 0), (0, .2)], "porcelain", 24, (8, 0, 72), (0, 90, 0)); k.box((8.4, .9, 73), (.2, .4, 4), "coral", turn=(-35, 0, 0))
@model("restaurant_enamel", budget=900, sharp=42)
def enamel(k):
    """sea green enamel lamp on a rod, zero point at the ceiling, 104 long"""
    k.cyl((0, 0, -1.4), 3.6, 1.4, "iron", 16, .3); k.cyl((0, 0, -92), .45, 91, "iron", 8); k.lathe([(1.4, -96), (1.8, -90), (1, -88)], "brass", 12); k.lathe([(10.6, -104), (11, -103.6), (9, -99.4), (4, -96.4), (1.6, -95), (1.4, -95.6), (3.8, -97.2), (8.6, -100.2)], "iron_sea", 28); k.ball((0, 0, -100), 3, "lit", 12, 8)
# ---------------------------------------------------------------- laundry
@model("restaurant_washers", budget=17000, sharp=40)
def washers(k):
    """three drums in iron cradles, 130 (y) x 40 x 40, back at x = 0, driven by belts from a shaft on the wall (z 128)"""
    k.box((20, 0, 1.6), (40, 130, 3.2), "iron", .5, 1)
    for i in range(3):
        y = (i - 1) * 42; k.cyl((20, y - 16.5, 21), 16, 33, "copper", 28, .6, (-90, 0, 0)); [k.ring((20, y + q, 21), 16.2, .7, "brass", 28, 5, (90, 0, 0)) for q in (-12, 12)]
        for s in (-1, 1): k.box((20, y + s * 18.4, 6.5), (34, 2.6, 8), "iron_sea", .4, 1); k.loft([[(20 + a, y + s * 18.4 + b, z) for a in (-1,) for b in (0,) for a, b in ((-w, -1.2), (w, -1.2), (w, 1.2), (-w, 1.2))] for w, z in ((13, 9), (6, 17), (4.4, 24))], "iron_sea"); k.cyl((20, y + s * 18.4 - 1.9, 21), 3.4, 3.8, "iron", 16, .4, (-90, 0, 0)); k.ball((20, y + s * 20.2, 21), 1.5, "brass", 10, 6)
        k.lathe([(7.4, 0), (7.4, 1.4), (6.2, 2), (5.8, 1.2), (0, 1.2)], "brass", 24, (35.2, y, 23), (0, 84, 0)); k.lathe([(5.9, 1.1), (0, 1.9)], "glass_sea", 24, (35.2, y, 23), (0, 84, 0)); k.box((37.4, y - 7.8, 23), (1.4, 2.4, 2), "iron", .3, 1)
        k.cyl((20, y + 14, 21), 1, 1, "iron") if False else None
        k.cyl((9, y + 20.1, 24), 5.6, 1.6, "iron", 20, .2, (-90, 0, 0)); k.tube([(9, y + 18, 24), (9, y + 21.9, 24)], 1, "brass", 8); k.box((9, y + 18.4, 16), (3, 2, 14), "iron_sea", .3, 1)
        for s in (-1, 1): k.box((9 + s * 5.5, y + 20.9, 76), (.35, 1.4, 104), "leather")
        k.cyl((9, y + 20.1, 128), 5.6, 1.6, "iron", 20, .2, (-90, 0, 0))
    k.cyl((9, -63, 128), 1.1, 128, "steel", 12, 0, (-90, 0, 0))
    for y in (-58, -20, 30, 59): k.box((.6, y, 128), (1.2, 5, 12), "iron_sea", .3, 1); k.box((4.8, y, 126), (8, 2.2, 2.4), "iron_sea", .3, 1); k.cyl((9, y - 1.5, 128), 2.4, 3, "iron_sea", 14, .3, (-90, 0, 0)); k.tube([(1, y, 122.6), (7.6, y, 126.4)], .8, "iron_sea", 6)
    for q, m in ((96, "copper"),): k.tube([(2.2, -63, q), (2.2, 63, q)], 1.1, m, 8); [k.box((1.2, y, q), (2.4, 1.6, 3.4), "brass", .3, 1) for y in (-50, 0, 50)]; [k.tube([(2.2, y, q), (2.6, y, 60), (4, y, 42), (11, y, 34.5)], .8, m, 8) for y in (-48, -6, 36)]; [(k.cyl((4.4, y, 60), 2, .6, "coral", 12, .2, (0, 90, 0)), k.cyl((2.6, y, 60), .5, 2, "brass", 8, turn=(0, 90, 0))) for y in (-48, -6, 36)]
def lump(k, x, y, z, s, a, mat="linen", t=0): k.pillow((x, y, z), s, mat, (t, t * .6, a), 18, 7, .7)
@model("restaurant_linen", budget=6000, sharp=180)
def linen(k):
    """the mountain of linen below the chute, 66 x 66 x 30: sheets in folds, one over the other"""
    R = random.Random(8)
    def heap(x, y, z, r, h, mat, seed, n=60, m=11):
        q = random.Random(seed); p = [q.uniform(0, 6) for _ in range(8)]; rings = []
        for j in range(m + 1):
            t = 1 - j / m * .97; row = []
            for i in range(n):
                a = 2 * pi * i / n; fold = sin(7 * a + p[0] + 3.2 * t) + .7 * sin(12 * a + p[1] - 5 * t) + .5 * sin(19 * a + p[2] + 4 * t); e = 1 + .09 * sin(3 * a + p[3]) + .05 * sin(5 * a + p[4]); c = r * t * e * (1 + .035 * fold * min(1, 2.2 * t)); zz = h * (1 - t ** 1.55) + 1.15 * fold * sin(pi * min(1, t * 1.02)) ** .8 + (1.6 * abs(sin(4 * a + p[5] + 2 * t)) if t < .8 else 0); row.append((x + c * cos(a), y + c * sin(a), z + (max(.9 * (1 + .6 * sin(13 * a + p[6])), zz) if j else 0)))
            rings.append(row)
        k.loft(rings, mat)
    heap(0, 0, 0, 30, 19, "linen", 1); heap(-5, 4, 10, 19, 17, "linen", 2, 48, 9); heap(13, -11, 3.5, 16, 14, "stripe_sea", 3, 44, 8); heap(9, 15, 3, 14, 13, "linen", 4, 44, 8); heap(-17, -13, 1, 14, 13, "stripe_rose", 6, 44, 8)
@model("restaurant_hamper", budget=6000, sharp=50)
def hamper(k):
    """canvas hamper on wheels, 48 x 48 x 40 with its load"""
    k.loft([[(x * q, y * q, z) for x, y, *_ in squircle(23, 5, 32)] for z, q in ((6, .84), (7, .88), (30, 1), (31.4, 1.02), (31.4, .95), (26, .92))], "canvas"); k.tube([(x * 1.02, y * 1.02, 31.2) for x, y, *_ in squircle(23, 5, 32)], .95, "iron_sea", 6, True); k.box((0, 0, 5.4), (38, 38, 1.8), "oak", .3, 1)
    for a in (-1, 1):
        for b in (-1, 1): k.cyl((a * 15, b * 15 - .7, 2), 2, 1.4, "iron", 12, .2, (-90, 0, 0)); k.box((a * 15, b * 15, 3.4), (1.4, 2.4, 2.8), "brass", .2, 1); k.tube([(a * 18.9, b * 18.9, 6), (a * 21.3, b * 21.3, 31)], .7, "iron_sea", 6)
    R = random.Random(2)
    for i in range(9): a = i * 2.4; r = 0 if i == 8 else 11; lump(k, r * cos(a), r * sin(a), 31.5 + (3 if not r else i % 3), (19, 15, 9), R.uniform(0, 180), ("linen", "stripe_sea", "white", "linen")[i % 4], R.uniform(-14, 14))
def sheet(k, w, h, mat, seed, x=0):
    """linen over a line at z = 0: it hangs down in front and a little behind"""
    R = random.Random(seed); p = R.uniform(0, 6); n = max(8, round(w / 3)); rings = []
    for j in range(n + 1):
        y = -w / 2 + w * j / n; f = lambda d: (.5 + d * .018) * sin(y * .42 + p) + d * .01 * sin(y * .15 + p * 2); P = [(-1.9 + f(h * .3) * .5, -h * .3), (-1.5, -h * .12), (-.7, -.6), (0, .6), (.7, -.6), (1.7 + f(h * .2) * .8, -h * .2), (1.6 + f(h * .55), -h * .55), (1.6 + f(h), -h + .8 * sin(y * .2 + p))]
        rings.append([(x + a, y, z) for a, z in P] + [(x + a + (.7 if i < 3 else -.7 if i > 3 else 0), y, z - (.5 if i == 3 else 0)) for i, (a, z) in reversed(list(enumerate(P)))])
    k.loft(rings, mat)
    for y in (-w / 2 + 2, 0, w / 2 - 2): k.box((x, y, .6), (2.6, .9, 2.6), "oak", .2, 1)
@model("restaurant_sheet", budget=2500, sharp=70)
def sheet_a(k): sheet(k, 58, 74, "linen", 1)
@model("restaurant_sheet_stripe", budget=2500, sharp=70)
def sheet_b(k): sheet(k, 46, 62, "stripe_sea", 5)
@model("restaurant_towels", budget=3000, sharp=70)
def towels(k):
    for i, y in enumerate((-20, 0, 19)):
        n = len(k.parts); sheet(k, 15, 34 - 3 * (i % 2), ("porcelain", "coral", "porcelain")[i], 3 + i); [p.move(0, y, 0) for p in k.parts[n:]]
@model("restaurant_linenshelf", budget=6000, sharp=45)
def linenshelf(k):
    """92 (y) x 18 x 88, back at x = 0, folded linen"""
    for y in (-45, 45): k.box((9, y, 44), (18, 2, 88), "planks_white", .3, 1)
    k.box((.5, 0, 44), (.9, 88.4, 86), "planks_sea"); k.box((9.4, 0, 89), (19.6, 95, 2.4), "planks_white", .5, 1); R = random.Random(6)
    for j, h in enumerate((4, 25, 46, 67)):
        k.box((9, 0, h), (17.6, 88.2, 1.6), "planks_white", .2, 1); y = -42
        while y < 30:
            w = R.choice((13, 15, 17)); m = R.choice(("linen", "linen", "porcelain", "stripe_sea", "linen", "rose" if j == 1 else "linen")); z = h + .8
            for i in range(R.randint(2, 5)): t = R.uniform(2.2, 3.2); k.box((9.4 + R.uniform(-.4, .4), y + w / 2 + R.uniform(-.3, .3), z + t / 2), (14.5, w - .8, t), m, .9); z += t - .02
            y += w + 1.6
@model("restaurant_ironing", budget=5000, sharp=45)
def ironing(k):
    """table for ironing 70 (y) x 26 x 34, back at x = 0, a shirt half done"""
    k.box((13, 0, 32.4), (26, 70, 3.2), "linen", 1.2, 3); k.box((13, 0, 30.2), (24, 67, 2), "oak", .3, 1)
    for x in (4, 22):
        for y in (-30, 30): k.box((x, y, 14.8), (2.6, 2.6, 29.6), "oak", .3, 1)
    for y in (-30, 30): k.box((13, y, 7), (18, 1.8, 2), "oak", .2, 1)
    k.box((13, 0, 8.6), (16, 62, 1.2), "oak", .2, 1); z = 34
    for x, y, a in ((18, 14, 0), (7, 24, 20), (7, 15, -10)): n = len(k.parts); k.loft([[(5.4, 0, q)] if False else [(x_, y_, q) for x_, y_ in ((-3.6, -2.3), (2, -2.1), (5.2, 0), (2, 2.1), (-3.6, 2.3))] for q in (0, 1.8)] + [[(x_ * .8, y_ * .8, 2.3) for x_, y_ in ((-3.6, -2.3), (2, -2.1), (5.2, 0), (2, 2.1), (-3.6, 2.3))]], "iron"); k.tube([(-2.4, 0, 2), (-2.4, 0, 4.6), (2, 0, 4.6), (2, 0, 2)], .5, "walnut", 7); put(k, n, x, y, z, a)
    k.box((14, -12, z + .25), (15, 24, .5), "porcelain", .2, 1); k.box((20, -25, z + .4), (5, 12, .9), "porcelain", .2, 1, (0, 0, 24)); k.box((8, -25, z + .4), (5, 12, .9), "porcelain", .2, 1, (0, 0, -24)); k.box((14, -2, z + .7), (9, 3, .8), "porcelain", .3, 1); [k.box((12, -40 * 0 + 8 * i - 24, 9.2 + 1.5), (12, 7, 3), "linen", .8) for i in range(3)]
# ---------------------------------------------------------------- hotel bar
def raised(k, x, y, z, w, h, mat="walnut", s=-1):
    """a panel that looks to x = s"""
    k.box((x, y, z), (.8, w - 1, h - 1), mat); [k.box((x + s * .5, y + q * (w - 2.4) / 2, z), (1.4, 2.4, h), mat, .3, 1) for q in (-1, 1)]; [k.box((x + s * .45, y, z + q * (h - 2.4) / 2), (1.3, w - 4.6, 2.4), mat, .3, 1) for q in (-1, 1)]
    k.tube([(x + s * .5, y + a * (w / 2 - 4.6), z + b * (h / 2 - 4.6)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], .25, "brass", 5, True)
@model("restaurant_counter", budget=9000, sharp=40)
def counter(k):
    """the bar, 368 (y) x 32 x 48, guests stand at +x. Zero point = middle of the gray block"""
    L = 368; k.box((-.5, 0, 2), (20, 354, 4), "walnut_dark"); k.box((0, 0, 23), (22, 358, 40), "walnut", .3, 1); k.box((0, 0, 46.2), (32, L, 3.6), "marble_black", .9, 3); k.box((0, 0, 43.4), (27, 363, 2.4), "walnut_dark", .6)
    for i in range(9): raised(k, 11.2, -160 + 40 * i, 23.5, 34, 34, "walnut", 1)
    for i in range(10): y = -180 + 40 * i; k.box((12, y if abs(y) < 180 else y * .985, 23), (2.4, 4, 38), "walnut_dark", .5); k.box((12.9, y if abs(y) < 180 else y * .985, 38), (1.6, 2.6, 5), "brass", .4, 1)
    k.tube([(18.5, -178, 7), (18.5, 178, 7)], 1.1, "brass", 12); [k.ball((18.5, s * 178, 7), 1.8, "brass", 12, 8) for s in (-1, 1)]
    for i in range(10): y = -171 + 38 * i; k.tube([(18.5, y, 7), (15, y, 5.6), (10, y, 5)], .7, "brass", 8); k.ring((18.5, y, 7), 1.1, .45, "brass", 12, 5, (90, 0, 0))
    for y in (-175.5, 175.5): k.box((0, y * 1.0228, 23), (18, .8, 32), "walnut_dark", .2, 1)
    z = 48; n0 = len(k.parts)
    for x, y, a in ((6, -120, 0), (-2, -112, 0), (4, 96, 0)): tumbler(k, x, y, z, 1.4, 3.2)
    wine(k, 7, 60, z); wine(k, 3, 66, z); bottle(k, -5, 62, z, "glass_sea", 12); k.lathe([(3, 0), (3.2, .5), (2.9, 1.1), (2.2, .5), (0, .5)], "glass_amber", 14, (6, -104, z)); k.box((-9, 130, z + .5), (9, 15, .9), "steel", .2, 1); [tumbler(k, -11 + 4 * (i % 2), 125.5 + 4.4 * (i // 2), z + .95, 1.2, 3) for i in range(5)]
    k.lathe([(1.7, 0), (2, 4.6), (1.9, 4.8), (1.6, 6), (.8, 6.8), (.75, 7.6), (0, 7.9)], "steel", 14, (-8, 78, z))
@model("restaurant_backbar", budget=22000, sharp=40)
def backbar(k):
    """the wall of bottles, 320 (y) wide, 154 high, back at x = 0, looks to +x. Steps of light, a sun of brass and mirror in the middle"""
    R = random.Random(12); L = 320; k.box((7, 0, 2), (13, 316, 4), "walnut_dark"); k.box((7, 0, 16), (14, L, 24), "walnut", .4, 1); k.box((8, 0, 29.4), (17.6, L + 3, 2.8), "marble_black", .7)
    for i in range(8): raised(k, 14.1, -140 + 40 * i, 16, 35, 20, "walnut", 1); k.ball((15.4, -140 + 40 * i + (13 if i % 2 else -13) * 0, 24), .8, "brass", 8, 6)
    k.box((.7, 0, 88), (1, L - 4, 116), "walnut_dark"); k.box((1.3, 0, 88), (.8, L - 8, 112), "mirror")
    for y in (-157, -66, 66, 157): k.box((5, y, 88.4), (10, 6, 115), "walnut", .6); k.box((10.2, y, 88.4), (.8, 2, 104), "brass", .2, 1)
    k.box((6, 0, 149.4), (13, L + 2, 7), "walnut", .8); k.box((7, 0, 154), (16, L + 6, 2.6), "walnut_dark", .8); k.box((12.9, 0, 149.4), (.6, L - 6, 1.2), "brass", .2, 1)
    for s in (-1, 1):
        for j, (h, d) in enumerate(((50, 9), (76, 8), (102, 7), (127, 6))):
            m = s * 111.5; k.box((d / 2 + 1.4, m, h), (d, 85.4, 1.1), "glass_sea"); k.box((2.3, m, h - 1.3), (1, 85, 1), "lit"); k.box((d + 1.7, m, h), (.6, 85.4, 1.5), "brass", .15, 1)
        for j, h in enumerate((30.8, 50.55, 76.55, 102.55, 127.55)):
            y = s * 111.5 - 39.5; top = (18, 24, 24, 22, 18)[j]
            while y < s * 111.5 + 40:
                r = R.uniform(1.5, 2.1); hh = R.uniform(.62, .86) * min(top, 17.5); c = R.choice(("glass_sea", "glass_amber", "glass_amber", "leather_sea", "rosewood", "glass", "wine", "ochre")); bottle(k, 5.6 - .3 * j, y, h, c, hh, r, R.choice(("gilded", "coral", "ink", "gilded")), n_=8, label=R.random() < .6); y += 2 * r + R.choice((1, 1.5, 2, 4.4))
    for i in range(17):        # the sun: rays from its foot
        a = pi * (i + .5) / 17; r0, r1 = 25, (62 if i % 2 else 54); q = .055; f = lambda r, t: (r * cos(t), 52 + r * sin(t)); k.loft([[(x, *f(r, t)) for r, t in ((r0, a - q * .8), (r1, a - q), (r1, a + q), (r0, a + q * .8))] for x in (1.5, 3.2)], "gilded" if i % 2 else "brass")
    k.lathe([(25.4, 0), (25.4, 3), (23.4, 4.4), (21.6, 4.4), (21.4, 2), (0, 2)], "brass", 48, (1.5, 0, 52), (0, 90, 0)) if False else None
    A = [pi * i / 24 for i in range(25)]; k.loft([[(x, r * cos(a), 52 + r * sin(a)) for x, r in ((1.5, 22), (4.6, 22), (4.6, 25.5), (1.5, 25.5))] for a in A], "brass"); k.loft([[(x, 21.9 * cos(a), 52 + 21.9 * sin(a)) for a in A] for x in (1.5, 3)], "lit_soft"); k.box((4.4, 0, 50), (6, 126, 4), "walnut", .5); k.box((7.6, 0, 50), (.6, 124, 1), "brass", .2, 1)
    for i in range(13): y = -54 + 9 * i; (bottle(k, 8, y, 30.8, ("glass_amber", "glass_sea", "cellars_bottle")[i % 3], 14 + (i * 5) % 4, 1.9) if abs(y) > 20 else wine(k, 9 - 4 * (i % 2), y, 30.8, 8))
    k.hull_box((7.5, 0, 77), (15, L, 154))
@model("restaurant_stool", budget=1600, sharp=45)
def stool(k): """30 high, sea green leather, brass"""; k.lathe([(8.6, 0), (8.8, .6), (7, 1.5), (2, 2.4), (1.4, 4), (1.3, 24), (2.4, 25.4)], "brass", 24); k.ring((0, 0, 9), 7.2, .55, "brass", 24, 6); [k.tube([(1, 0, 9), (7.2, 0, 9)], .4, "brass", 6).turn(z=a) for a in (0, 120, 240)]; k.cyl((0, 0, 25), 8.6, 1.6, "walnut", 24, .3); k.lathe([(9.4, 26.4), (9.8, 27.2), (9.6, 29), (8.4, 30), (4, 30.4), (0, 30.5)], "leather_sea", 28); k.ring((0, 0, 26.9), 9.75, .3, "brass", 28, 5)
@model("restaurant_bartable", budget=4500, sharp=42)
def bartable(k):
    """48 across, 30 high: walnut and brass, lamp, two glasses nobody finished"""
    k.lathe([(13, 0), (13.4, .7), (10, 1.8), (3, 3), (2, 6), (1.8, 24), (4, 27), (9, 28)], "walnut_dark", 24); k.ring((0, 0, 1.2), 13, .5, "brass", 28, 5); k.cyl((0, 0, 27.6), 23.4, 2.2, "walnut", 40, .5); k.ring((0, 0, 28.7), 23.5, .6, "brass", 40, 6); k.cyl((0, 0, 29.6), 19, .45, "marble_black", 36, .1); z = 30
    k.lathe([(3, 0), (3.1, .4), (1, 1), (.5, 2), (.5, 8)], "brass", 16, (-7, 0, z)); k.lathe([(5.2, 7), (5.1, 7.6), (3, 13), (2.6, 13), (4.7, 7)], "lit_soft", 20, (-7, 0, z)); k.ball((-7, 0, z + 13.4), .8, "brass", 8, 6); k.cyl((-7, 0, z + 7.4), .4, 6, "brass", 8); [k.tube([(-7, 0, z + 12.6), (-7 + 2.8 * cos(a), 2.8 * sin(a), z + 12.8)], .15, "brass", 5) for a in (0, 2.1, 4.2)]
    wine(k, 6, 7, z); tumbler(k, 9, -7, z, 1.4, 3.2); k.cyl((9, -7, z + .4), 1.15, 1.2, "glass_amber", 12); k.lathe([(2.6, 0), (2.8, .9), (2.4, 1), (2, .4), (0, .4)], "brass", 14, (4, -1, z)); k.box((11, 2, z + .1), (4, 2.7, .12), "porcelain", turn=(0, 0, 25)); k.box((12, 4, z + .26), (4, 2.7, .12), "coral", turn=(0, 0, 55))
@model("restaurant_banquette", budget=9000, sharp=45)
def banquette(k):
    """sofa along a wall, 180 (y) x 25 x 42, back at x = 0, buttoned leather"""
    L = 180; k.box((12, 0, 2), (22, L - 4, 4), "walnut_dark"); k.box((12.5, 0, 7.6), (24, L, 7.4), "walnut", .4, 1); k.box((24.6, 0, 7.6), (.5, L - 5, .9), "brass", .15, 1); k.box((1.2, 0, 26), (2.4, L, 32), "walnut", .3, 1); k.box((2.6, 0, 42.4), (5.2, L, 2.4), "walnut", .7)
    for i in range(6): y = -75 + 30 * i; k.pillow((14.6, y, 14.4), (20.6, 29.9, 8), "leather_sea", n=24, rows=8, square=.28)
    for i in range(18): y = -85 + 10 * i; k.pillow((4.3, y, 29.6), (6.4, 10.1, 24), "leather_sea", n=14, rows=10, square=.55)
    for i in range(17): k.ball((6.2, -80 + 10 * i, 33), .6, "brass", 7, 5)
    k.hull_box((12.5, 0, 9), (25, L, 18)); k.hull_box((3, 0, 30), (6, L, 27))
@model("restaurant_globe", budget=1200, sharp=45)
def globe(k): """pendant over the bar, zero point at the ceiling, 50 long"""; k.lathe([(1, -4), (2.2, -2.4), (4, -1), (4, 0)], "brass", 18); k.cyl((0, 0, -32), .45, 30, "brass", 8); k.lathe([(4.4, -37), (4.2, -35), (1.6, -33), (.8, -31)], "brass", 18); k.ball((0, 0, -42.6), 7, "lit_soft", 20, 12); k.ring((0, 0, -42.6), 7.1, .35, "brass", 24, 5); k.lathe([(0, -51), (.9, -50.4), (1.2, -49.4)], "brass", 10)
