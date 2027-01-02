"""The pieces nobody can download: what makes this house a hotel. Runs INSIDE Blender, started by hero_build.py. Same kit as our other models (../../sky_islands/games/models/kit.py), other materials.
Rules: round every edge that a hand would touch, nothing thinner than .25, parts are joined the way a carpenter joins them, no two things in a row exactly the same."""
import json, math, os, sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../sky_islands/games/models"), os.path.dirname(os.path.abspath(__file__))]
import bpy, kit; from kit import *
HOTEL = dict(walnut=40, brass=24, leather=48, felt=40, paper=20, page=17, iron=40, shade=16, bulb=16, linen=30, green=40); kit.TEXTURED = tuple(HOTEL); kit.TILE = HOTEL
def panel(k, at, w, h, mat="walnut", d=1.2):
    """a raised field in a frame, looks to +x. at = lower middle"""
    x, y, z = at; f = 3.2; k.box((x + .3, y, z + h / 2), (.8, w - .4, h - .4), mat)
    for s in (-1, 1): k.box((x + d / 2, y + s * (w - f) / 2, z + h / 2), (d, f, h), mat, .28); k.box((x + d / 2 - .06, y, z + h / 2 + s * (h - f) / 2), (d - .12, w - 2 * f - .05, f), mat, .28)
    k.loft([[(x + q, y + a * (w / 2 - f - e), z + h / 2 + b * (h / 2 - f - e)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for q, e in ((.5, .8), (.75, .8), (1.25, 2.6), (1.3, 2.8))], mat)
@model("desk", sharp=40)
def desk(k):
    """reception desk, 176 long, guest side = +x. Shelf for the guest 46 high, work top behind it 31"""
    L = 176; k.box((0, 0, 2.5), (29, L - 3, 5), "walnut", .3); k.box((0, 0, 24), (27, L - 6, 38), "walnut", .2)
    for i, w in enumerate((36, 30, 34, 30, 36)): y = (-65, -32, 0, 32, 65)[i]; panel(k, (13.4, y, 6.2), w - 3.6, 32)
    for y in (-85.4, -48.5, -17, 17, 48.5, 85.4):        # pilasters between the fields
        k.box((14.6, y, 23), (2.6, 3.8, 34), "walnut", .5); k.box((14.9, y, 7.2), (3.4, 4.8, 4), "walnut", .4); k.box((14.9, y, 38.9), (3.4, 4.8, 2.4), "walnut", .5)
    for s in (-1, 1): 
        n = len(k.parts); panel(k, (0, 0, 6.2), 23, 32); [p.turn(z=90 * s).move(0, s * 84.6, 0) for p in k.parts[n:]]
    k.box((0, 0, 41.6), (30.5, L - 1, 3), "walnut", .7); k.box((3.5, 0, 44.6), (26.5, L + 5, 3), "walnut", .9, 3); k.box((3.5, 0, 46.25), (20, L - 4, .4), "leather", .12); k.box((-12.4, 0, 45.6), (3, L - 1, 5), "walnut", .5)
    for s in (-1, 1): k.box((3.5 + s * 10.4, 0, 46.25), (.6, L - 3, .5), "brass", .1); k.box((3.5, s * (L / 2 - 1.8), 46.25), (20.2, .6, .5), "brass", .1)
    k.tube([(20, -L / 2 + 5, 7.5), (20, L / 2 - 5, 7.5)], .95, "brass", 12)        # the rail for tired feet
    for y in (-82, -41, 0, 41, 82): k.tube([(20, y, 7.5), (17.4, y, 6.6), (14.6, y, 5.9)], .55, "brass", 8); k.ball((20, y, 7.5), 1.35, "brass", 14, 8)
    k.hull_box((1, 0, 23), (32, L, 46))
@model("keyrack", sharp=38)
def keyrack(k):
    """board of keys and letters behind the desk, 148 x 78, looks to +x, its back on the wall, origin = lower middle"""
    R = k.R; W, H, D, nx, nz = 148, 62, 9, 10, 5; cw, ch = (W - 6) / nx, H / nz; k.box((.5, 0, H / 2 + 4), (1, W - 2, H + 2), "walnut", .1)
    for s in (-1, 1): k.box((D / 2, s * (W / 2 - 1.5), H / 2 + 4), (D + 1, 3, H + 2), "walnut", .35)
    for i in range(1, nx): k.box((D / 2, -W / 2 + 3 + i * cw, H / 2 + 4), (D - .6, .8, H), "walnut", .15)
    for j in range(nz + 1): k.box((D / 2 + .3, 0, 4 + j * ch), (D - .4, W - 5, 1), "walnut", .2)
    k.box((D / 2 + .6, 0, 2), (D + 2.2, W + 3, 4), "walnut", .6); k.box((D / 2 + .5, 0, H + 7.5), (D + 2, W + 2, 4.5), "walnut", .5); k.box((D / 2 + 1, 0, H + 10.6), (D + 4, W + 6, 2), "walnut", .8, 3); k.box((D / 2 + 1.2, 0, H + 7.5), (D + 1.2, 40, 3), "green", .2)
    for j in range(nz):
        for i in range(nx):
            y, z = -W / 2 + 3 + (i + .5) * cw, 4.5 + j * ch; k.box((D + .1, y, z + .1), (.35, 2.6, 1.3), "brass", .12); what = R.random()
            k.tube([(1, y + cw * .22, z + 9.4), (2.6, y + cw * .22, z + 9.2), (3.1, y + cw * .22, z + 9.8)], .22, "brass", 6)
            if what < .58:        # the guest is out: key with its heavy tag
                a = R.uniform(-9, 9); q = (2.7, y + cw * .22, z + 9); n = len(k.parts); k.ring((0, 0, -.9), .85, .17, "brass", 12, 6, (90, 0, 90)); k.box((0, 0, -3.3), (.3, .55, 3.4), "brass", .1); k.box((0, .55, -4.5), (.28, .8, .9), "brass", .08); k.lathe([(.01, -8.2), (1.05, -7.9), (1.2, -6.2), (.8, -4.9), (.01, -4.7)], "brass", 12, (.9, -.5, 0)); [p.turn(a, 0, 0).move(*q) for p in k.parts[n:]]
            if R.random() < .34:       # letters, leaning
                for e in range(R.choice((1, 1, 2, 3))): k.box((4.2 + .5 * e, y - cw * .16 + R.uniform(-.8, .8), z + 3.5), (.16, 7.2 + R.uniform(-1, .6), 4.8 + R.uniform(-.6, 1.4)), "paper", turn=(R.uniform(-4, 4), -14 - 3 * e, 0))
@model("bell", sharp=35)
def bell(k):
    k.cyl((0, 0, 0), 1.95, .55, "walnut", 28, .15); k.lathe([(1.7, .6), (1.72, .8), (1.6, 1.25), (1.28, 1.75), (.75, 2.08), (.28, 2.16)], "brass", 32); k.cyl((0, 0, 2.1), .16, .5, "brass", 10); k.ball((0, 0, 2.68), .34, "brass", 14, 8, size=(1, 1, .7))
@model("ledger", sharp=40)
def ledger(k):
    """open guest book, the reader stands at -x"""
    k.box((0, 0, .22), (11.6, 18, .35), "leather", .1)
    for s in (-1, 1):
        top = [(0, .55), (.6, 1.25), (1.8, 1.55), (4, 1.35), (8.3, .95)]; rows = [[(x, s * y, z) for x in (-5.4, 5.4)] for y, z in top]; k.loft([[rows[i][0], rows[i][1], (5.4, s * top[i][0], .42), (-5.4, s * top[i][0], .42)] for i in range(5)], "page", turn=(0, 0, 0))
    k.tube([(-3, 2, 1.75), (2.6, 5.4, 1.5)], [.1, .2], "walnut", 8); k.cyl((6.6, -11.2, 0), 1.25, 1.5, "green", 16, .3); k.cyl((6.6, -11.2, 1.5), .5, .5, "brass", 12, .1)
@model("lamp_desk", sharp=38)
def lamp_desk(k):
    """banker's lamp, green glass, pull chain"""
    k.lathe([(3.6, 0), (3.7, .35), (3.2, .8), (1.5, 1.15), (.8, 1.8), (.55, 2.6)], "brass", 28); k.cyl((0, 0, 2.5), .36, 9.5, "brass", 12); k.ball((0, 0, 7), .75, "brass", 16, 8, size=(1, 1, .6)); k.tube([(0, 0, 11.6), (0, 0, 12.6), (-.2, 0, 13.4), (-1, 0, 13.9)], .32, "brass", 8)
    A = [math.radians(a) for a in range(-16, 197, 10)]; out = [(2.9 * math.cos(a), 2.5 * math.sin(a)) for a in A]; inn = [(2.55 * math.cos(a), 2.15 * math.sin(a)) for a in A]; n = len(A)
    k.loft([[(x, y, z) for x, z in out + inn[::-1]] for y in (-5.4, 5.4)], "shade", (.4, 0, 11.3)); k.cyl((.4, -4.4, 12), .55, 8.8, "bulb", 10, turn=(-90, 0, 0)); [k.ball((.4, s * 5.5, 12.6), .5, "brass", 12, 6) for s in (-1, 1)]
    k.tube([(2.1, 2.2, 11.4), (2.15, 2.25, 8.9)], .07, "brass", 5); k.ball((2.15, 2.25, 8.8), .22, "brass", 8, 5)
@model("sconce", sharp=38)
def sconce(k):
    """wall lamp with two linen shades, looks to +x, origin on the wall at its plate"""
    k.lathe([(2.6, 0), (2.6, .35), (2.1, .8), (.9, 1.1), (.6, 1.9)], "brass", 24, turn=(0, 90, 0), squash=1.0); k.lathe([(.01, -5.2), (.5, -4.7), (.3, -4.1), (.75, -3), (.55, -1)], "brass", 14, (1, 0, 0))
    for s in (-1, 1):
        P = curve([(1.4, 0, -.2), (3.2, s * 1.9, -2.6), (4.6, s * 4.6, -2.4), (5, s * 5.6, .2), (5, s * 5.6, 2.2)], 14); k.tube(P, .34, "brass", 8); k.lathe([(.3, 2), (1.25, 2.3), (1.35, 2.6), (.5, 2.75), (.42, 4.6)], "brass", 16, (5, s * 5.6, 0))
        k.lathe([(2.9, 4.2), (1.75, 9), (1.6, 9), (2.75, 4.2)], "linen", 24, (5, s * 5.6, 0)) if False else k.loft([[(5 + r * math.cos(a), s * 5.6 + r * math.sin(a), z) for r, z in ((3, 4.2), (1.8, 9), (1.66, 9), (2.86, 4.2))] for a in [2 * math.pi * i / 24 for i in range(24)]], "linen", closed=True); k.ball((5, s * 5.6, 6), .8, "bulb", 10, 6)
@model("radiator", sharp=40)
def radiator(k):
    """cast iron under the window, 12 ribs, looks to +x, back at 0"""
    for i in range(12):
        y = (i - 5.5) * 3.5
        for x in (3.2, 6.2): k.box((x, y, 16.2), (2.1, 2.2, 23), "iron", .85, 3)
        for z in (4.4, 28): k.box((4.7, y, z), (5.6, 2.9, 4), "iron", 1.2, 3)
        if i < 11: k.tube([(4.7, y, 4.4), (4.7, y + 3.5, 4.4)], 1.1, "iron", 10); k.tube([(4.7, y, 28), (4.7, y + 3.5, 28)], 1.1, "iron", 10)
    for y in (-19.2, 19.2): [k.box((x, y, 1.5), (1.5, 2, 3.2), "iron", .5) for x in (2.8, 6.6)]
    k.tube([(4.7, 20.6, 4.4), (4.7, 24.2, 4.4), (4.7, 24.8, 3.6), (4.7, 24.8, 0)], .7, "iron", 10); k.cyl((4.7, 22.6, 4.9), .5, 1.6, "brass", 10); k.cyl((4.7, 22.6, 6.5), 1.2, .8, "walnut", 14, .2); k.hull_box((4.7, 0, 15), (7, 43, 30))
@model("planter", sharp=40)
def planter(k):
    """brass tub for the palm, earth inside"""
    k.lathe([(8.2, 0), (8.6, .5), (9.6, 7), (10.3, 15), (10.8, 15.8), (10.9, 16.6), (10.3, 16.8), (9.9, 16.3), (9.8, 14.4), (.01, 14.6)], "brass", 32)
    k.cyl((0, 0, 14), 9.85, 1.1, "walnut", 32, .2)        # the earth
    for s in (-1, 1): k.ring((0, s * 10.7, 11), 2, .35, "brass", 18, 8, (0, 90, 0))
    k.hull_cyl((0, 0, 0), 10, 17)
@model("door", sharp=40)
def door(k):
    """one leaf of a double door, 34 x 112, both sides the same, hinge at the origin, the leaf goes to +y. Brass plate against shoes, long handle"""
    W, H = 33.8, 111.6; k.box((0, W / 2, H / 2), (1.6, W, H), "walnut", .1)
    for s in (0, 180):
        for z, h in ((9, 30), (41.5, 30), (74, 34)): n = len(k.parts); panel(k, (0, 0, z), W - 1, h); [p.move(.3, 0, 0).turn(z=s).move(0, W / 2, 0) for p in k.parts[n:]]
        x = 1 if s == 0 else -1; k.box((x * .95, W / 2, 4.6), (.5, W - 1, 8), "brass", .12); k.box((x * 1.75, W - 2.6, 42), (.4, 2.3, 15), "brass", .15); k.tube([(x * 1.9, W - 2.6, 36.5), (x * 3.6, W - 2.6, 37.5), (x * 3.9, W - 2.6, 42), (x * 3.6, W - 2.6, 46.5), (x * 1.9, W - 2.6, 47.5)], .42, "brass", 10)
    for z in (14, 56, 98): k.cyl((1.2, .1, z - 3), .5, 6, "brass", 10, .1)
    k.hull_box((0, W / 2, H / 2), (3, W, H))
if __name__ == "__main__":
    src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "library_blender.py"), encoding="utf8").read(); C, L, only = sys.argv[sys.argv.index("--") + 1:]; OUT = f"{C}/models/hotel"; sys.argv = ["x", "--", "-", C, L]; exec(src[:src.index("for name, (budget")], globals()); todo = json.load(open(f"{L}/hero_mats.json")); rep = {}
    for name, q in MODELS.items():
        if only != "all" and name not in only.split(","): continue
        bpy.ops.wm.read_factory_settings(use_empty=True); cam = stage(); K = Kit(name, 5); q["make"](K)
        for n in HOTEL:
            m = bpy.data.materials.new("m_" + n); m.use_nodes = True; T = m.node_tree; b = T.nodes["Principled BSDF"]; s = todo[n]
            i = T.nodes.new("ShaderNodeTexImage"); i.image = bpy.data.images.load(s["color"]); T.links.new(i.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = s["rough"]; b.inputs["Metallic"].default_value = s["metal"]
            if s["glow"]: T.links.new(i.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 1.5
        o, bad = finish(K, q["sharp"]); [print("PROBLEM", p) for p in bad]; k = "h_" + name; picture(cam, o, f"{L}/{k}.png")
        for m in o.data.materials: m.name = "hm_" + m.name[2:]
        export(o, f"{OUT}/{k}.obj"); h = hull_object(K) if K.hulls and not bpy.data.materials.new("m_paint") is None else None
        if h: export(h, f"{OUT}/{k}_phys.obj")
        remap = ", ".join(f'{{ from = "hm_{m.name[3:]}.vmat" to = "materials/hotel/{todo[m.name[3:]]["vmat"]}.vmat" }}' for m in o.data.materials); ph = f'   {{ _class = "PhysicsShapeList" children = [ {{ _class = "PhysicsHullFile" name = "phys" surface_prop = "wood" collision_prop = "default" filename = "models/hotel/{k}_phys.obj" import_scale = 1.0 faceMergeAngle = 5.0 import_mode = "HullPerElement" optimization_algorithm = "QEM" }} ] }},\n' if h else ""
        open(f"{OUT}/{k}.vmdl", "w", newline="\n").write(HEAD + f'{{\n rootNode =\n {{\n  _class = "RootNode"\n  children =\n  [\n   {{ _class = "MaterialGroupList" children = [ {{ _class = "DefaultMaterialGroup" remaps = [ {remap} ] use_global_default = false global_default_material = "" }} ] }},\n   {{ _class = "RenderMeshList" children = [ {{ _class = "RenderMeshFile" name = "body" filename = "models/hotel/{k}.obj" import_scale = 1.0 }} ] }},\n{ph}  ]\n }}\n}}\n')
        lo, hi = [[round(f(v.co[a] for v in o.data.vertices), 2) for a in range(3)] for f in (min, max)]; rep[name] = dict(model=f"models/hotel/{k}.vmdl", tris=sum(len(p.vertices) - 2 for p in o.data.polygons), lo=lo, hi=hi, hulls=len(K.hulls)); print("LIB", name, rep[name]["tris"], "triangles", lo, hi, flush=True)
    json.dump(rep, open(f"{L}/hero.json", "w"))
