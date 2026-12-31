"""Editable library. Run Blender -b -t 2 -P sanctuary_library.py -- ADDON_CONTENT OUTPUT.blend [--meridian]"""
from pathlib import Path
import sys
import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
meridian = "--meridian" in sys.argv
if meridian:
    import set_meridian
else:
    import set_sanctuary
from kit import Kit, MODELS, finish, hull_object

addon, output = map(Path, sys.argv[sys.argv.index("--")+1:][:2])
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = "NONE"
scene.view_settings.view_transform = "Standard"
for name in ("marble", "gold", "paint", "glow"):
    m = bpy.data.materials.new("m_"+name)
    if not m.use_nodes:
        m.use_nodes = True
    nodes = m.node_tree.nodes
    bsdf = next(node for node in nodes if node.type == "BSDF_PRINCIPLED")
    tex = nodes.new("ShaderNodeTexImage")
    tex.location = (-450,300)
    texture = "paint" if name=="glow" else name
    tex.image = bpy.data.images.load(str(addon / "materials/sky_models" / (texture+".png")),check_existing=True)
    if not tex.image.packed_file:
        tex.image.pack()
    if name=="glow":
        m.node_tree.links.new(tex.outputs[0],bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = 1.0
    m.node_tree.links.new(tex.outputs[0],bsdf.inputs["Base Color"])
    if name == "gold":
        bsdf.inputs["Metallic"].default_value = .65

def collection(title):
    group = bpy.data.collections.new(title)
    scene.collection.children.link(group)
    return group

def move(obj, group, pos):
    scene.collection.objects.unlink(obj)
    group.objects.link(obj)
    obj.location = pos

collision = collection("Collision • toggle to inspect")
collision.hide_render = collision.hide_viewport = True
groups = [("d1_pier","Piers",-300,110),("d1_rail","Stair caps",-1280,52),
                                   ("d1_","Gateways",0,420)]
if meridian:
    groups = [("mer_", "Meridian", 0, 0)]
for prefix, title, x, spacing in groups:
    group = collection(title)
    names = [n for n in MODELS if n.startswith(prefix) and (prefix != "d1_" or not n.startswith(("d1_pier","d1_rail")))]
    for i,name in enumerate(names):
        entry = MODELS[name]
        k = Kit(name)
        entry["make"](k)
        obj, errors = finish(k, entry["sharp"])
        assert not errors, errors
        pos = (x,(i-(len(names)-1)/2)*spacing,0)
        if meridian:
            # Assemble the dial on its own axis. Stage the other pieces alongside.
            pos = (0,-650,630) if i<3 else (0,170+225*((i-3)%4),920-402*((i-3)//4))
        move(obj,group,pos)
        obj.asset_mark()
        hull = hull_object(k)
        if hull:
            move(hull,collision,pos)
            hull.display_type = "WIRE"
for area in bpy.context.screen.areas:
    if area.type == "VIEW_3D":
        space = area.spaces.active
        space.overlay.show_overlays = False
        space.shading.color_type = "TEXTURE"
        space.shading.show_cavity = True
        v = space.region_3d
        v.view_distance = 1690
        v.view_location = (-270,0,160)
        v.view_rotation = Vector((-1,.3,-.35)).to_track_quat("-Z","Y")
        if meridian:
            v.view_distance = 2060
            v.view_location = (0,-100,573)
            v.view_rotation = Vector((-1,.12,-.15)).to_track_quat("-Z","Y")
        v.view_perspective = "ORTHO"
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(output.resolve()),compress=True)
