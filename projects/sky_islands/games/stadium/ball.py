"""The football: our own model, made by numbers (12 golden and 20 white fields with dark seams). Size, mass and damping are the ones João liked in Electric Revamp: radius 11.1, mass 3, damping .15.   ball.make(content_folder)"""
import math, os
R = 11.1
MODELDOC = '<!-- kv3 encoding:text:version{e21c7f3c-8a33-41c5-9977-a76d3a32aa0d} format:modeldoc28:version{fb63b6ca-f435-4aa0-a2c7-c66ddc651dca} -->\n'
unit = lambda p: tuple(a / math.sqrt(sum(b * b for b in p)) for a in p); mix = lambda a, b, t: tuple(x + (y - x) * t for x, y in zip(a, b)); dot = lambda a, b: sum(x * y for x, y in zip(a, b)); cross = lambda a, b: (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def fields():
    """the 32 fields of a football: (corners counterclockwise seen from outside, material)"""
    p = (1 + math.sqrt(5)) / 2; ico = [unit(v) for a in (-1, 1) for b in (-p, p) for v in ((0, a, b), (a, b, 0), (b, 0, a))]; edge = min(math.dist(ico[0], q) for q in ico[1:]) * 1.01; near = {i: [j for j in range(12) if j != i and math.dist(ico[i], ico[j]) < edge] for i in range(12)}
    def around(c, pts): c = unit(c); u = unit(cross(c, (.3, .5, .81))); v = cross(c, u); return sorted(pts, key=lambda q: math.atan2(dot(q, v), dot(q, u)))
    out = [(around(ico[i], [mix(ico[i], ico[j], 1 / 3) for j in near[i]]), "gold") for i in range(12)]
    for i in range(12):
        for j in near[i]:
            for k in near[i]:
                if i < j < k and k in near[j]: out.append((around([a + b + c for a, b, c in zip(ico[i], ico[j], ico[k])], [mix(ico[a], ico[b], 1 / 3) for a, b in ((i, j), (j, i), (j, k), (k, j), (k, i), (i, k))]), "white"))
    assert len(out) == 32; return out
def mesh(fine=4, rings=(0, .35, .7, .92, 1)):
    parts = dict(white=([], []), gold=([], []), seam=([], []))
    for corners, mat in fields():
        n = len(corners); mid = tuple(sum(c[k] for c in corners) / n for k in range(3)); rim = [mix(corners[i], corners[(i + 1) % n], q / fine) for i in range(n) for q in range(fine)]; m = len(rim)
        for a, b in zip(rings, rings[1:]):
            V, F = parts["seam" if b == 1 else mat]; o = len(V); deep = lambda t: R - (.45 if t == 1 else 0)
            for t in (a, b): V += [(tuple(x * deep(t) for x in unit(mix(mid, q, t))), unit(mix(mid, q, t))) for q in rim]
            for i in range(m):
                j = (i + 1) % m
                if a: F.append((o + i, o + m + i, o + m + j)); F.append((o + i, o + m + j, o + j))
                else: F.append((o + i, o + m + i, o + m + j))
    return parts
def volley(e=.05, across=5, along=14):
    """the volleyball: six sides with three strips each, every side turned against its neighbours. White, with gold and blue in the middle"""
    parts = dict(white=([], []), gold=([], []), blue=([], []), seam=([], [])); warp = lambda t: math.tan(t * math.pi / 4)
    def line(a, b, n): return [a] + [a + e + (b - a - 2 * e) * i / (n - 2) for i in range(n - 1)] + [b]
    for axis in range(3):
        for s in (-1, 1):
            for k in range(3):
                us, vs = line(-1 + 2 * k / 3, -1 + 2 * (k + 1) / 3, across), line(-1, 1, along); mat = ("white", ("gold", "blue", "gold")[axis], "white")[k]
                def at(i, j):
                    q = [0, 0, 0]; q[axis] = s; q[(axis + 1) % 3] = warp(vs[j]); q[(axis + 2) % 3] = warp(us[i]); n = unit(q); r = R - (.45 if i in (0, len(us) - 1) or j in (0, len(vs) - 1) else 0); return tuple(x * r for x in n), n
                for i in range(len(us) - 1):
                    for j in range(len(vs) - 1):
                        V, F = parts["seam" if i in (0, len(us) - 2) or j in (0, len(vs) - 2) else mat]; o = len(V); V += [at(i, j), at(i + 1, j), at(i + 1, j + 1), at(i, j + 1)]; F += [(o, o + 1, o + 2), (o, o + 2, o + 3)] if s < 0 else [(o, o + 2, o + 1), (o, o + 3, o + 2)]
    return parts
def write_obj(parts, file):
    o = ["o ball"]; n = 1; tris = 0
    for mat, (V, F) in parts.items():
        for f in F: a, b, c = (V[i][0] for i in f); e = cross([y - x for x, y in zip(a, b)], [y - x for x, y in zip(a, c)]); assert dot(e, a) > 0, "a face of the ball looks inside"
        # obj is read with y up: written as y z x
        o += [f"usemtl {mat}"] + [f"v {p[1]:.4f} {p[2]:.4f} {p[0]:.4f}" for p, _ in V] + [f"vt {.5 + q[1] / 2:.4f} {.5 + q[2] / 2:.4f}" for _, q in V] + [f"vn {q[1]:.4f} {q[2]:.4f} {q[0]:.4f}" for _, q in V] + ["f " + " ".join(f"{i + n}/{i + n}/{i + n}" for i in f) for f in F]; n += len(V); tris += len(F)
    open(file, "w", newline="\n").write("\n".join(o) + "\n"); return tris
def make(out):
    parts = mesh()
    d = f"{out}/models/stadium"; os.makedirs(d, exist_ok=True); tris = write_obj(parts, d + "/ball.obj") + write_obj(volley(), d + "/volley.obj"); maps = ", ".join(f'{{ from = "{m}.vmat" to = "materials/sky_games/ball_{m}.vmat" }}' for m in parts)
    open(d + "/ball.vmdl", "w", newline="\n").write(MODELDOC + f"""{{
	rootNode =
	{{
		_class = "RootNode"
		children =
		[
			{{ _class = "MaterialGroupList" children = [ {{ _class = "DefaultMaterialGroup" remaps = [ {maps} ] use_global_default = false global_default_material = "" }} ] }},
			{{ _class = "RenderMeshList" children = [ {{ _class = "RenderMeshFile" name = "ball" filename = "models/stadium/ball.obj" import_scale = 1.0 }} ] }},
			{{ _class = "GameDataList" children = [ {{ _class = "GenericGameData" name = "" game_class = "prop_data" game_keys = {{ base = "Plastic.Small" allowstatic = false bakelighting = true health = 0.0 }} }} ] }},
			{{ _class = "PhysicsBodyMarkupList" children = [ {{ _class = "PhysicsBodyMarkup" target_body = "" mass_override = 3.0 inertia_scale = 1.0 linear_damping = 0.15 angular_damping = 1.0 linear_drag = 1.0 angular_drag = 1.0 use_mass_center_override = false mass_center_override = [ 0.0, 0.0, 0.0 ] }} ] }},
			{{ _class = "PhysicsShapeList" children = [ {{ _class = "PhysicsShapeSphere" parent_bone = "" surface_prop = "default" collision_tags = "" radius = {R} center = [ 0.0, 0.0, 0.0 ] name = "" }} ] }},
		]
	}}
}}
""")
    t = open(d + "/ball.vmdl").read().split("\n"); no = ("GameDataList", "PhysicsBodyMarkupList", "PhysicsShapeList"); t = [q for q in t if not any(k in q for k in no)]; t = [q.replace("ball.obj", "volley.obj").replace('{ from = "gold.vmat"', '{ from = "blue.vmat" to = "materials/sky_games/ball_blue.vmat" }, { from = "gold.vmat"') for q in t]       # the volleyball: the same ball without physics. A prop_dynamic with a physics model removes itself when the map loads (base.fgd), nobody saw the ball
    open(d + "/volley.vmdl", "w", newline="\n").write("\n".join(t)); return tris
if __name__ == "__main__": import sys; print(make(sys.argv[1]), "triangles")
