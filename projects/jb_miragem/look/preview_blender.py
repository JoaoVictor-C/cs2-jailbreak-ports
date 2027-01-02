"""Runs inside Blender, started by preview.py"""
import math, pickle, sys
import bpy, numpy as np
from mathutils import Euler, Matrix, Vector
J = pickle.load(open(sys.argv[-1], "rb")); S = .0254; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; col = sc.collection; M = {}
def image(f, data=False): i = bpy.data.images.load(f, check_existing=True); i.colorspace_settings.name = "Non-Color" if data else "sRGB"; return i
def material(q):
    m = bpy.data.materials.new(q["name"][-50:]); m.use_nodes = True; N, K = m.node_tree.nodes, m.node_tree.links; b = N["Principled BSDF"]; lin = lambda c: tuple(v ** 2.2 for v in c)
    if J["clay"]: b.inputs["Base Color"].default_value = (.6, .58, .55, 1); return m
    def tex(f, data=False): i = N.new("ShaderNodeTexImage"); i.image = image(f, data); return i
    glass = q.get("blend") or q.get("glass")
    if q.get("color"):
        i = tex(q["color"]); x = N.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; x.inputs[0].default_value = 1; x.inputs[7].default_value = (*lin(q.get("tint") or (1, 1, 1)), 1); K.new(i.outputs[0], x.inputs[6]); o = N.new("ShaderNodeObjectInfo"); y = N.new("ShaderNodeMix"); y.data_type = "RGBA"; y.blend_type = "MULTIPLY"; y.inputs[0].default_value = 1; K.new(x.outputs[2], y.inputs[6]); K.new(o.outputs["Color"], y.inputs[7]); K.new(y.outputs[2], b.inputs["Base Color"]); color = y.outputs[2]
        if q.get("alpha") and not q.get("alphamap") and not glass: K.new(i.outputs[1], b.inputs["Alpha"])
    else: b.inputs["Base Color"].default_value = (*lin(q.get("tint") or (.6, .6, .6)), 1); color = None
    if q.get("alphamap"): K.new(tex(q["alphamap"], True).outputs[0], b.inputs["Alpha"])
    elif glass: b.inputs["Alpha"].default_value = q.get("alphav", .25) if q.get("alphav", 1) < 1 else .25
    if q.get("roughmap"): K.new(tex(q["roughmap"], True).outputs[0], b.inputs["Roughness"])
    else: b.inputs["Roughness"].default_value = q.get("rough", .6)
    if q.get("metalmap"): K.new(tex(q["metalmap"], True).outputs[0], b.inputs["Metallic"])
    else: b.inputs["Metallic"].default_value = q.get("metal", 0)
    if q.get("normal"):
        i = tex(q["normal"], True); s = N.new("ShaderNodeSeparateColor"); c = N.new("ShaderNodeCombineColor"); inv = N.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1; K.new(i.outputs[0], s.inputs[0]); K.new(s.outputs[0], c.inputs[0]); K.new(s.outputs[1], inv.inputs[1]); K.new(inv.outputs[0], c.inputs[1]); K.new(s.outputs[2], c.inputs[2]); n = N.new("ShaderNodeNormalMap"); K.new(c.outputs[0], n.inputs[1]); K.new(n.outputs[0], b.inputs["Normal"])
    if q.get("glow"): b.inputs["Emission Strength"].default_value = q["glow"]; (K.new(color, b.inputs["Emission Color"]) if color else setattr(b.inputs["Emission Color"], "default_value", (*lin(q["tint"]), 1)))
    return m
for n, q in J["materials"].items(): M[n] = material(q)
def mesh(name, v, f, n, uv, m, mats, smooth=None):
    d = bpy.data.meshes.new(name); d.vertices.add(len(v)); d.vertices.foreach_set("co", (v * S).ravel()); d.loops.add(len(f)); d.loops.foreach_set("vertex_index", f); d.polygons.add(len(n)); st = np.concatenate(([0], np.cumsum(n)[:-1])).astype("i4"); d.polygons.foreach_set("loop_start", st); [d.materials.append(M[x]) for x in mats]; d.polygons.foreach_set("material_index", m); d.uv_layers.new(name="UVMap").data.foreach_set("uv", uv.ravel()); d.update(calc_edges=True); d.validate()
    if not smooth: d.polygons.foreach_set("use_smooth", np.zeros(len(d.polygons), bool))
    else: d.polygons.foreach_set("use_smooth", np.ones(len(d.polygons), bool)); d.set_sharp_from_angle(angle=math.radians(smooth))
    return d
for kind, g in J["geo"].items(): o = bpy.data.objects.new(kind, mesh(kind, g["v"], g["f"], g["n"], g["uv"], g["m"], J["mats"], 52 if kind == "smooth" else None)); col.objects.link(o)
D = {}
for p, L in J["models"].items():
    D[p] = [mesh(p[-30:], v.astype("f4"), t.ravel(), np.full(len(t), 3, "i4"), uv[t.ravel()].astype("f4"), np.zeros(len(t), "i4"), [m], 50) for v, uv, t, m, valve in L if len(t)]
def turn(ang): p, y, r = ang; return Euler((math.radians(r), math.radians(p), math.radians(y)), "XYZ").to_matrix().to_4x4()
for p, pos, ang, size, tint in J["props"]:
    for d in D[p]: o = bpy.data.objects.new("p", d); o.matrix_world = Matrix.Translation(Vector(pos) * S) @ turn(ang) @ Matrix.Scale(size, 4); o.color = (*[t ** 2.2 for t in tint], 1); col.objects.link(o)
for l in J["lights"]:
    pos, lm, c, reach = l[:4]; d = bpy.data.lights.new("l", "SPOT" if len(l) > 4 else "POINT"); d.energy = lm * .055; d.color = [v ** 2.2 for v in c]; d.shadow_soft_size = .1; o = bpy.data.objects.new("l", d); o.location = Vector(pos) * S; col.objects.link(o)
    if len(l) > 4: d.spot_size = math.radians(l[5] * 1.3); p, y, _ = l[4]; v = Vector((math.cos(math.radians(y)) * math.cos(math.radians(p)), math.sin(math.radians(y)) * math.cos(math.radians(p)), -math.sin(math.radians(p)))); o.rotation_euler = v.to_track_quat("-Z", "Y").to_euler()
for words, pos, ang, c, size in J["texts"]:
    d = bpy.data.curves.new("t", "FONT"); d.body = words; d.size = size * S * .85; d.align_x = "CENTER"; d.align_y = "CENTER"; m = bpy.data.materials.new("t"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*[v ** 2.2 for v in c[:3]], 1); b.inputs["Emission Color"].default_value = (*[v ** 2.2 for v in c[:3]], 1); b.inputs["Emission Strength"].default_value = .7; d.materials.append(m); o = bpy.data.objects.new("t", d); f = math.radians(ang[1]); o.rotation_euler = (math.pi / 2, 0, f); o.location = Vector(pos) * S; col.objects.link(o)
p, y = [math.radians(v) for v in J["sun"]["angle"]]; v = Vector((math.cos(y) * math.cos(p), math.sin(y) * math.cos(p), -math.sin(p))); d = bpy.data.lights.new("sun", "SUN"); d.energy = J["sun"]["energy"]; d.color = J["sun"]["color"]; d.angle = .01; o = bpy.data.objects.new("sun", d); o.rotation_euler = v.to_track_quat("-Z", "Y").to_euler(); col.objects.link(o)
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; N, K = w.node_tree.nodes, w.node_tree.links; b = N["Background"]; b.inputs[1].default_value = J["sun"]["sky"]; co = N.new("ShaderNodeTexCoord"); se = N.new("ShaderNodeSeparateXYZ"); K.new(co.outputs["Generated"], se.inputs[0]); r = N.new("ShaderNodeValToRGB"); e = r.color_ramp.elements; e[0].position = .0; e[0].color = (.62, .74, .86, 1); e[1].position = .6; e[1].color = (.12, .28, .62, 1); K.new(se.outputs[2], r.inputs[0]); K.new(r.outputs[0], b.inputs[0])
sc.render.engine = "CYCLES"; C = sc.cycles; C.samples = J["samples"]; C.use_denoising = True; C.max_bounces = 5; C.diffuse_bounces = 4; C.glossy_bounces = 2; C.transparent_max_bounces = 12; C.sample_clamp_indirect = 4; C.caustics_reflective = C.caustics_refractive = False
try:
    P = bpy.context.preferences.addons["cycles"].preferences; P.compute_device_type = "OPTIX"; P.get_devices(); [setattr(x, "use", x.type == "OPTIX") for x in P.devices]; C.device = "GPU"; C.denoiser = "OPTIX"
except Exception as e: print("no GPU", e)
sc.render.use_persistent_data = True; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = J["sun"]["exposure"]; sc.render.resolution_x = J["size"]; sc.render.resolution_y = J["size"] * 9 // 16
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); col.objects.link(cam); sc.camera = cam; cam.data.clip_start = .02; cam.data.clip_end = 1000
for n, q in J["views"].items():
    x, y, z, pitch, yaw, *fov = q; cam.data.angle = math.radians((fov or [90])[0]) ; a, b_ = math.radians(pitch), math.radians(yaw); v = Vector((math.cos(b_) * math.cos(a), math.sin(b_) * math.cos(a), -math.sin(a))); cam.location = Vector((x, y, z)) * S; cam.rotation_euler = v.to_track_quat("-Z", "Y").to_euler(); sc.render.filepath = f"{J['out']}_{n}.png"; bpy.ops.render.render(write_still=True)
