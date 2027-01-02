"""3D pictures of layout 3 with the real jails and monsters.   blender -b --factory-startup -P spiral3d.py -- MODELS_FOLDER OUT_FOLDER"""
import bpy, json, math, os, sys
from bpy_extras.object_utils import world_to_camera_view as see
from mathutils import Matrix, Vector
M, OUT = sys.argv[sys.argv.index("--") + 1:][:2]; D = os.path.dirname(os.path.abspath(__file__)); S = json.load(open(D + "/spiral.json")); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; LABEL = []
COL = {}
def mat(n, c):
    if n not in COL: COL[n] = bpy.data.materials.new(n); COL[n].diffuse_color = (*c, 1)
    return COL[n]
WHITE, ROCK, GOLD, GREEN, BLUE = (.86, .86, .9), (.42, .46, .6), (.85, .6, .2), (.32, .62, .42), (.25, .42, .8)
def mesh(n, v, f, m): e = bpy.data.meshes.new(n); e.from_pydata(v, [], f); e.materials.append(m); o = bpy.data.objects.new(n, e); sc.collection.objects.link(o); return o
def prism(n, top, z0, z1, m, foot=1.0):
    k = len(top); cx, cy = sum(p[0] for p in top) / k, sum(p[1] for p in top) / k; v = [(x, y, z1) for x, y in top] + [(cx + (x - cx) * foot, cy + (y - cy) * foot, z0) for x, y in top]; return mesh(n, v, [tuple(range(k)), tuple(range(2 * k - 1, k - 1, -1))] + [(i, i + k, (i + 1) % k + k, (i + 1) % k) for i in range(k)], m)
ring = lambda r, n=48: [(r * math.cos(6.28319 * i / n), r * math.sin(6.28319 * i / n)) for i in range(n)]
def turn(p, a): c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); return [(x * c - y * s, x * s + y * c) for x, y in p]
SKIN = {"gold": GOLD, "skin": (.30, .16, .16), "marble": WHITE, "red": (.5, .08, .08), "dark": (.12, .12, .14), "rune": (.4, .8, 1), "glass": (.7, .88, 1), "wood": (.32, .19, .1), "tooth": WHITE, "eye": (1, .3, .1), "bone": WHITE, "warm": (.7, .62, .5)}
CACHE = {}
def load(model):
    """an .obj of the game: its axes are y, z, x"""
    if model in CACHE: return CACHE[model]
    v, F, ms, cur = [], [], [], 0; names = []
    for l in open(os.path.join(M, model[7:-5] + ".obj")):
        if l[:2] == "v ": a, b, c = map(float, l.split()[1:4]); v.append((c, a, b))
        elif l[:2] == "f ": F.append([int(q.split("/")[0]) - 1 for q in l.split()[1:]]); ms.append(cur)
        elif l[:6] == "usemtl":
            n = l.split()[1].replace(".vmat", "")
            if n not in names: names.append(n)
            cur = names.index(n)
    e = bpy.data.meshes.new(model); e.from_pydata(v, [], F)
    for n in names or ["marble"]: c = next((SKIN[k] for k in SKIN if n.startswith(k)), (.55, .5, .48)); e.materials.append(mat("j_" + n, c))
    if ms: e.polygons.foreach_set("material_index", ms)
    CACHE[model] = e; return e
prism("plaza", ring(1600), -400, 0, mat("rock", ROCK), .75); prism("yard", ring(800), 0, 6, mat("yard", WHITE))
for g in (0, 180, 270): prism("arm", turn([(1500, -260), (3900, -260), (3900, 260), (1500, 260)], g), -80, 0, mat("rock", ROCK))
prism("guards", [(-560, 1560), (560, 1560), (560, 2200), (-560, 2200)], -300, 168, mat("guards", BLUE)); prism("cave", [(-900, -1950), (900, -1950), (900, 1950), (-900, 1950)], -1200, -1000, mat("cave", (.3, .5, .38)), .8); prism("deep", ring(2600), -2600, -2000, mat("deep", (.28, .2, .42)), .3); LABEL += [("GUARDS", (0, 1880, 330)), ("THE DEEP", (0, -2300, -1900))]
for k, c in (("near", GREEN), ("high", (.72, .42, .62))):
    for n, (a, z, w, d, h) in S[k].items():
        prism(n, turn([(3850, -w / 2), (3850 + d, -w / 2), (3850 + d, w / 2), (3850, w / 2)], a), z - 700, z - 40, mat("rock", ROCK), .25); prism(n + "t", turn([(3850, -w / 2), (3850 + d, -w / 2), (3850 + d, w / 2), (3850, w / 2)], a), z - 40, z, mat(k, c)); x, y = turn([(3850 + d / 2, 0)], a)[0]; LABEL.append((n + (f"  +{z}" if z else ""), (x, y, z + 260)))
R = [q for q in S["road"] if q[1] is not None]; v = [(*turn([(r, 0)], a)[0], z + dz) for a, z in R for dz in (0, -60) for r in (3400, 3800)]; mesh("road", v, [f for i in range(len(R) - 1) for b in (4 * i,) for f in ((b, b + 1, b + 5, b + 4), (b + 2, b + 6, b + 7, b + 3), (b, b + 4, b + 6, b + 2), (b + 1, b + 3, b + 7, b + 5))], mat("road", (.95, .8, .45)))
bpy.ops.mesh.primitive_torus_add(major_radius=2200, minor_radius=45, major_segments=96, location=(0, 0, 1750)); bpy.context.object.data.materials.append(mat("gold", GOLD))
# the angel: only a sign for its place and size
prism("body", ring(230, 20), 700, 1350, mat("angel", (.95, .93, .85)), .25); bpy.ops.mesh.primitive_uv_sphere_add(radius=95, location=(0, 0, 1470)); bpy.context.object.data.materials.append(mat("angel", WHITE))
for s in (-1, 1): mesh("wing", [(0, s * 90, 1300), (0, s * 1500, 1700), (0, s * 1250, 1250), (0, s * 700, 950), (0, s * 120, 950)], [(0, 1, 2, 3, 4)], mat("angel", WHITE))
for j in S["jails"]:
    n = j["name"]; d = json.load(open(os.path.join(M, "jails", n + ".json"))); P = d.get("pieces") or [dict(model=f"models/jails/dragon_{q}.vmdl", off=(0, 0, 0), yaw=0, size=1) for q in ("jail", "things", "hoard")] + [dict(model="models/dragon/head.vmdl", off=d["head"], yaw=0, size=d["size"])]
    T = Matrix.Rotation(math.radians(j["a"]), 4, "Z") @ Matrix.Translation((j["r"] + j["front"], 0, j["z"])) @ Matrix.Rotation(math.pi, 4, "Z")
    for q in P: o = bpy.data.objects.new(n, load(q["model"])); sc.collection.objects.link(o); o.matrix_world = T @ Matrix.Translation(q["off"]) @ Matrix.Rotation(math.radians(q["yaw"]), 4, "Z") @ Matrix.Scale(q["size"], 4)
    if j["z"]: prism("stairs", turn([(1560, -110), (j["r"] + 40, -110), (j["r"] + 40, 110), (1560, 110)], j["a"]), 0, 1, mat("road", GOLD)); o = bpy.data.objects["stairs" if "stairs" in bpy.data.objects else 0]; o.name = "st_" + n; [setattr(p, "co", (p.co.x, p.co.y, p.co.z + j["z"] * max(0, min(1, (math.hypot(p.co.x, p.co.y) - 1560) / (j["r"] - 1560))))) for p in o.data.vertices]
sc.render.engine = "BLENDER_WORKBENCH"; w = bpy.data.worlds.new("w"); sc.world = w; w.color = (.33, .47, .72); s = sc.display.shading; s.light = "STUDIO"; s.color_type = "MATERIAL"; s.show_shadows = True; s.shadow_intensity = .35; s.show_cavity = True; s.cavity_type = "WORLD"; s.background_type = "WORLD"; sc.display.light_direction = (.35, .5, .8); sc.view_settings.view_transform = "Standard"; sc.render.resolution_x, sc.render.resolution_y = 1800, 1100
def shot(n, at, to, lens, labels=True):
    c = bpy.data.cameras.new(n); c.lens = lens; c.clip_start = 5; c.clip_end = 60000; o = bpy.data.objects.new(n, c); sc.collection.objects.link(o); o.location = at; o.rotation_euler = (Vector(to) - Vector(at)).to_track_quat("-Z", "Y").to_euler(); sc.camera = o; bpy.context.view_layer.update(); sc.render.filepath = f"{OUT}/{n}.png"; bpy.ops.render.render(write_still=True)
    json.dump([(t, q.x, 1 - q.y) for t, p in LABEL for q in (see(sc, o, Vector(p)),) if q.z > 0 and 0 < q.x < 1 and 0 < q.y < 1] if labels else [], open(f"{OUT}/{n}.json", "w"))
shot("spiral_side", (7500, -13500, 7200), (0, 100, 250), 40); shot("spiral_yard", (-250, -1450, 72), (250, 1500, 900), 17, False); shot("spiral_low", (12500, -9500, 900), (0, 0, 450), 42); print("SPIRAL ok")
