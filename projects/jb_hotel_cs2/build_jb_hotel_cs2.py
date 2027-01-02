"""Writes the gray hotel (building.py) as maps/jb_hotel_cs2.vmap in the addon jail_sky_games.   Everything at once: bash projects/jb_hotel_cs2/build.sh"""
import math, os, sys
import numpy as np
D = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [D, os.path.join(D, "..", "sky_islands", "games"), os.path.join(D, "..", "sky_islands", "games", "district2")]
import common, art; from common import *; from stone import slab, pieces; import building as b; import shapely; from shapely.ops import unary_union
common.HERE = os.path.normpath(os.path.join(D, "..")); g = Game("jb_hotel_cs2", "materials/skybox/sky_cbble_sunset.vmat"); G = lambda n: M("ht_" + n)
rgb = lambda c: tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))
for n, c in {**b.COLORS, "wall": "#9a9894", "step": "#b5b0a5", "rail": "#5d5a55", "column": "#c8c4ba", "wood": "#7a5b3e", "bed": "#c9bfae", "tree": "#56804a", "ground": "#55585c", "closed": "#5e2c2c", "roof": "#46565a", "runner": "#7c2f36", "drive": "#a39a88", "path": "#b59d74", "grille": "#3c4043", "water": "#3f8fae", "hill": "#6b8f52", "shine": "#ffe2a8", "iron": "#23272b"}.items(): lit("ht_" + n, rgb(c), .86, 128, rough=.95)
for n, c in b.COLORS.items(): glow("ht_x_" + n, tuple((v / 255) ** 1.6 for v in rgb(c)))
glow("ht_glass", (.72, .86, .95), .1)
glass, lost = [], 0
def solid(p, z0, z1, top, side):
    global lost
    for q in b.parts(p):
        try: slab(g, q, z0, z1, top, side)
        except ValueError:          # parts that touch in one corner: every convex piece by itself
            lost += 1; [slab(g, shapely.Polygon(w), z0, z1, top, side) for w in pieces(shapely.geometry.polygon.orient(q)) if shapely.Polygon(w).area > 60]
CLIP = "materials/tools/toolsplayerclip.vmat"
for p, z0, z1, m in b.solids():
    if m == "clip": solid(p, z0, z1, CLIP, CLIP); continue
    if m == "glass":
        for q in b.parts(p):
            r = list(shapely.geometry.polygon.orient(q).exterior.coords)[:-1]; f = [((0, 0, 1), [(*a, z1) for a in r], 0), ((0, 0, -1), [(*a, z0) for a in r], 0)]
            for a, c in zip(r, r[1:] + r[:1]): w = [(*a, z0), (*c, z0), (*c, z1), (*a, z1)]; f.append((normal(w), w, 0))
            glass.append(g.b.mesh(f, [G("glass")], "convex_single"))
    else: solid(p, z0, z1, G(m), G(m))
[g.brush(f"glass_{i}", [m]) for i, m in enumerate(glass)]
# what the script moves: grilles, hatches, guard doors, guns
def board(p, z0, z1, mat):
    r = list(shapely.geometry.polygon.orient(shapely.set_precision(p.minimum_rotated_rectangle, .1)).exterior.coords)[:-1]; f = [((0, 0, 1), [(*a, z1) for a in r], 0), ((0, 0, -1), [(*a, z0) for a in r], 0)]
    for a, c in zip(r, r[1:] + r[:1]): w = [(*a, z0), (*c, z0), (*c, z1), (*a, z1)]; f.append((normal(w), w, 0))
    return g.b.mesh(f, [mat], "convex_single")
for c in b.CELL: g.brush(c["n"], [board(c["p"], c["z0"], c["z1"], G("wood"))], at=c["at"])        # the origin is the hinge
for n, words, x, y, z, f, s in b.SIGN: g.text(words, (x, y, z), f, .4, name=n, size=s)
for l in b.LID: g.brush(l["n"], [board(l["p"], l["z0"], l["z1"], G(l.get("c", "grille")))], at=l["at"])        # without an own origin it takes its light from 0 0 0: the secret door was blue
for d in b.GATE: g.brush(d["n"], [board(d["p"], d["z0"], d["z1"], G("closed"))], at=d["at"]); c_ = d["at"]; l_ = math.hypot(*d["to"][:2]); n_ = (-d["to"][1] / l_, d["to"][0] / l_); [g.text(d.get("words", "STAFF"), (c_[0] + k * 12 * n_[0], c_[1] + k * 12 * n_[1], c_[2] + 70), math.degrees(math.atan2(k * n_[1], k * n_[0])), .3, size=50) for k in (-1, 1)]
MODELS = []
for kind, names in b.GUNS.items():
    for w in names:
        for i in range(b.COPIES[kind]): n = f"gun_{w}_{i}"; MODELS.append(dict(name=n, w=w, kind=kind)); g.b.point(dict(classname="prop_dynamic_override", targetname=n, model=f"weapons/models/{b.MODEL[w]}.vmdl", solid=0, disableshadows=0, StartDisabled=1, skin=0, fademindist=-1, fademaxdist=0, fadescale=1, rendercolor="255 255 255", renderamt=255), (-600, 60, -60), (0, 0, 90))
for r in b.RACK:
    if r["w"] != "armor": g.b.point(dict(classname="prop_dynamic_override", targetname=r["n"], model=f"weapons/models/{b.MODEL[r['w']]}.vmdl", solid=0, disableshadows=0, StartDisabled=0, skin=0, fademindist=-1, fademaxdist=0, fadescale=1, rendercolor="255 255 255", renderamt=255), r["at"], (0, r["yaw"], 0))
for n, f, far, v in (("door", "doors/metal_door_move_01", 900, .5), ("hatch", "doors/metal_door_open_01", 700, .5), ("take", "ui/menu_accept", 400, .6), ("no", "ui/armsrace_level_down", 400, .4), ("knock", "physics/metal/metal_vent_impact_02", 1800, 1.), ("crash", "physics/metal/metal_vent_impact_07", 3600, 1.), ("bell", "training/bell_normal", 5000, 1.), ("lift", "buttons/bell1", 1800, .9), ("glass", "physics/glass/glass_impact_bullet1", 2200, 1.), ("shatter", "physics/glass/glass_largesheet_break1", 3600, 1.), ("alarm", "ambient/inferno/siren_01", 9000, 1.)): g.sound(n, f, far, v)
# the iron fence: bars between two rails, every piece one mesh. Nobody touches it, the clip stops them
def bars(a, c, lo, hi, gap):
    l = math.dist(a, c); u = [(c[i] - a[i]) / l for i in (0, 1)]; n = max(1, round(l / gap)); f = []
    def box_(s0, s1, w, z0, z1):
        q = [(a[0] + u[0] * s - u[1] * d, a[1] + u[1] * s + u[0] * d) for s, d in ((s0, -w), (s1, -w), (s1, w), (s0, w))]; f.append(((0, 0, 1), [(*p, z1) for p in q], 0)); f.append(((0, 0, -1), [(*p, z0) for p in q], 0))
        for i in range(4): e, g_ = q[i], q[(i + 1) % 4]; k = math.dist(e, g_); f.append((((g_[1] - e[1]) / k, (e[0] - g_[0]) / k, 0), [(*e, z0), (*g_, z0), (*g_, z1), (*e, z1)], 0))
    for i in range(n): s = l * (i + .5) / n; box_(s - 1.5, s + 1.5, 1.5, lo, hi)
    for z in (lo + 14, hi - 16): box_(0, l, 2.4, z, z + 4)
    return g.b.mesh(f, [G("iron")], "none")
for q in b.FENCE: g.b.link(bars(*q))
GL = max(b.FRONT, key=lambda q: math.dist(q[0], q[1])); GU = [(GL[1][i] - GL[0][i]) / math.dist(GL[0], GL[1]) for i in (0, 1)]; GU = GU if GU[0] > 0 else [-v for v in GU]; GM = [round((GL[0][i] + GL[1][i]) / 2, 1) for i in (0, 1)] + [108]; g.brush("front_gate", [bars(*q) for q in b.FRONT], at=GM)
# the gate stays closed: NO CHECK-OUT
# colors on the floor: thin, nobody can trip over them
painted = {}
def paint(p, z, mat, up=1.):
    if up == 1.: p = p.difference(painted.get(z, shapely.Polygon()).buffer(.6)); painted[z] = painted.get(z, shapely.Polygon()).union(p)        # two colors on one place flicker
    for q in b.parts(p): slab(g, shapely.set_precision(q, .5), z + .1, z + up, mat, mat, physics="none")
COURT_ITEMS = [f.buffer(3) for f, z0, z1, m in b.SOLID if m in ("step", "tree") and z0 == -24]
for q in b.SPACE:
    if "STAIR" in q["n"]: continue
    near = [f.buffer(2) for f, z, _ in b.FIELD if z == q["z"]] + [f.buffer(2) for f, z0, z1, _ in b.SOLID if z0 <= q["z"] + 1 and z1 > q["z"]] + [f.buffer(2) for f, _, z in b.STRIPE if z == q["z"]]; paint(b.floor(q).buffer(-2).difference(unary_union(near)), q["z"], G(q["c"]))
for p, z, *c in b.RUNNER: paint(p.difference(unary_union([f for f, z0, z1, m in b.SOLID if z0 <= z + 1 and z1 > z] + [f for f, _, zz in b.STRIPE if zz == z]).buffer(2)), z, G(c[0] if c else "runner"), 1.7)
for p, z, c in b.FIELD: paint(p.difference(p.buffer(-10)), z, M("white"), 1.6); paint(p.buffer(-10), z, G(c), 1.3)
star = shapely.geometry.Point(b.STAR).buffer(70, 8); done = {}
for p, c, z in b.STRIPE: q = p.difference(unary_union([done.get(z, shapely.Polygon()), star if z == -24 else shapely.Polygon()] + [f for f, z0, z1, m in b.SOLID if m == "step" and z0 == z]).buffer(2)); paint(q, z, M("ht_x_" + c), 1.4); done[z] = unary_union([done.get(z, shapely.Polygon()), p])
paint(star, -24, M("ht_x_library"), 1.6); paint(star.buffer(-12), -24, M("white"), 2.2)
# names over the doors and big ones in the halls
for n, x, y, z, face, size in b.TEXT: g.text(n, (x, y, z), face, .4, size=size)
for n, game, x, y, z, face in (("CASINO", "Casino", -3094, 60, 220, 0), ("BILLIARD ROOM", "Roulette", -2554, 1912, 250, 0), ("THEATRE", "Gartic", 3766, -1190, 210, 180), ("BALLROOM", "Colors", -568, 2494, 560, 270), ("OLD LIFT SHAFT", "Dropper", -2394, 2950, 250, 0), ("VAULT", "Lasers", -2894, 60, -280, 0), ("FLOOR 13", "Maze", -720, 2574, -280, 270), ("GARAGE", "the way out, later Kart race", 2394, 250, -310, 180), ("SPORTS HALL", "Football, volleyball, ice hockey", 1060, 5460, 420, 270), ("POOL", "Wipeout", 2494, 1000, 150, 180)):
    g.text(n, (x, y, z), face, .9, size=130); g.text(game, (x, y, z - 84), face, .7, size=70)
for f, a, d, side in b.CLOSED: z = b.Z; k = 1 if side < 0 else -1; solid(b.quad(f, a - 36, a + 36, *sorted((d - 2, d - 2 + k * 3))), z, z + 108, G("closed"), G("closed")); x, y = b.at(f, a, d + k * 4); g.text("DO NOT DISTURB", (x, y, z + 62), f[2] + (-90 if side < 0 else 90), .16, size=50)
for p, z0, z1 in b.FAKE: solid(p, z0, z1, G("garage"), G("garage"))
for z in (0, 224, 448):       # the three lifts, doors only. In the gray version they do not move
    for i, y in enumerate((-1120, -980, -840)): solid(shapely.geometry.box(16, y, 19, y + 88), z, z + 120, G("shaft"), G("shaft")); g.text(("LIFT", "OUT OF ORDER", "LIFT")[i], (21, y + 44, z + 138), 0, .3, size=50)
# outside: the street, seen from windows and roof, and the sign
foot = unary_union([q["p"].buffer(17, **b.MITRE) for q in b.SPACE if -60 < q["z"] < 40] + [m[0] for m in b.MASS if m[1] < 0]); solid(shapely.geometry.box(-8000, -7600, 11000, 9600).difference(foot.buffer(1)).buffer(-.5), -40, -18, G("ground"), G("ground"))
for x, y, w, d, h in ((-2900, -4500, 1300, 900, 900), (-1200, -4700, 1100, 900, 1300), (700, -4800, 1400, 900, 760), (2500, -4600, 900, 900, 1500), (4300, -4500, 1500, 1000, 820), (6900, -2600, 1200, 1400, 1100), (8300, 200, 900, 1700, 900), (8400, 2900, 1000, 1500, 1350), (7600, 5600, 1500, 1200, 800), (4600, 6500, 1600, 900, 700), (1200, 7000, 1500, 900, 950), (-2600, 7200, 1700, 900, 720), (-5600, 5400, 1100, 1500, 1000), (-5600, 2100, 900, 1900, 820), (-5400, -800, 900, 1400, 1250)): solid(shapely.geometry.box(x - w / 2, y - d / 2, x + w / 2, y + d / 2), -18, h, G("garage"), G("garage"))
x, y = b.at(b.AN, 1250, 700); solid(b.quad(b.AN, 850, 1650, 690, 706), 1040, 1270, G("closed"), G("closed")); g.text("HOTEL", (*b.at(b.AN, 1250, 710), 1155), b.AN[2] - 90, 2.0, "255 214 130 255", size=150); [solid(b.quad(b.AN, q, q + 16, 690, 706), 985, 1040, G("rail"), G("rail")) for q in (900, 1584)]
for p, z0, z1, _ in b.over(): solid(p, z0, z1, CLIP, CLIP)
# light: lamps in rows, as high as the room allows, and the evening sun through the glass roofs
for q in b.SPACE:
    if not q["lamp"] or q["sky"]: continue
    h = q["top"] - q["z"]; x0, y0, x1, y1 = q["p"].bounds; step = 430 if h < 260 else 620; nx, ny = max(1, round((x1 - x0) / step)), max(1, round((y1 - y0) / step)); pts = [(x0 + (x1 - x0) * (i + .5) / nx, y0 + (y1 - y0) * (j + .5) / ny) for i in range(nx) for j in range(ny)]
    pts = [p for p in pts if q["p"].buffer(-20).contains(shapely.geometry.Point(p))] or [q["p"].representative_point().coords[0]]
    if "STAIR HALL" in q["n"]: continue        # its lamps are in b.LAMP
    if h < 260: [g.lamp((*p, q["z"] + 150), 1300, 800, "255 226 186") for p in b.lamps(q["p"])]; continue
    if "STAIR" in q["n"]:        # a wall stands in the middle: a lamp over both landings and both flights of every storey
        o = shapely.geometry.polygon.orient(q["p"]); a, c, d, e = list(o.exterior.coords)[:4]; mix = lambda u, v: tuple((a[i] * (1 - u) + c[i] * u) * (1 - v) + (e[i] * (1 - u) + d[i] * u) * v for i in (0, 1)); wide = math.dist(a, c) < math.dist(c, d)
        for z in range(q["z"], q["top"] - 150, 224): [g.lamp((*(mix(v, u) if wide else mix(u, v)), z + 190), 1000, 700, "255 226 186") for u, v in ((.08, .5), (.92, .5))]
        continue
    for z in ([q["z"] + 150] if h < 260 else [q["z"] + h - 120]): [g.lamp((*p, z), 800 if h < 260 else 3400 if h < 500 else 7000, 800 if h < 260 else 1700, "255 226 186") for p in pts]
[g.lamp((x, y, z), lm, rr, "255 226 186") for x, y, z, lm, rr in b.LAMP]
for x, y in ((-950, -200), (-950, 330), (-180, -200), (-180, 330)): g.lamp((x, y, 380), 1500, 1000, "255 232 200")
g.b.probe((-3120, -1820, -60), (3800, 3460, 900), 112); g.b.probe((-4320, -3400, -50), (7020, 5920, 420), 224); g.b.probe((-320, 3100, -20), (2440, 5480, 720), 128); g.b.probe((b.HX - 364, b.HY + 104, b.U0 - 4), (b.HX + 364, b.HY + 640, b.U0 + 190), 56); g.b.probe((b.HX - 264, b.HY + 640, b.U0 - 4), (b.HX + 264, b.HY + 1004, b.U0 + 176), 56); g.b.probe((-2910, -1910, -4), (-1430, -680, 436), 72); g.b.probe((-2950, -1660, -460), (4220, 2760, -140), 112)
g.b.cubemap((700, 900, 300), (-8000, -7600, -460), (11000, 9600, 1600), 0)
for q in b.SPACE:
    if q["p"].area > 4.5e5 and not q["n"].endswith("way"): c = b.STAR if q["n"] == "PALM COURT" else q["p"].representative_point().coords[0]; x0, y0, x1, y1 = q["p"].bounds; g.b.cubemap((*c, q["z"] + 90), (x0, y0, q["z"] - 4), (x1, y1, q["top"]), 2)
T = list(b.SPAWN_T); CT = [(*b.at(b.AN, 862 + 56 * i, 650 + 90 * j), 228, 80) for j in range(2) for i in range(8)]
count = {c: sum(1 for i in g.b.kids if g.E[i]["t"] == "CMapEntity" and cls(g.E, g.E[i]) == c) for c in ("info_player_terrorist", "info_player_counterterrorist")}
for c, L in (("info_player_terrorist", T), ("info_player_counterterrorist", CT)):
    for x, y, z, yaw in L[count[c]:]: g.b.point(dict(classname=c, targetname="", enabled=1, priority=0), (x, y, z), (0, yaw, 0))
# finish() deals the places to all spawns of the map, the new ones too
g.finish(dict(lids=[{k: l[k] for k in ("n", "kind", "at", "locked") if k in l} for l in b.LID], gates=[dict(n=d["n"], at=d["at"], to=d["to"]) for d in b.GATE], cells=[{k: c[k] for k in ("n", "at", "mid", "turn", "out")} for c in b.CELL], beds=b.BEDS, press=b.PRESS, cache=b.CACHE, racks=b.RACK, heal=b.HEAL, cabinet=b.CABINET, stash=b.STASH, loot=[dict(n=n, at=[round(x, 1), round(y, 1), z]) for n, x, y, z, t in b.LOOT], rules=b.RULES, models=MODELS), T, CT, moon=dict(brightness="2.2", color="255 214 170", skyintensity="1.1"), sun=(38, 62)); print("shapes split", lost, "| spawns", len(T), len(CT), "| template had", count)
