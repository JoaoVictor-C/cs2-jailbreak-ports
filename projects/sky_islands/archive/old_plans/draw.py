"""Drawing of the jailbreak map, from the side and from above (true scale, units of the game).   python projects/sky_islands/design/draw.py"""
import json, os, math, random, sys
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, Polygon, Circle, FancyBboxPatch, Rectangle
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D); import layout as Y; BG, GOLD, WHITE, RED, BLUE, GREEN, ROCK, PUR, DIM = "#0d1326", "#e8bf5a", "#e9ecf5", "#ff6b5e", "#5aa2ff", "#6fd08c", "#5b6480", "#b48cff", "#8b95b5"
R = random.Random(4)
def rock(a, x, y, w, h, c=ROCK, z=2):
    p = [(x - w / 2, y), (x + w / 2, y)] + [(x + w / 2 * (1 - k / 5) * R.uniform(.75, 1), y - h * k / 5) for k in range(1, 5)] + [(x, y - h)] + [(x - w / 2 * (1 - k / 5) * R.uniform(.75, 1), y - h * k / 5) for k in range(4, 0, -1)]; a.add_patch(Polygon(p, fc=c, ec="none", zorder=z)); a.plot([x - w / 2, x + w / 2], [y, y], color=WHITE, lw=2, zorder=z + 1)
def fig(w, h, xl, yl, title):
    f, a = plt.subplots(figsize=(w, h), facecolor=BG); a.set_facecolor(BG); a.set_xlim(*xl); a.set_ylim(*yl); a.set_aspect("equal"); a.axis("off"); a.set_title(title, color=WHITE, fontsize=17, loc="left", pad=10); return f, a
def t(a, x, y, s, c=WHITE, n=10.5, ha="center", **k): a.text(x, y, s, color=c, fontsize=n, ha=ha, va="center", zorder=9, **k)
# ---------------------------------------------------------------- side
f, a = fig(18, 10.6, (-9300, 7300), (-2700, 5000), "From the side: four levels")
for y, s in ((3900, "HEAVEN  +3000"), (1900, "THE HALO  +1700"), (620, "THE ANGEL  0 to +700"), (-1550, "THE DEEP  -1400")): t(a, -9200, y, s, GOLD, 13, "left", weight="bold")
for y in (2700, 1130, -560): a.plot([-9200, 7200], [y, y], color="#26304f", lw=1, ls=(0, (6, 6)))
rock(a, 0, 0, 3200, 900)
for s in (-1, 1): rock(a, s * 2620, 450, 760, 260, "#7a5560"); a.plot([s * 1600, s * 2240], [0, 450], color=RED, lw=2); t(a, s * 2620, 560, "dock, second row", RED, 9)
for s in (-1, 1):
    rock(a, s * 3990, 230, 1900, 520); rock(a, s * 5990, 700, 1900, 560); a.plot([s * 4940, s * 5040], [230, 700], color=WHITE, lw=2)
    for k in range(7): x = s * (3050 + 560 * k); y = 330 + 85 * k; a.add_patch(Polygon([(x, y), (x + s * 520, y + 260 + 45 * k), (x + s * 430, y - 10)], fc="#c9cfe3", ec="none", alpha=.28, zorder=1))
[t(a, x, y, n, GREEN) for x, y, n in ((-3990, 330, "quick games"), (3990, 330, "quick games"), (-5990, 800, "longer games"), (5990, 800, "longer games"))]; t(a, 0, 85, "plaza, yard", WHITE)
a.add_patch(Ellipse((0, 1750), 4400, 360, fill=False, ec=GOLD, lw=5, zorder=4))
for i, (x, w) in enumerate(((-2100, 620), (-1250, 460), (-420, 460), (420, 460), (1250, 460), (2100, 620))):
    y = 1750 - 180 * math.sqrt(max(0, 1 - (x / 2200) ** 2)); a.plot([x, x], [y, y - 150], color=GOLD, lw=1.2); a.add_patch(FancyBboxPatch((x - w / 2 * .8, y - 150 - w * .8), w * .8, w * .8, boxstyle="round,pad=20", fc=RED, ec="none", zorder=5)); a.annotate("", (x * (1.2 if abs(x) > 2000 else 1), 640 if abs(x) > 2000 else 130), (x * .97, y - 230 - w * .8), arrowprops=dict(arrowstyle="->", color=RED, lw=1.3, ls="--"))
t(a, 2650, 1950, "12 monster prisons hang from the halo.\nGuards open: they fly down to their dock", RED, 11, "left")
rock(a, -300, 3300, 900, 300); a.add_patch(Circle((1500, 3900), 420, fc="#dfe4f2", ec="none", zorder=3)); t(a, 1500, 3900, "THE MOON\nbig secret", "#1a2036", 11); t(a, -300, 3390, "warday", WHITE)
t(a, -1900, -330, "Hide and run (-700) lies in the south,\nin front of this picture", GREEN, 10, "right")
rock(a, -200, -1750, 3400, 600, "#3b3358"); a.plot([-1250, -1650, -1400, -1800], [-60, -600, -1100, -1720], color=PUR, lw=2, ls=":"); a.plot([1250, 1600, 1350], [-60, -800, -1720], color=PUR, lw=2, ls=":")
t(a, -100, -1640, "the monster that was never caught: ruins, chains, secrets", PUR, 11); t(a, 1780, -950, "who falls lands here,\nand has to find a way up", PUR, 10.5, "left")
for _ in range(80):
    x, y = R.uniform(-7100, 7100), R.uniform(-2300, 4700)
    if (abs(x) < 2900 and -1900 < y < 2100) or (abs(x) < 7100 and 0 < y < 1150) or (-9000 < x < -5200 and any(abs(y - q) < 260 for q in (3900, 1900, 620, -1550))) or (1000 < x < 6800 and 1500 < y < 2250) or (1000 < x < 2100 and 3300 < y < 4500) or (1500 < x < 4000 and -1200 < y < -700): continue
    s = R.uniform(70, 260); rock(a, x, y, s, s * .6, "#3d4767", 1); a.annotate("", (x + s * 1.1, y + 60), (x - s * 1.1, y + 60), arrowprops=dict(arrowstyle="->", color="#4d5a82", lw=1, connectionstyle="arc3,rad=-.3"))
t(a, 7150, 4650, "small rocks with arrows = always moving scenery, nobody can stand on it", DIM, 10.5, "right")
a.plot([6000, 7000], [-2450, -2450], color=WHITE, lw=2); t(a, 6500, -2330, "1000 = 4 s of running", WHITE, 9.5); f.savefig(D + "/side.png", dpi=105, bbox_inches="tight", facecolor=BG); plt.close(f)
# ---------------------------------------------------------------- above: every shape has its measured size, places from layout.py
f, a = fig(18.5, 13.5, (-7400, 7400), (-6500, 4300), "From above, with the real sizes of the jails: two rows of docks"); Q = {tuple(map(int, k.split(","))): q for k, q in json.load(open(D + "/layout.json")).items()}; NEAR = max(q[4] for q in Q.values()) + 190
a.add_patch(Circle((0, 0), Y.RING, fc=ROCK, ec="none")); a.add_patch(Circle((0, 0), Y.YARD, fc="#7c86a6", ec=WHITE, lw=2)); t(a, 0, 0, "YARD\n(1600 across)", WHITE, 12); t(a, 0, -1150, "ring, a little higher", WHITE, 10)
for s in (-1, 1): a.add_patch(Rectangle((s * 1500 if s > 0 else -NEAR - 2900, -Y.ARM / 2), NEAR + 1400, Y.ARM, fc=ROCK, ec="none", zorder=2))
for (s, v), q in Q.items():
    O = Y.shapes(s, v, q)
    for n, p in O.items():
        if n in ("near", "arm", "middle"): continue
        big = n in Y.BACK.values(); a.add_patch(Polygon(p, fc=GOLD if n == "stairs" else "#c43f4e" if big else RED, ec=WHITE, lw=1.2, zorder=4 if n == "stairs" else 5)); x, y = sum(c[0] for c in p) / 4, sum(c[1] for c in p) / 4
        if n != "stairs": t(a, x, y, f"{n.upper()}\n{Y.J[n][0]}" + (f"  (+{Y.HIGH})" if big else ""), "#1a0d10" if not big else WHITE, 9.5, weight="bold")
P = {(-1, 0, 1): "COLORS", (-1, 0, -1): "JUMP ROPE", (1, 0, 1): "ROULETTE", (1, 0, -1): "LONGJUMP", (-1, 1, 1): "SLITHER", (-1, 1, -1): "LASERS", (1, 1, 1): "MAZE", (1, 1, -1): "GUEST"}
for (s, k, v), n in P.items():
    x, y = s * (NEAR + 2000 * k), v * (Y.ARM / 2 + Y.G / 2); a.add_patch(FancyBboxPatch((x - 930, y - 930), 1860, 1860, boxstyle="round,pad=20", fc="#31573f" if not k else "#25493f", ec=GREEN, lw=1.6, zorder=3)); t(a, x, y, n, WHITE, 13, weight="bold"); t(a, x, y - 560, "+230" if not k else "+700", DIM, 10)
a.add_patch(FancyBboxPatch((-580, 1560), 1160, 700, boxstyle="round,pad=40", fc="#33507f", ec=BLUE, lw=2, zorder=5)); t(a, 0, 1910, "GUARDS +168\nterrace, armory under it\nover the yard", WHITE, 10)
a.add_patch(FancyBboxPatch((-880, -6200), 1760, 3900, boxstyle="round,pad=20", fc="#25493f", ec=GREEN, lw=1.6, zorder=1)); a.add_patch(Rectangle((-250, -2400), 500, 900, fc=ROCK, ec="none", zorder=2)); t(a, 0, -4600, "HIDE\nAND RUN\n(-700)", WHITE, 13, weight="bold")
for s in (-1, 1): a.plot([s * x for x in (700, 1500, 2700, 7050, 7050, 2600, 950)], [2450, 3500, 3700, 2700, -2700, -3700, -2700], color=PUR, lw=2.2, ls=":", zorder=6)
t(a, -4900, 3650, "purple: the feather path, second way behind everything", PUR, 11); [t(a, s * 3900, -4600, z, GOLD, 12) for s, z in ((-1, "behind portals, on their own islands:\nArenas, Deathrace, Kart, Wipeout,\nDodge course, Puzzle tower, Stadium"), (1, "behind portals, on their own islands:\nSky climb, Surf, Bhop, Dropper,\nCasino, Gartic, board games"))]
a.plot([6000, 7000], [-6200, -6200], color=WHITE, lw=2); t(a, 6500, -6060, "1000 = 4 s of running", WHITE, 9.5); f.savefig(D + "/above.png", dpi=95, bbox_inches="tight", facecolor=BG); print("near places at", round(NEAR))
