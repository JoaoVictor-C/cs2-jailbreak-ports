# Part 2 of scene.py (run inside it with exec): the north grounds, the bigger lake side and the gem mine
mat("asphalt", "pavement_01", "#6d6a68", 3, .9, gray=1.1, bump=.3); mat("clay", None, "#b5563a", rough=.9); mat("curb", None, "#f4f1ea", rough=.7); mat("crystal", None, "#1fb5a2", rough=.08, emit=.45); mat("crystal2", None, "#e07f22", rough=.08, emit=.4); mat("minerock", "cliff_side", "#8a7a86", 5, .8, gray=1.2, bump=1.5); mat("train", None, "#1f6f6a", rough=.25)
RIVER = [(4300, -1700), (3500, -900), (3050, 300), (3050, 1700), (3500, 2120), (5200, 2000), (9000, 2600)]
def seg(x, y, L): return min(math.hypot(x - a[0] - (t := max(0, min(1, ((x - a[0]) * (b[0] - a[0]) + (y - a[1]) * (b[1] - a[1])) / ((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2)))) * (b[0] - a[0]), y - a[1] - t * (b[1] - a[1])) for a, b in zip(L, L[1:]))
def spline(q, k=10):
    o = []
    for i in range(len(q)):
        a, b, c, d = (Vector((*q[(i + j) % len(q)], 0)) for j in (-1, 0, 1, 2)); o += [tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))[:2] for t in [j / k for j in range(k)]]
    return o
ROAD = spline(RACE)
def clear(x, y):
    for k, v in PLACES.items():
        if v[0] in ("under", "mine", "guest"): continue
        xs, ys = [p[0] for p in v[1]], [p[1] for p in v[1]]
        if min(xs) - 130 < x < max(xs) + 130 and min(ys) - 130 < y < max(ys) + 130: return False
    return min(math.hypot(x - a, y - b) for a, b in ROAD) > 300 and seg(x, y, RIVER) > 430
def gable(x0, y0, x1, y1, z, h, m):        # roof with its ridge along y
    c = (x0 + x1) / 2; mesh([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z), (c, y0, z + h), (c, y1, z + h)], [(0, 3, 5, 4), (1, 4, 5, 2), (0, 4, 1), (2, 5, 3)], [m, "ivory"], idx=[0, 0, 1, 1])
def race():
    n = len(ROAD); N_ = []
    for i in range(n): d = Vector((ROAD[(i + 1) % n][0] - ROAD[i - 1][0], ROAD[(i + 1) % n][1] - ROAD[i - 1][1])).normalized(); N_.append((-d.y, d.x))
    at = lambda i, s, z: (ROAD[i % n][0] + N_[i % n][0] * s, ROAD[i % n][1] + N_[i % n][1] * s, z); mesh([at(i, s, -3) for i in range(n) for s in (-180, 180)], [(2 * i, 2 * i + 1, (2 * i + 3) % (2 * n), (2 * i + 2) % (2 * n)) for i in range(n)], "asphalt")
    V, F, I = [], [], []
    for s in (-1, 1):
        for i in range(n): k = len(V); V += [at(i, s * 176, 2), at(i, s * 206, 2), at(i + 1, s * 206, 2), at(i + 1, s * 176, 2)]; F.append((k, k + 1, k + 2, k + 3)); I.append(i % 2)
    mesh(V, F, ["curb", "coral"], idx=I)
    for i in range(12): [box(-24 + 24 * j, 2150 + 30 * i, -3, 24 * j, 2180 + 30 * i, 0, "line" if (i + j) % 2 else "dark") for j in range(2)]
    [cyl(0, y, 0, 210, 12, "white") for y in (2130, 2530)]; box(-14, 2120, 190, 14, 2540, 270, "coral"); text("GRANDE PRÊMIO", -16, 2330, 230, 56, "white", -90)
    for i, c in enumerate(("coral", "seapaint", "brass", "white", "red", "train")): x, y, z = at(8 + 2 * i, (-1) ** i * 70, 0); a = math.degrees(math.atan2(N_[(8 + 2 * i) % n][1], N_[(8 + 2 * i) % n][0])) - 90; box(x - 42, y - 22, 8, x + 42, y + 22, 26, c, a); [cyl(x + 30 * u * cos(rad(a)) - 26 * v * sin(rad(a)), y + 30 * u * sin(rad(a)) + 26 * v * cos(rad(a)), 0, 20, 10, "dark", n=10) for u in (-1, 1) for v in (-1, 1)]; cyl(x, y, 26, 52, 10, "prisoner", n=10)
def station():
    flat(R(-3700, 2650, -400, 3950), -14, -2, "terrace"); ys = (2900, 3190, 3480, 3770)
    for y in ys:
        [pipe([(-3680, y + s, 3), (-760, y + s, 3)], 3.5, "steel") for s in (-34, 34)]; [box(x, y - 52, -2, x + 14, y + 52, 0, "planks") for x in range(-3660, -760, 60)]
    for y in (3045, 3625): box(-3650, y - 62, -2, -760, y + 62, 34, "deck")
    def car(x, y, c, w=420): box(x, y - 52, 30, x + w, y + 52, 150, c); box(x - 6, y - 58, 150, x + w + 6, y + 58, 162, "cream"); [box(x + 22 + 50 * i, y - 54, 82, x + 54 + 50 * i, y + 54, 126, "dark") for i in range(int((w - 30) // 50))]; box(x + 30, y - 40, 6, x + w - 30, y + 40, 30, "dark")
    for x, y, c in ((-3500, 2900, "train"), (-3050, 2900, "train"), (-1500, 2900, "coral"), (-2700, 3190, "cream"), (-1900, 3190, "train"), (-3300, 3480, "coral"), (-1400, 3480, "train"), (-2500, 3770, "train"), (-2050, 3770, "coral")): car(x, y, c)
    o = lathe([(0, 0), (48, 0), (48, 210), (0, 214)], "dark", n=24); o.matrix_world = Matrix.Translation(Vector((-2590, 2900, 86)) * S) @ Matrix.Rotation(rad(90), 4, "Y"); cyl(-2420, 2900, 130, 176, 13, "brass"); box(-2600, 2846, 30, -2490, 2954, 168, "coral"); box(-2600, 2850, 8, -2370, 2950, 40, "red")
    for a, b in ((2770, 3320), (3350, 3900)):        # two iron roofs with glass
        m = (a + b) / 2; r = (b - a) / 2; arc = lambda x: [(x, m + r * cos(rad(q)), 250 + 190 * sin(rad(q))) for q in range(0, 181, 12)]
        for i in range(13): x = -3600 + 225 * i; pipe(arc(x), 6, "iron"); [cyl(x, y, -2, 250, 6, "iron", n=8) for y in (a, b)]
        V = [p for x in (-3600, -900) for p in arc(x)]; mesh(V, [(i, i + 1, i + 17, i + 16) for i in range(15)], "glass", True); pipe([(-3600, m, 440), (-900, m, 440)], 5, "iron")
    wall((-740, 2650), (-400, 2650), 0, 430, "ivory", [(100, 240, 2, 260, True, 2)], 20, "brass"); wall((-400, 2650), (-400, 3950), 0, 430, "ivory", [(100 + 200 * i, 230 + 200 * i, 2 if i == 2 else 60, 300, True, 3) for i in range(6)], 20, "seapaint"); wall((-740, 3950), (-400, 3950), 0, 430, "ivory", t=20); wall((-740, 2650), (-740, 3950), 0, 430, "ivory", [(100 + 200 * i, 230 + 200 * i, 2, 300, True) for i in range(6)], 20, "brass")
    mesh([(-770, 2620, 430), (-370, 2620, 430), (-370, 3980, 430), (-770, 3980, 430), (-570, 2800, 560), (-570, 3800, 560)], [(0, 1, 4), (1, 2, 5, 4), (2, 3, 5), (3, 0, 4, 5)], "roof")
    x, y, r = -570, 3300, 105; box(x - r, y - r, 430, x + r, y + r, 860, "ivory"); box(x - r - 16, y - r - 16, 860, x + r + 16, y + r + 16, 880, "white"); mesh([(x - r - 24, y - r - 24, 880), (x + r + 24, y - r - 24, 880), (x + r + 24, y + r + 24, 880), (x - r - 24, y + r + 24, 880), (x, y, 1040)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], "roof")
    for s, ax in ((-1, "Y"), (1, "Y")): o = lathe([(0, 0), (76, 0), (76, 6), (68, 8), (0, 8)], "white", n=32); o.matrix_world = Matrix.Translation(Vector((x, y + s * (r + 1), 770)) * S) @ Matrix.Rotation(rad(-90 * s), 4, "X"); box(x - 3, y + s * (r + 10) - 1, 768, x + 3, y + s * (r + 10) + 1, 830, "dark"); box(x - 3, y + s * (r + 10) - 1, 767, x + 45, y + s * (r + 10) + 1, 773, "dark")
    text("ESTAÇÃO MIRAGEM", -570, 2636, 350, 46, "seapaint")
def club():
    flat(R(0, 2650, 3300, 4000), -14, -2, "court"); H = [(60 + 330 * i, 270 + 330 * i, 2, 250, True, 3) for i in range(10)]; wall((0, 2700), (3300, 2700), 0, 300, "ivory", H, 20, "seapaint"); wall((0, 3450), (3300, 3450), 0, 300, "ivory", H, 20, "seapaint"); wall((0, 2700), (0, 3450), 0, 300, "ivory", [(250, 500, 2, 230, True, 2)], 20, "brass"); wall((3300, 2700), (3300, 3450), 0, 300, "ivory", [(250, 500, 2, 230, True, 2)], 20, "brass")
    for i in range(10): gable(330 * i, 2670, 330 * (i + 1), 3480, 300, 130, "roof"); box(330 * i + 120, 3950, 0, 330 * i + 210, 3960, 150, "white"); o = lathe([(0, 0), (40, 0), (40, 3), (0, 3)], "red", n=20); o.matrix_world = Matrix.Translation(Vector((330 * i + 165, 3949, 100)) * S) @ Matrix.Rotation(rad(90), 4, "X"); box(330 * i - 4, 3480, 0, 330 * i + 4, 3900, 40, "white")
    text("CLUBE DE TIRO", 1650, 2684, 276, 50, "coral")
def carnival():
    x0, x1, y0, y1 = -2100, 1900, 4250, 5950; flat(R(x0, y0, x1, y1), -14, -2, "deck"); m, r, z = (y0 + y1) / 2, (y1 - y0) / 2, 260; n = 16; w = (x1 - x0) / n
    wall((x0, y0), (x1, y0), 0, z, "ivory", [(40 + 400 * i, 360 + 400 * i, 2, 240, True) for i in range(10)], 24, "coral"); wall((x0, y1), (x1, y1), 0, z, "ivory", t=24)
    V, F, I = [], [], []
    for i in range(n):
        for j in range(18): k = len(V); V += [(x0 + w * (i + a), m + (r + 30) * cos(pi * (j + b) / 18), z + 470 * sin(pi * (j + b) / 18)) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))]; F.append((k, k + 1, k + 2, k + 3)); I.append(i % 2)
    mesh(V, F, ["coral", "white"], idx=I)
    for x, s in ((x0, -1), (x1, 1)): flat([(r * cos(pi * i / 24), 470 * sin(pi * i / 24)) for i in range(25)] + [(-r, -z), (r, -z)], 0, 16, "ivory", [[(260 * cos(pi * i / 16), 60 + 250 * sin(pi * i / 16)) for i in range(17)] + [(-260, -z + 2), (260, -z + 2)]]).matrix_world = Matrix(((0, 0, 1, x * S), (1, 0, 0, m * S), (0, 1, 0, z * S), (0, 0, 0, 1)))
    text("CARNAVAL", -100, y0 - 22, 250, 120, "seapaint")
    for x, y, c, h in ((-1600, 4090, "coral", 130), (-500, 4110, "seapaint", 160), (900, 4090, "brass", 140)):        # floats that wait outside
        box(x - 130, y - 70, 14, x + 130, y + 70, 50, c); lathe([(0, 0)] + [(70 * sin(rad(a)), 70 - 70 * cos(rad(a))) for a in range(20, 181, 20)], "cream", (x, y, 50), 20); [pipe([(x, y, 190), (x + 60 * cos(a), y, 190 + 30 + 60 * abs(sin(a))), (x + 105 * cos(a), y, 200 + h * abs(sin(a)))], 7, ("red", "brass", "sealight")[k % 3], r1=3) for k, a in enumerate([pi * i / 8 for i in range(9)])]
def towers():
    flat(R(-2700, 900, -1200, 1700), -14, -3, "court")
    for x, c in ((-2330, "coral"), (-1570, "seapaint")):
        y = 1300; cyl(x, y, 0, 940, 165, "ivory", 150, 40); [lathe([(158, 0), (176, 0), (176, 18), (158, 18)], "white", (x, y, z), 40) for z in (230, 470, 710)]; lathe([(150, 0), (255, 60), (255, 280), (270, 285), (270, 300), (190, 360), (60, 420), (12, 430), (12, 500), (0, 510)], "dome", (x, y, 920), 48); lathe([(258, 120), (260, 160)], "white", (x, y, 920), 48)
        for i in range(34): a = 30 * i; z = 26 + 27 * i; xx, yy = x + 205 * cos(rad(a)), y + 205 * sin(rad(a)); box(xx - 46, yy - 40, z - 9, xx + 46, yy + 40, z, c if i % 2 else "white", a)
        T_(x - 205, y, 26 + 27 * 6); T_(x + 205 * cos(rad(300)), y + 205 * sin(rad(300)), 26 + 27 * 22)
def bridge():
    global T; keep = T; T = Matrix.Translation((0, -290, 0))
    for s, (a, b) in ((1, (2250, 2790)), (-1, (3310, 3850))):
        flat(R(a, 1000, b, 2450), -420, -3, "terrace"); e = b if s > 0 else a
        for i in range(9): y = 1040 + 165 * i; L = rnd.uniform(20, 130); box(min(e, e + s * L), y, -30, max(e, e + s * L), y + 140, -4, "terrace"); pipe([(e, y + 60, -16), (e + s * (L + 60), y + 60, -16 - L * .4)], 4, "steel")
        for y in (1000, 2450): [cyl(a + 60 + 120 * i, y, -3, 44, 9, "white", n=10) for i in range(5)]; box(a, y - 9, 44, b, y + 9, 54, "white")
    for i in range(5): T_(2760, 1250 + 210 * i, -3)
    T_(3030, 1700, 40); T = keep
def tennis():
    flat(R(1100, 1000, 2100, 2000), -14, -3, "clay"); q = [(1260, 1120), (1940, 1120), (1940, 1880), (1260, 1880)]; pipe([(*p, -2) for p in q], 4, "line", True); pipe([(1260, 1500, 30), (1940, 1500, 30)], 3, "line"); [pipe([(1260, y, -2), (1940, y, -2)], 3, "line") for y in (1310, 1690)]; pipe([(1600, 1310, -2), (1600, 1690, -2)], 3, "line"); box(1240, 1498, -2, 1960, 1502, 32, "glass")
def cinema():
    global T; keep = T; T = Matrix.Rotation(rad(TURN), 4, "Z"); flat(R(1500, 760, 2800, 1560), 0, 360, "ivory"); flat(R(1480, 740, 2820, 1580), 360, 384, "white"); flat(R(1560, 820, 2740, 1500), 384, 400, "roof"); box(1900, 1560, 130, 2400, 1660, 200, "coral"); text("CINEMA", 2150, 1664, 165, 60, "white", 180); [box(1930 + 170 * i, 1555, 0, 2030 + 170 * i, 1566, 125, "seapaint") for i in range(3)]; T = keep
def snakes():
    x, y = -3950, 150; flat(C(x, y, 900, 64), -14, -3, "deck"); lathe([(870, -4), (900, -4), (900, 150), (915, 150), (915, 170), (870, 170)], "ivory", (x, y, 0), 96); pr = [(880 * cos(rad(a)), 170 + 480 * sin(rad(a))) for a in range(0, 91, 6)]; lathe(pr, "glass", (x, y, 0), 64); [pipe([(x + r_ * cos(a), y + r_ * sin(a), z) for r_, z in pr], 7, "iron") for a in [2 * pi * i / 24 for i in range(24)]]; [lathe([(880 * cos(rad(a)) - 4, 166 + 480 * sin(rad(a))), (880 * cos(rad(a)) + 5, 172 + 480 * sin(rad(a)))], "iron", (x, y, 0), 64) for a in (20, 40, 60, 76)]; cyl(x, y, 645, 700, 60, "dome"); pipe([(x, y, 700), (x, y, 800)], 4, "brass")
    for k, (c, a0) in enumerate((("coral", 0), ("brass", 2), ("crystal", 4))): pipe([(x + (250 + 28 * i) * cos(a0 + i * .22) * .8, y + (250 + 28 * i) * sin(a0 + i * .22) * .8, 24) for i in range(17)], 26, c, kind="NURBS", r1=12)
    box(x + 840, y - 90, 0, x + 960, y + 90, 210, "ivory"); box(x + 950, y - 60, 0, x + 964, y + 60, 160, "dark")
def sugarloaf():
    cx, cy, r, h = -200, -5100, 760, 2330; nn, tt = 90, 46; V = []; rr = lambda s: r * math.cos(math.asin(min(1, max(0, s) ** .8))) ** .62
    for j in range(tt + 1):
        a = pi / 2 * j / tt
        for i in range(nn): b = 2 * pi * i / nn; w = Vector((cos(b), sin(b), 0)); g = 1 + .07 * noise.noise(w * 1.4 + Vector((5, 0, a))) + .025 * noise.noise(w * 9 + Vector((1, 0, a))); q = r * cos(a) ** .62 * g; V.append((cx + q * cos(b), cy + q * sin(b), -420 + h * sin(a) ** 1.25))
    mesh(V, [(t_ * nn + i, t_ * nn + (i + 1) % nn, (t_ + 1) * nn + (i + 1) % nn, (t_ + 1) * nn + i) for t_ in range(tt) for i in range(nn)], "granite", True)
    n = 190
    for i in range(n): f = .28 + .68 * i / n; a = rad(70 + 1500 * i / n); q = r * (1 - f ** 1.6) ** .31 + 26; z = -420 + h * f; box(cx + q * cos(a) - 50, cy + q * sin(a) - 42, z - 8, cx + q * cos(a) + 50, cy + q * sin(a) + 42, z, "coral" if i % 9 == 0 else "planks", math.degrees(a))
    for i in range(10): a = 2 * pi * i / 10; cyl(cx + 130 * cos(a), cy + 130 * sin(a), 1860, 2060, 9, "white")
    lathe([(160, 2050), (165, 2070), (130, 2080), (105, 2130), (40, 2180), (0, 2190)], "dome", (cx, cy, 0), 32); flat(C(cx, cy, 190), 1850, 1905, "court"); box(-330, -4560, 270, -60, -4340, 300, "white"); [cyl(x, y, -420, 520, 9, "white") for x in (-320, -70) for y in (-4360,)]
def north(): race(); station(); club(); carnival(); towers(); bridge(); tennis(); cinema(); snakes(); sugarloaf()
def crystals(x, y, z, r, k=5, m="crystal"):
    for i in range(k): a = r.uniform(0, 6.3); h = r.uniform(50, 190); w = h * .17; o = lathe([(0, 0), (w, 0), (w * 1.15, h * .75), (0, h)], m, n=6, smooth=False); o.matrix_world = Matrix.Translation((T @ Vector((x + 30 * cos(a), y + 30 * sin(a), z))) * S) @ Matrix.Rotation(a, 4, "Z") @ Matrix.Rotation(r.uniform(.1, .7), 4, "Y")
def cart(x, y, z, yaw):
    global T; keep = T; T = Matrix.Translation((x, y, z)) @ Matrix.Rotation(rad(yaw), 4, "Z"); mesh([(-46, -26, 20), (46, -26, 20), (46, 26, 20), (-46, 26, 20), (-60, -36, 66), (60, -36, 66), (60, 36, 66), (-60, 36, 66)], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (0, 3, 2, 1)], "steel"); box(-50, -30, 10, 50, 30, 20, "dark"); q = random.Random(x); [lathe([(0, 0), (14, 4), (16, 14), (8, 24), (0, 26)], ("crystal", "crystal2", "minerock")[i % 3], (q.uniform(-34, 34), q.uniform(-18, 18), 50), 6, smooth=False) for i in range(9)]; T = keep
def pillars(cut=False):
    cx, cy, z = 1250, 0, -1500; global T; keep = T; T = Matrix.Translation((cx, cy, 0)); q = random.Random(12); cave_shell(1330, z - 700, 1450, "minerock", 21, None, 1, .14)
    mesh([(-1400, -1400, z - 640), (1400, -1400, z - 640), (1400, 1400, z - 640), (-1400, 1400, z - 640)], [(0, 1, 2, 3)], "water"); spots = [(-980, 0)]
    for i in range(46):
        for _ in range(40):
            x, y = q.uniform(-1050, 1080), q.uniform(-1000, 1000)
            if math.hypot(x, y) < 1120 and all(math.hypot(x - a, y - b) > 215 for a, b in spots) and not (x < -640 and abs(y) < 420): break
        else: continue
        spots.append((x, y)); h = z + q.uniform(-60, 90); r = q.uniform(58, 92); lathe([(0, 0), (r, 0), (r + 6, -16), (r * .8, -60), (r * .62, -220), (r * .75, -420), (r * 1.2, -760)], "minerock", (x, y, h), 9, smooth=False)
        if i % 4 == 0: crystals(x + r * .5, y, h - 6, q, 3, "crystal" if i % 8 else "crystal2")
        if i % 5 == 1: T_(x, y, h)
    for i in range(20): a = q.uniform(0, 6.28); crystals(1120 * cos(a), 1120 * sin(a), z - 560 + q.uniform(0, 500), q, 6, "crystal" if i % 3 else "crystal2")
    for i in range(11): a = 2 * pi * i / 11; light("POINT", 980 * cos(a), 980 * sin(a), z + 60 + 60 * (i % 3), 1500, "#45e0cc" if i % 3 else "#ffae5a", 40)
    light("AREA", 0, 0, z + 620, 9000, "#b9fff2", 900); flat(R(-1330, -420, -900, 420), z - 22, z, "planks"); [pipe([(-1330, s, z + 3), (-930, s, z + 3)], 3.5, "steel") for s in (-34, 34)]; [box(-1320 + 52 * i, -52, z, -1304 + 52 * i, 52, z + 2, "planks") for i in range(8)]; cart(-1020, 0, z, 0)
    rail([(-904, -416), (-904, -120)], z, "planks", 42, 60); rail([(-904, 120), (-904, 416)], z, "planks", 42, 60)
    for y in (-300, 300): [cyl(-1100, y + s, z, z + 250, 11, "planks", n=8) for s in (-90, 90)]; box(-1112, y - 110, z + 240, -1088, y + 110, z + 262, "planks"); prop("Lantern_01", -1100, y, z + 190, 20, 1.6); light("POINT", -1100, y, z + 200, 260, "#ffb55e", 5)
    light("POINT", -1180, 0, z + 300, 1200, "#ffc27a", 30); CT_(-1000, 250, z); T_(-950, -70, z); T_(-945, 60, z); T = keep
def minecut():
    z = -1500; box(-1700, 300, z, -300, 320, z + 500, "minerock"); box(-1700, -700, z - 10, -300, 320, z, "planks"); [pipe([(-1700, y, z + 3), (-300, y, z + 3)], 3, "steel") for y in (20, 80)]; cart(-1450, 50, z, 0); cart(-620, 50, z, 0); light("AREA", -1000, -60, z + 470, 9000, "#ffcf98", 900); [T_(x, 150, z) for x in (-900, -820, -560)]; CT_(-1150, 120, z)
    for x in range(-1600, -300, 260): [cyl(x, y, z, z + 420, 12, "planks", n=8) for y in (-60, 260)]; box(x - 14, -90, z + 410, x + 14, 290, z + 436, "planks")
    box(-1330, 20, -1000, -1170, 40, -480, "minerock"); box(-1310, -80, -900, -1190, 20, -740, "brass"); [pipe([(x, -40, -480), (x, -40, -740)], 3, "dark") for x in (-1290, -1210)]
    wall((-2720, 330), (-1880, 330), -2500, -1100, "minerock", t=16); light("AREA", -2300, -70, -1120, 9000, "#ffe0b0", 600)
    for i, zz in enumerate((-1560, -1720, -1880, -2040)): a = (-2720, -2450, -2300, -2720)[i]; b = (-2350, -1880, -1880, -2400)[i]; box(a, 0, zz - 14, b, 200, zz, ("coral", "brass", "seapaint", "coral")[i])
    T_(-2100, 60, -1520); T_(-2560, 60, -1830); T_(-2180, 60, -1990)
