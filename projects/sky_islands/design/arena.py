"""The arena of the angels, north of the plaza (2026-12-29): Stadium in a sunken bowl, Slither on a hill in the west, Longjump over the open sky in the east. World numbers of District 1.
python projects/sky_islands/design/arena.py      -> arena.png. Stops when something touches. Used by games/district1/arena_ground.py"""
import math, os, sys
from shapely.geometry import Polygon as P, LineString as L, Point, box
from shapely.ops import unary_union
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D); import plaza
S, FLOOR = (-4700, 3420), -160          # middle and floor of the stadium
Q, HILL_Z = (-8696, 3500), 96           # Slither
J, LOW_Z = (-868, 3330), -96           # Longjump
DECK = 192                              # the bridge of the guards, like everywhere
N_STEP, STEP_D = 10, 36                 # rows of the bowl: 16 high, so everybody can walk up and down everywhere
at = lambda o, pts: P([(o[0] + x, o[1] + y) for x, y in pts])
flat = lambda pts, w: L(pts).buffer(w / 2, cap_style=2, join_style=2)
PIT = at(S, [(-1240, -300), (-1110, -662), (1110, -662), (1240, -300), (1240, 300), (1110, 662), (-1110, 662), (-1240, 300)]).buffer(100, join_style=1, quad_segs=4)      # the field and a way around it
BOWL = PIT.buffer(N_STEP * STEP_D, join_style=1, quad_segs=4)
# in the north east the bowl broke off, long ago: here you look from the field into the sky
BROKEN = at(S, [(1290, 260), (1420, 150), (1530, 210), (1700, 60), (1900, -40), (2300, 200), (2200, 1500), (560, 1700), (640, 1290), (790, 1130), (760, 960), (930, 860), (900, 790), (1160, 770), (1290, 560)])
MAIN = P([(-4990, 1990), (-4520, 1998), (-4150, 2040), (-3700, 1985), (-3330, 2150), (-2960, 2470), (-2850, 2860), (-2800, 3150), (-2870, 3420), (-3000, 3900), (-3600, 4900), (-3900, 4760), (-4250, 4830), (-4560, 5010), (-5050, 5060), (-5450, 4900), (-5800, 4790), (-6260, 4640), (-6480, 4330), (-6540, 3900), (-6560, 3400), (-6530, 2900), (-6460, 2560), (-6180, 2300), (-5800, 2190), (-5420, 2020)]).union(BOWL.buffer(70))
MAIN = P(MAIN.exterior).simplify(6).difference(BROKEN); MAIN = max(getattr(MAIN, "geoms", [MAIN]), key=lambda q: q.area)
ROAD = P([(-5010, 1440), (-4690, 1440), (-4640, 1700), (-4600, 1975), (-4960, 2000), (-5000, 1700)])
HILL = P([(x-1216 if x < -6700 else x, y) for x,y in [(-6420, 2480), (-6470, 2900), (-6490, 3400), (-6470, 3900), (-6420, 4300), (-6700, 4420), (-7020, 4640), (-7420, 4560), (-7800, 4700), (-8240, 4430), (-8560, 4080), (-8500, 3660), (-8620, 3280), (-8420, 2840), (-8080, 2560), (-7760, 2300), (-7300, 2350), (-7000, 2260), (-6700, 2420)]]).difference(MAIN)
HILL = max(getattr(HILL, "geoms", [HILL]), key=lambda q: q.area)
LOW = P([(-2990, 2420), (-2580, 2390), (-2040, 2430), (-1560, 2440), (-1108, 2400),
         (-460, 2460), (-226, 2500), (2, 2660), (-28, 2788), (-1602, 2788),
         (-1690, 3270), (-2060, 3450), (-2510, 3340), (-2750, 3120), (-2900, 2860)]).difference(MAIN); LOW = max(getattr(LOW, "geoms", [LOW]), key=lambda q: q.area)
FAR = P([(x+1152,y) for x,y in [(-2740, 3872), (-1300, 3872), (-1210, 3990), (-1360, 4170), (-1720, 4240), (-2080, 4390), (-2480, 4330), (-2790, 4190), (-2850, 3960)]])       # behind the second bank
JUMP = {s: box(J[0] - 734, J[1] + min(s * 228, s * 542), J[0] + 734, J[1] + max(s * 228, s * 542)) for s in (-1, 1)}
FEATHER = [(-1468, 4240), (-2180, 4550), (-3000, 4560), (-3520, 4730), (-4150, 4690)]          # the bridge from the far bank to the north of the bowl: one big fallen feather
GALLERY = box(S[0] - 420, S[1] - 1010, S[0] + 420, S[1] - 700)
WEST = [(S[0] - 420, S[1] - 900), (-5560, 2380), (-6060, 2320), (-6420, 2440), (-6620, 2560)]; EAST = [(S[0] + 420, S[1] - 880), (-3800, 2420), (-3250, 2350), (-2700, 2560), (-2010, 2570), (-1440, 2580), (-1010, 2650)]
PULPIT = P([(x-1216,y) for x,y in [(-7760, 2470), (-7600, 2430), (-7340, 2450), (-7230, 2560), (-7300, 2640), (-7690, 2640)]]); WATCH = Point(J[0] - 40, J[1] - 640).buffer(150, 6)
BRIDGE = unary_union([flat(WEST, 120), flat(EAST, 120), GALLERY, WATCH])
RING = Point(Q).buffer(800)
if __name__ == "__main__":
    A = {"stadium": MAIN, "hill": HILL, "low": LOW, "far": FAR, "bank": JUMP[1]}; old = {**{n: plaza.jail(n) for n in plaza.DOCK}, "hall": plaza.OLD["hall"], "ring": P([(-1560,1760),(-1190,1700),(-960,1960),(-1120,2230),(-1500,2260),(-1690,2010)])}; bad = []; near = []
    for a, p in A.items():
        for b, q in old.items(): d = p.distance(q); near.append((round(d), a, b)); d < 90 and bad.append((a, b, round(d)))
    for b, q in old.items(): d = ROAD.distance(q); near.append((round(d), "road", b)); d < 60 and bad.append(("road", b, round(d)))
    if not HILL.buffer(-20).contains(RING): bad.append(("the ring of slither is not on the hill", round(RING.difference(HILL).area)))
    if not HILL.contains(PULPIT): bad.append(("pulpit", 0))
    if BROKEN.intersects(PIT.buffer(-70)): bad.append(("the broken part cuts into the way around the field", round(BROKEN.intersection(PIT.buffer(-70)).area)))
    for a, b in ((MAIN, HILL), (MAIN, LOW), (LOW, JUMP[-1]), (FAR, JUMP[1])):
        l = a.buffer(1).intersection(b.buffer(1)).area / 2; l < 200 and bad.append(("no common edge", round(l)))
    run = lambda *p: round(sum(math.dist(a, b) for a, b in zip(p, p[1:])) / 250, 1); gate = (-4840, 1430)
    print("problems:", bad, "| closest", sorted(near)[:5], "| seconds from the gate: stadium", run(gate, (-4700, 2300)), "slither", run(gate, (-5200, 2150), (-6450, 2650), (-7850, 3500)), "longjump", run(gate, (-4300, 2100), (-3000, 2500), (-1188, 2790)), "| ground", round((MAIN.area + HILL.area + LOW.area + FAR.area) / 1e6, 2), "million")
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    f, a = plt.subplots(figsize=(17, 12), facecolor="#0d1326"); a.set_facecolor("#0d1326"); a.set_aspect("equal"); a.axis("off")
    def d(g, c, z, **k): [a.fill(*q.exterior.xy, fc=c, zorder=z, **k) for q in getattr(g, "geoms", [g])]
    t = lambda q, s, n=12, c="#e9ecf5": a.text(*q, s, color=c, fontsize=n, ha="center", va="center", zorder=30)
    for g in (MAIN, ROAD): d(g, "#3b6fb5", 2, ec="#7fa4dc", lw=1.5)
    d(HILL, "#5f8fd4", 2); d(LOW, "#2c528a", 2); d(FAR, "#2c528a", 2); [d(q, "#dfe6f5", 3) for q in JUMP.values()]; [d(PIT.buffer(STEP_D * k).difference(BROKEN), c, 5 + (N_STEP - k) / 20) for k, c in zip(range(N_STEP, -1, -2), ("#c9d3e8", "#b5c2dd", "#a1b1d2", "#8da0c7", "#7990bc", "#657fb1"))]
    d(box(S[0] - 1100, S[1] - 640, S[0] + 1100, S[1] + 640), "#4f9a48", 7); d(RING, "#dfe6f5", 5); d(Point(Q).buffer(655), "#141a3c", 6); d(BRIDGE, "#e8bf5a", 9, alpha=.9); d(PULPIT, "#e8bf5a", 9); d(flat(FEATHER, 110), "#dfe6f5", 4); d(plaza.LAND, "#24406b", 1); d(plaza.OLD["hall"], "#8d93a8", 1); d(plaza.OLD["ring"], "#8d93a8", 1); [d(plaza.jail(n), "#7a3b46", 1) for n in plaza.DOCK]
    t(S, "STADIUM\nin a bowl, 160 deep", 15); t(Q, "SLITHER\non the hill +96", 14); t(J, "LONGJUMP\nover the sky", 13); t((S[0], S[1] - 860), "gallery of the guards", 10, "#0d1326"); t((-3300, 4250), "broken off", 11); t((-3200, 4860), "fallen feather = bridge", 10); t((-4850, 1600), "gate", 10); t((Q[0], 2540), "pulpit", 9, "#0d1326")
    a.set_xlim(-10080, 240); a.set_ylim(500, 5300); f.savefig(D + "/arena.png", dpi=62, bbox_inches="tight", facecolor="#0d1326")
