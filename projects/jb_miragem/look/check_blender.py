"""Runs inside Blender, started by check_place.py: which parts touch each other, how much of a model is inside another one"""
import math, pickle, sys
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
J = sys.argv[-1]; D = pickle.load(open(J, "rb")); lamps, texts = D.pop(); n = len(D); near = .8; lo = np.array([d[1].min(0) for d in D]); hi = np.array([d[1].max(0) for d in D]); B = {}
def tree(i):
    if i not in B: B[i] = BVHTree.FromPolygons(D[i][1].tolist(), D[i][2].tolist(), epsilon=0)
    return B[i]
def some(V, k=250): return V if len(V) <= k else V[:: len(V) // k + 1]
def touches(a, b):
    """they cross, or a corner or the middle of a face of one is almost on the other"""
    if tree(a).overlap(tree(b)): return True
    for x, y in ((a, b), (b, a)):
        V, T = D[x][1], D[x][2]; l, h = lo[y] - near, hi[y] + near; P = np.concatenate([V, V[T].mean(1)]); P = P[((P > l) & (P < h)).all(1)]
        for p in some(P, 400):
            if tree(y).find_nearest(Vector(p), near)[0] is not None: return True
    return False
def within(a, b):
    """part of a that is inside b: three rays, an odd number of walls"""
    V = D[a][1]; l, h = lo[b], hi[b]; Q = some(V, 160); inn = Q[((Q > l) & (Q < h)).all(1)]; c = 0
    for p in inn:
        v = 0
        for d in ((.31, .52, .8), (-.7, .2, .68), (.1, -.83, .55)):
            o = Vector(p); k = 0; d = Vector(d).normalized()
            while k < 40:
                q = tree(b).ray_cast(o, d)
                if q[0] is None: break
                o = q[0] + d * .01; k += 1
            v += k % 2
        c += v >= 2
    return c / len(Q)
mine = [i for i in range(n) if D[i][3] and D[i][0] != "tool"]; touch, inside = [], []
for a in mine:
    c = np.nonzero(((lo < hi[a] + near) & (hi > lo[a] - near)).all(1))[0]
    for b in c:
        b = int(b)
        if b == a or D[b][0] == "tool" or (D[b][3] and b < a): continue
        if touches(a, b):
            touch.append((a, b))
            if D[a][0] == D[b][0] == "prop":
                s, t = within(a, b), within(b, a); x = (a, b, s) if s > t else (b, a, t)
                if x[2] > .1: inside.append(x)
seen = [i for i in range(n) if D[i][0] != "tool"]; L2, H2 = lo[seen], hi[seen]; out = []
for p, a in lamps:
    d = 1e9
    for j in np.nonzero(((L2 < np.array(p) + 60) & (H2 > np.array(p) - 60)).all(1))[0]:
        q = tree(seen[j]).find_nearest(Vector(p), 60)
        if q[0] is not None: d = min(d, q[3])
    out.append(min(d, 999))
T = []
for pos, ang, h, letters in texts:
    f = math.radians(ang[1] - 90); d = Vector((math.cos(f), math.sin(f), 0)); side = Vector((-d.y, d.x, 0)); w = letters * h * .3; back, cover = 1e9, 0; P = np.array(pos); C = [seen[j] for j in np.nonzero(((L2 < P + w + 30) & (H2 > P - w - 30)).all(1))[0]]
    for s in (-.8, -.4, 0, .4, .8):
        o = Vector(pos) + side * (w * s)
        for i in C:
            q = tree(i).ray_cast(o + d * .2, -d, 200); back = min(back, q[3]) if q[0] is not None else back
            q = tree(i).ray_cast(o + d * .05, d, 5); cover += q[0] is not None
    T.append((back, cover >= 2))
pickle.dump((touch, inside, out, T), open(J[:-4] + ".out", "wb"))
