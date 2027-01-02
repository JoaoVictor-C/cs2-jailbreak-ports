"""The grounds around the hotel: front yard, park, orchard, service lane, and FREE PLOTS for new games. Loaded by building.py (shares its names).
One outer wall, bent like an old property line. Everything else follows the paths, and the paths go where people want to go."""
import random
HULL = P([(-3950, -1500), (-3250, -2650), (-1750, -3120), (900, -3380), (3050, -3180), (4350, -2850), (4950, -1550), (6150, -750), (7000, 850), (6900, 2900), (6050, 4350), (4350, 4950), (2452, 4700), (1000, 5000), (-300, 5350), (-1500, 5900), (-3000, 5700), (-4300, 4650), (-4200, 2500), (-3850, 500)])
space("GREENHOUSE", box(2760, 3330, 4260, 4330), 0, 330, "garden")        # a free hall inside the park
pane(box(2860, 3430, 4160, 4230), 330, 346); hole(3380, 3296, 3620, 3336, 0, 150); hole(4256, 3700, 4296, 3900, 0, 150)
for x in (2820, 3060, 3680, 3920): pane(box(x, 3308, x + 180, 3336), 40, 250)
for y in (3400, 3960): pane(box(4254, y, 4282, y + 240), 40, 250)
space("CONCIERGE", box(740, -3250, 1080, -2960), 0, 168, "lobby"); hole(860, -2964, 940, -2936, 0, 112); OPEN.append((box(1076, -3190, 1100, -3020), 44, 130)); pane(box(716, -3180, 744, -3030), 40, 130)
FEET = U([q["p"].buffer(16, **MITRE) for q in SPACE if -60 <= q["z"] < 200] + [m[0] for m in MASS if m[1] < 0 and m[2] > 100])
g_ = HULL.difference(FEET); g_ = g_.buffer(-45, **MITRE).buffer(45, **MITRE).intersection(g_); GROUNDS = max(parts(g_), key=lambda q: q.area); space("GROUNDS", GROUNDS, 0, 210, "lawn", sky=True)
# gaps between the house parts had no ground (who jumped from the roof fell under the map): two are small yards now, the rest is filled
REST = [q for q in parts(g_) if not q.equals(GROUNDS)]; yard = lambda x, y: next(q for q in REST if q.distance(Point(x, y)) < 1)
LIGHT = yard(500, -600); space("LIGHT COURT", LIGHT, 0, 220, "pool", sky=True); hole(690, -646, 724, -572, 0, 260); KY = yard(-1000, 2200); space("KITCHEN YARD", KY, 0, 200, "arcade", sky=True); hole(-1340, 2490, -1240, 2524, 0, 130); SOLID += [(box(x, 2040, x + 60, 2090), 0, 44, "closed") for x in (-1420, -1350)]; LAMP += [(-1364, 1800, 150, 1100, 700), (-1060, 2250, 150, 1500, 900)]
MASS += [(q, -16, 440) for q in REST if q is not LIGHT and q is not KY] + [(q, -16, 440) for q in parts(HULL.difference(FEET).difference(g_)) if q.distance(GROUNDS) > 1]
# doors of the house to the outside
GLASS[:] = [q for q in GLASS if not (q[0].bounds[1] == -1618 and q[1] == 0)]; hole(-1130, -1640, -910, -1596, 0, 136)       # the front door stands open now
hole(1696, 2680, 1740, 2920, 0, 180); hole(1900, 1856, 2160, 1900, 0, 180); hole(3196, -420, 3240, -220, 0, 136); hole(-1060, 3096, -800, 3140, 0, 180); hole(-2420, 2560, -2396, 2680, 0, 128); hole(2416, 3900, 2440, 4200, 0, 190)
curve = curve_
DRIVE = [curve([(-2350, -2800), (-1900, -2300), (-1250, -2050), (-500, -2000), (500, -2400), (1380, -2700), (1380, -3330)]), curve([(-1020, -1640), (-1020, -1900), (-900, -2050)]), curve([(-500, -2000), (400, -2050), (1500, -2350), (2500, -2450), (3500, -2500), (4200, -2000), (4300, -1300), (4250, -600), (3900, -380), (3240, -320)])]
PATHS = [curve([(4250, -600), (4700, -100), (5250, 350), (5300, 1100), (5750, 1900), (5600, 2900), (4900, 3600), (4300, 3800)]), curve([(3900, -380), (3300, 200), (2850, 900), (3300, 1500), (3700, 1700), (3650, 2500), (3450, 3000), (3500, 3290)]), curve([(1740, 2800), (2200, 2850), (2500, 2950), (3000, 3000), (3450, 3000)]), curve([(2030, 1900), (2050, 2300), (2150, 2850)]),
    curve([(3700, 1700), (4400, 1300), (5300, 1100), (5750, 900)]), curve([(-930, 3140), (-850, 3500), (-1300, 3750), (-2100, 3700), (-2900, 3650), (-3500, 3300), (-3600, 2200), (-3450, 1000), (-3500, -800), (-2900, -1900), (-2050, -2450)]), curve([(-850, 3500), (-650, 4000), (-700, 4700), (-1000, 5000)]), curve([(-2900, 3650), (-3350, 4300), (-3100, 4700)])]
ROADS = U([q.buffer(105, cap_style=2) for q in DRIVE]).union(Point(-900, -2130).buffer(330, 8)); WAYS = U([q.buffer(58, cap_style=1) for q in PATHS]).difference(ROADS); fit = GROUNDS.buffer(-2)
# ------------------------------------------------ free plots: flat, empty, straight walls of air above. (name, shape, color)
POND = shapely.affinity.rotate(Point(2960, 2130).buffer(1, 7), 20); POND = P([(2960 + 330 * math.cos(a) * (1 + .18 * math.sin(2 * a + 1)), 2150 + 440 * math.sin(a) * (1 + .12 * math.cos(3 * a))) for a in [i * math.pi / 11 for i in range(22)]])
PLOTS = [("FREE PLOT A", shapely.affinity.rotate(box(3950, 1560, 5250, 2960), 0), "plot"), ("FREE PLOT B", box(4560, -1100, 5260, -300), "plot"), ("FREE PLOT C", box(1900, -3080, 3300, -2640), "plot"), ("FREE PLOT D", box(-3000, 4560, -1250, 5460), "plot"), ("FREE PLOT E", box(-2250, 3920, -1000, 4420), "plot"), ("GREENHOUSE", box(2860, 3430, 4160, 4230), "plot")]
space("POND", POND, -32, 0, "pool", sky=True, lamp=False); SPACE[-1]["top"] = 210; next(q for q in SPACE if q["n"] == "GROUNDS")["p"] = GROUNDS.difference(POND); SOLID.append((POND.difference(POND.buffer(-34)), -32, -16, "column"))
# ------------------------------------------------ things
HILL = (6120, 560)
for i in range(6): SOLID.append((P([(HILL[0] + (560 - 78 * i) * math.cos(a) * (1 + .14 * math.sin(2 * a + .6)), HILL[1] + (600 - 84 * i) * math.sin(a) * (1 + .1 * math.cos(3 * a))) for a in [k * math.pi / 10 for k in range(20)]]).intersection(fit), 16 * i, 16 * i + 16, "hill"))
HILL_TOP = SOLID[-6][0]
SOLID += [(Point(HILL).buffer(150, 2), 200, 214, "roof"), (Point(HILL).buffer(100, 2), 214, 232, "roof")] + [(Point(HILL[0] + 118 * math.cos(a), HILL[1] + 118 * math.sin(a)).buffer(8, 2), 96, 200, "column") for a in [k * math.pi / 3 for k in range(6)]]
F = (-900, -2130); SOLID += [(Point(F).buffer(150, 5).difference(Point(F).buffer(132, 5)), 0, 26, "column"), (Point(F).buffer(131, 5), 0, 14, "water"), (Point(F).buffer(40, 3), 14, 74, "column"), (Point(F).buffer(66, 4), 74, 84, "column"), (Point(F).buffer(14, 3), 84, 130, "column")]        # fountain
def car(x, y, turn, m):
    r = lambda w, d, o=0: shapely.affinity.rotate(box(x - w / 2 + o, y - d / 2, x + w / 2 + o, y + d / 2), turn, origin=(x, y)); SOLID.extend([(r(190, 76), 8, 42, m), (r(100, 66, -8), 42, 66, "rail")])
for c in ((-1750, -1950, 24, "closed"), (-240, -1830, 4, "wood"), (160, -1900, -8, "column"), (1180, -2250, -12, "water")): car(*c)
def lookout(x, y):
    """a wooden platform for guards, 224 high, stairs to the east"""
    SOLID.append((box(x - 130, y - 110, x + 130, y + 110), 208, 224, "wood")); SOLID.extend((box(x + i * 118 - 10, y + j * 98 - 10, x + i * 118 + 10, y + j * 98 + 10), 0, 208, "wood") for i in (-1, 1) for j in (-1, 1))
    SOLID.append((box(x - 130, y - 110, x + 130, y + 110).difference(box(x - 122, y - 102, x + 140, y + 102)).union(box(x + 122, y + 10, x + 130, y + 110)), 224, 264, "rail")); stair((x + 130 + 28 * 14, y - 102), (-1, 0), (0, 1), 100, 0, deep=0)
lookout(3620, 1060); lookout(-3050, 3050 + 1020)
# ------------------------------------------------ the border: a low wall with an iron fence, stone posts, and the gate with the concierge
EDGE = HULL.exterior; out_ = FEET.buffer(.5); CUT = EDGE.buffer(22, **MITRE).difference(HULL.buffer(-.5, **MITRE)).difference(out_); OPEN.append((CUT, 30, 260)); GX = (1230, 1530); gate = box(GX[0], -3500, GX[1], -3100)
CUT0 = CUT.intersection(gate); OPEN.append((CUT0, 0, 30)); SOLID.append((CUT0, -16, 0, "drive"))
edge = HULL.buffer(8, **MITRE).exterior; n_ = int(edge.length // 330); stone = [edge.interpolate(i * edge.length / n_) for i in range(n_)]; stone = [p for p in stone if not out_.buffer(20).contains(p) and not gate.buffer(40).contains(p)]; gy = [next(p for p in [edge.intersection(LineString([(x, -3600), (x, -3000)]))]) for x in GX]
SOLID += [(box(p.x - 13, p.y - 13, p.x + 13, p.y + 13), 0, 166, "column") for p in stone] + [(box(p.x - 26, p.y - 26, p.x + 26, p.y + 26), 0, 236, "column") for p in gy] + [(Point(p.x, p.y).buffer(20, 4), 236, 272, "shine") for p in gy]
CLIPS.append((CUT.buffer(-4, **MITRE), 0, 640)); FRONT = []; posts_ = U([p.buffer(16, cap_style=3) for p in stone] + [p.buffer(28, cap_style=3) for p in gy]); line = edge.difference(out_).difference(posts_)
for l in getattr(line, "geoms", [line]):
    c_ = list(l.coords)
    for a, c in zip(c_, c_[1:]):
        if math.dist(a, c) > 12: m_ = (a[0] + c[0]) / 2, (a[1] + c[1]) / 2; (FRONT if gate.contains(Point(m_)) else FENCE).append((a, c, *((0, 216, 14) if gate.contains(Point(m_)) else (30, 156, 22))))        # from, to, low, high, distance of the bars. FRONT = the gate, the script moves it
TEXT += [("NO CHECK-OUT", 1380, -3316, 250, 84, 90), ("CONCIERGE", 1083, -3105, 146, 0, 50), ("CONCIERGE", 900, -2941, 130, 90, 40)]; SOLID += [(box(1060, -3200, 1116, -3010), 36, 44, "wood"), (box(1066, -3196, 1074, -3014), 0, 36, "wood"), (box(760, -3240, 800, -3190), 0, 80, "wood"), (box(716, -3276, 1640, -2934), 212, 226, "roof"), (box(1596, -3250, 1616, -3230), 0, 212, "column"), (box(1596, -2980, 1616, -2960), 0, 212, "column"), (box(1580, -3180, 1630, -3020), 0, 10, "column")]; LAMP.append((1340, -3100, 190, 2200, 900))
SOLID += [(box(740, -3250, 1080, -2960).buffer(16, **MITRE), 184, 212, "wall")]
def board(x, y, f, words):
    a = math.radians(f); u = (-math.sin(a), math.cos(a)); SOLID.append((LineString([(x - u[0] * 90, y - u[1] * 90), (x + u[0] * 90, y + u[1] * 90)]).buffer(4, cap_style=2), 40, 90, "wood")); SOLID.extend((Point(x + u[0] * k, y + u[1] * k).buffer(5, 2), 0, 40, "wood") for k in (-70, 70)); TEXT.append((words, x + 5.5 * math.cos(a), y + 5.5 * math.sin(a), 65, f, 62))
for w in ((3870, 2200, 180, "FREE PLOT A"), (4480, -560, 180, "FREE PLOT B"), (2560, -2590, 90, "FREE PLOT C"), (-2350, 4500, 270, "FREE PLOT D"), (-1620, 3860, 270, "FREE PLOT E"), (3700, 3200, 270, "GREENHOUSE")): board(*w)
TEXT += [("FOYER", -1020, -1605, 156, 270, 60), ("PARK", 1693, 2800, 192, 180, 60), ("PARK", 2030, 1853, 192, 270, 60), ("ORCHARD", -930, 3093, 192, 270, 60), ("PARK", 3193, -320, 156, 180, 60), ("GARDEN", 1743, 2800, 192, 0, 60), ("GARDEN", -930, 3143, 192, 90, 60), ("POOL", 2030, 1903, 192, 90, 60), ("THEATRE", 3243, -320, 156, 0, 60)]
for p in (box(-620, -1480, -120, -1400), box(-1700, -1480, -1280, -1400), quad(AN, 340, 2300, 850, 890)): SOLID.append((p.intersection(fit), 0, 34, "tree"))        # flower beds under the windows
SOLID += [(box(x, y, x + 100, y + 34), 0, 18, "wood") for x, y in ((3480, 1900), (5420, 1400), (2420, 2700), (-1180, 3560), (-3760, 2300))]
# lamps along the ways, trees where nothing else is
taken = [ROADS.buffer(30), WAYS.buffer(26), POND.buffer(60)] + [p.buffer(90) for _, p, _ in PLOTS] + [p.buffer(50) for p, a, c, m in SOLID if a < 120 and GROUNDS.intersects(p)]; busy = U(taken); posts = []
for L, side in [(q, 128) for q in DRIVE] + [(q, 84) for q in PATHS]:
    for s in range(160, int(L.length), 520):
        a, c = L.interpolate(s), L.interpolate(s + 5); l = max(a.distance(c), .1); p = Point(a.x - (c.y - a.y) / l * side, a.y + (c.x - a.x) / l * side)
        if fit.buffer(-30).contains(p) and all(p.distance(q) > 330 for q in posts) and not ROADS.union(WAYS).buffer(8).contains(p) and not any(k.buffer(20).contains(p) for _, k, _ in PLOTS): posts.append(p)
for p in posts: SOLID.append((p.buffer(5, 2), 0, 176, "rail")); SOLID.append((p.buffer(12, 2), 176, 196, "shine")); LAMP.append((p.x + 1, p.y + 22, 166, 1500, 900))
dice = random.Random(7); woods = []; free = fit.buffer(-90).difference(busy.buffer(45)).difference(FEET.buffer(110)); shapely.prepare(free)
for _ in range(2600):
    p = Point(dice.uniform(-4300, 7000), dice.uniform(-3300, 5900)); gap = 190 if p.y > 3100 and p.x < 0 else 260 if p.x > 2500 else 330
    if free.contains(p) and all(p.distance(q) > gap for q in woods) and all(p.distance(q) > 110 for q in posts) and len(woods) < 105: woods.append(p)
for p in woods: r = dice.uniform(58, 105); h = dice.uniform(110, 160); SOLID += [(p.buffer(dice.uniform(9, 15), 2), 0, h, "wood"), (p.buffer(r, 3), h, h + r * .9, "tree"), (p.buffer(r * .62, 3), h + r * .9, h + r * 1.5, "tree")]
RUNNER += [(ROADS.intersection(fit), 0, "drive"), (WAYS.intersection(fit), 0, "path")]; FIELD += [(p, 0, c) for _, p, c in PLOTS]
