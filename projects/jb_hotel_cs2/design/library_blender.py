"""Runs inside Blender (library.py starts it). One .gltf > one .obj for CS2: 1 unit = 1 inch, +x = front, z = 0 the floor, middle = origin"""
import json, math, os, sys
import bpy, bmesh
from mathutils import Matrix, Vector
CACHE, C, L = sys.argv[sys.argv.index("--") + 1:]; TODO = json.load(open(f"{L}/todo.json")); OUT = f"{C}/models/hotel"; os.makedirs(OUT, exist_ok=True); report = {}
HEAD = '<!-- kv3 encoding:text:version{e21c7f3c-8a33-41c5-9977-a76d3a32aa0d} format:modeldoc28:version{fb63b6ca-f435-4aa0-a2c7-c66ddc651dca} -->\n'
def export(o, path):
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o; raw = f"{L}/raw.obj"
    bpy.ops.wm.obj_export(filepath=raw, export_selected_objects=True, forward_axis="X", up_axis="Y", export_triangulated_mesh=True, export_materials=True, path_mode="STRIP"); open(path, "w", newline="\n").write("\n".join(l for l in open(raw).read().split("\n") if not l.startswith(("mtllib", "#"))))
def stage():
    s = bpy.context.scene; s.render.engine = "BLENDER_EEVEE"; s.render.resolution_x = s.render.resolution_y = 560; s.view_settings.view_transform = "AgX"; w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.5, .52, .55, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .8
    for e, c, r in ((3.2, (1, .9, .78), (.8, .2, .6)), (1.0, (.7, .8, 1), (1.0, -.3, 2.8))): l = bpy.data.lights.new("s", "SUN"); l.energy = e; l.color = c; l.angle = .2; q = bpy.data.objects.new("s", l); q.rotation_euler = r; s.collection.objects.link(q)
    c = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); c.data.clip_end = 1e5; c.data.type = "ORTHO"; s.collection.objects.link(c); s.camera = c; return c
def picture(cam, o, path):
    P = [o.matrix_world @ v.co for v in o.data.vertices]; f = -Vector((1, -.55, .4)).normalized(); q = f.to_track_quat("-Z", "Y"); R = q.to_matrix(); x, y = [[p.dot(R.col[a]) for p in P] for a in (0, 1)]; cam.rotation_euler = q.to_euler(); cam.location = R.col[0] * (min(x) + max(x)) / 2 + R.col[1] * (min(y) + max(y)) / 2 - f * (max(p.length for p in P) * 2 + 100); cam.data.ortho_scale = max(max(x) - min(x), max(y) - min(y)) * 1.1; bpy.context.scene.render.filepath = path; bpy.ops.render.render(write_still=True)
for name, (budget, size, layers, *part) in TODO.items():
    bpy.ops.wm.read_factory_settings(use_empty=True); cam = stage(); bpy.ops.import_scene.gltf(filepath=f"{CACHE}/{name}/{name}.gltf"); M = [o for o in bpy.context.scene.objects if o.type == "MESH" and (not part or o.name.endswith(part[0]))]; [bpy.data.objects.remove(o) for o in bpy.context.scene.objects if o.type == "MESH" and o not in M]
    bpy.context.view_layer.update(); bm = bmesh.new(); mats = []; D = bpy.context.evaluated_depsgraph_get()
    for o in M:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(D)); me.transform(o.matrix_world); flip = o.matrix_world.determinant() < 0; idx = []
        for s in o.material_slots: 
            if s.material not in mats: mats.append(s.material)
            idx.append(mats.index(s.material))
        for p in me.polygons: p.material_index = idx[p.material_index] if idx else 0
        if flip: me.flip_normals()
        uv = me.uv_layers.active
        if uv: uv.name = "UVMap"
        bm.from_mesh(me)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); [me.materials.append(m) for m in mats]; [bpy.data.objects.remove(q) for q in M]
    me.transform(Matrix.Rotation(math.pi / 2, 4, "Z") @ Matrix.Scale(39.3701, 4)); lo, hi = [Vector([f(v.co[a] for v in me.vertices) for a in range(3)]) for f in (min, max)]; me.transform(Matrix.Translation((-(lo.x + hi.x) / 2, -(lo.y + hi.y) / 2, -lo.z)))
    tris = sum(len(p.vertices) - 2 for p in me.polygons)
    if tris > budget:
        m = o.modifiers.new("less", "DECIMATE"); m.ratio = budget / tris; m.use_collapse_triangulate = True; d = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data = d; me = d
    for p in me.polygons: p.use_smooth = True
    me.set_sharp_from_angle(angle=math.radians(50)); mm = {}; k = name.lower()
    for i, m in enumerate(mats):
        t = {}; n = f"{k}_{i}" if len(mats) > 1 else k
        for node in (m.node_tree.nodes if m and m.node_tree else ()):
            if node.type != "TEX_IMAGE" or not node.image: continue
            f = bpy.path.abspath(node.image.filepath).replace("\\", "/"); b = os.path.basename(f).lower(); key = "arm" if "_arm" in b or "_rough" in b or "_orm" in b else "normal" if "_nor" in b else "color" if "_diff" in b or "_col" in b else b; t[key] = f
            if key == "color" and any(l.from_socket.name == "Alpha" for l in node.outputs["Alpha"].links): t["alpha"] = f
        m.name = "hm_" + n; mm[n] = t
    gone = [i for i, n in enumerate(mm) if "normal" not in mm[n] or "color" not in mm[n]]        # panes of glass: left out, they only cost light and sorting problems
    if gone:
        b = bmesh.new(); b.from_mesh(me); bmesh.ops.delete(b, geom=[f for f in b.faces if f.material_index in gone], context="FACES"); b.to_mesh(me); b.free(); mm = {n: t for n, t in mm.items() if "normal" in t and "color" in t}
    lo, hi = [[round(f(v.co[a] for v in me.vertices), 2) for a in range(3)] for f in (min, max)]; hulls = 0; phys = f"{OUT}/{k}_phys.obj"
    if layers:
        bh = bmesh.new(); z = [lo[2] + (hi[2] - lo[2]) * i / layers for i in range(layers + 1)]
        for a, b in zip(z, z[1:]):
            P = [v.co for v in me.vertices if a - .5 <= v.co.z <= b + .5]
            if len(P) < 8: continue
            P = [Vector((x, y, h)) for x in (min(p.x for p in P), max(p.x for p in P)) for y in (min(p.y for p in P), max(p.y for p in P)) for h in (a, b)]; one = bmesh.new(); [one.verts.new(p) for p in P]; bmesh.ops.convex_hull(one, input=one.verts[:]); bmesh.ops.recalc_face_normals(one, faces=one.faces[:]); q = bpy.data.meshes.new("h"); one.to_mesh(q); one.free(); bh.from_mesh(q); hulls += 1
        bh.loops.layers.uv.new("UVMap"); q = bpy.data.meshes.new("phys"); bh.to_mesh(q); ho = bpy.data.objects.new("phys", q); bpy.context.scene.collection.objects.link(ho); q.materials.append(mats[0]); ho.hide_render = True; export(ho, phys)
    picture(cam, o, f"{L}/{k}.png"); export(o, f"{OUT}/{k}.obj"); remap = ", ".join(f'{{ from = "hm_{n}.vmat" to = "materials/hotel/{n}.vmat" }}' for n in mm); ph = f'   {{ _class = "PhysicsShapeList" children = [ {{ _class = "PhysicsHullFile" name = "phys" surface_prop = "wood" collision_prop = "default" filename = "models/hotel/{k}_phys.obj" import_scale = 1.0 faceMergeAngle = 5.0 import_mode = "HullPerElement" optimization_algorithm = "QEM" }} ] }},\n' if hulls else ""
    open(f"{OUT}/{k}.vmdl", "w", newline="\n").write(HEAD + f'{{\n rootNode =\n {{\n  _class = "RootNode"\n  children =\n  [\n   {{ _class = "MaterialGroupList" children = [ {{ _class = "DefaultMaterialGroup" remaps = [ {remap} ] use_global_default = false global_default_material = "" }} ] }},\n   {{ _class = "RenderMeshList" children = [ {{ _class = "RenderMeshFile" name = "body" filename = "models/hotel/{k}.obj" import_scale = 1.0 }} ] }},\n{ph}  ]\n }}\n}}\n')
    now = sum(len(p.vertices) - 2 for p in me.polygons); report[name] = dict(model=f"models/hotel/{k}.vmdl", tris=now, lo=lo, hi=hi, hulls=hulls, mats=mm); print(f"LIB {name}: {tris} > {now} triangles, {len(mats)} materials, {[round(b - a) for a, b in zip(lo, hi)]}", {n: sorted(t) for n, t in mm.items()}, flush=True)
json.dump(report, open(f"{L}/report.json", "w"))
