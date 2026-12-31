"""3D pictures of district 1 as blocks.   blender -b --factory-startup -P district1_3d.py -- OUT_FOLDER"""
import bpy, json, math, os, sys, random
from mathutils import Vector
OUT = sys.argv[sys.argv.index("--") + 1]; S = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "district1.json"))); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; COL = {}; R = random.Random(4)
def mat(c):
    if c not in COL: COL[c] = bpy.data.materials.new(str(c)); COL[c].diffuse_color = (*c, 1)
    return COL[c]
def mesh(v, f, c): e = bpy.data.meshes.new("m"); e.from_pydata(v, [], f); e.materials.append(mat(c)); e.validate(); o = bpy.data.objects.new("m", e); sc.collection.objects.link(o); return o
def prism(p, z0, z1, c, foot=1.0, slope=None):
    k = len(p); cx, cy = sum(q[0] for q in p) / k, sum(q[1] for q in p) / k; top = slope or (lambda x, y: z1); return mesh([(x, y, top(x, y)) for x, y in p] + [(cx + (x - cx) * foot, cy + (y - cy) * foot, z0) for x, y in p], [tuple(range(k)), tuple(range(2 * k - 1, k - 1, -1))] + [(i, i + k, (i + 1) % k + k, (i + 1) % k) for i in range(k)], c)
box = lambda x0, y0, x1, y1, z0, z1, c: prism([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1, c)
def cut(o, x0, y0, x1, y1, z0, z1): b = box(x0, y0, x1, y1, z0, z1, FLOOR); m = o.modifiers.new("c", "BOOLEAN"); m.object = b; m.operation = "DIFFERENCE"; m.solver = "EXACT"; b.hide_render = True
GRASS = (.5, .68, .42); ROCK, FLOOR, WALL, ROOF, GOLD, DARK, GLASS, MAN, GUARD = (.42, .46, .6), (.86, .84, .8), (.93, .91, .87), (.62, .32, .24), (.85, .62, .24), (.16, .18, .26), (.55, .85, 1), (.95, .4, .1), (.15, .35, .9)
def cyl(x, y, r, z0, z1, c, foot=1): prism([(x + r * math.cos(i * math.pi / 12), y + r * math.sin(i * math.pi / 12)) for i in range(24)], z0, z1, c, foot)
o = prism(S["main"], -40, 0, FLOOR); cut(o, -800, -200, 100, 700, -64, 90); prism(S["main"], -900, -64, ROCK, .35); prism(S["east"], -40, 0, GRASS); prism(S["east"], -620, -40, ROCK, .3); prism(S["chisle"], 24, 64, FLOOR); prism(S["chisle"], -1050, 24, ROCK, .25); prism(S["mill"], 280, 320, GRASS); prism(S["mill"], -160, 280, ROCK, .2); prism(S["cause"], -70, 0, FLOOR, 1, lambda x, y: 64 * max(0, min(1, (x - 455) / 265)));
for x, y, s, z in S["stones"]: cyl(x, y, s, z - 110, z, ROCK, .3)
prism(S["road"], -60, 0, FLOOR); prism(S["link"], -200, 0, FLOOR, 1, lambda x, y: 64 * max(0, min(1, (y + 110) / 270)))
# main square: colored fields, lower than the street
for i in range(15):
    for j in range(15): box(-800 + 60 * i, -200 + 60 * j, -742 + 60 * i, -142 + 60 * j, -64, -40 + .1, R.choice([(.85, .25, .25), (.25, .5, .9), (.95, .8, .3), (.35, .75, .4), (.6, .35, .8)]))
# chapel: walls with holes, half of the roof is gone, glass floor
W = S["chapel"]
for i, (a, b) in enumerate(zip(W, W[1:] + W[:1])):
    d = Vector((b[0] - a[0], b[1] - a[1])); n = Vector((-d.y, d.x)).normalized() * 26; h = (430, 520, 700, 560, 300)[i % 5]; q = prism([tuple(a), tuple(b), (b[0] + n.x, b[1] + n.y), (a[0] + n.x, a[1] + n.y)], 64, 64 + h, WALL)
    for k in range(1, 4): p = Vector(a) + d * k / 4; cut(q, p.x - 55, p.y - 55, p.x + 55, p.y + 55, 250, 440)
    if i == 4: cut(q, 715, 620, 815, 880, 50, 240)
    if i == 0: cut(q, 1710, 300, 1910, 400, 50, 230)
box(930, 580, 1730, 1380, 64, 70, GLASS)
for i in range(16): box(520 + 60 * i, -986, 577 + 60 * i, -914, -16, 0, GOLD)
box(-710, -2050, -190, -1650, -200, -160, FLOOR); prism([(-710, -2050), (-190, -2050), (-190, -1650), (-710, -1650)], -700, -200, ROCK, .3); prism(S["stair"], -240, 0, FLOOR, 1, lambda x, y: -160 * max(0, min(1, (-1440 - y) / 220)))
for h, z in zip(S["house"], (260, 330, 280, 250, 300, 110)):
    prism(h, 0, z, WALL); cx, cy = sum(p[0] for p in h) / 4, sum(p[1] for p in h) / 4
    if z > 110: mesh([(cx + (x - cx) * 1.08, cy + (y - cy) * 1.08, z) for x, y in h] + [(cx - 70, cy, z + 120), (cx + 70, cy, z + 120)], [(0, 1, 5, 4), (1, 2, 5), (2, 3, 4, 5), (3, 0, 4)], ROOF)
prism(S["walk"], 176, 192, GOLD); prism(S["spur"], 176, 192, GOLD)
cyl(330, -450, 160, 0, 420, WALL); cyl(330, -450, 200, 420, 450, GOLD); cyl(330, -450, 150, 450, 640, ROOF); mesh([(330 + 215 * math.cos(i * math.pi / 12), -450 + 215 * math.sin(i * math.pi / 12), 560) for i in range(24)] + [(330, -450, 860)], [(i, (i + 1) % 24, 24) for i in range(24)], ROOF)
for x, y in ((-150, -640), (-720, -540), (-1130, -450), (-1130, -260), (-330, -1330)): cyl(x, y, 26, 0, 192, WALL)
for x, y, s in ((1900, -330, 1.2), (2180, -640, 1), (1700, -560, .9), (1990, -1300, .8), (-1120, 520, 1), (-160, 1530, .8), (-1160, -860, .7), (380, 1230, .7)): z = 0; cyl(x, y, 14 * s, z, z + 130 * s, (.4, .28, .18)); cyl(x, y, 95 * s, z + 110 * s, z + 300 * s, (.3, .55, .32), 1.25)
for i in range(26):
    x, y = R.choice([(-1050, 150), (-980, -400), (-500, -420), (180, 250), (-300, 860), (440, 600), (-250, -1000), (420, -1000), (1650, -760), (1950, -240), (640, 740), (-450, -1850), (0, -760)]); x += R.uniform(-90, 90); y += R.uniform(-60, 60); z = -160 if y < -1600 else 0; cyl(x, y, 16, z, z + 72, MAN)
for x, y in ((-450, -600), (-300, -1200), (350, 200), (-1000, -430)): cyl(x, y, 16, 192, 264, GUARD)
for x, y, z in ((-1500, -1800, -100), (-1150, -1900, -140), (300, -1750, -80), (750, -1950, -120)): cyl(x, y, 34, z - 60, z + 260, WALL)
# the mill, and what flies: pieces of the chapel, small rocks, two boats. Only to look at, nobody stands on them
cyl(-1330, 2010, 110, 320, 640, WALL, 1.25); cyl(-1330, 2010, 125, 640, 660, ROOF); mesh([(-1330 + 125 * math.cos(i * math.pi / 12), 2010 + 125 * math.sin(i * math.pi / 12), 660) for i in range(24)] + [(-1330, 2010, 790)], [(i, (i + 1) % 24, 24) for i in range(24)], ROOF)
for a in (20, 110, 200, 290): c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); mesh([(-1330 + c * u - s * v, 1868, 610 + s * u + c * v) for u, v in ((25, -8), (300, -8), (300, 62), (25, 62))], [(0, 1, 2, 3)], WALL)
def chunk(x, y, z, a, b, h, c): o = box(-a, -b, a, b, -h, h, c); o.location = (x, y, z); o.rotation_euler = [R.uniform(-.5, .5) for _ in range(3)]
for x, y, z, a, b, h in ((1050, 1250, 640, 90, 16, 60), (1330, 1500, 820, 130, 16, 70), (1700, 1420, 700, 60, 16, 90), (1850, 800, 780, 80, 16, 50), (1560, 950, 930, 40, 40, 60), (960, 620, 760, 50, 16, 40)): chunk(x, y, z, a, b, h, WALL)
for _ in range(34):
    a = R.uniform(0, 6.283); d = R.uniform(2700, 4300); s = R.uniform(35, 170); x, y, z = 300 + d * math.cos(a), 100 + d * math.sin(a), R.uniform(-700, 1100)
    if y > -1200 or z < -350: cyl(x, y, s, z - s * 1.6, z, ROCK, .25); cyl(x, y, s, z, z + 8, GRASS if s > 90 else FLOOR)
for x, y, z, t_ in ((-2300, 900, 420, .5), (2650, 700, 520, 1.9)):
    f = lambda p: [(x + math.cos(t_) * u - math.sin(t_) * v, y + math.sin(t_) * u + math.cos(t_) * v) for u, v in p]; prism(f([(-150, -45), (110, -45), (190, 0), (110, 45), (-150, 45)]), z - 60, z, (.45, .3, .2), .7); prism(f([(-6, -4), (6, -4), (6, 4), (-6, 4)]), z, z + 230, (.45, .3, .2)); (ax, ay), (bx, by) = f([(0, -95), (0, 95)]); mesh([(ax, ay, z + 60), (bx, by, z + 60), (bx, by, z + 215), (ax, ay, z + 215)], [(0, 1, 2, 3)], WALL)
sc.render.engine = "BLENDER_WORKBENCH"; w = bpy.data.worlds.new("w"); sc.world = w; w.color = (.33, .47, .72); s = sc.display.shading; s.light = "STUDIO"; s.color_type = "MATERIAL"; s.show_shadows = True; s.shadow_intensity = .35; s.show_cavity = True; s.cavity_type = "WORLD"; s.background_type = "WORLD"; sc.display.light_direction = (.35, .5, .8); sc.view_settings.view_transform = "Standard"; sc.render.resolution_x, sc.render.resolution_y = 1700, 1000
def shot(n, at, to, lens): c = bpy.data.cameras.new(n); c.lens = lens; c.clip_start = 5; c.clip_end = 40000; o = bpy.data.objects.new(n, c); sc.collection.objects.link(o); o.location = at; o.rotation_euler = (Vector(to) - Vector(at)).to_track_quat("-Z", "Y").to_euler(); sc.camera = o; sc.render.image_settings.file_format = "JPEG"; sc.render.filepath = f"{OUT}/{n}.jpg"; bpy.ops.render.render(write_still=True)
shot("district1_air", (-3300, -4700, 3200), (420, -120, 40), 36); shot("district1_in", (-1750, -400, 74), (200, -40, 150), 19); shot("district1_bridge", (430, -1080, 74), (1700, 420, 260), 17); shot("district1_guard", (60, -560, 258), (-500, 700, 20), 15)
