"""How much ground has a game that people can walk on? (João, 2026-12-29: no space for guards and prisoners.) Reads the finished map, only the parts that never move.
python projects/sky_islands/design/room.py OUT [GAME ...]      -> OUT/GAME.png (from above, blue = reached on foot from the arrival, dark = ground nobody can walk to) and OUT/rooms.json"""
import json, math, os, sys, collections, concurrent.futures as cf
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(H, "..", "..", "..", "tools")]
import numpy as np, vmap as vm
C = "C:/Program Files (x86)/Steam/steamapps/common/Counter-Strike Global Offensive/content/csgo_addons/"; Q = 8
GAMES = dict(jail_sky_games="colors arenas slither hiderun deathrace wipeout climb rope lasers dodge tower kart puzzle".split(), jail_sky_classics="dropper surf bhop longjump maze gartic roulette casino".split(), jail_sky_stadium=["stadium"])
def measure(a):
    addon, n, out = a; E = vm.load(f"{C}{addon}/maps/{n}.vmap")["E"]; kids = set(vm.world(E)["a"]["children"][1]); solid = {i for i in kids if E[i]["t"] == "CMapMesh" and "none" not in str(E[i]["a"].get("physicsType", [0, ""])[1]).lower()}
    start = [vm.origin(E[i]) for i in kids if E[i]["t"] == "CMapEntity" and vm.cls(E, E[i]) in ("info_player_terrorist", "info_player_counterterrorist")]
    F = []; lo = [1e9, 1e9]; hi = [-1e9, -1e9]
    for i, f, mat, p in vm.faces(E):
        if i not in solid or "skybox" in mat or "trigger" in mat: continue
        k = vm.normal(p)
        if abs(k[2]) < .03: continue
        x = [q[0] for q in p]; y = [q[1] for q in p]
        if max(abs(v) for v in x + y) > 3200 or max(x) - min(x) > 5000: continue
        F.append((k, p, "clip" in mat))
    if not start or not F: return n, None
    x0 = min(q[0] for _, p, _ in F for q in p); x1 = max(q[0] for _, p, _ in F for q in p); y0 = min(q[1] for _, p, _ in F for q in p); y1 = max(q[1] for _, p, _ in F for q in p); W, D = int((x1 - x0) / Q) + 2, int((y1 - y0) / Q) + 2; col = collections.defaultdict(list)
    for k, p, clip in F:
        i0, i1 = int((min(q[0] for q in p) - x0) / Q), int((max(q[0] for q in p) - x0) / Q) + 1; j0, j1 = int((min(q[1] for q in p) - y0) / Q), int((max(q[1] for q in p) - y0) / Q) + 1
        X, Y = np.meshgrid(x0 + (np.arange(i0, i1 + 1) + .5) * Q, y0 + (np.arange(j0, j1 + 1) + .5) * Q, indexing="ij"); s = 1 if k[2] > 0 else -1; ok = np.ones(X.shape, bool)
        for a_, b_ in zip(p, p[1:] + p[:1]): ok &= s * ((b_[0] - a_[0]) * (Y - a_[1]) - (b_[1] - a_[1]) * (X - a_[0])) >= -1e-6
        Z = p[0][2] - (k[0] * (X - p[0][0]) + k[1] * (Y - p[0][1])) / k[2]
        for u, v in zip(*np.nonzero(ok)): col[i0 + int(u), j0 + int(v)].append((float(Z[u, v]), k[2], clip))
    body = {}; tops = {}
    for c, L in col.items():
        L.sort(); solids = []; op = 0; b = None
        for z, k, clip in L:
            if k < 0: op += 1; b = z if op == 1 else b
            elif op: op -= 1; solids += [(b, z)] if op == 0 else []
            else: solids.append((z - 8, z))
        body[c] = solids; tops[c] = [z for z, k, clip in L if k > .7 and not clip and not any(s < z + 70 and t > z + 2 for s, t in solids)]
    near = [(u, v) for u in (-2, 0, 2) for v in (-2, 0, 2) if u or v]
    free = lambda c, z: all(not any(s < z + 70 and t > z + 20 for s, t in body.get((c[0] + u, c[1] + v), ())) for u, v in near)
    seen = {}; todo = []
    for s in start:
        c = (int((s[0] - x0) / Q), int((s[1] - y0) / Q)); t = [z for z in tops.get(c, ()) if -90 < z - s[2] < 30]
        if t: todo.append((c, t[-1]))
    while todo:
        c, z = todo.pop()
        if (c, round(z)) in seen: continue
        seen[c, round(z)] = z
        for u, v in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            d = c[0] + u, c[1] + v
            for w in tops.get(d, ()):
                if abs(w - z) <= 18 and (d, round(w)) not in seen and free(d, w): todo.append((d, w))
    area = len(seen) * Q * Q; lv = collections.Counter(round(z / 24) * 24 for _, z in seen); P = np.full((D, W, 3), 14, np.uint8)
    for (i, j), T in tops.items():
        if T: P[j, i] = (70, 74, 90)
    zs = [z for _, z in seen]; a0, a1 = min(zs, default=0), max(zs, default=1)
    for (c, _), z in sorted(seen.items(), key=lambda q: q[1]): t = min(1, max(0, (z - a0) / max(1, a1 - a0))); P[c[1], c[0]] = (int(40 + 200 * t), int(130 + 60 * t), int(255 - 150 * t))
    for s in start: i, j = int((s[0] - x0) / Q), int((s[1] - y0) / Q); P[max(0, j - 1):j + 2, max(0, i - 1):i + 2] = (255, 70, 70)
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; plt.imsave(f"{out}/{n}.png", P[::-1])
    return n, dict(size=[round(x1 - x0), round(y1 - y0)], area=area, levels={k: v * Q * Q for k, v in lv.most_common(5)}, starts=len(start))
if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True); only = sys.argv[2:]; J = [(a, n, out) for a, L in GAMES.items() for n in L if not only or n in only]
    with cf.ProcessPoolExecutor(5) as ex: R = dict(ex.map(measure, J))
    json.dump(R, open(out + "/rooms.json", "w"), indent=1)
    for n, r in R.items(): print(n, r)
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; L = [n for n in R if R[n]]; k = 6; f, ax = plt.subplots(math.ceil(len(L) / k), k, figsize=(4 * k, 4 * math.ceil(len(L) / k)), facecolor="#0d1326", squeeze=False)
    for q in ax.flat: q.axis("off")
    for q, n in zip(ax.flat, L): q.imshow(plt.imread(f"{out}/{n}.png")); q.set_title(f"{n}  {R[n]['size'][0]}x{R[n]['size'][1]}  on foot {R[n]['area'] / 1e6:.2f}", color="w", fontsize=12)
    f.tight_layout(); f.savefig(out + "/sheet.png", dpi=70, facecolor="#0d1326")
