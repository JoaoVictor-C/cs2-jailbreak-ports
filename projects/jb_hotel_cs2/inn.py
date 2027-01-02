"""THE OLD INN, where the prisoners wake up (João, 2027-01-01, about the prison block before it: "doesn't look like a hotel anymore, the jails are too simple and symmetric"). The inn stood here at a bent lane long before the hotel, the hotel was built against it and its yard got a glass roof. So no two rooms are alike.
What guards need from it: every door opens into ONE yard, one arch to the foyer, a gallery with the ONE bell that opens all doors. inn_plan.py draws it and measures what a guard sees. Loaded by hidden.py."""
import shapely.affinity as affinity
YARD_ = P([(-1480, -985), (-1480, -1335), (-1640, -1350), (-1845, -1480), (-2200, -1545), (-2440, -1395), (-2492, -1135), (-2340, -985), (-1995, -925), (-1715, -990)])
# number, name, people, outline, door, window to the yard (x, y, wide), ceiling
ROOMS = [
 (1, "TWIN ROOM", 4, [(-1480, -690), (-1700, -690), (-1715, -990), (-1480, -985)], (-1548, -987), (-1645, -989, 84), 208),
 (2, "FAMILY ROOM", 5, [(-1700, -690), (-2040, -690), (-1995, -925), (-1715, -990)], (-1770, -977), (-1900, -947, 104), 208),
 (3, "MUSICIANS", 4, [(-2040, -690), (-2370, -690), (-2340, -985), (-1995, -925)], (-2270, -973), (-2130, -948, 104), 208),
 (4, "THE OLD STABLE", 11, [(-2370, -690), (-2870, -690), (-2900, -1080), (-2820, -1180), (-2492, -1135), (-2340, -985)], (-2452, -1096), (-2378, -1023, 84), 300),
 (5, "ATTIC MAID", 3, [(-2492, -1135), (-2820, -1180), (-2745, -1440), (-2465, -1265)], (-2478, -1204), None, 168),
 (6, "SALESMEN", 6, [(-2465, -1265), (-2745, -1440), (-2690, -1700), (-2400, -1760), (-2322, -1470), (-2440, -1395)], (-2451, -1335), (-2381, -1432, 96), 232),
 (7, "DORMITORY", 8, [(-2322, -1470), (-2400, -1760), (-2050, -1900), (-1985, -1506), (-2200, -1545)], (-2120, -1530), (-2261, -1507, 96), 250),
 (8, "HONEYMOON", 2, [(-1985, -1506), (-2020, -1720), (-1830, -1760), (-1780, -1438), (-1845, -1480)], (-1915, -1493), None, 208),
 (9, "FAMILY ROOM", 5, [(-1780, -1438), (-1822, -1700), (-1600, -1640), (-1565, -1343), (-1640, -1350)], (-1715, -1398), (-1601, -1346, 48), 208)]
GALLERY_ = P([(-1480, -985), (-1715, -990), (-1995, -925), (-2120, -947), (-2112, -1030), (-1990, -1010), (-1705, -1078), (-1570, -1075), (-1570, -1335), (-1480, -1335)])
IN_ = YARD_.buffer(-8, **MITRE); BELL = (-1504, -1040)        # BELL = where a guard stands to ring it
space("INN YARD", IN_, 0, 432, "garden"); INN = U([YARD_] + [P(r[3]) for r in ROOMS]); MASS += [(INN.buffer(8, **MITRE), -16, 0), (box(-2886, -700, -1466, -640), -16, 224), (box(-1480, -1346, -1400, -640), -16, 448)]
hole(-1492, -1290, -1396, -1130, 0, 150); hole(-1492, -1290, -1396, -1190, 224, 344); pane(IN_.buffer(-60, **MITRE), 432, 448)
g_ = GALLERY_.intersection(IN_); SOLID += [(g_, 208, 224, "floor"), (g_.intersection(IN_.difference(GALLERY_).buffer(8, **MITRE)), 224, 264, "rail")]
space("PORTER", P([(-1565, -1343), (-1592, -1580), (-1440, -1580), (-1440, -1331), (-1480, -1335)]).buffer(-8, **MITRE), 0, 208, "staff"); SOLID.append((box(-1540, -1540, -1460, -1510), 0, 38, "wood"))
def side_(x, y):
    """the piece of the yard wall at a door or window: middle, unit vector along it, unit vector into the yard"""
    c = list(YARD_.exterior.coords); a, e = min(zip(c, c[1:]), key=lambda s: LineString(s).distance(Point(x, y))); l = math.dist(a, e); u = ((e[0] - a[0]) / l, (e[1] - a[1]) / l); s = (x - a[0]) * u[0] + (y - a[1]) * u[1]; m = (a[0] + u[0] * s, a[1] + u[1] * s); n = (-u[1], u[0]); n = n if YARD_.contains(Point(m[0] + n[0] * 3, m[1] + n[1] * 3)) else (-n[0], -n[1]); return m, u, n
def quad_(m, u, n, s0, s1, d0, d1): return P([(m[0] + u[0] * s + n[0] * d, m[1] + u[1] * s + n[1] * d) for s, d in ((s0, d0), (s1, d0), (s1, d1), (s0, d1))])
m, u, n = side_(-1522, -1339); OPEN.append((quad_(m, u, n, -28, 28, -14, 14), 0, 112)); TEXT.append(("PORTER", m[0] + n[0] * 9, m[1] + n[1] * 9, 128, math.degrees(math.atan2(n[1], n[0])), 30))
CELL[:] = []; SPAWN_T[:] = []; BEDS = []        # the beds upstairs are only furniture now
for no_, name_, men_, out_, door_, win_, top_ in ROOMS:
    r = P(out_).buffer(-8, **MITRE); space(f"INN {no_} {name_}", r, 0, top_, "room" if no_ != 4 else "arcade"); m, u, n = side_(*door_); OPEN.append((quad_(m, u, n, -36, 36, -14, 14), 0, 112)); f = math.degrees(math.atan2(n[1], n[0]))
    h = 1 if win_ is None or (win_[0] - m[0]) * u[0] + (win_[1] - m[1]) * u[1] < 0 else -1        # the hinge: on the side away from the window
    hinge = (m[0] + u[0] * h * 36 + n[0] * 5, m[1] + u[1] * h * 36 + n[1] * 5); v = (-u[0] * h, -u[1] * h); CELL.append(dict(n=f"room_{no_}", room=no_, p=quad_(m, u, n, -35, 35, 3, 7), z0=1, z1=110, at=[round(hinge[0], 1), round(hinge[1], 1), 56], mid=[round(m[0], 1), round(m[1], 1), 56], turn=100 if v[0] * n[1] - v[1] * n[0] > 0 else -100, out=[round(n[0], 3), round(n[1], 3)]))
    TEXT.append((f"{no_}  {name_}", m[0] + n[0] * 9, m[1] + n[1] * 9, 126, f, 26))
    if win_: wm, wu, wn = side_(*win_[:2]); pane(quad_(wm, wu, wn, -win_[2] / 2, win_[2] / 2, -14, 14), 40, 120)
    # furniture along the walls that are not at the yard: as many beds as the walls allow, each one where it fits first, seen from the far end
    walls_ = sorted((e for e in zip(out_, out_[1:] + out_[:1]) if YARD_.distance(LineString(e).centroid) > 25), key=lambda e: -LineString(e).centroid.distance(Point(m))); things = []; keep_ = Point(m).buffer(100)
    def put_(w, d, hi, mat, gap=24):
        for a, e in walls_:
            l = math.dist(a, e); u_ = ((e[0] - a[0]) / l, (e[1] - a[1]) / l); n_ = (-u_[1], u_[0]); c_ = ((a[0] + e[0]) / 2, (a[1] + e[1]) / 2); n_ = n_ if r.contains(Point(c_[0] + n_[0] * 12, c_[1] + n_[1] * 12)) else (-n_[0], -n_[1])
            for s in np.arange(w / 2 + 10, l - w / 2 - 10, 6):
                q = quad_((a[0] + u_[0] * s, a[1] + u_[1] * s), u_, n_, -w / 2, w / 2, 9, 9 + d)
                if r.contains(q) and not keep_.intersects(q) and all(q.distance(t) > gap for t in things): things.append(q); SOLID.append((q, 0, hi, mat)); return q
    for w, d, hi, mat in dict([(3, [(64, 30, 46, "wood")]), (4, [(90, 40, 34, "wood"), (60, 60, 44, "tree")]), (6, [(50, 30, 30, "wood"), (36, 26, 52, "wood")]), (8, [(84, 90, 20, "bed")])]).get(no_, []): put_(w, d, hi, mat)
    bunks = men_ > 4
    for _ in range(0 if no_ == 8 else math.ceil(men_ / 2) if bunks else min(men_, 3)):
        q = put_(44, 88, 18, "bed")
        if q is not None and bunks: SOLID.append((q, 60, 66, "wood"))
    free_ = r.buffer(-22).difference(U(things).buffer(19) if things else P()).difference(Point(m).buffer(64)); x0, y0, x1, y1 = free_.bounds; grid = [(x, y) for x in np.arange(x0, x1, 12) for y in np.arange(y0, y1, 12) if free_.contains(Point(x, y))]; got = [max(grid, key=lambda g: math.dist(g, m))]
    while len(got) < men_: got.append(max(grid, key=lambda g: min(math.dist(g, o) for o in got)))
    near_ = min((math.dist(a, c) for a, c in itertools.combinations(got, 2)), default=99); assert near_ > 36, (no_, near_)
    SPAWN_T += [(round(x, 1), round(y, 1), 4, round(math.degrees(math.atan2(m[1] - y, m[0] - x)))) for x, y in got]; c_ = r.representative_point(); LAMP.append((c_.x, c_.y, 150, 900, 600))
BEDS = [dict(at=list(q)) for q in SPAWN_T]
TEXT += [("THE OLD INN", -1397, -1210, 184, 0, 70), ("FOYER", -1489, -1210, 176, 180, 40), ("INN GALLERY", -1397, -1240, 364, 0, 40)]
SOLID += [(box(-1566, -1060, -1554, -1020), 224, 284, "wood"), (Point(-1560, -1040).buffer(9, 3), 284, 298, "shine")]
SOLID += [(Point(x, y).buffer(24, 3), 0, 36, "wood") for x, y in ((-1905, -1365), (-1750, -1235), (-2030, -1160))] + [(Point(-2235, -1105).buffer(30, 3), 0, 30, "closed")]        # tables, and the fire
# THE OLD WELL, the way down. A wooden cover lies on it, everybody in the yard sees and hears who breaks it. Below: a tunnel to the cellar, nobody can climb up again
WELL = (-2215, -1290); sq_ = lambda a: affinity.rotate(box(WELL[0] - a, WELL[1] - a, WELL[0] + a, WELL[1] + a), 17); MASS.append((sq_(62), U0 - 16, 0)); OPEN.append((sq_(40), U0 + 100, 0)); SOLID.append((sq_(58).difference(sq_(40)), 0, 24, "column"))
space("WELL TUNNEL", U([curve_([WELL, (-2010, -1230), (-1720, -1010), (-1560, -640), (-1560, 30)]).buffer(52, cap_style=2, join_style=2), sq_(62)]), U0, U0 + 130, "cellar"); lid("well_cover", "hatch", sq_(39.5), 16, 22, (*WELL, 21)); LID[-1]["c"] = "wood"
# the annex upstairs is closed for good: 9 rooms less to search
SOLID.append((quad(AN, 296, 304, 328, 496), Z, Z + AIR, "closed")); TEXT.append(("CLOSED FOR THE SEASON", *at(AN, 295, 412), Z + 90, AN[2] + 180, 50)); SHUT_OFF = {q["n"] for q in SPACE if q["z"] == Z and (q["n"] in ("ANNEX CORRIDOR", "HOUSEKEEPING") or q["n"][:3].isdigit() and int(q["n"][:3]) > 210)}
