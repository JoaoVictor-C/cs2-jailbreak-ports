"""The full map in plain debug blocks (step 2 of ../../PLAN.md): main island, cells, armory, lighthouse with the sky table, 6 game islands, hide and run, sky climb, sky race rings.
    python build_sky_base.py            writes map and script into the addon jail_sky_islands (close the map sky_base in Hammer first)
    python build_sky_base.py --script   only the script: no build needed
Textures, sky and sounds come from ../sky_test1/build_sky_test1.py. SKY_OUT = other folder for a dry run. blocks.json = the shapes for the simulator."""
import json, math, os, shutil, struct, sys, wave
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.normpath(os.path.join(HERE, *[".."] * 4)); sys.path[:0] = [os.path.join(ROOT, "tools")]
import numpy as np
from scipy.spatial import ConvexHull
from meshgen import *
CS2 = r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive"; ADDON, MAP = "jail_sky_islands", "sky_base"
OUT = os.environ.get("SKY_OUT") or os.path.join(CS2, "content", "csgo_addons", ADDON); GAME = os.path.join(CS2, "game", "csgo_addons", ADDON); TEMPLATE = os.path.join(CS2, "content", "csgo_addons", "addon_template")
M = lambda n: f"materials/sky_test/{n}.vmat"
GRASS, ROCK, PATH, WALL, VINE, VINE2, RIM = (M(n) for n in ("grass", "rock", "path", "wall", "vine", "vine2", "rim"))
RED, YELLOW, GREEN, BLUE, WHITE, CLOUD, BLACK, STORM, MOON = (M(n) for n in ("red", "yellow", "green", "blue", "white", "cloud", "black", "storm", "moon")); INVIS = "materials/tools/toolsinvisible.vmat"
DOCKS = [("NW", -2400, 2700, 400), ("N", 0, 2700, 0), ("NE", 2400, 2700, -300), ("SW", -2400, -2700, -300), ("S", 0, -2700, 0), ("SE", 2400, -2700, 400)]
PIECE, WIDE, DEATH = 48, 96, -2100

b = Builder(os.path.join(TEMPLATE, "maps", "xxx_mapname_xxx.vmap")); E = b.E
b.keep({"info_map_parameters", "env_sky", "light_environment", "post_processing_volume", "info_player_start", "team_select", "end_of_match"})

# ---------------------------------------------------------------- shapes
def hull(points, materials, top=None):
    """Closed convex mesh around the points. Faces that look up get material number `top`."""
    P = np.array(points, float); h = ConvexHull(P); groups = {}
    for tri, eq in zip(h.simplices, h.equations): groups.setdefault(tuple(np.round(eq, 3) + 0.), set()).update(tri)
    faces = []
    for eq, ids in groups.items():
        n = np.array(eq[:3]); n /= np.linalg.norm(n); u = np.cross(n, (0, 0, 1.) if abs(n[2]) < .9 else (1., 0, 0)); u /= np.linalg.norm(u); v = np.cross(n, u); q = P[sorted(ids)]; c = q.mean(0)
        q = sorted(q.tolist(), key=lambda p: math.atan2(np.dot(p - c, v), np.dot(p - c, u))); faces.append((tuple(n), [tuple(p) for p in q], top if top is not None and n[2] > .9 else 0))
    return b.mesh(faces, materials, "convex_single")
BLOCKS = {}; MESH = {}; WHERE = ['fixed', (0, 0, 0)]     # every block, for the simulator: place -> [lo, hi] counted from the middle of that place
def cube(lo, hi, material):
    if material != 'materials/tools/toolstrigger.vmat': BLOCKS.setdefault(WHERE[0], []).append([[round(float(a - o), 1) for a, o in zip(p, WHERE[1])] for p in (lo, hi)])
    k = b.mesh(box(lo, hi), [material], "convex_single"); MESH[k] = BLOCKS.get(WHERE[0], [None])[-1]; return k
def cubes(list_of, material): return b.mesh([f for lo, hi in list_of for f in box(lo, hi)], [material], "none")      # many small boxes in one mesh, only to look at
def shift(p, o): return tuple(a + c for a, c in zip(p, o))
def rock(o, w, h, depth=64): return [cube(shift((-w / 2, -h / 2, -depth), o), shift((w / 2, h / 2, 0), o), GRASS)]      # an island is one block, its top at o. ONE material: with two CS2 makes no collision
def landing(o, side, x=0, edge=800): y = sorted((side * (edge - 160), side * (edge - 1))); return cube(shift((x - 90, y[0], -6), o), shift((x + 90, y[1], 2), o), PATH)
LOOK = dict(rendercolor="255 255 255", renderamt=255, lightmapstatic=0)
def brush(name, meshes, on=True, solid=True, at=None, parent="", color="255 255 255"):
    if not solid: BLOCKS["fixed"] = [q for q in BLOCKS.get("fixed", []) if not any(q is MESH.get(m) for m in meshes)]       # not a wall
    k = b.link(b.brush_entity({**dict(classname="func_brush", targetname=name, parentname=parent, Solidity=0 if solid else 1, spawnflags=2, StartDisabled=int(not on)), **LOOK, "rendercolor": color, "disableshadows": int(name.startswith(("sky_", "rain", "gust")) or name[-1:].isdigit() and not name.startswith(("v_", "rock_")))}, meshes))
    if at: set_origin(E[k], *at)
    return k
def text(message, pos, ang, px, color="255 255 255 255", name="", parent=""):
    k = b.text(message, pos, ang, px, color); setp(E, E[k], "targetname", name); setp(E, E[k], "parentname", parent); return k


FONT = dict(A="01110 10001 10001 11111 10001 10001 10001", C="01111 10000 10000 10000 10000 10000 01111", E="11111 10000 10000 11110 10000 10000 11111", H="10001 10001 10001 11111 10001 10001 10001", I="11111 00100 00100 00100 00100 00100 11111", L="10000 10000 10000 10000 10000 10000 11111",
    N="10001 11001 10101 10011 10001 10001 10001", O="01110 10001 10001 10001 10001 10001 01110", P="11110 10001 10001 11110 10000 10000 10000", R="11110 10001 10001 11110 10100 10010 10001", S="01111 10000 10000 01110 00001 00001 11110", T="11111 00100 00100 00100 00100 00100 00100", U="10001 10001 10001 10001 10001 10001 01110", W="10001 10001 10001 10101 10101 11011 10001")
def sign(word, o, x, y, px=9):
    """Name of the island as real blocks, on both sides of a board. Texts do not follow a moving island."""
    n = len(word) * 6 - 1; w = n * px / 2 + 20; B = []
    for i, c in enumerate(word):
        for r, row in enumerate(FONT[c].split()):
            for k, bit in enumerate(row):
                if bit == "1":
                    for side in (-1, 1): cx = -side * (i * 6 + k - n / 2 + .5) * px; z = 210 - r * px; B.append((shift((x + cx - px / 2 + .1, y + (4 if side > 0 else -6), z - px / 2 + .1), o), shift((x + cx + px / 2 - .1, y + (6 if side > 0 else -4), z + px / 2 - .1), o)))
    return [cube(shift((x - w, y - 4, 130), o), shift((x + w, y + 4, 230), o), WHITE)] + [cube(shift((x + e * w * .8 - 5, y - 4, 0), o), shift((x + e * w * .8 + 5, y + 4, 130), o), WALL) for e in (-1, 1)] + [cubes(B, BLACK)]

# ================================================================ main island
for k in rock((0, 0, 0), 3200, 1800): b.link(k)
def solid(lo, hi, m=WALL): b.link(cube(lo, hi, m))
for side in (-1, 1):
    for x in (-1150, 0, 1150): b.link(landing((0, 0, 0), side, x, 900))
for y in (0, -300): solid((-1599, y - 90, -6), (-1440, y + 90, 2), PATH); solid((1440, y - 90, -6), (1599, y + 90, 2), PATH)

# ---- cells: 2 floors with 6 cells, bars to the yard (north) and to the sky (south)
CX = [-1180 + 150 * i for i in range(7)]; L, Rr = CX[0] - 8, CX[-1] + 8; CELLS = []; SPAWN_T = []
for floor, z in enumerate((0, 142)):
    H = z + 126
    for x in CX: solid((x - 8, -640, z), (x + 8, -460, H))
    solid((L, -648, z), (Rr, -640, z + 24))
    for i in range(6 * 5): x = CX[0] + 15 + 30 * i; solid((x - 3, -647, z + 24), (x + 3, -641, H), RIM)
    for i, x in enumerate(CX[:6]):
        for k in range(4): solid((x + 14 + 18 * k, -460, z), (x + 20 + 18 * k, -454, H), RIM)
        n = f"cell_{len(CELLS)}"; c = (x + 110, -449, z + 63); brush(n, [cube((x + 83 + 16 * k, -452, z), (x + 89 + 16 * k, -446, H - 1), YELLOW) for k in range(4)] + [cube((x + 79, -451, z + 58), (x + 141, -447, z + 66), YELLOW)], at=c); CELLS.append(dict(name=n, at=list(c), to=[c[0] - 66, c[1], c[2]]))
        SPAWN_T += [(x + 75 + d, -550, z + 4) for d in (-42, 0, 42)]
solid((L, -648, 126), (Rr, -350, 142)); solid((L, -648, 268), (Rr, -440, 282)); solid((L, -354, 142), (Rr, -350, 178), RIM); solid((L, -440, 142), (L + 4, -354, 178), RIM)
for i in range(8): solid((Rr + 24 * i, -460, 0), (Rr + 24 * i + 24, -350, 142 - 16 * (i + 1) + 2), PATH)
text("CELLS", (-730, -349, 120), (0, 180, 90), .35, "20 20 20 255")

# ---- armory: one room, two doors for guards, guns on the wall
AX, AY = (1270, 1590), (330, 830); DOORS = []; GUNS = []; T = 14; W, H = 72, 150
solid((AX[0], AY[1] - T, 0), (AX[1], AY[1], H)); solid((AX[1] - T, AY[0], 0), (AX[1], AY[1] - T, H)); solid((AX[0], AY[0], H), (AX[1], AY[1], H + T))
solid((AX[0], AY[0], 0), (AX[0] + 124, AY[0] + T, H)); solid((AX[0] + 124 + W, AY[0], 0), (AX[1] - T, AY[0] + T, H)); solid((AX[0] + 124, AY[0], 112), (AX[0] + 124 + W, AY[0] + T, H))
solid((AX[0], AY[0] + T, 0), (AX[0] + T, 600, H)); solid((AX[0], 600 + W, 0), (AX[0] + T, AY[1] - T, H)); solid((AX[0], 600, 112), (AX[0] + T, 600 + W, H))
def door(name, lo, hi, way): c = [(a + e) / 2 for a, e in zip(lo, hi)]; brush(name, [cube(lo, hi, BLUE)], at=c); DOORS.append(dict(name=name, at=c, to=[a + e for a, e in zip(c, way)]))
door("door_south", (AX[0] + 124, AY[0] + 4, 0), (AX[0] + 124 + W, AY[0] + 10, 112), (0, 0, 108)); door("door_west", (AX[0] + 4, 600, 0), (AX[0] + 10, 600 + W, 112), (0, 0, 108))
def gun(weapon, label, at, face, guards=False):
    """A colored plate on the wall. face = the way the plate looks."""
    x, y, z = at; fx, fy = face; s = (3 if fx else 22, 3 if fy else 22); b.link(cube((x - s[0], y - s[1], z - 12), (x + s[0], y + s[1], z + 12), RED if guards else GREEN)); GUNS.append(dict(weapon=weapon, at=list(at), guards=guards))
    text(label, (x + fx * 3.5, y + fy * 3.5, z), (0, {(-1, 0): 270, (1, 0): 90, (0, -1): 0, (0, 1): 180}[face], 90), .12, "10 10 10 255")
for i, (w, l) in enumerate((("ak47", "AK-47"), ("m4a1", "M4A4"), ("m4a1_silencer", "M4A1-S"), ("awp", "AWP"), ("p90", "P90"), ("xm1014", "XM1014"))): gun("weapon_" + w, l, (AX[1] - T - 3, 400 + 62 * i, 62), (-1, 0))
for i, (w, l) in enumerate((("deagle", "DEAGLE"), ("usp_silencer", "USP-S"), ("healthshot", "HEALTH"), ("hegrenade", "GRENADE"))): gun("weapon_" + w, l, (1315 + 60 * i, AY[1] - T - 3, 62), (0, -1))
SPAWN_CT = [(1330 + 60 * i, 400 + 70 * j, 4) for j in range(5) for i in range(4)]; text("ARMORY", (1340, AY[0] - 1, 135), (0, 0, 90), .3, "20 20 20 255")

# ---- lighthouse: open below, the sky table on top. Wind lifts you up
LX, LY, LZ = 800, 480, 320
for x in (-160, 160):
    for y in (-160, 160): solid((LX + x - 20, LY + y - 20, 0), (LX + x + 20, LY + y + 20, LZ - 16), WHITE)
solid((LX - 180, LY - 180, LZ - 16), (LX + 180, LY + 180, LZ))
for lo, hi in (((-180, 176), (180, 180)), ((-180, -180), (-176, 176)), ((176, -180), (180, 176)), ((-176, -180), (-70, -176)), ((70, -180), (176, -176))): solid((LX + lo[0], LY + lo[1], LZ), (LX + hi[0], LY + hi[1], LZ + 36), RIM)
TABLE = (LX, LY + 40, LZ + 40); b.link(cube((LX - 110, TABLE[1] - 56, LZ), (LX + 110, TABLE[1] + 56, LZ + 40), WALL)); PADS = {}
def pad(name, x, y, label, color, at=None):
    c = at or (LX + x, TABLE[1] + y, LZ + 43); PADS[name] = c; brush("pad_" + name, [cube((c[0] - 9, c[1] - 9, c[2] - 3), (c[0] + 9, c[1] + 9, c[2] + 3), WHITE)], solid=False, color=color); text(label, (c[0], c[1], c[2] + 3.4), (0, 0, 0), .045, "10 10 10 255", "padtext_" + name)
for i, (n, x, y, z) in enumerate(DOCKS): pad(str(i), x * .012 - 12, y * .012, n, "120 120 120")
pad("6", -70, 0, "W", "120 120 120"); pad("7", 46, 0, "E", "120 120 120"); pad("cells", -92, 32, "CELLS", "255 220 60"); pad("shuffle", 86, 32, "SHUFFLE", "255 90 60"); pad("weather", 86, 0, "WEATHER", "70 150 255"); pad("speed", 86, -32, "SPEED", "255 220 60")
solid((1284, 700, 0), (1310, 730, 40)); pad("cells_armory", 0, 0, "CELLS", "255 220 60", (1297, 715, 43))
text("SKY TABLE   press E", (LX, TABLE[1] + 48, TABLE[2] + .3), (0, 0, 0), .1, "10 10 10 255")

# ================================================================ west: hide and run. Prisoners start in the south, the sniper stands in the north
for o, w, h in (((-5400, 0, 0), 3000, 4400), ((4300, 0, 0), 1400, 1400)):
    for k in rock(o, w, h): b.link(k)
for y in (0, -300): solid((-4060, y - 90, -6), (-3901, y + 90, 2), PATH); solid((3601, y - 90, -6), (3760, y + 90, 2), PATH)
import random; R = random.Random(7); HX, HW, HL = -4700, 300, 1500; COVER = []
for e in (-1, 1): solid((HX + e * (HW + 8) - 8, -HL, 0), (HX + e * (HW + 8) + 8, HL + 60, 220))
solid((HX - HW, -HL - 40, -6), (HX + HW, -HL, 2), RED); solid((HX - HW, HL - 60, -6), (HX + HW, HL, 2), GREEN)
for i in range(12):       # rows of cover, 220 apart, always enough for a way through. Low ones only help when you duck
    y = -HL + 200 + 220 * i; places = [-200, 0, 200] if i % 2 else [-100, 100]
    for x in places: w = R.choice((90, 110, 130)) / 2; h = 58 if R.random() < .3 else 100; c = HX + x + R.randint(-25, 25); COVER.append([c - w, c + w, y, h]); solid((c - w, y - 14, 0), (c + w, y + 14, h), PATH if h > 60 else VINE)
solid((HX - 200, HL + 80, 0), (HX + 200, HL + 260, 128)); solid((HX - 200, HL + 80, 128), (HX + 200, HL + 86, 168), RIM)
for i, h in enumerate((96, 64, 32)): solid((HX - 60, HL + 260 + 50 * i, 0), (HX + 60, HL + 310 + 50 * i, h), PATH)
solid((HX + 190, HL + 160, 128), (HX + 200, HL + 220, 210)); gun("weapon_awp", "AWP", (HX + 187, HL + 190, 180), (-1, 0), True)
text("HIDE AND RUN\nreach the green line", (HX - HW - 17, -1200, 130), (0, 270, 90), .5, "20 20 20 255"); text("HIDE AND RUN\nstart: walk south", (HX + HW + 17, 0, 130), (0, 90, 90), .5, "20 20 20 255")

# ================================================================ east: sky climb. A spiral of blocks around a column, 4 parts, one portal for each part
KX, KY, KR = 4300, 0, 420; STAGES = [("EASY", 16, 100, 60, 30, VINE), ("MEDIUM", 16, 84, 90, 38, YELLOW), ("HARD", 14, 68, 115, 44, BLUE), ("EXTREME", 12, 54, 135, 48, RED)]; CLIMB = []; PORTALS = []
ang, z = math.radians(100), 8.; ring = lambda a: (KX + KR * math.cos(a), KY + KR * math.sin(a)); chord = lambda d: 2 * math.asin(d / 2 / KR); BAL = 180
def stand(a, z, size, m): x, y = ring(a); solid((x - size / 2, y - size / 2, z - 16), (x + size / 2, y + size / 2, z), m); return [round(x, 1), round(y, 1), z]
start = stand(ang, z, BAL, WHITE)
for i, (n, count, size, gap, rise, m) in enumerate(STAGES):
    steps = [[*start, BAL]]; last = BAL
    for k in range(count + 1): s = size if k < count else BAL; ang += chord((last + s) / 2 + gap); z += rise; c = stand(ang, z, s, m if k < count else WHITE); steps.append([*c, s]); last = s
    p = (3700, 240 + 125 * i, 2); brush(f"portal_{i}", [cube((p[0] - 40, p[1] - 40, 0), (p[0] + 40, p[1] + 40, 3), WHITE)], solid=False, color="90 90 90"); solid((3620, p[1] - 12, 0), (3640, p[1] + 12, 48)); solid((3620, p[1] - 8, 48), (3640, p[1] + 8, 64), YELLOW)
    text(n, (3641, p[1], 30), (0, 90, 90), .12, "10 10 10 255"); PORTALS.append(dict(name=n, pad=list(p), button=[3630, p[1], 56], to=[start[0], start[1], start[2] + 4])); CLIMB.append(dict(name=n, gap=gap, rise=rise, steps=steps)); start = c
solid((KX - 200, KY - 200, 0), (KX + 200, KY + 200, z)); x, y = start[:2]; TOP = z
solid((min(KX, x) if abs(x - KX) > abs(y - KY) else x - 40, min(KY, y) if abs(y - KY) >= abs(x - KX) else y - 40, z - 12), (max(KX, x) if abs(x - KX) > abs(y - KY) else x + 40, max(KY, y) if abs(y - KY) >= abs(x - KX) else y + 40, z - .5), PATH)
text("SKY CLIMB", (KX - 201, 0, 300), (0, 270, 90), 1, "20 20 20 255")

# ---- sky race: rings to see the size of the way. Only to look at
RINGS = []
for i in range(12):
    a = math.tau * i / 12; c = (3400 * math.cos(a), 4000 * math.sin(a), 1250 + 220 * math.sin(3 * a)); way = np.array((-3400 * math.sin(a), 4000 * math.cos(a), 0)); way /= np.linalg.norm(way); s = np.array((way[1], -way[0], 0)); RINGS.append([round(v, 1) for v in c])
    b.link(cubes([(tuple(q - 14), tuple(q + 14)) for t in range(18) for q in [np.array(c) + s * 150 * math.cos(math.tau * t / 18) + np.array((0, 0, 150 * math.sin(math.tau * t / 18)))]], YELLOW))

# ================================================================ the 6 game islands. Every position counts from the middle. Keep free: landings (x +-90, y 640 to 800) and the strip y -680 to -600
def C(o, x0, y0, x1, y1, z0, z1, m=WALL): return cube(shift((x0, y0, z0), o), shift((x1, y1, z1), o), m)
def watch(o, x, y): return [C(o, x - 60, y - 60, x + 60, y + 60, 0, 108), C(o, x - 40, y - 100, x + 40, y - 60, 0, 72, PATH), C(o, x - 40, y - 140, x + 40, y - 100, 0, 36, PATH)]      # a stand for the guard
def colors(o): return [C(o, -450, -450, 450, 450, 0, 8, PATH), C(o, -300, 520, 300, 532, 0, 260, WHITE)] + watch(o, -640, 0)
def arenas(o):
    x = [-725 + 290 * i for i in range(6)]; m = [C(o, a - 6, -560, a + 6, 560, 0, 110) for a in x] + [C(o, -719, y - 6, 719, y + 6, 0, 109) for y in (-554, 0, 554)]
    return m + [C(o, a + 105, y - 10, a + 185, y + 10, 0, 54, PATH) for a in x[:5] for y in (-280, 280)]
def race(o):        # 100 above the ground. Who falls is out
    way = [(-450, y) for y in range(-300, 451, 150)] + [(-300, 450), (-150, 450)] + [(-150, y) for y in range(300, -451, -150)] + [(0, -450), (150, -450)] + [(150, y) for y in range(-300, 451, 150)] + [(300, 450)]
    return [C(o, -540, -560, -360, -370, 0, 100, WHITE), C(o, -600, -520, -540, -420, 0, 68, PATH), C(o, -660, -520, -600, -420, 0, 34, PATH), C(o, 370, 340, 600, 560, 0, 100, WHITE)] + [C(o, x - 50, y - 50, x + 50, y + 50, 84, 100, (GREEN, BLUE)[i % 2]) for i, (x, y) in enumerate(way)] + watch(o, 500, -100)
def wipeout(o):     # start, big balls, wall with fists, river with logs, end
    return [C(o, -700, -500, -500, -300, 0, 100, WHITE), C(o, -640, -560, -560, -500, 0, 50, PATH)] + [C(o, -460 + 170 * i, -460, -350 + 170 * i, -350, 0, 100, RED) for i in range(5)] + [C(o, 400, -480, 600, -300, 0, 100, WHITE), C(o, 450, -300, 550, 200, 84, 100, PATH), C(o, 560, -260, 580, 160, 100, 260, WALL), C(o, 400, 200, 600, 400, 0, 100, WHITE),
        C(o, -400, 180, 400, 480, 0, 6, BLUE)] + [C(o, 280 - 150 * i, 200 + 60 * (i % 3), 370 - 150 * i, 320 + 60 * (i % 3), 84, 100, PATH) for i in range(5)] + [C(o, -640, 200, -400, 440, 0, 100, WHITE)] + watch(o, 0, -60)
def slither(o): return [C(o, -550, -550, 550, 550, 0, 4, BLACK)] + [C(o, *q, 0, 24, RIM) for q in ((-566, -566, 566, -550), (-566, 550, 566, 566), (-566, -550, -550, 550), (550, -550, 566, 550))]
def hall(o):
    m = [C(o, -650, -550, -634, 550, 0, 200), C(o, 634, -550, 650, 550, 0, 200), C(o, -650, -550, 650, 550, 200, 214)]
    for y in (-550, 534): m += [C(o, -634, y, -60, y + 16, 0, 200), C(o, 60, y, 634, y + 16, 0, 200), C(o, -60, y, 60, y + 16, 120, 200)]
    m += [C(o, -600 + 60 * i, 500, -560 + 60 * i, 530, 0, 120, BLACK) for i in range(8)]                    # guitar hero, 8 side by side
    m += [C(o, x - 40, y - 40, x + 40, y + 40, 0, 40, WHITE) for x in (-400, -150) for y in (-250, 50)]     # board games
    return m + [C(o, 590, -400 + 110 * i, 630, -330 + 110 * i, 0, 110, RED) for i in range(8)]              # frog, pinball ...
ISLANDS = [("colors", "255 210 200", colors), ("arenas", "255 235 190", arenas), ("race", "210 255 200", race), ("wipeout", "200 255 245", wipeout), ("slither", "205 215 255", slither), ("hall", "240 205 255", hall)]; PANEL = [150, -711, 80]
for i, (n, color, game) in enumerate(ISLANDS):
    o = DOCKS[i][1:]; name = "island_" + n; WHERE[:] = [n, o]; meshes = rock(o, 1600, 1600) + [landing(o, 1), landing(o, -1)] + game(o) + sign(n.upper(), o, -480, -730) + sign(n.upper(), o, 480, 730) + [C(o, 126, -708, 174, -690, 0, 110)]
    k = b.link(b.brush_entity({**dict(classname="func_tracktrain", targetname=name, target=f"way_{i}_dock", spawnflags=531, startspeed=900, speed=0, velocitytype=0, orientationtype=0, wheels=50, height=0, bank=0, dmg=0), **LOOK, "rendercolor": color}, meshes)); set_origin(E[k], *o)
    WHERE[:] = ["panels", o]; brush("panel_" + n, [C(o, 126, -714, 174, -708, 60, 100, YELLOW)], parent=name); WHERE[:] = ["fixed", (0, 0, 0)]
FAR = []
for i, (n, x, y, z) in enumerate(DOCKS):
    s = 1 if y > 0 else -1; far = (x * 1.35, y + s * 2700, z - 1300); FAR.append(far)
    for part, pos, nxt in (("far", far, f"way_{i}_dock"), ("dock", (x, y, z), "")): b.point(dict(classname="path_track", targetname=f"way_{i}_{part}", speed=0, spawnflags=0, orientationtype=0, **({"target": nxt} if nxt else {})), pos)
    b.point(dict(classname="radar_element", targetname=f"radar_{i}", element_type=0, element_color=i % 5 + 1, team_filter=0), (x, y, z + 100))

# ---------------------------------------------------------------- roads: pieces between two cross sections, so there is never a step or a gap
ROADS = []
def smooth(points, step=8):
    """Curve through all points (Catmull-Rom), as a list of places 8 units apart."""
    P = [np.array(p, float) for p in points]; P = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]; L = []
    for a, c, d, e in zip(P, P[1:], P[2:], P[3:]):
        for i in range(60): t = i / 60; L.append(.5 * (2 * c + (d - a) * t + (2 * a - 5 * c + 4 * d - e) * t * t + (3 * c - a - 3 * d + e) * t ** 3))
    return L + [P[-2]]
def bezier(p, q, r, s, n=200): p, q, r, s = (np.array(x, float) for x in (p, q, r, s)); return [(1 - t) ** 3 * p + 3 * (1 - t) ** 2 * t * q + 3 * (1 - t) * t * t * r + t ** 3 * s for t in (i / n for i in range(n + 1))]
def cut(line, piece=PIECE):
    d = [0]; line = np.array(line)
    for p, q in zip(line, line[1:]): d.append(d[-1] + np.linalg.norm(q - p))
    n = max(1, round(d[-1] / piece)); at = np.linspace(0, d[-1], n + 1); return np.stack([np.interp(at, d, line[:, a]) for a in range(3)], 1), d[-1]
def road(name, kind, parts):
    """Every piece twice: NAME_0 is what you walk on (invisible, never moves), v_NAME_0 is what you see (free to shake and fall).
    parts = [(line, distance at its start, width, piece numbers that are missing)]. Pieces are named NAME_0, NAME_1 ..."""
    pieces = []; total = 0
    for line, start, wide, missing in parts:
        C, length = cut(line); n = len(C) - 1; side = []
        for i in range(n + 1): d = C[min(n, i + 1)] - C[max(0, i - 1)]; s = np.array((d[1], -d[0], 0)); side.append(s / np.linalg.norm(s))
        for i in range(n):
            if i in missing: continue
            q = [C[j] + side[j] * w + (0, 0, z) for j in (i, i + 1) for w in (-wide / 2, wide / 2) for z in (0, -9)]; both = lambda m: [hull(q, [m[0]])] + ([hull([C[j] + side[j] * (e * (wide / 2 - v)) + (0, 0, z) for j in (i, i + 1) for v in (0, 6) for z in (-9, 20)], [m[1]]) for e in (-1, 1)] if kind == "warden" else [])
            mid = (C[i] + C[i + 1]) / 2; brush(f"{name}_{len(pieces)}", both((INVIS, INVIS)), on=False, at=tuple(mid)); brush(f"v_{name}_{len(pieces)}", both((VINE if len(pieces) % 2 else VINE2, RIM)), on=False, solid=False, at=tuple(mid)); a, e = start + length * i / n, start + length * (i + 1) / n; total = max(total, e)
            pieces.append(dict(s=round(a, 1), e=round(e, 1), a=[round(float(v), 1) for v in C[i]], b=[round(float(v), 1) for v in C[i + 1]], w=wide))
    ends = [min(pieces, key=lambda p: p["s"])["a"], max(pieces, key=lambda p: p["e"])["b"]]
    brush("bud_" + name, [hull([shift(ends[0], (r * x, r * y, 34 + r * z)) for r in (13,) for x, y, z in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1.4), (0, 0, -1.4))], [YELLOW])], on=False, solid=False, at=shift(ends[0], (0, 0, 34)))
    ROADS.append(dict(name=name, kind=kind, pieces=pieces, length=round(total, 1), ends=ends)); return pieces
for i, (n, x, y, z) in enumerate(DOCKS):
    s = 1 if y > 0 else -1; sx = 1150 * (x > 0) - 1150 * (x < 0); p, q = (sx, 900 * s, 2), (x, y - 800 * s, z + 2)
    road(f"road{i}", "warden", [(bezier(p, (sx, 1300 * s, 2 + z * .12), (x, y - 1200 * s, z * .88 + 2), q), 0, WIDE, ())]); ROADS[-1]["label"] = n
for i, (n, e, far) in enumerate((("W", -1, 3900), ("E", 1, 3600)), 6):     # calm roads to the two islands that never move. They hang low, the wild roads pass above
    road(f"road{i}", "warden", [(bezier((1600 * e, -300, 2), (e * 2200, -300, -90), (e * (far - 600), -300, -90), (far * e, -300, 2)), 0, WIDE, ())]); ROADS[-1].update(label=n, fixed=True)
EAST = [(1600, 0, 2), (1900, 0, 14), (2200, 330, 90), (2620, 480, 150), (2960, 190, 185), (2760, -230, 175), (2940, -580, 130), (3330, -480, 60), (3480, -120, 14), (3600, 0, 2)]
road("east", "wild", [(smooth(EAST), 0, WIDE, (38, 39, 40))]); b.link(cube((2560, 50, -300), (2760, 250, 330), ROCK))
trunk = [(-1600, 0, 2), (-1850, 0, 20), (-2100, 0, 40)]; short = [(-2100, 0, 40), (-2500, -60, 60), (-3000, -60, 60), (-3400, 0, 40)]; long = [(-2100, 0, 40), (-2350, 260, 60), (-2750, 400, 90), (-3150, 260, 60), (-3400, 0, 40)]; end = [(-3400, 0, 40), (-3650, 0, 20), (-3900, 0, 2)]
T, SH, LO = (cut(smooth(q))[1] for q in (trunk, short, long)); road("west", "wild", [(smooth(trunk), 0, WIDE, ()), (smooth(short), T, 44, (8, 9, 17, 18, 19)), (smooth([(x, y, z - .5) for x, y, z in long]), T, WIDE, ()), (smooth(end), T + (SH + LO) / 2, WIDE, ())])
for r in ROADS[8:]:       # a seed at both ends: the way back grows too
    for j, p in enumerate(r["ends"]): s = -1 if (j == 0) == (p[0] > 0) else 1; q = (p[0] + s * 60, 70, 2); r.setdefault("seeds", []).append(list(q)); brush(f"seed_{r['name']}_{j}", [cube(shift(q, (-14, -14, 0)), shift(q, (14, 14, 40)), GREEN)])
    x = 1450 if r["name"] == "east" else -1450; text({"east": "WILD ROAD EAST\ncurves and a jump", "west": "WILD ROAD WEST\nleft or right?"}[r["name"]] + "\nE on the seed, then RUN", (x, 190, 90), (0, 270 if x > 0 else 90, 90), .3, "255 220 60 255"); b.link(cube(*[(x + (2 if x > 0 else -8), 105, 40), (x + (8 if x > 0 else -2), 275, 140)], BLACK))

# ---------------------------------------------------------------- mushroom, wind, falling rocks, ledges
MUSHROOM = (640, -460); b.link(cube((MUSHROOM[0] - 48, MUSHROOM[1] - 48, 0), (MUSHROOM[0] + 48, MUSHROOM[1] + 48, 46), RED))
for k in rock((930, -460, 420), 300, 300): b.link(k)
ROCKS = []
for i in range(5): c = (933 + 133 * i, 2700 + (45 if i % 2 else -45), -50 - 50 * i); ROCKS.append(c); brush(f"rock_{i}", [cube(shift((-48, -48, -32), c), shift((48, 48, 0), c), PATH)], at=c)
RIDES = []; LEAVES = 8
def wind(name, pad_at, points, speed):
    line, length = cut(smooth(points), 40); x, y, z = pad_at; b.link(cube((x - 56, y - 56, z - 20), (x + 56, y + 56, z + 3), BLUE))
    for i in range(LEAVES): p = tuple(float(v) for v in line[i * len(line) // LEAVES]); brush(f"leaf_{name}_{i}", [cube(shift(p, (-6, -6, -6)), shift(p, (6, 6, 6)), WHITE)], solid=False, at=p)
    RIDES.append(dict(name=name, pad=[x, y, z], line=[[round(float(v), 1) for v in p] for p in line], length=round(length, 1), speed=speed))
wind("dock", (-1400, 330, 3), [(-1400, 330, 6), (-1440, 420, 180), (-1700, 900, 430), (-2050, 1500, 640), (-2200, 2000, 640), (-2250, 2250, 500)], 700)
wind("lift", (LX, LY - 260, 3), [(LX, LY - 260, 6), (LX, LY - 262, 200), (LX, LY - 235, 400), (LX, LY - 130, 400)], 520)
for i, (x, y, to) in enumerate([(-600, -1310, (-700, -770)), (600, 1310, (300, 700)), (-1990, -420, (-1330, -300))]):
    for k in rock((x, y, -700), 400, 300): b.link(k)
    ex, ey = (x, y - 90) if i == 0 else (x, y + 90) if i == 1 else (x - 120, y); m = [(a + c) / 2 for a, c in zip((ex, ey), to)]; wind(f"ledge{i}", (ex, ey, -697), [(ex, ey, -694), (ex, ey, -350), (ex, ey, 60), (*m, 260), (*to, 90)], 620)

# ---------------------------------------------------------------- weather: a sky box of its own color, brightness (post_processing_volume), fog, and things that fly through the air
import random; R = random.Random(4); DOME = ((-14500, -14500, -2290), (14500, 14500, 9000))
def dome(name, material, more=()): brush("sky_" + name, [b.mesh([(tuple(-v for v in f[0]), f[1][::-1], 0) for f in box(*DOME)], [material], "none"), *more], on=False, solid=False, at=(0, 0, 0))
stars = [((R.choice((-1, 1)) * 13500, R.uniform(-13000, 13000)) if R.random() < .5 else (R.uniform(-13000, 13000), R.choice((-1, 1)) * 13500)) + (R.uniform(500, 8500),) for _ in range(260)]
dome("clouds", CLOUD); dome("storm", STORM); dome("moon", MOON, [cubes([(shift(p, (-25, -25, -25)), shift(p, (25, 25, 25))) for p in stars] + [((9000, 9000, 4200), (10300, 10300, 5500))], WHITE)])
drop = [(R.uniform(-1590, 1590), R.uniform(-890, 890), R.uniform(0, 1200)) for _ in range(260)]; brush("rain", [cubes([(shift(p, (-1, -1, z)), shift(p, (1, 1, z + 70))) for p in drop for z in (-1200, 0)], CLOUD)], on=False, solid=False, at=(0, 0, 0))
gust = [(R.uniform(-1600, 1600), R.uniform(-890, 890), R.uniform(30, 420)) for _ in range(50)]; brush("gust", [cubes([(shift(p, (x, -1, -1)), shift(p, (x + 170, 1, 1))) for p in gust for x in (-3200, 0)], WHITE)], on=False, solid=False, at=(0, 0, 0))
for n, bright, fade in (("clouds", 1.1, 1), ("storm", .45, 1), ("moon", .4, 1), ("wind", .9, 1), ("flash", 2.2, .05)):
    b.link(b.brush_entity(dict(classname="post_processing_volume", targetname="look_" + n, StartDisabled=1, spawnflags=4097, postprocessing="postprocess/basic_linear_post.vpost", master=1, minexposure=bright, maxexposure=bright, enableexposure=1, fadetime=fade, exposurespeedup=20, exposurespeeddown=20), [cube((-16, -16, 3000), (16, 16, 3032), "materials/tools/toolstrigger.vmat")]))

# ---------------------------------------------------------------- clouds below, sky, sun, fog, light points, spawns, sounds
b.link(b.mesh(box((-15000, -15000, -2320), (15000, 15000, -2300)), [CLOUD], "none"))
b.point(dict(classname="env_gradient_fog", targetname="sky_fog", StartDisabled=0, fogcolor="190 215 255", fogstrength=1, fogmaxopacity=.35, fogstart=3000, fogend=15000, fogfalloffexponent=1, heightfog=0, fogstartheight=0, fogendheight=4000, fogverticalexponent=1, fadetime=2, farz=-1), (0, 0, 300))
b.probe((-7200, -6400, -1900), (5200, 6400, 2900), 256); b.probe((-1800, -1500, -1100), (1800, 1500, 700), 96); b.cubemap((0, 200, 90), (-7200, -6400, -2200), (5200, 6400, 2900), 0)
b.point(dict(classname="point_script", targetname="sky_script", cs_script=f"maps/scripts/{MAP}.vjs"), (0, 0, 200))
for c, spots, yaw in (("terrorist", SPAWN_T, 90), ("counterterrorist", SPAWN_CT, 180)):
    for p in spots: b.point(dict(classname="info_player_" + c, targetname="", priority=0, enabled=1), p, (0, yaw, 0))
for i in list(b.kids):
    e = E[i]; c = cls(E, e) if e["t"] == "CMapEntity" else ""
    if c in ("info_player_start", "team_select", "end_of_match"): set_origin(e, 0, 0, 4 if c == "info_player_start" else 90); set_angles(e, 0, 0, 0)
    elif c == "post_processing_volume" and not getp(E, e, "targetname"): setp(E, e, "targetname", "look_clear")
    elif c == "env_sky": setp(E, e, "skyname", "materials/skybox/sky_test.vmat")
    elif c == "light_environment":
        set_angles(e, 52, 215, 0)
        for a, v in dict(directlight="3", castshadows="1", color="255 244 220", clientSideEntity="0").items(): setp(E, e, a, v)      # 3 = baked for what stands still, live shadows for what moves
SOUNDS = dict(wind="ambient/cbble/cbble_ext_wind_gusty", crack="ambient/cbble/tree_branch_01", thunder="ambient/common/thunder/thunder_01", horn="ambient/common/vehicles/train_horn_1", click="buttons/blip1", boing="sky_test/boing", **{f"note{i}": f"sky_test/note{i}" for i in range(8)})
for s in SOUNDS: b.point(dict(classname="point_soundevent", targetname="snd_" + s, soundName="Sky." + s, startOnSpawn=0, toLocalPlayer=0, stopOnNew=1), (0, 0, 60))
DATA = dict(docks=[[n, x, y, z] for n, x, y, z in DOCKS], far=FAR, islands=[n for n, *_ in ISLANDS], roads=ROADS, pads=PADS, rides=RIDES, rocks=ROCKS, mushroom=[*MUSHROOM, 46], death=DEATH, leaves=LEAVES, cells=CELLS, doors=DOORS, guns=GUNS, portals=PORTALS, panel=PANEL)

# ---------------------------------------------------------------- files
def put(path, data):
    p = os.path.join(OUT, path); os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf8", newline="\n") as f: f.write(data)
if __name__ == "__main__":
    js = open(os.path.join(HERE, "sky_base.js"), encoding="utf8").read(); assert js.count("/*MAPDATA*/{}") == 1; put(f"maps/scripts/{MAP}.js", js.replace("/*MAPDATA*/{}", json.dumps(DATA, separators=(",", ":"))))
    json.dump(dict(blocks=BLOCKS, climb=CLIMB, cover=COVER, spawns=dict(t=SPAWN_T, ct=SPAWN_CT), rings=RINGS, top=TOP), open(os.path.join(HERE, "blocks.json"), "w"), separators=(",", ":"))
    if "--script" in sys.argv: print("only the script written"); sys.exit()
    print("roads", [(r["name"], len(r["pieces"]), r["length"]) for r in ROADS]); print("spawns", len(SPAWN_T), len(SPAWN_CT), " climb top", TOP); print("entities", sum(E[i]["t"] == "CMapEntity" for i in b.kids)); print("bytes", b.finish(os.path.join(OUT, "maps", MAP + ".vmap")))
