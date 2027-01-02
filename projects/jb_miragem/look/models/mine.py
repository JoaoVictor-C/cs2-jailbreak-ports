"""Own models of the old gem mine: crystals, carts, lamps, the wheel and the winch of the lift, the last train, the rose window"""
import math, random
from kit import *
SHADE = dict(sea=("mine_gem_sea", "mine_gem_sea_deep", "mine_gem_sea_pale"), violet=("mine_gem_violet", "mine_gem_violet_deep", "mine_gem_violet_pale"), amber=("mine_gem_amber", "mine_gem_amber_deep", "mine_gem_amber_pale"))
def crystal(k, at, lean, way, r, h, color, n=6, tip=.24):
    """one stone: n facets, every facet its own shade, so that it looks cut. lean in degrees to the direction way"""
    R = k.R; a0 = R.uniform(0, 60); A = [math.radians(a0 + 360 * i / n + R.uniform(-9, 9)) for i in range(n)]; q = [R.uniform(.82, 1.1) for _ in A]; t = h * (1 - tip * R.uniform(.8, 1.25)); off = (r * R.uniform(-.3, .3), r * R.uniform(-.3, .3)); S = SHADE[color]
    for i in range(n):
        j = (i + 1) % n; P = lambda f, z: [(0, 0, z), *[(r * f * q[e] * math.cos(A[e]), r * f * q[e] * math.sin(A[e]), z + (0 if z <= 0 else r * .5 * math.sin(2.1 * e + a0))) for e in (i, j)]]
        p = k.loft([P(.78, 0), P(1, t), [(*off, h)]], S[(0, 1, 2, 0, 1, 0)[(i + int(a0)) % 6]]); p.turn(y=lean).turn(z=way).move(*at)
def heap(k, r, h, mat="mine_rock_sea", n=9, squash=1.):
    """the lump of rock a cluster grows from, its foot goes 12 into the floor"""
    R = k.R; J = [R.uniform(.78, 1.12) for _ in range(n)]; ring = lambda f, z: [(r * f * J[i] * math.cos(2 * math.pi * i / n + z * .004), r * f * J[i] * squash * math.sin(2 * math.pi * i / n + z * .004), z + R.uniform(-.06, .06) * h) for i in range(n)]
    k.loft([ring(1, -12), ring(.98, h * .25), ring(.74, h * .7), ring(.34, h)], mat)
def cluster(k, color, big, sides, r0, h0, other=None):
    """big = (r, h) of the middle, then a ring of smaller ones that lean out"""
    R = k.R; heap(k, r0, h0); crystal(k, (0, 0, h0 * .3), R.uniform(2, 6), R.uniform(0, 360), *big, color)
    for i in range(sides):
        a = 360 * i / sides + R.uniform(-16, 16); s = R.uniform(.34, .74); d = r0 * R.uniform(.3, .6); crystal(k, (d * math.cos(math.radians(a)), d * math.sin(math.radians(a)), h0 * .1), R.uniform(14, 44), a, big[0] * (.3 + .45 * s), big[1] * s, other if other and i % 3 == 2 else color)
for c, o in (("sea", "violet"), ("violet", "sea"), ("amber", "violet")):
    def add(c=c, o=o):
        @model(f"mine_gem_{c}", sharp=8, budget=1200)
        def one(k): cluster(k, c, (46, 400), 9, 120, 46, o); k.hull_cyl((0, 0, 0), 96, 200)
        @model(f"mine_gems_{c}", sharp=8, budget=1200)
        def two(k): cluster(k, c, (19, 105), 11, 52, 20)
        @model(f"mine_fan_{c}", sharp=8, budget=1600)
        def fan(k):
            """a wall of crystals that open like a fan: 1000 wide along x, only 150 deep"""
            R = k.R; heap(k, 190, 60, squash=.42, n=12); heap(k, 120, 110, squash=.5)
            for a, r, h, x, y in ((4, 60, 640, 10, 0), (-20, 46, 540, -50, 26), (26, 50, 560, 66, 20), (-42, 38, 470, -96, -6), (48, 36, 430, 110, -10), (-63, 26, 350, -130, 22), (68, 28, 330, 140, 18), (14, 26, 330, 40, -40), (-12, 24, 290, -30, -44), (38, 20, 240, 84, -42), (-34, 21, 260, -80, -42), (-80, 15, 210, -150, -14), (82, 16, 200, 160, -8)):
                crystal(k, (x, y, 20), a, 0, r, h, o if a in (26, -63, -12, 82) else c)
            k.hull([(x, y, z) for x in (-170, 170) for y in (-62, 62) for z in (0, 160)])
    add()
@model("mine_cart", sharp=35, budget=2600)
def cart(k):
    """ore cart full of stones, runs along x, gauge 28"""
    rim = lambda x, y, z: [(-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)]; k.loft([rim(20, 12, 13), rim(26, 19, 42), rim(23.6, 16.6, 42), rim(18, 10, 15)], "mine_iron_sea")
    for z, x, y in ((42, 26.6, 19.6), (27, 23.9, 16.4)):
        for s in (-1, 1): k.box((0, s * y, z), (2 * x + 1.8, 1.8, 3), "iron", .3); k.box((s * x, 0, z), (1.8, 2 * y - 1, 3), "iron", .3)
    for s in (-1, 1): k.box((0, s * 10.5, 10.6), (56, 3.4, 5), "planks_dark", .4); k.cyl((s * 29.4, 0, 11), 4.2, 2.4, "iron", 14, .5, (0, 90 * s, 0)); k.box((s * 27.7, 0, 11), (3, 25, 5), "iron", .4)
    for x in (-14, 14):
        k.cyl((x, -17, 7), 1.3, 34, "iron", 8, turn=(-90, 0, 0))
        for s in (-1, 1): k.lathe([(7.6, 0), (7.6, .8), (6.4, 1), (6.4, 3), (.01, 3)], "iron", 16, (x, s * 12.4, 6.9), (-90 * s, 0, 0))
    R = k.R; k.loft([rim(24, 17, 37), rim(21, 14.5, 41.5), rim(8, 6, 44)], "mine_rock_red")
    for i in range(11): crystal(k, (R.uniform(-15, 15), R.uniform(-8, 8), 39), R.uniform(15, 70), R.uniform(0, 360), R.uniform(2.4, 4.4), R.uniform(8, 15), ("sea", "violet", "amber", "sea")[i % 4], 5)
    k.hull_box((0, 0, 22), (58, 38, 44))
@model("mine_lamp", sharp=35, budget=900)
def lamp(k):
    """enamel shade on a rod, origin at the plate under the beam, 64 long"""
    k.cyl((0, 0, -2), 4.5, 2, "iron", 16, .4); k.cyl((0, 0, -50), .7, 49, "iron", 8); k.lathe([(1.8, -44), (2.4, -48), (3.6, -50), (4, -52), (16, -59), (16.8, -60.5), (16.2, -60.6), (3.6, -53.2), (.01, -53)], "mine_iron_sea", 24); k.ball((0, 0, -58), 3.4, "lit", 14, 8); k.cyl((0, 0, -56), 1.6, 3.6, "brass_old", 10)
    for i in range(6): a = math.radians(60 * i); k.tube([(4.6 * math.cos(a), 4.6 * math.sin(a), -54), (5.2 * math.cos(a), 5.2 * math.sin(a), -58.5), (0, 0, -63.6)], .22, "brass_old", 5)
@model("mine_lantern", sharp=35, budget=1100)
def lantern(k):
    """lantern on a bracket, the back at x = 0, the light 15 in front of it, its middle at z = 0"""
    k.box((.6, 0, 9), (1.2, 5, 15), "iron", .3); k.tube(curve([(.6, 0, 13), (8, 0, 17.4), (15, 0, 15.4), (15, 0, 10.5)], 10), .62, "iron", 8); k.tube([(.8, 0, 4), (6, 0, 15.4)], .45, "iron", 6); x = 15
    k.lathe([(.5, 10.8), (1.2, 10), (2, 8.6), (5, 6.4), (5.2, 5.6), (4, 5.4)], "brass_old", 16, (x, 0, 0)); k.lathe([(3.1, 5.5), (3.7, 2), (3.7, -2), (3.1, -5.2)], "lit", 16, (x, 0, 0)); k.lathe([(3.6, -5), (4.8, -5.2), (4.8, -6.6), (3.4, -7.6), (.01, -7.8)], "brass_old", 16, (x, 0, 0))
    for i in range(4): a = math.radians(45 + 90 * i); k.tube([(x + 4.5 * math.cos(a), 4.5 * math.sin(a), 5.8), (x + 4.5 * math.cos(a), 4.5 * math.sin(a), -5.6)], .3, "brass_old", 5)
@model("mine_wheel", sharp=35, budget=3000)
def wheel(k):
    """the wheel over the lift, 190 across, stands in the plane x-z, its axle along y at the origin"""
    k.ring((0, 0, 0), 92, 3.4, "iron", 48, 6, (90, 0, 0)); [k.ring((0, s * 4, 0), 95.5, 1.6, "iron", 48, 5, (90, 0, 0)) for s in (-1, 1)]; k.cyl((0, 9, 0), 11, 18, "iron", 20, 1.5, (90, 0, 0)); k.cyl((0, 26, 0), 4.5, 52, "steel", 14, .6, (90, 0, 0))
    for i in range(10): a = math.radians(36 * i); k.tube([(8 * math.cos(a), 5 * (-1) ** i, 8 * math.sin(a)), (91 * math.cos(a), 0, 91 * math.sin(a))], 1.7, "mine_iron_red", 6)
@model("mine_winch", sharp=35, budget=6000)
def winch(k):
    """steam winch: drum along y, boiler behind it. +x = where the rope goes"""
    for s in (-1, 1):
        k.box((0, s * 46, 4), (150, 9, 8), "planks_dark", .6); k.loft([[(-16, s * 46 - 4, 8), (16, s * 46 - 4, 8), (16, s * 46 + 4, 8), (-16, s * 46 + 4, 8)], [(-7, s * 46 - 4, 40), (7, s * 46 - 4, 40), (7, s * 46 + 4, 40), (-7, s * 46 + 4, 40)]], "mine_iron_sea"); k.cyl((0, s * 46 - 5.5, 38), 8.5, 11, "mine_iron_sea", 18, 1, (-90, 0, 0)); k.lathe([(34, 0), (34, 3), (10, 3.4)], "iron", 32, (0, s * 36, 38), (90 * s, 0, 0))
    k.cyl((0, -54, 38), 4, 108, "steel", 14, .5, (-90, 0, 0)); k.cyl((0, -35, 38), 18, 70, "planks_dark", 24, turn=(-90, 0, 0)); [k.ring((0, -30 + 4 * i, 38), 19.2, 2, "mine_rope", 28, 6, (90, 0, 0)) for i in range(13)]
    for x in (-60, 62): k.box((x, 0, 4), (10, 100, 7), "planks_dark", .6)
    k.ring((0, 58.5, 38), 27, 2.8, "mine_iron_red", 36, 8, (90, 0, 0)); [k.tube([(4 * math.cos(a), 58.5, 38 + 4 * math.sin(a)), (26.5 * math.cos(a), 58.5, 38 + 26.5 * math.sin(a))], 1.3, "mine_iron_red", 6) for a in [math.radians(60 * i) for i in range(6)]]; k.cyl((0, 54, 38), 6, 9, "iron", 16, .8, (-90, 0, 0))
    k.cyl((-44, 0, 6), 24, 92, "iron", 28, 3); k.lathe([(24.6, 0), (24.6, 3)], "brass_old", 28, (-44, 0, 26)); k.lathe([(24.6, 0), (24.6, 3)], "brass_old", 28, (-44, 0, 80)); k.lathe([(23, 97), (15, 108), (9, 112), (8, 150), (11, 153), (11, 156), (7, 156.5)], "iron", 24, (-44, 0, 0)); k.box((-20.6, 0, 34), (3, 20, 17), "mine_iron_red", 1); k.box((-19, 0, 34), (1.4, 14, 11), "lit_coral", .3); k.cyl((-22, 14, 68), 5, 3.4, "brass", 18, .4, (0, 90, 0)); k.cyl((-18.7, 14, 68), 4, .3, "porcelain", 18, 0, (0, 90, 0))
    k.tube(curve([(-44, 20, 86), (-20, 30, 92), (20, 46, 76), (26, 46, 52)], 16), 2, "copper", 8); k.cyl((8, 46, 50), 7, 36, "mine_iron_sea", 18, 1, (0, 90, 0)); k.box((30, 46, 29), (12, 7, 42), "mine_iron_sea", .8)
    for i, y in enumerate((-20, -10, 0)): k.tube([(58, y, 6), (54 + 3 * i, y, 44)], .9, "steel", 6); k.ball((54 + 3 * i, y, 45), 2.2, "brass", 10, 6)
    k.hull_box((-44, 0, 50), (50, 50, 100)); k.hull_box((0, 0, 32), (130, 122, 64))
@model("mine_loco", sharp=35, budget=18000)
def loco(k):
    """the train of the gems, 330 long, front = +x, gauge 52, its rails are 5 high"""
    G, B, D, W = "mine_iron_sea", "brass", "iron", "mine_iron_red"; z = 5
    def drive(x, r, n):
        for s in (-1, 1):
            k.lathe([(r + 1.6, 0), (r + 1.6, 1), (r, 1.4), (r, 6), (r - 3.4, 6), (r - 3.4, 2), (.01, 2)], D, 32, (x, s * 27, z + r), (-90 * s, 0, 0)); k.ring((x, s * 31, z + r), r - 3.2, 1.7, W, 32, 6, (90, 0, 0)); k.cyl((x, s * 28, z + r), 4.4, 6.4, W, 16, .8, (-90 * s, 0, 0))
            for i in range(n): a = math.radians(360 * i / n + 9 * x); k.tube([(x + 3.4 * math.cos(a), s * 31, z + r + 3.4 * math.sin(a)), (x + (r - 3.6) * math.cos(a), s * 31, z + r + (r - 3.6) * math.sin(a))], 1.1, W, 6)
        k.cyl((x, -28, z + r), 3.2, 56, D, 12, turn=(-90, 0, 0))
    X = (-34, 16, 66); [drive(x, 23, 12) for x in X]; drive(122, 13, 8)
    for s in (-1, 1):        # frame, rods, cylinders, steps
        k.box((12, s * 21, 34), (292, 5, 15), D, .6); a = math.radians(-35 if s > 0 else 55); c = (8 * math.cos(a), 8 * math.sin(a)); k.box((16 + c[0], s * 36.4, z + 23 + c[1]), (108, 2.2, 4.6), "steel", .7); [k.cyl((x + c[0], s * 31, z + 23 + c[1]), 3, 8, "steel", 14, .6, (-90 * s, 0, 0)) for x in X]
        k.cyl((98, s * 37, 31), 11.5, 40, G, 24, 1.4, (0, 90, 0)); [k.cyl((x, s * 37, 31), 12.2, 2.6, B, 24, .5, (0, 90, 0)) for x in (97.4, 136.2)]; k.box((118, s * 29, 33), (34, 12, 16), G, 1); k.box((90, s * 37, 31), (24, 1.8, 3), "steel", .4); k.tube([(88, s * 38.6, 31), (16 + c[0], s * 38.6, z + 23 + c[1])], 1.7, "steel", 8); k.box((16, s * 34, 59), (232, 20, 2.4), D, .5); k.box((16, s * 43.9, 57.4), (232.6, 1.6, 4.6), W, .3)
        for x in (-84, 130): [k.box((x, s * 40, h), (16, 10, 1.6), D, .3) for h in (18, 32, 46)]; [k.box((x + q, s * 36, 38), (1.4, 2.4, 42), D, .2) for q in (-7, 7)]
    k.cyl((-62, 0, 84), 30, 176, G, 40, 1.2, (0, 90, 0)); k.cyl((112, 0, 84), 31.6, 38, D, 40, 1.6, (0, 90, 0)); [k.cyl((x, 0, 84), 31, 3.4, B, 40, .6, (0, 90, 0)) for x in (-58, -4, 52, 108)]        # boiler, smoke box, rings of brass
    k.lathe([(29, 0), (29, 2), (24, 5), (8, 7.4), (.01, 7.6)], D, 32, (150, 0, 84), (0, 90, 0)); k.tube([(157, -4, 84), (157, -15, 78)], 1, "steel", 6); k.cyl((156, 0, 84), 3, 3, "steel", 12, .5, (0, 90, 0)); k.box((146, 0, 48), (7, 92, 17), W, 1); [k.cyl((149, s * 31, 48), 3.4, 11, D, 12, .5, (0, 90, 0)) for s in (-1, 1)]; [k.cyl((159.6, s * 31, 48), 8.6, 2.4, D, 20, .6, (0, 90, 0)) for s in (-1, 1)]; k.box((132, 0, 52), (34, 40, 24), D, 1)
    k.lathe([(13, 110), (10.4, 116), (9.4, 121), (11, 142), (17, 153), (19, 155), (19, 159), (15, 160)], D, 32, (126, 0, 0)); k.lathe([(19.4, 155.4), (19.8, 158), (15, 159)], B, 32, (126, 0, 1.4)); k.lathe([(15, 110), (13.6, 114), (13.4, 126), (11, 132), (5, 136), (.01, 136.6)], B, 28, (28, 0, 0)); k.lathe([(13, 110), (11.4, 114), (11.4, 122), (7, 126), (.01, 127)], G, 28, (78, 0, 0)); k.lathe([(4, 110), (3, 116), (4.6, 119), (3, 125), (.01, 126)], B, 16, (-22, 0, 0))
    k.cyl((140, 0, 117), 2, 9, D, 10); k.lathe([(5, 0), (9, 2), (9.4, 11), (8.4, 11.6)], B, 24, (136, 0, 130), (0, 90, 0)); k.cyl((146.6, 0, 130), 7.8, .8, "lit", 24, 0, (0, 90, 0))        # head lamp
    for s in (-1, 1): k.tube([(-60, s * 33, 101), (108, s * 33, 101)], 1, B, 8); [k.tube([(x, s * 28.5, 96), (x, s * 33, 101)], .8, B, 6) for x in (-50, 0, 50, 100)]
    k.box((-92, 0, 62), (72, 86, 4), D, .5)        # cab, open at the back
    for s in (-1, 1): k.box((-90, s * 42, 79), (64, 2.4, 32), G, .4); k.box((-90, s * 43.4, 79), (54, .6, 22), B, .2); k.box((-90, s * 43.7, 79), (51.6, .8, 19.6), G, .2); [k.box((x, s * 42, 114.5), (4.4, 2, 41), G, .4) for x in (-119.4, -92, -63)]; k.box((-90, s * 42, 136), (64, 2.4, 5), G, .4)
    k.box((-58.6, 0, 79), (2.4, 81, 31), G, .4); [k.box((-58.6, s * 36.2, 112), (2, 11, 36), G, .4) for s in (-1, 1)]; k.box((-58.6, 0, 132), (2.6, 80, 14), G, .4); k.loft([[(x, y, h) for y, h in ((-48, 137), (-30, 145.5), (0, 149), (30, 145.5), (48, 137), (48, 139.6), (30, 148), (0, 151.6), (-30, 148), (-48, 139.6))] for x in (-130, -48)], D)
    k.cyl((-62, 0, 92), 21, 5, D, 24, 1, (0, -90, 0)); k.box((-68.6, 0, 84), (2, 15, 11), "lit_coral", .4); [k.cyl((-67, y, h), 3.4, 2.4, B, 14, .4, (0, -90, 0)) for y, h in ((-11, 104), (0, 108), (11, 104))]
    k.loft([[(x, y, h) for x, y, h in ((148, s * 40, 10), (150, s * 40, 36), (146, s * 40, 36), (144, s * 40, 10))] for s in (-1, 1)], D); k.loft([[(150, s * 38, 9), (150, s * 38, 30), (147, s * 38, 30), (147, s * 38, 9)] if i else [(176, 0, 8), (152, 0, 30), (148, 0, 30), (148, 0, 8)] for i, s in ((1, -1), (0, 0), (1, 1))], W)
    k.box((-134, 0, 48), (7, 88, 16), W, 1); k.hull_box((8, 0, 62), (300, 88, 120)); k.hull_box((-90, 0, 130), (80, 92, 40))
@model("mine_truss", sharp=35, budget=2500)
def truss(k):
    """timber frame of the lift hall, 1400 wide along x, from the floor at 0 to the ceiling at 500. Its posts stand against the walls"""
    M, I = "planks_old", "iron"; L = 698; k.box((0, 0, 392), (2 * L, 20, 24), M, 1.2); k.box((0, 0, 478), (900, 18, 20), M, 1.2)
    for s in (-1, 1):
        k.box((s * (L - 11), 0, 191), (20, 22, 378), M, 1.4); k.box((s * (L - 12), 0, 7), (24, 26, 14), "granite", 1.2)
        for a, b, w in (((L - 20, 250), (L - 190, 381), 16), ((L - 22, 403), (440, 480), 16), ((300, 403), (190, 470), 13), ((90, 403), (190, 470), 13)):
            x0, z0 = a; x1, z1 = b; l = math.hypot(x1 - x0, z1 - z0) + 14; k.box((s * (x0 + x1) / 2, 0, (z0 + z1) / 2), (l, w - 1, w), M, 1, turn=(0, -math.degrees(math.atan2(z1 - z0, s * (x1 - x0))), 0))
        for x in (190, 440): k.box((s * x, 0, 435), (16, 16, 74), M, 1); k.box((s * x, 0, 404.6), (26, 21.6, 1.6), I, .3); [k.box((s * x, y, 392), (5, 1.4, 27), I, .3) for y in (-10.6, 10.6)]
        for x, h in ((L - 190, 381), (L - 24, 392)): [k.cyl((s * x, y * 10, h + 8), 2, 2, I, 8, turn=(-90 * y, 0, 0)) for y in (-1, 1)]
@model("mine_set", sharp=35, budget=700)
def tset(k):
    """timber frame of a tunnel: 100 wide along x, 158 high. Only 7 deep, so that nobody bumps into it"""
    M = "planks_old"; k.box((0, 0, 147), (101, 13, 12), M, 1); k.box((0, 0, 155.5), (101, 24, 5), "planks_dark", .4)
    for s in (-1, 1): k.box((s * 47, 0, 70), (7, 11, 144), M, .9); k.box((s * 37, 0, 132), (27, 8, 6), M, .7, turn=(0, s * 48, 0))
@model("mine_rib", sharp=35, budget=900)
def rib(k):
    """one rib of the big shaft: post at the wall (x = 0), beam under the ceiling to the hub. +x = to the middle, 348 high, 575 long"""
    M = "planks_old"; k.box((8, 0, 162), (14, 15, 324), M, 1.2); k.box((8, 0, 8), (18, 20, 16), "granite", 1.2); k.box((288, 0, 334), (574, 14, 24), M, 1.2); l = math.hypot(150, 112); k.box((84, 0, 268), (l, 11, 13), M, 1, turn=(0, -math.degrees(math.atan2(112, 150)), 0))
    for x in (10, 156): [k.box((x, y, 330), (5, 1.6, 34), "iron", .3) for y in (-7.5, 7.5)]
@model("mine_steel", sharp=35, budget=3500)
def steel(k):
    """riveted truss of the engine shed, 2600 long along x, 0 = its lower chord, 110 high"""
    M = "mine_iron_sea"; L = 1299; [k.box((0, s * 7, h), (2 * L, 5, 9), M) for s in (-1, 1) for h in (6, 103)]; [k.box((0, 0, h), (2 * L + 1, 22, 1.6), M) for h in (.8, 109)]; n = 20
    for i in range(n): x0, x1 = -L + 2 * L * i / n, -L + 2 * L * (i + 1) / n; l = math.hypot(x1 - x0, 94); k.box(((x0 + x1) / 2, 0, 54), (l, 6, 6), M, turn=(0, (-1 if i % 2 else 1) * math.degrees(math.atan2(94, x1 - x0)), 0))
    for i in range(n + 1): k.box((max(-L + 7, min(L - 7, -L + 2 * L * i / n)), 0, 54), (5, 8.6, 100), M); k.box((max(-L + 13, min(L - 13, -L + 2 * L * i / n)), 0, 11 if i % 2 else 99), (26, 20.6, 16), M)
