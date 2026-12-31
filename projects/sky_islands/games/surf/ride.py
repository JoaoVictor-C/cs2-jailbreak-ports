"""Surf courses that are made by riding them. Every ramp is ONE straight prism, between two ramps is air: no joints, so no dead stops there (docs/7). A rider with the movement rules of the engine (gravity 800, 30 units of air speed a tick, sliding along a face) leaves a ramp, and the next one is put exactly where he comes down.
    python ride.py      times, speeds, and how many of 200 clumsy riders arrive"""
import math, random
G, DT, BODY = 800., 1 / 64, 16.
dot = lambda a, b: sum(x * y for x, y in zip(a, b))
class Ramp:
    def __init__(self, r0, yaw, side, L, grade, W, H):
        c, s = math.cos(yaw), math.sin(yaw); self.r0, self.yaw, self.side, self.L, self.grade, self.W, self.H = r0, yaw, side, L, grade, W, H; self.a, self.l = (c, s, -grade), (-s * side, c * side, 0)      # along, to the side where he rides
        n = (self.l[0] * H + c * grade * W, self.l[1] * H + s * grade * W, W); k = math.sqrt(dot(n, n)); self.n = tuple(q / k for q in n); self.off = BODY * (abs(self.n[0]) + abs(self.n[1]))
    def local(self, p): d = [p[i] - self.r0[i] for i in range(3)]; t = d[0] * self.a[0] + d[1] * self.a[1]; return t, d[0] * self.l[0] + d[1] * self.l[1], d[2] + self.grade * t       # along, sideways, over the ridge
    def height(self, p): return dot(self.n, [p[i] - self.r0[i] for i in range(3)]) - self.off
    def corners(self):
        out = []
        for t in (0, self.L):
            q = [self.r0[0] + self.a[0] * t, self.r0[1] + self.a[1] * t, self.r0[2] - self.grade * t]; out += [tuple(q), *((q[0] + k * self.l[0] * self.W, q[1] + k * self.l[1] * self.W, q[2] - self.H) for k in (1, -1))]
        return out
def ride(ramps, pos, vel, seed=None, clumsy=0., more=None, path=None, goal=None):
    """rides over the ramps. more(p, v, i) = gives the next ramp when he leaves the last one. Returns (parts done, seconds)"""
    R = random.Random(seed); err = lambda s: R.gauss(0, s) * clumsy if clumsy else 0.; p, v, i, t, on, air = list(pos), list(vel), 0, 0., False, 0; aim = .45 + err(.12); late = abs(err(.12))
    while t < 120:
        if i >= len(ramps): r = None
        else: r = ramps[i]
        v[2] -= G * DT / 2
        if r:
            a, u, over = r.local(p)
            if on:       # hold the height on the ramp: press into it when he is too low
                if u > aim * r.W: k = 30 + v[0] * r.l[0] + v[1] * r.l[1]; k > 0 and [v.__setitem__(j, v[j] - r.l[j] * k) for j in (0, 1)]
            elif air > late:      # in the air: turn towards the place where he wants to land, not faster than a hand can do it
                want = [r.r0[j] + r.a[j] * max(140, a + 60) + r.l[j] * aim * r.W - p[j] for j in (0, 1)]; now_, to = math.atan2(v[1], v[0]), math.atan2(want[1], want[0]); d = (to - now_ + math.pi) % (2 * math.pi) - math.pi; d = max(-1.25 * DT, min(1.25 * DT, d)); sp = math.hypot(v[0], v[1]); v[0], v[1] = sp * math.cos(now_ + d), sp * math.sin(now_ + d)
        p = [p[j] + v[j] * DT for j in range(3)]; v[2] -= G * DT / 2; t += DT; air += DT
        if r:
            a, u, over = r.local(p); q = r.height(p)
            if 0 < a + BODY and a - BODY < r.L and -BODY < u < r.W + BODY and -60 < q <= 0: p = [p[j] - r.n[j] * q for j in range(3)]; k = dot(v, r.n); k < 0 and [v.__setitem__(j, v[j] - r.n[j] * k) for j in range(3)]; on = True
            elif on and a - BODY >= r.L: i += 1; on = False; air = 0; aim = .45 + err(.12); late = abs(err(.12)); more and i == len(ramps) and more(p, v, i)
            elif over < -r.H - 300 or a > r.L + 300: return i, t
            elif on and not -BODY < u < r.W + BODY: return i, t
        elif goal and p[2] <= goal[2]: return (i + 1 if math.hypot(p[0] - goal[0], p[1] - goal[1]) < goal[3] else i), t
        elif not goal: return i, t
        if path is not None: path.append((i, on, *(round(x, 1) for x in p), *(round(x, 1) for x in v)))
    return i, t
def fly(p, v, turn, seconds):
    """a flight with a turn, spread over the first two thirds of it"""
    p, v = list(p), list(v); n = int(seconds / DT); m = max(1, int(n * .66))
    for k in range(n):
        v[2] -= G * DT / 2; w = math.atan2(v[1], v[0]) + (turn / m if k < m else 0); s = math.hypot(v[0], v[1]); v[0], v[1] = s * math.cos(w), s * math.sin(w); p = [p[j] + v[j] * DT for j in range(3)]; v[2] -= G * DT / 2
    return p, v
def under(p, v, side, L, grade, W, H, u=.45, first=130):
    """the ramp that he touches now, `first` units behind its beginning"""
    yaw = math.atan2(v[1], v[0]); r = Ramp((0, 0, 0), yaw, side, L, grade, W, H); q = [p[j] - r.a[j] * first - r.l[j] * u * W for j in (0, 1)]; z = p[2] - (r.off - r.n[0] * (p[0] - q[0]) - r.n[1] * (p[1] - q[1])) / r.n[2]; return Ramp((q[0], q[1], z), yaw, side, L, grade, W, H)
def make(start, turns, sides, L, grade, W, H, air, most):
    """start = (x, y) of the edge, he walks to the north. most = as fast as he should get: near it the ramps get flat, over it they rise"""
    ramps = []; pos, vel = (start[0], start[1], 0.), (0., 250., 0.)
    def more(p, v, i):
        if i < len(turns): ramps.append(under(*fly(p, v, math.radians(turns[i]), air[i % len(air)]), sides[i % len(sides)], L[i % len(L)], max(-.1, min(grade, grade * 5 * (most - math.hypot(v[0], v[1])) / most)), W, H))
    more(pos, vel, 0); ride(ramps, pos, vel, more=more); end = []; ride(ramps, pos, vel, more=lambda p, v, i: i == len(turns) and end.append(fly(p, v, 0, .7)[0])); x, y, z = end[0]; goal = (x, y, z, 620); path = []; done, sec = ride(ramps, pos, vel, path=path, goal=goal); assert done == len(ramps) + 1, (done, len(ramps)); return dict(ramps=ramps, goal=goal, path=path, seconds=sec, start=(pos, vel))
def inside(r, p, room):
    a, u, over = r.local(p); return -room < a < r.L + room and -r.H - room < over < room * .3 and abs(u) < r.W * min(1, max(0, -over / r.H)) + room
COURSES = dict(easy=lambda: make((-560, -200), [0, 0] + [20] * 13, [1], [1000, 1150], .15, 240, 290, [.38, .42], 900), medium=lambda: make((0, -200), [0, 0, 0] + [-22] * 14, [1, 1, -1, -1], [900, 1050, 850], .17, 215, 262, [.42, .48], 1100), hard=lambda: make((560, -200), [0, -20] + [-30, -30, 20, -34] * 4, [-1, 1], [800, 950, 700], .2, 180, 225, [.5, .56], 1300))
def every():
    C = {k: f() for k, f in COURSES.items()}; bad = []; box_ = lambda p: abs(p[0]) < 900 and -1000 < p[1] < -230 and -1100 < p[2] < 200
    for k, c in C.items():
        for i, on, *q in c["path"]:
            if box_(q): bad.append((k, i, "terrace"))
            for k2, c2 in C.items():
                bad += [(k, i, k2, j) for j, r in enumerate(c2["ramps"]) if (k2 != k or j not in (i - 1, i)) and (inside(r, q[:3], 50) or inside(r, (q[0], q[1], q[2] + 72), 50))]; x, y, z, rad = c2["goal"]
                if k2 != k and math.hypot(q[0] - x, q[1] - y) < rad + 80 and -300 < q[2] - z < 100: bad.append((k, i, k2, "goal"))
    return C, sorted(set(bad), key=str)
def clumsy(c, n=200, much=1.): got = [ride(c["ramps"], *c["start"], seed=s, clumsy=much, goal=c["goal"])[0] for s in range(n)]; return got
if __name__ == "__main__":
    C, bad = every()
    for k, c in C.items():
        v = [math.hypot(*q[5:7]) for q in c["path"]]; P = [q[2:5] for q in c["path"]]; N = len(c["ramps"]) + 1; print(f"{k}: {len(c['ramps'])} ramps, {c['seconds']:.1f} s, speed {min(v):.0f} to {max(v):.0f}, x {min(p[0] for p in P):.0f}..{max(p[0] for p in P):.0f} y {min(p[1] for p in P):.0f}..{max(p[1] for p in P):.0f} z {min(p[2] for p in P):.0f}")
        for m in (.5, 1, 1.5): got = clumsy(c, much=m); print(f"   clumsy x{m}: {sum(q == N for q in got) / 2:.0f} % arrive in one go, on average {sum(got) / len(got):.1f} of {N} parts")
    print("in the way:", bad or "nothing")
