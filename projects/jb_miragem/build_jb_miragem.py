"""Writes the gray Hotel Miragem (gray.py) as maps/jb_miragem.vmap in the addon jail_sky_games.   Everything at once: bash projects/jb_miragem/build.sh"""
import math, os, sys
D = os.path.dirname(os.path.abspath(__file__)); G_ = os.path.join(D, "..", "sky_islands", "games"); sys.path[:0] = [D, G_, os.path.join(G_, "district2")]
MODEL = dict(flashbang="grenade/flashbang/weapon_flashbang", smokegrenade="grenade/smokegrenade/weapon_smokegrenade", healthshot="healthshot/weapon_healthshot", glock="glock18/weapon_pist_glock18", p250="p250/weapon_pist_p250", fiveseven="fiveseven/weapon_pist_fiveseven", deagle="deagle/weapon_pist_deagle", taser="taser/weapon_pist_taser", mac10="mac10/weapon_smg_mac10", sawedoff="sawedoff/weapon_shot_sawedoff", ak47="ak47/weapon_rif_ak47", ssg08="ssg08/weapon_snip_ssg08", m4a1="m4a4/weapon_rif_m4a4", m4a1_silencer="m4a1_silencer/weapon_rif_m4a1_silencer", aug="aug/weapon_rif_aug", famas="famas/weapon_rif_famas", awp="awp/weapon_snip_awp", mp9="mp9/weapon_smg_mp9", mp7="mp7/weapon_smg_mp7", ump45="ump45/weapon_smg_ump45", p90="p90/weapon_smg_p90", nova="nova/weapon_shot_nova", xm1014="xm1014/weapon_shot_xm1014", usp_silencer="usp_silencer/weapon_pist_usp_silencer", hegrenade="grenade/hegrenade/weapon_hegrenade", hkp2000="hkp2000/weapon_pist_hkp2000")
import common; from common import *; from stone import slab, pieces; import gray as b; import shapely; from shapely.geometry import Point, Polygon, box as rect; from shapely.ops import unary_union
common.HERE = os.path.normpath(os.path.join(D, "..")); g = Game("jb_miragem", "materials/skybox/sky_cbble_sunset.vmat")
CLIP = "materials/tools/toolsplayerclip.vmat"
def board(p, z0, z1, mat, physics="convex_single"):
    r = list(shapely.geometry.polygon.orient(shapely.set_precision(p, .1)).exterior.coords)[:-1]; f = [((0, 0, 1), [(*a, z1) for a in r], 0), ((0, 0, -1), [(*a, z0) for a in r], 0)]
    for a, c in zip(r, r[1:] + r[:1]): w = [(*a, z0), (*c, z0), (*c, z1), (*a, z1)]; f.append((normal(w), w, 0))
    return g.b.mesh(f, [mat], physics)
sys.path.insert(0, os.path.join(D, "look")); import house; g.sky, g.skylight = house.MAP["sky"], house.MAP["skylight"]; k_ = house.build(g, b); panes = []; BOX_ = "--box" in sys.argv        # everything that can be seen: look/
for p, z0, z1 in b.GLASS: q = b.flat(p, z0, z1); panes += [board(w, q[1], q[2], k_.mat("glass_sea" if q[2] - q[1] < 10 and z0 > 300 else "glass")) for w in b.parts(q[0])]
[g.brush(f"glass_{i}", [m]) for i, m in enumerate(panes)]
k_.area = "water"
for q in b.parts(b.WATER) + b.parts(b.pl("cave").intersection(rect(2000, -1650, 2500, -900))): (k_.slab(q, -289, -288, "water", bottom="materials/tools/toolsnodraw.vmat") if "water" not in k_.took else None)
# ---------------------------------------------------------------- what the script moves
for L in (b.CELL, b.LID, b.GATE): [g.brush(c["n"], k_.parts[c["n"]], at=c["at"]) for c in L]
for d in b.GATE:        # the name on both sides of the door, as wide as the door allows, and who opens it
    x, y, z = d["at"]; n = (0, 1) if d["face"] else (1, 0); q = d["p"].bounds; w = max(q[2] - q[0], q[3] - q[1]); px = house.plaque(d, w)[0]; t = min(q[2] - q[0], q[3] - q[1]) / 2 + .75
    for k in (-1, 1):
        for words, up, size in ((d["words"], 10, px), ("GUARDS: E", -1.5, .12)) if d["kind"] != "staff" else ((d["words"], 10.5, px),): g.text(words, (x + k * t * n[0], y + k * t * n[1], z + up), d["face"] + (0 if k > 0 else 180), size, "246 214 140 255", name="words_" + d["n"], size=44)
def mover(name, meshes, at, to, speed):
    """a platform between two places, people ride on it: Open = to the end, Close = back (base.fgd, func_movelinear)"""
    v = [to[i] - at[i] for i in range(3)]; l = math.hypot(*v); k = g.b.link(g.b.brush_entity(dict(classname="func_movelinear", targetname=name, movedir=f"{-math.degrees(math.asin(v[2] / l)):.4f} {math.degrees(math.atan2(v[1], v[0])) if math.hypot(v[0], v[1]) > 1 else 0:.4f} 0", spawnflags=0, startposition=0, authoredposition=2, speed=speed, movedistance=round(l, 2), blockdamage=0, rendercolor="255 255 255", renderamt=255, lightmapstatic=0, disableshadows=1), meshes)); set_origin(g.E[k], *at); return dict(n=name, seconds=round(l / speed + 1, 1))
LX, LY = b.LX, b.LY; RIDES = [mover("lift", [board(rect(LX - 77, LY - 77, LX + 77, LY + 77), -492, -480, k_.mat("plate"))] + k_.parts.get("ride_lift", []), (LX, LY, -480), (LX, LY, -1488), 260)]
(ax, ay, az), (cx, cy, cz) = b.CARA, b.CARB; RIDES.append(mover("cable", [board(rect(ax - 80, ay - 80, ax + 80, ay + 80), az - 12, az, k_.mat("deck"))] + (k_.parts.get("ride_cable") or [board(rect(ax + x - 3, ay - 80, ax + x + 3, ay + 80), az, az + h, k_.mat("iron_coral")) for x, h in ((-77, 44), (77, 44))] + [board(rect(ax + x - 4, ay - 4, ax + x + 4, ay + 4), az + 44, az + 150, k_.mat("iron_coral")) for x in (-76, 76)]), b.CARA, b.CARB, 400))
kx, ky = b.CAGE; RIDES.append(mover("cage", [board(rect(kx - 45, ky - 44, kx + 45, ky + 44), 0, 6, k_.mat("brass_old"))] + k_.parts.get("ride_cage", []), (kx, ky, 6), (kx, ky, 176), 110))
# ---------------------------------------------------------------- weapons
MODELS = []; prop = lambda n, w, pos, yaw, off: g.b.point(dict(classname="prop_dynamic_override", targetname=n, model=f"weapons/models/{MODEL[w]}.vmdl", solid=0, disableshadows=0, StartDisabled=off, skin=0, fademindist=-1, fademaxdist=0, fadescale=1, rendercolor="255 255 255", renderamt=255), pos, yaw)
for w, kind, n in [(w, "small", 3) for w in ("flashbang", "smokegrenade", "healthshot")] + [(q["w"], "gun", 1) for q in b.GUNS]:
    for i in range(n): MODELS.append(dict(name=f"gun_{w}_{i}", w=w, kind=kind)); prop(f"gun_{w}_{i}", w, (-730, 300, 190), (0, 0, 90), 1)
RACKS = []; wall = [("m4a1", "M4A4"), ("m4a1_silencer", "M4A1-S"), ("aug", "AUG"), ("famas", "FAMAS"), ("awp", "AWP"), ("mp9", "MP9"), ("p90", "P90"), ("nova", "NOVA"), ("xm1014", "XM1014")]; side = [("deagle", "DEAGLE"), ("usp_silencer", "USP-S"), ("taser", "ZEUS"), ("flashbang", "FLASH"), ("smokegrenade", "SMOKE"), ("hegrenade", "HE"), ("armor", "ARMOR + HEALTH")]
for i, (w, n) in enumerate(wall): y = 392 + 44 * i; RACKS.append(dict(w=w, at=[-872, y, 244])); prop("rack_" + w, w, (-874, y - 12, 244), (0, 90, 0), 0); g.text(n, (-883, y, 222), 0, .25, size=26)
for i, (w, n) in enumerate(side): x = -846 + 31 * i; RACKS.append(dict(w=w, at=[x, 776, 236 if i % 2 else 260])); (prop("rack_" + w, w, (x, 778, 236 if i % 2 else 260), (0, 0, 0), 0) if w != "armor" else g.cubes([((x - 8, 772, 250), (x + 8, 780, 270))], k_.mat("coral"))); g.text(n, (x, 789, (236 if i % 2 else 260) - 14), 270, .2, size=22)
for n, f, far, v in (("door", "doors/metal_door_move_01", 900, .5), ("hatch", "doors/metal_door_open_01", 700, .5), ("take", "ui/menu_accept", 400, .6), ("no", "ui/armsrace_level_down", 400, .4), ("knock", "physics/metal/metal_vent_impact_02", 1800, 1.), ("crash", "physics/metal/metal_vent_impact_07", 3600, 1.), ("bell", "training/bell_normal", 5000, 1.), ("recall", "training/bell_normal", 16000, 1.), ("lift", "buttons/bell1", 1800, .9), ("glass", "physics/glass/glass_impact_bullet1", 2200, 1.), ("shatter", "physics/glass/glass_largesheet_break1", 3600, 1.), ("alarm", "ambient/inferno/siren_01", 9000, 1.), ("horn", "ambient/common/vehicles/train_horn_1", 12000, 1.), ("motor", "ambient/common/vehicles/train_horn_2", 4500, .6), ("splash", "physics/water/water_splash_02", 1200, .7)): g.sound(n, f, far, v)
# ---------------------------------------------------------------- signs: where a game stands, until it is there
def sign(s, x, y, z, size=26):
    """a small brass framed board on two posts that stand on the floor at z, the words on both sides: text alone can be read from behind, mirrored"""
    w = len(s) * size * .3 + 12; k_.box((x - w, y - 1, z + 48), (x + w, y + 1, z + 84), "ink"); [k_.box((x + q * (w + 2) - 2, y - 2, z), (x + q * (w + 2) + 2, y + 2, z + 90), "brass_old") for q in (-1, 1)]; [k_.box((x - w, y - 1.6, z + h), (x + w, y + 1.6, z + h + 2), "brass_old") for h in (46, 84)]; [g.text(s, (x, y + o, z + 66), f, .5, size=size) for f, o in ((270, -2), (90, 2))]
SHOW = dict(colors="Colors", roulette="Roulette", casino="Casino", lasers="Lasers", maze="Maze", dodge="Dodge course", stadium="Football, volleyball, hockey", rope="Jump rope", wipeout="Wipeout", slither="Slither", climb="Sky climb", hiderun="Hide and run", arenas="Arenas", deathrace="Deathrace", tower="Puzzle tower", longjump="Longjump", dropper="Dropper", bhop="Bhop", gartic="Gartic")
for n, (k, m, s) in b.GAMES.items():
    r = rect(m[0] - s[0] / 2, m[1] - s[1] / 2, m[0] + s[0] / 2, m[1] + s[1] / 2); z = m[2]
    if n not in ("dropper", "wipeout"): k_.slab(r.difference(r.buffer(-6)), z + .2, z + 1.8, "brass_old")
    sign(SHOW[n], r.bounds[0] + 130, r.bounds[1] + 14, z) if n not in ("dropper", "wipeout") else None        # those two hang over the deep: the signs at their doors are enough
for k in b.BIG:
    p = b.PLACES[k]; x0, y0, x1, y1 = b.pl(k).bounds; c = b.pl(k).representative_point(); sign("FREE for a big game", c.x, c.y, p[2])
sign("FREE for a new game", 0, -2300, -760)
for n, s, x, y, z, f, size in b.SIGN: g.text(s, (x, y, z), f, .4, name=n, size=size)
for n, x, y, z, f in b.PROP: u = (math.cos(math.radians(f)), math.sin(math.radians(f))); g.b.link(board(Polygon([(x + u[0] * a - u[1] * c, y + u[1] * a + u[0] * c) for a, c in ((0, -24), (2, -24), (2, 24), (0, 24))]), z - 16, z + 16, k_.mat("ink"), "none"))
# ---------------------------------------------------------------- light: lamps are in look/. Here the probes and reflections
for lo, hi, v in (((-2930, -1800, -20), (3800, 2200, 720), 128), ((-5900, -7000, -300), (5600, 2200, 500), 320), ((-5300, 2200, -20), (5400, 7600, 720), 224), ((-2800, -3100, -770), (2850, 1450, -40), 144), ((-5800, -1450, -1710), (2750, 3350, -590), 224), ((-5650, -7650, -3410), (1250, -1450, -880), 384), ((-900, 80, -2), (-560, 800, 380), 56), ((-2930, 560, -4), (-540, 1270, 350), 72), ((-560, 300, -4), (440, 1050, 530), 80), ((436, -984, -4), (1316, 1030, 512), 80), ((1013, -162, -2), (1316, 192, 276), 48), ((-1250, -6350, 290), (850, -4250, 4620), 256), ((-15000, -15000, -700), (15000, 15000, 3300), 768)): g.b.probe(lo, hi, v)
for lo, hi in (((-2930, -1800, -70), (3800, 2200, 720)), ((-5300, 2200, -20), (5400, 7600, 620)), ((-5900, -1400, -240), (-2930, 2200, 620)), ((-5900, -4200, -300), (1314, -1800, 300)), ((-2950, -3100, -770), (2850, 1450, -72)), ((-5800, -2600, -1710), (2750, 1450, -800))):
    (x0, y0, z0), (x1, y1, z1) = lo, hi; c = lambda x, y, z: (x, y, z); F = [((0, 0, 1), [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]), ((0, 0, -1), [(x0, y0, z0), (x0, y1, z0), (x1, y1, z0), (x1, y0, z0)]), ((-1, 0, 0), [(x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)]), ((1, 0, 0), [(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)]), ((0, -1, 0), [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)]), ((0, 1, 0), [(x0, y1, z0), (x0, y1, z1), (x1, y1, z1), (x1, y1, z0)])]
    g.b.mesh([(n, p, 0) for n, p in F], ["materials/tools/toolslightmapres.vmat"], "none")        # sharper light inside of these boxes, where people walk, less for the mountains
g.b.cubemap((500, 1300, 300), (-6400, -7600, -7200), (6100, 8300, 5000), 0)
for q in b.SPACE:
    if q["p"].area > 4e5 and q["lamp"]: c = q["p"].representative_point().coords[0]; x0, y0, x1, y1 = q["p"].bounds; g.b.cubemap((*c, q["z"] + 90), (x0, y0, q["z"] - 4), (x1, y1, q["top"]), 2)
# ---------------------------------------------------------------- people and data
CT = [(-850 + 62 * i, 130 + 82 * j, 180, 90) for j in range(4) for i in range(4)]; TS = [tuple(q) for q in b.BEDS]; count = {c: sum(1 for i in g.b.kids if g.E[i]["t"] == "CMapEntity" and cls(g.E, g.E[i]) == c) for c in ("info_player_terrorist", "info_player_counterterrorist")}
for c, L in (("info_player_terrorist", TS), ("info_player_counterterrorist", CT)):
    for x, y, z, yaw in L[count[c]:]: g.b.point(dict(classname=c, targetname="", enabled=1, priority=0), (x, y, z), (0, yaw, 0))
at = lambda x, y, z, f: [round(x + 3 * math.cos(math.radians(f)), 1), round(y + 3 * math.sin(math.radians(f)), 1), z + 52]; short = lambda s: s.lower().replace(" ", "")
TILES = [dict(name=a, places=[dict(n=f"tile_{a}_{i}", at=at(*q[:4]), hint=q[4]) for i, q in enumerate(l)]) for a, l in b.TILES.items()]
zone = lambda lo, hi, to: dict(lo=lo, hi=hi, to=to); SHORE, MINE = [140, -1700, -220, 90], [-700, 300, -1496, 180]; SLIDES = [-1000, -1650, -1496, 270]
ZONES = [zone([-5900, -7600, -720], [5600, -3020, -650], SHORE), zone([920, -3020, -720], [5600, -2700, -650], SHORE), zone([3700, 760, -720], [5340, 2060, -650], [3560, 1400, 4, 180]), zone([-2800, -400, -7200], [-2000, 400, -6900], MINE), zone([-5600, -7600, -3420], [1200, -1500, -3300], SLIDES)]
for e in g.E:        # the lamps of all areas: whiter and stronger or weaker at once
    if e["t"] == "CMapEntity" and cls(g.E, e) in ("light_omni2", "light_barn"): q = props(g.E, e); c = [int(v) for v in q["color"][1].split()[:3]]; w, f = house.MAP["lamps"]; setp(g.E, e, "color", " ".join(str(round(v + (max(c) - v) * w)) for v in c)); setp(g.E, e, "brightness_lumens", round(float(q["brightness_lumens"][1]) * f))
for e in g.E:
    if e["t"] == "CMapEntity" and cls(g.E, e) == "post_processing_volume": [setp(g.E, e, a, v) for a, v in dict(postprocessing=house.MAP["post"], minexposure=house.MAP["exposure"][0], maxexposure=house.MAP["exposure"][1]).items()]
g.finish(dict(lids=[dict(n=l["n"], kind=l["kind"], at=l["at"], lo=[*l["p"].bounds[:2], l["z0"]], hi=[*l["p"].bounds[2:], l["z1"]]) for l in b.LID], gates=[{k: d[k] for k in ("n", "kind", "at", "to")} for d in b.GATE], cells=[{k: c[k] for k in ("n", "at", "to")} for c in b.CELL], rides=RIDES, rules=b.RULES, press=b.PRESS, beds=b.BEDS, zones=ZONES, tiles=TILES, racks=RACKS, models=MODELS, small=[list(s) for s in b.SMALL], guns=[dict(n=q["n"], w=q["w"], clip=q["clip"], at=list(q["at"]), lid=q["lid"]) for q in b.GUNS],
    boat=dict(at=[2250, -1250, -260], hall=[0, 0, 300], lo=[2120, -1480, -345], hi=[2380, -850, -200]), free=[-350, -6200, 4504, 90], go={short(n): [round(v, 1) for v in p] for n, p in b.GOAL.items()}), TS, CT, moon=house.MAP["light"], sun=house.SUN["angle"]); print("meshes", k_.counts, "corners that failed", getattr(k_, "failed", 0), "| spawns", len(TS), len(CT))
