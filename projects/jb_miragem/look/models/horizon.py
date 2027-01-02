"""Ipe trees in flower: the accent in the green. Soft balls of petals on real branches, no leaves (so it is in Brazil)."""
import math, random
from kit import *
def ipe(k, seed, petals, wide=1.):
    R = random.Random(seed); tips = []
    def branch(p, d, l, r, n):
        d = Vector(d).normalized(); q = [p]; [q.append(q[-1] + (d + Vector((R.uniform(-.22, .22), R.uniform(-.22, .22), .1 * i))).normalized() * l / 3) for i in range(3)]
        k.tube([tuple(v) for v in q], [r, r * .85, r * .7, r * .5], "bark", 6 if n else 4)
        if n == 0: tips.extend([q[-1], q[2]]); return
        a0 = R.uniform(0, 6.28)
        for i in range(3): a = a0 + i * 2.09 + R.uniform(-.4, .4); branch(q[-1] - (q[-1] - q[2]) * .3, (math.cos(a) * wide, math.sin(a) * wide, R.uniform(.35, .8)), l * R.uniform(.62, .8), r * .55, n - 1)
    k.cyl((0, 0, -30), 19, 40, "bark", 8, r2=14); branch(Vector((0, 0, 5)), (.08, .05, 1), 170, 13, 3)
    for t in tips:        # a small core and around it single tufts, every one a thin pointed flake of 4 triangles
        for _ in range(2 if R.random() < .45 else 1):
            c = t + Vector((R.uniform(-24, 24), R.uniform(-24, 24), R.uniform(-4, 18))); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=R.uniform(13, 21)); k.add(bm, petals, tuple(c), (R.uniform(0, 90), 0, 0)); bm = bmesh.new()
            for _ in range(24):
                d = Vector((R.gauss(0, 1), R.gauss(0, 1), R.gauss(.25, .8))).normalized(); e = d * R.uniform(14, 36); e.z *= .75; n = (d + Vector((R.uniform(-.7, .7), R.uniform(-.7, .7), R.uniform(-.2, .8)))).normalized(); u = n.orthogonal().normalized(); w = n.cross(u); r = R.uniform(9, 17); f0 = R.uniform(0, 6.28); V = [bm.verts.new(e + (u * math.cos(f0 + 2.09 * i) + w * math.sin(f0 + 2.09 * i)) * r) for i in range(3)] + [bm.verts.new(e + n * 3.5)]; [bm.faces.new([V[i] for i in q]) for q in ((2, 1, 0), (0, 1, 3), (1, 2, 3), (2, 0, 3))]
            k.add(bm, petals, tuple(c))
@model("horizon_tree_gold", budget=14000, sharp=60)
def a(k): ipe(k, 3, "horizon_petal_gold")
@model("horizon_tree_rose", budget=14000, sharp=60)
def b(k): ipe(k, 8, "horizon_petal_rose", 1.25)
