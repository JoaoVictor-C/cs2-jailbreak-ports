"""Camera places from NEAR: one for every own model of an area (and for some guard and cabin doors). Whole rooms look fine long before a chair does.   python look/near_views.py OUT.txt AREA [AREA ...] [--only WORD,WORD]
Then the pictures in CS2 with projects/jb_hotel_cs2/design/look.py."""
import importlib, math, os, sys
import preview, common, gray, house, shapely
HERE = os.path.dirname(os.path.abspath(__file__))
def main():
    A = sys.argv[1:]; only = A[A.index("--only") + 1].split(",") if "--only" in A else []; A = A[:A.index("--only")] if "--only" in A else A; out = []
    common.HERE = os.path.normpath(os.path.join(HERE, "..", ".."))
    for area in A[1:]:
        if area == "doors":
            for c in gray.CELL[:2]: x, y, z = c["at"]; out += [f"{c['n']}_out {x + 20:.0f} {y + 95:.0f} {z - 2:.0f} 2 -102", f"{c['n']}_in {x - 20:.0f} {y - 95:.0f} {z - 2:.0f} 2 78"]
            for d in gray.GATE: x, y, z = d["at"]; f = math.radians(d["face"]); out.append(f"{d['n']} {x + 85 * math.cos(f) + 25 * math.sin(f):.0f} {y + 85 * math.sin(f) + 25 * math.cos(f):.0f} {z + 6:.0f} 6 {d['face'] + 180 - 16 * (1 if d['face'] == 0 else -1):.0f}")
            continue
        g = common.Game("jb_miragem", "x"); R = preview.Record(g); M = importlib.import_module("areas." + area); k = house.build(g, gray, (tuple(M.BOX[0]), tuple(M.BOX[1])), [area]); seen = set(); wall = shapely.STRtree([q[0] for q in gray.SOLID])
        for kv, pos, ang, i in R.points:
            m = kv.get("model", ""); n = m.split("/")[-1][:-5]
            if not m.startswith("models/miragem") or n in seen or k.owner.get(i) != area or only and not any(w in n for w in only): continue
            V = preview.model(m); import numpy as np; P = np.concatenate([q[0] for q in V]) * R.scale(i); lo, hi = P.min(0), P.max(0); s = float(max(hi - lo)); d = max(42, s * .95); h = pos[2] + (lo[2] + hi[2]) / 2
            room = [q["p"].buffer(-5) for q in gray.SPACE if q["z"] - 4 < h < q["top"]]; best = None
            for near in (1, .8, .62):        # the first place in the same room from which nothing stands between
                for turn in (35, -35, 0, 60, -60, 90, -90, 180, 145):
                    a = math.radians(ang[1] + turn); e = d * near; x, y = pos[0] + e * math.cos(a), pos[1] + e * math.sin(a); z = h + e * .32; q = max(9, .25 * s); L = shapely.LineString([(x, y), (pos[0] + q * math.cos(a), pos[1] + q * math.sin(a))])
                    if any(r.contains(L) for r in room) and not any(gray.SOLID[j][1] < z and gray.SOLID[j][2] > z - 20 for j in wall.query(L, "intersects")): best = 1; break
                if best: break
            if not best: print("no place to look from:", n, [round(v) for v in pos]); continue
            seen.add(n); out.append(f"{n} {x:.0f} {y:.0f} {z:.0f} 18 {(math.degrees(a) + 180) % 360:.0f}")
    open(A[0], "w").write("\n".join(out) + "\n"); print(len(out), "places")
if __name__ == "__main__": main()
