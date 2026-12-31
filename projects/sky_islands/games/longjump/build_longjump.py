"""Longjump: two bridges face each other over the clouds. Everybody jumps across, then back, and every round pieces of the edges fall: the gap grows. The script only switches the pieces.
    python build_longjump.py [--script]      then classics.sh longjump"""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from classic import *
g, T = begin("longjump", -560); HALF, FIRST, STEP, N, BACK = 720, 120, 12, 14, 300      # half width, smallest gap, one piece, pieces on each side, solid part behind them
EDGE = FIRST / 2 + STEP * N
for s in (-1, 1):
    a, b = sorted((s * EDGE, s * (EDGE + BACK))); [slab(g, (x, a, -40), (x + 480, b, 0)) for x in (-720, -240, 240)]; y0, y1 = sorted((s * (EDGE + BACK), s * (EDGE + BACK + 14))); g.block((-HALF, y0, -40), (HALF, y1, 34), MARBLE); gold(g, (-HALF - 3, y0 - 3, 34), (HALF + 3, y1 + 3, 40)); g.block((-HALF, y0, 40), (HALF, y1, 700), CLIP)
    for x in (-HALF - 14, HALF): g.block((x, a, -40), (x + 14, b, 34), MARBLE); gold(g, (x - 3, a, 34), (x + 17, b, 40)); g.block((x, a, 40), (x + 14, b, 700), CLIP); h.column(g, x + 7, s * (EDGE + BACK + 7), -40, 260, 24)
    for i in range(N):       # piece 0 is at the gap
        y0, y1 = sorted((s * (FIRST / 2 + STEP * i), s * (FIRST / 2 + STEP * (i + 1)))); g.brush(f"piece_{int(s > 0)}_{i}", [g.cube((-HALF, y0, -30), (HALF, y1, 0), MARBLE), g.cubes([((-HALF, y0, -36), (HALF, y1, -30.2))], GOLD)], at=(0, 0, 0))
    g.brush(f"edge_{int(s > 0)}", [g.cubes([((-HALF, s * FIRST / 2 - 2.5, .2), (HALF, s * FIRST / 2 + 2.5, 1.2))], WHITE)], solid=False, at=(0, s * FIRST / 2, 0))
    art.island(g, art.ring(-HALF - 40, min(s * EDGE, s * (EDGE + BACK)) - 10, HALF + 40, max(s * EDGE, s * (EDGE + BACK)) + 10, 32, 3 + s, .03, cut=1.3), -41, 600, 7 + s, IVORY, rock=IVORY)
    for x in range(-600, 601, 300): h.cloud(g, x, s * (EDGE + BACK + 60), -120, 210, g.rnd, balls=4)
for x in (-1, 1): g.model("hourglass", (x * 860, 0, -60), 90, 1.0, solid=False); art.island(g, [P2(120, 18 * k, (x * 860, 0)) for k in range(20)], -61, 380, 21 + x, IVORY, rock=IVORY)
LINES = h.board(g, 700, g.rnd, 13, -60); art.sky(g, (0, 0), tint="255 236 214", haze="255 226 190"); lights(g, [(-500, 0, 340), (500, 0, 340), (0, -300, 340), (0, 300, 340)]); h.finale(g)
for n, f, far, v, p in (("crack", "ui/counter_beep", 4000, .7, .5), ("fall", "ui/armsrace_kill_01", 3000, .5, .45), ("land", "ui/menu_accept", 900, .5, 1.4)): g.sound(n, f, far, v, p)
extra, css = ui.survive("GAP"); TESTS = (("bots", "8 BOTS"), ("kick", "KICK BOTS"), ("wide", "WIDER GAP"), ("time", "TIME OVER"))
g.hud("longjump", ui.layout("longjump", "LONGJUMP", 5, 4, 4, extra, TESTS, room=True), ui.style(css)); room(g, (-900, -1120, -60), (900, 700, 600))
done(g, T, dict(half=HALF, first=FIRST, step=STEP, n=N, end=EDGE + BACK, lines=LINES, low=-220))
