"""Is the hotel fair?   python balance.py [ways|all]      how long does a prisoner need to every gun (the armory door closed, everything else broken open), and a guard? Can anybody get stuck? rebels.py plays rounds with these times.
The times are measured on the real shapes. The fights are a MODEL: weapon numbers come from CS2 (weapons.vdata), how often people hit, look and dare are guesses, written in GUESS."""
import math, os, sys, json
import numpy as np, building as b
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import dijkstra
RUN, CRAWL, JUMP, DUCK = 250, 85, 54, 54
def graph(stuff):
    st = b.standing(stuff, DUCK); I, J, F, T = (np.array(v) for v in zip(*((i, j, f, t) for (i, j), l in st.items() for f, t in l))); key = I * 100000 + J; o = np.lexsort((F, key)); I, J, F, T, key = I[o], J[o], F[o], T[o], key[o]
    uk, first, count = np.unique(key, return_index=True, return_counts=True); A, B, C = [], [], []; slow = T - F < 72
    for di, dj in ((1, 0), (0, 1), (1, 1), (1, -1), (-1, 0), (0, -1), (-1, -1), (-1, 1)):
        k = key + di * 100000 + dj; at = np.searchsorted(uk, k); ok = at < len(uk); ok[ok] = uk[at[ok]] == k[ok]; src = np.nonzero(ok)[0]; at = at[ok]
        for n in range(count.max()):
            m = n < count[at]; s, t = src[m], first[at[m]] + n; d = F[t] - F[s]; top = np.minimum(T[s], T[t]); room = top - np.maximum(F[s], F[t]) >= DUCK; step = b.Q * math.hypot(di, dj)
            c = np.where(slow[s] | slow[t], step / CRAWL, step / RUN); c = np.where(d > 18, c + .5, c); c = np.where(d < -18, c + np.sqrt(np.maximum(0, -2 * d) / 800), c); g = room & (d <= JUMP) & (d > -1300); A.append(s[g]); B.append(t[g]); C.append(c[g])
    A, B, C = map(np.concatenate, (A, B, C)); return dict(x=b.X0 + (I + .5) * b.Q, y=b.Y0 + (J + .5) * b.Q, z=F, t=T, g=coo_matrix((C, (A, B)), shape=(len(I),) * 2).tocsr())
def cell(G, x, y, z, far=52):
    d = np.hypot(G["x"] - x, G["y"] - y) + 2 * np.abs(G["z"] - z); i = int(d.argmin()); return i if d[i] < far else None
if __name__ == "__main__":
    import time; t0 = time.time(); stuff = b.solids() + b.over() + b.gates(); bad = []; solid = [(p, lo, hi) for p, lo, hi, m in stuff if m not in ("clip", "gate")]
    GUNS = [(s["n"], s["w"], *(s.get("stand") or p)) for s in b.STASH for p in s["at"]] + [("hidden room", c[3], *c[:3]) for c in b.CACHE]
    for n, x, y, z in [q[:4] for q in b.LOOT] + [(g[0], *g[2:]) for g in GUNS]:
        if any(lo < z + 6 < hi and p.contains(b.Point(x, y)) for p, lo, hi in solid): bad.append(n + " lies inside a wall")
    st = lambda G, x, y, z: cell(G, x, y, z, 70); G = graph(stuff); who = [st(G, x, y, z - 4) for x, y, z, _ in b.SPAWN_T]; guard = [cell(G, *b.at(b.AN, 1000, 700), 224, 90), cell(G, *b.BELL, 224, 90)]; assert None not in who + guard, who + guard; D = dijkstra(G["g"], indices=who + guard); D0 = D[:-2]
    for p in [q for q in b.PRESS if q["kind"] == "lift"]:
        if cell(G, *p["stand"], 40) is None or D0[0, cell(G, *p["stand"], 40)] > 1e8: bad.append(p["n"] + ": nobody can stand there")
    for h in b.HEAL:
        if cell(G, *h, 120) is None: bad.append("nobody can stand on a bed of the infirmary")
    out = dict(button=float(D[-2, guard[1]])); print(f"guards from the office to the wake-up bell {out['button']:.0f} s")
    for n, w, x, y, z in GUNS:
        if n == "luggage": continue
        c = st(G, x, y, z)
        if c is None: bad.append(n + ": nobody can stand there"); continue
        k = out.setdefault(n, dict(w=w, t=1e9, guard=1e9)); k["t"] = min(k["t"], float(np.median(D0[:, c]))); k["guard"] = min(k["guard"], float(D[-2:, c].min()))
    for n, k in out.items():
        if n != "button": print(f"{k['w']:13s} {n:12s} prisoners {k['t']:5.1f} s after the doors open | guards {k['guard']:5.1f} s")
        if n != "button" and k["t"] > 1e8: bad.append(n + ": no way")
    # lost luggage: from suitcase to suitcase, always to the next one. On average half of them have to be opened
    C_ = [st(G, *p) for p in b.CASES]; bad += [f"suitcase {i}: nobody can stand there" for i, c in enumerate(C_) if c is None or D0[0, c] > 1e8]; M_ = dijkstra(G["g"], indices=C_)[:, C_]; first = np.median(D0[:, C_], axis=0); k = int(first.argmin()); t = float(first[k]); todo = set(range(len(C_))) - {k}; times = [t]
    while todo: n = min(todo, key=lambda j: M_[k, j]); t += float(M_[k, n]) + 1; k = n; todo.discard(n); times.append(t)
    out["luggage"] = dict(w="hkp2000", t=float(np.mean(times)), guard=0., all=times[-1]); print(f"luggage: the first suitcase after {times[0]:.0f} s, the pistol after {np.mean(times):.0f} s on average, all {len(C_)} in {times[-1]:.0f} s")
    if n_ := [n for n, x, y, z, _ in b.LOOT if (c := st(G, x, y, z)) is None or D0[0, c] > 1e8]: bad.append(f"small things nobody can reach {n_}")
    # every place a player can get to (running, jumping, falling) has a way back to the star, also the roofs
    home = cell(G, *b.STAR, -24); back = dijkstra(G["g"].T.tocsr(), indices=home); seen = np.isfinite(D0[0]); caught = np.nonzero(seen & np.isinf(back))[0]; print(f"{seen.sum()} places to stand, {len(caught)} without a way back"); bad += [f"a trap {(int(G['x'][i]), int(G['y'][i]), int(G['z'][i]))}" for i in caught[:4]]
    # the hidden room: read the order in the speakeasy, press the four things, go to the door
    import itertools; P_ = [cell(G, -700, -1000, b.U0)] + [cell(G, *p["stand"]) for p in b.PRESS if p["kind"] == "thing"] + [cell(G, b.HX, b.HY + 600, b.U0)]; M_ = dijkstra(G["g"], indices=P_)[:, P_]; tours = sorted(sum(M_[a, c] for a, c in zip((0, *o), (*o, 5))) for o in itertools.permutations((1, 2, 3, 4))); out["hidden room"]["t"] = float(np.median(D0[:, P_[0]])) + tours[12]; print(f"hidden room, with the order: {out['hidden room']['t']:.0f} s")
    print("problems:", bad, "| %.0f s" % (time.time() - t0)); json.dump(out, open(os.path.join(os.environ.get("TEMP", "."), "hotel_ways.json"), "w")); sys.exit(bool(bad))
