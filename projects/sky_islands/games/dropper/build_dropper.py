"""Dropper: a round shaft of light, 5600 deep. Everybody falls at the same time and steers through what is in the way. The script moves the obstacles (never solid, it checks the hits itself), here are only their shapes.
    python build_dropper.py [--script]      then classics.sh dropper"""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from classic import *
R, TOP, DEEP = 380, 0, 5600; g, T = begin("dropper", -470); ring = lambda r0, r1, z0, z1, m, step=10, phys="none": h.arc(g, r0, r1, 0, 360, z0, z1, m, step=step, physics=phys)
# the rim around the shaft, the floor that opens, the shaft itself: a solid wall of 24 sides, on it rings of light
for i in range(24):
    a, b = 15 * i, 15 * (i + 1); p0, p1, q0, q1 = P2(R, a), P2(R, b), P2(R + 14, a), P2(R + 14, b)
    for k in range(7): z = -DEEP - 160 + 820 * k; h.poly(g, [p0, q0, q1, p1], z, min(z + 820, -20), M("dr_wall"), physics="convex_single")
    h.poly(g, [p0, P2(R + 90, a), P2(R + 90, b), p1], -19.6, 0, PAVE, physics="convex_single")
ring(R + 86, R + 94, -26, 2, GOLD); ring(R - 1, R + 5, -20, 1.5, GOLD)
g.brush("trap", own(g, lambda: round_floor(g, (0, 0), R - 2, -10, 0, GLASS, GOLD)), at=(0, 0, 0))
for i in range(14): g.brush(f"light_{i}", own(g, lambda: h.arc(g, R - 5, R - 1, 0, 360, -DEEP + 400 * i, -DEEP + 400 * i + 7, WHITE, step=15, physics="none")), solid=False, at=(0, 0, 0))
g.brush("goal", own(g, lambda: h.disc(g, (0, 0), R - 6, -DEEP + 30, -DEEP + 34, WHITE, WHITE, 48, physics="none")), solid=False, at=(0, 0, 0))
g.block((-R - 14, -R - 14, -DEEP - 220), (R + 14, R + 14, -DEEP - 160), MARBLE)
for x, y in ((-160, 90), (120, 140), (30, -150), (-90, -120), (190, -30)): h.cloud(g, x, y, -DEEP + 5, 210, g.rnd, balls=4)
# the obstacles, all around (0, 0, 0), as big as the shaft. shape = what the script checks: see dropper.js
def bar(): g.b.link(g.cubes([((-R, -34, -12), (R, 34, 12))], M("dr_red"))); g.b.link(g.cubes([((-R, s * 34 - 3, -14), (R, s * 34 + 3, 14)) for s in (-1, 1)], GOLD))
def cross(): bar(); g.b.link(g.cubes([((-34, 34.5, -12), (34, R, 12))], M("dr_red"))); g.b.link(g.cubes([((-34, -R, -12), (34, -34.5, 12))], M("dr_red")))
def half(): h.poly(g, [P2(R - 6, a) for a in range(0, 181, 10)], -8, 8, M("dr_violet"), physics="none"); g.b.link(g.cubes([((-R + 6, -4, -10), (R - 6, 0, 10))], GOLD))
def hole(): h.arc(g, 150, R - 6, 0, 360, -8, 8, M("dr_blue"), step=10, physics="none"); h.arc(g, 146, 150, 0, 360, -11, 11, GOLD, step=10, physics="none")      # its hole is in the middle: the script moves the whole ring to the side, what is outside the shaft is behind the wall
def pillar(): h.disc(g, (0, 0), 200, -8, 8, M("dr_red"), GOLD, 36, physics="none")
def slot():
    for s in (-1, 1): pts = [P2(R - 6, a) for a in range(20, 161, 10)]; h.poly(g, pts if s > 0 else [(-x, -y) for x, y in pts], -8, 8, M("dr_blue"), physics="none")
KINDS = dict(bar=(bar, 4), cross=(cross, 3), half=(half, 4), hole=(hole, 4), pillar=(pillar, 3), slot=(slot, 4))
for k, (f, n) in KINDS.items():
    for i in range(n): g.brush(f"{k}_{i}", own(g, f), on=False, solid=False, at=(0, 0, 0))
LINES = h.board(g, 620, g.rnd, 13, -60); art.sky(g, (0, 0), tint="255 236 214", haze="255 226 190"); lights(g, [(-500, -500, 340), (500, -500, 340), (0, 300, 340), (0, 0, 300)]); h.finale(g)
for a in range(0, 360, 45): x, y = P2(R + 230, a); h.cloud(g, x, y, -180, 240, g.rnd, balls=5) if y > -300 else None
for z in range(-DEEP + 300, -100, 700): g.lamp((0, 0, z), 420, 900, "255 236 214")
for n, f, far, v, p in (("open", "ui/counter_beep_done", 5000, .8, .6), ("land", "ui/armsrace_level_up_e", 1500, .5, 1.3)): g.sound(n, f, far, v, p)
extra, css = ui.survive("ROUND"); TESTS = (("bots", "8 BOTS"), ("kick", "KICK BOTS"), *((k, k.upper()) for k in KINDS))
g.hud("dropper", ui.layout("dropper", "DROPPER", 5, 5, 4, extra, TESTS, room=True), ui.style(css)); room(g, (-900, -1040, -60), (900, 640, 600)); [room(g, (-R - 10, -R - 10, z), (R + 10, R + 10, z + 1400), 96) for z in range(-DEEP - 160, -100, 1400)]
def mats():
    import numpy as np; from PIL import Image
    y, x = np.mgrid[:512, :512]; v = np.array((74, 84, 150.)) * (.75 + .25 * np.cos(x / 512 * 2 * np.pi * 4))[..., None] + 40 * ((y % 128) < 3)[..., None]; lit("dr_wall", None, picture=Image.fromarray(np.clip(v, 0, 255).astype("u1")), rough=.5)
    for n, c in (("dr_red", (.95, .22, .26)), ("dr_violet", (.62, .34, .95)), ("dr_blue", (.22, .52, .98))): glow(n, c)
done(g, T, dict(r=R, deep=DEEP, kinds={k: n for k, (_, n) in KINDS.items()}, lines=LINES, low=-DEEP - 400), mats)
