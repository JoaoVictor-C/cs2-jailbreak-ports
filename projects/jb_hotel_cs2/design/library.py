"""Artist made furniture into CS2: download (once) > Blender (size, direction, fewer triangles, collision) > materials > compile > contact sheet.
    python projects/jb_hotel_cs2/design/library.py [NAME ...]        CS2 may be open with another addon. Files: work/polyhaven (not in git)"""
import concurrent.futures as cf, glob, hashlib, json, os, subprocess, sys, urllib.request
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.normpath(os.path.join(HERE, "../../..")); sys.path.insert(0, HERE); from library_list import MODELS, TEXTURES
CACHE = os.path.join(ROOT, "work", "polyhaven"); U = "C:/Program Files (x86)/Steam/steamapps/common/Counter-Strike Global Offensive"; C = f"{U}/content/csgo_addons/jail_sky_games"; RC = f"{U}/game/bin/win64/resourcecompiler.exe"
AGENT = {"User-Agent": "map-texture-fetch/1.0 (small offline asset downloader)"}        # the API asks for a name of its own. Nothing personal in it
def web(url): return urllib.request.urlopen(urllib.request.Request(url, headers=AGENT), timeout=120).read()
def get(q, path):
    if not os.path.exists(path) or hashlib.md5(open(path, "rb").read()).hexdigest() != q["md5"]:
        d = web(q["url"]); assert hashlib.md5(d).hexdigest() == q["md5"], path; os.makedirs(os.path.dirname(path), exist_ok=True); open(path, "wb").write(d)
def fetch(name, size, kind):
    d = f"{CACHE}/{name}"; info = f"{d}/files.json"
    if not os.path.exists(info): os.makedirs(d, exist_ok=True); open(info, "wb").write(web(f"https://api.polyhaven.com/files/{name}"))
    F = json.load(open(info))
    if kind == "model": g = F["gltf"][size]["gltf"]; get(g, f"{d}/{name}.gltf"); [get(q, f"{d}/{p}") for p, q in g["include"].items()]
    else: [get(F[k][size]["jpg"], f"{d}/{t}.jpg") for k, t in (("Diffuse", "diff"), ("nor_gl", "nor_gl"), ("arm", "arm"))]
    return name
def save(im, path):
    os.makedirs(os.path.dirname(path), exist_ok=True); s = tuple(2 ** round(np.log2(v)) for v in im.size); im = im.resize(s, 3) if im.size != s else im        # other sizes than 512, 1024, 2048: the compiler stops ("GenerateMips")
    old = Image.open(path) if os.path.exists(path) else None
    if old is None or old.size != im.size or old.tobytes() != im.tobytes(): im.save(path)        # the same picture again would be compiled again
def material(out, color, normal, arm, shader="csgo_complex.vfx", tint=None, rough=(1, 0), metal=True, alpha=None, glow=False, surface="default"):
    """out = materials/hotel/NAME. normal maps of Poly Haven point up in green (OpenGL), Source 2 wants down. arm = shadow, roughness, metal in one picture"""
    p = f"{C}/{out}"; c = Image.open(color).convert("RGB"); n = np.array(Image.open(normal).convert("RGB")); n[..., 1] = 255 - n[..., 1]; a = np.array(Image.open(arm).convert("RGB")).astype("f4")
    if tint is not None: c = Image.fromarray(np.clip(np.array(c) * np.array(tint), 0, 255).astype("u1"))
    save(c, p + "_color.png"); save(Image.fromarray(n), p + "_normal.png"); save(Image.fromarray(a[..., 0].astype("u1")), p + "_ao.png"); save(Image.fromarray(np.clip(a[..., 1] * rough[0] + 255 * rough[1], 0, 255).astype("u1")), p + "_rough.png")
    L = "Layer1" if "lightmapped" in shader else ""; t = f'"Layer0"\n{{\n\t"Shader"\t\t"{shader}"\n\t"Texture{L}Color"\t\t"{out}_color.png"\n\t"Texture{L}Normal"\t\t"{out}_normal.png"\n\t"Texture{L}Roughness"\t\t"{out}_rough.png"\n\t"Texture{L}AmbientOcclusion"\t\t"{out}_ao.png"\n'
    if metal and a[..., 2].max() > 40: save(Image.fromarray(a[..., 2].astype("u1")), p + "_metal.png"); t += f'\t"F_METALNESS_TEXTURE"\t\t"1"\n\t"Texture{L}Metalness"\t\t"{out}_metal.png"\n'
    if glow:        # white cloth and glass of a lamp shine, the brass does not
        q = np.array(c).astype("f4"); w = np.clip((q.min(2) - 165) / 25, 0, 1); save(Image.fromarray((w * 255).astype("u1")), p + "_glow.png"); save(Image.fromarray(np.clip(q * (1 - w[..., None]) + np.array((255, 214, 158)) * w[..., None] * q / 235, 0, 255).astype("u1")), p + "_color.png"); t += f'\t"F_SELF_ILLUM"\t\t"1"\n\t"TextureSelfIllumMask"\t\t"{out}_glow.png"\n\t"g_flSelfIllumScale"\t\t"{glow}"\n'
    im = Image.open(alpha) if alpha else None; seen = im.getchannel("A") if im is not None and "A" in im.getbands() else None
    if seen is not None and np.array(seen).min() < 128: save(seen, p + "_trans.png"); t += f'\t"F_ALPHA_TEST"\t\t"1"\n\t"F_RENDER_BACKFACES"\t\t"1"\n\t"TextureTranslucency"\t\t"{out}_trans.png"\n'
    open(p + ".vmat", "w", newline="\n").write(t + f'\t"SystemAttributes"\n\t{{\n\t\t"PhysicsSurfaceProperties"\t\t"{surface}"\n\t}}\n}}\n')
def main(only):
    names = [n for n in MODELS if not only or n in only]; tex = [n for n in TEXTURES if not only or n in only]
    with cf.ThreadPoolExecutor(6) as p: done = list(p.map(lambda q: fetch(*q), [(n, MODELS[n][1], "model") for n in names] + [(n, TEXTURES[n], "texture") for n in tex]))
    print("files of", len(done), "things are here", flush=True); L = os.path.join(os.environ["TEMP"], "hotel_library"); os.makedirs(L, exist_ok=True)
    for n in tex: material(f"materials/hotel/{n.lower()}", *[f"{CACHE}/{n}/{t}.jpg" for t in ("diff", "nor_gl", "arm")], shader="csgo_lightmappedgeneric.vfx", metal=False)
    if names:
        b = sorted(glob.glob("C:/Program Files/Blender Foundation/Blender 5*/blender.exe"))[-1]; json.dump({n: MODELS[n] for n in names}, open(f"{L}/todo.json", "w"))
        r = subprocess.run([b, "-b", "--factory-startup", "--python-exit-code", "7", "-P", f"{HERE}/library_blender.py", "--", CACHE, C, L], capture_output=True, text=True, errors="replace"); print("\n".join(l for l in r.stdout.splitlines() if l.startswith(("LIB", "PROBLEM")))); 
        if r.returncode: sys.exit((r.stdout + r.stderr)[-3000:])
        rep = json.load(open(f"{L}/report.json"))
        for n, q in rep.items():
            for m, t in q["mats"].items():
                if not t.get("arm"): print("no arm", n, m, t); continue
                material(f"materials/hotel/{m}", t["color"], t["normal"], t["arm"], alpha=t.get("alpha"), rough=(1, .2) if "mirror" in m else (1, 0), glow=1.6 if n.startswith("Chandelier") else False)
        old = json.load(open(f"{HERE}/library.json")) if os.path.exists(f"{HERE}/library.json") else {}; old.update({n: {k: v for k, v in q.items() if k != "mats"} for n, q in rep.items()}); open(f"{HERE}/library.json", "w", newline="\n").write("{\n" + ",\n".join(f' "{k}": {json.dumps(v)}' for k, v in sorted(old.items())) + "\n}\n")
        S = [Image.open(f"{L}/{n.lower()}.png").convert("RGB") for n in names]; w = 6; s = Image.new("RGB", (w * 400, 400 * ((len(S) + w - 1) // w)), "white"); [s.paste(i.resize((400, 400)), (400 * (k % w), 400 * (k // w))) for k, i in enumerate(S)]; s.save(f"{L}/sheet.jpg", quality=88); print(f"{L}/sheet.jpg")
    for what in (["materials/hotel/*.vmat"] + (["models/hotel/*.vmdl"] if names else [])):
        r = subprocess.run([RC, "-nop4", "-i", f"{C}/{what}"], capture_output=True, text=True, errors="replace"); print("\n".join(l for l in r.stdout.splitlines() if "compiled," in l or "rror" in l)[-1500:])
if __name__ == "__main__": main(sys.argv[1:])
