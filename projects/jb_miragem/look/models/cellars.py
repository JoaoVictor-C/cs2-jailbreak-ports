"""Own models under the hotel: the last boat, the casks, the boilers, the swan of ice, lamps and small things. +x = front, z = 0 the foot (or the plate at the wall, or the top of a hanging thing)"""
from kit import *
import math
S = lambda *a: math.sin(math.radians(a[0])); C = lambda *a: math.cos(math.radians(a[0]))
FACE = (0, 90, 0)        # a lathe that looks to +x
STAND = (90, 0, 90)        # a flat outline (y, z), its thickness grows to +x
def part(k, make, x=0, y=0, z=0, a=0):
    n = len(k.parts); make(); [p.turn(z=a).move(x, y, z) for p in k.parts[n:]]; return k.parts[n:]
def band(k, x, r0, r1, w, zc, mat="iron", n=32):
    """a hoop around something that lies along x: from r0 to r1, w wide"""
    return k.loft([[(x + d, q * C(a), zc + q * S(a)) for d, q in ((-w / 2, r0), (w / 2, r0), (w / 2, r1), (-w / 2, r1))] for a in [360 * i / n for i in range(n)]], mat, closed=True)
def wheel(k, at, r, mat="brass", spokes=5, t=.9, axis=FACE):
    """hand wheel, looks to +x"""
    x, y, z = at; k.ring(at, r, t, mat, 20, 6, FACE); k.cyl((x - 2, y, z), r * .2, 3.4, mat, 10, .4, FACE)
    for i in range(spokes): a = 360 * i / spokes + 18; k.tube([(x, y + r * .12 * C(a), z + r * .12 * S(a)), (x, y + r * C(a), z + r * S(a))], t * .55, mat, 6)
def gauge(k, at, r, hand=40):
    x, y, z = at; k.cyl(at, r, 3, "brass", 20, .5, FACE); k.cyl((x + 2.8, y, z), r * .84, .5, "porcelain", 20, 0, FACE); k.box((x + 3.5, y + r * .25 * C(hand), z + r * .25 * S(hand)), (.3, r * .75, .5), "black", turn=(hand, 0, 0)); k.cyl((x + 3.1, y, z), r * .12, .8, "brass", 8, 0, FACE)
    for a in range(-40, 221, 52): k.box((x + 3.45, y + r * .66 * C(a), z + r * .66 * S(a)), (.2, r * .18, r * .05), "black", turn=(a, 0, 0))

# ---------------------------------------------------------------- the last boat: a mahogany runabout of the thirties. z = 0 is the water, the deck lies 18 above it
def hull(x):
    """half width at the deck, height of the deck edge, half width and height of the chine, keel"""
    u = (x + 150) / 300; b = 51 * (1 - max(0, (u - .42) / .58) ** 2.5) if u > .42 else 51 * (1 - .17 * ((.42 - u) / .42) ** 2); b = max(b, 1.3); z = 17 + 10 * max(0, (u - .35) / .65) ** 2; cb = max(.9, b * (.9 - .5 * max(0, (u - .45) / .55) ** 1.5)); cz = -5 + 17 * max(0, (u - .6) / .4) ** 2.2; return b, z, cb, cz, min(cz - .6, -13 + 21 * max(0, (u - .72) / .28) ** 2)
deck = lambda x, y: hull(x)[1] + 3.2 * (1 - min(1, abs(y) / hull(x)[0]) ** 2)
@model("cellars_boat", budget=15000, sharp=34)
def boat(k):
    pits = ((-104, -58), (-20, 34)); rings = []; X = sorted({*[-150 + 12.5 * i for i in range(25)], 146, *[q + s for p in pits for q in p for s in (-.15, .15)]})
    for x in X:
        b, z, cb, cz, kz = hull(x); pit = any(a < x < c for a, c in pits); i = b - 7 if pit else b * .8; R = [(i, deck(x, i)), (i - 1.5, 4)] if pit else [(i, deck(x, i)), (b * .3, deck(x, b * .3))]; half = [(0, kz), (cb * .55, kz + (cz - kz) * .5), (cb, cz), ((cb + b) / 2 + b * .012, (cz + z) / 2), (b, z), *R]; rings.append([(x, y, h) for y, h in half] + [(x, -y, h) for y, h in half[:0:-1]])
    k.loft(rings, "rosewood")
    line = lambda y, a, c, n=7, h=.1, w=.34, m="linen": k.loft([[(x, y(x) + s * w, deck(x, y(x)) + q) for s, q in ((-1, -.3), (1, -.3), (1, h), (-1, h))] for x in [a + (c - a) * i / n for i in range(n + 1)]], m)        # the light lines between the planks
    for i in range(1, 6):
        for s in (-1, 1):
            y = 8.2 * i; end = max(x for x in range(34, 148, 3) if hull(x)[0] > y + 3); line(lambda x, y=y * s: y, 35.5, end, 9); line(lambda x, y=y * s: y, -147, -106, 4)
            if i < 6: line(lambda x, y=y * s: y, -56, -21.5, 4)
    for a, c in ((35.5, 138), (-147, -106), (-56, -21.5)): line(lambda x: 0, a, c, 9)
    for s in (-1, 1):
        k.tube([(x, s * (hull(x)[0] + .2), hull(x)[1] - 1.2) for x in X[::2] + [149]], .9, "brass", 8)        # rub rail
        k.loft([[(x, s * (hull(x)[2] * .35 + hull(x)[0] * .65 + o), hull(x)[3] * .35 + hull(x)[1] * .65 + q - 3) for o, q in ((-2, -.9), (1.1, -.9), (1.1, .9), (-2, .9))] for x in range(-149, 141, 17)], "linen")        # the white line along the side
    k.tube([(150.2, 0, 27), (150.6, 0, 20), (149, 0, 12), (140, 0, 5)], .8, "brass", 8)
    for a, c in pits:        # coaming, floor, seats
        b0, b1 = hull(a)[0] - 7.6, hull(c)[0] - 7.6; M = [(a + (c - a) * i / 4) for i in range(5)]; rim = [(x, hull(x)[0] - 7.4, deck(x, hull(x)[0] - 7.4) + .7) for x in M]; k.tube(rim + [(x, -y, z) for x, y, z in rim[::-1]], 1, "rosewood", 8, True); w = 2 * min(b0, b1) - 2
        for i in range(8): k.box((( a + c) / 2, -w / 2 + w * (i + .5) / 8, 4.5), (c - a - 1, w / 8 - .5, 1.4), "deck")
        k.box((a + 12, 0, 8), (20, w - 1, 6), "rosewood", .4); [k.pillow((a + 12.5, s * w / 4, 13.2), (20, w / 2 - 1.6, 5.4), "cellars_hide", square=.28) for s in (-1, 1)]; [k.pillow((a + 3.3, s * w / 4, 20.5), (5, w / 2 - 1.6, 13), "cellars_hide", turn=(0, -8, 0), square=.28) for s in (-1, 1)]
    k.box((33, 0, 15), (2, 2 * hull(33)[0] - 15, 9), "walnut", .5); [gauge(k, (28.6, y, 16), 2.3, h) for y, h in ((-12, 30), (-6, 120), (18, 70))] if False else [k.cyl((32.2, y, 15.5), 2.2, 1, "brass", 14, .2, (0, -90, 0)) for y in (-10, -4, 2)]; k.tube([(32.5, 17, 14), (24, 17, 18)], .8, "brass", 8); n = len(k.parts); k.ring((0, 0, 0), 7, .7, "walnut", 20, 6); [k.tube([(0, 0, 0), (7 * C(a), 7 * S(a), 0)], .4, "brass", 6) for a in (90, 210, 330)]; k.cyl((0, 0, -.8), 1.4, 1.8, "brass", 10, .3); [p.turn(0, -64, 0).move(24, 17, 18) for p in k.parts[n:]]
    w = hull(38)[0] - 6; z = deck(38, 0) - .4; A = [(44 - abs(y) * .16, y, z - (abs(y) / w) ** 2 * 2.6) for y in (-w, -w / 2, 0, w / 2, w)]; top = [(x - 7, y * .95, q + 15 - (abs(y) / w) * 3) for x, y, q in A]; k.tube(A, .8, "brass", 8); k.tube(top, .7, "brass", 8); [k.tube([A[i], top[i]], .6, "brass", 8) for i in (0, 2, 4)]; k.loft([[a, t, (t[0] + .3, *t[1:]), (a[0] + .3, *a[1:])] for a, t in zip(A, top)], "glass")
    k.lathe([(3, 0), (3, .8), (1.4, 1.6), (1.4, 3), (2.6, 4.4), (2.2, 7), (.2, 8.4)], "brass", 14, at=(122, 0, deck(122, 0) - .3)); k.box((72, 0, deck(72, 0) + .4), (26, 22, 1.4), "rosewood", .5)
    for x, y in ((136, 0), (-140, 34), (-140, -34), (48, 34), (48, -34)): z = deck(x, y) - .4; [k.cyl((x + d, y, z), .6, 2.4, "brass", 8) for d in (-1.6, 1.6)]; k.tube([(x - 4.5, y, z + 2.9), (x - 2, y, z + 2.4), (x + 2, y, z + 2.4), (x + 4.5, y, z + 2.9)], [.45, .8, .8, .45], "brass", 8)
    k.tube([(-144, -31, deck(-144, -31) - 1), (-148, -31, 50)], .6, "brass", 8); k.ball((-148, -31, 50.6), 1.3, "brass", 10, 6); k.loft([[(-148.2 + q * .1 + i * 2.4, -31 + math.sin(i * 1.1) * 1.3 + t, 47 - q - i * 1.4) for q, t in ((0, -.12), (0, .12), (11 - i * 1.1, .12), (11 - i * 1.1, -.12))] for i in range(6)], "coral")
    k.plate([(-9, 0), (9, 0), (9, 5), (-9, 5)], .6, "brass", .2, (-149.4, 0, 6), (90, 0, -90)) if False else None
# ---------------------------------------------------------------- wine
def saddle(k, x, w, r, zc, h, t=6, mat="walnut_dark"):
    """a block of wood that holds a lying cask"""
    k.plate([(-w, .3), (w, .3), (w, h), *[(r * C(a), zc + r * S(a)) for a in [(-90 + math.degrees(math.acos(max(-1, min(1, (zc - h) / r)))) * (1 - 2 * i / 10)) for i in range(11)]], (-w, h)], t, mat, .4, (x, 0, 0), STAND)
def staves(k, R, L, zc, mat="cellars_oak", n=32, hoops=(.05, .2, .8, .95)):
    at = (-L, 0, zc); w = lambda t: R * (1 - .13 * (2 * t - 1) ** 2); k.lathe([(w(0) - 4, 0), *[(w(i / 8), L * i / 8) for i in range(9)], (w(1) - 3, L), (w(1) - 3.6, L - 5), (0, L - 5)], mat, n, at, FACE)
    for t in hoops: h = max(1.7, R * .035); band(k, -L + t * L, w(t) - 1.2, w(t) + .7, 2 * h, zc, n=n)
    for i in range(n // 2): a = 360 * (i + .5) / (n // 2); k.tube([(-L * .5 + L * (t - .5), (w(t) + .02) * C(a), zc + (w(t) + .02) * S(a)) for t in (.24, .5, .76)], .22, "walnut_dark", 4)        # joints between the staves
    return w(1) - 3.6
def head(k, r, zc, door=True, mat="cellars_oak"):
    """the front boards with a bar, a small door with its iron bolt and the brass tap"""
    for i in range(-3, 4):
        y = i * r / 3.6; h = math.sqrt(max(0, r * r - y * y)) - 1; k.box((-5, y, zc), (.5, .4, 2 * h), "walnut_dark")
    k.box((-3.6, 0, zc + r * .12), (3.4, 2 * r * .985, r * .2), mat, .6); k.box((-2.2, 0, zc + r * .12), (1.6, r * .5, r * .13), "brass", .4)
    if door: w, h = r * .25, r * .5; z = zc - r * .9; k.plate([(-w, 0), (w, 0), (w * .9, h), *[(w * .9 * C(a), h + w * .5 * S(a)) for a in (30, 60, 90, 120, 150)], (-w * .9, h)], 3, mat, .6, (-5, 0, z), STAND); k.box((-1.6, 0, z + h * .62), (1.6, w * 2.3, 2.4), "iron", .4); k.cyl((-1.4, 0, z + h * .62), 2, 3.2, "iron", 8, .4, FACE)
    z = zc - r * .6; y = r * .5; k.tube([(-5, y, z), (4, y, z), (6, y, z - 1), (6.4, y, z - 5)], [1.5, 1.5, 1.6, 1.3], "brass", 10); k.cyl((2, y, z), 1, 4, "brass", 8, .2); k.box((2, y, z + 4.6), (1.2, 6, 1.2), "brass", .4)
@model("cellars_cask", budget=5200, sharp=36)
def cask(k):
    """R 66, 96 long, front at x = 0, back at -96, on two saddles. 140 high"""
    R = 66; z = R + 8; r = staves(k, R, 96, z); head(k, r, z); [saddle(k, x, 46, R * (1 - .13 * (2 * (x + 99 - 3) / 96 - 1) ** 2) - .6, z, 26) for x in (-82, -20)]; [k.box((-48, s * 40, 3), (92, 8, 6), "walnut_dark", .6) for s in (-1, 1)]; k.hull_box((-48, 0, 70), (96, 118, 140))
@model("cellars_great", budget=14000, sharp=36)
def great(k):
    """the Great Cask of the house: R 92, 130 long, its front carved: the sun over the waves, the sign of the Miragem"""
    R = 92; z = R + 12; r = staves(k, R, 130, z, n=40, hoops=(.04, .13, .3, .7, .87, .96)); [saddle(k, x, 66, R * (1 - .13 * (2 * (x + 134) / 130 - 1) ** 2) - .6, z, 40, 8) for x in (-112, -28)]; [k.box((-66, s * 58, 4), (126, 12, 8), "walnut_dark", .8) for s in (-1, 1)]
    k.ring((-4.6, 0, z), r * .75, 1.6, "walnut_dark", 44, 8, FACE, .8); k.ring((-3.6, 0, z), r * .66, 2.2, "gilded", 40, 8, FACE, .8); k.cyl((-5.2, 0, z), r * .65, 1.6, "walnut_dark", 40, 0, FACE); q = r * .6; zs = z - q * .08
    for i in range(13): a = 180 * i / 12; l = q * (.92 if i % 2 == 0 else .74); w = 3.6 if i % 2 == 0 else 2.6; e = .46 * q; k.loft([[(-3.7, e * C(a) - w * S(a) * s, zs + e * S(a) + w * C(a) * s) for s in (-1, 1)] + [(-2, e * C(a), zs + e * S(a))], [(-3.5, l * C(a) + .1 * s * S(a), zs + l * S(a) - .1 * s * C(a)) for s in (1, -1)] + [(-3.3, l * C(a), zs + l * S(a))]], "gilded")
    k.plate([(q * .4 * C(a), q * .4 * S(a)) for a in range(0, 181, 15)], 3, "gilded", .8, (-3.9, 0, zs), STAND)
    for j in range(3): h = zs - 5 - 9.5 * j; w = math.sqrt(max(1, (q * .97) ** 2 - (h - 4 - z) ** 2)); n = 24; up = [(-w + 2 * w * i / n, 2.6 * math.sin(i / n * (6 - j) * math.pi + j * 1.6)) for i in range(n + 1)]; k.loft([[(-3.8, y, h + v - 4.2), (-1.6, y, h + v - 3.4), (-1.6, y, h + v), (-3.8, y, h + v + .8)] for y, v in up], "gilded")
    for a in range(0, 360, 15): (k.ball((-4.4, (r - 2.6) * C(a), z + (r - 2.6) * S(a)), 1.9, "gilded", 8, 5) if not 250 < a < 290 else None)
    w, h = 15, 9; zz = z - r * .95; k.plate([(-w, 0), (w, 0), (w * .9, h), (w * .6, h + 6), (0, h + 8), (-w * .6, h + 6), (-w * .9, h)], 4, "cellars_oak", .8, (-5, 0, zz), STAND); k.box((0, 0, zz + 7), (2, 36, 3), "iron", .5); k.cyl((0, 0, zz + 7), 3, 4, "iron", 8, .6, FACE); k.tube([(-5, 32, zz + 16), (7, 32, zz + 16), (9.4, 32, zz + 14.6), (10, 32, zz + 9)], [2.3, 2.3, 2.4, 1.9], "brass", 12); k.cyl((4, 32, zz + 16), 1.5, 6, "brass", 10, .3); k.box((4, 32, zz + 22.6), (1.8, 9, 1.8), "brass", .6); k.hull_box((-65, 0, 98), (130, 168, 196))
@model("cellars_keg", budget=1900, sharp=36)
def keg(k):
    """a lying barrel, R 17, 44 long (x), its middle at 17"""
    at = (-22, 0, 17); w = lambda t: 17 * (1 - .18 * (2 * t - 1) ** 2); k.lathe([(0, 1.6), (w(0) - 1.6, 1.6), (w(0) - 1.2, 0), *[(w(i / 6), 44 * i / 6) for i in range(7)], (w(1) - 1.2, 44), (w(1) - 1.6, 42.4), (0, 42.4)], "cellars_oak", 20, at, FACE); [band(k, -22 + 44 * t, w(t) - .8, w(t) + .45, 2.6, 17, n=20) for t in (.04, .2, .34, .66, .8, .96)]; k.cyl((21.3, 0, 11), 1.5, 1.6, "oak", 8, .3, FACE)
@model("cellars_rack", budget=9500, sharp=38)
def rack(k):
    """shelf for lying bottles, 96 wide, 116 high, 20 deep, back at x = -20"""
    R = k.R; W, H, D = 96, 116, 20; nx, nz = 9, 10; cw, ch = (W - 6) / nx, (H - 14) / nz; k.box((-D + .9, 0, H / 2), (1.2, W - 2, H - 2), "walnut_dark"); [k.box((-D / 2, s * (W / 2 - 1.5), H / 2), (D, 3, H), "walnut", .4) for s in (-1, 1)]; k.box((-D / 2 + .5, 0, 3), (D - .2, W - 5, 6), "walnut", .4); k.box((-D / 2 + 1, 0, H + .8), (D + 4, W + 4, 3.2), "walnut", .9, 3)
    for j in range(nz + 1): k.box((-D / 2 + .2, 0, 6.5 + j * ch), (D - 1.4, W - 5, 1), "walnut", .2)
    for i in range(1, nx): k.box((-D / 2, -W / 2 + 3 + i * cw, 6 + H / 2 - 7), (D - 2.4, .7, H - 14), "walnut")
    for j in range(nz):
        for i in range(nx):
            if R.random() < .16: continue
            y, z = -W / 2 + 3 + (i + .5) * cw, 7 + j * ch + 2; x = R.uniform(-1.6, .6); f = R.choice(("velvet_wine", "velvet_wine", "gilded", "velvet_sea")); k.lathe([(1.85, 0), (1.85, 11), (.75, 13.6), (.72, 15.4)], "cellars_bottle", 8, (-18.2, y, z), FACE); k.lathe([(.86, 0), (.9, 3.4), (.5, 3.7)], f, 8, (-18.2 + 15 + x * .4, y, z), FACE)
    k.plate([(-11, 0), (11, 0), (11, 5), (-11, 5)], .7, "brass", .2, (-.3, 0, H - 6.6), STAND); k.hull_box((-10, 0, 59), (20, 96, 118))
@model("cellars_bottles", budget=900, sharp=38)
def bottles(k):
    """three standing bottles and two glasses, for a table"""
    for x, y, h, f in ((0, 0, 1, "velvet_wine"), (3, 4.6, .94, "gilded"), (-3.4, 4.2, 1.04, "velvet_wine")): k.lathe([(1.7, 0), (1.85, .5), (1.85, 7 * h), (.8, 9.4 * h), (.68, 10.4 * h)], "cellars_bottle", 12, (x, y, 0)); k.lathe([(.8, 9.9 * h), (.8, 12.2 * h), (.4, 12.5 * h)], f, 10, (x, y, 0))
    for x, y in ((2, -6), (-3, -8)): k.lathe([(1.4, 0), (1.3, .25), (.2, .5), (.2, 3.2), (1.3, 4.4), (1.5, 6), (1.2, 7.2), (1.05, 7.2), (1.3, 6), (1.1, 4.6), (0, 3.9)], "glass", 12, (x, y, 0))
@model("cellars_candles", budget=900, sharp=40)
def candles(k):
    """three candles on a brass dish, 11 high"""
    k.lathe([(4.6, 0), (5, .3), (5.2, 1.2), (4.8, 1.1), (4.4, .6), (0, .6)], "brass_old", 20)
    for x, y, h in ((-1.6, -1.2, 8), (1.9, -.6, 5.4), (.1, 2, 6.6)): k.lathe([(1.5, .4), (1.1, 1), (.95, h * .7), (1.1, h - .2), (.5, h)], "ivory", 10, (x, y, 0)); k.lathe([(.1, h - .1), (.5, h + .7), (.36, h + 1.6), (0, h + 2.9)], "lit", 8, (x, y, 0))
# ---------------------------------------------------------------- lamps
@model("cellars_pendant", budget=900, sharp=38)
def pendant(k):
    """enamel shade, z = 0 is the end of its rod, the bulb hangs at -12"""
    k.lathe([(1.2, 0), (2.4, -1), (2.6, -4), (1.6, -4.6)][::-1], "brass_old", 14); out = [(2.5, -4), (4.4, -5.4), (9, -8), (14.6, -12), (15.2, -13.2)]; k.lathe([(14.5, -13.2), (8.6, -8.9), (4.1, -6.3), (2.2, -5.2)][:0] + [(0, -5.2), (4, -6.4), (8.7, -9), (14.4, -13.1), (15.2, -13.4), (14.8, -12), (9, -7.9), (4.4, -5), (2.4, -3.6), (0, -3.5)], "cellars_enamel", 24); k.lathe([(0, -14.6), (1.9, -13.8), (2.8, -11.8), (2.1, -9.4), (1.2, -7.6), (0, -7.4)], "lit", 12)
@model("cellars_bulkhead", budget=1100, sharp=38)
def bulkhead(k):
    """ship lamp on a wall, x = 0 is the wall"""
    k.lathe([(6.2, 0), (6.6, .6), (6.2, 2), (4.9, 2.4)], "iron", 20, turn=FACE); k.lathe([(4.6, 2.2), (4.4, 4.6), (2.9, 6.6), (0, 7.3)], "lit", 16, turn=FACE)
    for a in (0, 60, 120): k.tube([(2, 5.4 * C(a), 5.4 * S(a)), (5.4, 4.9 * C(a), 4.9 * S(a)), (7.6, 2.6 * C(a), 2.6 * S(a)), (8.2, 0, 0), (7.6, -2.6 * C(a), -2.6 * S(a)), (5.4, -4.9 * C(a), -4.9 * S(a)), (2, -5.4 * C(a), -5.4 * S(a))], .32, "iron", 6)
    k.ring((5, 0, 0), 5.1, .32, "iron", 20, 6, FACE)
@model("cellars_lantern", budget=1300, sharp=38)
def lantern(k):
    """storm lantern that burns, 17 high with its handle"""
    k.lathe([(4, 0), (4.2, .5), (4, 2.6), (2.4, 3.4), (1.8, 4)], "brass_old", 16); k.lathe([(1.7, 3.9), (2.6, 5.6), (2.7, 7.4), (1.7, 9.6)], "lit", 14); k.lathe([(1.9, 9.5), (2.5, 9.9), (2.4, 11), (1.5, 11.8), (1.6, 12.6), (.5, 13.2)], "brass_old", 14); k.ring((0, 0, 7.2), 2.95, .16, "brass_old", 16, 5)
    for s in (-1, 1): k.tube([(0, s * 3.4, 2.2), (0, s * 4.3, 4.5), (0, s * 4.2, 9), (0, s * 2.1, 10.6)], .42, "brass_old", 6)
    k.tube([(0, 4.2 * C(a), 8.5 + 8 * S(a)) for a in range(0, 181, 20)], .18, "iron", 5)
# ---------------------------------------------------------------- the boilers
@model("cellars_boiler", budget=15000, sharp=36)
def boiler(k):
    """fire tube boiler in its bed of bricks: 144 wide, 170 deep (x -170..0), the drum to 196. Left door open: the fire"""
    z = 128; r = 60; k.box((-88, 0, 50), (164, 140, 100), "brick_dark", .6); k.box((-88, 0, 102), (168, 144, 6), "concrete", .8); k.lathe([(r - 3, 0), (r, 3), (r, 165)], "cellars_drum", 36, (-169, 0, z), FACE)
    for x in (-150, -100, -50, -12): band(k, x, r - .8, r + 1, 6, z, n=36)
    for x in (-150, -50):
        for a in range(-20, 201, 20): k.ball((x, (r + 1) * C(a), z + (r + 1) * S(a)), 1.1, "iron", 6, 4)
    for x in (-130, -80, -30): [k.box((x, s * 71, 50), (5, 3, 99), "iron", .4) for s in (-1, 1)]
    # the front: one plate of cast iron with a round head
    k.plate([(-68, 0), (68, 0), (68, z), *[(68 * C(a), z + 68 * S(a)) for a in range(10, 171, 10)], (-68, z)], 5, "iron", 1, (-6, 0, 0), STAND); k.ring((-1, 0, z), 62, 2.2, "iron", 40, 8, FACE, .8)
    for a in range(0, 360, 20): k.ball((-.6, 62 * C(a), z + 62 * S(a)), 1.9, "brass", 8, 5)
    for s in (-1, 1):        # the two half round doors of the smoke box
        A = [(s * 3 if c == 0 else s * (3 + 50 * C(c)), 0) for c in ()]; out = [(1.5, -50), *[(1.5 + 50 * C(a), 50 * S(a)) for a in range(-80, 81, 16)], (1.5, 50)]; k.plate([(s * y, h) for y, h in out][::s], 3.4, "cellars_drum", .8, (-1, 0, z), STAND)
        for h in (-26, 26): k.box((3.2, s * 32, z + h), (1.8, 40, 3.4), "iron", .5); k.cyl((3, s * 53, z + h - 4), 2, 8, "brass", 10, .5)
    k.cyl((2, 0, z), 7, 3.4, "iron", 16, .8, FACE); wheel(k, (9, 0, z), 12, "brass", 6, 1.1); k.cyl((3, 0, z), 1.4, 6, "brass", 10, 0, FACE)
    # fire doors, ash pits
    for s in (-1, 1):
        y = 33 * s; arch_ = lambda w, h, e: [(y - w, 0), (y + w, 0), (y + w, h), *[(y + w * C(a), h + e * S(a)) for a in (22, 45, 67, 90, 112, 135, 158)], (y - w, h)]; k.plate(arch_(23, 26, 11), 3, "iron", .8, (-1.6, 0, 33), STAND); k.plate(arch_(18, 21, 8.5), 1.5, "cellars_fire", 0, (.3, 0, 37), STAND); k.plate(arch_(21, 12, 4), 2.4, "iron", .6, (-1.6, 0, 8), STAND); k.plate([(y - 17, 0), (y + 17, 0), (y + 17, 9), (y - 17, 9)], .9, "cellars_fire", 0, (.4, 0, 11), STAND); [k.box((1.6, y + q, 15.5), (1, 2, 11), "iron", .2) for q in (-12, -6, 0, 6, 12)]
        n = len(k.parts); k.plate([(0, 0), (37, 0), (37, 22), *[(18.5 + 18.5 * C(a), 22 + 9 * S(a)) for a in (22, 45, 67, 90, 112, 135, 158)], (0, 22)], 2.6, "cellars_drum", .7, (0, 0, 0), STAND); [k.box((3, 18, h), (1.4, 34, 2.6), "iron", .4) for h in (6, 20)]; k.tube([(2.4, 31, 9), (5, 31, 10), (5, 31, 17), (2.4, 31, 18)], .7, "brass", 8)
        if s < 0: [k.box((2.95, 12 + 6 * i, 13), (.5, 3, 7), "cellars_fire") for i in range(3)]; [p.move(2, y - 18.5, 36.5) for p in k.parts[n:]]
        else: [p.turn(z=-112).move(3, y + 19, 36.5) for p in k.parts[n:]]        # open, one sees into the fire
        k.cyl((2.4, y + (19 if s > 0 else -19), 39), 1.5, 22, "iron", 8)
    k.box((.2, 0, 78), (2, 52, 9), "brass", .4); k.box((1.3, 0, 78), (.6, 48, 5.6), "walnut_dark"); gauge(k, (-1, -30, 88 + 112), 7.5, 50) if False else None
    for y, h in ((-46, 60), (46, 130)): gauge(k, (-1.2, y * .98, 89), 7, h)
    k.lathe([(17, 0), (17, 4), (14, 5), (14, 16), (11, 22), (5, 25), (5, 28), (0, 28)], "brass_old", 24, (-90, 0, z + r - 5)); k.cyl((-130, 0, z + r - 4), 5, 14, "iron", 12, .6); wheel(k, (-130, 0, z + r + 14), 7, "brass"); k.cyl((-40, 0, z + r - 4), 4, 12, "brass", 12, .6); k.hull_box((-85, 0, 95), (170, 144, 190))
@model("cellars_engine", budget=9000, sharp=36)
def engine(k):
    """small steam engine with its flywheel and the dynamo for the lamps. 170 long (y), 56 deep (x -28..28), wheel to 92"""
    k.box((0, 0, 6), (52, 170, 12), "brick_dark", .8); k.box((0, 0, 13.5), (48, 166, 3), "slate_floor", .5); k.box((-10, -30, 21), (16, 88, 12), "cellars_green", 1.5); k.cyl((-10, -78, 34), 12, 34, "cellars_green", 24, 1, (-90, 0, 0)); [k.cyl((-10, y, 34), 14, 4, "iron", 24, .8, (-90, 0, 0)) for y in (-80, -46)]; k.cyl((-10, -82, 34), 5, 4, "brass", 12, .6, (-90, 0, 0)); [k.ring((-10, y, 34), 12.2, .7, "brass", 24, 6, (-90, 0, 0)) for y in (-70, -58)]
    k.cyl((-10, -43, 34), 1.8, 36, "steel", 10, 0, (-90, 0, 0)); k.box((-10, -8, 34), (7, 8, 9), "brass", 1); [k.box((-10 + s * 5.5, -14, 28.6), (3, 46, 3), "steel", .4) for s in (-1, 1)]; k.tube([(-10, -8, 34), (-3.5, 28, 48)], 2, "steel", 8); k.box((-3.5, 23.5, 41), (4, 8, 22), "iron", 1, turn=(33, 0, 0)); k.cyl((-22, 20, 34), 3, 48, "steel", 12, .4, FACE)
    for x in (-18, 2): k.box((x, 20, 24), (7, 16, 20), "cellars_green", 1.5); k.cyl((x - 3.6, 20, 34), 7, 7.2, "brass", 14, .8, FACE)
    k.lathe([(38, -4), (40.5, -3.6), (40.5, 3.6), (38, 4), (35.5, 3), (35.5, -3)][::-1] if False else [(40, -4), (41, -3.4), (41, 3.4), (40, 4)], "iron", 44, (18, 20, 50.5), FACE) if False else k.loft([[(18 + d, 20 + q * C(a), 51 + q * S(a)) for d, q in ((-4, 36), (4, 36), (4, 40), (-4, 40))] for a in range(0, 360, 9)], "iron", closed=True); k.ring((22.4, 20, 51), 38, .6, "brass", 44, 5, FACE); k.cyl((12, 20, 51), 6, 12, "iron", 16, 1, FACE); [k.tube([(18, 20 + 5 * C(a), 51 + 5 * S(a)), (18, 20 + 36.5 * C(a), 51 + 36.5 * S(a))], [2.6, 1.8], "iron", 8) for a in range(8, 360, 60)]
    [p.move(0, 0, -17) for p in ()]; k.box((18, 20, 15.4), (16, 20, 1), "iron"); k.tube([(18, 20, 34), (18, 20, 51)], 3, "iron", 8)
    k.box((4, 66, 18), (26, 30, 6), "iron", .8); k.cyl((-10, 66, 31), 12, 28, "cellars_green", 20, 2, FACE); k.cyl((17, 66, 31), 7, 8, "iron", 16, .6, FACE); [k.ring((x, 66, 31), 12, .9, "brass", 20, 6, FACE) for x in (-5, 13)]
    R_, r_ = 40.4, 7.3; d = (46, -20); L = math.hypot(*d); a = math.atan2(d[1], d[0]); q = math.acos((R_ - r_) / L); P = [(20, 51, R_, a + q), (66, 31, r_, a + q), (66, 31, r_, a - q), (20, 51, R_, a - q)]; pts = [(y + e * math.cos(b), h + e * math.sin(b)) for y, h, e, b in P]
    for (y0, z0), (y1, z1) in ((pts[0], pts[1]), (pts[3], pts[2])): k.loft([[(x, y, h + t) for x, t in ((18.2, -.3), (21.8, -.3), (21.8, .3), (18.2, .3))] for y, h in ((y0, z0), (y1, z1))], "leather")
    k.cyl((-10, -62, 45), 2.4, 10, "brass", 10, .4); k.cyl((-10, -62, 55), 1, 12, "brass", 8); [k.tube([(-10, -62, 66), (-10, -62 + s * 6, 60)], .5, "brass", 6) for s in (-1, 1)]; [k.ball((-10, -62 + s * 6.4, 59.4), 2.3, "brass", 12, 8) for s in (-1, 1)]; k.ball((-10, -62, 67), 1.5, "brass", 10, 6); k.hull_box((0, 0, 26), (52, 170, 52))
@model("cellars_valve", budget=700, sharp=38)
def valve(k):
    """hand wheel with its stem, for a pipe: z = 0 is the middle of the pipe, the wheel looks to +x"""
    k.cyl((0, 0, 0), 3, 9, "iron", 10, .5, FACE); k.cyl((8, 0, 0), 1, 6, "brass", 8, 0, FACE); wheel(k, (13, 0, 0), 7, "cellars_red", 5, .8)
@model("cellars_gauges", budget=2400, sharp=38)
def gauges(k):
    """a board of slate with five gauges, 90 x 44, its back at x = 0"""
    k.box((1.5, 0, 0), (3, 92, 46), "walnut", .8); k.box((3.1, 0, 0), (.8, 84, 38), "slate_floor")
    for y, z, r, h in ((-28, 4, 11, 60), (0, 6, 9, 140), (28, 4, 11, 20), (-11, -11, 5.5, 90), (11, -11, 5.5, 200)): gauge(k, (3.2, y, z), r, h)
# ---------------------------------------------------------------- ice
@model("cellars_swan", budget=16000, sharp=60)
def swan(k):
    """the swan of ice for the last ball, 96 high with its block. Looks to +x"""
    I = "cellars_ice"; k.cyl((0, 0, 0), 34, 10, I, 20, 2); k.cyl((0, 0, 9.6), 28, 5, I, 20, 1.6); z = 15; rows = ((-36, 2, 6, 24), (-30, 8, 8, 21), (-20, 15, 12, 17), (-6, 19, 15, 14.5), (8, 18.5, 15, 14.5), (19, 14, 13, 17), (27, 8, 9, 21), (31, 3, 4, 24)); k.loft([[(x, w * C(a), z + c + h * S(a) * (.95 if S(a) < 0 else 1) - 3) for a in range(0, 360, 24)] for x, w, h, c in rows], I)
    N = curve([(20, 0, z + 20), (30, 0, z + 27), (34, 0, z + 40), (26, 0, z + 54), (18, 0, z + 64), (19, 0, z + 74), (28, 0, z + 77), (34, 0, z + 72)], 22); k.tube(N, [9 - 5.4 * min(1, i / 15) + (.6 if i > 19 else 0) for i in range(23)], I, 14); k.ball((35, 0, z + 71), 5, I, 14, 8, (0, 35, 0), (1.3, .86, .9)); k.loft([[(39 + dx, w * y, z + 68 - dz + h * q) for y, q in ((-1, 0), (0, 1), (1, 0), (0, -1))] for dx, dz, w, h in ((-2, -1, 2.6, 2.6), (4, 3, 1.9, 1.5), (9, 7, .5, .4))], I)
    for s in (-1, 1):        # wings half lifted: thick feathers, each one a little higher than the one before
        for row, (n, long, o) in enumerate(((7, 1, 0), (6, .62, 3.2), (4, .36, 5.6))):
            for i in range(n):
                t = i / (n - 1); l = long * (34 + 14 * math.sin(t * 2.4)); e = 12 + 66 * t; x0, z0 = 2 + 12 * t, z + 13 + 9 * t; rings = []
                for u, w, h in ((0, 2.6, 1.6), (.25, 4.4, 2), (.55, 5, 1.8), (.82, 3.8, 1.3), (1, .8, .5)): c = (x0 - l * u * C(e), 13 + o * .55 + 9 * u * math.sqrt(u) + 3 * t, z0 + l * u * S(e) - 6 * u * u); rings.append([(c[0] + w * C(q) * S(e), s * (c[1] + h * S(q)), c[2] + w * C(q) * C(e)) for q in range(0, 360, 45)])
                k.loft(rings, I)
    for i in range(5): a = 180 + (i - 2) * 15; k.loft([[(-28, 3 * (i - 2) + e, z + 20 + q) for e, q in ((-3, 0), (0, 2), (3, 0), (0, -2))], [(-28 + 24 * C(a), 3 * (i - 2) + 24 * S(a) * -1, z + 33 - abs(i - 2) * 2)]], I)
@model("cellars_block", budget=500, sharp=30)
def iceblock(k):
    """a block from the ice factory 44 x 22 x 22, edges a little melted"""
    k.box((0, 0, 11), (44, 22, 22), "cellars_ice", 1.7, 2)
def heap(k, W, H, D, seed):
    """blocks of ice on a pallet, W along y, D deep to -x, not quite in order"""
    R = random.Random(seed); [k.box((-D / 2, y, 2), (D - 2, 6, 3.9), "oak", .4) for y in (-W / 2 + 8, 0, W / 2 - 8)]; [k.box((-D / 2 + x, 0, 4.9), (6, W, 1.8), "oak", .3) for x in (-D / 2 + 5, 0, D / 2 - 5)]; n = round(W / 44)
    for j in range(H):
        for i in range(n if j < H - 1 else R.randint(1, n - 1)):
            if j == H - 2 and i == n - 1 and R.random() < .5: continue
            k.box((-D / 2 + R.uniform(-1.5, 1.5), -W / 2 + (i + .5) * W / n, 5.5 + 22 * j + 11), (D - 3, W / n - .5 - R.uniform(0, 1.6), 21.9), "cellars_ice", R.uniform(1, 2), 2, turn=(0, 0, R.uniform(-1.2, 1.2)))
    k.hull_box((-D / 2, 0, (5 + 22 * (H - 1)) / 2), (D, W, 5 + 22 * (H - 1)))
@model("cellars_heap_a", budget=2600, sharp=30)
def heap_a(k): heap(k, 222, 6, 44, 3)
@model("cellars_heap_b", budget=2600, sharp=30)
def heap_b(k): heap(k, 176, 5, 44, 8)
@model("cellars_tongs", budget=500, sharp=40)
def tongs(k):
    """ice tongs on a nail, x = 0 the wall, z = 0 the nail"""
    k.cyl((-.5, 0, 0), .5, 4, "iron", 8, 0, FACE); k.ring((2, 0, -2.6), 2.4, .4, "iron", 14, 6, FACE)
    for s in (-1, 1): k.tube([(2 + .3 * s, s * p, q) for p, q in ((-1.4, -4.6), (-3.4, -9), (0, -14), (7, -19), (9.5, -26), (7, -32), (3.4, -34))], [.6, .6, .7, .6, .6, .5, .15], "iron", 6)
@model("cellars_hook", budget=500, sharp=40)
def hook(k):
    """hook on a trolley, hangs from a rail of 3 x 4: z = 0 the under side of the rail"""
    for s in (-1, 1): k.box((s * 2.4, 0, .6), (.8, 4, 7), "iron", .2); k.cyl((s * 2 - .4, 0, 2.6), 1.6, .8, "steel", 12, 0, FACE)
    k.box((0, 0, -2.2), (5, 3, 1.4), "iron", .3); k.tube([(0, 0, -2.4), (0, 0, -14)], .5, "steel", 6); k.tube([(0, 0, -14)] + [(0, 3.4 * C(a) - 3.4 + 3.4, -19 + 4.4 * S(a)) for a in range(90, -161, -25)], [.55] * 10 + [.5, .12], "steel", 7)
@model("cellars_sledge", budget=2200, sharp=36)
def sledge(k):
    """sledge with two blocks of ice, 74 long (x), 34 wide, 42 high"""
    for s in (-1, 1):
        k.loft([[(x, s * 14 + w, h + q) for w, q in ((-1.4, 0), (1.4, 0), (1.4, 3), (-1.4, 3))] for x, h in ((-36, 0), (20, 0), (30, 2.5), (36, 8), (38, 14))], "oak"); [k.box((x, s * 14, 7), (3, 2.6, 9), "oak", .3) for x in (-28, -4, 18)]; k.box((-2, s * 14, 12), (66, 3.4, 2.6), "oak", .4)
    for i in range(7): k.box((-32 + 10 * i, 0, 14), (7.4, 34, 1.6), "oak", .3)
    k.cyl((37.6, -16.5, 13), 1.2, 33, "oak", 10, .3, (-90, 0, 0)); k.box((-13, 0, 24.7), (32, 24, 20), "cellars_ice", 1.6, 2, turn=(0, 0, 3)); k.box((18, 1, 24.7), (22, 23, 20), "cellars_ice", 1.6, 2, turn=(0, 0, -5)); k.hull_box((0, 0, 18), (74, 34, 36))
# ---------------------------------------------------------------- the cave
@model("cellars_net", budget=6500, sharp=70)
def net(k):
    """fishing net with corks on three hooks, 130 wide, x = 0 the wall"""
    W, n, m = 130, 20, 8; top = lambda u: -9 * (1 - abs(2 * ((u * 2) % 1) - 1)) ** .8 if 0 < u < 1 else 0
    P = lambda u, v: (1.6 + 2.6 * math.sin(u * 19 + v * 3) * v + 2.4 * v, (u - .5) * W * (1 - .16 * v), top(u) - v * (46 + 10 * math.sin(u * 7)) )
    for i in range(n + 1): k.tube([P(i / n, j / 6) for j in range(7)], .22, "cellars_hemp", 3)
    for j in range(1, m + 1): k.tube([P(i / 24, j / m) for i in range(25)], .22, "cellars_hemp", 3)
    k.tube([P(i / 24, 0) for i in range(25)], .6, "cellars_hemp", 6); [k.ball(P(i / 12, 1), 2, "coral" if i % 3 == 0 else "oak", 8, 6) for i in range(13)]
    for y in (-W / 2, 0, W / 2): k.tube([(-.6, y, 1), (3, y, 1), (4, y, 3)], .6, "iron", 6)
@model("cellars_oars", budget=900, sharp=36)
def oars(k):
    """two oars on pegs, 120 long (y), x = 0 the wall"""
    for z, s in ((0, 1), (-11, -1)):
        k.tube([(4, s * -60, z), (4, s * 30, z)], [1.3, 1.5], "oak", 10); k.loft([[(4 + a * t, s * y, z + b * w) for a, b in ((-1, 0), (0, 1), (1, 0), (0, -1))] for y, w, t in ((28, 1.5, 1.4), (36, 3.6, 1), (54, 4, .7), (62, 2.6, .5))], "oak"); k.cyl((4, s * -60, z), 1.8, 2, "iron_coral", 10, .3, (90 * s, 0, 0))
        for y in (-38, 18): k.tube([(-.6, y, z - 1.9), (6.4, y, z - 1.9), (7.2, y, z + .8)], .6, "iron", 6)
@model("cellars_bollard", budget=900, sharp=40)
def bollard(k):
    """a post of the jetty, r 7, 15 over the boards and 70 below, with rope"""
    k.lathe([(7, -72), (7, 11), (7.6, 12), (7.6, 14), (6, 15.4)], "cellars_post", 14); k.tube([(7.9 * C(a), 7.9 * S(a), 4 + 4.6 * a / 1080) for a in range(0, 1081, 45)], .95, "cellars_hemp", 6)
@model("cellars_rope", budget=900, sharp=60)
def rope(k):
    """a coil of rope on the floor, r 12, 5 high"""
    k.tube([((11.5 - a / 300) * C(a), (11.5 - a / 300) * S(a), 1 + 3.4 * a / 1440) for a in range(0, 1441, 30)], .95, "cellars_hemp", 6)
@model("cellars_anchor", budget=900, sharp=36)
def anchor(k):
    """an old anchor, leans with its back on the wall at x = 0, 62 high"""
    n = len(k.parts); k.tube([(0, 0, 4), (0, 0, 52)], [2.4, 1.8], "iron", 10); k.ring((0, 0, 56), 4, .9, "iron", 16, 6, FACE); k.tube([(0, -15, 46), (0, 15, 46)], 1.3, "iron", 8); [k.ball((0, s * 15, 46), 2.2, "iron", 10, 6) for s in (-1, 1)]; k.tube([(0, 22 * C(a), 25 + 22 * S(a)) for a in range(200, 341, 14)], [.8] + [2] * 9 + [.8], "iron", 8)
    for s in (-1, 1): k.loft([[(x, s * (20.5 + d) , 17.5 + q + e) for x, e in ((-3.6 * w, 0), (0, 1.6 * w), (3.6 * w, 0), (0, -1.6 * w))] for d, q, w in ((-3, -5, .8), (-.5, .5, 1.2), (.8, 7, .1))], "iron")
    [p.turn(0, -12, 0).move(13.5, 0, 0) for p in k.parts[n:]]
