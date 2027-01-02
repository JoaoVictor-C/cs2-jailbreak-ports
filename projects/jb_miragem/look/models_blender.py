"""Runs INSIDE Blender, started by models_build.py"""
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, "../../jb_hotel_cs2/design"); sys.path[:0] = [os.path.join(HERE, "../../sky_islands/games/models")]
import bpy, kit; from kit import *
sys.path.insert(0, HERE); import finer_blender as fine
C, L, only, area = sys.argv[sys.argv.index("--") + 1:]; mats = json.load(open(f"{L}/mats.json")); kit.TEXTURED = tuple(mats); kit.TILE = {n: q["units"][0] for n, q in mats.items()}; OUT = f"{C}/models/miragem"; os.makedirs(OUT, exist_ok=True)
src = open(f"{D}/library_blender.py", encoding="utf8").read(); sys.argv = ["x", "--", "-", C, L]; exec(src[:src.index("for name, (budget")], globals()); OUT = f"{C}/models/miragem"; os.makedirs(OUT, exist_ok=True); kit.MODELS.clear(); G = {"__name__": "area"}; exec(compile(open(f"{HERE}/models/{area}.py", encoding="utf8").read(), f"models/{area}.py", "exec"), G); rep = {}
def own_material(k, n):
    """the material n with the baked shadow of this model. Glass and lamps stay as they are"""
    t = open(f"{C}/materials/miragem/m_{n}.vmat", encoding="utf8").read(); a = f'"materials/miragem/{n}_ao.png"'
    if a not in t or mats[n]["glow"]: return f"materials/miragem/m_{n}.vmat"
    i = t.index('"TextureColor"'); t = t[:i] + '"F_SECONDARY_UV"\t\t"1"\n\t"g_bUseSecondaryUvForAmbientOcclusion"\t\t"1"\n\t' + t[i:].replace(a, f'"materials/miragem/models/{k}_ao.png"'); p = f"materials/miragem/models/{k}__{n}.vmat"; f = f"{C}/{p}"
    if not os.path.exists(f) or open(f, encoding="utf8").read() != t: open(f, "w", newline="\n").write(t)
    return p
for name, q in kit.MODELS.items():
    if only != "all" and name not in only.split(","): continue
    T0 = __import__("time").time(); bpy.ops.wm.read_factory_settings(use_empty=True); cam = stage(); K = fine.Fine(name, 5); q["make"](K); [setattr(x, "mat", "marble_white") for x in K.parts if x.mat == "marble"]        # a table top is one stone, without the joints of a floor
   
    for n in dict.fromkeys(p.mat for p in K.parts):
        if n not in mats: sys.exit(f"{name}: no material {n}")
        m = bpy.data.materials.new("m_" + n); m.use_nodes = True; T = m.node_tree; b = T.nodes["Principled BSDF"]; s = mats[n]; i = T.nodes.new("ShaderNodeTexImage"); i.image = bpy.data.images.load(s["file"]); T.links.new(i.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = s["rough"]; b.inputs["Metallic"].default_value = s["metal"]
        if s["glow"]: T.links.new(i.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 1.2
        if s["alpha"]: b.inputs["Alpha"].default_value = .4
    t_ = fine.tick("make", T0); o, bad = fine.finish(K, q["sharp"]); t_ = fine.tick("finish", t_); [print("PROBLEM", p) for p in bad[:6]]; k = f"{area}_{name}"; used = [m.name[2:].split(".")[0] for m in o.data.materials]
    for m, n in zip(o.data.materials, used): m.name = "mm_" + n
    export(o, f"{OUT}/{k}.obj"); fine.shade(o, f"{C}/materials/miragem/models/{k}_ao.png"); fine.fbx(o, f"{OUT}/{k}.fbx"); fine.dress(o, f"{C}/materials/miragem/models/{k}_ao.png"); bpy.context.scene.render.engine = "BLENDER_EEVEE"; t_ = __import__("time").time(); picture(cam, o, f"{L}/mi_{name}.png"); fine.tick("picture", t_); fine.tick("all", T0); own = {n: own_material(k, n) for n in used}; h = hull_object(K) if K.hulls and bpy.data.materials.new("m_paint") else None
    if h: export(h, f"{OUT}/{k}_phys.obj")
    remap = ", ".join(f'{{ from = "mm_{n}.vmat" to = "{own[n]}" }}' for n in used); ph = f'   {{ _class = "PhysicsShapeList" children = [ {{ _class = "PhysicsHullFile" name = "phys" surface_prop = "wood" collision_prop = "default" filename = "models/miragem/{k}_phys.obj" import_scale = 1.0 faceMergeAngle = 5.0 import_mode = "HullPerElement" optimization_algorithm = "QEM" }} ] }},\n' if h else ""
    t = HEAD + f'{{\n rootNode =\n {{\n  _class = "RootNode"\n  children =\n  [\n   {{ _class = "MaterialGroupList" children = [ {{ _class = "DefaultMaterialGroup" remaps = [ {remap} ] use_global_default = false global_default_material = "" }} ] }},\n   {{ _class = "RenderMeshList" children = [ {{ _class = "RenderMeshFile" name = "body" filename = "models/miragem/{k}.fbx" import_scale = 1.0 }} ] }},\n{ph}  ]\n }}\n}}\n'; open(f"{OUT}/{k}.vmdl", "w", newline="\n").write(t)
    lo, hi = [[round(f(v.co[a] for v in o.data.vertices), 2) for a in range(3)] for f in (min, max)]; tris = sum(len(p.vertices) - 2 for p in o.data.polygons); rep["mi_" + name] = dict(model=f"models/miragem/{k}.vmdl", tris=tris, lo=lo, hi=hi, hulls=len(K.hulls)); print("MODEL", "mi_" + name, tris, "triangles", lo, hi, "OVER THE BUDGET" if tris > q["budget"] * 3 else "", flush=True)
json.dump(rep, open(f"{L}/new.json", "w"))

print("SECONDS", {k: round(v, 1) for k, v in fine.CLOCK.items()})
