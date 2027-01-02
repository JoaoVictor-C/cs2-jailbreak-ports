"""What do people stand on in every doorway and room? Finds grass or bare rock of the raw map where a floor is missing.    python check_floor.py [AREA]"""
import collections, os, sys
import numpy as np, shapely
import preview, common, gray, house
if __name__ == "__main__":
    preview.seat(); common.HERE = os.path.normpath(os.path.join(preview.HERE, "..", "..")); g = common.Game("jb_miragem", "x"); R = preview.Record(g); A = sys.argv[1:]; M = __import__("areas." + A[0], fromlist=["x"]) if A else None
    k = house.build(g, gray, (tuple(M.BOX[0]), tuple(M.BOX[1])) if M else None, A or None); T = []
    for f, mats, s, i in R.meshes:
        for n, p, m, *_ in f:
            if n[2] > .7 and "tools" not in mats[m]: T.append((shapely.Polygon([q[:2] for q in p]), sum(q[2] for q in p) / len(p), mats[m].split("/")[-1][:-5], k.owner.get(i, "?")))
    T = [t for t in T if t[0].is_valid and t[0].area > 1]; tree = shapely.STRtree([t[0] for t in T]); bad = collections.defaultdict(list)
    places = [("doorway", p, z) for p, z, t in gray.OPEN if t - z > 60] + [(q["n"], q["p"], q["z"]) for q in gray.SPACE]
    for n, p, z in places:
        x0, y0, x1, y1 = p.bounds
        if M and not (M.BOX[0][0] < x0 and x1 < M.BOX[1][0] and M.BOX[0][1] < y0 and y1 < M.BOX[1][1] and M.BOX[0][2] < z < M.BOX[1][2]): continue
        nx, ny = (min(40, max(3, int((b - a) / 12))) for a, b in ((x0, x1), (y0, y1)))
        for i in range(nx):
            for j in range(ny):
                q = shapely.Point(x0 + (x1 - x0) * (i + .5) / nx, y0 + (y1 - y0) * (j + .5) / ny)
                if not p.contains(q): continue
                H = [T[t] for t in tree.query(q, "intersects") if z - 2 < T[t][1] < z + 30]; top = max(H, key=lambda t: t[1], default=None)
                if top and top[3] in ("shell", "?") or not top: bad[(n, top[2] if top else "NOTHING", round(x0), round(y0), round(x1), round(y1), round(z))].append((round(q.x), round(q.y)))
    print(len(places), "places,", len(bad), "with a hole in the floor"); [print(" ", *n, "|", len(L), "points, one at", *L[len(L) // 2]) for n, L in sorted(bad.items(), key=lambda q: -len(q[1]))]
