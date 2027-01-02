"""Ways and balance as numbers: seconds on foot (250 units a second, swimming 130).    python projects/jb_miragem/check.py"""
import heapq, math
from layout import P, WAYS, PLACES
def graph(no=()):
    G = {k: [] for k in P}
    for a, b, f, k in WAYS:
        if k in no: continue
        d = math.dist(P[a], P[b]) * f / (130 if k == "swim" else 250) + (4 if k == "vent" else 0); G[a].append((b, d, k))
        if k not in ("drop", "vent"): G[b].append((a, d, k))
    return G
def times(s, no=()):
    G = graph(no); D = {s: 0}; Q = [(0, s)]; V = {}
    while Q:
        d, a = heapq.heappop(Q)
        if d > D[a]: continue
        for b, w, k in G[a]:
            if d + w < D.get(b, 1e9): D[b] = d + w; V[b] = a; heapq.heappush(Q, (d + w, b))
    return D, V
if __name__ == "__main__":
    T, _ = times("cells", ("team",)); G, _ = times("post"); closed, _ = times("cells", ("team", "guard"))
    print(f"{'place':10} prisoner  guard  prisoner, guard doors shut")
    for k in P: print(f"{k:10} {T.get(k, 0):6.1f} {G[k]:6.1f} {closed.get(k, 0):8.1f}")
    one = []
    for i, w in enumerate(WAYS):
        rest = WAYS[:i] + WAYS[i + 1:]; seen = {"hall"}; stack = ["hall"]
        while stack:
            a = stack.pop()
            for p, q, _, k in rest:
                for s, t in ((p, q), (q, p)):
                    if s == a and t not in seen: seen.add(t); stack.append(t)
        if len(seen) < len(P): one.append((w[:2], sorted(set(P) - seen)))
    print("only one way:", *one, sep="\n   ")
    x = [p[0] for q in PLACES.values() for p in q[1]]; y = [p[1] for q in PLACES.values() for p in q[1]]; print("size", round(max(x) - min(x)), round(max(y) - min(y)))
