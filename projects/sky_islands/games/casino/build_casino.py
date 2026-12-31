"""Casino: slot machines, a roulette table, blackjack, a race of animals and a shop. Only chips of this round, no money, nothing from outside.
    python build_casino.py [--script]      then classics.sh casino"""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from classic import *
Y1 = -640; g, T = begin("casino", Y1, doors=[(-620, -420), (420, 620)]); X, Y0, Y2 = 820, Y1, 760; FELT = M("ca_felt"); COLORS = ((.93, .27, .30), (.25, .55, .98), (.30, .82, .45), (.98, .80, .25))
for x0 in range(-820, 820, 410):
    for y0 in range(Y0, Y2, 350): slab(g, (x0, y0, -40), (x0 + 410, y0 + 350, 0))
for lo, hi in (((-X, Y2 - 14), (X, Y2)), ((-X, Y0), (-X + 14, Y2 - 14)), ((X - 14, Y0), (X, Y2 - 14))): g.block((*lo, 0), (*hi, 34), MARBLE); gold(g, (lo[0] - 3, lo[1] - 3, 34), (hi[0] + 3, hi[1] + 3, 40)); g.block((*lo, 40), (*hi, 700), CLIP)
art.island(g, art.ring(-X - 40, Y0 + 20, X + 40, Y2 + 40, 40, 8, .03, cut=1.3), -41, 900, 8, IVORY, rock=IVORY)
for x in range(-740, 741, 370): h.cloud(g, x, Y2 + 70, -120, 240, g.rnd, balls=5)
def pad(name, x, y, w, d, label, face=270, mat=WHITE): g.brush(name, [g.cubes([((x - w, y - d, .2), (x + w, y + d, 1.4))], mat)], solid=False, at=(0, 0, 0)); label and g.text(label, (x, y + d + 2, 60), face, .3, "255 255 255 255")
def post(x, y, z=40): h.lathe(g, (x, y, 0), [(13, z + 4), (13, z), (6, z - 6), (6, 8), (14, 0)], [GOLD, GOLD, MARBLE, GOLD], n=20); g.block((x - 9, y - 9, 0), (x + 9, y + 9, z), CLIP)
# slot machines along the west wall, look to the east
SLOTS = []
for i in range(6):
    y = -440 + 150 * i; x = -X + 60; g.block((x - 40, y - 46, 0), (x + 20, y + 46, 38), MARBLE); g.block((x - 40, y - 46, 38), (x + 6, y + 46, 104), M("dark")); gold(g, (x - 42, y - 48, 104), (x + 10, y + 48, 114)); gold(g, (x + 20.2, y - 40, 30), (x + 22, y + 40, 34)); g.brush(f"slot_{i}", [g.cubes([((x + 6.2, y - 38, 54), (x + 7, y + 38, 90))], M("ca_screen"))], solid=False, at=(0, 0, 0))
    for k in range(3): g.text("7", (x + 8.5, y - 24 + 24 * k, 72), 0, .32, "255 255 255 255", f"reel_{i}_{k}", 60)
    g.text("SLOTS", (x + 11, y, 109), 0, .1, "40 30 10 255"); h.lathe(g, (x + 14, y + 40, 38), [(5, 30), (5, 22), (2, 20), (2, 0)], [M("ca_red"), GOLD, GOLD], n=12); SLOTS.append([x + 8, y, 66])
# roulette table: a ring of 15 lights, a crystal in the middle, three fields to stand on
RX, RY, RR = -140, -120, 130; round_floor(g, (RX, RY), RR + 26, 0, 30, MARBLE, GOLD); h.lathe(g, (RX, RY, 30), [(8, 46), (22, 30), (8, 16), (36, 4), (60, 0)], [SHINE, GOLD, GOLD, MARBLE], n=28)
for i in range(15): a = 90 - 24 * i; at_ = lambda r, d: P2(r, a + d, (RX, RY)); g.brush(f"num_{i}", own(g, lambda: [h.poly(g, [at_(74, d), at_(RR + 18, d), at_(RR + 18, d + 5.5), at_(74, d + 5.5)], 30.2, 32, WHITE, physics="none") for d in (-11, -5.5, 0, 5.5)]), solid=False, at=(0, 0, 0))
for i, (dx, n) in enumerate(((-150, "RED  x2"), (0, "GOLD  x14"), (150, "BLACK  x2"))): pad(f"bet_{i}", RX + dx, -390, 62, 50, ""); plate(g, n, (RX + dx, -335, 16), 270, .3, w=128, h=44, up=9); g.text("", (RX + dx, -335, 35), 270, .22, "255 205 100 255", f"stake_{i}", 60)
plate(g, "", (RX, RY - 6, 130), 270, .5, "255 205 100 255", "roul", 330, 46); BETS = [[RX + dx, -390, 62, 50] for dx in (-150, 0, 150)]
# blackjack: two tables, three places each, an angel deals
SEATS = []; TABLES = []
for t, y in enumerate((-420, -110)):
    x = 560; h.poly(g, [(x + 34, y - 120), *(P2(120, 270 - 15 * k, (x + 34, y)) for k in range(1, 12)), (x + 34, y + 120)][::-1], 30, 38, FELT, GOLD, physics="convex_single"); h.lathe(g, (x + 4, y, 0), [(14, 30), (14, 6), (40, 0)], [MARBLE, GOLD], n=20); g.model("angel_seraph", (x + 110, y, 0), 180, .8, solid=False); plate(g, "BLACKJACK", (x + 96, y, 232), 180, .35, "255 205 100 255"); plate(g, "", (x + 60, y, 88), 180, .22, name=f"dealer_{t}", w=130, h=26)
    for s, a in enumerate((222, 180, 138)): sx, sy = P2(168, a, (x + 34, y)); pad(f"seat_{len(SEATS)}", sx, sy, 26, 26, ""); lx, ly = P2(92, a, (x + 34, y)); plate(g, "", (lx, ly, 48), a, .16, name=f"hand_{len(SEATS)}", w=70, h=16); SEATS.append([round(sx, 1), round(sy, 1), t])
# the race: four animals run to the east, in front of it four fields for the bets
RACE = dict(x0=-700, x1=660, y=[430 + 52 * i for i in range(4)], pads=[]); RUN = ("sheep", "bull", "swan", "serpent")
for i, (m, c) in enumerate(zip(RUN, COLORS)):
    y = RACE["y"][i]; g.b.link(g.cubes([((-740, y - 24, .2), (700, y + 24, .9))], M(f"ca_lane{i}"))); dynamic(g, f"racer_{i}", m, (-700, y, 1), 0, .5); x = -300 + 200 * i; pad(f"race_{i}", x, 330, 60, 34, ""); plate(g, m.upper(), (x, 368, 13), 270, .26, w=110, h=38, up=8); g.text("", (x, 368, 30), 270, .2, "255 205 100 255", f"odds_{i}", 60); RACE["pads"].append([x, 330, 60, 34])
g.b.link(g.cubes([((640, 404, .95), (650, 612, 1.6))], WHITE)); plate(g, "", (0, 640, 130), 270, .55, "255 205 100 255", "race", 420, 48)
g.block((-740, 396, 0), (700, 402, 22), MARBLE); g.block((-740, 396, 22), (700, 402, 300), CLIP)
# the shop on the east wall
SHOP = []
for i in range(5):
    y = 40 + 74 * i; x = X - 60; post(x, y); plate(g, "", (x - 4, y, 88), 180, .14, name=f"shop_{i}", w=62, h=32, up=-6); g.text("", (x - 4, y, 76), 180, .15, "255 205 100 255", f"price_{i}", 60); g.brush(f"goods_{i}", [g.cubes([((x - 11, y - 11, 44.2), (x + 11, y + 11, 47))], WHITE)], solid=False, at=(0, 0, 0)); SHOP.append([x, y, 48])
plate(g, "SHOP", (X - 52, 188, 138), 180, .5, "255 205 100 255")
for i, (m, up, tilt, k) in enumerate((("healthshot/weapon_healthshot", 48, 0, 2.6), (None, 0, 0, 0), ("grenade/smokegrenade/weapon_smokegrenade", 48, 0, 3), ("grenade/flashbang/weapon_flashbang", 48, 0, 3), ("glock18/weapon_pist_glock18", 56, 0, 2.4))):        # models of the game itself
    if m: g.prop(f"weapons/models/{m}.vmdl", (SHOP[i][0], SHOP[i][1], up), 90, k, probed=True)
    else: g.b.link(g.cubes([((SHOP[i][0] - 5, SHOP[i][1] - 9, 48), (SHOP[i][0] + 5, SHOP[i][1] + 9, 62)), ((SHOP[i][0] - 5, SHOP[i][1] - 9, 62.2), (SHOP[i][0] + 5, SHOP[i][1] - 4, 68)), ((SHOP[i][0] - 5, SHOP[i][1] + 4, 62.2), (SHOP[i][0] + 5, SHOP[i][1] + 9, 68))], M("ca_vest")))
# the guards look from a bridge in the north, over the race. One stair in the west
top = 224
for i in range(14): g.block((-806 + 32 * i, 650, 0), (-806 + 32 * (i + 1), 744, 16 * (i + 1)), PAVE)
x0 = -806 + 32 * 14; g.block((x0, 650, top - 20), (806, 746, top), PAVE); gold(g, (x0 - 3, 647, top - 28), (809, 749, top - 20.3)); g.block((x0, 650, top), (806, 658, top + 34), MARBLE); gold(g, (x0 - 2, 648, top + 34), (808, 660, top + 39)); [h.column(g, x, 700, 0, top - 28, 22) for x in (-250, 100, 450, 780)]
for x, y in ((-X + 40, Y0 + 60), (X - 40, Y0 + 60), (-400, 240), (420, 240)): h.column(g, x, y, 0, 300, 22); h.torus(g, (x, y, 316), 34, 4, (0, 0, 1), SHINE, 28, 8)
LINES = sign(g, 768, 330, False); art.sky(g, (0, 0), tint="255 236 214", haze="255 226 190"); lights(g, [(-480, -200, 380), (480, -200, 380), (-300, 400, 380), (400, 400, 380)]); h.finale(g)
for n, f, far, v, p in (("tick", "ui/counter_beep", 900, .25, 1.8), ("coin", "ui/menu_accept", 700, .6, 1.5), ("jack", "ui/armsrace_level_up_e", 4000, .8, 1.2), ("lose", "ui/armsrace_kill_01", 500, .35, .8), ("card", "ui/menu_accept", 500, .4, .8)): g.sound(n, f, far, v, p)
extra, css = ui.survive("CHIPS"); TESTS = (("bots", "8 BOTS"), ("kick", "KICK BOTS"), ("rich", "1000 CHIPS"), ("race", "RACE NOW"), ("jack", "JACKPOT"))
g.hud("casino", ui.layout("casino", "CASINO", 5, 8, 2, extra, TESTS, room=True), ui.style(css)); room(g, (-900, Y1 - 540, -60), (900, Y2 + 40, 620), 112)
def mats():
    lit("ca_felt", (22, 104, 74), line=1); lit("ca_red", (200, 30, 40), line=1); glow("ca_screen"); lit("ca_vest", (44, 54, 88), line=1)
    for i, c in enumerate(COLORS): lit(f"ca_lane{i}", tuple(255 * (.35 + .5 * v) for v in c), line=1)
done(g, T, dict(slots=SLOTS, bets=BETS, seats=SEATS, race=RACE, runners=[r.upper() for r in RUN], colors=[[round(255 * v) for v in c] for c in COLORS], shop=SHOP, lines=LINES, north=Y1, low=-260), mats)
