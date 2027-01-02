"""The gray hotel for a phone: writes walk/building.json, walk/index.html shows it in 3D.   python walk.py"""
import json, math, os, sys
import numpy as np, shapely, building as b
from shapely.geometry import LineString, Point
C = {**b.COLORS, "wall": "#b9ab97", "step": "#c9bfad", "rail": "#5d4a3a", "column": "#ddd3bf", "wood": "#7a5b3e", "bed": "#d8ccb6", "tree": "#56804a", "roof": "#46565a", "closed": "#5e2c2c", "runner": "#8c3038", "white": "#f4efe2", "ground": "#55585c", "drive": "#b9ae99", "path": "#cdb88c", "water": "#3f8fae", "hill": "#7ba05e", "shine": "#ffe2a8"}
def polys(p): return [[[[round(c[0], 1), round(c[1], 1)] for c in r.coords[:-1]] for r in (q.exterior, *q.interiors)] for q in b.parts(p)]
stuff = b.solids(); far = b.walk(stuff); K = np.array(list(far)); R = []
for p, lo, hi, m in stuff:
    if m == "clip": R += [dict(k="clip", p=q, a=lo, b=hi) for q in polys(p)]
    elif m != "glass": R += [dict(k="solid", p=q, a=lo, b=hi, c=C[m]) for q in polys(p)]
for f, a, d, side in b.CLOSED: k = 1 if side < 0 else -1; R += [dict(k="deco", p=q, a=b.Z, b=b.Z + 108, c=C["closed"]) for q in polys(b.quad(f, a - 36, a + 36, *sorted((d - 2, d - 2 + k * 3))))]
for p, lo, hi in b.FAKE: R += [dict(k="deco", p=q, a=lo, b=hi, c=C["garage"]) for q in polys(p)]
R += [dict(k="fence", a=[round(v, 1) for v in a], b=[round(v, 1) for v in c], lo=lo, hi=hi, gap=g) for a, c, lo, hi, g in b.FENCE + b.FRONT]
for p, lo, hi in b.GLASS: R += [dict(k="glass", p=q, a=lo, b=hi) for q in polys(p)]
# secrets: grilles are closed here (the page can not crawl), hidden stairs are open, guard doors can be walked through. A yellow mark = a gun can lie here
for l in b.LID:
    if l["kind"] == "glass": R += [dict(k="glass", p=q, a=l["z0"], b=l["z1"]) for q in polys(l["p"])]
for d in b.GATE: R += [dict(k="deco", p=q, a=d["z0"], b=d["z1"], c=C["closed"]) for q in polys(d["p"])]
for n, x, y, z, t in b.LOOT: R += [dict(k="deco", p=q, a=z + 1, b=z + 10 + 8 * t, c=("#e8d44a", "#f09a30", "#e23c3c")[t - 1]) for q in polys(Point(x, y).buffer(9, 2))]
for r in b.RACK:
    if r["w"] != "armor": a_ = math.radians(r["yaw"]); l_ = 18 if r["kind"] == "rifle" else 7; x, y, z = r["at"]; R += [dict(k="deco", p=q, a=z - 4, b=z + 4, c="#23272b") for q in polys(LineString([(x - math.cos(a_) * l_, y - math.sin(a_) * l_), (x + math.cos(a_) * l_, y + math.sin(a_) * l_)]).buffer(3.5, cap_style=2))]
for q in b.STASH[1:]: R += [dict(k="deco", p=r, a=q["at"][0][2] + 1, b=q["at"][0][2] + 24, c="#e23c3c") for r in polys(Point(*q["at"][0][:2]).buffer(9, 2))]
flat = lambda p, z, c: [dict(k="flat", p=q, a=round(z, 2), c=c) for q in polys(p)]
for q in b.SPACE:
    if "STAIR" not in q["n"]: R += flat(b.floor(q).buffer(-1), q["z"] + .5, C[q["c"]])
for p, z, c in b.FIELD: R += flat(p, z + 1, C["white"]) + flat(p.buffer(-10), z + 1.5, C[c])
for p, c, z in b.STRIPE: R += flat(p, z + 2, C[c])
for p, z, *c in b.RUNNER: R += flat(p, z + 1.5, C[c[0] if c else "runner"])
R += flat(Point(b.STAR).buffer(70, 8), -21.5, C["library"]) + flat(Point(b.STAR).buffer(58, 8), -21, C["white"])
halls = (("CASINO", "Casino", -3094, 60, 220, 0), ("BILLIARD ROOM", "Roulette", -2554, 1912, 250, 0), ("THEATRE", "Gartic", 3766, -1190, 210, 180), ("BALLROOM", "Colors", -568, 2494, 560, 270), ("OLD LIFT SHAFT", "Dropper", -2394, 2950, 250, 0), ("VAULT", "Lasers", -2894, 60, -280, 0), ("FLOOR 13", "Maze", -720, 2574, -280, 270), ("SPORTS HALL", "Football, volleyball, ice hockey", 1060, 5460, 420, 270), ("POOL", "Wipeout", 2494, 1000, 150, 180))
R += [dict(k="text", t=t, x=round(x), y=round(y), z=round(z), f=round(f), s=s * .36) for t, x, y, z, f, s in b.TEXT + [q[1:] for q in b.SIGN if not q[0].startswith(("case_", "thing_"))]] + [dict(k="text", t=f"{n}: {g}", x=x, y=y, z=z, f=f, s=60) for n, g, x, y, z, f in halls]
def place(q):
    if q["n"] == "GROUNDS": return dict(x=-1020, y=-2700, z=0, f=90)        # on the lawn before the entrance
    """a reachable spot in the middle of a room, looking along its longest free line"""
    k = K[(abs(K[:, 2] - q["z"]) < 20) & shapely.contains_xy(q["p"].buffer(-20), K[:, 0], K[:, 1])]; c = np.array(q["p"].centroid.coords[0]); x, y, z = k[np.hypot(*(k[:, :2] - c).T).argmin()]; best = 0, 0
    for a in range(0, 360, 15):
        l = LineString([(x, y), (x + 9000 * math.cos(math.radians(a)), y + 9000 * math.sin(math.radians(a)))]).intersection(q["p"]); l = next((g for g in getattr(l, "geoms", [l]) if g.distance(Point(x, y)) < 1), l); best = max(best, (l.length, a))
    return dict(x=round(x), y=round(y), z=round(z), f=best[1])
for q in [q for q in b.SPACE if q["n"] not in b.SHUT_OFF]: R.append(dict(k="room", n=q["n"], p=polys(q["p"]), z=q["z"], top=q["top"], c=C[q["c"]], sky=int(q["sky"]), at=place(q)))
for n, p, c in b.PLOTS:
    if n != "GREENHOUSE": R.append(dict(k="room", n=n, p=polys(p), z=0, top=210, c=C[c], sky=1, plot=1, at=dict(x=round(p.centroid.x), y=round(p.centroid.y), z=0, f=150)))
ROOF_ = b.at(b.AN, 700, 300); R.append(dict(k="room", n="ROOF", p=polys(b.quad(b.AN, 100, 2366, 130, 690)), z=1024, top=1400, c=C["roof"], sky=1, at=dict(x=round(ROOF_[0]), y=round(ROOF_[1]), z=1024, f=80)))
# one record per line, so that a change can be read
open(os.path.join(b.D, "walk", "building.json"), "w", encoding="utf8").write("[\n" + ",\n".join(json.dumps(r, separators=(",", ":")) for r in R) + "\n]\n")
if "--paths" in sys.argv:        # ways from the star to places, for testing the walking of the page
    T = {(round(x, 1), round(y, 1), f): t for (x, y, f), t in far.items()}; out = {}; tops = {}
    for x, y, z in T: tops.setdefault((x, y), []).append(z)
    for n in ("207", "INN YARD", "CASINO", "BALLROOM", "THEATRE", "POOL YARD", "VAULT", "FLOOR 13", "GUARD OFFICE", "ARMORY", "INFIRMARY", "LOST AND FOUND", "ROOF TERRACE", "SPORTS HALL", "GROUNDS", "GREENHOUSE", "POND", "CONCIERGE", "SPEAKEASY", "FALSE KEYS", "THE STASH", "GARAGE", "LABYRINTH", "UNDER THE SHED", "HIDDEN ROOM"):
        q = next(q for q in b.SPACE if q["n"] == n); a = place(q); k = min(T, key=lambda k: abs(k[0] - a["x"]) + abs(k[1] - a["y"]) + 9 * abs(k[2] - a["z"])); w = [k]
        while T[k] > 0: k = min((c for i in (-1, 0, 1) for j in (-1, 0, 1) for z in tops.get((round(k[0] + i * b.Q, 1), round(k[1] + j * b.Q, 1)), ()) if abs(z - k[2]) <= 18 for c in [(round(k[0] + i * b.Q, 1), round(k[1] + j * b.Q, 1), z)]), key=T.get); w.append(k)
        out[n] = w
    json.dump(out, open(sys.argv[sys.argv.index("--paths") + 1], "w"))
print(len(R), "records")
