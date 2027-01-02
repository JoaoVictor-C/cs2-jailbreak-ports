"""PLAN, not built: the old inn instead of the prison block.   python inn_plan.py -> inn_plan.png
João, 2027-01-01: "this simply doesn't look like a hotel anymore, the jails are too simple and symmetric, natural structure, not artificial".
Story: the inn stood here long before the hotel, at a bent lane. The hotel was built against it, its yard got a glass roof. So nothing is straight, every room was built by somebody else. One yard, every door opens into it, one arch to the foyer."""
import math, numpy as np, shapely, building as b
from shapely.geometry import Polygon as P, Point, LineString, box
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
Y = P([(-1480, -985), (-1480, -1335), (-1640, -1350), (-1845, -1480), (-2200, -1545), (-2440, -1395), (-2492, -1135), (-2340, -985), (-1995, -925), (-1715, -990)])
# name, kind, people, outline, door (on the edge of the yard), window to the yard, color
ROOMS = [
 ("1", "TWIN", 4, [(-1480, -690), (-1700, -690), (-1715, -990), (-1480, -985)], (-1555, -987), (-1645, -989)),
 ("2", "FAMILY ROOM", 5, [(-1700, -690), (-2040, -690), (-1995, -925), (-1715, -990)], (-1770, -977), (-1900, -947)),
 ("3", "MUSICIANS", 4, [(-2040, -690), (-2370, -690), (-2340, -985), (-1995, -925)], (-2270, -973), (-2130, -948)),
 ("4", "THE OLD STABLE", 11, [(-2370, -690), (-2870, -690), (-2900, -1080), (-2820, -1180), (-2492, -1135), (-2340, -985)], (-2440, -1084), (-2385, -1029)),
 ("5", "ATTIC MAID", 3, [(-2492, -1135), (-2820, -1180), (-2745, -1440), (-2465, -1265)], (-2476, -1215), None),
 ("6", "SALESMEN", 6, [(-2465, -1265), (-2745, -1440), (-2690, -1700), (-2400, -1760), (-2322, -1470), (-2440, -1395)], (-2451, -1335), (-2378, -1434)),
 ("7", "DORMITORY", 8, [(-2322, -1470), (-2400, -1760), (-2050, -1900), (-1985, -1506), (-2200, -1545)], (-2130, -1532), (-2262, -1508)),
 ("8", "HONEYMOON", 2, [(-1985, -1506), (-2020, -1720), (-1830, -1760), (-1780, -1438), (-1845, -1480)], (-1915, -1493), None),
 ("9", "FAMILY ROOM", 5, [(-1780, -1438), (-1822, -1700), (-1600, -1640), (-1565, -1343), (-1640, -1350)], (-1712, -1396), (-1612, -1348)),
]
LODGE = P([(-1565, -1343), (-1592, -1580), (-1440, -1580), (-1440, -1331), (-1480, -1335)]); BELL = (-1560, -1040)
GALLERY = P([(-1480, -985), (-1715, -990), (-1995, -925), (-2120, -947), (-2112, -1030), (-1990, -1010), (-1705, -1078), (-1570, -1075), (-1570, -1335), (-1480, -1335)])
R = [(n, k, c, P(o), d, w) for n, k, c, o, d, w in ROOMS]; whole = shapely.unary_union([Y, LODGE, *[r[3] for r in R]])
# checks: nothing overlaps, nothing stands on a way or in the casino, every person has room
for i, r in enumerate(R):
    for q in R[i + 1:] + [("yard", "", 0, Y, 0, 0), ("lodge", "", 0, LODGE, 0, 0)]: assert r[3].intersection(q[3]).area < 400, (r[0], q[0], r[3].intersection(q[3]).area)
    assert r[3].buffer(-8).area / r[2] > 3600, (r[0], r[3].buffer(-8).area / r[2])
assert whole.buffer(16).intersection(b.ROADS.union(b.WAYS)).area < 1, "on a way"; assert whole.bounds[3] <= -690
# what a guard sees: rays from the eyes, walls stop them, doors (70 wide) and windows (110) let them through
def gap(at_, w):
    e = min((LineString([a, c]) for a, c in zip(Y.exterior.coords, Y.exterior.coords[1:])), key=lambda l: l.distance(Point(at_))); m = e.project(Point(at_)); return LineString([e.interpolate(m - w / 2), e.interpolate(m + w / 2)])
holes = [gap(r[4], 70) for r in R] + [gap(r[5], 110) for r in R if r[5]]; walls = shapely.unary_union([Y.exterior, LODGE.exterior, *[r[3].exterior for r in R]]).difference(shapely.unary_union([h.buffer(1.5) for h in holes]))
def sees(eye, area):
    x0, y0, x1, y1 = area.bounds; G = [(x, y) for x in np.arange(x0 + 10, x1, 20) for y in np.arange(y0 + 10, y1, 20) if area.contains(Point(x, y))]; return sum(not walls.intersects(LineString([eye, g])) for g in G) / len(G)
doors = lambda eye: sum(LineString([eye, Point(r[4]).buffer(8).intersection(Y).representative_point()]).within(Y.buffer(.5)) for r in R)
BEND = (-2085, -985)
print("people", sum(r[2] for r in R)); print("bell: yard %.0f %%, doors %d of %d" % (100 * sees(BELL, Y), doors(BELL), len(R))); print("end of the gallery: yard %.0f %%, doors %d" % (100 * sees(BEND, Y), doors(BEND)))
print("inside of the rooms, from the bell or the end of the gallery:", {r[0]: f"{100 * max(sees(BELL, r[3]), sees(BEND, r[3])):.0f} %" for r in R})
# drawing
COL = ["#d9c08a", "#c9a27a", "#b7a58f", "#8f7a5c", "#c8b7a0", "#a89a72", "#bfae8a", "#b9727a", "#cdb083"]
f, ax = plt.subplots(figsize=(13, 11.4), facecolor="#14171f"); ax.set_facecolor("#14171f"); ax.set_aspect("equal"); ax.axis("off"); fill = lambda p, **k: [ax.fill(*q.exterior.xy, **k) for q in b.parts(p)]
view = box(-3130, -1990, -1000, -540); fill(view, color="#39553a")
for q in b.SPACE:
    if q["z"] in (0, -32) and q["n"] in ("CASINO", "FOYER", "ENTRANCE"): fill(q["p"].intersection(view), color=b.COLORS[q["c"]], ec="#f2ead8", lw=1.5, alpha=.75)
fill(b.ROADS.union(b.WAYS).intersection(view), color="#cdbf9f")
fill(whole.buffer(14, join_style=2, mitre_limit=2), color="#5b4a3c"); fill(Y, color="#6f9a6a")
for r, c in zip(R, COL):
    fill(r[3].buffer(-8, join_style=2), color=c); q = r[3].representative_point() if r[0] in "4" else r[3].centroid; ax.text(q.x, q.y, f"{r[0]}\n{r[1]}\n{r[2]} guests", ha="center", va="center", fontsize=9.5, weight="bold", color="#221a12")
fill(LODGE.buffer(-8, join_style=2), color="#4f86c4"); ax.text(-1512, -1465, "PORTER\n(guards)", ha="center", va="center", fontsize=8.5, weight="bold", color="white")
fill(GALLERY, color="#4f86c4", alpha=.45, ec="#dcebff", lw=1.5)
for r in R:
    ax.plot(*gap(r[4], 62).xy, color="#2a1b10", lw=6, solid_capstyle="butt")
    if r[5]: ax.plot(*gap(r[5], 104).xy, color="#a9e2f2", lw=5, solid_capstyle="butt")
ax.fill(*box(-1484, -1290, -1396, -1130).exterior.xy, color="#6f9a6a"); ax.text(-1385, -1210, "ARCH\nto the foyer\nthe only way out", color="white", fontsize=9.5, weight="bold", va="center")
ax.fill(*Point(-2215, -1290).buffer(52, 4).exterior.xy, color="#9c9486"); ax.fill(*Point(-2215, -1290).buffer(36, 4).exterior.xy, color="#3f8fae"); ax.text(-2215, -1372, "old well, low", color="white", fontsize=8.5, ha="center")
for x, y in ((-1905, -1375), (-1750, -1245), (-2030, -1160)): ax.add_patch(plt.Circle((x, y), 24, color="#7a5b3e"))
ax.fill(*box(-2420, -1260, -2370, -1160).exterior.xy, color="#7c4034"); ax.text(-2360, -1212, "fireplace", color="white", fontsize=8.5, va="center")
ax.plot(*BELL, marker="*", ms=24, color="#ffe28a", mec="#7a5b1e"); ax.text(-1600, -1122, "WAKE-UP BELL\nopens all doors", color="white", fontsize=10, weight="bold", ha="center", va="top")
ax.text(-1880, -1000, "gallery of the guards, from the mezzanine", color="white", fontsize=8.5, ha="center", va="center", rotation=-9)
ax.text(-2060, -1235, "INN YARD\nglass roof", color="white", fontsize=14, weight="bold", ha="center", va="center"); ax.text(-2250, -610, "CASINO", color="white", fontsize=14, weight="bold", ha="center"); ax.text(-1200, -780, "FOYER", color="white", fontsize=14, weight="bold", ha="center")
ax.plot([-3080, -2824], [-1940, -1940], color="white", lw=3); ax.text(-2952, -1925, "256 units, 1 second of running", color="white", fontsize=9, ha="center")
ax.set_title("THE OLD INN: the guest wing, older than the hotel itself", color="#e8c87a", fontsize=19, weight="bold"); ax.set_xlim(-3130, -1000); ax.set_ylim(-1990, -540); f.tight_layout(); f.savefig(b.D + "/inn_plan.png", dpi=95, facecolor="#14171f")
