"""Runs INSIDE Blender, started by models_build.py"""
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, "../../jb_hotel_cs2/design"); sys.path[:0] = [os.path.join(HERE, "../../sky_islands/games/models")]
import bpy, kit; from kit import *
C, L, only, area = sys.argv[sys.argv.index("--") + 1:]; mats = json.load(open(f"{L}/mats.json")); kit.TEXTURED = tuple(mats); kit.TILE = {n: q["units"][0] for n, q in mats.items()}; OUT = f"{C}/models/miragem"; os.makedirs(OUT, exist_ok=True)
src = open(f"{D}/library_blender.py", encoding="utf8").read(); sys.argv = ["x", "--", "-", C, L]; exec(src[:src.index("for name, (budget")], globals()); OUT = f"{C}/models/miragem"; os.makedirs(OUT, exist_ok=True); kit.MODELS.clear(); G = {"__name__": "area"}; exec(compile(open(f"{HERE}/models/{area}.py", encoding="utf8").read(), f"models/{area}.py", "exec"), G); rep = {}
for name, q in kit.MODELS.items():
    if only != "all" and name not in only.split(","): continue
    bpy.ops.wm.read_factory_settings(use_empty=True); cam = stage(); K = Kit(name, 5); q["make"](K)
    for n in dict.fromkeys(p.mat for p in K.parts):
        if n not in mats: sys.exit(f"{name}: no material {n}")
        m = bpy.data.materials.new("m_" + n); m.use_nodes = True; T = m.node_tree; b = T.nodes["Principled BSDF"]; s = mats[n]; i = T.nodes.new("ShaderNodeTexImage"); i.image = bpy.data.images.load(s["file"]); T.links.new(i.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = s["rough"]; b.inputs["Metallic"].default_value = s["metal"]
        if s["glow"]: T.links.new(i.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 1.2
        if s["alpha"]: b.inputs["Alpha"].default_value = .4
    o, bad = finish(K, q["sharp"]); [print("PROBLEM", p) for p in bad[:6]]; k = f"{area}_{name}"; picture(cam, o, f"{L}/mi_{name}.png"); used = [m.name[2:].split(".")[0] for m in o.data.materials]
    for m, n in zip(o.data.materials, used): m.name = "mm_" + n
    export(o, f"{OUT}/{k}.obj"); h = hull_object(K) if K.hulls and bpy.data.materials.new("m_paint") else None
    if h: export(h, f"{OUT}/{k}_phys.obj")
    remap = ", ".join(f'{{ from = "mm_{n}.vmat" to = "materials/miragem/m_{n}.vmat" }}' for n in used); ph = f'   {{ _class = "PhysicsShapeList" children = [ {{ _class = "PhysicsHullFile" name = "phys" surface_prop = "wood" collision_prop = "default" filename = "models/miragem/{k}_phys.obj" import_scale = 1.0 faceMergeAngle = 5.0 import_mode = "HullPerElement" optimization_algorithm = "QEM" }} ] }},\n' if h else ""
    t = HEAD + f'{{\n rootNode =\n {{\n  _class = "RootNode"\n  children =\n  [\n   {{ _class = "MaterialGroupList" children = [ {{ _class = "DefaultMaterialGroup" remaps = [ {remap} ] use_global_default = false global_default_material = "" }} ] }},\n   {{ _class = "RenderMeshList" children = [ {{ _class = "RenderMeshFile" name = "body" filename = "models/miragem/{k}.obj" import_scale = 1.0 }} ] }},\n{ph}  ]\n }}\n}}\n'; open(f"{OUT}/{k}.vmdl", "w", newline="\n").write(t)
    lo, hi = [[round(f(v.co[a] for v in o.data.vertices), 2) for a in range(3)] for f in (min, max)]; tris = sum(len(p.vertices) - 2 for p in o.data.polygons); rep["mi_" + name] = dict(model=f"models/miragem/{k}.vmdl", tris=tris, lo=lo, hi=hi, hulls=len(K.hulls)); print("MODEL", "mi_" + name, tris, "triangles", lo, hi, "OVER THE BUDGET" if tris > q["budget"] * 1.3 else "", flush=True)
json.dump(rep, open(f"{L}/new.json", "w"))
