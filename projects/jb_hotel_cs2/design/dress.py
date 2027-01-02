"""Dresses plain walls of the hotel: wood panels, rail, wallpaper, picture rail, cornice, windows, door frames. Used by room.py (test room), later by the whole house.
Every shape is real where the light needs an edge (skirting, rails, cornice) and only a picture where it is flat (panels)."""
import math
from meshgen import normal
from surfaces import ROWS
H = lambda n: f"materials/hotel/w_{n}.vmat"
TRIM, PAPER, PLASTER, BRASS, NODRAW = H("trim"), H("wallpaper"), H("plaster"), H("brass"), "materials/tools/toolsnodraw.vmat"
SKIRT, PANEL, RAIL, PICTURE = 10, 48, 6, 212        # heights: skirting 0 - 10, panel 10 - 58, rail 58 - 64, paper 64 - 212, above it plaster
dot = lambda a, b: sum(x * y for x, y in zip(a, b))
def plate(g, f, a, b, z0, z1, mat, uv, deep=16, physics="convex_single", front=0):
    """a piece of wall. f = (corner x, y, direction along the wall ux, uy), the room is on the left side of this direction... out = (-uy, ux). uv = texture of the front"""
    x, y, ux, uy = f; ox, oy = -uy, ux; P = lambda s, d, z: (x + ux * s + ox * d, y + uy * s + oy * d, z); c = [(a, front), (b, front), (b, -deep), (a, -deep)]; F = []
    for i in range(4): (s, d), (t, e) = c[i], c[(i + 1) % 4]; w = [P(s, d, z0), P(t, e, z0), P(t, e, z1), P(s, d, z1)]; n = (ox, oy, 0) if i == 0 else (-ox, -oy, 0) if i == 2 else (ux, uy, 0) if i == 1 else (-ux, -uy, 0); F.append((n, w, 0, uv) if i == 0 else (n, w, 1))
    F.append(((0, 0, 1), [P(s, d, z1) for s, d in c], 1)); F.append(((0, 0, -1), [P(s, d, z0) for s, d in c], 1)); return g.b.link(g.b.mesh(F, [mat, PLASTER if physics != "none" else mat], physics))
def along(f, s0, z0, row=None, w=128, h=128, shift=0):
    """texture axes of a wall: u to the right for somebody in the room, v down. row = name of the strip in the trim picture"""
    x, y, ux, uy = f; r = (-ux, -uy, 0); t = ROWS[row][0] if row else 0; return ((*r, x * ux + y * uy + s0 + shift), (0, 0, -1, z0 - t), w, h)
def sweep(g, f, a, b, profile, mat=TRIM, row="plain", ends=(1, 1), smooth=.8, scale=1., start=2, physics="none"):
    """a profile [(out, z), ...] pulled along a wall. ends: 1 = inner corner of the room (cut at 45 degrees), 0 = straight, -1 = outer corner"""
    x, y, ux, uy = f; ox, oy = -uy, ux; P = lambda s, d, z: (x + ux * s + ox * d, y + uy * s + oy * d, z); L = lambda d: a + ends[0] * d; R = lambda d: b - ends[1] * d; t = ROWS[row][0] + start; F = []; pts = list(profile); l = 0
    for (d, z), (e, q) in zip(pts, pts[1:]):
        m = math.dist((d, z), (e, q)); v = ((e - d) / m, (q - z) / m); n3 = (ox * v[1], oy * v[1], -v[0]); dir3 = (ox * v[0], oy * v[0], v[1]); w = [P(L(d), d, z), P(R(d), d, z), P(R(e), e, q), P(L(e), e, q)]
        F.append((n3, w, 0, ((-ux * scale, -uy * scale, 0, (x * ux + y * uy) * scale), (*[-c * scale for c in dir3], dot(w[0], dir3) * scale - (t + l * scale)), 128, 128))); l += m
    d0, z0 = pts[0]; d1, z1 = pts[-1]; back = [P(L(d0), d0, z0), P(R(d0), d0, z0), P(R(d1), d1, z1), P(L(d1), d1, z1)]; F.append(((-ox, -oy, 0) if abs(d0 - d1) < .01 else normal(back[::-1]), back, 0)); cap = lambda K, n: F.append((n, [P(K(d), d, z) for d, z in pts], 0)); cap(L, (-ux, -uy, 0)); cap(R, (ux, uy, 0)); return g.b.link(g.b.mesh(F, [mat], physics, smooth=smooth, weld=.01))
arc = lambda cx, cz, r, a0, a1, n: [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cz + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
SKIRTING = [(0, 0), (1.9, 0), (1.9, 6.4), (1.5, 6.9), *arc(.7, 7.1, .8, 20, 90, 3), (.5, 9), (.5, 9.7), (0, 9.9)]
CHAIR = [(0, 57.4), (.8, 57.7), (1, 59), *arc(1.1, 60.4, 1, -70, 20, 4), (2.6, 61.4), *arc(2.6, 62.5, .9, -60, 80, 5), (.6, 63.9), (0, 64)]
PICTURERAIL = [(0, 209.6), (.6, 209.8), (1, 210.8), *arc(.9, 212, .9, -60, 90, 4), (0, 213)]
def cornice(top, size=1.0):        # from the wall to the ceiling: bead, hollow, bead, lip
    q = [(0, -13), (.9, -12.8), *arc(.9, -11.6, 1, -70, 60, 4), (1.1, -10.2), *[(1.4 + 7 * (1 - math.cos(math.radians(a))), -9.9 + 7 * math.sin(math.radians(a))) for a in range(0, 91, 15)], (8.4, -2.3), *arc(8.8, -1.4, 1, -60, 50, 4), (10.4, -.5), (10.4, 0), (0, 0)]; return [(d * size, top + z * size) for d, z in q[:-1]] + [(0, top)]
def wall(g, f, length, top, holes=(), ends=(1, 1), skirt_skip=()):
    """one wall of a room with everything on it. holes = [(from, to, low, high)] for doors (low 0) and windows. Returns nothing"""
    cuts = sorted({0, length, *[v for h in holes for v in h[:2]]}); Z = [0, SKIRT, SKIRT + PANEL, 64, PICTURE, top]
    for a, b in zip(cuts, cuts[1:]):
        mid = (a + b) / 2; hole = next((h for h in holes if h[0] <= mid <= h[1]), None); n = max(1, round((b - a) / 56))
        for i, (z0, z1) in enumerate(zip(Z, Z[1:])):
            for lo, hi in ([(z0, z1)] if not hole else [(z0, min(z1, hole[2])), (max(z0, hole[3]), z1)]):
                if hi - lo < .1: continue
                if i == 1: w = 128 * (b - a) / n / 64; plate(g, f, a, b, lo, hi, TRIM, along(f, a, 10, "panel", w))
                elif i in (0, 2): plate(g, f, a, b, lo, hi, TRIM, along(f, 0, 0, "plain"))
                elif i == 3: plate(g, f, a, b, lo, hi, PAPER, along(f, 0, 64))
                else: plate(g, f, a, b, lo, hi, PLASTER, along(f, 0, 0))
    def runs(profile, z, **k):        # a strip along the wall, with gaps where a hole is at this height
        s = 0
        for h in sorted(h for h in holes if h[2] < z < h[3]) + [(length, length, 0, 0)]:
            if h[0] - s > 1: sweep(g, f, s, h[0], profile, ends=(ends[0] if s == 0 else 0, ends[1] if h[0] == length else 0), **k)
            s = h[1]
    runs(SKIRTING, 5); runs(CHAIR, 61); runs(PICTURERAIL, 211.5); sweep(g, f, 0, length, cornice(top), row="cream", ends=ends, start=1)
def block(g, lo, hi, mat=TRIM, row="plain", physics="none", bevel=0, grain=None, scale=1.):
    """a wooden or brass bar with rounded edges, the grain along its longest side"""
    s = [b - a for a, b in zip(lo, hi)]; long = grain if grain is not None else max(range(3), key=lambda i: s[i]); c = [(a + b) / 2 for a, b in zip(lo, hi)]; h = [v / 2 for v in s]; r = min(bevel, min(h) * .8); F = []; t = (ROWS[row][0] + 4) if row else 0
    def face(n, pts): q = [0, 0, 0]; q[long] = scale; a = max((i for i in range(3) if i != long), key=lambda i: 1 - abs(n[i]) + (.1 if i == 2 else 0)); w = [0, 0, 0]; w[a] = -scale; F.append((n, pts, 0, ((*q, c[0] * .7 + c[1] * .3), (*w, lo[a] * scale - t), 128, 128)))
    import itertools
    for a in range(3):
        b, d = (a + 1) % 3, (a + 2) % 3
        for s_ in (-1, 1):
            q = []
            for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1)): p = [0, 0, 0]; p[a] = c[a] + s_ * h[a]; p[b] = c[b] + u * (h[b] - r); p[d] = c[d] + v * (h[d] - r); q.append(tuple(p))
            n = [0, 0, 0]; n[a] = s_; face(n, q)
        if r:
            for u, v in itertools.product((-1, 1), repeat=2):        # the edge along a
                q = []
                for s_, k in ((-1, 0), (1, 0), (1, 1), (-1, 1)): p = [0, 0, 0]; p[a] = c[a] + s_ * (h[a] - r); p[b] = c[b] + u * (h[b] - (r if k else 0)); p[d] = c[d] + v * (h[d] - (0 if k else r)); q.append(tuple(p))
                n = [0, 0, 0]; n[b] = u * .707; n[d] = v * .707; face(n, q)
    if r:
        for sx, sy, sz in itertools.product((-1, 1), repeat=3): S = (sx, sy, sz); q = [tuple(c[i] + S[i] * (h[i] - (0 if i == k else r)) for i in range(3)) for k in range(3)]; face([v * .577 for v in S], q)
    return g.b.link(g.b.mesh(F, [mat], physics, weld=.01))
def frame(g, f, a, b, lo, hi, wide=9, out=2.2, deep=16):
    """case around a door or window: two posts, a head with a small shelf on top, and the inside of the hole"""
    x, y, ux, uy = f; ox, oy = -uy, ux
    def bar(s0, s1, z0, z1, d0, d1, mat=TRIM, row="plain", bevel=.35, grain=None): p = [(x + ux * s + ox * d, y + uy * s + oy * d) for s in (s0, s1) for d in (d0, d1)]; block(g, (min(q[0] for q in p), min(q[1] for q in p), z0), (max(q[0] for q in p), max(q[1] for q in p), z1), mat, row, bevel=bevel, grain=grain)
    for s0, s1, t0, t1 in ((a - wide, a, a - wide + 1.4, a - 2.6), (b, b + wide, b + 2.6, b + wide - 1.4)): bar(s0, s1, lo, hi, -.5, out, grain=2); bar(t0, t1, lo + (12 if lo < 1 else 2), hi - 1.5, 0, out + .7, grain=2)
    if lo < 1: [bar(s - .5, s + wide + .5, 0, 11, -.5, out + 1, grain=2) for s in (a - wide, b)]
    bar(a - wide - .6, b + wide + .6, hi, hi + 8, -.5, out + .3); bar(a - wide - 1.6, b + wide + 1.6, hi + 8, hi + 10, -.5, out + 2, bevel=.8)
    bar(a - .4, a + 1.2, lo, hi, -deep, .2, bevel=.2, grain=2); bar(b - 1.2, b + .4, lo, hi, -deep, .2, bevel=.2, grain=2); bar(a, b, hi - 1.2, hi + .4, -deep, .2, bevel=.2)
    if lo > 1: bar(a - wide - 2, b + wide + 2, lo - 2.2, lo + .6, -deep, out + 3.4, bevel=.8)
    return bar
def window(g, f, a, b, lo, hi, glass):
    bar = frame(g, f, a, b, lo, hi); m = (a + b) / 2; half = lo + (hi - lo) * .62; d = -11
    for z0, z1 in ((lo + .6, lo + 4.6), (hi - 4, hi - 1), (half - 1.6, half + 1.6)): bar(a + 1, b - 1, z0, z1, d, d + 2.6, bevel=.3)
    for s in (a + 1, b - 4): bar(s, s + 3, lo + 4, hi - 3, d, d + 2.6, bevel=.3, grain=2)
    bar(m - 2, m + 2, lo + 4, hi - 3, d, d + 3, bevel=.4, grain=2); [bar(s - .5, s + .5, half + 1, hi - 3, d + .6, d + 2, bevel=.15, grain=2) for s in ((a + m) / 2, (b + m) / 2)]; bar(a + 3, b - 3, lo + (half - lo) * .5 - .5, lo + (half - lo) * .5 + .5, d + .6, d + 2, bevel=.15)
    bar(m + 2.2, m + 3.4, lo + 30, lo + 38, d + 2.8, d + 4, BRASS, None, .3, 2)
def grime(g, f, a, b, wide=14):
    """dark dust on the floor along a wall, thin as paper"""
    x, y, ux, uy = f; ox, oy = -uy, ux; P = lambda s, d, z: (x + ux * s + ox * d, y + uy * s + oy * d, z); d0, d1 = 1.9, 1.9 + wide; c = [(a, d0), (b, d0), (b, d1), (a, d1)]; uv = ((-ux, -uy, 0, x * ux + y * uy), (-ox, -oy, 0, x * ox + y * oy + d1), 128, wide); F = [((0, 0, 1), [P(s, d, .12) for s, d in c], 0, uv), ((0, 0, -1), [P(s, d, .02) for s, d in c], 1)]
    for i in range(4): (s, d), (t, e) = c[i], c[(i + 1) % 4]; w = [P(s, d, .02), P(t, e, .02), P(t, e, .12), P(s, d, .12)]; m = ((s + t) / 2 - (a + b) / 2, (d + e) / 2 - (d0 + d1) / 2); m = (m[0], 0) if abs(m[0]) > 1 and i % 2 else (0, m[1]); F.append(((ux * m[0] + ox * m[1], uy * m[0] + oy * m[1], 0), w, 1))
    return g.b.link(g.b.mesh(F, [H("grime"), NODRAW], "none", weld=.01))
