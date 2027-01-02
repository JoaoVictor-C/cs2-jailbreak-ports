"""The jailbreak map with the REAL sizes of the twelve jails (measured 2026-12-28). Searches angles where nothing overlaps, then draws it.   python projects/sky_islands/design/layout.py"""
import math, os, random, time
D = os.path.dirname(os.path.abspath(__file__))
# name: people, bridge end (front), behind, left, right, all from the middle of the jail; door looks to the plaza. Monsters are inside the side values
J = dict(eye=(1, 350, 400, 390, 390), moth=(1, 330, 400, 400, 400), crown=(1, 380, 260, 290, 290), mask=(1, 340, 380, 245, 245), wolf=(2, 390, 490, 300, 300), spider=(2, 410, 330, 330, 330), serpent=(2, 430, 330, 330, 330), ram=(2, 395, 300, 440, 440),
         dragon=(4, 404, 480, 470, 470), hand=(4, 470, 800, 320, 760), kraken=(4, 480, 370, 370, 370), whale=(4, 500, 460, 400, 400))
RING, YARD, HIGH, PIER, ARM, G = 1600, 800, 450, 220, 520, 1900          # outer ring, yard, height of the second row, width of its stairs, width of the arms, size of a game place
FRONT = {(1, 1): ("eye", "mask"), (-1, 1): ("moth", "crown"), (1, -1): ("ram", "wolf"), (-1, -1): ("serpent", "spider")}; BACK = {(1, 1): "dragon", (-1, 1): "whale", (1, -1): "kraken", (-1, -1): "hand"}
def box(n, r, a):
    """corners of a jail whose bridge ends at distance r in the direction a (degrees)"""
    _, f, b, l, w = J[n]; c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); return [((r + f + x) * c - y * s, (r + f + x) * s + y * c) for x, y in ((-f + 60, -l), (b, -l), (b, w), (-f + 60, w))]
def rect(x0, y0, x1, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
def pier(a, r): c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); return [(x * c - y * s, x * s + y * c) for x, y in ((RING, -PIER / 2), (r, -PIER / 2), (r, PIER / 2), (RING, PIER / 2))]
def gap(p, q):
    """distance between two convex shapes along the best separating side. Below 0 = they overlap"""
    best = -1e9
    for A, B in ((p, q), (q, p)):
        for i in range(len(A)):
            (x0, y0), (x1, y1) = A[i], A[(i + 1) % len(A)]; n = (y1 - y0, x0 - x1); k = math.hypot(*n) or 1; best = max(best, min((x - x0) * n[0] + (y - y0) * n[1] for x, y in B) / k)
    return best
def shapes(s, v, q):
    a, b, p, r, x = q; f = lambda t: (t if s > 0 else 180 - t) if v > 0 else (-t if s > 0 else 180 + t); n, m = FRONT[s, v]
    O = {n: box(n, RING, f(a)), m: box(m, RING, f(b)), BACK[s, v]: box(BACK[s, v], r, f(p)), "stairs": pier(f(p), r)}; y = v * (ARM / 2 + G / 2)
    O["near"] = rect(s * x - G / 2, y - G / 2, s * x + G / 2, y + G / 2); O["arm"] = rect(*sorted((s * RING, s * 9000))[:1], -ARM / 2, sorted((s * RING, s * 9000))[1], ARM / 2)
    O["middle"] = rect(-620, RING, 620, 2300) if v > 0 else rect(-300, -2300, 300, -RING); return O
def worst(O): K = list(O); return min(gap(O[a], O[b]) for i, a in enumerate(K) for b in K[i + 1:] if {a, b} not in ({"near", "arm"}, ) and not (b == "stairs" and a in BACK.values()))
def search(s, v, sec=9, need=60):
    R = random.Random(3); end = time.time() + sec; best = None
    while time.time() < end:
        q = [R.uniform(15, 50), R.uniform(35, 80), R.uniform(20, 85), R.uniform(RING + 200, 3000), R.uniform(2500, 4500)] if best is None or R.random() < .3 else [w + R.gauss(0, d) for w, d in zip(best[1], (2, 2, 2, 50, 60))]
        if q[3] < RING + 200: continue
        w = worst(shapes(s, v, q)); c = q[4] + .6 * q[3] + 40 * max(0, need - w) + (0 if w >= need - 1 else 1e4)
        if best is None or c < best[0]: best = (c, q, w)
    return best
if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor
    Q = [(s, v) for s in (1, -1) for v in (1, -1)]
    with ProcessPoolExecutor(4) as ex: L = dict(zip(Q, ex.map(search, *zip(*Q))))
    for k, (c, q, w) in L.items(): print(k, FRONT[k], BACK[k], "angles %d %d stairs %d, second row at %d, near game %d" % tuple(q), "smallest gap %d" % w)
    import json
    if min(w for _, _, w in L.values()) < 40: raise SystemExit("something is too close, nothing written")
    json.dump({f"{s},{v}": [round(x, 1) for x in L[s, v][1]] for s, v in L}, open(D + "/layout.json", "w"))
