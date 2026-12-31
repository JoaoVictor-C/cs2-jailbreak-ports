"""Closed polygon masonry with holes, using District 1 triangulation."""
import art
import shapely
from shapely.geometry import Polygon
from common import M, normal
PAVE=M("deep_flags")
MARBLE=M("deep_brick")
def pieces(p):
    """convex pieces that share whole edges"""
    P = [list(t.exterior.coords)[:3] for t in shapely.constrained_delaunay_triangles(p).geoms]; P = [q if Polygon(q).exterior.is_ccw else q[::-1] for q in P]; area = lambda q: Polygon(q).area; P = [q for q in P if area(q) > .01]; again = True
    def convex(q): return all((b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0]) > 1e-3 for a, b, c in zip(q, q[1:] + q[:1], q[2:] + q[:2]))
    while again:
        again = False; edge = {(q[i], q[(i + 1) % len(q)]): k for k, q in enumerate(P) for i in range(len(q))}
        for (a, b), k in edge.items():
            m = edge.get((b, a))
            if m is None or m == k: continue
            p1, p2 = P[k], P[m]; i, j = p1.index(b), p2.index(a); q = p1[i:] + p1[:i]; w = p2[j:] + p2[:j]; new = q + w[1:-1]
            if len(new) == len(set(new)) and convex(new): P = [x for n, x in enumerate(P) if n not in (k, m)] + [new]; again = True; break
    return P
def slab(g,p, z0, z1, top, side=None, size=512, physics="default"):
    for q in getattr(p, "geoms", [p]):
        q = shapely.set_precision(q, .5)
        for q in getattr(q, "geoms", [q]):
            if q.area < 60: continue
            q = shapely.geometry.polygon.orient(q.simplify(.1)); tx = ((1, 0, 0, 0), (0, -1, 0, 0), size, size); f = []
            for w in pieces(q): f += [((0, 0, 1), [(*a, z1) for a in w], 0, tx), ((0, 0, -1), [(*a, z0) for a in w], 1, tx)]
            for ring in (q.exterior, *q.interiors):
                c = list(ring.coords)
                for a, b in zip(c, c[1:]): w = [(*a, z0), (*b, z0), (*b, z1), (*a, z1)]; v = normal(w); f.append((v, w, 1, art.wrap(v, 512)))
            g.b.link(g.b.mesh(f, [top, side or MARBLE], physics))
