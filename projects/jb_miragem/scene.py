"""The cut must be rendered alone, not in one call with outside views. The whole hotel at real size as a Blender scene, and pictures of it. Only a PREVIEW: shapes are simple, nothing here goes into the map.
    blender -b -P scene.py -- OUT VIEW[,VIEW] [samples] [width]        views: see VIEWS at the end. Textures and furniture: work/polyhaven (CC0)"""
import bpy, glob, math, os, random, sys
from mathutils import Matrix, Vector, noise
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); from layout_v2 import *
A = sys.argv[sys.argv.index("--") + 1:]; OUT, WANT = A[0], A[1].split(","); SAMPLES = int(A[2]) if len(A) > 2 else 96; WIDTH = int(A[3]) if len(A) > 3 else 1600
CACHE = os.path.join(HERE, "../../work/polyhaven"); S = .0254; rnd = random.Random(7); bpy.ops.wm.read_factory_settings(use_empty=True); SC = bpy.context.scene; COL = SC.collection
sin, cos, pi = math.sin, math.cos, math.pi; rad = math.radians; T = Matrix.Identity(4)
inside = {"baths", "hall", "casino", "cave", "salon"} & set(WANT); OUT_ = {"outside", "air", "north", "hall", "baths", "salon", "station"} & set(WANT)
# ---------------------------------------------------------------- materials
M = {}; HAZE = []
def hexc(h): h = h.lstrip("#"); return tuple(((int(h[i:i + 2], 16) / 255 + .055) / 1.055) ** 2.4 if int(h[i:i + 2], 16) > 10 else int(h[i:i + 2], 16) / 255 / 12.92 for i in (0, 2, 4))
def mat(n, tex=None, tint="#ffffff", size=2., rough=None, metal=0., bump=.3, emit=0, gray=False, haze=False, mix=1., alpha=1.):
    m = bpy.data.materials.new(n); m.use_nodes = True; N, K = m.node_tree.nodes, m.node_tree.links; b = N["Principled BSDF"]; c = hexc(tint); col = None; b.inputs["Metallic"].default_value = metal
    if tex:
        co = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1 / size,) * 3; K.new(co.outputs["Object"], mp.inputs[0])
        def img(f, data):
            i = N.new("ShaderNodeTexImage"); i.image = bpy.data.images.load(f"{CACHE}/{tex}/{f}.jpg", check_existing=True); i.projection = "BOX"; i.projection_blend = .15; i.image.colorspace_settings.name = "Non-Color" if data else "sRGB"; K.new(mp.outputs[0], i.inputs[0]); return i.outputs[0]
        d = img("diff", False); x = d
        if gray: g = N.new("ShaderNodeHueSaturation"); g.inputs["Saturation"].default_value = 0; g.inputs["Value"].default_value = gray; K.new(d, g.inputs["Color"]); x = g.outputs[0]
        q = N.new("ShaderNodeMix"); q.data_type = "RGBA"; q.blend_type = "MULTIPLY"; q.inputs[0].default_value = mix; K.new(x, q.inputs[6]); q.inputs[7].default_value = (*c, 1); col = q.outputs[2]; K.new(col, b.inputs["Base Color"])
        s = N.new("ShaderNodeSeparateColor"); K.new(img("arm", True), s.inputs[0])
        if rough is None: K.new(s.outputs[1], b.inputs["Roughness"])
        if bump: u = N.new("ShaderNodeBump"); u.inputs["Strength"].default_value = bump; u.inputs["Distance"].default_value = .02; K.new(d, u.inputs["Height"]); K.new(u.outputs[0], b.inputs["Normal"])
    else: b.inputs["Base Color"].default_value = (*c, 1)
    if rough is not None: b.inputs["Roughness"].default_value = rough
    if emit: b.inputs["Emission Color"].default_value = (*c, 1); b.inputs["Emission Strength"].default_value = emit
    if haze:        # far things become pale and blue, like in wet mountain air
        cam = N.new("ShaderNodeCameraData"); r = N.new("ShaderNodeMapRange"); r.inputs["From Min"].default_value = 60; r.inputs["From Max"].default_value = 650; r.inputs["To Max"].default_value = .78; HAZE.append(r); K.new(cam.outputs["View Distance"], r.inputs[0])
        e = N.new("ShaderNodeEmission"); e.inputs[0].default_value = (.52, .66, .78, 1); e.inputs[1].default_value = .8; ms = N.new("ShaderNodeMixShader"); K.new(r.outputs[0], ms.inputs[0]); K.new(b.outputs[0], ms.inputs[1]); K.new(e.outputs[0], ms.inputs[2]); K.new(ms.outputs[0], N["Material Output"].inputs[0])
    M[n] = m; return m
mat("ivory", "beige_wall_001", "#fff3dc", 2, .8, gray=1.75, bump=.15); mat("white", "beige_wall_001", "#fdfaf2", 2, .6, gray=1.8, bump=.08); mat("sea", "long_white_tiles", "#3f9a91", 1.3, .18, bump=.5); mat("sealight", "long_white_tiles", "#8fd0c4", 1.3, .15, bump=.5); mat("deck", "marble_01", "#f4ead8", 2.4, .25, gray=1.25)
mat("domein", None, "#4f9f95", rough=.6); mat("plaster", None, "#f6ecd8", rough=.75); mat("soil", "aerial_grass_rock", "#6b4f3c", 8, 1, gray=1.6, bump=.6); mat("coral", None, "#d4533c", rough=.5); mat("dome", "long_white_tiles", "#2f8f86", 1.1, .22, bump=.6); mat("seapaint", None, "#1f6f6a", rough=.55); mat("brass", None, "#c8963e", rough=.24, metal=1); mat("iron", None, "#e9ece6", rough=.4); mat("roof", "clay_roof_tiles_02", "#ffe2cc", 3, .8, bump=1)
mat("wood", "european_walnut_veneer_04", "#ffffff", 1.6, .35); mat("planks", "wood_planks", "#e8d2b4", 2, .7, bump=.6); mat("black", "marble_mosaic_tiles", "#1b1f22", 2, .12, gray=.6, bump=.05); mat("marble", "marble_01", "#fbf6ea", 3, .1, gray=1.3, bump=.05); mat("parquet", "herringbone_parquet", "#e8c9a0", 2.2, .3)
mat("rock", "cliff_side", "#8d7f74", 5, .8, gray=1., bump=1.5); mat("rockwet", "dark_rock_02", "#8fa6a8", 4, .35, gray=2.2, bump=1.2); mat("wine", "velour_velvet", "#7c1420", 1.5, .95, gray=2.6, bump=.5); mat("felt", "velour_velvet", "#17694a", 1, .95, gray=2.4); mat("cream", None, "#eadfc4", rough=.45)
mat("court", "cobblestone_pavement", "#f6e6cd", 3, gray=2.1, bump=.8); mat("terrace", "pavement_01", "#f1e0c6", 2.4, gray=1.5, bump=.6); mat("grass", "grass_ground", "#8fbf4f", 5, 1, gray=1.5, haze=True); mat("lawn", "grass_ground", "#9bd04f", 3, 1, gray=1.5); mat("line", None, "#ffffff", rough=.9); mat("earth", "aerial_grass_rock", "#7f8f5a", 14, 1, gray=1.25, haze=True, bump=1); mat("granite", "cliff_side", "#8b8f93", 60, .9, gray=1.1, haze=True, bump=1)
mat("trunk", None, "#a79c89", rough=.9); mat("frond", None, "#3f7a2e", rough=.5); mat("glow", None, "#ffdca0", emit=9); mat("sky", None, "#cfe6ff", emit=6); mat("prisoner", None, "#ef7d22", rough=.7); mat("guard", None, "#1d3557", rough=.6); mat("skin", None, "#c99a73", rough=.6); mat("red", None, "#b3202a", rough=.4); mat("dark", None, "#16181a", rough=.5); mat("steel", None, "#8d969b", rough=.3, metal=1); mat("rope", None, "#3a3a3a", rough=.8)
def special():
    m = mat("water", None, "#0f5b57", rough=.04); N, K = m.node_tree.nodes, m.node_tree.links; b = N["Principled BSDF"]; co = N.new("ShaderNodeTexCoord"); n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 1.1; n.inputs["Detail"].default_value = 4; u = N.new("ShaderNodeBump"); u.inputs["Strength"].default_value = .12; u.inputs["Distance"].default_value = .15; K.new(co.outputs["Object"], n.inputs[0]); K.new(n.outputs[0], u.inputs["Height"]); K.new(u.outputs[0], b.inputs["Normal"]); b.inputs["Specular IOR Level"].default_value = .8
    m = mat("glass", None, "#e8fff8", rough=.02); b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Alpha"].default_value = .12
    m = mat("leaf", None, "#2f5f2a", rough=.9, haze=True); N, K = m.node_tree.nodes, m.node_tree.links; o = N.new("ShaderNodeObjectInfo"); r = N.new("ShaderNodeValToRGB"); e = r.color_ramp.elements; e[0].color = (*hexc("#1f4a22"), 1); e[1].color = (*hexc("#7f9a3a"), 1); [setattr(r.color_ramp.elements.new(p), "color", (*hexc(c), 1)) for p, c in ((.35, "#2f6a2c"), (.7, "#4c8436"), (.93, "#6f9440"), (.955, "#9a62b0"))]; e[len(e) - 1].color = (*hexc("#a873ba"), 1); nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3.2; nz.inputs["Detail"].default_value = 6; cc = N.new("ShaderNodeTexCoord"); K.new(cc.outputs["Object"], nz.inputs[0]); bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 1; bp.inputs["Distance"].default_value = .5; K.new(nz.outputs[0], bp.inputs["Height"]); K.new(bp.outputs[0], N["Principled BSDF"].inputs["Normal"]); K.new(o.outputs["Random"], r.inputs[0]); K.new(r.outputs[0], N["Principled BSDF"].inputs["Base Color"])        # some purple crowns: quaresmeira trees
special()
# ---------------------------------------------------------------- shapes, everything in CS2 units
def put(data, name, m, mx=None, smooth=False):
    o = bpy.data.objects.new(name, data); COL.objects.link(o); q = (T @ (mx or Matrix.Identity(4))).copy(); q.translation *= S; o.matrix_world = q
    for x in ([m] if isinstance(m, str) else m): data.materials.append(M[x])
    if smooth and hasattr(data, "polygons"): data.polygons.foreach_set("use_smooth", [True] * len(data.polygons))
    return o
def mesh(V, F, m, smooth=False, mx=None, idx=None):
    d = bpy.data.meshes.new("m"); d.from_pydata([tuple(c * S for c in v) for v in V], [], F); d.update(); o = put(d, "m", m, mx, smooth)
    if idx: d.polygons.foreach_set("material_index", idx)
    return o
def box(x0, y0, z0, x1, y1, z1, m, yaw=0, tilt=0):
    c = ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2); h = (abs(x1 - x0) / 2, abs(y1 - y0) / 2, abs(z1 - z0) / 2); V = [(a * h[0], b * h[1], c_ * h[2]) for a in (-1, 1) for b in (-1, 1) for c_ in (-1, 1)]
    return mesh(V, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m, mx=Matrix.Translation(c) @ Matrix.Rotation(rad(yaw), 4, "Z") @ Matrix.Rotation(rad(tilt), 4, "Y"))
def lathe(prof, m, at=(0, 0, 0), n=48, a0=0, a1=360, smooth=True, idx=None):
    full = a1 - a0 >= 360; k = n if full else n + 1; V = [(r * cos(rad(a0 + (a1 - a0) * i / n)), r * sin(rad(a0 + (a1 - a0) * i / n)), z) for i in range(k) for r, z in prof]; p = len(prof)
    F = [(i * p + j, ((i + 1) % k) * p + j, ((i + 1) % k) * p + j + 1, i * p + j + 1) for i in range(n) for j in range(p - 1)]; return mesh(V, F, m, smooth, Matrix.Translation(at))
def cyl(x, y, z0, z1, r, m, r1=None, n=20): r1 = r if r1 is None else r1; return lathe([(0, 0), (r, 0), (r, 0), (r1, z1 - z0), (r1, z1 - z0), (0, z1 - z0)], m, (x, y, z0), n, smooth=False)
def flat(pts, z0, z1, m, holes=()):        # a plate with any outline
    c = bpy.data.curves.new("c", "CURVE"); c.dimensions = "2D"; c.fill_mode = "BOTH"; c.extrude = abs(z1 - z0) / 2 * S
    for q in (pts, *holes): s = c.splines.new("POLY"); s.points.add(len(q) - 1); s.use_cyclic_u = True; [setattr(s.points[i], "co", (x * S, y * S, 0, 1)) for i, (x, y) in enumerate(q)]
    return put(c, "flat", m, Matrix.Translation((0, 0, (z0 + z1) / 2)))
def arch(s0, s1, z0, z1, n=12): r = (s1 - s0) / 2; return [(s0, z0), (s1, z0)] + [((s0 + s1) / 2 + r * cos(pi * i / n), z1 - r + r * sin(pi * i / n)) for i in range(n + 1)]
def wall(p, q, z0, z1, m, holes=(), t=16, frame=None):        # holes: (from, to, low, high, round top)
    L = math.dist(p, q); d = ((q[0] - p[0]) / L, (q[1] - p[1]) / L); H = [arch(*h[:4]) if h[4] else [(h[0], h[2]), (h[1], h[2]), (h[1], h[3]), (h[0], h[3])] for h in holes]
    mx = Matrix(((d[0], 0, d[1], p[0]), (d[1], 0, -d[0], p[1]), (0, 1, 0, 0), (0, 0, 0, 1))); c = bpy.data.curves.new("w", "CURVE"); c.dimensions = "2D"; c.fill_mode = "BOTH"; c.extrude = t / 2 * S
    for o in ([(0, z0), (L, z0), (L, z1), (0, z1)], *H): s = c.splines.new("POLY"); s.points.add(len(o) - 1); s.use_cyclic_u = True; [setattr(s.points[i], "co", (x * S, y * S, 0, 1)) for i, (x, y) in enumerate(o)]
    put(c, "wall", m, mx)
    if frame:
        for h, o in zip(holes, H):
            c = bpy.data.curves.new("f", "CURVE"); c.dimensions = "3D"; c.bevel_depth = 5 * S; c.bevel_resolution = 1; s = c.splines.new("POLY"); s.points.add(len(o) - 1); s.use_cyclic_u = True; [setattr(s.points[i], "co", (x * S, y * S, 0, 1)) for i, (x, y) in enumerate(o)]; put(c, "frame", frame, mx)
            if h[5:]:        # window bars
                n = h[5]; w = h[1] - h[0]
                for i in range(1, n): s = h[0] + w * i / n; e = abs(s - (h[0] + h[1]) / 2); top = h[3] - (w / 2 - math.sqrt(max(0, w * w / 4 - e * e)) if h[4] else 0); pipe([tuple(mx @ Vector((s, h[2], 0))), tuple(mx @ Vector((s, top, 0)))], 1.8, frame)
                z = h[2] + 60
                while z < h[3] - w / 2: pipe([tuple(mx @ Vector((h[0], z, 0))), tuple(mx @ Vector((h[1], z, 0)))], 1.5, frame); z += 60
def band(p, q, z0, z1, m, holes, t):
    L = math.dist(p, q); d = ((q[0] - p[0]) / L, (q[1] - p[1]) / L); at = lambda s: (p[0] + d[0] * s, p[1] + d[1] * s); e = 0
    for h in sorted(holes) + [(L, L, 0, 0)]:
        if h[0] > e: wall(at(e), at(h[0]), z0, z1, m, t=t)
        if h[1] > h[0] and h[2] > z0 + 1: wall(at(h[0]), at(h[1]), z0, min(z1, h[2]), m, t=t)
        e = h[1]
def pipe(pts, r, m, cyc=False, r1=None, kind="POLY"):
    c = bpy.data.curves.new("p", "CURVE"); c.dimensions = "3D"; c.bevel_depth = r * S; c.bevel_resolution = 3; c.use_fill_caps = True; s = c.splines.new(kind); s.points.add(len(pts) - 1); s.use_cyclic_u = cyc
    for i, p in enumerate(pts): s.points[i].co = (*[v * S for v in p], 1); s.points[i].radius = 1 if r1 is None else 1 + (r1 / r - 1) * i / (len(pts) - 1)
    if kind == "NURBS": s.use_endpoint_u = True; s.order_u = 4
    return put(c, "pipe", m)
def rail(pts, z, m="iron", h=40, step=16):
    for k in (h, 8): pipe([(x, y, z + k) for x, y in pts], 1.8 if k == h else 1.1, m)
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = max(1, round(math.dist((x0, y0), (x1, y1)) / step)); [pipe([(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n, z), (x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n, z + h)], .8, m) for i in range(n + 1)]
LIB = {}
def prop(name, x, y, z, yaw=0, size=1.):
    if name not in LIB:
        before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=glob.glob(f"{CACHE}/{name}/*.gltf")[0]); new = [o for o in bpy.data.objects if o not in before]; c = bpy.data.collections.new(name)
        for o in new: [q.objects.unlink(o) for q in list(o.users_collection)]; c.objects.link(o)
        LIB[name] = c
    o = bpy.data.objects.new(name, None); o.instance_type = "COLLECTION"; o.instance_collection = LIB[name]; COL.objects.link(o); q = T @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(rad(yaw), 4, "Z"); q.translation *= S; o.matrix_world = q @ Matrix.Scale(size, 4); return o
def copies(make):        # makes a thing once at 0 0 0, afterwards only copies of it
    global COL, T
    c = bpy.data.collections.new("copy"); a, b = COL, T; COL, T = c, Matrix.Identity(4); make(); COL, T = a, b
    def go(x, y, z, yaw=0, size=1., tilt=0): o = bpy.data.objects.new("c", None); o.instance_type = "COLLECTION"; o.instance_collection = c; COL.objects.link(o); q = T @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(rad(yaw), 4, "Z") @ Matrix.Rotation(rad(tilt), 4, "Y"); q.translation *= S; o.matrix_world = q @ Matrix.Scale(size, 4); return o
    return go
def text(s, x, y, z, size, m, yaw=0, up=True, depth=1.5, flatdown=False):
    c = bpy.data.curves.new("t", "FONT"); c.body = s; c.size = size * S; c.align_x = c.align_y = "CENTER"; c.extrude = depth * S; f = "C:/Windows/Fonts/georgiab.ttf"; c.font = bpy.data.fonts.load(f, check_existing=True); r = Matrix.Rotation(rad(yaw), 4, "Z") @ (Matrix.Rotation(rad(90), 4, "X") if up else Matrix.Identity(4)); return put(c, "text", m, Matrix.Translation((x, y, z)) @ r)
def light(kind, x, y, z, watt, color, size=20, aim=None, angle=60, blend=.5):
    l = bpy.data.lights.new("l", kind); l.energy = watt; l.color = hexc(color)
    if kind == "AREA": l.size = size * S
    else: l.shadow_soft_size = size * S
    if kind == "SPOT": l.spot_size = rad(angle); l.spot_blend = blend
    o = bpy.data.objects.new("l", l); COL.objects.link(o); p = T @ Vector((x, y, z)); d = (T @ Vector(aim) - p) if aim else Vector((0, 0, -1)); o.matrix_world = Matrix.Translation(p * S) @ d.to_track_quat("-Z", "Y").to_matrix().to_4x4(); o.visible_camera = False; return o
# ---- things that come again and again
def person(c):
    def f(): lathe([(0, 0), (7, 0), (8, 30), (11, 52), (9, 58), (3, 60), (3, 62)], c, n=14); lathe([(0, 61), (4, 62), (5, 67), (4, 71), (0, 73)], "skin", n=12)
    return f
def figures(): return copies(person("prisoner")), copies(person("guard"))
T_, CT_ = figures()
def palmtree(h, fr=15, lean=0):
    def f():
        r = random.Random(h); pipe([(lean * (i / 8) ** 2, 0, h * i / 8) for i in range(9)], 15, "trunk", r1=8); pipe([(lean, 0, h), (lean, 0, h + 62)], 9, "frond", r1=5); V, F = [], []
        for k in range(fr):
            a = 2 * pi * k / fr + r.uniform(-.15, .15); L = r.uniform(130, 165); rise = r.uniform(.25, 1.15); last = None
            for i in range(20):
                t = i / 19; d = L * t; z = h + 55 + L * (rise * t - 1.25 * t * t); c = Vector((lean + cos(a) * d, sin(a) * d, z)); side = Vector((-sin(a), cos(a), 0)); w = 42 * math.sin(min(1, t * 1.25 + .08) * pi) ** .7 + 2
                for s in (-1, 1): n = len(V); tip = c + side * s * w + Vector((cos(a) * 16, sin(a) * 16, -w * .45)); V += [tuple(c), tuple(c + Vector((cos(a) * 6.5, sin(a) * 6.5, 0))), tuple(tip)]; F.append((n, n + 1, n + 2))
        mesh(V, F, "frond")
    return f
def balustrade():        # one piece of 64
    box(0, -7, 0, 64, 7, 6, "white"); box(0, -8, 38, 64, 8, 46, "white"); [lathe([(3, 0), (5, 2), (3, 6), (6.5, 14), (3.4, 25), (5, 30), (3, 32)], "white", (8 + 16 * i, 0, 6), 10) for i in range(4)]
exec(compile(open(os.path.join(HERE, "north.py"), encoding="utf8").read(), "north.py", "exec"))
# ================================================================ THE PLACES
def dome():
    prof = [(600 * cos(rad(a)) ** .92 if a < 78 else 0, 600 + 500 * sin(rad(a))) for a in range(0, 79, 3)]; prof = [(r, z) for r, z in prof if r > 128]; lathe([(r + 14, z + 10) for r, z in prof], "dome", n=96); lathe([(r - 4, z) for r, z in prof], "domein", n=96)
    for i in range(16): a = 2 * pi * (i + .5) / 16; pipe([((r + 20) * cos(a), (r + 20) * sin(a), z + 12) for r, z in prof], 8, "white")
    z = prof[-1][1]; lathe([(122, z - 20), (122, z + 30), (150, z + 30), (150, z + 14), (165, z), (165, z - 12)], "white", n=48)
    for i in range(12): a = 2 * pi * i / 12; cyl(132 * cos(a), 132 * sin(a), z + 20, z + 170, 7, "white", n=10)
    lathe([(160, z + 165), (160, z + 185), (125, z + 190), (100, z + 225), (50, z + 262), (8, z + 275), (8, z + 340), (0, z + 350)], "brass", n=48); lathe([(560, 575), (640, 575), (650, 600), (620, 625), (560, 625)], "white", n=96)
def hall():
    R0 = 570; n = 16; pts = [(R0 * cos(2 * pi * (i + .5) / n), R0 * sin(2 * pi * (i + .5) / n)) for i in range(n)]; doors = {11: 1, 12: 1, 10: 1, 4: 1, 7: 1, 15: 1}        # 11..13 to the terrace
    for i in range(n):
        p, q = pts[i - 1], pts[i]; L = math.dist(p, q); ang = 360 * i / n
        h = [(28, L - 28, 2, 250, True)] if i in (0, 15, 8, 4, 11, 12, 13) else []
        if i in (1, 2, 6, 7, 9, 10, 14, 3, 5): h.append((60, L - 60, 300, 500, True, 2))
        else: h.append((60, L - 60, 300, 500, True, 2))
        wall(q, p, 0, 600, "plaster", h, 24, "brass")
    V = [(R0, 0)]; flat([(r * cos(2 * pi * i / 96), r * sin(2 * pi * i / 96)) for r in (R0,) for i in range(96)], -14, 0, "marble", [[(160 * cos(2 * pi * i / 48), 160 * sin(2 * pi * i / 48)) for i in range(48)]])
    star = lambda a, b, n, off: [((a if i % 2 == 0 else b) * cos(pi * i / n + off), (a if i % 2 == 0 else b) * sin(pi * i / n + off)) for i in range(2 * n)]
    for k in range(16): a = 2 * pi * (k + .5) / 16; flat([(185 * cos(a - .1), 185 * sin(a - .1)), ((440 if k % 2 else 340) * cos(a), (440 if k % 2 else 340) * sin(a)), (185 * cos(a + .1), 185 * sin(a + .1))], -.2, .5 if k % 2 else .7, "black" if k % 2 else "seapaint")
    for r0, r1, m, z in ((452, 486, "black", .5), (160, 176, "brass", 2), (492, 497, "brass", .6)): flat([(r1 * cos(2 * pi * i / 96), r1 * sin(2 * pi * i / 96)) for i in range(96)], -.2, z, m, [[(r0 * cos(2 * pi * i / 96), r0 * sin(2 * pi * i / 96)) for i in range(96)]])
    lathe([(0, -4), (160, -4)], "glass", n=48); [pipe([(160 * cos(a), 160 * sin(a), -3), (-160 * cos(a), -160 * sin(a), -3)], 2.2, "brass") for a in (0, pi / 4, pi / 2, pi * 3 / 4)]; pipe([(80 * cos(2 * pi * i / 40), 80 * sin(2 * pi * i / 40), -3) for i in range(40)], 2, "brass", True); rail([(172 * cos(2 * pi * i / 32), 172 * sin(2 * pi * i / 32)) for i in range(33)], 0, "brass", 38, 17)
    for i in range(16):        # the sixteen plaster palms, their leaves carry the dome
        a = 2 * pi * (i + .5) / 16; X = lambda r, z, s=0: (r * cos(a) - s * sin(a), r * sin(a) + s * cos(a), z); lathe([(0, 0), (30, 0), (30, 10), (22, 16), (20, 40), (15, 60)] + [(15 + (2.5 if j % 2 else 0) - 4 * j / 40, 60 + 11.5 * j) for j in range(41)] + [(17, 530), (11, 545)], "plaster", X(524, 0), 20)
        for j, (sp, L, up) in enumerate(((-1, 210, 150), (-.66, 270, 235), (-.34, 320, 300), (0, 345, 340), (.34, 320, 300), (.66, 270, 235), (1, 210, 150))):
            pts = [X(524 - (L * t) * (1 - abs(sp) * .55) * .95, 535 + up * 1.35 * math.sin(t * pi * .55) - 26 * t * t, sp * 128 * math.sin(t * pi * .62)) for t in [k / 11 for k in range(12)]]; pipe(pts, 4.6, "plaster", r1=2.4); V, F = [], []
            for k in range(1, 12):
                c, d = Vector(pts[k]), Vector(pts[k]) - Vector(pts[k - 1]); d.normalize(); side = d.cross(Vector((cos(a), sin(a), -.9))).normalized(); w = 34 * math.sin(pi * min(1, k / 11 * .9 + .12)) + 5
                for s in (-1, 1): n_ = len(V); V += [tuple(c - d * 13), tuple(c + d * 9), tuple(c + side * s * w + d * 20)]; F.append((n_, n_ + 1, n_ + 2))
            mesh(V, F, "plaster")
        lathe([(0, 0), (9, 3), (12, 12), (8, 20), (0, 23)], "brass", X(516, 522), 14)
    for i in range(26):        # the curved stairs to the guest floor
        a = 138 - 3.1 * i; z = 11 * i; r0, r1 = 345, 478; b = [(r * cos(rad(q)), r * sin(rad(q))) for r, q in ((r0, a), (r1, a), (r1, a - 3.3), (r0, a - 3.3))]; flat(b, z - 8, z + 11, "marble"); flat([(r * cos(rad(q)), r * sin(rad(q))) for r, q in ((368, a), (455, a), (455, a - 3.2), (368, a - 3.2))], z + 11, z + 12.5, "wine")
    for r in (345, 478): q = [(r * cos(rad(138 - 3.1 * i)), r * sin(rad(138 - 3.1 * i)), 11 * i + 50) for i in range(27)]; pipe(q, 2.6, "brass"); [pipe([(x, y, z - 42), (x, y, z)], .9, "brass") for x, y, z in q]; pipe([(x, y, z - 52) for x, y, z in q], 9, "plaster")
    flat([(r * cos(rad(q)), r * sin(rad(q))) for r, L in ((345, range(58, 17, -4)), (560, range(18, 59, 4))) for q in L], 276, 288, "marble"); rail([(349 * cos(rad(q)), 349 * sin(rad(q))) for q in range(58, 17, -4)], 288, "brass", 40, 12)
    for a in (22, 38, 54): cyl(360 * cos(rad(a)), 360 * sin(rad(a)), 0, 276, 9, "plaster")
    for i in range(9): a = 176 + 5.2 * i; w = 20; x, y = 385 * cos(rad(a)), 385 * sin(rad(a)); box(x - 16, y - 18.5, 0, x + 16, y + 18.5, 42, "wood", a); box(x - 20, y - 19, 42, x + 20, y + 19, 46, "black", a)
    for i, a in enumerate((180, 190, 200, 210)): x, y = 548 * cos(rad(a)), 548 * sin(rad(a)); [box(x - 5, y - 42, 66 + 17 * k, x + 7, y + 42, 68 + 17 * k, "wood", a) for k in range(6)]
    for x, y, yaw in ((-130, -360, 60), (250, -330, -40)): prop("Sofa_01", x, y, .7, yaw, 1.1); prop("coffee_table_round_01", x + 60 * cos(rad(yaw - 90)), y + 60 * sin(rad(yaw - 90)), .7, 20, .9); prop("ArmChair_01", x + 120 * cos(rad(yaw - 70)), y + 120 * sin(rad(yaw - 70)), .7, yaw + 200, 1.05)
    for a in (312, 332, 95, 222): x, y = 470 * cos(rad(a)), 470 * sin(rad(a)); lathe([(0, 0), (16, 0), (22, 26), (24, 30), (20, 30), (0, 27)], "brass", (x, y, 0), 20); prop("pachira_aquatica_01", x, y, 24, a * 3, 1.5)
    for (x, y, yaw) in ((-250, -60, 0), (-262, 30, 20), (-300, -120, 0), (230, -180, 60), (70, -430, 90), (-20, -455, 90), (300, 40, 100)): T_(x, y, .5, yaw)
    for p in ((420, 210, 288), (-440, 110, 0), (40, 260, .5)): CT_(*p)
def baths():
    x0, y0, x1, y1 = -2900, -560, -900, 560; bx0, by0, bx1, by1 = BASIN; flat(R(x0, y0, x1, y1), -14, 0, "deck", [R(bx0, by0, bx1, by1)]); flat(R(bx0, by0, bx1, by1), -DEPTH - 12, -DEPTH, "sealight")
    for p, q in (((bx0, by0), (bx1, by0)), ((bx1, by1), (bx0, by1)), ((bx0, by1), (bx0, by0)), ((bx1, by0), (bx1, by1))): wall(p, q, -DEPTH, 0, "sea", t=4)
    flat(R(bx0 - 22, by0 - 22, bx1 + 22, by1 + 22), 0, 4, "white", [R(bx0, by0, bx1, by1)]); [box(bx1 - 22 * (i + 1), by0 + 150, -DEPTH, bx1, by1 - 150, -12 * (i + 1) + 0, "sealight") for i in range(7)]
    for i in range(1, 5): y = by0 + (by1 - by0) * i / 5; box(bx0 + 40, y - 5, -DEPTH, bx1 - 190, y + 5, -DEPTH + .5, "seapaint")
    for (d, n) in ((bx0 + 260, "1,20"), (bx1 - 330, "0,90")): text(n, d, by0 + 2.6, -40, 26, "coral", 0 + 180, depth=.5)
    hs = [(120 + 272 * i, 120 + 272 * i + 180, 40, 440, True, 4) for i in range(7)]; wall((x0, y0), (x1, y0), 0, 560, "ivory", hs, 24, "iron"); wall((x0, y1), (x1, y1), 0, 560, "ivory", t=24)
    wall((x0, y0), (x0, y1), 0, 1000, "ivory", [(330, 790, 620, 860, True, 6)], 24, "iron"); wall((x1, y0), (x1, y1), 0, 1000, "ivory", [(330, 620, 2, 168, False), (700, 1010, 200, 330, False, 4), (330, 790, 620, 860, True, 6)], 24, "iron")
    for a, b in (((x0, y0 + 13), (x1, y0 + 13)), ((x0 + 13, y0), (x0 + 13, y1))): band(a, b, 0, 130, "sea", hs if a[1] == b[1] else [], 3); band(a, b, 130, 138, "coral", hs if a[1] == b[1] else [], 5)
    band((x1 - 13, y0), (x1 - 13, y1), 0, 130, "sea", [(330, 620, 0, 168)], 3)
    # cabins: wooden louver doors, every one a little different
    def cabin(x, w, z, no, op):
        y, yb = CABIN_Y; [box(s - 5, y, z, s + 5, yb - 12, z + 164, "white") for s in (x, x + w)]; box(x, y - 2, z + 128, x + w, y + 8, z + 164, "white"); d0, d1 = x + w * .5 - 34, x + w * .5 + 34; box(x, y - 2, z, d0, y + 6, z + 128, "sea"); box(d1, y - 2, z, x + w, y + 6, z + 128, "sea")
        def leaf(a, b, yy, yaw=0): box(a, yy - 2, z + 2, a + 5, yy + 2, z + 126, "wood"); box(b - 5, yy - 2, z + 2, b, yy + 2, z + 126, "wood"); [box(a + 4, yy - 1, z + 4 + 7.6 * k, b - 4, yy + 2.5, z + 9.5 + 7.6 * k, "wood") for k in range(16)]
        leaf(d0, d1, y) if not op else leaf(d0 - 62, d0 + 4, y - 7)
        box(x + w * .5 - 15, y - 5, z + 136, x + w * .5 + 15, y - 2, z + 157, "brass"); text(str(no), x + w * .5, y - 5.6, z + 146.5, 17, "dark", 0, depth=.4); box(x + 14, yb - 50, z + 16, x + w - 14, yb - 14, z + 22, "wood"); box(x, y, z + 1, x + w, yb - 12, z + 2, "sealight")
    for i, (x, w) in enumerate(CABINS): cabin(x, w, 0, i + 1, i in (1, 3, 4))
    for i, (x, w) in enumerate(UPPER): cabin(x, w, GALLERY_Z, 21 + i, i == 2)
    gx = -1660; flat([(x0, 250), (gx, 250), (gx, 560), (x0, 560)], 164, 176, "white"); rail([(x0 + 14, 254), (gx - 4, 254), (gx - 4, 300)], 176, "iron", 40, 12); [cyl(x, 262, 0, 164, 7, "white", 6) for x in (-2770, -2500, -2250, -2000, -1690)]
    for i in range(16): box(gx + 16 * i, 262, 165 - 11 * i, gx + 16 * i + 18, 334, 176 - 11 * i, "white")
    for y in (262, 334): pipe([(gx, y, 176 + 38), (gx + 256, y, 38)], 2, "iron"); [pipe([(gx + 32 * i, y, 176 - 22 * i), (gx + 32 * i, y, 214 - 22 * i)], .9, "iron") for i in range(9)]
    box(gx, 346, 0, gx + 260, 352, 0, "white")
    for i in range(15):        # glass roof
        x = x0 + (x1 - x0) * i / 14; pipe([(x, 560 * cos(rad(a)), 560 + 400 * sin(rad(a))) for a in range(0, 181, 9)], 7, "iron"); pipe([(x, -560, 560), (x, 560, 560)], 3, "iron") if i % 2 == 0 else None
    for a in range(0, 181, 18): pipe([(x0, 560 * cos(rad(a)), 560 + 400 * sin(rad(a))), (x1, 560 * cos(rad(a)), 560 + 400 * sin(rad(a)))], 3.2, "iron")
    V = [(x, 560 * cos(rad(a)), 560 + 400 * sin(rad(a))) for x in (x0, x1) for a in range(0, 181, 9)]; mesh(V, [(i, i + 1, i + 22, i + 21) for i in range(20)], "glass", True)
    # lifeguard chair with the bell that opens the cabins, diving board, the drain
    X, Y = -1150, 210; [pipe([(X + s * 34, Y + t * 30, 0), (X + s * 18, Y + t * 18, 92)], 3, "white") for s in (-1, 1) for t in (-1, 1)]; box(X - 24, Y - 22, 90, X + 24, Y + 22, 95, "wood"); box(X + 19, Y - 22, 95, X + 24, Y + 22, 140, "wood"); CT_(X, Y, 95); [pipe([(X + 40 - 6 * 0, Y - 20, 15 * k + 8), (X + 40, Y + 20, 15 * k + 8)], 1.6, "white") for k in range(6)]; pipe([(X - 34, Y - 40, 90), (X - 34, Y - 40, 165), (X - 50, Y - 40, 165)], 1.8, "brass"); lathe([(12, 0), (10, 4), (7, 12), (4, 17), (0, 18)], "brass", (X - 50, Y - 40, 145), 18)
    box(bx0 - 130, -140, 60, bx0 + 90, -90, 64, "planks"); [pipe([(bx0 - 100, y, 0), (bx0 - 100, y, 100)], 2.4, "brass") for y in (-142, -88)]; [pipe([(bx0 - 30, y, 0), (bx0 - 30, y, 100)], 2.4, "brass") for y in (-142, -88)]; [box(bx0 - 130 - 12 * i, -138, 48 - 12 * i, bx0 - 118 - 12 * i, -92, 52 - 12 * i, "white") for i in range(5)]
    lathe([(0, 1), (34, 1), (34, 3), (40, 3), (40, 0)], "brass", (bx0 + 300, -300, -DEPTH), 28); [box(bx0 + 300 - 32, -300 + 9 * k - 2, -DEPTH + 1, bx0 + 300 + 32, -300 + 9 * k + 2, -DEPTH + 4, "dark") for k in (-2, -1, 0, 1, 2)]
    text("SILÊNCIO  ·  BANHO ÀS 7 HORAS", -1290, 545, 440, 44, "seapaint"); text("TERMAS", x0 + 14, 0, 470, 110, "seapaint", 90)
    for i in range(9): T_(-2150 + 76 * i + rnd.uniform(-8, 8), -60 + rnd.uniform(-10, 10), -DEPTH, -90)
    for i in range(4): T_(-2080 + 84 * i, 40 + rnd.uniform(-10, 10), -DEPTH, -90)
    for p in ((-2480, 120, 0), (-1560, -470, 0), (-2050, 290, 176), (-1000, 300, 176)): CT_(*p)
    for x in (-2640, -2100, -1560, -1020): prop("painted_wooden_bench", x, -500, 0, 0, 1.2)
    for x, y in ((-2100, 300), (-950, -500), (-950, 180 - 420)): lathe([(0, 0), (16, 0), (22, 26), (24, 30), (20, 30), (0, 27)], "coral", (x, y, 0), 20); prop("pachira_aquatica_01", x, y, 24, x, 1.7)
    for i, (x, y) in enumerate(((-2600, 250), (-2440, 250), (-2290, 250))): pass
    flat(R(-900, -260, -540, 90), -14, 0, "deck"); flat(R(-900, -260, -540, 480), 168, 180, "white"); wall((-900, -260), (-540, -260), 0, 400, "ivory", [(120, 240, 190, 330, True, 2)], 20, "iron"); wall((-900, 480), (-540, 480), 0, 400, "ivory", [(100, 260, 200, 340, False, 3)], 20, "iron"); flat(R(-910, -270, -530, 490), 400, 414, "roof")
def rooms_block():
    global T; keep = T; T = Matrix.Rotation(rad(TURN), 4, "Z"); u0, v0, u1, v1 = 540, -260, 1320, 700
    flat(R(u0, v0, u1, v1), -14, 0, "deck"); flat(R(u0, v0, u1, v1), 274, 288, "white"); flat(R(u0 - 20, v0 - 26, u1, v1 + 26), 520, 534, "white"); L = u1 - u0; n = 5; w = L / n
    wall((u0, v0), (u1, v0), 0, 274, "ivory", [(w * i + 18, w * i + w - 18, 2, 236, True, 4) for i in range(n)], 20, "seapaint"); wall((u0, v0), (u1, v0), 274, 560, "ivory", [(w * i + 46, w * i + w - 46, 290, 460, False, 2) for i in range(n)], 20, "white")
    for i in range(n):        # balconies with striped awnings
        a, b = u0 + w * i + 24, u0 + w * (i + 1) - 24; flat(R(a, v0 - 62, b, v0), 276, 288, "white"); rail([(a + 3, v0), (a + 3, v0 - 58), (b - 3, v0 - 58), (b - 3, v0)], 288, "iron", 40, 9); k = 9; c, d = a + 14, b - 14
        for j in range(k): s0, s1 = c + (d - c) * j / k, c + (d - c) * (j + 1) / k; mesh([(s0, v0 - 10, 478), (s1, v0 - 10, 478), (s1, v0 - 74, 440), (s0, v0 - 74, 440), (s1, v0 - 74, 428), (s0, v0 - 74, 428)], [(0, 1, 2, 3), (3, 2, 4, 5)], "coral" if j % 2 == 0 else "white")
    wall((u0, v1), (u1, v1), 0, 560, "ivory", [(w * i + 46, w * i + w - 46, 300, 460, False, 2) for i in range(n)], 20, "white"); wall((u0, v0), (u0, v1), 0, 560, "ivory", [(170, 350, 2, 250, True)], 20, "brass"); flat(R(u0 - 6, v0 - 12, u1, v1 + 12), 534, 560, "white")
    H = 690; mesh([(u0 - 10, v0 - 34, 560), (u1, v0 - 34, 560), (u1, v1 + 34, 560), (u0 - 10, v1 + 34, 560), (u0 + 200, 220, H), (u1, 220, H)], [(0, 1, 5, 4), (2, 3, 4, 5), (3, 0, 4)], "roof")
    T = keep
def salon():
    global T; keep = T; T = Matrix.Rotation(rad(TURN), 4, "Z"); u0, v0, u1, v1 = 1320, -800, 3080, 700; L = u1 - u0; n = 7; w = L / n
    flat(R(u0, v0, u1, v1), -14, 0, "parquet"); H = [(w * i + 50, w * i + w - 50, 4, 420, True, 4) for i in range(n)]; wall((u0, v0), (u1, v0), 0, 620, "ivory", H, 24, "seapaint"); wall((u0, v1), (u1, v1), 0, 620, "ivory", H, 24, "seapaint"); wall((u0, v0), (u0, v1), 0, 620, "ivory", [(680, 940, 2, 260, True)], 24, "brass")
    wall((u1, v0), (u1, v1), 0, 620, "ivory", [(300, 1200, 48, 440, False)], 24, "brass"); [box(u0 + w * i - 20, v0 - 30, 0, u0 + w * i + 20, v0 - 8, 590, "white") for i in range(n + 1)]; flat(R(u0 - 30, v0 - 34, u1 + 24, v1 + 34), 590, 620, "white")
    if "salon" not in WANT: a = 300; mesh([(u0 - 34, v0 - 44, 620), (u1 + 34, v0 - 44, 620), (u1 + 34, v1 + 44, 620), (u0 - 34, v1 + 44, 620), (u0 + 560, -50, 960), (u1 - 560, -50, 960)], [(0, 1, 5, 4), (1, 2, 5), (2, 3, 4, 5), (3, 0, 4)], "roof")
    flat(R(3080, -560, 3480, 460), 30, 48, "planks"); wall((3080, -560), (3480, -560), 0, 760, "ivory", [(80, 320, 120, 420, True, 4)], 24, "seapaint"); wall((3480, -560), (3480, 460), 0, 760, "ivory", [(120 + 290 * i, 290 + 290 * i, 120, 420, True, 3) for i in range(3)], 24, "seapaint"); wall((3080, 460), (3480, 460), 0, 760, "ivory", t=24); wall((3080, -560), (3080, 460), 620, 760, "ivory", t=24)
    # the lookout tower at the end of the wing
    x, y, r = 3280, -50, 190; 
    for z0, z1, h in ((760, 1120, [(100, 280, 830, 1040, True, 2)]), (1120, 1380, [(30, 180, 1140, 1330, True), (200, 350, 1140, 1330, True)])): q = [(x - r, y - r), (x + r, y - r), (x + r, y + r), (x - r, y + r)]; [wall(q[i], q[(i + 1) % 4], z0, z1, "ivory", h, 20, "white") for i in range(4)]; flat(R(x - r - 24, y - r - 24, x + r + 24, y + r + 24), z1 - 8, z1 + 14, "white")
    flat(R(3060, -580, 3500, 480), 756, 776, "white"); mesh([(x - r - 46, y - r - 46, 1394), (x + r + 46, y - r - 46, 1394), (x + r + 46, y + r + 46, 1394), (x - r - 46, y + r + 46, 1394), (x, y, 1580)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], "roof"); pipe([(x, y, 1570), (x, y, 1700)], 3, "brass"); [pipe([(x, y, 1120), (x, y, 1121)], 1, "white")]
    T = keep
def blob(seed, n=3):
    def f():
        import bmesh
        r = random.Random(seed); bm = bmesh.new()
        for i in range(n):
            g = bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1); c = Vector((r.uniform(-60, 60), r.uniform(-60, 60), 150 + r.uniform(-25, 50))) if i else Vector((0, 0, 165)); s = r.uniform(70, 105)
            for v in g["verts"]: d = v.co.copy(); k = 1 + .3 * noise.noise(d * 2.3 + Vector((seed, i, 0))) + .3 * noise.noise(d * 5 + Vector((seed, i, 3))); v.co = (c + Vector((d.x, d.y, d.z * .8)) * s * k) * S
        m = bpy.data.meshes.new("tree"); bm.to_mesh(m); put(m, "tree", "leaf", smooth=True); pipe([(0, 0, -40), (0, 0, 90)], 9, "trunk")
    return f
smooth = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (x - a) / (b - a))))
shoreY = lambda x: -3250 + 1680 * smooth(-900, -250, x) - 200 * smooth(2000, 3200, x) + 60 * noise.noise(Vector((x / 500, 0, 0)))
MORROS = [(-5200, -11500, 2100, 4200), (-900, -15500, 2600, 3300), (4300, -12500, 1900, 3900), (8600, -9000, 2600, 3300), (-9800, -7000, 2500, 3600), (1700, -19000, 3000, 5600), (-5600, 11200, 3700, 5900), (2300, 12800, 3500, 7600), (8600, 8200, 3200, 5000), (-10500, 2500, 3000, 3900), (11500, -1500, 3200, 3600)]
def height(x, y):
    n = noise.noise(Vector((x / 900, y / 900, 1))) * 70 + noise.noise(Vector((x / 300, y / 300, 5))) * 16; z = -224 * smooth(-1060, -1240, y) - 16; z -= (16 + 64) * smooth(-500, -620, y) * (1 - smooth(-1060, -1240, y)); d = shoreY(x) - y
    flatness = smooth(-5000, -5700, x) + smooth(4300, 5000, x) + smooth(6800, 7600, y); z += min(1, flatness) * (n + 60); z -= 330 * smooth(-60, 330, d); z += smooth(7000, 13500, y) * 2300 + smooth(4600, 10000, x) * smooth(-7000, -2500, y) * 1700 + smooth(-5600, -11000, x) * smooth(-8000, -3500, y) * 1700; z += smooth(8200, 13500, -y) * 1500
    z += n * 2.2 if z > 150 else 0; return z - (max(z, 0) + 420) * smooth(470, 200, seg(x, y, RIVER))
def outside():
    N = 260; X0, X1, Y0, Y1 = -14000, 15000, -21000, 12000; cu = lambda t, a, b, c: c + (a - c) * abs(2 * t) ** 1.9 if t < 0 else c + (b - c) * (2 * t) ** 1.9; xs = [cu(i / N - .5, X0, X1, 0) for i in range(N + 1)]; ys = [cu(i / N - .5, Y0, Y1, -900) for i in range(N + 1)]; V = [(x, y, height(x, y)) for y in ys for x in xs]; F, I = [], []
    def built(x, y): 
        a = rad(-TURN); u, v = x * cos(a) - y * sin(a), x * sin(a) + y * cos(a); return math.hypot(x, y) < 640 or (-2960 < x < -520 and -620 < y < 620) or (480 < u < 3540 and -840 < v < 760) or (-1060 < x < 1560 and -1120 < y < -480)
    for j in range(N):
        for i in range(N):
            x, y = (xs[i] + xs[i + 1]) / 2, (ys[j] + ys[j + 1]) / 2
            if built(x, y): continue
            F.append((j * (N + 1) + i, j * (N + 1) + i + 1, (j + 1) * (N + 1) + i + 1, (j + 1) * (N + 1) + i)); I.append(0 if (-5600 < x < 4600 and -3600 < y < 7000) else 1)
    mesh(V, F, ["grass", "earth"], True, idx=I); mesh([(-30000, -30000, -288), (30000, -30000, -288), (30000, 2750, -288), (-30000, 2750, -288)], [(0, 1, 2, 3)], "water")
    for k, (x, y, r, h) in enumerate(MORROS):        # granite domes, like the sugarloaf
        nn, tt = 120, 44; V = []
        for j in range(tt + 1):
            a = pi / 2 * j / tt
            for i in range(nn): b = 2 * pi * i / nn; w = Vector((cos(b), sin(b), 0)); g = 1 + .2 * noise.noise(w * 1.2 + Vector((k * 3, 0, a))) + .05 * noise.noise(w * 9 + Vector((k, 0, a * .6))) + .03 * noise.noise(w * 24 + Vector((k, 5, a))); q = r * cos(a) ** .62 * g; V.append((x + q * cos(b), y + .8 * q * sin(b), -300 + h * sin(a) ** 1.25 * (1 + .1 * noise.noise(w * cos(a) * 1.5 + Vector((k, 9, 0))))))
        mesh(V, [(t_ * nn + i, t_ * nn + (i + 1) % nn, (t_ + 1) * nn + (i + 1) % nn, (t_ + 1) * nn + i) for t_ in range(tt) for i in range(nn)], "granite", True)
    trees = [copies(blob(s, 3 + s % 3)) for s in range(6)]; r = random.Random(3); n = 0; palms = [copies(palmtree(h)) for h in (420, 480, 540)]
    while n < 9000:
        k = r.random() < .45; x, y = (r.uniform(-7500, 8000), r.uniform(-4200, 6000)) if k else (r.uniform(-13500, 14500), r.uniform(-20000, 11500)); z = height(x, y)
        if z < -235 or (built(x, y)) or (-5000 < x < 4400 and -3400 < y < 6750 and not (y > 750 and clear(x, y) and r.random() < .5)) or (-3250 < x < 2100 and -3000 < y < -1200) or seg(x, y, RIVER) < 430: continue
        trees[n % 6](x, y, z - 25, r.uniform(0, 360), r.uniform(.8, 1.7) * (1 if k else 1.7)); n += 1
    for k, (x, y, rr, h) in enumerate(MORROS):
        for i in range(420): a = r.uniform(0, 2 * pi); c = r.uniform(0, .62) ** 1.3; q = cos(c) ** .62; trees[i % 6](x + rr * q * cos(a), y + .8 * rr * q * sin(a), -340 + h * sin(c) ** 1.25, 0, r.uniform(1.6, 2.8))
    for i, (x, y) in enumerate([(-5050, -900), (-4700, -1300), (-5000, 900), (4000, -900), (3900, -2000), (3500, -600), (-4300, -1500), (-4300, -2400), (-950, 1500), (1020, 2050)]): [trees[(i + j) % 6](x + r.uniform(-160, 160), y + r.uniform(-160, 160), height(x, y) - 10, i * 50 + j * 99, r.uniform(1, 1.7)) for j in range(3)]
    for q in (R(-2900, -560, -900, -540), R(-2900, 540, -900, 560), R(-2900, -560, -2880, 560), W(540, -260, 1320, 700), W(1320, -800, 3080, 700), W(3080, -560, 3480, 460), R(-900, -260, -540, 480)): flat(q, -460, -15, "terrace")
    keep = T; globals()["T"] = Matrix.Rotation(rad(TURN), 4, "Z")
    for i in range(4): a0 = 1790 + 230 * i; o = flat(arch(a0, a0 + 170, -330, -60), -1, 1, "dark"); q = (T @ Matrix(((1, 0, 0, 0), (0, 0, -1, -802), (0, 1, 0, 0), (0, 0, 0, 1)))).copy(); q.translation *= S; o.matrix_world = q; pipe([(x, -803, z) for x, z in arch(a0, a0 + 170, -330, -60)[1:] + [(a0, -330)]], 7, "white"); box(a0 + 60, -1000, -292, a0 + 110, -860, -276, "planks")
    globals()["T"] = keep
    # terrace
    flat([(-1000, -560), (-1000, -900), (-880, -1060), (560, -1060), (800, -1250), E(1320, -700), E(1320, -250), (400, -470), (-400, -480)], -64 - 200, -64, "terrace"); P_ = copies(balustrade)
    def run(a, b, z): L = math.dist(a, b); n = round(L / 64); yaw = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])); [P_(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n, z, yaw) for i in range(n)]
    for a, b in (((-1000, -600), (-1000, -900)), ((-1000, -900), (-880, -1060)), ((-880, -1060), (-500, -1060)), ((-60, -1060), (560, -1060)), ((560, -1060), (790, -1240))): run(a, b, -64)
    [box(-500, -1060 - 24 * (i + 1), -240, -60, -1060 - 24 * i, -64 - 13 * (i + 1) + 0, "white") for i in range(12)]; [box(-420, -560 + 0 * i - 12 * i, -64, 420, -548, 0 - 10.6 * i, "white") for i in range(7)]
    for x in (-700, 120, 500): palms[int(x) % 3](x, -1000, -64, x)
    for i, (x, y) in enumerate(((-480, -1620), (150, -1660), (660, -1600), (-3900, -1300), (-3900, -2000), (-3050, 1500), (-700, 850), (900, 850), (900, 1300), (-700, 1300), (-700, 1800), (900, 1800))): palms[i % 3](x, y, height(x, y) - 6, i * 40)
    for x, y in ((-760, -700), (-600, -880), (480, -720), (640, -930), (830, -960)): prop("outdoor_table_chair_set_01", x, y, -64, x, 1.1); c = 8; lathe([(0, 128), (30, 118), (78, 98)], "coral" if int(x) % 2 == 0 else "white", (x, y, -64), 8, smooth=False); pipe([(x, y, -64), (x, y, 66)], 1.6, "white")
    for i in range(8):
        for j in range(8): box(-20 + 34 * i, -900 + 34 * j - 100, -64, 14 + 34 * i, -866 + 34 * j - 100, -63.2, "black" if (i + j) % 2 else "white")
    for i in range(8): [lathe([(0, 0), (11, 0), (11, 5), (6, 10), (4, 24), (8, 27), (4, 29), (7, 36), (0, 43)], m, (-3 + 34 * i, y, -63), 16) for y, m in ((-849, "dark"), (-713, "cream"))]
    # lawn: football
    lx0, ly0, lx1, ly1 = -3600, -2960, -800, -1380; mx, my = (lx0 + lx1) / 2, (ly0 + ly1) / 2; st = (lx1 - lx0) / 8; flat(R(lx0 - 60, ly0 - 60, lx1 + 60, ly1 + 60), -250, -222, "lawn"); [flat(R(lx0 + st * i, ly0, lx0 + st * (i + .5), ly1), -222, -221.6, "grass") for i in range(8)]
    for a in (((lx0, ly0), (lx1, ly0)), ((lx1, ly0), (lx1, ly1)), ((lx1, ly1), (lx0, ly1)), ((lx0, ly1), (lx0, ly0)), ((mx, ly0), (mx, ly1))): pipe([(*p, -221) for p in a], 3, "line")
    pipe([(mx + 220 * cos(2 * pi * i / 40), my + 220 * sin(2 * pi * i / 40), -221) for i in range(40)], 3, "line", True)
    for x, s in ((lx0, -1), (lx1, 1)): pipe([(x, my - 130, -222), (x, my - 130, -110), (x, my + 130, -110), (x, my + 130, -222)], 4, "line"); [pipe([(x, y, -110), (x + s * 70, y, -222)], 1, "line") for y in range(int(my) - 130, int(my) + 131, 20)]
    # jetty, wipeout, swan boats, flags
    box(840, -2300, -262, 960, -1500, -250, "planks"); [cyl(x, y, -420, -236, 7, "planks") for x in (846, 954) for y in range(-2290, -1500, 130)]; box(700, -2420, -262, 1100, -2300, -250, "planks"); rr = random.Random(5)
    for i in range(7): cyl(1240 + 95 * i, -2360 + 34 * ((i * 7) % 3), -420, -236 + 6 * (i % 3), 30, "white"); cyl(1240 + 95 * i, -2360 + 34 * ((i * 7) % 3), -236 + 6 * (i % 3), -230 + 6 * (i % 3), 32, "coral")
    box(1960, -2460, -420, 2180, -2260, -226, "white"); box(1960, -2460, -226, 2180, -2260, -220, "coral"); cyl(2070, -2640, -420, -190, 24, "white"); [pipe([(2070, -2640, -200), (2070 + 210 * cos(a), -2640 + 210 * sin(a), -200)], 13, "coral") for a in (.4, .4 + 2.09, .4 + 4.19)]
    for i in range(3): lathe([(0, -58)] + [(58 * sin(rad(a)), -58 * cos(rad(a))) for a in range(15, 181, 15)], "coral", (1830 - 190 * i, -2880, -185), 28); cyl(1830 - 190 * i, -2880, -420, -240, 16, "white")
    box(1120, -2960, -420, 1330, -2780, -222, "white"); box(1120, -2960, -222, 1330, -2780, -216, "coral")
    for i, (x, y) in enumerate(((1180, -2240), (1560, -2230), (1980, -2200), (2290, -2450), (2260, -2850), (1000, -2700))): pipe([(x, y, -300), (x, y, 110)], 2.6, "white"); mesh([(x, y, 105), (x + 62, y + 8, 92), (x + 50, y + 4, -40), (x, y, -60)], [(0, 1, 2, 3)], "coral" if i % 2 == 0 else "seapaint")
    def swan(): lathe([(0, -6), (24, -4), (38, 6), (42, 16), (36, 17), (34, 8), (0, 2)], "white", n=20).scale = (1.5, 1, 1); pipe([(52, 0, 10), (66, 0, 34), (52, 0, 56), (58, 0, 76), (76, 0, 76)], 6, "white", kind="NURBS", r1=4); lathe([(0, 0), (4, 1), (0, 14)], "coral", (76, 0, 70), 8)
    sw = copies(swan); [sw(x, y, -288, a, 1.25) for x, y, a in ((620, -2050, 200), (560, -2260, 160), (700, -2540, 250), (-100, -2500, 30), (-500, -3600, 100))]
    # lookout rock and cable car
    north(); pipe([(900, -1540 - 74 * i, -215 + 130 * sin(pi * i / 10)) for i in range(11)], 5, 'coral'); [T_(900, -1700 - 80 * i, -250) for i in range(7)]
    a, b = (-930, -830, 250), (-180, -4420, 560); [pipe([tuple(a[k] + (b[k] - a[k]) * t + (d if k == 0 else 0) - (150 * 4 * t * (1 - t) if k == 2 else 0) for k in range(3)) for t in [i / 24 for i in range(25)]], 2.2, "rope") for d in (-30, 30)]; box(-1030, -900, -64, -850, -740, -50, "white"); [cyl(x, y, -64, 250, 8, "white") for x in (-1020, -860) for y in (-890, -750)]; mesh([(-1050, -920, 245), (-830, -920, 245), (-830, -720, 245), (-1050, -720, 245), (-940, -820, 330)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], "roof")
    for t, d in ((.3, -30), (.66, 30)): x, y, z = [a[k] + (b[k] - a[k]) * t + (d if k == 0 else 0) - (150 * 4 * t * (1 - t) if k == 2 else 0) for k in range(3)]; pipe([(x, y, z), (x, y, z - 60)], 3, "rope"); box(x - 46, y - 66, z - 160, x + 46, y + 66, z - 60, "coral", 0); box(x - 47, y - 56, z - 118, x + 47, y + 56, z - 78, "glass"); box(x - 50, y - 70, z - 66, x + 50, y + 70, z - 56, "white"); box(x - 48, y - 68, z - 122, x + 48, y + 68, z - 117, "white")
    # arrival court
    flat([(-700, 700), (900, 700), (1000, 2100), (-800, 2100)], -40, -4, "court"); lathe([(0, 10), (150, 10), (150, 26), (170, 26), (170, 0)], "white", (100, 1400, -4), 40); prop("covered_car", -350, 1250, -4, 70, 1.05); prop("covered_car", -420, 1560, -4, 110, 1.05); prop("covered_car", 560, 1700, -4, 10, 1.05)
    for p in ((-500, -780, -64), (300, -1480, -224), (-800, -960, -64), (40, -700, -64)): CT_(*p)
    for i in range(10): T_(rr.uniform(-2400, -1200), rr.uniform(-2400, -1600), -222, 0)
    for i in range(6): T_(rr.uniform(60, 700), rr.uniform(-1500, -1380), height(300, -1400), 0)
    for p in ((880, -1800, -250), (920, -2000, -250), (1000, -2380, -250), (1240, -2360, -230), (1430, -2292, -224)): T_(*p)
def cave_shell(r, z0, h, m, seed, hole=None, sq=1.0, amp=.16, door=()):
    nn, tt = 260, 100; V, F = [], []
    for t in range(tt + 1):
        a = t / tt * pi / 2
        for i in range(nn):
            b = 2 * pi * i / nn; d = Vector((cos(b) * cos(a), sin(b) * cos(a), sin(a))); k = 1 + amp * noise.noise(d * 2.2 + Vector((seed, 0, 0))) + amp * .55 * noise.noise(d * 6 + Vector((seed, 4, 0))) + amp * .22 * noise.noise(d * 16 + Vector((seed, 9, 0))); q = cos(a) ** .55; V.append((r * q * cos(b) * k, r * sq * q * sin(b) * k, z0 + h * sin(a) ** .8 * (1 + (k - 1) * .8)))
    for t in range(tt):
        for i in range(nn):
            c = [V[j] for j in (t * nn + i, (t + 1) * nn + i)]
            if hole and math.hypot(c[1][0], c[1][1]) < hole: continue
            g = 360 * (i + .5) / nn
            if any(abs((g - a + 180) % 360 - 180) < w and c[0][2] < z0 + hh for a, w, hh in door): continue
            F.append((t * nn + i, t * nn + (i + 1) % nn, (t + 1) * nn + (i + 1) % nn, (t + 1) * nn + i))
    return mesh(V, F, m, True)
def casino():
    z = -560; cave_shell(1130, z - 40, 520, "rock", 5, 190); cave_shell(1000, z - 30, 470, "rock", 3, 168, door=((0, 9, 190), (210, 7, 170), (118, 8, 190))); lathe([(168, -10), (172, -60), (185, -130), (215, -165)], "brass", n=64); lathe([(0, 0), (1000, 0)], "planks", (0, 0, z), 64); lathe([(300, 1), (760, 1)], "wine", (0, 0, z), 96)
    for r in (303, 757): lathe([(r - 5, 2), (r + 5, 2)], "brass", (0, 0, z), 96)
    for i in range(24):        # the wheel people stand on
        a0, a1 = 2 * pi * i / 24, 2 * pi * (i + 1) / 24; flat([(95 * cos(a0), 95 * sin(a0)), (250 * cos(a0), 250 * sin(a0)), (250 * cos(a1), 250 * sin(a1)), (95 * cos(a1), 95 * sin(a1))], z, z + 16, "felt" if i == 0 else "red" if i % 2 else "dark"); pipe([(95 * cos(a0), 95 * sin(a0), z + 17), (250 * cos(a0), 250 * sin(a0), z + 17)], 1.3, "brass"); am = (a0 + a1) / 2; text(str((i * 7) % 24), 228 * cos(am), 228 * sin(am), z + 16.3, 22, "cream", math.degrees(am) - 90, False, .3)
    lathe([(250, 0), (272, 0), (272, 18), (250, 22)], "wood", (0, 0, z), 96); lathe([(251, 22), (256, 24), (256, 20)], "brass", (0, 0, z), 96); lathe([(0, 30), (30, 30), (95, 17), (95, 0)], "wood", (0, 0, z), 64); lathe([(0, 90), (7, 86), (4, 76), (10, 66), (5, 52), (14, 40), (30, 30)], "brass", (0, 0, z), 24); [pipe([(0, 0, z + 62), (44 * cos(a), 44 * sin(a), z + 62)], 3, "brass") for a in (0, pi / 2, pi, pi * 1.5)]
    def table(): lathe([(0, 30), (46, 30), (50, 33), (55, 32), (55, 27), (14, 25), (9, 4), (22, 0), (0, 0)], "wood", n=32).scale = (1.5, 1, 1); lathe([(0, 31), (47, 31)], "felt", n=32).scale = (1.5, 1, 1); r = random.Random(4); [cyl(r.uniform(-50, 50), r.uniform(-26, 26), 31, 31 + r.choice((2, 4, 7)), 2, r.choice(("red", "cream", "dark", "felt")), n=10) for i in range(22)]; [box(x - 2.5, y - 3.5, 31, x + 2.5, y + 3.5, 31.4, "cream", x * 9) for x, y in ((-30, 12), (-24, 10), (10, -20), (16, -21), (34, 14), (0, 4), (-8, 5))]
    tb = copies(table)
    for a, rt in ((22, 440), (62, 440), (158, 440), (196, 440), (236, 440), (284, 440), (325, 440), (5, 690), (40, 690), (178, 690), (214, 690), (254, 690), (302, 690), (342, 690)): x, y = rt * cos(rad(a)), rt * sin(rad(a)); tb(x, y, z, a + 90); [prop("dining_chair_02", x + 96 * cos(rad(a + 90 + k)), y + 92 * sin(rad(a + 90 + k)), z, a + k - 90 + rnd.uniform(-20, 20) + 180, 1.1) for k in (0, 55, 180, 235)]; light("SPOT", x, y, z + 190, 700, "#ffe2b4", 5, (x, y, z), 78); lathe([(4, 26), (8, 24), (30, 4), (30, 0), (28, 4), (7, 22)], "felt", (x, y, z + 190), 24); cyl(x, y, z + 192, z + 200, 7, "glow"); pipe([(x, y, z + 214), (x, y, z + 400)], .8, "dark")
    for i in range(11): a = 78 + 7.2 * i * .85; r = 850; x, y = r * cos(rad(a)), r * sin(rad(a)); box(x - 15, y - 47, z, x + 15, y + 47, z + 44, "wood", a); box(x - 20, y - 48, z + 44, x + 20, y + 48, z + 48, "black", a); pipe([(x - 22 * cos(rad(a)) - 40 * sin(rad(a)) * 0, y - 22 * sin(rad(a)), z + 8), (x - 22 * cos(rad(a)) + .1, y - 22 * sin(rad(a)), z + 8.1)], 2, "brass")
    for k in range(3):
        for i in range(44): a = 80 + 1.25 * i; r = 920; cyl(r * cos(rad(a)), r * sin(rad(a)), z + 62 + 30 * k, z + 76 + 30 * k, 3, ("felt", "wine", "brass", "seapaint", "glass")[(i * 7 + k) % 5], n=8); cyl(r * cos(rad(a)), r * sin(rad(a)), z + 76 + 30 * k, z + 84 + 30 * k, 1.2, "dark", n=6)
        pipe([(920 * cos(rad(a)), 920 * sin(rad(a)), z + 60 + 30 * k) for a in range(78, 138, 3)], 3.4, "wood"); light("AREA", 890 * cos(rad(107)), 890 * sin(rad(107)), z + 170, 500, "#ffb868", 120, (920 * cos(rad(107)), 920 * sin(rad(107)), z + 60))
    for i in range(7):        # festoon lights
        a = 2 * pi * i / 7 + .2; p = [Vector((210 * cos(a), 210 * sin(a), -150)), Vector((860 * cos(a + .25), 860 * sin(a + .25), -250))]; q = [p[0].lerp(p[1], t / 16) + Vector((0, 0, -90 * 4 * (t / 16) * (1 - t / 16))) for t in range(17)]; pipe([tuple(v) for v in q], .9, "dark"); [lathe([(0, -7), (3, -5), (3.6, -1), (1.5, 3), (0, 3)], "glow", tuple(v), 8) for v in q[1:16]]
    x = 945; lathe([(0, 0), (20, 0), (20, 6), (74, 6), (84, 0), (84, -14), (0, -14)], "steel", n=48).matrix_world = Matrix.Translation(Vector((x - 40, 0, z + 92)) * S) @ Matrix.Rotation(rad(-90), 4, "Y"); [pipe([(x - 58, 0, z + 92), (x - 58, 34 * cos(a), z + 92 + 34 * sin(a))], 3, "brass") for a in [2 * pi * i / 5 for i in range(5)]]; pipe([(x - 58, 34 * cos(2 * pi * i / 30), z + 92 + 34 * sin(2 * pi * i / 30)) for i in range(30)], 3, "brass", True)
    light("SPOT", 0, 0, -12, 42000, "#fff0cf", 60, (0, 0, z), 46, .35)
    for a, c in ((210, "#ffb070"), (118, "#ffd9a0"), (300, "#ff9a5a"), (20, "#ffc080"), (255, "#ffb880"), (160, "#ffcf98")): light("POINT", 760 * cos(rad(a)), 760 * sin(rad(a)), z + 190, 1100, c, 12)
    for i in range(9): a = 2 * pi * (i + .5) / 24 * 2.6; T_(170 * cos(a), 170 * sin(a), z + 16)
    for p in ((-330, -330, z), (360, 350, z), (-500, 60, z)): CT_(*p)
    for i in range(5): T_(790 * cos(rad(84 + 11 * i)), 790 * sin(rad(84 + 11 * i)), z)
    prop("wooden_barrels_01", 0, 0, -3000) if 0 else None
def cave():
    global T; keep = T; cx, cy, z = 290, -1390, -288; T = Matrix.Translation((cx, cy, 0)); cave_shell(640, z - 120, 480, "rockwet", 11, None, .85, .2, door=((270, 30, 420),)); W0 = mesh([(-9000, -30000, z), (9000, -30000, z), (700, 560, z), (-700, 560, z)], [(0, 1, 2, 3)], "water"); dry = bpy.data.collections.new("dry"); dry.objects.link(W0); dry.collection_objects[0].light_linking.link_state = "EXCLUDE"; mesh([(-700, -600, z - 90), (700, -600, z - 90), (700, 560, z - 90), (-700, 560, z - 90)], [(0, 1, 2, 3)], "rockwet")
    flat([(-600, 180), (600, 180), (600, 560), (-600, 560)], z - 60, z + 18, "planks"); flat([(-470, -200), (-330, -200), (-330, 190), (-470, 190)], z + 8, z + 18, "planks"); [cyl(x, y, z - 100, z + 34, 8, "planks") for x, y in ((-470, -195), (-330, -195), (-330, -20), (-330, 170), (-60, 180), (240, 180), (500, 180))]
    def boat():
        V = [(x * 95, s * 30 * (1 - abs(x) ** 2.4) ** .6 * w, h - (10 if h > 0 else 0) + 7 * x * x * (1 if h > 0 else .6)) for x in [i / 10 - 1 for i in range(21)] for s, w, h in ((-1, 1, 24), (-1, .7, 2), (0, 0, -4), (1, .7, 2), (1, 1, 24))]; mesh(V, [(i * 5 + j, i * 5 + j + 1, (i + 1) * 5 + j + 1, (i + 1) * 5 + j) for i in range(20) for j in range(4)], "seapaint", True); [box(x - 7, -24, 8, x + 7, 24, 11, "planks") for x in (-45, 0, 45)]; [pipe([(V[i * 5 + j]) for i in range(21)], 1.6, "white") for j in (0, 4)]; pipe([(-60, -40, 16), (70, 12, 20)], 1.5, "planks")
    b = copies(boat); b(-230, 20, z + 2, 78); b(60, 90, z + 2, 6, 1.1); b(260, -330, z + 2, 130)
    for x, y, zz in ((-500, 300, 18), (-440, 340, 18), (-470, 320, 54), (420, 320, 18), (470, 380, 18), (520, 300, 18)): prop("wine_barrel_01", x, y, z + zz, x, 1.05)
    for x, y, s in ((300, 420, 46), (360, 450, 60), (330, 440, 0), (-120, 400, 52), (400, 400, 38)): (box(x - s / 2, y - s / 2, z + 18, x + s / 2, y + s / 2, z + 18 + s, "planks", x) if s else box(x - 20, y - 20, z + 78, x + 20, y + 20, z + 112, "planks", 20))
    for x, y, h in ((-330, 175, 34), (240, 176, 34), (330, 430, 114), (-470, -190, 34)): prop("Lantern_01", x, y, z + h, 30, 1.5); light("POINT", x, y, z + h + 16, 55, "#ffb55e", 4)
    light("AREA", 0, -1150, 60, 12000, "#dff3ff", 900, (0, 0, z)).visible_glossy = False; light("AREA", 0, -560, z + 4, 2600, "#3fe0cc", 420, (0, 0, 200)).light_linking.receiver_collection = dry; light("POINT", 60, 470, z + 150, 260, "#ffc98a", 14)
    for p in ((-60, 260, z + 18), (40, 250, z + 18), (-390, -60, z + 18)): T_(*p)
    CT_(330, 420, z + 18); T = keep
def salon_inside():
    global T; keep = T; T = Matrix.Rotation(rad(TURN), 4, "Z"); u0, v0, u1, v1 = 1320, -800, 3080, 700; n = 7; w = (u1 - u0) / n
    for i in range(10):        # the dance floor is the game
        for j in range(8): c = ("coral", "seapaint", "cream", "brass", "wine", "sealight")[(i * 5 + j * 3 + i * j) % 6]; box(1640 + 104 * i, -470 + 104 * j, 0, 1640 + 104 * i + 101, -470 + 104 * j + 101, 3, c)
    flat(R(1624, -486, 2698, 380), 0, 2, "brass"); flat(R(u0, v0, u1, v1), 620, 634, "cream")
    for i in range(n + 1): box(u0 + w * i - 12, v0, 580, u0 + w * i + 12, v1, 620, "white"); [box(u0 + w * i - 18, v, 0, u0 + w * i + 18, v + 14 * s, 580, "white") for v, s in ((v0 + 12, 1), (v1 - 12, -1))]; [lathe([(0, 0), (12, 2), (20, 24), (0, 26)], "brass", (u0 + w * i, v, 540), 12) for v in (v0 + 30, v1 - 30)]
    for k in range(18):        # the stage curtain
        for s in (-1, 1): y = -50 + s * (440 - 15 * k * .8); pipe([(u1 - 14 + 7 * (k % 2), y, 48), (u1 - 14 + 7 * (k % 2), y, 440)], 9, "wine")
    for k in range(30): y = -500 + 30 * k + 15; pipe([(u1 - 24, y - 15, 440), (u1 - 24, y, 392 - 12 * (k % 2)), (u1 - 24, y + 15, 440)], 14, "wine")
    for u in (1750, 2200, 2650): prop("Chandelier_01", u, -50, 410, u, 5.5); light("POINT", u, -50, 430, 1500, "#ffe2b0", 24)
    flat(R(3090, -500, 3470, 400), 47, 50, "planks"); box(3440, -480, 50, 3460, 380, 430, "seapaint"); box(3300, -140, 50, 3310, 60, 190, "white"); light("SPOT", 3060, -50, 430, 900, "#fff0d0", 10, (3300, -40, 110), 50)
    for u, v in ((1450, -600), (1450, 480), (2860, -620), (2880, 540), (1480, 250)): prop("coffee_table_round_01", u, v, 0, u, 1.1); [prop("dining_chair_02", u + 62 * cos(rad(a)), v + 62 * sin(rad(a)), 0, a + 90, 1.1) for a in (20, 140, 260)]
    r = random.Random(9); [T_(1700 + r.uniform(0, 900), -420 + r.uniform(0, 740), 3, r.uniform(0, 360)) for i in range(16)]; CT_(1500, -60, 0); CT_(2900, 200, 0); T = keep
def boiler():
    z = -480; box(-2760, -460, z - 12, -1000, 340, z, "deck"); box(-2760, 340, z, -1000, 352, -150, "rock"); box(-2772, -460, z, -2760, 340, -150, "rock"); box(-1000, -460, z, -988, 340, -150, "rock"); box(-2760, -460, -150, -1000, 340, -140, "rock")
    for i in range(4): x = -2480 + 420 * i; o = lathe([(0, 0), (92, 0), (100, 10), (100, 330), (92, 340), (0, 340)], "dark", n=40); o.matrix_world = Matrix.Translation(Vector((x, 260, z + 130)) * S) @ Matrix.Rotation(rad(90), 4, "X"); [pipe([(x + 101 * cos(2 * pi * k / 40), y, z + 130 + 101 * sin(2 * pi * k / 40)) for k in range(40)], 4, "brass", True) for y in (-70, 90, 250)]; cyl(x, -81, 0, 1, 1, "dark"); box(x - 34, -84, z + 70, x + 34, -79, z + 120, "glow"); pipe([(x, 60, z + 225), (x, 60, -150)], 16, "brass"); light("POINT", x, -60, z + 60, 120, "#ff9a4a", 8)
    for x in (-2270, -1850, -1430): pipe([(x, 200, z + 250), (x, 200, z + 40), (x + 60, 200, z + 40)], 9, "steel")
    T_(-2270, 0, z); T_(-1860, -20, z); T_(-1400, 30, z); CT_(-1090, 60, z); light("AREA", -1880, -60, -160, 9000, "#ffd0a0", 900)
def cut():        # the earth, cut open from west to east
    hole = [(-168, -2)] + [(-925 * cos(a) ** .55, -560 + 400 * sin(a) ** .8) for a in [pi / 2 * i / 30 for i in range(29, -1, -1)]] + [(925 * cos(a) ** .55, -560 + 400 * sin(a) ** .8) for a in [pi / 2 * i / 30 for i in range(0, 30)]] + [(168, -2)]
    big = [(1250 + 1180 * cos(a) ** .55 * s, -2130 + 1230 * sin(a) ** .8) for s, rg in ((-1, range(30, -1, -1)), (1, range(0, 30))) for a in [pi / 2 * i / 30 for i in rg]]
    X0, X1 = -3700, 3300; o = flat([(X0, -2600), (X1, -2600), (X1, -2), (168, -2)] + hole[::-1][1:-1] + [(-168, -2), (-1216, -2), (-1216, -100), (-2424, -100), (-2424, -2), (X0, -2)], 0, 2, "soil", [R(-2758, -478, -1002, -152), R(-1320, -996, -1180, -490), [(-1700, -1500), (-300, -1500), (-300, -1130), (-420, -1000), (-1580, -1000), (-1700, -1130)], R(-2710, -2590, -1890, -1210), big, R(-294, -1500, 30, -1330)]); o.matrix_world = Matrix.Translation(Vector((0, -97, 0)) * S) @ Matrix.Rotation(rad(90), 4, "X"); minecut(); pillars(True); box(-300, -95, -1510, 30, 120, -1500, "planks"); box(-300, 120, -1510, 30, 130, -1320, "minerock"); light("POINT", -130, 0, -1380, 300, "#ffc98a", 10)
    light("AREA", -1880, -60, 540, 5200, "#fff4e0", 900); light("AREA", 0, -60, 1000, 5200, "#fff4e0", 400); light("POINT", -720, 0, 320, 300, "#ffe2b0", 20); light("AREA", 0, 60, -170, 5000, "#ffd9a0", 500); M["soil"].node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (.055, .032, .02, 1); M["soil"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 1; light("SPOT", 0, 0, 1075, 60000, "#fff0cf", 50, (0, 0, -560), 17, .25)
# ================================================================ build what the wanted pictures need
if OUT_: outside()
if OUT_: hall(); dome(); baths(); rooms_block(); salon()
if "salon" in WANT: salon_inside()
if "casino" in WANT: casino()
if "cut" in WANT: hall(); dome(); baths(); casino(); boiler(); cut()
if "cave" in WANT: cave()
if "mine" in WANT: pillars()
# ================================================================ camera, sun, render
VIEWS = dict(station=((-905, 3330, 175), (-2400, 3230, 70), 19, 1.1), outside=((-2100, -4150, 60), (620, -500, 330), 23, 1.05), air=((-4700, -7900, 5000), (-250, 250, -900), 27, 1.0), north=((2600, 250, 1500), (-900, 4300, -300), 20, 1.0), mine=((175, -215, -1385), (1400, 190, -1560), 17, 1.4), hall=((-70, -490, 84), (20, 60, 300), 14.5, 1.35), cut=((-250, -100, -340), (-250, 400, -340), 50, 1.35), baths=((-2790, -490, 150), (-1500, 130, 120), 19, 1.3), casino=((-540, -590, -385), (60, 130, -462), 17, 1.5), cave=((470, -930, -172), (170, -1560, -222), 18, 1.35), salon=((*E(1420, -640), 130), (*E(2700, 130), 190), 18, 1.5))
W_ = bpy.data.worlds.new("w"); SC.world = W_; W_.use_nodes = True; n = W_.node_tree.nodes; l = W_.node_tree.links; hdr = glob.glob(f"{CACHE}/*puresky*.hdr")
e = n.new("ShaderNodeTexEnvironment"); e.image = bpy.data.images.load(hdr[0]); co = n.new("ShaderNodeTexCoord"); mp = n.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (0, 0, rad(150)); l.new(co.outputs["Generated"], mp.inputs[0]); l.new(mp.outputs[0], e.inputs[0]); l.new(e.outputs[0], n["Background"].inputs[0])
sun = bpy.data.lights.new("sun", "SUN"); sun.angle = rad(.9); so = bpy.data.objects.new("sun", sun); SC.collection.objects.link(so); so.matrix_world = Vector((.62, .58, -.56)).to_track_quat("-Z", "Y").to_matrix().to_4x4()
def fog(lo, hi, d):
    o = box(*lo, *hi, "glass"); m = bpy.data.materials.new("fog"); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); a = t.nodes.new("ShaderNodeVolumeScatter"); a.inputs["Density"].default_value = d; a.inputs["Anisotropy"].default_value = .45; b = t.nodes.new("ShaderNodeOutputMaterial"); t.links.new(a.outputs[0], b.inputs["Volume"]); o.data.materials.clear(); o.data.materials.append(m); return o
R_ = SC.render; R_.engine = "CYCLES"; SC.cycles.samples = SAMPLES; SC.cycles.use_denoising = True; SC.cycles.denoiser = "OPENIMAGEDENOISE"; SC.cycles.max_bounces = 8; SC.cycles.use_adaptive_sampling = True; SC.cycles.sample_clamp_indirect = 6; pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "OPTIX"; pr.get_devices(); [setattr(d, "use", d.type == "OPTIX") for d in pr.devices]; SC.cycles.device = "GPU"
SC.view_settings.view_transform = "AgX"; SC.view_settings.look = "AgX - Medium High Contrast"; R_.resolution_x = WIDTH; R_.resolution_y = WIDTH * 9 // 16; R_.image_settings.file_format = "JPEG"; R_.image_settings.quality = 90
for v in WANT:
    p, q, lens, ex = VIEWS[v]; c = bpy.data.cameras.new("c"); c.lens = lens; c.clip_end = 3000; c.clip_start = .05
    if v == "cut": c.type = "ORTHO"; c.ortho_scale = 6500 * S; c.clip_start = .01
    o = bpy.data.objects.new("c", c); SC.collection.objects.link(o); d = Vector(q) - Vector(p); o.matrix_world = Matrix.Translation(Vector(p) * S) @ d.to_track_quat("-Z", "Y").to_matrix().to_4x4(); SC.camera = o; SC.view_settings.exposure = math.log2(ex); tmp = []
    n["Background"].inputs[1].default_value = {"casino": .02, "mine": .02, "cave": .4, "cut": .9}.get(v, 1.0); sun.energy = {"casino": 0, "mine": 0, "cave": 2}.get(v, 4.5); sun.color = (1, .86, .68)
    if v == "hall": tmp = [light("SPOT", 0, 0, 1075, 26000, "#fff0cf", 50, (-40, -60, 0), 20, .25), fog((-560, -560, 1), (560, 560, 1040), .006), light("AREA", 0, 0, 1000, 9000, "#fff2dc", 220), *[light("POINT", 430 * cos(a), 430 * sin(a), 420, 900, "#ffe4bd", 30) for a in (.3, 1.4, 2.5, 3.6, 4.5, 5.5)]]
    if v == "casino": tmp = [fog((-900, -900, -559), (900, 900, -140), .005)]
    if v == "cave": tmp = [fog((-400, -2000, -287), (950, -850, 60), .005)]
    for h in HAZE: h.inputs["From Min"].default_value, h.inputs["From Max"].default_value = (240, 1100) if v == "air" else (60, 650)
    R_.filepath = os.path.join(OUT, v + ".jpg"); bpy.ops.render.render(write_still=True); print("PICTURE", v, flush=True); [bpy.data.objects.remove(t) for t in tmp]
