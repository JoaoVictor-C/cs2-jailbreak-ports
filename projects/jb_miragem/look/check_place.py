"""Is everything in its place and joined to something?   python projects/jb_miragem/look/check_place.py AREA [--all N] [--box "x0 y0 z0 x1 y1 z1"]      AREA = all: the whole map
Every part (mesh, model, lamp, letter) of the area is compared with everything around it. Finds:
  FLOATS        a part, or a group of parts that touch each other, that touches neither wall, floor nor ceiling
  IN THE WALL   a model that sticks into walls or floor      IN EACH OTHER   two models that go through each other
  IN A DOOR     something in an opening where people walk     WALK THROUGH    something big on the floor that does not stop people
  INVISIBLE     a hidden gray block that still stops people, and nothing is to be seen there
  FLICKERS      two surfaces at the same place                LIGHT, LETTERS  a light without a lamp, letters that hang in the air or behind something
Every line ends with a view: give it to preview.py AREA --at "..." and look. Something is right as it is? Put it into the area: FINE = ["part of the line", ...] with the reason as a comment."""
import collections, glob, json, math, os, pickle, subprocess, sys, time
import numpy as np, shapely
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import preview; from preview import OUT
GREEN = ("foliage", "palm", "fern", "bush", "hedge", "ivy", "tree", "grass", "flower", "plant", "leaf", "pachira", "shrub", "vine", "reed", "lily", "hosta", "taro")
def rotation(ang): p, y, r = [math.radians(v) for v in ang]; X = np.array([[1, 0, 0], [0, math.cos(r), -math.sin(r)], [0, math.sin(r), math.cos(r)]]); Y = np.array([[math.cos(p), 0, math.sin(p)], [0, 1, 0], [-math.sin(p), 0, math.cos(p)]]); Z = np.array([[math.cos(y), -math.sin(y), 0], [math.sin(y), math.cos(y), 0], [0, 0, 1]]); return Z @ Y @ X
def view(c, r=60):
    """a place to look at it from: some steps back, from above"""
    d = max(70, min(260, r * 2.2)); return f'--at "{c[0] - d * .8:.0f} {c[1] - d * .6:.0f} {c[2] + d * .45:.0f} 24 37"'
def flicker(F, least=14, near=.12):
    """F = (owner, material, points, normal)"""
    sys.path.insert(0, os.path.join(HERE, "../../../tools")); from check_flicker import area, clip; planes = collections.defaultdict(list); out = []
    for o, mat, pts, out_ in F:
        p = np.array(pts, float); N = np.zeros(3)
        for a, b in zip(p, np.roll(p, -1, 0)): N += np.cross(a, b)
        L = np.linalg.norm(N)
        if L < least: continue
        N /= L; N = N if N @ np.array(out_, float) > 0 else -N; ax = int(np.argmax(np.abs(N))); u, v = [k for k in range(3) if k != ax]; P = [(q[u], q[v]) for q in p]; P = P[::-1] if area(P) < 0 else P; planes[tuple(np.round(N * 50).astype(int))].append((float(N @ p[0]), o, mat, P, N, ax, min(q[0] for q in P), max(q[0] for q in P), min(q[1] for q in P), max(q[1] for q in P)))
    for L in planes.values():
        L.sort(key=lambda f: f[0])
        for j, f in enumerate(L):
            for g in L[j + 1:]:
                if g[0] - f[0] > (near if abs(f[4][f[5]]) > .9999 and abs(g[4][f[5]]) > .9999 else near + 60): break        # sloped faces: nearly the same direction, far from the middle of the map, so the real distance comes below
                if f[2] == g[2] or f[6] >= g[7] or g[6] >= f[7] or f[8] >= g[9] or g[8] >= f[9]: continue
                C = clip(f[3], g[3]); A = area(C) / abs(f[4][f[5]]) if C else 0
                if A < least: continue
                c = [sum(p[k] for p in C) / len(C) for k in (0, 1)]; w = [0., 0., 0.]; u, v = [k for k in range(3) if k != f[5]]; w[u], w[v] = c; depth = lambda q: (q[0] - q[4][u] * c[0] - q[4][v] * c[1]) / q[4][f[5]]; w[f[5]] = depth(f)
                if abs(depth(g) - depth(f)) * abs(f[4][f[5]]) > near: continue
                out.append((A, f[1], g[1], f[2], g[2], w, f[4]))
    return out
def main():
    preview.seat()
    A = sys.argv[1:]; box = None; show = 40; t0 = time.time()
    for o in ("--box", "--all"):
        if o in A: i = A.index(o); v = A[i + 1]; del A[i:i + 2]; box, show = ([float(x) for x in v.split()], show) if o == "--box" else (box, int(v))
    area = A[0]; import importlib, common, gray, house, kit; common.HERE = os.path.normpath(os.path.join(HERE, "..", "..")); g = common.Game("jb_miragem", "x"); R = preview.Record(g); M = importlib.import_module("areas." + area) if area != "all" else None
    box = box or ([*M.BOX[0], *M.BOX[1]] if M else None); k = house.build(g, gray, (box[:3], box[3:]) if box else None, [area] if M else None); mine = lambda a: a == area if M else a in house.AREAS; solids = [(p, a, b) for p, a, b, m in gray.solids() if m not in ("glass",)]; fine = list(getattr(M, "FINE", [])) if M else [f for a in house.AREAS if os.path.exists(f"{HERE}/areas/{a}.py") for f in getattr(importlib.import_module("areas." + a), "FINE", [])]
    obj, faces, bad = [], [], []; models = {}; house.panes(k)        # obj: name, kind, owner, vertices, triangles, solid
    for f, mats, smooth, i in R.meshes:
        V, T = [], []; seen = [q for q in f if "toolsnodraw" not in mats[q[2]]]; tool = all("tools" in m for m in mats)
        for n, pts, mi, *_ in f: b = len(V); V += pts; T += [(b, b + j, b + j + 1) for j in range(1, len(pts) - 1)]
        o = k.owner.get(i, "glass"); m = mats[collections.Counter(q[2] for q in (seen or f)).most_common(1)[0][0]].split("/")[-1][:-5]; obj.append((m, "tool" if tool else "mesh", o, np.array(V, float), np.array(T, int), R.phys[i] != "none"))
        if not tool and o != "moving": faces += [(len(obj) - 1, mats[q[2]], q[1], q[0]) for q in seen]
    lamps, texts = [], []
    for kv, pos, ang, i in R.points:
        c = kv["classname"]; o = k.owner.get(i, "")
        if c.startswith("light_"): lamps.append((pos, o)) if o else None
        elif c == "text": texts.append((kv["message"], pos, ang, o, float(common.props(g.E, g.E[i])["font_size"][1]) * float(kv["px"])))
        elif c.startswith("prop_"):
            p = kv["model"]
            if p not in models:
                try: q = preview.model(p); n = np.cumsum([0] + [len(x[0]) for x in q]); models[p] = (np.concatenate([x[0] for x in q]).astype(float), np.concatenate([x[2] + a for x, a in zip(q, n)]).astype(int))
                except Exception as e: models[p] = None; bad.append(("MODEL", f"{p} can not be read ({type(e).__name__})", pos, 60))
            if models[p]: V, T = models[p]; S = g.E[i]["a"]; obj.append((p.split("/")[-1][:-5], "prop", o, (rotation(ang) @ (V * R.scale(i)).T).T + np.array(pos), T, str(common.props(g.E, g.E[i]).get("solid", ("", "0"))[1]) == "6"))
    name = lambda j: f"{obj[j][0]}"; lo = np.array([q[3].min(0) for q in obj]); hi = np.array([q[3].max(0) for q in obj]); mid = (lo + hi) / 2; size = hi - lo; green = [any(w in q[0].lower() for w in GREEN) for q in obj]
    # ---- Blender answers: who touches whom, who is inside whom
    job = os.path.join(OUT, f"{area}_check_{os.getpid()}"); pickle.dump([(o[1], o[3], o[4], mine(o[2])) for o in obj] + [([(p, a) for p, a in lamps], [(t[1], t[2], t[4], len(t[0])) for t in texts])], open(job + ".pkl", "wb")); bl = sorted(glob.glob("C:/Program Files/Blender Foundation/Blender 5*/blender.exe"))[-1]; free = preview.turn("check", 3); r = subprocess.run([bl, "-b", "--factory-startup", "--python-exit-code", "7", "-P", os.path.join(HERE, "check_blender.py"), "--", job + ".pkl"], capture_output=True, text=True, errors="replace")
    os.remove(free)
    if r.returncode: print((r.stdout + r.stderr)[-2500:]); sys.exit(1)
    touch, inside, near_lamp, text = pickle.load(open(job + ".out", "rb")); os.remove(job + ".pkl"); os.remove(job + ".out")
    # ---- groups that hold on to nothing
    up = list(range(len(obj) + 1)); W = len(obj)
    def find(i):
        while up[i] != i: up[i] = up[up[i]]; i = up[i]
        return i
    for a, b in touch: up[find(a)] = find(b)
    for j, o in enumerate(obj):
        if not mine(o[2]) and o[1] != "tool" and o[2] != "glass": up[find(j)] = find(W)
    groups = collections.defaultdict(list); [groups[find(j)].append(j) for j, o in enumerate(obj) if mine(o[2]) and o[1] != "tool"]
    for root, L in groups.items():
        if root == find(W): continue
        a, b = lo[L].min(0), hi[L].max(0); big = max(L, key=lambda j: size[j].max()); bad.append(("FLOATS", f"{name(big)}" + (f" and {len(L) - 1} more that only touch each other" if len(L) > 1 else "") + f", {b[0] - a[0]:.0f} x {b[1] - a[1]:.0f} x {b[2] - a[2]:.0f} big", (a + b) / 2, max(b - a)))
    # ---- models in walls and floors
    tree = shapely.STRtree([q[0] for q in solids]); blocks = [q for q in solids]; gone = [h for h in k.hidden]
    for j, o in enumerate(obj):
        if o[1] != "prop" or not mine(o[2]): continue
        V = o[3] if len(o[3]) < 900 else o[3][:: len(o[3]) // 900 + 1]; P = shapely.points(V[:, :2]); cnt = np.zeros(len(V), bool)
        for i in tree.query(shapely.box(*lo[j][:2], *hi[j][:2])):
            p, a, b = blocks[i]
            if a > hi[j][2] or b < lo[j][2] or any(h[1] < (a + b) / 2 < h[2] and h[0].intersection(p).area > .5 * p.area for h in gone): continue
            q = p.buffer(-2); cnt |= (V[:, 2] > a + 2) & (V[:, 2] < b - 2) & shapely.contains(q, P) if not q.is_empty else False
        s = cnt.mean(); (bad.append(("IN THE WALL", f"{name(j)}: {s:.0%} of it is inside a wall or floor", mid[j], max(size[j]))) if s > (.22 if green[j] else .06) else None)
    for a, b, s in inside: bad.append(("IN EACH OTHER", f"{s:.0%} of {name(a)} is inside {name(b)}", mid[a], max(size[a])))
    # ---- openings where people walk
    for p, a, b in gray.OPEN:
        if b - a < 72 or id(p) in {id(q[0]) for q in gray.GLASS} or p.area < 200 or p.area > 60000: continue
        x0, y0, x1, y1 = p.bounds; c = list(p.minimum_rotated_rectangle.exterior.coords); core = p.buffer(-7) if min(math.dist(c[0], c[1]), math.dist(c[1], c[2])) > 20 else p if p.buffer(-3).is_empty else p.buffer(-3)        # a lining up to 3 thick may stand at the edge
        for j in np.nonzero((lo[:, 0] < x1) & (hi[:, 0] > x0) & (lo[:, 1] < y1) & (hi[:, 1] > y0) & (lo[:, 2] < a + 90) & (hi[:, 2] > a + 4))[0]:
            if not mine(obj[j][2]) or obj[j][1] == "tool": continue
            V, T = obj[j][3], obj[j][4]; C = np.concatenate([V, V[T].mean(1), (V[T[:, 0]] + V[T[:, 1]]) / 2, (V[T[:, 1]] + V[T[:, 2]]) / 2]); C = C[(C[:, 2] > a + 4) & (C[:, 2] < a + 90)]
            n = int(shapely.contains(core, shapely.points(C[:, :2])).sum()) if len(C) else 0
            if n: bad.append(("IN A DOOR", f"{name(j)} stands in an opening", mid[j], 80))
    # ---- collision: what people see and what stops them
    stop = [(q[0], q[1], q[2]) for q in solids] + [(shapely.box(*lo[j][:2], *hi[j][:2]), lo[j][2], hi[j][2]) for j, o in enumerate(obj) if o[5] and mine(o[2])]; st = shapely.STRtree([q[0] for q in stop]); floors = sorted({q["z"] for q in gray.SPACE} | {-64, -224})
    for j, o in enumerate(obj):
        if not mine(o[2]) or o[5] or o[1] == "tool" or green[j] or min(size[j][:2]) < 14 or size[j][2] < 16: continue
        z = max((f for f in floors if f <= lo[j][2] + 6), default=None)
        if z is None or lo[j][2] > z + 30 or hi[j][2] > z + 600 and len(o[4]) < 40: continue
        foot = shapely.MultiPoint(o[3][(o[3][:, 2] < z + 60)][:, :2]).convex_hull if (o[3][:, 2] < z + 60).sum() > 2 else None
        if foot is None or foot.area < 200 or foot.area > 40000: continue
        cover = shapely.union_all([stop[i][0] for i in st.query(foot) if stop[i][1] < z + 40 and stop[i][2] > z + 12]); s = foot.difference(cover).area / foot.area
        if s > .5: bad.append(("WALK THROUGH", f"people run through {name(j)} ({size[j][0]:.0f} x {size[j][1]:.0f} x {size[j][2]:.0f})", mid[j], max(size[j])))
    vis = [j for j, o in enumerate(obj) if mine(o[2]) and o[1] != "tool"]; vt = shapely.STRtree([shapely.box(*lo[j][:2], *hi[j][:2]) for j in vis])
    for h in k.hidden:
        if not h[4]: continue
        for p, a, b, m in gray.SOLID:
            if not (h[1] < (a + b) / 2 < h[2] and (h[3] is None or m in h[3]) and h[0].intersection(p).area > .5 * p.area) or box and not shapely.box(*box[:2], *box[3:5]).contains(p.centroid): continue
            if not any(hi[vis[i]][2] > a + .4 * (b - a) and lo[vis[i]][2] < b for i in vt.query(p.buffer(-.5), "intersects")): c = p.centroid; bad.append(("INVISIBLE", f"the {m} block {p.bounds[2] - p.bounds[0]:.0f} x {p.bounds[3] - p.bounds[1]:.0f} stops people, nothing stands there", (c.x, c.y, (a + b) / 2), 60))
    for (p, o), d in zip(lamps, near_lamp): (bad.append(("LIGHT", f"a light without a lamp, the next thing is {d:.0f} away", p, 60)) if mine(o) and d > 30 else None)
    for (w, p, ang, o, h), (back, cover) in zip(texts, text):
        if not (mine(o) or o == "labels"): continue
        if back > 8: bad.append(("LETTERS", f'"{w[:30]}" hangs in the air, {min(back, 999):.0f} in front of the next thing', p, 60))
        if cover: bad.append(("LETTERS", f'"{w[:30]}" is covered', p, 60))
    def buried(w, N): q = [a + b * 1.5 for a, b in zip(w, N)]; pt = shapely.Point(q[0], q[1]); return any(solids[i][1] < q[2] < solids[i][2] and solids[i][0].contains(pt) for i in tree.query(pt))
    for A_, a, b, m, n, w, N in flicker(faces):
        if buried(w, N): continue        # a back on the wall, a foot on the floor: nobody sees it
        if mine(obj[a][2]) or mine(obj[b][2]): bad.append(("FLICKERS", f"{os.path.basename(m)[:-5]} and {os.path.basename(n)[:-5]}, {A_:.0f} square units", w, 50))
    is_ok = lambda b: any(f.replace(": ", " ") in f"{b[0]} {b[1]}" for f in fine); ok = [b for b in bad if is_ok(b)]; bad = [b for b in bad if not is_ok(b)]; C = collections.Counter(b[0] for b in bad); print(f"{area}: {len(obj)} parts, {len(bad)} PLACES TO LOOK AT {dict(C)}, {len(ok)} are fine as they are, {time.time() - t0:.0f} s")
    Q = collections.defaultdict(list); [Q[b[1].split(",")[0]].append(b) for b in bad if b[0] == "FLICKERS"]
    if C["FLICKERS"] > 20: [print(f"  {len(L)} x {pair}, biggest {max(float(b[1].split(',')[1].split()[0]) for b in L):.0f}, one at {' '.join(str(round(v)) for v in L[0][2])}") for pair, L in sorted(Q.items(), key=lambda t: -len(t[1]))[:25]]
    for kind in C:
        L = [b for b in bad if b[0] == kind]; L.sort(key=lambda b: -b[3]); [print(f"  {kind}: {b[1]} at {b[2][0]:.0f} {b[2][1]:.0f} {b[2][2]:.0f}  {view(b[2], b[3])}") for b in L[:max(6, show // len(C))]]; (print(f"  {kind}: ... {len(L) - max(6, show // len(C))} more") if len(L) > max(6, show // len(C)) else None)
if __name__ == "__main__": main()
