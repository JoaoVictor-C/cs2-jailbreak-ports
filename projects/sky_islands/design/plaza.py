"""The plaza of the jailbreak map, natural like District 1: twelve docks of the monster jails around a deep well (2026-12-29). Real sizes of the jails (layout.py). World numbers of District 1, whose west gate leads here.
python projects/sky_islands/design/plaza.py      -> plaza.png, plaza.json (read by games/district1/plaza.py). Stops when something touches"""
import json, math, os, random, sys
from shapely.geometry import Polygon as P, LineString as L, Point, box
from shapely.ops import unary_union
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D); from layout import J
C = (-4860, -440); HIGH = 450
# jail: angle, distance of the end of its bridge from the middle, floor of its dock. The first drawing (layout.json), turned, so that the wide gap looks to District 1, then every dock moved a little by hand: nothing on a circle
DOCK = dict(crown=(32, 1560, 0), moth=(67.5, 1650, 0), serpent=(114, 1540, 96), spider=(158, 1600, 96), wolf=(-158, 1660, 0), ram=(-115.5, 1570, 0), eye=(-65, 1650, 0), mask=(-31, 1540, 0), whale=(47.6, 2360, HIGH), hand=(138, 2380, HIGH), kraken=(-137.5, 2230, HIGH), dragon=(-46.5, 2400, HIGH))
def spot(a, r, s=0): c, d = math.cos(math.radians(a)), math.sin(math.radians(a)); return (C[0] + r * c - s * d, C[1] + r * d + s * c)
def jail(n, grow=0): a, r, _ = DOCK[n]; _, f, b, l, w = J[n]; return P([spot(a, r + f + x, y) for x, y in ((-f + 60, -l), (b, -l), (b, w), (-f + 60, w))]).buffer(grow, join_style=2)
W = lambda pts: P([(C[0] + x, C[1] + y) for x, y in pts])
# the ground: runs out to every dock, comes back between them
EDGE = [(2160, -200), (2160, 130), (1960, 330), (1640, 520), (1500, 640), (1300, 1000), (1050, 1130), (860, 1410), (560, 1640), (330, 1600), (260, 1880), (-190, 1900), (-290, 1500), (-480, 1530), (-900, 1310), (-1010, 1120), (-1330, 860), (-1590, 760), (-1640, 380), (-1480, 180), (-1530, -20), (-1560, -330), (-1680, -500), (-1590, -790), (-1330, -880), (-1080, -1040), (-900, -1330), (-520, -1520), (-300, -1450), (-150, -1610), (240, -1580), (420, -1500), (620, -1650), (890, -1500), (1040, -1200), (1130, -1000), (1330, -960), (1500, -700), (1700, -480), (1980, -330)]
LAND = W(EDGE); WELL = W([(-180, 160), (-520, 120), (-840, -80), (-930, -390), (-760, -680), (-430, -830), (-80, -760), (140, -520), (190, -180), (40, 60)])
UPPER = W([(-1640, 380), (-1480, 180), (-1100, 230), (-760, 330), (-560, 560), (-420, 900), (-290, 1240), (-290, 1500), (-480, 1530), (-900, 1310), (-1010, 1120), (-1330, 860), (-1590, 760)]).intersection(LAND)          # 96 higher
STAIRS = {n: L([spot(DOCK[n][0], r) for r in q]).buffer(100, cap_style=2) for n, q in dict(whale=(1520, 2140), hand=(1480, 2160), kraken=(1420, 2010), dragon=(1560, 2180)).items()}
ROAD = P([(-2150, -640), (-2150, -330), (C[0] + 2140, C[1] + 130), (C[0] + 2140, C[1] - 200)]); TERRACE = W([(1130, 300), (1210, 170), (1500, 150), (1760, 190), (1900, 330), (1640, 510), (1500, 630), (1330, 560)]); WALK = L([(C[0] + 1840, C[1] + 270), (-2660, -130), (-2200, -160), (-1960, -170), (-1740, -120)]).buffer(58, cap_style=2, join_style=2)
OLD = {"hall": box(-2370, -60, -1290, 1530), "ring": Point(-1320, 1980).buffer(420), "dodge": box(-1950, -2110, 1050, -1590), "town": P([(-1300, -650), (-1230, 900), (-1050, 1450), (-300, 1650), (-300, -1500), (-900, -1400)])}
if __name__ == "__main__":
    K = {n: jail(n) for n in DOCK}; A = {**K, **{"stairs " + n: s for n, s in STAIRS.items()}, **OLD}; bad = []; near = []; N = list(A)
    for i, a in enumerate(N):
        for b in N[i + 1:]:
            if b == "stairs " + a or a in OLD and b in OLD: continue
            d = A[a].distance(A[b]); near.append((round(d), a, b)); d < 28 and bad.append((a, b, round(d)))
    for n in DOCK:
        a, r, z = DOCK[n]
        if z < HIGH and not LAND.buffer(12).contains(Point(spot(a, r - 40))): bad.append(("no ground at the dock", n))
        if K[n].buffer(-30).intersects(LAND) or K[n].intersects(ROAD) or K[n].intersects(WALK): bad.append(("jail stands in the ground", n, round(K[n].intersection(LAND).area)))
    for n, s in STAIRS.items():
        if not LAND.contains(Point(spot(DOCK[n][0], dict(whale=1530, hand=1490, kraken=1430, dragon=1570)[n]))): bad.append(("stairs begin in the air", n))
    walk = LAND.difference(WELL); print("problems:", bad, "| closest", sorted(near)[:6], "| ground", round(walk.area / 1e6, 2), "million")
    for n in DOCK: q = spot(DOCK[n][0], DOCK[n][1]); print(n, "to the gate of District 1", round(math.dist(q, (-2150, -485)) / 250, 1), "s", end=" | ")
    json.dump(dict(middle=C, land=list(LAND.exterior.coords)[:-1], well=list(WELL.exterior.coords)[:-1]), open(D + "/plaza.json", "w"))
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    f, a = plt.subplots(figsize=(17, 14), facecolor="#0d1326"); a.set_facecolor("#0d1326"); a.set_aspect("equal"); a.axis("off"); d = lambda g, c, z, **k: [a.fill(*q.exterior.xy, fc=c, zorder=z, **k) for q in getattr(g, "geoms", [g])]; t = lambda q, s, n=12, c="#e9ecf5": a.text(*q, s, color=c, fontsize=n, ha="center", va="center", zorder=30)
    d(LAND, "#3b6fb5", 2, ec="#7fa4dc", lw=2); d(UPPER, "#5f8fd4", 3); d(WELL, "#05070f", 4, ec="#e8bf5a", lw=3); d(ROAD, "#3b6fb5", 2); d(TERRACE, "#e8bf5a", 6); d(WALK, "#e8bf5a", 6, alpha=.85); [d(s, "#8fb4ea", 5) for s in STAIRS.values()]; [d(g, "#8d93a8", 1) for g in OLD.values()]
    for n, g in K.items(): d(g, "#7a3b46", 5, ec="#ffb0a0", lw=1.5); t(g.centroid.coords[0], f"{n.upper()}\n{J[n][0]} people" + (f"\n+{HIGH}" if DOCK[n][2] == HIGH else ""), 11)
    t(WELL.centroid.coords[0], "THE WELL\nof the thirteenth", 15, "#e8bf5a"); t(spot(10, 1500), "", 9); t(TERRACE.centroid.coords[0], "terrace of\nthe guards", 11, "#0d1326"); t((-1830, 750), "ARMORY", 12, "#0d1326"); t((-800, 100), "DISTRICT 1", 15, "#0d1326"); t(UPPER.centroid.coords[0], "+96", 12)
    a.set_xlim(-8300, 100); a.set_ylim(-3700, 3100); f.savefig(D + "/plaza.png", dpi=70, bbox_inches="tight", facecolor="#0d1326")
