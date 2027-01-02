"""Layout 3: the spiral (João said yes to a drawing of it, 2026-12-28). Real sizes of jails (layout.py) and games. Checks that nothing overlaps, writes spiral.json and spiral_above.png.
python projects/sky_islands/design/spiral.py, then spiral3d.py in Blender for the 3D pictures"""
import json, math, os
import layout as Y
D = os.path.dirname(os.path.abspath(__file__)); ROAD, WIDE, IN = 3600, 400, 3850        # middle and width of the road around the jails, inner edge of the islands
# name: angle, floor, width, depth, how high its things go (measured from the maps, 2026-12-28)
NEAR = {"STADIUM": (270, 0, 2730, 2470, 735), "COLORS": (14, 0, 1700, 1700, 610), "ROULETTE": (-14, 0, 1650, 1950, 420), "JUMP ROPE": (166, 0, 1700, 1600, 485), "LONGJUMP": (194, 0, 1750, 1970, 490)}
HIGH = {"MAZE": (311.5, 350, 1800, 2310, 280), "GARTIC": (411, 700, 1750, 1915, 700), "LASERS": (450, 1050, 1580, 1830, 280), "SLITHER": (489, 1400, 2310, 2300, 376), "CASINO": (588.5, 1750, 1690, 2220, 420)}
START = 270; LANE = (-900, -1950, 900, 1950, -1000, -430)          # Hide and run in the cave under the plaza: x, y, floor, top
def turn(p, a): c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); return [(x * c - y * s, x * s + y * c) for x, y in p]
def island(a, w, d): return turn([(IN, -w / 2), (IN + d, -w / 2), (IN + d, w / 2), (IN, w / 2)], a)
def road(a):
    """height of the road at an angle: straight lines between the islands, flat in front of each"""
    P = [(START, 0)] + [q for b, z, *_ in HIGH.values() for q in ((b - 7, z), (b + 7, z))]
    for (a0, z0), (a1, z1) in zip(P, P[1:]):
        if a0 <= a <= a1: return z0 + (z1 - z0) * (a - a0) / (a1 - a0)
def parts():
    """name -> (shape from above, lowest, highest)"""
    q = {tuple(map(int, k.split(","))): v for k, v in json.load(open(D + "/layout.json")).items()}; O = {}
    for (s, v), w in q.items():
        for n, p in Y.shapes(s, v, w).items():
            if n in Y.J: b = Y.HIGH if n in Y.BACK.values() else 0; O[n] = (p, b - (860 if n in ("hand", "kraken") else 400), b + 800)
    for n, (a, z, w, d, h) in {**NEAR, **HIGH}.items(): O[n] = (island(a, w, d), z - 300, z + h)
    a = START
    while a < 588: O[f"road{a}"] = (turn([(ROAD - WIDE / 2, -210), (ROAD + WIDE / 2, -210), (ROAD + WIDE / 2, 210), (ROAD - WIDE / 2, 210)], a + 3), road(a) - 60, road(min(a + 6, 595)) + 110); a += 6
    return O
if __name__ == "__main__":
    O = parts(); K = list(O); bad = []; close = []
    for i, a in enumerate(K):
        for b in K[i + 1:]:
            if a[:4] == b[:4] == "road": continue
            (p, l, h), (q, m, k) = O[a], O[b]
            if min(h, k) <= max(l, m): continue
            g = Y.gap(p, q); (bad if g < 0 else close).append((round(g), a, b))
    print("overlaps:", bad, "| closest:", sorted(close)[:4]); arc = lambda a: math.radians(a - START) * ROAD; way = {}
    for n, (a, z, *_) in NEAR.items(): way[n] = IN / 250
    for n, (a, z, *_) in HIGH.items(): way[n] = (ROAD + math.hypot(arc(a), z)) / 250
    print("seconds from the middle, running:", {n: round(v) for n, v in way.items()}); P = [(a, road(a)) for a in range(START, 595)]
    print("steepest part of the road:", round(max(math.degrees(math.atan2(z1 - z0, math.radians(1) * ROAD)) for (_, z0), (_, z1) in zip(P, P[1:]) if z0 is not None and z1 is not None), 1), "degrees")
    json.dump(dict(near=NEAR, high=HIGH, road=[(a, road(a)) for a in range(START, 595, 3)], jails=[dict(name=n, r=Y.RING if n not in Y.BACK.values() else w[3], a=(lambda t: (t if s > 0 else 180 - t) if v > 0 else (-t if s > 0 else 180 + t))(w[2] if n in Y.BACK.values() else w[Y.FRONT[s, v].index(n)]), z=Y.HIGH if n in Y.BACK.values() else 0, front=Y.J[n][1])
        for k, w in json.load(open(D + "/layout.json")).items() for s, v in [tuple(map(int, k.split(",")))] for n in (*Y.FRONT[s, v], Y.BACK[s, v])]), open(D + "/spiral.json", "w"))
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    from matplotlib.patches import Circle, Polygon, FancyBboxPatch, Rectangle
    BG, W = "#0d1326", "#e9ecf5"; f, a = plt.subplots(figsize=(14, 14), facecolor=BG); a.set_facecolor(BG); a.set_xlim(-6700, 6700); a.set_ylim(-6700, 6700); a.set_aspect("equal"); a.axis("off"); t = lambda x, y, s, c=W, n=11, **k: a.text(x, y, s, color=c, fontsize=n, ha="center", va="center", zorder=12, **k); a.set_title("Layout 3, the spiral, from above. The numbers are the heights", color=W, fontsize=17, loc="left")
    for g in (0, 180, 270): a.add_patch(Polygon(turn([(1500, -260), (3900, -260), (3900, 260), (1500, 260)], g), fc="#5b6480"))
    a.add_patch(Circle((0, 0), Y.RING, fc="#5b6480")); a.add_patch(Circle((0, 0), Y.YARD, fc="#7c86a6", ec=W)); a.add_patch(Circle((0, 0), 2200, fill=False, ec="#e8bf5a", lw=2.5, ls="--", zorder=8)); a.add_patch(Rectangle(LANE[:2], 1800, 3900, fill=False, ec="#6fd08c", lw=1.6, ls=":", zorder=9)); cm = plt.get_cmap("plasma")
    for g in range(START, 595): a.add_patch(Polygon(turn([(ROAD - 200, -34), (ROAD + 200, -34), (ROAD + 200, 34), (ROAD - 200, 34)], g + .5), fc=cm(.15 + .75 * (road(g) or 0) / 1750), zorder=4))
    for n, (p, l, h) in O.items():
        if n[:4] == "road": continue
        x, y = sum(c[0] for c in p) / 4, sum(c[1] for c in p) / 4; j = n in Y.J; z = HIGH.get(n, NEAR.get(n, (0, 0)))[1]; big = j and n in Y.BACK.values()
        a.add_patch(Polygon(p, fc=("#c43f4e" if big else "#ff6b5e") if j else cm(.15 + .75 * z / 1750) if n in HIGH else "#31573f", ec=W, lw=1.3, zorder=5)); t(x, y, n.upper() + (f"\n+{z}" if n in HIGH else "\n+450" if big else ""), W if not j or big else "#1a0d10", 9 if j else 13, weight="bold")
    a.add_patch(FancyBboxPatch((-560, 1560), 1120, 640, boxstyle="round,pad=30", fc="#33507f", ec="#5aa2ff", lw=2, zorder=6)); t(0, 1880, "GUARDS", W, 12, weight="bold"); t(0, 0, "YARD\n1600 across", W, 11); t(0, -1200, "dotted green: Hide and run,\nin the cave under the plaza (-1000)", "#6fd08c", 9); t(0, 2480, "gold: the halo, +1700", "#e8bf5a", 10); t(0, -3050, "START of the road", W, 10)
    a.plot([5300, 6300], [-6400, -6400], color=W, lw=2); t(5800, -6260, "1000 = 4 s of running", W, 9); f.savefig(D + "/spiral_above.png", dpi=85, bbox_inches="tight", facecolor=BG)
