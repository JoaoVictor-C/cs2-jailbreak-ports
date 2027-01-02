"""Can people look through the map somewhere?   python projects/jb_miragem/look/check_holes.py AREA|all [--rays 100] [--box "x0 y0 z0 x1 y1 z1"]
From many eyes in every room (64 above the floor) rays go in all directions. A ray that goes into the solid part of a wall, floor or ceiling without meeting a surface that is to be seen from this side = HOLE: there people see nothing, or through the wall. Prints the places in groups, each with a view for preview.py. Floors and walls of the whole house are built, so the edges between two areas are checked with "all"."""
import collections, glob, math, os, pickle, subprocess, sys, time
import numpy as np, shapely
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import preview; from preview import OUT
CODE = r'''
import pickle, sys, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
J = sys.argv[-1]; V, T, N, both, eyes, D = pickle.load(open(J, "rb")); B = BVHTree.FromPolygons(V.tolist(), T.tolist(), epsilon=0); R = np.full((len(eyes), len(D)), 1e9, "f4"); dirs = [Vector(d) for d in D]
for i, e in enumerate(eyes):
    for j, d in enumerate(dirs):
        o = Vector(e); run = 0.
        for _ in range(60):
            q = B.ray_cast(o, d)
            if q[0] is None: break
            run += q[3]
            if both[q[2]] or N[q[2]] @ D[j] < 0: R[i, j] = run; break
            o = q[0] + d * .02; run += .02
np.save(J[:-4] + ".npy", R)
'''
def main():
    preview.seat()
    A = sys.argv[1:]; rays = 100; t0 = time.time(); own = None
    if "--box" in A: i = A.index("--box"); own = [float(v) for v in A[i + 1].split()]; del A[i:i + 2]
    if "--rays" in A: i = A.index("--rays"); rays = int(A[i + 1]); del A[i:i + 2]
    area = A[0]; import importlib, common, gray, house, kit; common.HERE = os.path.normpath(os.path.join(HERE, "..", "..")); g = common.Game("jb_miragem", "x"); R = preview.Record(g); M = importlib.import_module("areas." + area) if area != "all" else None; box = own or ([*M.BOX[0], *M.BOX[1]] if M else None)
    k = house.build(g, gray, (box[:3], box[3:]) if box else None, [area] if M else None); house.panes(k); V, T, N, both = [], [], [], []; n = 0
    def add(pts, normal, two=False):
        nonlocal n
        V.extend(pts); [(T.append((n, n + j, n + j + 1)), N.append(normal), both.append(two)) for j in range(1, len(pts) - 1)]; n += len(pts)
    for f, mats, smooth, i in R.meshes: [add(q[1], q[0], "glass" in mats[q[2]]) for q in f if "toolsnodraw" not in mats[q[2]] and "tools" not in mats[q[2]]]
    from check_place import rotation; models = {}
    for kv, pos, ang, i in R.points:
        if not kv["classname"].startswith("prop_"): continue
        p = kv["model"]
        if p not in models:
            try: q = preview.model(p); b = np.cumsum([0] + [len(x[0]) for x in q]); models[p] = (np.concatenate([x[0] for x in q]).astype(float), np.concatenate([x[2] + a for x, a in zip(q, b)]).astype(int))
            except Exception: models[p] = None
        if not models[p]: continue
        W, t = models[p]; W = (rotation(ang) @ (W * R.scale(i)).T).T + np.array(pos); V.extend(W.tolist()); T.extend((t + n).tolist()); N.extend([(0, 0, 0)] * len(t)); both.extend([True] * len(t)); n += len(W)
    shut = [(l["p"], l["z0"], l["z1"]) for l in (gray.GATE + gray.CELL + gray.LID)] + [(q[0], q[1], q[2]) for q in gray.SOLID if q[3] in ("step", "carpet")]; eyes, names = [], []; solids = [(p, a, b) for p, a, b, m in gray.solids() if m != "glass" and not any(h[1] < (a + b) / 2 < h[2] and h[0].intersection(p).area > .5 * p.area for h in k.hidden)]; tree = shapely.STRtree([q[0] for q in solids]); inner = [q[0].buffer(-3) for q in solids]; itree = shapely.STRtree(inner)
    def solid(P):
        """which points are 3 deep inside something solid"""
        r = np.zeros(len(P), bool); a, b = itree.query(shapely.points(P[:, :2]), "intersects"); z = P[a, 2]; lo = np.array([q[1] for q in solids])[b]; hi = np.array([q[2] for q in solids])[b]; r[a[(z > lo + 3) & (z < hi - 3)]] = True; return r
    for q in gray.SPACE:
        x0, y0, x1, y1 = q["p"].bounds
        if box and not shapely.box(*box[:2], *box[3:5]).contains(q["p"].representative_point()) or box and not box[2] - 40 < q["z"] < box[5]: continue
        nx, ny = max(1, min(6, round((x1 - x0) / 350))), max(1, min(6, round((y1 - y0) / 350))); P = [(x0 + (x1 - x0) * (i + .5) / nx, y0 + (y1 - y0) * (j + .5) / ny, q["z"] + min(64, (q["top"] - q["z"]) * .6)) for i in range(nx) for j in range(ny)]; c = q["p"].representative_point(); P = [p for p in P if q["p"].buffer(-12).contains(shapely.Point(p[:2]))] or [(c.x, c.y, P[0][2])]; P = [p for p, s in zip(P, solid(np.array(P, float))) if not s and not any(a - 4 < p[2] < b + 4 and w.distance(shapely.Point(p[:2])) < 4 for w, a, b in shut)]; eyes += P; names += [q["n"]] * len(P)
    i = np.arange(rays) + .5; ph = np.arccos(1 - 2 * i / rays); th = math.pi * (1 + 5 ** .5) * i; D = np.stack([np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)], 1); eyes = np.array(eyes, float)
    job = os.path.join(OUT, f"holes_{area}_{os.getpid()}"); pickle.dump((np.array(V, float), np.array(T, int), np.array(N, float), both, eyes, D), open(job + ".pkl", "wb")); open(job + ".py", "w").write(CODE); bl = sorted(glob.glob("C:/Program Files/Blender Foundation/Blender 5*/blender.exe"))[-1]; L = preview.turn("check", 3)
    r = subprocess.run([bl, "-b", "--factory-startup", "--python-exit-code", "7", "-P", job + ".py", "--", job + ".pkl"], capture_output=True, text=True, errors="replace"); os.remove(L)
    if r.returncode: print((r.stdout + r.stderr)[-2000:]); sys.exit(1)
    far = np.load(job + ".npy"); [os.remove(job + e) for e in (".pkl", ".npy", ".py")]; bad = []; step = 6.
    for e, n_, F in zip(eyes, names, far):
        alive = np.ones(len(D), bool)
        for s in np.arange(step, 2400, step):
            j = np.nonzero(alive & (F > s + 4))[0]
            if not len(j): break
            P = e + D[j] * s
            if box: out = ((P < np.array(box[:3]) + 30) | (P > np.array(box[3:]) - 30)).any(1); alive[j[out]] = False; j, P = j[~out], P[~out]        # behind the edge of the area nothing is built
            if not len(j): continue
            h = solid(P)
            for a, p in zip(j[h], P[h]): bad.append((n_, p, e, F[a]))
            alive[j[h]] = False; alive[F <= s + 4] = False
    G = collections.defaultdict(list)
    for b in bad: G[b[0], *np.round(b[1] / 96).astype(int)].append(b)
    print(f"{area}: {len(eyes)} eyes, {len(eyes) * len(D)} looks, {len(bad)} go into a wall without a surface, {len(G)} places, {time.time() - t0:.0f} s")
    for L in sorted(G.values(), key=len, reverse=True)[:40]: n_, p, e, F = L[0]; d = p - e; print(f'  HOLE: {n_}, {len(L)} looks, at {p[0]:.0f} {p[1]:.0f} {p[2]:.0f}  --at "{e[0]:.0f} {e[1]:.0f} {e[2]:.0f} {-math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))):.0f} {math.degrees(math.atan2(d[1], d[0])):.0f}"')
if __name__ == "__main__": main()
