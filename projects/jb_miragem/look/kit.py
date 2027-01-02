"""The building box of Hotel Miragem. An area gets a Kit `k` and builds with it. Everything in units of the map, x = east, y = north. Names of materials: materials.py (picture: TEMP/miragem_materials.jpg).
Everything here is only to LOOK at, unless solid=True. What people walk on and bump into is the gray map (gray.py), and it stays where it is.

    k.box(lo, hi, mat, bevel=0, yaw=0)          a bar or block, grain along its longest side
    k.slab(poly, z0, z1, mat, side=None)        a flat piece of any shape (shapely polygon or (x0, y0, x1, y1))
    k.floor(poly, z, mat, turn=0)               a thin covering on a floor (1 high). Carpets, borders, inlays: up=1.4 lies on top of it
    k.ceiling(poly, z, mat)                     the same under a ceiling
    k.sweep(points, profile, mat, normal)       a moulding pulled along points. normal (0,0,1): profile = [(out to the LEFT of the way, up), ...]. normal = a wall's normal: frames and arches on a wall, profile = [(to the left, out of the wall), ...]
    k.plate(f, poly, d0, d1, mat)               a flat piece with any outline ON A WALL: poly in (along the wall, height), d = distance from the wall
    k.arch(f, a, b, spring, top, mat, d0, d1)   fills the upper corners of a square opening, so that it becomes round
    k.lathe(x, y, z, [(r, h), ...], mat, n)     turned things: columns, vases, balusters, domes
    k.tube([(x, y, z), ...], r, mat, n)         pipes, rails, cables. r = number or one for every point
    k.rail(points, mat, h=36, kind="brass")     a railing along points on the floor: brass, iron, stone (balusters)
    k.column(x, y, z0, z1, r, mat)              with foot and capital
    k.stairs_carpet(...)                        see there
    k.prop(name, x, y, z, yaw, size, ...)       a model: short name (library.json), own ("mi_...") or the path of a model of Valve without .vmdl
    k.lamp(x, y, z, lumens, reach, color)       light   k.spot(...) a cone of light
    k.text(words, x, y, z, face, size, color)   letters. Brass by default
    k.hide(x0, y0, x1, y1, z0, z1, mats=None, clip=True)   the gray blocks there vanish. clip=True: people still bump into them, clip=False: your model is solid itself
    k.hide_text("RECEPTION")                    a gray label vanishes
    k.rock(points, z0, z1, mat, deep, cell)     a rough rock face in front of a flat wall     k.hills(x0, y0, x1, y1, cell, height, mat)  a landscape from a function height(x, y)
    k.walls("LOBBY")                            the walls of a room as frames f = (x, y, ux, uy) with length and holes: s runs along the wall, the room is on the LEFT side of this direction, so it runs around the room against the clock
"""
import difflib, glob, json, math, os, random, struct, sys
import numpy as np, shapely
from shapely.geometry import LineString, Point, Polygon, box as rect
from shapely.ops import unary_union
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, "..", "..", "sky_islands", "games"), os.path.join(HERE, "..", "..", "sky_islands", "games", "district2")]
import re
from meshgen import normal
from stone import pieces
import materials as mats
NODRAW, CLIP = "materials/tools/toolsnodraw.vmat", "materials/tools/toolsplayerclip.vmat"; LIB = os.path.join(HERE, "..", "..", "jb_hotel_cs2", "design", "library.json"); OWN = os.path.join(HERE, "models", "*.json")
dot = lambda a, b: sum(x * y for x, y in zip(a, b)); cross = lambda a, b: (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def unit(v): l = math.sqrt(dot(v, v)) or 1; return tuple(x / l for x in v)
arc = lambda cx, cz, r, a0, a1, n: [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cz + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
polys = lambda p: [q for q in getattr(p, "geoms", [p]) if q.geom_type == "Polygon" and q.area > 1]
as_poly = lambda p: rect(*p) if isinstance(p, tuple) and len(p) == 4 and not isinstance(p[0], tuple) else Polygon(p) if isinstance(p, (list, tuple)) else p
# ---- profiles (out of the wall, up)
SKIRT = [(0, 0), (1.9, 0), (1.9, 6.4), (1.5, 6.9), *arc(.7, 7.1, .8, 20, 90, 3), (.5, 9), (.5, 9.7), (0, 9.9)]
RAIL = [(0, -3.6), (.8, -3.3), (1, -2), *arc(1.1, -.6, 1, -70, 20, 3), (2.6, .4), *arc(2.6, 1.5, .9, -60, 80, 4), (.6, 2.9), (0, 3)]
PICTURE = [(0, -1.4), (.6, -1.2), (1, -.2), *arc(.9, 1, .9, -60, 90, 3), (0, 2)]
def CORNICE(size=1.): q = [(0, -13), (.9, -12.8), *arc(.9, -11.6, 1, -70, 60, 3), (1.1, -10.2), *[(1.4 + 7 * (1 - math.cos(math.radians(a))), -9.9 + 7 * math.sin(math.radians(a))) for a in range(0, 91, 18)], (8.4, -2.3), *arc(8.8, -1.4, 1, -60, 50, 3), (10.4, -.5), (10.4, 0), (0, 0)]; return [(d * size, z * size) for d, z in q]
CASING = [(0, 0), (0, 1.6), (1, 2.2), (2, 1.5), (5.4, 1.5), (6, 2.6), (7.6, 2.8), (8.4, 2), (8.4, 0)]        # around a door: (away from the opening, out of the wall)
def CASING_(w): q = w / 8.4; return [(a * q, b * (.6 + .4 * q)) for a, b in CASING]
BELT = [(0, -7), (2, -6.5), (2.6, -4), (5, -2.6), (6, -1), (6, 2), (5, 3), (0, 5)]        # a band of stone around a house
EAVES = [(0, -22), (2.5, -21), (3, -15), (6, -13), (7.5, -8), (15, -5.5), (16, -3), (18, 0), (18, 4), (0, 4)]
ROUND = lambda r, n=8: [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n)) for i in range(n)]
PLANT = re.compile(r"foliage|plant|_tree|tree_|treeline|palm_tree|flower|grass|bush|hedge_|leaves|leaf|agave|jacaranda|reed|fern|lily|beech|acacia|bougain|lake_bed|ivy")
class Kit:
    def __init__(self, g, gray, box=None):
        self.g, self.gray, self.box_, self.area = g, gray, box, ""; self.reg = mats.registry(); self.lib = {**json.load(open(LIB)), **{n: q for f in sorted(glob.glob(OWN)) for n, q in json.load(open(f)).items()}}; self.R = random.Random(11); self.hidden, self.hidden_text, self.counts = [], [], {}; self.made = []; self.loose_ = None; self.lit = set(); self.owner = {}; self.covers = []
    # ---------------------------------------------------------------- materials
    def mat(self, n):
        if n.startswith(("materials/", "models/")): return n if n.endswith(".vmat") else n + ".vmat"
        if n not in self.reg: raise KeyError(f"no material {n!r}. Do you mean {difflib.get_close_matches(n, self.reg, 4)}?")
        return f"{mats.DIR}/{n}.vmat"
    def units(self, n): return self.reg[n]["units"] if n in self.reg else [128, 128]
    def uv(self, n, mat, at=(0, 0, 0), turn=0, scale=1., grain=None):
        """texture axes for a face that looks to n: u to the right, v down. at = where a picture starts, turn in degrees, grain = direction the picture's u should follow"""
        w, h = self.units(mat)
        if grain is not None: u = tuple(a - n[i] * dot(grain, n) for i, a in enumerate(grain)); u = unit(u) if dot(u, u) > .01 else None
        else: u = None
        if u is None: u = (1, 0, 0) if abs(n[2]) > .99 else unit((-n[1], n[0], 0))
        v = cross(u, n) if abs(n[2]) > .99 and n[2] > 0 else cross(u, n) if abs(n[2]) <= .99 else cross(n, u); v = tuple(-x for x in v) if v[2] > .01 else v
        if turn: c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn)); u, v = tuple(c * a + s * b for a, b in zip(u, v)), tuple(c * b - s * a for a, b in zip(u, v))
        q = 1 / scale; u, v = tuple(a * q for a in u), tuple(a * q for a in v); return ((*u, -dot(u, at)), (*v, -dot(v, at)), w, h)
    # ---------------------------------------------------------------- meshes
    def far(self, pts):
        """not inside the part of the map that is shown"""
        if not self.box_: return False
        lo, hi = self.box_; return any(max(p[i] for p in pts) < lo[i] or min(p[i] for p in pts) > hi[i] for i in range(3))
    def mesh(self, faces, materials, solid=False, smooth=None, weld=.01):
        """faces = [(normal, points, number of the material, uv)]"""
        if self.far([p for f in faces for p in f[1]]): return None
        self.counts[self.area] = self.counts.get(self.area, 0) + 1; i = self.g.b.mesh(faces, [self.mat(m) for m in materials], solid if isinstance(solid, str) else "convex_single" if solid else "none", weld=weld, smooth=smooth); self.owner[i] = self.area
        if self.loose_ is not None: self.loose_.append(i); return i
        return self.g.b.link(i)
    def loose(self, make):
        """the meshes that make() builds, not yet in the world: for things that move"""
        old, self.loose_ = self.loose_, []; make(); L, self.loose_ = self.loose_, old; return L
    def box(self, lo, hi, mat, bevel=0, yaw=0, solid=False, turn=0, scale=1., under=True):
        """yaw turns it around its middle"""
        lo, hi = [min(a, b) for a, b in zip(lo, hi)], [max(a, b) for a, b in zip(lo, hi)]; s = [b - a for a, b in zip(lo, hi)]; c = [(a + b) / 2 for a, b in zip(lo, hi)]; h = [v / 2 for v in s]; r = min(bevel, min(h) * .8); g = [0, 0, 0]; g[max(range(3), key=lambda i: s[i])] = 1; ca, sa = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); F = []
        rot = lambda v: (v[0] * ca - v[1] * sa, v[0] * sa + v[1] * ca, v[2]); gr = rot(g); at = rot((-h[0], -h[1], -h[2])); at = tuple(a + b for a, b in zip(at, c)); flat = max(s) > 1.8 * sorted(s)[1]
        def face(n, pts): n = rot(unit(n)); F.append((n, [tuple(a + b for a, b in zip(rot(p), c)) for p in pts], 0, self.uv(n, mat, at, turn, scale, gr if flat else None)))
        for a in range(3):
            b, d = (a + 1) % 3, (a + 2) % 3
            for q in (-1, 1):
                w = []
                for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1)): p = [0, 0, 0]; p[a] = q * h[a]; p[b] = u * (h[b] - r); p[d] = v * (h[d] - r); w.append(p)
                n = [0, 0, 0]; n[a] = q; face(n, w)
            if r:
                for u in (-1, 1):
                    for v in (-1, 1):
                        w = []
                        for q, k in ((-1, 0), (1, 0), (1, 1), (-1, 1)): p = [0, 0, 0]; p[a] = q * (h[a] - r); p[b] = u * (h[b] - (r if k else 0)); p[d] = v * (h[d] - (0 if k else r)); w.append(p)
                        n = [0, 0, 0]; n[b] = u; n[d] = v; face(n, w)
        if r:
            for S in [(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]: face(S, [[S[i] * (h[i] - (0 if i == q else r)) for i in range(3)] for q in range(3)])
        return self.mesh(F, [mat], solid)
    def slab(self, poly, z0, z1, mat, side=None, solid=False, turn=0, at=(0, 0, 0), scale=1., bottom=None):
        side = side or mat; bottom = bottom or side; M = list(dict.fromkeys([mat, side, bottom])); up, dn = self.uv((0, 0, 1), mat, at, turn, scale), self.uv((0, 0, -1), bottom, at, turn, scale)
        for p in polys(shapely.set_precision(as_poly(poly), .05)):
            p = shapely.geometry.polygon.orient(p.simplify(.05)); F = []
            if p.area < 1: continue
            for w in pieces(p): F += [((0, 0, 1), [(*a, z1) for a in w], 0, up), ((0, 0, -1), [(*a, z0) for a in w], M.index(bottom), dn)]
            for ring in (p.exterior, *p.interiors):
                c = list(ring.coords)
                for a, b in zip(c, c[1:]): w = [(*a, z0), (*b, z0), (*b, z1), (*a, z1)]; n = normal(w); F.append((n, w, M.index(side), self.uv(n, side, (*a, z1))))
            try: self.mesh(F, M, solid or "none")
            except ValueError:        # parts that touch in one corner: one by one
                for w in pieces(p): q = Polygon(w); (self.slab(q.buffer(0), z0, z1, mat, side, solid, turn, at, scale, bottom) if q.area < p.area - 1 and q.area > 4 else None)
    def floor(self, poly, z, mat, turn=0, up=1., at=(0, 0, 0), scale=1., side=None): self.slab(poly, z + .1, z + up, mat, side or mat, turn=turn, at=at, scale=scale, bottom=NODRAW)
    def ceiling(self, poly, z, mat, turn=0, at=(0, 0, 0), scale=1., down=1.):
        for p in polys(as_poly(poly)): self.slab(p, z - down, z - .1, NODRAW, mat, turn=turn, at=at, scale=scale, bottom=mat)
    def sweep(self, points, profile, mat, normal_=(0, 0, 1), closed=False, smooth=.8, solid=False, scale=1., shut=True, wall=False):
        """profile = [(a, b)]: a = to the left of the way (seen from the tip of the normal), b = along the normal. Open outline: its back is closed by a flat face. wall=True: its back (a = 0) lies on a wall and is never seen"""
        P = [tuple(map(float, (*p, 0)[:3] if len(p) == 2 else p)) for p in points]; P = [p for i, p in enumerate(P) if i == 0 or math.dist(p, P[i - 1]) > .02]; P = P[:-1] if closed and math.dist(P[0], P[-1]) < .02 else P; n = len(P); N = unit(normal_)
        if n < 2: return None
        D = [unit(tuple(b - a for a, b in zip(P[i], P[(i + 1) % n]))) for i in range(n if closed else n - 1)]; L = [unit(cross(N, d)) for d in D]; R = []
        for i, p in enumerate(P):
            a, b = (L[i - 1], L[i % len(L)]) if closed or 0 < i < n - 1 else ((L[0],) * 2 if i == 0 else (L[-1],) * 2); m = tuple(x + y for x, y in zip(a, b)); q = dot(m, a); m = tuple(x / q for x in m) if q > .2 else a; m = tuple(x * min(1, 3 / math.sqrt(dot(m, m))) for x in m); R.append([tuple(c + m[j] * s + N[j] * t for j, c in enumerate(p)) for s, t in profile])
        F = []; run = [0]; k = len(profile)
        for s, t in zip(profile, [*profile[1:], profile[0]]): run.append(run[-1] + math.dist(s, t))
        for i in range(len(D)):
            a, b = R[i], R[(i + 1) % n]
            for j in range(k):
                e = (j + 1) % k; w = [a[j], b[j], b[e], a[e]]; w = [p for x, p in enumerate(w) if all(math.dist(p, r) > .015 for r in w[:x])]
                if len(w) < 3: continue
                nn = unit(cross(tuple(y - x for x, y in zip(w[0], w[1])), tuple(y - x for x, y in zip(w[0], w[-1])))); mid = [sum(p[c] for p in w) / len(w) for c in range(3)]
                ds, dt = profile[e][0] - profile[j][0], profile[e][1] - profile[j][1]; out = tuple(L[i][c] * dt - N[c] * ds for c in range(3)); nn = tuple(-x for x in nn) if dot(nn, out) * self._turn(profile) < 0 else nn
                w_, h_ = self.units(mat); u = D[i]; v = unit(cross(u, nn)); q = 1 / scale; F.append((nn, w, int(wall and profile[j][0] == 0 == profile[e][0]), ((*[x * q for x in u], -dot(u, P[i]) * q), (*[x * q for x in v], -dot(v, a[j]) * q + run[j]), w_, h_)))
        if not closed: F += [(tuple(-x for x in D[0]), R[0], 0, self.uv(tuple(-x for x in D[0]), mat, P[0])), (D[-1], R[-1], 0, self.uv(D[-1], mat, P[-1]))]
        try: return self.mesh(F, [mat, NODRAW] if wall else [mat], solid, smooth)
        except ValueError:
            if n == 2: self.failed = getattr(self, "failed", 0) + 1; return None
            Q = P + P[:1] if closed else P; [self.sweep([a, b], profile, mat, normal_, False, smooth, solid, scale, shut, wall) for a, b in zip(Q, Q[1:])]        # a corner that crosses itself: every piece alone
    @staticmethod
    def _turn(p): return -1 if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, [*p[1:], p[0]])) < 0 else 1
    @staticmethod
    def on(f, s, d, z): x, y, ux, uy = f; return (x + ux * s - uy * d, y + uy * s + ux * d, z)
    def plate(self, f, poly, d0, d1, mat, side=None, solid=False, turn=0, at=None, scale=1., fit=None, wall=False):
        """poly in (s, z). fit = (width, height): one picture covers this much"""
        x, y, ux, uy = f; side = side or mat; M = list(dict.fromkeys([mat, side, NODRAW] if wall else [mat, side])); n = (-uy, ux, 0); w_, h_ = fit or self.units(mat); a0 = at or (0, 0); q = 1 / scale
        front = ((-ux * q, -uy * q, 0, (x * ux + y * uy + a0[0]) * q), (0, 0, -q, a0[1] * q), w_, h_)        # seen from the room, s runs to the left
        if turn: u, v, *_ = front; front = (v, u, w_, h_)
        P = lambda c, d: self.on(f, c[0], d, c[1])
        def faces(p):
            p = shapely.geometry.polygon.orient(p); F = []
            for w in pieces(p): F += [(n, [P(c, d1) for c in w], 0, front), (tuple(-v for v in n), [P(c, d0) for c in w], M.index(NODRAW if wall else side), front)]
            for ring in (p.exterior, *p.interiors):
                c = list(ring.coords)
                for a, b in zip(c, c[1:]): w = [P(a, d0), P(b, d0), P(b, d1), P(a, d1)]; t = (b[1] - a[1], -(b[0] - a[0])); nn = unit((ux * t[0], uy * t[0], t[1])); F.append((nn, w, M.index(side), self.uv(nn, side, w[0])))
            return F
        for p in polys(shapely.set_precision(as_poly(poly), .05)):
            p = p.simplify(.02)
            try: self.mesh(faces(p), M, solid); continue
            except ValueError: pass
            try: [self.mesh(faces(q.simplify(.05)), M, solid) for q in polys(shapely.set_precision(p.buffer(.3, join_style=2).buffer(-.3, join_style=2), .1))]; continue        # corners that almost touch: closed
            except ValueError: self.apart(p, faces, M, solid)
    def apart(self, p, faces, M, solid):
        """a shape with corners that touch each other: ONE mesh of convex pieces with a hair (.04) between them"""
        F = []
        for w in pieces(shapely.geometry.polygon.orient(p)): q = Polygon(w).buffer(-.02, join_style=2); F += faces(q) if q.geom_type == "Polygon" and q.area > .05 else []
        try: self.mesh(F, M, solid) if F else None
        except ValueError: self.failed = getattr(self, "failed", 0) + 1; print("PROBLEM the kit can not build a shape at", [round(v) for v in F[0][1][0]])
    def arch(self, f, a, b, spring, top, mat, d0=-16, d1=0, n=14, side=None):
        """the opening from a to b is square up to top: now it is round above the height spring"""
        m, r, h = (a + b) / 2, (b - a) / 2, top - spring - 1.5; curve = [(m - r * math.cos(math.pi * i / n), spring + h * math.sin(math.pi * i / n)) for i in range(n + 1)]; self.plate(f, Polygon([*curve, (b, top + .2), (a, top + .2)]), d0, d1, mat, side); return curve
    def lathe(self, x, y, z, rows, mat, n=16, smooth=.6, solid=False, squash=1., yaw=0, scale=1.):
        """rows = [(radius, height above z), ...] from the bottom up. Radius 0 only at the ends"""
        w_, h_ = self.units(mat); rows = [tuple(r) for i, r in enumerate(rows) if i == 0 or math.dist(r, rows[i - 1]) > .02]; ca, sa = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); A = [2 * math.pi * i / n for i in range(n)]
        def P(r, h, i): u, v = r * math.cos(A[i % n]), r * math.sin(A[i % n]) * squash; return (x + u * ca - v * sa, y + u * sa + v * ca, z + h)
        F = []; big = max(r for r, _ in rows); rep = max(1, round(2 * math.pi * big / w_ / scale)); run = 0
        for (r, h), (s, q) in zip(rows, rows[1:]):
            l = math.dist((r, h), (s, q))
            for i in range(n):
                w = [P(r, h, i), P(r, h, i + 1), P(s, q, i + 1), P(s, q, i)]; w = [p for j, p in enumerate(w) if all(math.dist(p, o) > .015 for o in w[:j])]
                if len(w) < 3: continue
                a = (A[i] + math.pi / n); nn = unit((math.cos(a) * (q - h) + 0, math.sin(a) * (q - h), -(s - r))) if squash == 1 and not yaw else unit(cross(tuple(d - c for c, d in zip(w[0], w[1])), tuple(d - c for c, d in zip(w[0], w[-1])))); t = (-math.sin(a) * ca - math.cos(a) * sa, -math.sin(a) * sa + math.cos(a) * ca, 0); side = 2 * max(r, s) * math.sin(math.pi / n) * (1 if squash == 1 else (1 + squash) / 2); q_ = rep * w_ / n / max(side, .01); m = ((w[0][0] + w[1][0]) / 2, (w[0][1] + w[1][1]) / 2, w[0][2]); v = cross(t, nn); v = tuple(-c for c in v) if v[2] > 0 or (abs(v[2]) < .01 and dot(v, (math.cos(a), math.sin(a), 0)) < 0) else v
                F.append((nn, w, 0, ((*[c * q_ for c in t], -dot(t, m) * q_ + (i + .5) * rep * w_ / n), (*v, -dot(v, w[0]) - run), w_, h_)))
            run += l
        if rows[0][0] > .02: F.append(((0, 0, -1), [P(*rows[0], i) for i in range(n)], 0, self.uv((0, 0, -1), mat)))
        if rows[-1][0] > .02: F.append(((0, 0, 1), [P(*rows[-1], i) for i in range(n)], 0, self.uv((0, 0, 1), mat)))
        return self.mesh(F, [mat], solid, smooth)
    def cyl(self, x, y, z0, z1, r, mat, n=16, bevel=0, solid=False, r2=None): r2 = r if r2 is None else r2; return self.lathe(x, y, z0, [(r - bevel, 0), (r, bevel), (r2, z1 - z0 - bevel), (r2 - bevel, z1 - z0)] if bevel else [(r, 0), (r2, z1 - z0)], mat, n, solid=solid)
    def ball(self, x, y, z, r, mat, n=14, rows=8, squash=1.): return self.lathe(x, y, z, [(r * math.sin(math.pi * i / rows) if 0 < i < rows else 0, -r * math.cos(math.pi * i / rows) * squash) for i in range(rows + 1)], mat, n)
    def tube(self, points, r, mat, n=8, closed=False, smooth=.6, solid=False):
        P = [np.array(p, float) for p in points]; k = len(P); rs = list(r) if isinstance(r, (list, tuple)) else [r] * k; w_, h_ = self.units(mat); nrm = lambda v: v / (np.linalg.norm(v) or 1)
        T = [nrm((P[(i + 1) % k] if closed or i + 1 < k else P[i]) - (P[i - 1] if closed or i else P[i])) for i in range(k)]; u = nrm(np.cross(T[0], (0, 0, 1) if abs(T[0][2]) < .9 else (1, 0, 0))); U = [u]
        for a, b in zip(T, T[1:]): u = nrm(U[-1] - b * U[-1].dot(b)); U.append(u)
        twist = 0
        if closed: e = nrm(U[-1] - T[0] * U[-1].dot(T[0])); twist = math.atan2(T[0].dot(np.cross(U[0], e)), U[0].dot(e))
        L = [[tuple(p + q * (math.cos(a) * u + math.sin(a) * np.cross(t, u))) for j in range(n) for a in [2 * math.pi * j / n - twist * i / k]] for i, (p, t, u, q) in enumerate(zip(P, T, U, rs))]; F = []; run = 0
        for i in range(k if closed else k - 1):
            a, b = L[i], L[(i + 1) % k]; d = P[(i + 1) % k] - P[i]; l = float(np.linalg.norm(d)); d = d / l
            for j in range(n):
                e = (j + 1) % n
                for w in (([a[j], a[e], b[e]], [a[j], b[e], b[j]]) if closed or k > 2 else ([a[j], a[e], b[e], b[j]],)):
                    nn = unit(cross(tuple(y - x for x, y in zip(w[0], w[1])), tuple(y - x for x, y in zip(w[0], w[2])))); m = np.mean(w, 0) - (P[i] + d * float((np.mean(w, 0) - P[i]).dot(d))); nn = tuple(-x for x in nn) if dot(nn, m) < 0 else nn; v = unit(cross(d, nn)); F.append((nn, w, 0, ((*map(float, d), -float(d.dot(P[i])) + run), (*v, -dot(v, a[j]) + j * 2 * math.pi * rs[i] / n), w_, h_)))
            run += l
        if not closed: F += [(tuple(map(float, -T[0])), L[0], 0, self.uv(tuple(map(float, -T[0])), mat)), (tuple(map(float, T[-1])), L[-1], 0, self.uv(tuple(map(float, T[-1])), mat))]
        return self.mesh(F, [mat], solid, smooth)
    def many(self, boxes, mat, solid=False):
        """many small square bars as ONE mesh (balusters, slats, bottles): [(lo, hi), ...]. They must not touch each other"""
        from meshgen import box; F = [(n, p, 0, self.uv(n, mat, lo)) for lo, hi in boxes for n, p, _ in box(lo, hi)]; return self.mesh(F, [mat], "none") if F else None
    # ---------------------------------------------------------------- bigger parts
    def rail(self, points, mat="brass", h=36, kind="brass", step=7, base=None, cap=None, posts=True):
        """points = the way along the floor or the steps (x, y, z). brass/iron: round hand rail, thin bars, posts at the corners. stone: a balustrade"""
        P = [tuple(map(float, p)) for p in points]; up = lambda p, q: (p[0], p[1], p[2] + q)
        if kind == "stone":
            base, cap = base or mat, cap or mat; self.sweep([up(p, 0) for p in P], [(-6, 0), (6, 0), (6, 4), (5, 5), (-5, 5), (-6, 4)], base); self.sweep([up(p, h - 5) for p in P], [(-5, 0), (5, 0), (6.5, 1.5), (6.5, 4), (5.5, 5), (-5.5, 5), (-6.5, 4), (-6.5, 1.5)], cap)
            for p in P: self.box((p[0] - 7, p[1] - 7, p[2]), (p[0] + 7, p[1] + 7, p[2] + h + 1), mat, 1); self.ball(p[0], p[1], p[2] + h + 5, 5.5, mat, 12, 6)
        else: self.tube([up(p, h) for p in P], 1.5, cap or ("walnut" if kind == "wood" else mat), 10); self.tube([up(p, 4) for p in P], .6, mat, 6)
        for a, b in zip(P, P[1:]):
            l = math.dist(a[:2], b[:2]); n = max(1, round(l / (13 if kind == "stone" else step))); at = lambda t: tuple(x + (y - x) * t for x, y in zip(a, b))
            if kind == "stone": [self.lathe(*at((i + .5) / n), [(3.2, 4.8), (3.2, 7), (1.8, 9), (3.6, 14), (3.2, 18), (1.7, 24), (1.7, 27), (3, 29), (3, h - 4.8)], mat, 10) for i in range(n)]
            else:
                B = []
                for i in range(1, n): p = at(i / n); B.append(((p[0] - .35, p[1] - .35, p[2] + 4.2), (p[0] + .35, p[1] + .35, p[2] + h - 1)))
                self.many(B, mat)
        if posts and kind != "stone": [(self.lathe(*p, [(2.6, 0), (2.6, 1.5), (1.5, 3), (1.3, h - 2), (1.9, h), (1.9, h + 2)], mat, 10), self.ball(p[0], p[1], p[2] + h + 4, 2.5, mat, 10, 6)) for p in (P if len(P) < 30 else P[:1] + P[-1:])]
    def column(self, x, y, z0, z1, r, mat="marble", foot=None, top=None, n=20, flutes=False):
        h = z1 - z0; foot, top = foot or mat, top or mat; k = r / 13; self.box((x - r * 1.5, y - r * 1.5, z0), (x + r * 1.5, y + r * 1.5, z0 + 7 * k), foot, .8 * k); self.lathe(x, y, z0 + 7 * k, [(r * 1.4, 0), *[(r * 1.28 + 2.2 * k * math.cos(a), 2.4 * k + 2.2 * k * math.sin(a)) for a in (-.8, 0, .8)], (r * 1.15, 5.5 * k), (r * 1.05, 8 * k)], foot, n)
        self.lathe(x, y, z0 + 15 * k, [(r, 0), (r, h * .3), (r * .97, h * .55), (r * .88, h - 42 * k)], mat, n); b = z1 - 27 * k; self.lathe(x, y, b, [(r * .88, 0), (r, 1 * k), (r, 3 * k), (r * .9, 4 * k), (r * .92, 8 * k), (r * 1.05, 13 * k), (r * 1.35, 18 * k), (r * 1.4, 20 * k)], top, n); self.box((x - r * 1.5, y - r * 1.5, z1 - 7 * k), (x + r * 1.5, y + r * 1.5, z1 - .1), top, .8 * k)
    def stairs_carpet(self, a, u, w, z0, z1, mat, tread=14, inset=14, step="marble", rods="brass"):
        """stone steps with a carpet in the middle over the gray steps of gray.stair(a, u, w, z0, z1): the same numbers as there"""
        n = math.ceil(abs(z1 - z0) / 8); h = (z1 - z0) / n; n -= z1 < z0; l = (-u[1], u[0]); P = lambda i, d, z: (a[0] + u[0] * i + l[0] * d, a[1] + u[1] * i + l[1] * d, z); s = 1 if w > 0 else -1; f = (a[0], a[1], u[0], u[1])
        for i in range(n):
            t = z0 + h * (i + 1); i0 = tread * i; q = -.6 if h > 0 else .6
            for d0, d1, m, e in ((0, w, step, .5), (s * inset, w - s * inset, mat, .9)):
                X = [P(i0 + q * e * 2, d0, 0), P(i0 + tread + (0 if h > 0 else 1.2 * e), d1, 0)]; lo = [min(p[j] for p in X) for j in (0, 1)]; hi = [max(p[j] for p in X) for j in (0, 1)]
                if abs(u[0]) in (0, 1): self.box((*lo, t - abs(h) + .1), (*hi, t + e), m, .25)
                else: c = [P(i0 - 1.2 * e, d0, 0), P(i0 + tread, d0, 0), P(i0 + tread, d1, 0), P(i0 - 1.2 * e, d1, 0)]; self.slab(Polygon([p[:2] for p in c]), t - abs(h) + .1, t + e, m)
            if rods and h > 0: p, q_ = P(i0 - 1.6, s * (inset - 2), t - abs(h) + 1.6), P(i0 - 1.6, w - s * (inset - 2), t - abs(h) + 1.6); self.tube([p, q_], .4, rods, 6)
    def rock(self, points, z0, z1, mat, deep=40, cell=60, seed=1, closed=False, solid=False, out=0, smooth=.5, top=True):
        """a rough face along points (x, y), the open side is on the LEFT. deep = how far it can come out, out = at least so far. It touches the flat wall behind it"""
        P = [np.array(p[:2], float) for p in points]; P = P + [P[0]] if closed else P; S = [P[0]]
        for a, b in zip(P, P[1:]): n = max(1, round(np.linalg.norm(b - a) / cell)); S += [a + (b - a) * i / n for i in range(1, n + 1)]
        S = S[:-1] if closed else S; n = len(S); m = max(1, round((z1 - z0) / cell)); D = [S[(i + 1) % n if closed else min(i + 1, n - 1)] - S[i - 1 if closed else max(i - 1, 0)] for i in range(n)]; L = [np.array((-d[1], d[0])) / (np.linalg.norm(d) or 1) for d in D]; R = np.random.default_rng(seed); big = R.random((m // 3 + 3, n // 3 + 3)); small = R.random((m + 1, n)); G = []
        for j in range(m + 1):
            row = []
            for i in range(n): a, b = j / 3, i / 3; y, x = int(a), int(b); fy, fx = a - y, b - x; x1 = (x + 1) if not closed or i < n - 3 else 0; v = (big[y, x] * (1 - fx) + big[y, x1] * fx) * (1 - fy) + (big[y + 1, x] * (1 - fx) + big[y + 1, x1] * fx) * fy; d = out + deep * (.68 * v + .32 * small[j, i]) * (1 if 0 < j < m or not top else .8); p = S[i] + L[i] * max(.5, d); row.append((float(p[0]), float(p[1]), z0 + (z1 - z0) * j / m + (0 if j in (0, m) else float(small[j, (i + 5) % n] - .5) * cell * .5)))
            G.append(row)
        B = [[(float(s[0]), float(s[1]), z) for s in S] for z in (z0, z1)]; F = []; N = n if closed else n - 1; M = [mat, NODRAW]; w_, h_ = self.units(mat)
        for i in range(N):
            e = (i + 1) % n; d = unit((*(S[e] - S[i]), 0)); nn = (-d[1], d[0], 0)
            for j in range(m):
                q = [G[j][i], G[j][e], G[j + 1][e], G[j + 1][i]]
                for t in (([q[0], q[1], q[2]], [q[0], q[2], q[3]]) if (i + j) % 2 else ([q[0], q[1], q[3]], [q[1], q[2], q[3]])): v = unit(cross(tuple(y - x for x, y in zip(t[0], t[1])), tuple(y - x for x, y in zip(t[0], t[2])))); v = tuple(-x for x in v) if dot(v, nn) < 0 else v; F.append((v, t, 0, ((*d, -dot(d, (*S[i], 0)) + i * cell), (0, 0, -1, 0), w_, h_)))
            F.append((tuple(-x for x in nn), [B[0][i], B[0][e], B[1][e], B[1][i]], 1)); F.append(((0, 0, -1), [B[0][i], B[0][e], G[0][e]], 1)); F.append(((0, 0, -1), [B[0][i], G[0][e], G[0][i]], 1)); F.append(((0, 0, 1), [B[1][i], B[1][e], G[m][e]], 0 if top else 1)); F.append(((0, 0, 1), [B[1][i], G[m][e], G[m][i]], 0 if top else 1))
        if not closed:
            for i, s in ((0, -1), (n - 1, 1)): d = unit((*D[i], 0)); F += [(tuple(s * x for x in d), [(B[0][i] if j == 0 else B[1][i]), G[j][i], G[j + 1][i]] if j < m - 1 or m == 1 and False else [B[1][i], G[j][i], G[j + 1][i]], 0) for j in range(1, m)]; F.append((tuple(s * x for x in d), [B[0][i], G[0][i], G[1][i], B[1][i]] if False else [B[0][i], G[0][i], G[1][i]], 0)); F.append((tuple(s * x for x in d), [B[0][i], G[1][i], B[1][i]], 0))
        try: return self.mesh(F, M, "default" if solid else "none", smooth, .005)
        except ValueError as e: print("rock:", e, "at", points[0]); return None
    def hills(self, x0, y0, x1, y1, cell, height, mat, inside=None, bottom=None, solid=False, smooth=.5):
        """a landscape: height(x, y) for every corner of a grid. inside = polygon, only the squares in it"""
        nx, ny = max(1, round((x1 - x0) / cell)), max(1, round((y1 - y0) / cell)); X = [x0 + (x1 - x0) * i / nx for i in range(nx + 1)]; Y = [y0 + (y1 - y0) * i / ny for i in range(ny + 1)]; Z = {(i, j): float(height(X[i], Y[j])) for i in range(nx + 1) for j in range(ny + 1)}; low = (min(Z.values()) - 30) if bottom is None else bottom; w_, h_ = self.units(mat); uv = ((1, 0, 0, 0), (0, -1, 0, 0), w_, h_)
        keep = {(i, j) for i in range(nx) for j in range(ny) if inside is None or inside.contains(Point((X[i] + X[i + 1]) / 2, (Y[j] + Y[j + 1]) / 2))}; size = 24
        for a in range(0, nx, size):
            for b in range(0, ny, size):
                C = {(i, j) for i, j in keep if a <= i < a + size and b <= j < b + size}; F = []
                if not C: continue
                P = lambda i, j: (X[i], Y[j], Z[i, j]); Q = lambda i, j: (X[i], Y[j], low)
                for i, j in C:
                    c = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]; T = ((0, 1, 2), (0, 2, 3)) if (i + j) % 2 else ((0, 1, 3), (1, 2, 3))
                    for t in T: w = [P(*c[x]) for x in t]; v = unit(cross(tuple(y - x for x, y in zip(w[0], w[1])), tuple(y - x for x, y in zip(w[0], w[2])))); F += [(v, w, 0, uv), ((0, 0, -1), [Q(*c[x]) for x in t], 1)]
                    for (p, q), o, n in ((((i, j), (i + 1, j)), (i, j - 1), (0, -1, 0)), (((i + 1, j), (i + 1, j + 1)), (i + 1, j), (1, 0, 0)), (((i + 1, j + 1), (i, j + 1)), (i, j + 1), (0, 1, 0)), (((i, j + 1), (i, j)), (i - 1, j), (-1, 0, 0))):
                        if o not in C: F.append((n, [Q(*p), Q(*q), P(*q), P(*p)], 1 if o in keep else 0))
                try: self.mesh(F, [mat, NODRAW], "default" if solid else "none", smooth, .005)
                except ValueError:        # squares that touch in one corner
                    for c in C: self.hills(X[c[0]], Y[c[1]], X[c[0] + 1], Y[c[1] + 1], cell * 9, lambda x, y: Z[min(range(nx + 1), key=lambda i: abs(X[i] - x)), min(range(ny + 1), key=lambda i: abs(Y[i] - y))], mat, None, low, solid, smooth)
    # ---------------------------------------------------------------- things
    def prop(self, name, x, y, z=0, yaw=0, size=1., solid=None, tint="255 255 255", tilt=(0, 0), probed=None):
        """solid None = when the model has its own collision. probed = light from the probes instead of the lightmap: for small things and plants (default: everything smaller than 30)"""
        if self.far([(x - 200, y - 200, z - 200), (x + 200, y + 200, z + 500)]): return None
        q = self.lib.get(name); path = q["model"] if q else name if name.startswith(("models/", "weapons/")) else f"models/{name}"; path = path if path.endswith(".vmdl") else path + ".vmdl"
        if not q and "/" not in name: raise KeyError(f"no model {name!r}. Do you mean {difflib.get_close_matches(name, self.lib, 4)}?")
        big = max(b - a for a, b in zip(q["lo"], q["hi"])) * size if q else 999; T = q["tris"] if q else 0
        if PLANT.search(path) or T > 1000 and big < 170 or T > 400 and big < 100: probed = True        # thousands of leaves and round legs fill the lightmap ("Too many charts"), see count_light.py
        if probed is None: probed = big < 30
        i = self.g.prop(path, (x, y, z), yaw, size, tilt, tint, probed); s = bool(q and q.get("hulls")) if solid is None else solid; self.made.append((name, q["tris"] if q else 0)); self.counts[self.area + " props"] = self.counts.get(self.area + " props", 0) + 1
        self.owner[i] = self.area
        if s: self.g_set(i, "solid", 6)
        return i
    def g_set(self, i, key, value): import common; common.setp(self.g.E, self.g.E[i], key, value)
    def lamp(self, x, y, z, lumens=400, reach=500, color="255 230 200"): 
        if self.far([(x - reach, y - reach, z - reach), (x + reach, y + reach, z + reach)]): return None
        i = self.g.lamp((x, y, z), lumens, reach, color); self.owner[i] = self.area; return i
    def text(self, words, x, y, z, face, size=40, color="214 172 96 255", name=""):
        """size = about the height of the letters times 1.4. They stand 1 in front of the wall when you give the place of the wall + 1"""
        
        if self.far([(x, y, z)]): return None
        i = self.g.text(words, (x, y, z), face, .4 * max(1, size / 150), color, name, min(size, 150)); self.owner[i] = self.area; return i
    def hide(self, x0, y0, x1, y1, z0=-9e9, z1=9e9, mats=None, clip=True, poly=None): self.hidden.append((poly if poly is not None else rect(x0, y0, x1, y1), z0, z1, mats, clip))
    def hide_text(self, *words): self.hidden_text += words
    # ---------------------------------------------------------------- walls
    def space(self, name): return next(q for q in self.gray.SPACE if q["n"] == name)
    def walls(self, name): import house; q = self.space(name); return house.elevation(self.gray, house.inner(self.gray, q), q["z"], q["top"], q)
