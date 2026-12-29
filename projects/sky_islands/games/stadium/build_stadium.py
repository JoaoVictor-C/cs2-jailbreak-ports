"""The stadium, own test map in an own addon (jail_sky_stadium): it can be built while CS2 shows another addon. One field for football, later volleyball and ice hockey: the floor and the things on it are brushes that are switched (floor_NAME, set_NAME), the ground below them stays the same.
Field along x, red defends -x. In the south the terrace with waiting room, podium and desk, in the north the stand and the scoreboard.
    python build_stadium.py [--script]      then stadium/build.sh"""
import math, os, random, shutil, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, "..")]
import common; common.ADDON = "jail_sky_stadium"; common.OUT = os.environ.get("GAMES_OUT") or os.path.join(common.CS2, "content", "csgo_addons", common.ADDON); common.GAME = os.path.join(common.CS2, "game", "csgo_addons", common.ADDON)
from common import *
import art, ui, ball, heaven as h
from heaven import MARBLE, GOLD, PAVE, IVORY, SHINE, SOFT, P2
g = Game("stadium"); R = random.Random(21); CLIP = "materials/tools/toolsplayerclip.vmat"; NODRAW = art.NODRAW; WHITE, DARK, GLASS, NET = M("white"), M("dark"), M("st_glass"), M("st_net"); LINE, GRASS = M("st_line"), (M("st_grass_a"), M("st_grass_b"))
HX, HY, CUT = 1100, 640, 130            # half of the field, how much of each corner is cut off (so the ball never gets stuck in one)
MOUTH, BAR, DEEP = 144, 130, 110        # goal: half width, height, depth
LOW, HIGH, TOP = 44, 240, 900           # the marble, the glass on it, and the invisible wall over that for players (balls: the script)
clips = []; block_ = g.block; g.block = lambda lo, hi, mat: (clips.append((lo, hi)) if mat == CLIP else None, block_(lo, hi, mat))[1]        # to check later that no invisible wall stands where people walk
WX, NY = 1360, 1000                     # half width of the whole island, its north edge: people can walk all around the field
GATES, STAIR, BALCONY = ((-950, -830), (830, 950)), (420, 800, -890, -790), (-420, 420, -905, -668, 300)       # ways onto the field (x), stairs to the guards, their gallery
AREA, SPOT = (330, 340), 400            # the box of the goalkeeper (depth, half width), place of the penalty in front of the goal
def own(make): n = len(g.b.kids); make(); k = g.b.kids[n:]; del g.b.kids[n:]; return k       # shapes for a brush entity instead of the world
def gold(lo, hi): g.b.link(g.cubes([(lo, hi)], GOLD))
def two(a, b): return min(a, b), max(a, b)
# ---------------------------------------------------------------- the ground, always there
for i in range(3):
    for y0, y1 in ((-756, 122), (122, NY)): x0 = -WX + 2 * WX / 3 * i; g.block((x0, y0, -50), (x0 + 2 * WX / 3, y1, 0), PAVE)
gold((-WX - 5, -751, -62), (WX + 5, NY + 5, -50.4))
def rail(lo, hi): g.block((*lo, 0), (*hi, 34), MARBLE); gold((lo[0] - 3, lo[1] - 3, 34), (hi[0] + 3, hi[1] + 3, 40)); g.block((*lo, 40), (*hi, 700), CLIP)
for s in (-1, 1): rail((min(s * (WX - 14), s * WX), -756), (max(s * (WX - 14), s * WX), NY - 14))
rail((-WX, NY - 14), (WX, NY))
# ---------------------------------------------------------------- the wall around the field: marble, glass, and invisible above it
glass, rim = [], []
def wall(lo, hi, z=0):        # z = where the marble begins. Over the goal there is only glass
    if not z: g.block((*lo, 0), (*hi, LOW), MARBLE); rim.append(((lo[0] - 1, lo[1] - 1, LOW), (hi[0] + 1, hi[1] + 1, LOW + 4)))
    m = [(a + b) / 2 for a, b in zip(lo, hi)]; thin = (lo[0], m[1] - 3) if hi[0] - lo[0] > hi[1] - lo[1] else (m[0] - 3, lo[1]), (hi[0], m[1] + 3) if hi[0] - lo[0] > hi[1] - lo[1] else (m[0] + 3, hi[1])
    glass.append(g.cube((*thin[0], z or LOW + 4), (*thin[1], HIGH), GLASS)); gold((thin[0][0] - 1, thin[0][1] - 1, HIGH), (thin[1][0] + 1, thin[1][1] + 1, HIGH + 5)); g.block((*lo, HIGH + 5), (*hi, TOP), CLIP)
for s in (-1, 1):
    y0, y1 = two(s * HY, s * (HY + 20)); n = 4; w = 2 * (HX - CUT) / n
    if s > 0: [wall((-HX + CUT + w * i, y0), (-HX + CUT + w * (i + 1), y1)) for i in range(n)]
    else:       # the south has two gates: closed while a game runs, guards pass with E
        (a, b), (c, d) = GATES; e = HX - CUT
        for q0, q1 in ((-e, a), (b, b / 2), (b / 2, 0), (0, c / 2), (c / 2, c), (d, e)): wall((q0, y0), (q1, y1))
        for i, (q0, q1) in enumerate(GATES):
            g.brush(f"gate_{i}", [g.cube((q0, y0, 0), (q1, y1, LOW), MARBLE), g.cube((q0, y0 + 7, LOW), (q1, y0 + 13, HIGH), GLASS)], at=(0, 0, 0)); g.block((q0, y0, HIGH + 5), (q1, y1, TOP), CLIP)
            for x in (q0, q1): gold((x - 6, y0 - 3, 0), (x + 6, y1 + 3, HIGH + 12))
            gold((q0 + 6, y0 - 2, HIGH), (q1 - 6, y1 + 2, HIGH + 12)); g.text("GUARDS: E", ((q0 + q1) / 2, y0 - 4, 212), 270, .3, "255 205 100 255", f"gate_text_{i}", 64)
    x0, x1 = two(s * HX, s * (HX + 20)); [wall((x0, a), (x1, b)) for a, b in ((MOUTH + 10, HY - CUT), (-HY + CUT, -MOUTH - 10))]; wall((x0, -MOUTH - 10), (x1, MOUTH + 10), BAR + 9)
    for t in (-1, 1):       # the cut corner
        turn = lambda p: p if s * t > 0 else p[::-1]; body = turn([(s * HX, t * (HY - CUT)), (s * (HX + 20), t * (HY - CUT)), (s * (HX + 20), t * (HY + 20)), (s * (HX - CUT), t * (HY + 20)), (s * (HX - CUT), t * HY)]); thin = turn([(s * HX, t * (HY - CUT)), (s * (HX + 6), t * (HY - CUT + 6)), (s * (HX - CUT + 6), t * (HY + 6)), (s * (HX - CUT), t * HY)])
        h.poly(g, body, 0, LOW, MARBLE, physics="convex_single"); glass.extend(own(lambda: h.poly(g, thin, LOW + 4, HIGH, GLASS, physics="convex_single"))); h.poly(g, body, HIGH + 5, TOP, CLIP, physics="convex_single"); h.poly(g, body, LOW, LOW + 3.6, GOLD, physics="none")
        h.column(g, s * (HX - 20), t * (HY - 20) + t * 42, 0, 330, 20); g.model("brazier", (s * (HX - 20) + s * 80, t * (HY - 20) + t * 42, 0), 0, 1.1, solid=False) if t > 0 else None
g.brush("glass", glass, at=(0, 0, 0)); g.brush("rim", [g.cubes([q], WHITE) for q in rim], solid=False, at=(0, 0, 0))
# ---------------------------------------------------------------- the goals, a pocket behind the wall. Solid but invisible boxes, the net is only drawn
def frame(s):
    x0, x1 = two(s * (HX - 4), s * (HX + 5)); out = [g.cube((x0, -MOUTH - 9, 0), (x1, -MOUTH, BAR + 9), GOLD), g.cube((x0, MOUTH, 0), (x1, MOUTH + 9, BAR + 9), GOLD), g.cube((x0, -MOUTH, BAR), (x1, MOUTH, BAR + 9), GOLD)]; a, b = two(s * (HX + 5), s * (HX + DEEP)); c, d = two(s * (HX + DEEP), s * (HX + DEEP + 12))
    return out + [g.cube((a, -MOUTH - 9, 0), (b, -MOUTH, BAR + 8), NODRAW), g.cube((a, MOUTH, 0), (b, MOUTH + 9, BAR + 8), NODRAW), g.cube((a, -MOUTH, BAR), (b, MOUTH, BAR + 8), NODRAW), g.cube((c, -MOUTH - 9, 0), (d, MOUTH + 9, BAR + 8), NODRAW)]
g.brush("set_goals", frame(-1) + frame(1), at=(0, 0, 0))
for i, s in enumerate((-1, 1)):
    a, b = two(s * (HX + 5), s * (HX + DEEP)); c, d = two(s * (HX + DEEP - 1), s * (HX + DEEP)); net = lambda lo, hi: g.b.mesh([(n, p, 0, art.wrap(n, 128)) for n, p, _ in box(lo, hi)], [NET], "none")
    g.brush(f"net_{i}", [net((a, -MOUTH + .2, .5), (b, -MOUTH + 1.2, BAR - .3)), net((a, MOUTH - 1.2, .5), (b, MOUTH - .2, BAR - .3)), net((a, -MOUTH + 1.3, BAR - 1.4), (b, MOUTH - 1.3, BAR - .3)), net((c - s * .2, -MOUTH + 1.3, .5), (d - s * .2, MOUTH - 1.3, BAR - 1.5))], solid=False, at=(0, 0, 0))
    g.b.link(g.cubes([((min(s * (HX + 20.5), s * (HX + DEEP + 13)), t * (MOUTH + 12) - 3, 0), (max(s * (HX + 20.5), s * (HX + DEEP + 13)), t * (MOUTH + 12) + 3, 6)) for t in (-1, 1)], GOLD))
# ---------------------------------------------------------------- football: grass in stripes, white lines. Only to look at, everything lies on the same ground
strip = 2 * HX / 10; k, ln, L = [], [], 4
for j in (0, 1): k.append(g.b.mesh([f for i in range(j, 10, 2) for f in ((n, p, m, art.wrap(n, 512)) for n, p, m in box((-HX + strip * i, -HY, .05), (-HX + strip * (i + 1), HY, .4)))], [GRASS[j]], "none"))
r = lambda x0, y0, x1, y1: ln.append(((min(x0, x1), min(y0, y1), .45), (max(x0, x1), max(y0, y1), .9)))
r(-L / 2, -HY, L / 2, -166); r(-L / 2, 166, L / 2, HY); r(-L / 2, -158, L / 2, 158)
for s in (-1, 1): r(s * HX, -AREA[1], s * (HX - AREA[0]), -AREA[1] + L); r(s * HX, AREA[1] - L, s * (HX - AREA[0]), AREA[1]); r(s * (HX - AREA[0]), -AREA[1] + L, s * (HX - AREA[0] + L), AREA[1] - L); r(s * HX, -MOUTH, s * (HX - L), MOUTH); r(s * (HX - SPOT) - 5, -5, s * (HX - SPOT) + 5, 5)
k += [g.cubes([q], LINE) for q in ln]; k += own(lambda: h.arc(g, 158, 162, 0, 360, .45, .9, LINE, step=6, physics="none")); g.brush("floor_football", k, solid=False, at=(0, 0, 0))
# volleyball: sand, a court in the middle, the net. The line of the net is closed for people over the whole field. The goals are closed with marble
COURT = (600, 300, 112); (cx, cy, NETZ), SAND = COURT, M("st_sand"); k = [g.b.mesh([(n, p, 0, art.wrap(n, 512)) for n, p, _ in box((-HX, -HY, .05), (HX, HY, .4))], [SAND], "none")]
k += [g.cubes([q], M("white")) for q in (((-cx - 5, -cy - 5, .45), (cx + 5, -cy, .9)), ((-cx - 5, cy, .45), (cx + 5, cy + 5, .9)), ((-cx - 5, -cy, .45), (-cx, cy, .9)), ((cx, -cy, .45), (cx + 5, cy, .9)), ((-2.5, -cy, .45), (2.5, cy, .9)))]; g.brush("floor_volleyball", k, on=False, solid=False, at=(0, 0, 0))
net = [g.b.mesh([(n, p, 0, art.wrap(n, 128)) for n, p, _ in box((-.5, -cy - 30, 48), (.5, cy + 30, NETZ - 5))], [NET], "none"), g.cubes([((-1.5, -cy - 30, NETZ - 5), (1.5, cy + 30, NETZ))], LINE), g.cube((-2, -HY, 0), (2, HY, 420), NODRAW)] + own(lambda: [h.lathe(g, (0, t * (cy + 36), 0), [(5, NETZ + 6), (5, 0)], [GOLD], n=12) for t in (-1, 1)])
g.brush("set_volleyball", net + [g.cube((min(s * HX, s * (HX + 20)), -MOUTH - 9, 0), (max(s * HX, s * (HX + 20)), MOUTH + 9, BAR + 9), MARBLE) for s in (-1, 1)], on=False, at=(0, 0, 0))
g.brush("ring", own(lambda: (h.arc(g, 30, 36, 0, 360, 0, 1, WHITE, step=12, physics="none"), h.arc(g, 6, 10, 0, 360, 0, 1, WHITE, step=20, physics="none"))), on=False, solid=False, at=(0, 0, 0)); import struct
e = g.b.point(dict(classname="prop_dynamic", targetname="volley", model="models/stadium/volley.vmdl", solid=0, disableshadows=0, StartDisabled=1, skin=0, fademindist=-1, fademaxdist=0, fadescale=1, rendercolor="255 255 255", renderamt=255), (0, 0, 16)); g.E[e]["a"]["scales"][1] = struct.pack("<3f", 1.35, 1.35, 1.35)
# ice hockey: ice with red and blue lines, two pucks
RED_, BLUE_ = M("st_red"), M("st_blue"); k = [g.b.mesh([(n, p, 0, art.wrap(n, 1024)) for n, p, _ in box((-HX, -HY, .05), (HX, HY, .4))], [M("st_ice")], "none")]; bar = lambda x0, y0, x1, y1, m: k.append(g.cubes([((x0, y0, .45), (x1, y1, .9))], m))
bar(-6, -HY, 6, HY, RED_)
for s in (-1, 1): bar(s * 360 - 6, -HY, s * 360 + 6, HY, BLUE_); bar(min(s * (HX - 70), s * (HX - 74)), -HY + 74, max(s * (HX - 70), s * (HX - 74)), HY - 74, RED_)
k += own(lambda: [h.arc(g, r0, r1, a0, a1, z0, z0 + .4, m, c=c, step=6, physics="none") for r0, r1, a0, a1, z0, m, c in [(150, 154, 0, 360, .95, BLUE_, (0, 0)), *((110, 113, 0, 360, .45, RED_, (s * 730, t * 330)) for s in (-1, 1) for t in (-1, 1)), (10, 175, 90, 270, .42, M("st_crease"), (HX, 0)), (10, 175, -90, 90, .42, M("st_crease"), (-HX, 0))]])
g.brush("floor_hockey", k, on=False, solid=False, at=(0, 0, 0))
for i in range(2): g.brush(f"puck_{i}", own(lambda: h.lathe(g, (0, 0, 0), [(11, 7), (13, 5.6), (13, 1.4), (11, 0)], [DARK, GOLD, DARK, GOLD, DARK], n=24)), on=False, solid=False, at=(0, 0, 0))
# where a high ball is: a ring on the floor under it. And the balls: one is in the game, the others wait
for i in range(2):
    g.brush(f"spot_{i}", own(lambda: h.arc(g, 13, 17, 0, 360, 1.0, 1.8, WHITE, step=20, physics="none")), on=False, solid=False, at=(0, 0, 0))
    g.b.point(dict(classname="prop_physics_override", targetname=f"ball_{i}", model="models/stadium/ball.vmdl", spawnflags=1, health=0, physdamagescale=0, inertiaScale=1, massScale=0, buoyancyScale=1, fademindist=-1, fademaxdist=0, fadescale=1, rendercolor="255 255 255", renderamt=255, glowcolor="0 0 0", glowteam=-1), (300 * i, 0, 11.3), (0, 90, 0))
# the aim line (aimline.js): 16 dots and an end for each of two balls
for i in range(2):
    for j in range(16): g.brush(f"aim_{i}_{j}", own(lambda: h.lathe(g, (0, 0, 0), [(1.2, 3), (3.2, 1.2), (3.2, -1.2), (1.2, -3)], [WHITE] * 5, n=8)), on=False, solid=False, at=(0, 0, 0))
    g.brush(f"aimend_{i}", own(lambda: (h.arc(g, 16, 20, 0, 360, 0, 1, WHITE, step=20, physics="none"), h.arc(g, 2, 6, 0, 360, 0, 1, WHITE, step=30, physics="none"))), on=False, solid=False, at=(0, 0, 0))
# the goalkeeper of heaven: a small seraph on each goal line
KEEP = .42
for i, s in enumerate((-1, 1)): e = g.b.point(dict(classname="prop_dynamic", targetname=f"seraph_{i}", model="models/sky/angel_seraph.vmdl", solid=0, disableshadows=0, StartDisabled=1, skin=0, fademindist=-1, fademaxdist=0, fadescale=1, rendercolor="255 255 255", renderamt=255), (s * (HX - 30), 0, 2), (0, 180 if s > 0 else 0, 0)); import struct; g.E[e]["a"]["scales"][1] = struct.pack("<3f", KEEP, KEEP, KEEP)
g.models.append(("angel_seraph", (0, 0, 0), 0, KEEP))
# ---------------------------------------------------------------- terrace, stand, scoreboard
T = h.terrace(g, -756, R, X=WX, deep=600, doors=(*GATES, (-1346, -1236), (1236, 1346)), under=(BALCONY[0], BALCONY[1], BALCONY[4] - 24)); x0, y0, x1, y1, z0 = T["room"]["box"]; mid = (x0 + x1) / 2; BOX = T["room"]["box"]
g.brush("half_0", [g.cube((x0 + 12, y0 + 12, .2), (mid - 3, y1 - 12, 1), WHITE)], on=False, solid=False, at=(0, 0, 0)); g.brush("half_1", [g.cube((mid + 3, y0 + 12, .2), (x1 - 12, y1 - 12, 1), WHITE)], on=False, solid=False, at=(0, 0, 0))        # the floor of the waiting room when the teams are made by place
for i in range(4): a = 750 + 58 * i; g.block((-900, a, -50), (900, NY - 14, 26 * (i + 1)), MARBLE) if i == 0 else g.block((-900, a, 26 * i), (900, NY - 14, 26 * (i + 1)), MARBLE); gold((-900, a - 1.2, 26 * (i + 1) - 5), (900, a, 26 * (i + 1) + .5))
# the gallery of the guards: over the glass, so they see field, terrace and stand, and can shoot. One stair, easy to hold
X0, X1, Y0, Y1, GZ = BALCONY; g.block((X0, Y0, GZ - 14), (X1, Y1, GZ), PAVE); gold((X0 - 3, Y0 - 3, GZ - 24), (X1 + 3, Y1 + 3, GZ - 14.4))
def edge(lo, hi): g.block((*lo, GZ), (*hi, GZ + 30), MARBLE); gold((lo[0] - 1.5, lo[1] - 1.5, GZ + 30), (hi[0] + 1.5, hi[1] + 1.5, GZ + 35))
bad = [c for c in clips if all(a < q and b > p for a, b, p, q in zip(*c, (X0 + 12, Y0 + 12, GZ + 1), (X1 - 12, Y1 - 12, GZ + 80)))]; assert not bad, f"an invisible wall stands in the gallery of the guards: {bad}"        # it was the wall over the rail of the terrace (João, 2026-12-28)
sx0, sx1, sy0, sy1 = STAIR; edge((X0, Y1 - 10), (X1, Y1)); edge((X0, Y0), (X1, Y0 + 10)); edge((X0, Y0 + 10), (X0 + 10, Y1 - 10)); edge((X1 - 10, sy1), (X1, Y1 - 10))
for x in (X0 + 22, 0, X1 - 22): h.column(g, x, Y1 - 22, 0, GZ - 24, 15); h.column(g, x, Y0 + 22, 0, GZ - 24, 15) if x else None
n = 20; up, run_ = GZ / n, (sx1 - sx0) / n
for i in range(n): x = sx1 - run_ * (i + 1); g.block((x, sy0, max(0, up * i - 24)), (x + run_, sy1, up * (i + 1)), MARBLE); gold((x + run_, sy0, up * (i + 1) - 4), (x + run_ + 1.2, sy1, up * (i + 1) + .4))
h.desk(g, 0, Y0 + 62, GZ, 90); g.text("GUARDS", (0, Y1 + .8, GZ - 7), 90, .2, "150 200 255 255", "", 64); g.text("GUARDS", (sx1 + 2, (sy0 + sy1) / 2, 7), 0, .12, "196 138 40 255", "", 64)
for s in (-1, 1): g.model("champion_cup", (s * 1010, 860, -2), 270, 1.0, solid=False); h.wing(g, (s * 560, 1040, 300), s, 620)
BY = 1012; g.block((-440, BY, 170), (440, BY + 26, 520), DARK); gold((-450, BY - 5, 520), (450, BY + 31, 536)); gold((-450, BY - 5, 156), (450, BY + 31, 170))
for s in (-1, 1): h.column(g, s * 470, BY + 13, -50, 640, 26); h.torus(g, (s * 470, BY + 13, 640), 44, 5, (0, 0, 1), SHINE, 28, 8)
RED, BLUE = "255 80 90 255", "90 150 255 255"
for name, x, z, px, col in (("score_0", -270, 372, 3.0, RED), ("score_1", 270, 372, 3.0, BLUE), ("clock", 0, 390, 1.5, "255 255 255 255"), ("name_0", -270, 484, .8, RED), ("name_1", 270, 484, .8, BLUE), ("sport", 0, 484, .7, "255 205 100 255"), ("line_0", 0, 262, .6, "255 255 255 255"), ("line_1", 0, 212, .6, "255 205 100 255")): g.text("", (x, BY - 1.5, z), 270, px, col, "board_" + name, 64)
art.island(g, art.ring(-1400, -800, 1400, 1060, 44, 8, .03, cut=1.28), -62.5, 1300, 12, IVORY, rock=IVORY)
for x in range(-1200, 1201, 300): h.cloud(g, x, 1130, -130, 230, R, balls=4)
for s in (-1, 1):
    for y in range(-600, 1001, 400): h.cloud(g, s * 1470, y, -130, 230, R, balls=4)
# ---------------------------------------------------------------- light, effects, sounds, screens
art.sky(g, (0, 0), tint="255 236 214", haze="255 226 190")
for i, (x, y) in enumerate(((-700, 0), (700, 0), (0, -420), (0, 420))): g.lamp((x, y, 420), 420, 1300, "255 250 235", f"live_{i}", True)
h.finale(g); BALL = [f"physics/rubber/ball_impact_a_0{i}" for i in range(1, 7)]
for n, f, far, v, p in (("kick", BALL, 2600, 1, 1), ("touch", BALL, 900, .35, 1.25), ("bounce", BALL, 1600, .5, .8), ("smash", BALL, 4000, 1, .72), ("goal", "weapons/party_horn_01", 6000, 1, 1), ("save", "ui/armsrace_level_up_e", 4000, .6, 1.4), ("whistle", "ui/counter_beep_done", 6000, .9, 1.9), ("catch", "physics/rubber/rubber_tire_impact_soft1", 1600, .8, 1.2), ("cheer", "ambient/anubis/anubis_crowd", 6000, .5, 1.2)): g.sound(n, f, far, v, p)
extra = f'<Panel id="score" class="Score Off" hittest="false"><Panel class="Side Red">{ui.T("s0", "Num")}</Panel><Panel class="Mid">{ui.T("clock", "Clock")}{ui.T("state", "State")}</Panel><Panel class="Side Blue">{ui.T("s1", "Num")}</Panel></Panel><Panel id="pens" class="Pens Off" hittest="false">{ui.T("pens0", "Pen PRed")}{ui.T("pens1", "Pen PBlue")}</Panel><Panel id="hitbox" class="Hit Off" hittest="false">{ui.T("hittext", "HitText")}</Panel>'
css = """.Score { horizontal-align: center; margin-top: 90px; flow-children: right; opacity: 1; transform: translateY(0px); SOFT }
.Score.Off { opacity: 0; transform: translateY(-80px); }
.Side { width: 92px; height: 78px; border-radius: 10px; }
.Red { background-color: #c92a3aee; }
.Blue { background-color: #2a62d0ee; }
.Num { horizontal-align: center; vertical-align: center; font-size: 54px; font-weight: bold; }
.Mid { width: 270px; height: 78px; flow-children: down; BOX }
.Clock { horizontal-align: center; margin-top: 4px; font-size: 36px; font-weight: bold; }
.State { horizontal-align: center; font-size: 19px; color: #ffd86a; }
.Pens { horizontal-align: center; margin-top: 176px; padding: 4px 10px; BOX flow-children: right; }
.Pens.Off { visibility: collapse; }
.Pen { width: 220px; font-size: 30px; font-weight: bold; text-align: center; }
.Hit { horizontal-align: center; vertical-align: center; margin-top: 150px; padding: 4px 18px; border-radius: 8px; background-color: #101a30b0; }
.Hit.Off { visibility: collapse; }
.HitText { font-size: 26px; font-weight: bold; color: #ffd86a; }
.PRed { color: #ff6a7c; }
.PBlue { color: #7fb0ff; }
"""
TESTS = (("bots", "8 BOTS"), ("kick", "KICK BOTS"), ("mine", "BALL TO ME"), ("red", "RED GOAL"), ("blue", "BLUE GOAL"), ("short", "10 SECONDS")); g.hud("stadium", ui.layout("stadium", "STADIUM", 6, 11, 3, extra, TESTS, room=True), ui.style(css))
g.b.probe((-1380, -760, -40), (1380, 700, 560), 96); g.b.probe((-1380, -1380, -40), (1380, -760, 560), 96); g.b.probe((-1380, 700, -40), (1380, 1100, 700), 96)
g.b.cubemap((0, 0, 260), (-1400, -760, -80), (1400, 1120, 1000), 1); g.b.cubemap((0, -1080, 160), (-1400, -1400, -80), (1400, -760, 700), 2)
def pictures():
    import numpy as np; from PIL import Image
    pic = lambda a: Image.fromarray(np.clip(a, 0, 255).astype("u1")); n = 1024; blade, patch = art.noise(n, 61, .8, (1, .5)), art.noise(n, 62, 2.1)[..., None]
    for name, a, b in (("st_grass_a", (74, 142, 52.), (98, 164, 62.)), ("st_grass_b", (54, 118, 42.), (74, 138, 50.))): lit(name, None, picture=pic((np.array(a) * (1 - patch) + np.array(b) * patch) * (.72 + .48 * blade)[..., None]), normal=art.bumps(blade, 2.4), rough=.95, surface="grass")
    lit("st_red", (206, 44, 52), line=1); lit("st_blue", (44, 88, 206), line=1); lit("st_crease", (150, 200, 240), line=1); grain, dune = art.noise(n, 71, .5), art.noise(n, 72, 2.2, (1, .45))
    lit("st_sand", None, picture=pic(np.array((226, 194, 134.)) * (.82 + .26 * dune + .10 * (grain - .5))[..., None]), normal=art.bumps(dune, 5), rough=.95, surface="sand"); crack = np.abs(art.noise(n, 73, 1.6) - .5); lit("st_ice", None, picture=pic(np.array((206, 228, 243.)) * (.94 + .06 * art.noise(n, 74, 2.4))[..., None] + 26 * np.clip(1 - crack / .012, 0, 1)[..., None]), rough=.16, surface="ice")
    lit("st_line", (240, 242, 236), line=1); glow("st_glass", (.80, .92, 1), alpha=.10)
    y, x = np.mgrid[:256, :256] % 32; rope = np.minimum(np.minimum(x, 32 - x), np.minimum(y, 32 - y)); glow("st_net", picture=pic(np.full((256, 256, 3), 250.)), mask=pic(np.clip(2.6 - rope, 0, 1) * 215))
    art.shiny("ball_white", illum=.10, rough=.4, color=(.86, .86, .84)); art.shiny("ball_gold", illum=.12, rough=.28, color=(.86, .55, .14)); art.shiny("ball_blue", illum=.10, rough=.35, color=(.10, .30, .72)); art.shiny("ball_seam", illum=.0, rough=.6, color=(.05, .05, .08))
def copies():
    """our own models are made for the addon jail_sky_games (models/build_models.sh), this one gets copies"""
    src = os.path.join(common.CS2, "content", "csgo_addons", "jail_sky_games"); files = [f"models/sky/{n}{e}" for n in {m[0] for m in g.models} for e in (".vmdl", ".obj", "_phys.obj")] + ["materials/sky_models/" + f for f in os.listdir(f"{src}/materials/sky_models") if f.endswith((".vmat", ".png"))]
    for f in files:
        a, b = f"{src}/{f}", f"{common.OUT}/{f}"
        if not os.path.exists(a): assert f.endswith("_phys.obj"), f + " is missing, run models/build_models.sh first"; continue
        os.makedirs(os.path.dirname(b), exist_ok=True)
        if not os.path.exists(b) or open(a, "rb").read() != open(b, "rb").read(): shutil.copy(a, b)
if __name__ == "__main__":
    if "--script" not in sys.argv: lit("dark", (30, 38, 56), line=1); glow("white"); art.materials(); h.materials(); pictures(); print("ball:", ball.make(common.OUT), "triangles"); copies()
    g.finish(dict(x=HX, y=HY, cut=CUT, mouth=MOUTH, bar=BAR, deep=DEEP, low=-200, court=COURT, area=AREA, spot=SPOT, glass=HIGH, gates=GATES, watch=[(x, 779 + 58 * j, 26 * (j + 1) + 4) for j in range(3) for x in range(-770, 771, 110)], room=T["room"], middle=mid, desks=[*T["desks"], (0, Y0 + 62, GZ + 42)]), T["spawn_t"], [(x, Y1 - 50, GZ + 4, 90) for x in range(-360, 361, 72)], moon=h.SUN, sun=(52, 128))
