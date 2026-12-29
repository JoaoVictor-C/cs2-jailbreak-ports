"""Roulette: a wheel of twelve fields that people stand on, golden needles turn over their heads. The script draws first, then turns the needles there.
    python build_roulette.py [--script]      then classics.sh roulette"""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from classic import *
R, HUB, N = 440, 70, 12; g, T = begin("roulette", -540)
round_floor(g, (0, 0), R + 40, -40, -4.2, MARBLE, GOLD)
for i in range(N):
    a = 30 * i - 15; pts = [P2(R, a + 5 * k) for k in range(7)] + [P2(HUB, a + 5 * k) for k in range(6, -1, -1)]
    # the fields: only light, the floor below them is solid
    for k in range(6): h.poly(g, [P2(HUB, a + 5 * k), P2(R, a + 5 * k), P2(R, a + 5 * k + 5), P2(HUB, a + 5 * k + 5)], -4, 0, PAVE, physics="convex_single")
    g.brush(f"field_{i}", own(g, lambda: [h.poly(g, [P2(HUB + 6, a + 5 * k + (.9 if not k else 0)), P2(R - 6, a + 5 * k + (.5 if not k else 0)), P2(R - 6, a + 5 * k + 5 - (.5 if k == 5 else 0)), P2(HUB + 6, a + 5 * k + 5 - (.9 if k == 5 else 0))], .2, 1.4, M("ro_field"), physics="none") for k in range(6)]), solid=False, at=(0, 0, 0))
    x, y = P2(R + 24, a + 15); k = math.radians(a + 15); h.poly(g, [(math.cos(k) * r - math.sin(k) * s, math.sin(k) * r + math.cos(k) * s) for r, s in ((R + 5, -66), (R + 37, -66), (R + 37, 66), (R + 5, 66))], 6.2, 7.6, M("dark"), physics="none")        # flat on the rim: a standing one hides the players from the guards
    e = g.b.text("", (*P2(R + 21, a + 15), 8.2), (0, (a + 15 + 270) % 360, 0), .1, "255 255 255 255"); setp(g.E, g.E[e], "targetname", f"fate_{i}"); setp(g.E, g.E[e], "font_size", 144); nx, ny = P2(R - 62, a + 15); g.b.text(str(i + 1), (nx, ny, 2), (0, (a + 15 + 270) % 360, 0), .45, "255 245 225 255")
h.arc(g, R, R + 40, 0, 360, -4, 6, GOLD, step=7.5); h.lathe(g, (0, 0, 0), [(30, 200), (44, 176), (30, 160), (40, 90), (66, 20), (70, 0)], [SHINE, GOLD, MARBLE, MARBLE, GOLD], n=32); g.block((-34, -34, 0), (34, 34, 176), CLIP)
for i in range(3):
    z = 148 + 9 * i; g.brush(f"needle_{i}", own(g, lambda: (h.poly(g, [(40, -9), (R - 90, -5), (R - 90, 5), (40, 9)], z, z + 6, GOLD, physics="none"), h.poly(g, [(R - 90, -26), (R - 14, 0), (R - 90, 26)], z - 1, z + 7, M("ro_tip"), physics="none"), h.poly(g, [(-120, -14), (-40, -9), (-40, 9), (-120, 14)], z, z + 6, GOLD, physics="none"))), on=not i, solid=False, at=(0, 0, z))
art.island(g, [P2(R + 60, 10 * i) for i in range(36)], -41, 700, 11, IVORY, rock=IVORY)
for a in range(0, 360, 30): x, y = P2(R + 150, a); y > -420 and h.cloud(g, x, y, -110, 210, g.rnd, balls=5)
for a in (30, 150): x, y = P2(R + 230, a); g.model("angel_seraph", (x, y, -60), a + 180, 1.0, solid=False); art.island(g, [P2(110, 18 * k, (x, y)) for k in range(20)], -61, 380, 21 + a, IVORY, rock=IVORY)
LINES = h.board(g, 760, g.rnd, 13, -60); art.sky(g, (0, 0), tint="255 236 214", haze="255 226 190"); lights(g, [(-400, 0, 380), (400, 0, 380), (0, -400, 380), (0, 400, 380)]); h.finale(g)
for n, f, far, v, p in (("tick", "ui/counter_beep", 2500, .3, 1.8), ("bang", "ui/armsrace_kill_01", 4000, 1, .5), ("good", "ui/armsrace_level_up_e", 2500, .6, 1.3)): g.sound(n, f, far, v, p)
extra, css = ui.survive("TURN"); TESTS = (("bots", "8 BOTS"), ("kick", "KICK BOTS"), ("me", "IT HITS ME"), ("now", "SPIN NOW"))
g.hud("roulette", ui.layout("roulette", "ROULETTE", 5, 5, 2, extra, TESTS, room=True), ui.style(css)); room(g, (-900, -1110, -60), (900, 760, 600))
done(g, T, dict(r=R, hub=HUB, n=N, lines=LINES, low=-220), lambda: (glow("ro_field"), glow("ro_tip", (1, .2, .2))))
