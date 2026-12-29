"""Bhop: three courses, each goes out over the clouds and comes back to the terrace. Between them a pier for the guards.
    python build_bhop.py [--script]      then classics.sh bhop"""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from classic import *
Y1, Y0 = -400, -240                      # rail of the terrace, end of the pads
LANES = dict(easy=(-700, -480), medium=(-110, 110), hard=(700, 480)); PIER = (245, 345)
g, T = begin("bhop", Y1, doors=[(x - 60, x + 60) for l in LANES.values() for x in l] + [PIER])
# name: distance of the blocks, half size, blocks for one way, how far they go to the side, height for each block, speed that is needed, number of the checkpoint in each half
KIND = dict(easy=(188, 52, 10, 30, 7, 250, 5), medium=(222, 42, 8, 46, 9, 270, 4), hard=(252, 32, 7, 40, 11, 300, None)); COURSES = []; LIGHT = dict(easy=(.35, 1, .6), medium=(1, .8, .3), hard=(.8, .45, 1))
for c, (name, (dist, half, n, side, up, speed, check)) in enumerate(KIND.items()):
    out, back = LANES[name]; parts = [[out, (Y1 + Y0) / 2, 0, 70, 80]]; z = 0; y = Y0 - 20
    for i in range(1, n + 1):
        y += dist; z += up; big = i == check; parts.append([out + side * (math.sin(i * 1.7) if name != "hard" else (-1) ** i), y, z, 80 if big else half, 80 if big else half])
    y += dist + 60; turn = len(parts); parts.append([(out + back) / 2, y, z, 190, 100]); y -= 60
    for i in range(1, n + 1):
        y -= dist; z -= up; big = i == n + 1 - (check or 99); parts.append([back + side * (math.sin(i * 2.1) if name != "hard" else (-1) ** i), y, z, 80 if big else half, 80 if big else half])
    parts.append([back, (Y1 + Y0) / 2, 0, 70, 80]); checks = [i for i, p in enumerate(parts) if 0 < i < len(parts) - 1 and p[3] >= 80]
    for i, (a, b) in enumerate(zip(parts, parts[1:])):       # can every jump be done with that speed? The body is 32 wide, a jump reaches 57
        gap = math.hypot(*(max(0, abs(a[k] - b[k]) - a[k + 3] - b[k + 3]) for k in (0, 1))) - 32; t = (301.99 + math.sqrt(301.99 ** 2 - 1600 * max(0, b[2] - a[2]))) / 800; assert gap < speed * t * .93, (name, i, round(gap), round(speed * t))
    for i, (x, y, z, hx, hy) in enumerate(parts):
        pad = i in (0, len(parts) - 1)
        if pad: slab(g, (x - hx, y - hy, -40), (x + hx, y + hy, 0)); g.brush(f"lamp_{c}_{i}", [g.cubes([((x - hx + 6, y + hy - 10, .2), (x + hx - 6, y + hy - 4, 1.4))], WHITE)], solid=False, at=(0, 0, 0)); continue
        g.brush(f"block_{c}_{i}", [g.cube((x - hx, y - hy, z - 16), (x + hx, y + hy, z), MARBLE), g.cubes([((x - hx - 2, y - hy - 2, z - 22), (x + hx + 2, y + hy + 2, z - 16.2))], GOLD)], at=(0, 0, 0))
        w = 4; g.brush(f"lamp_{c}_{i}", [g.cubes([q], WHITE) for q in (((x - hx + 3, y - hy + 3, z + .2), (x + hx - 3, y - hy + 3 + w, z + 1)), ((x - hx + 3, y + hy - 3 - w, z + .2), (x + hx - 3, y + hy - 3, z + 1)), ((x - hx + 3, y - hy + 3 + w, z + .2), (x - hx + 3 + w, y + hy - 3 - w, z + 1)), ((x + hx - 3 - w, y - hy + 3 + w, z + .2), (x + hx - 3, y + hy - 3 - w, z + 1)))], solid=False, at=(0, 0, 0))
    for s in (out, back): plate(g, name.upper() if s == out else "GOAL", (s, Y1 + 2, 120), 270, .45, "255 205 100 255")
    COURSES.append(dict(name=name.upper(), yaw=90, n=len(parts) - 1, checks=checks, parts=[[round(v, 1) for v in p] for p in parts], start=[[out + dx, (Y1 + Y0) / 2 + dy, 4] for dy in (50, 15, -20, -55) for dx in (-48, -16, 16, 48)]))
FAR = max(p[1] + p[4] for c in COURSES for p in c["parts"])
# the pier of the guards: over the courses, one stair from the terrace, low walls to shoot over
px0, px1 = PIER; top, steps = 144, 9
for i in range(steps): g.block((px0, Y1 + 32 * i, -40), (px1, Y1 + 32 * (i + 1), 16 * (i + 1)), PAVE)
py = Y1 + 32 * steps; g.block((px0, py, top - 24), (px1, FAR, top), PAVE); gold(g, (px0 - 3, py - 3, top - 32), (px1 + 3, FAR + 3, top - 24.3))
for lo, hi in (((px0, py), (px0 + 8, FAR)), ((px1 - 8, py), (px1, FAR)), ((px0 + 8, FAR - 8), (px1 - 8, FAR))): g.block((*lo, top), (*hi, top + 34), MARBLE); gold(g, (lo[0] - 2, lo[1] - 2, top + 34), (hi[0] + 2, hi[1] + 2, top + 39))
for y in range(int(py) + 150, int(FAR), 520): h.column(g, (px0 + px1) / 2, y, -420, 396 + top, 26); h.cloud(g, (px0 + px1) / 2, y, -420, 210, g.rnd, balls=5)
for x in range(-900, 901, 360):
    for y in range(200, int(FAR) + 200, 620): h.cloud(g, x + g.rnd.uniform(-90, 90), y + g.rnd.uniform(-150, 150), -430, 260, g.rnd, balls=5)
LINES = sign(g, Y1 + 520, 330); art.sky(g, (0, 700), tint="255 236 214", haze="255 226 190"); lights(g, [(-560, 0, 380), (560, 0, 380), (-300, 1000, 380), (400, 1000, 380)]); h.finale(g)
for n, f, far, v, p in (("goal", "ui/armsrace_level_up_e", 2500, .6, 1.2), ("check", "ui/menu_accept", 900, .6, 1.3), ("step", "ui/menu_accept", 500, .25, 1.6)): g.sound(n, f, far, v, p)
extra, css = ui.survive("BEST"); TESTS = (("bots", "8 BOTS"), ("kick", "KICK BOTS"), ("next", "NEXT PART"), ("goal", "TO THE GOAL"))
g.hud("bhop", ui.layout("bhop", "BHOP", 5, 3, 3, extra, TESTS, room=True), ui.style(css)); room(g, (-900, Y1 - 540, -60), (900, FAR + 60, 620), 128)
done(g, T, dict(title="BHOP", courses=COURSES, lines=LINES, north=Y1, low=-160, far=FAR, tint=[[round(255 * v) for v in LIGHT[n]] for n in KIND]))
