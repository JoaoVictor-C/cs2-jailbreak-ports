"""Ways and balance as numbers: seconds on foot (250 units a second, swimming 130, cable car and lift 400 and 4 s of waiting).    python projects/jb_miragem/check.py"""
import heapq, math
from layout import P, WAYS, PLACES
def graph(no=()):
    G = {k: [] for k in P}
    for a, b, f, k in WAYS:
        if k in no: continue
        d = math.dist(P[a], P[b]) * f / (130 if k == "swim" else 400 if k in ("ride", "lift") or b == "liftdown" else 250) + (4 if k in ("vent", "ride", "lift") else 0); G[a].append((b, d, k))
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
    from itertools import combinations
    from shapely.geometry import Polygon
    K = [k for k in PLACES if k != "rooms"]; over = lambda a, b: PLACES[a][2] < PLACES[b][2] + max(PLACES[b][3], 60) and PLACES[b][2] < PLACES[a][2] + max(PLACES[a][3], 60)
    print("places inside each other:", [(a, b, round(q / 1000)) for a, b in combinations(K, 2) if over(a, b) and (q := Polygon(PLACES[a][1]).intersection(Polygon(PLACES[b][1])).area) > 3000])
    from plans import ring; from layout import RACE
    road = Polygon(ring(RACE)).exterior.buffer(180); print("places on the race road:", [(k, round(road.intersection(Polygon(v[1])).area / 1000)) for k, v in PLACES.items() if v[0] in ("north", "outside", "hotel") and road.intersects(Polygon(v[1]))])
    x = [p[0] for q in PLACES.values() for p in q[1]]; y = [p[1] for q in PLACES.values() for p in q[1]]; print("size", round(max(x) - min(x)), round(max(y) - min(y)))
