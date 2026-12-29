"""Maze: 11 x 11 fields. All 220 walls that could be there exist, the script lifts the ones of this round out of the floor. The guards look from a bridge.
    python build_maze.py [--script]      then classics.sh maze"""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from classic import *
N, C, H, W = 11, 128, 112, 6; E = N * C / 2; RIM = 840; Y1 = -RIM; g, T = begin("maze", Y1, doors=[(-64, 64), (720, 820)])
STONE = M("mz_wall")
for i in range(4):
    for j in range(4): x, y = -RIM + 420 * i, -RIM + 420 * j; g.block((x, y, -40), (x + 420, y + 420, 0), PAVE)
gold(g, (-RIM - 4, -RIM + 1, -50), (RIM + 4, RIM + 4, -40.3)); art.island(g, art.ring(-RIM - 40, -RIM + 20, RIM + 40, RIM + 40, 40, 8, .03, cut=1.3), -50.5, 1000, 8, IVORY, rock=IVORY)
for lo, hi in (((-RIM, RIM - 14), (RIM, RIM)), ((-RIM, -RIM), (-RIM + 14, RIM - 14)), ((RIM - 14, -RIM), (RIM, RIM - 14))): g.block((*lo, 0), (*hi, 34), MARBLE); gold(g, (lo[0] - 3, lo[1] - 3, 34), (hi[0] + 3, hi[1] + 3, 40)); g.block((*lo, 40), (*hi, 240), CLIP)
# the outside wall with one door in the south
w2 = 10
for lo, hi in (((-E - w2, E), (E + w2, E + w2)), ((-E - w2, -E), (-E, E)), ((E, -E), (E + w2, E)), ((-E - w2, -E - w2), (-C / 2, -E)), ((C / 2, -E - w2), (E + w2, -E))): g.block((*lo, 0), (*hi, H), STONE); gold(g, (lo[0] - 2, lo[1] - 2, H), (hi[0] + 2, hi[1] + 2, H + 6)); g.block((*lo, H + 6), (*hi, 236), CLIP)
g.brush("gate", [g.cube((-C / 2, -E - w2, 0), (C / 2, -E, H), M("mz_gate"))], on=False, at=(0, 0, 0))
for i in range(1, N):
    for j in range(1, N): x, y = -E + C * i, -E + C * j; g.block((x - W - 2, y - W - 2, 0), (x + W + 2, y + W + 2, H + 2), MARBLE); gold(g, (x - W - 4, y - W - 4, H + 2), (x + W + 4, y + W + 4, H + 8))
# walls: first the ones that look east (between x and x + 1), then the ones that look north. They wait under the floor
k = 0; L = C / 2 - W - 2.3
for j in range(N):
    for i in range(N - 1): x, y = -E + C * (i + 1), -E + C * (j + .5); g.brush(f"w_{k}", [g.cube((x - W, y - L, 0), (x + W, y + L, H), STONE)], on=False, at=(x, y, 0)); k += 1
for j in range(N - 1):
    for i in range(N): x, y = -E + C * (i + .5), -E + C * (j + 1); g.brush(f"w_{k}", [g.cube((x - L, y - W, 0), (x + L, y + W, H), STONE)], on=False, at=(x, y, 0)); k += 1
g.brush("goal", own(g, lambda: (h.arc(g, 34, 40, 0, 360, 0, 2, WHITE, step=15, physics="none"), h.arc(g, 12, 16, 0, 360, 0, 2, WHITE, step=30, physics="none"))), solid=False, at=(0, 0, 0)); g.brush("beam", own(g, lambda: h.lathe(g, (0, 0, 2), [(16, 1200), (22, 0)], [M("mz_beam")], n=24)), solid=False, at=(0, 0, 0))
for i in range(3): dynamic(g, f"bull_{i}", "bull", (0, 0, 0), 0, .9, on=False)
# the bridge of the guards: stair in the east, then straight over the middle
top, n = 240, 15; x0, x1 = 724, 824
for i in range(n): g.block((x0, Y1 + 32 * i, 0), (x1, Y1 + 32 * (i + 1), 16 * (i + 1)), PAVE)
y = Y1 + 32 * n; rail = lambda lo, hi: (g.block((*lo, top), (*hi, top + 34), MARBLE), gold(g, (lo[0] - 2, lo[1] - 2, top + 34), (hi[0] + 2, hi[1] + 2, top + 39)))
g.block((x0, y, top - 20), (x1, 52, top), PAVE); g.block((-x1, -52, top - 20), (x0, 52, top), PAVE); gold(g, (-x1 - 3, -55, top - 28), (x1 + 3, 55, top - 20.3)); gold(g, (x0 - 3, y, top - 28), (x1 + 3, -55, top - 20.3))
for lo, hi in (((x0, y), (x0 + 8, -52)), ((x1 - 8, y), (x1, 52)), ((-x1, -52), (x0 + 8, -44)), ((-x1, 44), (x1 - 8, 52)), ((-x1, -44), (-x1 + 8, 44))): rail(lo, hi)
for x in (-770, 770): h.column(g, x, 30, 0, top - 28, 24)
h.column(g, 770, -340, 0, top - 28, 24)
for x in range(-740, 741, 370): h.cloud(g, x, RIM + 90, -130, 250, g.rnd, balls=5)
for s in (-1, 1): [h.cloud(g, s * (RIM + 90), y_, -130, 250, g.rnd, balls=5) for y_ in range(-600, 700, 400)]
LINES = sign(g, RIM + 40, 330, False); art.sky(g, (0, 0), tint="255 236 214", haze="255 226 190"); lights(g, [(-420, -420, 460), (420, -420, 460), (-420, 420, 460), (420, 420, 460)], 1300, 420); h.finale(g)
for n_, f, far, v, p in (("wall", "ui/counter_beep", 5000, .5, .4), ("goal", "ui/armsrace_level_up_e", 3000, .6, 1.2), ("bull", "ui/armsrace_kill_01", 1400, .7, .4)): g.sound(n_, f, far, v, p)
extra, css = ui.survive("TIME"); TESTS = (("bots", "8 BOTS"), ("kick", "KICK BOTS"), ("shift", "MOVE WALLS"), ("time", "TIME OVER"), ("goal", "TO THE GOAL"))
g.hud("maze", ui.layout("maze", "MAZE", 6, 6, 2, extra, TESTS, room=True), ui.style(css)); room(g, (-900, Y1 - 540, -60), (900, RIM + 40, 620), 128)
def mats():
    import numpy as np; from PIL import Image
    v = np.array((226, 220, 208.)) * (.88 + .16 * art.noise(512, 91, 2.0))[..., None]; y_, x_ = np.mgrid[:512, :512]; v *= np.where((y_ % 128 < 5) | ((x_ + 128 * ((y_ // 128) % 2)) % 256 < 5), .72, 1)[..., None]; lit("mz_wall", None, picture=Image.fromarray(np.clip(v, 0, 255).astype("u1")), rough=.6); lit("mz_gate", (196, 150, 60), rough=.35); glow("mz_beam", (1, .86, .5), alpha=.35)
done(g, T, dict(n=N, cell=C, h=H, half=E, lines=LINES, rim=RIM, low=-220), mats)
