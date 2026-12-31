"""Surf: three courses around the terrace, made by ride.py. A ramp = one own hull in a func_brush, unlit (docs/7).
    python build_surf.py [--script]      then classics.sh surf"""
import json, os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, ".."), HERE]
from classic import *; import ride; HERE = os.path.dirname(os.path.abspath(ride.__file__))
Y1 = -400; g, T = begin("surf", Y1, doors=[(-800, -320), (-240, -110), (110, 240), (320, 800)]); C, bad = ride.every(); assert not bad, bad
# the starts: one long balcony without a rail in the north, from here everybody sees the courses. The starts are marked with gold
for x0 in range(-820, 820, 410): slab(g, (x0, Y1, -40), (x0 + 410, -200, 0))
COURSES = []; PATHS = {}
for c, (name, q) in enumerate(C.items()):
    sx = q["start"][0][0]; g.brush(f"start_{c}", [g.cubes([b], WHITE) for b in (((sx - 90, -330, .2), (sx - 86, -206, 1.2)), ((sx + 86, -330, .2), (sx + 90, -206, 1.2)), ((sx - 86, -330, .2), (sx + 86, -326, 1.2)))], solid=False, at=(0, 0, 0)); plate(g, name.upper(), (sx, Y1 + 2, 130), 270, .5, "255 205 100 255"); ramps = []
    for i, r in enumerate(q["ramps"]):
        k = r.corners(); g.brush(f"ramp_{c}_{i}", [hull(g, k, [(0, 1, 4, 3), (0, 2, 5, 3), (1, 2, 5, 4), (0, 1, 2), (3, 4, 5)], [M(f"su_top{c}")] * 2 + [M(f"su_side{c}")] * 3)], at=(0, 0, 0))
        ramps.append([*(round(v, 2) for v in r.r0), round(r.yaw, 5), r.side, round(r.L, 1), round(r.grade, 5), r.W, r.H]); m = [(k[0][j] + k[3][j]) / 2 for j in range(3)]
        if i % 2: h.cloud(g, *(m[j] + g.rnd.uniform(-150, 150) for j in (0, 1)), m[2] - r.H - 260, 330, g.rnd, balls=5)
    checks = [i + 1 for i in range(3, len(ramps), 3)]; back = {}
    for i in checks:       # where he was .4 seconds before he touched this ramp
        k = next(n for n, s in enumerate(q["path"]) if s[0] == i - 1 and s[1]) - 26; s = q["path"][k]; back[i] = [*s[2:8], round(math.degrees(math.atan2(s[6], s[5])), 1)]
    x, y, z, rad = q["goal"]; round_floor(g, (x, y), rad, z - 24, z, PAVE, GOLD); h.disc(g, (x, y), 118, z + .3, z + 1.3, PLAZA, GOLD, 40, True, physics="none"); art.island(g, [P2(rad + 30, 360 / 36 * i, (x, y)) for i in range(36)], z - 25, 700, 40 + c, IVORY, rock=IVORY); g.model("seraph_a", (x, y, z), 0, 1.0, solid=False)
    for i in range(6): a = P2(rad - 40, 60 * i, (x, y)); h.column(g, *a, z, 260, 24); h.cloud(g, *P2(rad + 90, 60 * i + 30, (x, y)), z - 90, 260, g.rnd, balls=5)
    g.lamp((x, y, z + 420), 420, 1300, "255 240 214"); g.b.probe((x - rad, y - rad, z - 40), (x + rad, y + rad, z + 500), 128); PATHS[name] = [p[:8] for p in q["path"]]
    COURSES.append(dict(name=name.upper(), yaw=90, n=len(ramps) + 1, checks=checks, back=back, ramps=ramps, goal=[round(v, 1) for v in q["goal"]], sx=sx, start=[[sx + dx, dy, 4] for dy in (-216, -248, -280, -312) for dx in (-64, -32, 0, 32, 64)]))
if "--script" not in sys.argv: json.dump(PATHS, open(os.path.join(HERE, "ride.json"), "w"))
LINES = sign(g, Y1 + 620, 330); art.sky(g, (0, 0), tint="255 236 214", haze="255 226 190", clouds=(12500, 14000)); lights(g, [(-500, -300, 380), (500, -300, 380), (0, -300, 380), (0, -700, 380)]); h.finale(g)
for n, f, far, v, p in (("goal", "ui/armsrace_level_up_e", 2500, .6, 1.2), ("check", "ui/menu_accept", 900, .6, 1.3)): g.sound(n, f, far, v, p)
extra, css = ui.survive("BEST"); TESTS = (("bots", "8 BOTS"), ("kick", "KICK BOTS"), ("next", "NEXT CHECKPOINT"), ("goal", "TO THE GOAL"))
g.hud("surf", ui.layout("surf", "SURF", 5, 2, 2, extra, TESTS, room=True), ui.style(css)); room(g, (-900, Y1 - 540, -60), (900, 300, 620), 128)
def mats():
    import numpy as np; from PIL import Image
    y, x = np.mgrid[:512, :512] / 512
    for c, (a, b) in enumerate((((70, 205, 170), (214, 255, 240)), ((255, 178, 60), (255, 240, 200)), ((150, 96, 235), (238, 220, 255)))):
        a, b = np.array(a, float), np.array(b, float); k = np.clip(np.cos(x * 8 * np.pi) * 6 - 5.2, 0, 1) * .8 + np.clip(np.cos(y * 4 * np.pi) * 14 - 13.2, 0, 1) * .6; glow(f"su_top{c}", picture=Image.fromarray(np.clip(a + (b - a) * np.clip(k, 0, 1)[..., None], 0, 255).astype("u1"))); glow(f"su_side{c}", tuple(a / 255 * .5))
done(g, T, dict(title="SURF", courses=COURSES, lines=LINES, north=Y1, low=-260), mats)
