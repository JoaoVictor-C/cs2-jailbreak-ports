"""Arenas, own test map: 10 small arenas for 1 against 1, a waiting room and a podium on the terrace in the south, five big arenas in the west (places.py). The wall between two of them goes down for 2 against 2 (four wide places). People watch from the walls. Look: heaven.py.
    python build_arenas.py [--script]      then build.sh arenas"""
import math, os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from common import *
import art, ui, places, heaven as h
from heaven import MARBLE, GOLD, PAVE, PLAZA, IVORY, SHINE, P2
g = Game("arenas"); R = random.Random(5); CLIP = "materials/tools/toolsplayerclip.vmat"
W, X, Y0, Y1, TOP, OUT_X, OUT_Y, THICK = 300, 750, 34, 714, 190, 860, 830, 8        # one arena, end of the arenas, from and to in y, height of the walls = floor of the people who watch, end of the island, half of a wall
CELLS = [((c - 2) * W, s * (Y0 + Y1) / 2) for s in (1, -1) for c in range(5)]; WIDE = [[0, 1], [2, 3], [5, 6], [7, 8]]; START = 285; GATE = 640        # GATE = half of the way to the terrace
def rim(lo, hi): g.b.link(g.cubes([((lo[0] - 3, lo[1] - 3, hi[2]), (hi[0] + 3, hi[1] + 3, hi[2] + 5))], GOLD))
# ---------------------------------------------------------------- floor, walls, the way on top
g.block((-OUT_X, -OUT_Y, -40), (OUT_X, OUT_Y, 0), PAVE)
for x0, y0, x1, y1 in ((-OUT_X, Y1, OUT_X, OUT_Y), (-OUT_X, -OUT_Y, OUT_X, -Y1), (-OUT_X, -Y1, -X, Y1), (X, -Y1, OUT_X, Y1), (-X, -Y0, X, Y0)): g.block((x0, y0, 0), (x1, y1, TOP), MARBLE)
for s in (1, -1):
    y0, y1 = sorted((s * Y0, s * Y1))
    for c in range(1, 5):
        x = -X + c * W; pair = [i for i, w in enumerate(WIDE) if (c - 1 + (0 if s > 0 else 5)) == w[0]]
        if pair: g.brush(f"door_{pair[0]}", [g.cube((x - THICK, y0, 0), (x + THICK, y1, TOP - 4)  , MARBLE), g.cubes([((x - THICK - 1, y0 + 1, z), (x + THICK + 1, y1 - 1, z + 6)) for z in (60, TOP - 14)], GOLD)], at=(0, 0, 0))
        else: g.block((x - THICK, y0, 0), (x + THICK, y1, TOP), MARBLE); rim((x - THICK, y0, 0), (x + THICK, y1, TOP - 4.5))
    g.block((-X, y0, TOP + 2), (X, y1, TOP + 12), CLIP)        # nobody drops in or climbs out, bullets and eyes go through
for x0, y0, x1, y1 in ((-X, Y1, X, Y1 + 8), (-X, -Y1 - 8, X, -Y1), (-X - 8, -Y1 - 8, -X, Y1 + 8), (X, -Y1 - 8, X + 8, Y1 + 8), (-X, Y0 - 8, X, Y0), (-X, -Y0, X, -Y0 + 8)): g.b.link(g.cubes([((x0, y0, TOP - .5), (x1, y1, TOP + 3))], GOLD))        # golden edge: here it goes down
for x0, y0, x1, y1 in ((-OUT_X, OUT_Y - 14, OUT_X, OUT_Y), (-OUT_X, -OUT_Y, -GATE, -OUT_Y + 14), (GATE, -OUT_Y, OUT_X, -OUT_Y + 14), (-OUT_X, -OUT_Y + 14, -OUT_X + 14, OUT_Y - 14), (OUT_X - 14, -OUT_Y + 14, OUT_X, OUT_Y - 14)):
    g.block((x0, y0, TOP), (x1, y1, TOP + 36), MARBLE); rim((x0, y0, 0), (x1, y1, TOP + 36)); g.block((x0, y0, TOP + 42), (x1, y1, TOP + 420), CLIP)
# the terrace: waiting room, desk, podium
TX, TY = 730, -1340; g.block((-TX, TY, TOP - 30), (TX, -OUT_Y, TOP), PAVE)
for x0, y0, x1, y1 in ((-TX, TY, TX, TY + 14), (-TX, TY + 14, -TX + 14, -OUT_Y), (TX - 14, TY + 14, TX, -OUT_Y)): g.block((x0, y0, TOP), (x1, y1, TOP + 36), MARBLE); rim((x0, y0, 0), (x1, y1, TOP + 36)); g.block((x0, y0, TOP + 42), (x1, y1, TOP + 420), CLIP)
ROOM = h.lobby(g, (-532, -1300, -92, -960), (400, -1240), TOP, halo=False)        # the cup stands there
for x in (-560, -190, 190, 560): h.cloud(g, x, -1230, TOP - 130, 210, R, balls=5)
# our own models (models/set_arenas.py): the cup floats behind the podium, the rest stands at the edge of the terrace, away from the room, the desk and the places in front of the podium
MR = random.Random(77); g.model("champion_cup", (400, -1470, TOP - 70), 90, 2, solid=False)
for dx in (-90, 0, 90): h.cloud(g, 400 + dx, -1470, TOP - 175, 170, MR, balls=4)
for x in (165, 635): g.model("brazier", (x, -1303, TOP), 90)
g.model("gong", (-690, -1150, TOP), 0); g.model("weapon_rack", (694, -1150, TOP), 180)
for x, y, yaw in ((-692, -1290, 0), (692, -1290, 180)): g.model("armor", (x, y, TOP), yaw)
# numbers and start plates
for i, (x, y) in enumerate(CELLS):
    for s in (-1, 1): g.b.link(g.cubes([((x - 60, y + s * START - 26, -.5), (x + 60, y + s * START + 26, .8))], GOLD)); g.b.link(g.cubes([((x - 55, y + s * START - 21, .2), (x + 55, y + s * START + 21, 1.2))], h.SOFT))
    k = 1 if y > 0 else -1; g.text(str(i + 1), (x, y + k * 338, 120), 270 if k > 0 else 90, 1.8, "196 138 40 255", "", 64)
# ---------------------------------------------------------------- cover: four kinds, the same in every arena, turned by 180 degrees for the other side. One entity per kind, it comes out of the floor
def both(boxes): return boxes + [(-x1, -y1, -x0, -y0, z) for x0, y0, x1, y1, z in boxes]
KINDS = [[(-62, -13, 62, 13, 124), *both([(76, -150, 134, -126, 52)])], [*both([(-142, -72, -30, -50, 124), (40, -176, 96, -154, 56)]), (-20, -20, 20, 20, 124)], [*both([(-86, -112, -50, -76, 130), (50, -112, 86, -76, 130)]), (-34, -11, 34, 11, 130)], [(-9, -120, 9, 120, 118), *both([(-142, 150, -84, 172, 56), (-60, -13, -9.5, 13, 56)])]]
COVERS = []
for i, kind in enumerate(KINDS):
    high = max(b[4] for b in kind) + 8; COVERS.append(high); solid, trim = [], []
    for x, y in CELLS:
        for x0, y0, x1, y1, z in kind: solid.append(g.cube((x + x0, y + y0, 0), (x + x1, y + y1, z), MARBLE)); trim.append(((x + x0 - 2, y + y0 - 2, z + .1), (x + x1 + 2, y + y1 + 2, z + 5)))
    g.brush(f"cover_{i}", solid + [g.cubes(trim, GOLD)], at=(0, 0, 0))
# ---------------------------------------------------------------- around it: columns, halos, wings, clouds
for s in (-1, 1):
    for x in range(-780, 781, 312): h.column(g, x, s * (OUT_Y + 26), -40, TOP + 330, 20); h.torus(g, (x, s * (OUT_Y + 26), TOP + 330), 34, 4, (0, 0, 1), SHINE, 24, 8)
    g.block((-830, s * (OUT_Y + 26) - 18, TOP + 290), (830, s * (OUT_Y + 26) + 18, TOP + 318), MARBLE); g.b.link(g.cubes([((-838, s * (OUT_Y + 26) - 24, TOP + 318), (838, s * (OUT_Y + 26) + 24, TOP + 328))], GOLD))
    for k, (long, a) in enumerate(((900, 78), (860, 62), (780, 46), (680, 30), (560, 14))):       # a wing at each end, spread along y
        for q in (-1, 1): t = math.radians(a); h.blade(g, (s * (OUT_X + 165 + 10 * k), q * (40 + 50 * k), 40 + 10 * k), (s * .12, q * math.cos(t), math.sin(t)), (0, q * math.sin(t), -math.cos(t)), long, 200, 30, 12)
    h.torus(g, (s * (OUT_X + 150), 0, 850), 130, 12, (1, 0, .15 * s), SHINE, 48, 10); g.prop(h.ANGEL, (s * (OUT_X + 98), 0, TOP + 210), 180 if s > 0 else 0, 1.4); x0, x1 = sorted((s * (OUT_X + 66), s * (OUT_X + 126))); g.block((x0, -60, -40), (x1, 60, TOP + 210), MARBLE)
    for y in range(-700, 701, 280): h.cloud(g, s * (OUT_X + 90), y, -90, 170, R, balls=4)
    for x in range(-700, 701, 280): h.cloud(g, x, s * (OUT_Y + 120), -90, 180, R, balls=4)
h.poly(g, [(-OUT_X - 130, -OUT_Y - 60), (OUT_X + 130, -OUT_Y - 60), (OUT_X + 130, OUT_Y + 60), (-OUT_X - 130, OUT_Y + 60)], -70, -40.2, MARBLE); art.island(g, art.ring(-OUT_X - 120, -OUT_Y - 50, OUT_X + 120, OUT_Y + 50, 36, 4, .03, cut=1.3), -70, 1000, 6, IVORY, rock=IVORY)
# boards on the short sides, desk
LINES = 9
for k, s in enumerate((-1, 1)):
    x = s * (OUT_X + 6); g.block((x - 8, -330, TOP + 70), (x + 8, 330, TOP + 330), M("dark")); [g.b.link(g.cubes([(lo, hi)], GOLD)) for lo, hi in (((x - 11, -342, TOP + 330), (x + 11, 342, TOP + 344)), ((x - 11, -342, TOP + 56), (x + 11, 342, TOP + 70)), ((x - 11, -342, TOP + 70), (x + 11, -330, TOP + 330)), ((x - 11, 330, TOP + 70), (x + 11, 342, TOP + 330)))]
    for i in range(LINES): g.text("", (x - s * 10, 0, TOP + 308 - 27 * i), 180 if s > 0 else 0, .41 if i else .5, "255 205 100 255" if not i else "255 255 255 255", f"board_{k}_{i}", 64)
DESKS = [(x, 0, TOP + 42) for x in (-805, 805)] + [(40, -1060, TOP + 42)]
for i, (x, y, z) in enumerate(DESKS): h.desk(g, x, y, z - 42, (180, 0, 270)[i])        # used from the side of the arenas, the board is behind it (João, 2026-12-27)
for q in places.PLACES: places.build(g, q, R)
# one landmark for each big arena (models/set_arenas_big.py), outside of its walls and not solid. North and south hang the names of the arenas, so there the thing floats above them
g.model("balloon", (-1850, 2020, 345), 270, 2.2, solid=False); g.model("moon", (-1850, -2030, 345), 90, 2.8, solid=False)
g.model("bull", (-3830, 1250, 150), 0, 3, solid=False); g.model("ice_castle", (-3850, -1250, 130), 0, 2.9, solid=False)
g.model("windmill", (-3240, 0, 100), 0, 2.4, solid=False); g.turning("mill_sails", "mill_sails", (-3240 + 41 * 2.4, 0, 100 + 122 * 2.4), "x", 14, size=2.4)
for x, y, z, r in ((-3830, 1250, 150, 190), (-3850, -1250, 130, 230), (-3240, 0, 100, 170)):
    for k in range(5): a = math.radians(72 * k + 20); h.cloud(g, x + .62 * r * math.cos(a), y + .62 * r * math.sin(a), z - .62 * r, r * .8, MR, balls=4)
SEATS = [(x, s * 772, TOP + 4, -90 * s) for x in range(-640, 641, 128) for s in (1, -1)] + [(s * 800, y, TOP + 4, 90 + 90 * s) for s in (1, -1) for y in range(-600, 601, 150) if abs(y) > 80] + [(x, 0, TOP + 4, 90) for x in range(-600, 601, 150)]
# ---------------------------------------------------------------- the range in the north: who has nobody to fight trains his aim there (João, 2026-12-28: 5 players in a 1 against 1). One lane for each, the script moves the targets
LANES, LX, RY, BACK = 10, 120, 1200, 1720; RW = LANES * LX / 2 + 20; g.block((-RW, RY - 90, TOP - 30), (RW, RY + 90, TOP), PAVE)
for x0, y0, x1, y1 in ((-RW, RY + 76, RW, RY + 90), (-RW, RY - 90, RW, RY - 76), (-RW, RY - 76, -RW + 14, RY + 76), (RW - 14, RY - 76, RW, RY + 76)): g.block((x0, y0, TOP), (x1, y1, TOP + 34), MARBLE); rim((x0, y0, 0), (x1, y1, TOP + 34)); g.block((x0, y0, TOP + 40), (x1, y1, TOP + 420), CLIP)
for i in range(1, LANES): x = -LANES * LX / 2 + i * LX; g.block((x - 4, RY - 76, TOP), (x + 4, RY + 76, TOP + 40), MARBLE); rim((x - 4, RY - 76, 0), (x + 4, RY + 76, TOP + 40)); g.block((x - 4, RY - 76, TOP + 46), (x + 4, RY + 76, TOP + 420), CLIP)
g.block((-RW - 40, BACK + 60, TOP - 60), (RW + 40, BACK + 76, TOP + 330), M("dark")); rim((-RW - 40, BACK + 60, 0), (RW + 40, BACK + 76, TOP + 330)); g.b.link(g.cubes([((-RW - 43, BACK + 57, TOP - 66), (RW + 43, BACK + 79, TOP - 60))], GOLD))
def plate(r, y0, y1, mat, n=20):
    """round target that looks to the south"""
    p = [(r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n)) for k in range(n)]; f = [((0, -1, 0), [(x, y0, z) for x, z in p], 0), ((0, 1, 0), [(x, y1, z) for x, z in reversed(p)], 0)]
    for k in range(n): (a, b), (c, d) = p[k], p[(k + 1) % n]; q = [(a, y0, b), (a, y1, b), (c, y1, d), (c, y0, d)]; t = 2 * math.pi * (k + .5) / n; f.append(((math.cos(t), 0, math.sin(t)), q, 0))
    return g.b.mesh(f, [mat], "none")
for i in range(LANES): x = -LANES * LX / 2 + (i + .5) * LX; k = g.brush(f"aim_{i}", [plate(22, 0, 5, GOLD), plate(18, -2, 0, M("white")), plate(9, -4, -2, M("dark"))], on=False, solid=False, color="255 90 80", at=(0, 0, 0)); g.text("", (x, BACK + 58, TOP + 300), 270, .28, "255 255 255 255", f"aimtext_{i}", 64)
g.text("AIM TRAINING", (0, BACK + 58, TOP + 372), 270, .8, "255 205 100 255", "", 64)
for x in range(-600, 601, 240): h.cloud(g, x, RY, TOP - 130, 190, R, balls=4); h.cloud(g, x, BACK + 68, TOP - 170, 190, R, balls=4)
RANGE = dict(lanes=[[-LANES * LX / 2 + (i + .5) * LX, RY, TOP + 4] for i in range(LANES)], y=BACK, z=[TOP + 40, TOP + 250], wide=44, size=22)
# ---------------------------------------------------------------- light, effects, sounds, screens
art.sky(g, (0, 0), tint="255 236 214", haze="255 226 190")
for k in range(4): g.lamp((-400 if k % 2 else 400, -372 if k < 2 else 372, TOP + 220), 260, 1000, "255 236 200", f"live_{k}", True)
for i in range(6): g.fx(f"confetti_{i}", "particles/pet_photo/confetti/photo_confetti.vpcf"); g.fx(f"spark_{i}", "particles/impact_fx/impact_spark_spray_large.vpcf")
for n, f, far, v, p in (("beep", "ui/counter_beep", 3500, .5, .9), ("go", "ui/counter_beep_done", 3500, .7, 1), ("round", "ui/armsrace_level_up_e", 3500, .35, 1.2), ("knock", "ui/armsrace_kill_01", 1200, .7, 1), ("win1", "ui/armsrace_level_up_e", 800, .5, 1), ("win", "ui/armsrace_level_up_e", 3500, .8, 1), ("party", "ui/chickens/photobooth_fx_confetti_01", 3500, .6, 1), ("click", "ui/menu_accept", 500, .6, 1)): g.sound(n, f, far, v, float(p))
T, BARS = ui.T, 20
side = lambda who, name, hp: f'<Panel class="Side {who}">{T(name, "Name")}<Panel class="Bars">{"".join(f"""<Panel id="{hp}{i}" class="Bar" />""" for i in (range(BARS) if who == "Foe" else range(BARS - 1, -1, -1)))}</Panel>{T("myhp" if who == "Me" else "foehp", "Hp")}</Panel>'
extra = f'<Panel id="duel" class="Duel Off" hittest="false">{side("Me", "mine", "me")}<Panel class="Mid">{T("clock", "Clock")}{T("arena", "Where")}</Panel>{side("Foe", "foe", "fo")}</Panel>'
extra += f'<Panel id="friendbox" class="Friend Off" hittest="false">{T("friend", "FriendName")}</Panel>'
css = """.Friend { horizontal-align: center; vertical-align: center; margin-top: 90px; opacity: 1; }
.Friend.Off { opacity: 0; }
.FriendName { font-size: 22px; font-weight: bold; color: #7dff9a; text-shadow: 0px 0px 6px 4.0 #000000; }
.Duel { horizontal-align: center; margin-top: 96px; padding: 8px 18px; flow-children: right; BOX opacity: 1; transform: translateY(0px); SOFT }
.Duel.Off { opacity: 0; transform: translateY(-70px); }
.Side { width: 400px; flow-children: down; }
.Name { font-size: 25px; font-weight: bold; }
.Me .Name { horizontal-align: right; color: #8fd0ff; }
.Foe .Name { horizontal-align: left; color: #ffb04a; }
.Bars { flow-children: right; margin-top: 3px; }
.Me .Bars { horizontal-align: right; }
.Bar { width: 17px; height: 16px; margin: 0px 1px; border-radius: 3px; background-color: #2a3150; transition-property: background-color; transition-duration: 0.2s; }
.Me .Bar.On { background-color: #4fb4ff; }
.Foe .Bar.On { background-color: #ff9d2e; }
.Hp { font-size: 20px; color: #d5daea; }
.Me .Hp { horizontal-align: right; }
.Mid { width: 170px; flow-children: down; }
.Clock { horizontal-align: center; font-size: 46px; font-weight: bold; color: #ffd86a; }
.Where { horizontal-align: center; font-size: 18px; color: #b9c0d8; }
"""
TESTS = (("bots", "8 BOTS"), ("kick", "KICK BOTS"), ("win", "I WIN"), ("all", "END ALL FIGHTS"), ("cover", "NEXT COVER"), ("seat", "TO A SEAT"), ("room", "TO THE ROOM"), ("walk", "NEXT BIG ARENA")); g.hud("arenas", ui.layout("arenas", "ARENAS", 7, 8, 4, extra, TESTS, room=True), ui.style(css))
g.b.probe((-4150, -2350, -100), (-900, 2350, 1000), 256); g.b.probe((-TX, TY, TOP - 10), (TX, -OUT_Y - 20, TOP + 330), 64); g.b.probe((-RW - 40, RY - 100, TOP - 20), (RW + 40, BACK + 90, TOP + 400), 64); g.b.probe((-OUT_X - 20, -OUT_Y - 20, -20), (OUT_X + 20, OUT_Y + 20, 620), 64); g.b.cubemap((0, 0, 330), (-OUT_X - 200, -OUT_Y - 200, -60), (OUT_X + 200, OUT_Y + 200, 1200), 1)
if __name__ == "__main__":
    if "--script" not in sys.argv: lit("dark", (30, 38, 56), line=1); glow("white"); lit("h_ice", (176, 214, 238), line=.9, every=128, rough=.06); lit("h_roof", (196, 92, 62), line=.8, every=64, rough=.7); art.materials(); h.materials()
    g.finish(dict(cells=CELLS, wide=WIDE, start=START, seats=SEATS, covers=COVERS, doors=[TOP + 6] * 4, kinds=KINDS, desks=DESKS, lines=LINES, bars=BARS, low=-120, big=places.data(), room=ROOM, range=RANGE, size=[W, X, Y0, Y1, TOP, THICK]), [(*p, 90) for p in ROOM["slots"][:16]], SEATS[24:34], moon=h.SUN, sun=(52, 128))
