"""Runs INSIDE Blender (models_blender.py). What makes our furniture look made and not drawn, for ALL models at once (João, 2027-01-02: "the furniture and doors look kinda bad"):
  1. rounder: turned bodies, rings and pipes get as many sides as their size needs (kit.py says 16, a pot of 30 units then shows its corners)
  2. wood: the grain runs along every part (a leg upright, a rail sideways), before it ran sideways everywhere
  3. baked shadow: joints, gaps and the foot at the floor are dark. Our models get their light from probes, which knows no such shadow: everything looked like plastic.
     The shadow is one picture per model on a second UV set: csgo_complex with F_SECONDARY_UV (tested 2027-01-02: the compiler takes it, F_VERTEX_COLOR does nothing). OBJ has no second UV, so the game gets FBX, the .obj stays for preview.py and the checks."""
import math, os
import bmesh, bpy, numpy as np
from mathutils import Matrix, Vector
import kit
WOOD = ("walnut", "oak", "rosewood", "plank", "deck", "timber"); UPRIGHT = ("planks_old", "deck")        # photos whose boards stand
def sides(r, n): return n if n < 10 else max(n, min(56, 2 * round(math.pi / math.acos(max(.5, 1 - .018 / max(r, .05))) / 2)))        # never further than .018 units from the true circle
def bent(P):
    """how much a line turns at every inner point, in degrees"""
    D = [(b - a).normalized() if (b - a).length > 1e-6 else Vector((0, 0, 1)) for a, b in zip(P, P[1:])]; return [0] + [math.degrees(math.acos(max(-1, min(1, a.dot(b))))) for a, b in zip(D, D[1:])] + [0]
def profile(rows):
    """points between the points of a turned profile, where it is a curve. Real edges (more than 42 degrees) stay edges"""
    if len(rows) < 4: return rows
    P = [Vector((r, z, 0)) for r, z in rows]; B = bent(P); out = [rows[0]]; k = len(P)
    for i in range(k - 1):
        a, b = P[i], P[i + 1]; l = (b - a).length; sa, sb = 8 < B[i] < 42, 8 < B[i + 1] < 42
        if (sa or sb) and l > .5:
            ta = (b - P[i - 1]).normalized() if sa else (b - a) / l; tb = (P[i + 2] - a).normalized() if sb else (b - a) / l
            for t in ((.33, .67) if l < 3 else (.25, .5, .75)): q = a * (2 * t ** 3 - 3 * t * t + 1) + ta * l * (t ** 3 - 2 * t * t + t) + b * (3 * t * t - 2 * t ** 3) + tb * l * (t ** 3 - t * t); out.append((max(.01, q.x), q.y))
        out.append(rows[i + 1])
    return out
def fillet(path, rs):
    """a bent pipe has a round bend, not a fold"""
    P = [Vector(p) for p in path]; B = bent(P)
    if 4 <= len(P) <= 9 and max(B) < 40 and max(B) > 4:        # a curved leg, a spout: one line through the points
        out, R = [P[0]], [rs[0]]; T = [(P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]) / 2 for i in range(len(P))]
        for i in range(len(P) - 1):
            l = (P[i + 1] - P[i]).length; ta, tb = [T[j].normalized() * l if T[j].length > 1e-6 else T[j] for j in (i, i + 1)]
            for t in (.25, .5, .75, 1): out.append(P[i] * (2 * t ** 3 - 3 * t * t + 1) + ta * (t ** 3 - 2 * t * t + t) + P[i + 1] * (3 * t * t - 2 * t ** 3) + tb * (t ** 3 - t * t)); R.append(rs[i] + (rs[i + 1] - rs[i]) * t * t * (3 - 2 * t))
        return out, R
    out, R = [P[0]], [rs[0]]
    for i in range(1, len(P) - 1):
        a, b = P[i - 1] - P[i], P[i + 1] - P[i]; d = min(rs[i] * 2.2, a.length * .4, b.length * .4)
        if 24 < B[i] < 130 and d > .12:
            p, q = P[i] + a.normalized() * d, P[i] + b.normalized() * d
            for t in (0, .33, .67, 1): out.append(p * (1 - t) ** 2 + P[i] * 2 * t * (1 - t) + q * t * t); R.append(rs[i])
        else: out.append(P[i]); R.append(rs[i])
    return out + [P[-1]], R + [rs[-1]]
def curved(points, closed):
    """points between the points where a drawn line is a curve (it turns 7 to 42 degrees). Straight parts and real corners stay. The same for outlines and for the pipes along them, so they still fit"""
    P = [Vector((*p, 0)[:3]) for p in points]; k = len(P)
    if not 6 <= k <= 34: return None
    at = lambda i: P[i % k] if closed else P[max(0, min(k - 1, i))]; D = [(at(i + 1) - at(i)) for i in range(k)]
    def turn(i):
        if not closed and i in (0, k - 1): return 0
        a, b = D[(i - 1) % k], D[i % k]; return math.degrees(a.angle(b)) if a.length > 1e-5 and b.length > 1e-5 else 0
    B = [turn(i) for i in range(k)]; soft = [7 < b < 42 for b in B]
    if sum(soft) < 3: return None
    out = []
    for i in range(k if closed else k - 1):
        j = (i + 1) % k; a, b, l = P[i], P[j], D[i].length; out.append(a)
        if (soft[i] or soft[j]) and l > .25:
            d = D[i] / l; ta = (D[(i - 1) % k].normalized() + d).normalized() if soft[i] else d; tb = (d + D[j].normalized()).normalized() if soft[j] else d
            for t in ((.5,) if l < 1.5 or k > 24 else (.33, .67)): out.append(a * (2 * t ** 3 - 3 * t * t + 1) + ta * l * (t ** 3 - 2 * t * t + t) + b * (3 * t * t - 2 * t ** 3) + tb * l * (t ** 3 - t * t))
    return out if closed else out + [P[-1]]
class Fine(kit.Kit):
    def plate(self, outline, h, mat, bevel=0, at=(0, 0, 0), turn=(0, 0, 0), seg=1):
        L = curved(outline, True); return super().plate([(v.x, v.y) for v in L] if L else outline, h, mat, bevel, at, turn, seg)
    def lathe(self, rows, mat, n=16, at=(0, 0, 0), turn=(0, 0, 0), squash=1, a0=0): return super().lathe(profile(rows) if n >= 10 else rows, mat, sides(max(r for r, _ in rows), n), at, turn, squash, a0)
    def ball(self, at, r, mat, n=16, rows=8, turn=(0, 0, 0), size=(1, 1, 1)):
        plain = n < 8 or n < 16 and mat in ("lake_leaf", "lake_lilac", "hedge")        # so few sides are meant: coal, and the middle of a tree, which nobody sees behind its leaves
        m = n if plain else min(sides(r, max(n, 10)), 16 if r < 1 else 22 if r < 3 else 56) if n < 16 else sides(r, n); rows = rows if plain else max(rows, min(20, m // 2)); p = kit.Kit.lathe(self, [(r * math.sin(math.pi * i / rows) if 0 < i < rows else 0, -r * math.cos(math.pi * i / rows)) for i in range(rows + 1)], mat, m); p.size(*size).turn(*turn).move(*at); return p
    def ring(self, at, R, r, mat, n=24, m=8, turn=(0, 0, 0), flat=1): return super().ring(at, R, r, mat, sides(R, n), m if r < .4 or m < 6 else max(m, 10 if r < 1 else 14), turn, flat)
    def tube(self, path, r, mat, n=8, closed=False, at=(0, 0, 0), turn=(0, 0, 0)):
        rs = list(r) if isinstance(r, (list, tuple)) else [r] * len(path); big = max(rs)
        L = curved(path, closed) if n >= 6 and len(path) > 9 - 4 * closed and max(rs) - min(rs) < .01 else None
        if L: path, rs = [v[:] for v in L], [rs[0]] * len(L)
        elif not closed and n >= 6: path, rs = fillet(path, rs)
        return super().tube(path, rs, mat, n if n < 6 or big < .35 else max(n, 16 if big > 1.5 else 12 if big > .8 else 10), closed, at, turn)
    def blossom(self, at, r, mat, turn=(0, 0, 0)):
        """an open rose: a bud and two rings of cupped petals, about 500 triangles (before, flowers were balls)"""
        b = kit.Kit.ball(self, (0, 0, r * .12), r * .42, mat, 8, 5); P = [b]; lean = Matrix.Rotation(math.radians(turn[0]), 4, "X") @ Matrix.Rotation(math.radians(turn[1]), 4, "Y")
        for n, R, tip, size, a0 in ((5, .34, 24, .5, 0), (7, .62, 58, .62, 20)):
            for i in range(n): q = kit.Kit.ball(self, (0, 0, 0), r, mat, 7, 4); q.size(size * .95, .13, size).turn(-tip).move(0, r * R, r * (.1 if n == 5 else -.06)).turn(z=a0 + 360 * i / n); P.append(q)
        for q in P: q.turn(*turn).move(*at)
def finish(K, sharp):
    """kit.finish, then the wood is turned. The order of the faces is the order of the parts, that is how we find them again"""
    todo = []
    for p in K.parts:
        mat = p.mat
        if any(w in mat for w in WOOD) and mat in kit.TEXTURED:
            bm = p.bm.copy(); bmesh.ops.dissolve_degenerate(bm, dist=.002, edges=bm.edges[:]); c = np.array([v.co[:] for v in bm.verts]); long = int(np.argmax(np.ptp(c, 0))); R = p.m.to_3x3(); ax = [(R @ Vector([float(i == a) for i in range(3)])).normalized() for a in (long, (long + 1) % 3, (long + 2) % 3)]; todo.append((len(bm.faces), ax, mat)); bm.free()
        else: bm = p.bm.copy(); bmesh.ops.dissolve_degenerate(bm, dist=.002, edges=bm.edges[:]); todo.append((len(bm.faces), None, mat)); bm.free()
    o, bad = kit.finish(K, sharp); me = o.data
    if sum(t[0] for t in todo) != len(me.polygons): print("PROBLEM", K.name, "faces", sum(t[0] for t in todo), len(me.polygons), "the grain stays as it was"); return o, bad
    uv = me.uv_layers[0].data; i = 0
    for k, (n, ax, mat) in enumerate(todo):
        if ax:
            t = kit.TILE.get(mat, 64)
            for f in me.polygons[i:i + n]:
                d = [abs(f.normal.dot(a)) for a in ax]; a = 0 if d[0] > .85 else 1 if d[1] >= d[2] else 2; u, v = ((ax[1], ax[2]) if a == 0 else (ax[0], ax[2]) if a == 1 else (ax[0], ax[1])); s = .35 if a == 0 else 1        # the end of a board: short grain
                for l in f.loop_indices: c = me.vertices[me.loops[l].vertex_index].co; q = (c.dot(u) / t * s + k * .37, c.dot(v) / t + k * .21); uv[l].uv = q[::-1] if mat in UPRIGHT else q
        i += n
    return o, bad
def gpu():
    s = bpy.context.scene; s.render.engine = "CYCLES"; p = bpy.context.preferences.addons["cycles"].preferences
    for kind in ("OPTIX", "CUDA"):
        try: p.compute_device_type = kind; p.get_devices(); [setattr(d, "use", d.type != "CPU") for d in p.devices]; s.cycles.device = "GPU"; return
        except Exception: continue
    s.cycles.device = "CPU"
CLOCK = {}
def tick(n, t): import time; CLOCK[n] = CLOCK.get(n, 0) + time.time() - t; return time.time()
def shade(o, path, samples=40):
    """second UV set and the baked shadow"""
    import time; t_ = time.time(); me = o.data; c = np.array([v.co[:] for v in me.vertices]); lo, hi = c.min(0), c.max(0); size = float(max(hi - lo)); px = 1024 if size > 120 else 512 if size > 14 else 256
    me.uv_layers.new(name="AO"); me.uv_layers.active = me.uv_layers["AO"]; bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=2.5 / px, area_weight=0., correct_aspect=True, scale_to_bounds=False); bpy.ops.object.mode_set(mode="OBJECT")
    t_ = tick("unwrap", t_); gpu(); t_ = tick("gpu", t_); s = bpy.context.scene; s.cycles.samples = samples; w = s.world or bpy.data.worlds.new("w"); s.world = w; w.light_settings.distance = min(11, max(2.5, size * .16)); walls = []        # only joints and feet: the light of the map knows the big shadows already, white cloth got gray
    def wall(m): q = bpy.data.meshes.new("wall"); q.from_pydata([m @ Vector(v) for v in ((-900, -900, 0), (900, -900, 0), (900, 900, 0), (-900, 900, 0))], [], [(0, 1, 2, 3)]); b = bpy.data.objects.new("wall", q); s.collection.objects.link(b); walls.append(b)
    if -1 < lo[2] < 1.5 and size > 8: wall(Matrix.Translation((0, 0, lo[2] - .03)))        # stands on the floor
    if -1.6 < lo[0] < .7 and hi[1] - lo[1] > 3: wall(Matrix.Translation((lo[0] - .03, 0, 0)) @ Matrix.Rotation(math.pi / 2, 4, "Y"))        # its back at the wall
    im = bpy.data.images.new("ao", px, px, float_buffer=True, is_data=True); im.generated_color = (1, 1, 1, 1); im.pixels.foreach_set(np.ones(px * px * 4, "f4")); N = []
    for m in me.materials: m.use_nodes = True; T = m.node_tree; i = T.nodes.new("ShaderNodeTexImage"); i.image = im; [setattr(q, "select", False) for q in T.nodes]; i.select = True; T.nodes.active = i; N.append((T, i))
    s.cycles.use_denoising = False; s.render.bake.margin = 6; s.render.bake.use_clear = False;        # white first: a face thinner than a pixel gets none, and was a black dash
    bpy.ops.object.bake(type="AO"); t_ = tick("bake", t_); a = np.array(im.pixels[:], "f4").reshape(px, px, 4)[..., 0]; [T.nodes.remove(i) for T, i in N]; [bpy.data.objects.remove(b) for b in walls]
    a = np.clip(a, 0, 1); near = np.stack([np.roll(a, (i, j), (0, 1)) for i in (-5, 0, 5) for j in (-5, 0, 5) if i or j]); mid = np.median(near, 0); a = np.where((a < .2) & (mid > .5), mid, a)        # two skins of a thin cloth that touch: black specks
    a = (a * 4 + np.roll(a, 1, 0) + np.roll(a, -1, 0) + np.roll(a, 1, 1) + np.roll(a, -1, 1)) / 8; a = .25 + .75 * a ** .65; out = bpy.data.images.new("out", px, px, is_data=True); q = np.ones((px, px, 4), "f4"); q[..., :3] = a[..., None]; out.pixels.foreach_set(q.ravel()); out.filepath_raw = path; out.file_format = "PNG"; os.makedirs(os.path.dirname(path), exist_ok=True); out.save()
    me.uv_layers.active = me.uv_layers[0]; me.uv_layers[0].active_render = True; tick("save", t_)
def fbx(o, path):
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o; m = TURN; o.data.transform(m)
    bpy.ops.export_scene.fbx(filepath=path, use_selection=True, object_types={"MESH"}, apply_scale_options="FBX_SCALE_ALL", bake_space_transform=True, axis_forward="X", axis_up="Z", mesh_smooth_type="OFF", use_triangles=True, add_leaf_bones=False, bake_anim=False, path_mode="STRIP"); o.data.transform(m.inverted())
TURN = Matrix.Rotation(-math.pi / 2, 4, "Z")        # CS2 turns an FBX by 90 degrees (measured with check_models.py)
def dress(o, path):
    """the baked shadow in the picture too, as CS2 shows it"""
    im = bpy.data.images.load(path); im.colorspace_settings.name = "Non-Color"
    for m in o.data.materials:
        T = m.node_tree; b = T.nodes.get("Principled BSDF"); l = b and b.inputs["Base Color"].links
        if not l or b.inputs["Emission Strength"].default_value > 0 and b.inputs["Emission Color"].links: continue
        u = T.nodes.new("ShaderNodeUVMap"); u.uv_map = "AO"; i = T.nodes.new("ShaderNodeTexImage"); i.image = im; x = T.nodes.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; x.inputs[0].default_value = 1; src = l[0].from_socket; T.links.new(u.outputs[0], i.inputs[0]); T.links.new(src, x.inputs[6]); T.links.new(i.outputs[0], x.inputs[7]); T.links.new(x.outputs[2], b.inputs["Base Color"])
