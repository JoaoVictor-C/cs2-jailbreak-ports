"""Pictures of an area in under a minute, without CS2: the same code that builds the map, rendered by Blender (Cycles). CS2 looks a bit different (light, reflections), shapes, sizes and colors are the same.
    python projects/jb_miragem/look/preview.py AREA [VIEW ...] [--all] [--clay] [--size 960] [--out FILE.jpg] [--samples 40]
        AREA = name of areas/AREA.py. VIEWS there = {"name": (x, y, z, pitch, yaw)} or with a sixth number: field of view (90). The numbers are those of getpos in CS2: pitch down is positive, yaw 0 = east, 90 = north
        or on the spot: --at "x y z pitch yaw"        --all: the other areas as well (slower)        --clay: without materials        --box "x0 y0 z0 x1 y1 z1": another part of the map
    Prints problems, the number of meshes, models and triangles, and where the picture is. Only two run at the same time, the others wait."""
import glob, json, math, os, pickle, struct, subprocess, sys, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, ".."), os.path.join(HERE, "../../sky_islands/games"), os.path.join(HERE, "../../sky_islands/games/district2")]
sys.path.insert(0, os.path.join(HERE, "../../jb_hotel_cs2/design")); TEMP = os.environ["TEMP"]; OUT = os.path.join(TEMP, "miragem_look"); os.makedirs(OUT, exist_ok=True)
class Record:
    """listens to everything that goes into the map"""
    def __init__(self, g):
        self.meshes, self.points, self.phys = [], [], {}; self.g = g; b = g.b; m0, p0, t0 = b.mesh, b.point, b.text
        def mesh(faces, materials, physics="default", weld=.1, smooth=None): i = m0(faces, materials, physics, weld, smooth); self.meshes.append((faces, list(materials), smooth, i)); self.phys[i] = physics; return i
        def point(kv, pos, ang=(0, 0, 0)): i = p0(kv, pos, ang); self.points.append((dict(kv), tuple(pos), tuple(ang), i)); return i
        def text(message, pos, ang, px=.5, color="255 255 255 255"): i = t0(message, pos, ang, px, color); self.points.append((dict(classname="text", message=message, color=color, px=px), tuple(pos), tuple(ang), i)); return i
        b.mesh, b.point, b.text = mesh, point, text
    def scale(self, i): return struct.unpack("<3f", self.g.E[i]["a"]["scales"][1])[0]
def pack(R, box):
    """numbers for Blender: one list of corners for all flat things, one for all round ones"""
    lo, hi = box; res = {}
    for faces, mats, smooth, _ in R.meshes:
        if mats and all("tools" in m for m in mats): continue
        g = res.setdefault("smooth" if smooth is not None else "flat", dict(v=[], f=[], n=[], uv=[], m=[])); at = {}
        for n, pts, mi, *tx in faces:
            if "toolsnodraw" in mats[mi]: continue
            p = np.array(pts, float); nn = np.zeros(3)
            for a, b in zip(p, np.roll(p, -1, 0)): nn += np.cross(a, b)
            if nn.dot(np.array(n, float)) < 0: p = p[::-1]
            if tx and tx[0]: u, v, w, h = tx[0]; uv = np.stack(((p @ np.array(u[:3]) + u[3]) / w, -(p @ np.array(v[:3]) + v[3]) / h), 1)
            else: k = int(np.argmax(np.abs(nn))); uv = p[:, [[1, 2], [0, 2], [0, 1]][k]] / 128
            idx = []
            for q in p:
                key = tuple(np.round(q, 2))
                if key not in at: at[key] = len(g["v"]); g["v"].append(q)
                idx.append(at[key])
            g["f"] += idx; g["n"].append(len(idx)); g["uv"] += uv.tolist(); g["m"].append(mats[mi])
    names = sorted({m for g in res.values() for m in g["m"]}); num = {m: i for i, m in enumerate(names)}
    for g in res.values(): g.update(v=np.array(g["v"], "f4"), f=np.array(g["f"], "i4"), n=np.array(g["n"], "i4"), uv=np.array(g["uv"], "f4"), m=np.array([num[m] for m in g["m"]], "i4"))
    return names, res
def vmat(path):
    """what Blender needs to know of a material: ours from the .vmat, Valve's from the game"""
    from library import C; import re; f = f"{C}/{path}"
    if not os.path.exists(f): import valve_mesh; return dict(valve_mesh.material(path), name=path)
    t = open(f, encoding="utf8", errors="replace").read(); K = dict(re.findall(r'"([\w]+)"\s+"([^"]*)"', t)); get = lambda *w: next((K[a] for a in K for b in w if a.lower() in (b.lower(), b.lower().replace("texture", "texturelayer1"))), None); pic = lambda v: f"{C}/{v}" if v and not v.startswith("[") and os.path.exists(f"{C}/{v}") else None; num = lambda v, d: float(v.strip("[] ").split()[0]) if v and v.startswith("[") else d
    if K.get("Shader") == "csgo_glass.vfx": v = [float(x) for x in K["GlassTintColor"].strip("[] ").split()[:3]]; a = float(K["GlassMaskTranslucency"].strip("[] ").split()[0]); return dict(name=path, color=None, tint=v, rough=.05, metal=0, alpha=True, blend=True, alphav=min(.9, .1 + a + (1 - min(v)) * .6), glow=0)
    c, tr = get("TextureColor"), get("TextureTranslucency"); col = [float(x) for x in c.strip("[] ").split()[:3]] if c and c.startswith("[") else [1, 1, 1]
    return dict(name=path, color=pic(c), tint=col, normal=pic(get("TextureNormal")), roughmap=pic(get("TextureRoughness")), rough=num(get("TextureRoughness"), .6), metalmap=pic(get("TextureMetalness")), metal=num(get("TextureMetalness"), 1. if K.get("F_METALNESS_TEXTURE") == "1" else 0.), alphamap=pic(tr), alpha=bool(tr), blend=K.get("F_BLEND_MODE") == "1", alphav=num(tr, 1.), glow=float(K.get("g_flSelfIllumScale", 1)) if K.get("F_SELF_ILLUM") == "1" else 1.2 if "unlit" in K.get("Shader", "") else 0)
def obj(path):
    """one of our own models: [(points, uv, triangles, material)]"""
    from library import C; import re; t = open(f"{C}/{path}", encoding="utf8").read(); f = re.search(r'RenderMeshFile"[^}]*?filename = "([^"]+)"', t)[1]; remap = dict(re.findall(r'from = "([^"]+?)(?:\.vmat)?" to = "([^"]+)"', t)); key = os.path.join(OUT, path.replace("/", "_") + ".pkl"); src = f"{C}/{f}".replace(".fbx", ".obj"); remap = {n: re.sub(r"models/[a-z0-9_]+?__([a-z0-9_]+)\.vmat$", r"m_\1.vmat", m) for n, m in remap.items()}        # the game reads the .fbx (baked shadow), the .obj beside it has the same shape
    if os.path.exists(key) and os.path.getmtime(key) > max(os.path.getmtime(src), os.path.getmtime(f"{C}/{path}")): return pickle.load(open(key, "rb"))
    V, T, G, now = [], [], {}, None
    for l in open(src):
        w = l.split()
        if not w: continue
        if w[0] == "v": V.append([float(x) for x in w[1:4]])
        elif w[0] == "vt": T.append([float(x) for x in w[1:3]])
        elif w[0] == "usemtl": now = G.setdefault(w[1], [])
        elif w[0] == "f": now.append([tuple(int(i) if i else 0 for i in q.split("/")[:2]) for q in w[1:]])
    V = np.array(V, "f4"); V = V[:, [2, 0, 1]]; out = []
    for m, F in G.items():
        at = {}; tri = []
        for q in F:
            i = [at.setdefault(c, len(at)) for c in q]; tri += [(i[0], a, b) for a, b in zip(i[1:], i[2:])]
        K = list(at); out.append((V[[a - 1 for a, _ in K]], np.array([T[b - 1] if b else (0, 0) for _, b in K], "f4"), np.array(tri, "i4"), remap.get(m, m)))
    pickle.dump(out, open(key, "wb")); return out
def model(path):
    from library import C
    if os.path.exists(f"{C}/{path}"): return [(v, uv, t, m, False) for v, uv, t, m in obj(path)]
    import valve_mesh; return [(v, uv * (1, -1) + (0, 1), t, m, True) for v, uv, t, m in valve_mesh.model(path) or []]
def turn(name, n):
    """at most n at the same time: waits, then gives the lock file (delete it when done)"""
    while True:
        for s in range(n):
            L = os.path.join(OUT, f"lock_{name}{s}")
            try:
                if os.path.exists(L) and time.time() - os.path.getmtime(L) > 300: os.remove(L)
                os.close(os.open(L, os.O_CREAT | os.O_EXCL)); return L
            except OSError: pass
        time.sleep(1)
def seat():
    """this whole program takes one of 3 seats (a build of an area needs about 1 GB of memory), free again when it ends"""
    import atexit; L = turn("seat", 3); atexit.register(lambda: os.path.exists(L) and os.remove(L))
def main():
    seat()
    A = sys.argv[1:]; opt = {k: None for k in ("--at", "--size", "--out", "--box", "--samples", "--engine")}
    for k in opt:
        if k in A: i = A.index(k); opt[k] = A[i + 1]; del A[i:i + 2]
    flags = {a for a in A if a.startswith("--")}; A = [a for a in A if a not in flags]; area, names = A[0], A[1:]; t0 = time.time()
    import importlib, common, gray, house, kit; from common import Game; common.HERE = os.path.normpath(os.path.join(HERE, "..", "..")); g = Game("jb_miragem", "materials/skybox/sky_cbble_sunset.vmat"); R = Record(g); M = importlib.import_module("areas." + area) if os.path.exists(os.path.join(HERE, "areas", area + ".py")) else None
    box = [float(v) for v in opt["--box"].split()] if opt["--box"] else [*M.BOX[0], *M.BOX[1]]; box = (box[:3], box[3:]); k = house.build(g, gray, box, None if "--all" in flags else [area]); house.panes(k)
    V = dict(getattr(M, "VIEWS", {})); V = {n: V[n] for n in names} if names else V; V = {"at": tuple(float(v) for v in opt["--at"].split())} if opt["--at"] else V; mats, geo = pack(R, box); props, lights, texts, models, bad = [], [], [], {}, []
    for kv, pos, ang, i in R.points:
        c = kv["classname"]
        if c.startswith("prop_"):
            p = kv["model"]
            if p not in models:
                try: models[p] = model(p) or bad.append("no shape: " + p) or []
                except KeyError: bad.append("THIS MODEL DOES NOT EXIST: " + p); models[p] = []
                except Exception as e: bad.append(f"preview can not read {p}: {type(e).__name__} {str(e)[:60]}"); models[p] = []
            props.append((p, pos, ang, R.scale(i), [int(v) / 255 for v in kv["rendercolor"].split()]))
        elif c == "light_omni2": lights.append((pos, float(kv["brightness_lumens"]), [int(v) / 255 for v in kv["color"].split()], float(kv["range"])))
        elif c == "light_barn": lights.append((pos, float(kv["brightness_lumens"]), [int(v) / 255 for v in kv["color"].split()], float(kv["range"]), ang, 60.))
        elif c == "text": texts.append((kv["message"], pos, ang, [int(v) / 255 for v in kv["color"].split()], float(kv["px"]) * int(common.props(g.E, g.E[i])["font_size"][1])))
    use = sorted(set(mats) | {m for L in models.values() for *_, m, _ in L}); tri = sum(len(t) for p, *_ in props for _, _, t, *_ in models[p]); MAT = {m: vmat(m) for m in use}
    job = os.path.join(OUT, f"{area}_{os.getpid()}"); pickle.dump(dict(mats=mats, geo=geo, props=props, lights=lights, texts=texts, models=models, materials=MAT, views=V, out=job, clay="--clay" in flags, size=int(opt["--size"] or 960), samples=int(opt["--samples"] or 40), sun=house.SUN), open(job + ".pkl", "wb"))
    print(f"{len(R.meshes)} meshes, {sum(len(q['n']) for q in geo.values())} faces, {len(props)} models with {tri} triangles, {len(lights)} lamps | built in {time.time() - t0:.0f} s", k.counts); [print("PROBLEM", b) for b in bad]
    if not V: print("no views"); return
    while True:        # two at a time
        for s in (0, 1):
            L = os.path.join(OUT, f"lock{s}")
            try:
                if os.path.exists(L) and time.time() - os.path.getmtime(L) > 400: os.remove(L)
                os.close(os.open(L, os.O_CREAT | os.O_EXCL)); break
            except OSError: continue
        else: time.sleep(1.5); continue
        break
    try:
        b = sorted(glob.glob("C:/Program Files/Blender Foundation/Blender 5*/blender.exe"))[-1]; t1 = time.time(); r = subprocess.run([b, "-b", "--factory-startup", "--python-exit-code", "7", "-P", os.path.join(HERE, "preview_blender.py"), "--", job + ".pkl"], capture_output=True, text=True, errors="replace")
    finally: os.remove(L)
    if r.returncode: print((r.stdout + r.stderr)[-2500:]); sys.exit(1)
    from PIL import Image, ImageDraw; I = [(n, Image.open(f"{job}_{n}.png").convert("RGB")) for n in V]; c = 1 if len(I) == 1 else 2; w, h = I[0][1].size; S = Image.new("RGB", (c * w, (len(I) + c - 1) // c * h))
    for i, (n, im) in enumerate(I): S.paste(im, (i % c * w, i // c * h)); ImageDraw.Draw(S).text((i % c * w + 8, i // c * h + 6), n, fill=(255, 60, 40))
    out = opt["--out"] or os.path.join(OUT, area + ".jpg"); S.save(out, quality=88); [os.remove(f"{job}_{n}.png") for n in V]; os.remove(job + ".pkl"); print(f"rendered in {time.time() - t1:.0f} s >", out.replace("\\", "/"))
if __name__ == "__main__": main()
