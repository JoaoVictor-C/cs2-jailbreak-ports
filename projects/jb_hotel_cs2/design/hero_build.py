"""Our own hotel pieces (hero.py) into CS2: materials > Blender > compile > contact sheet.    python projects/jb_hotel_cs2/design/hero_build.py [NAME,NAME]"""
import glob, json, os, subprocess, sys
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); from library import C, CACHE, RC, fetch, material, save
L = os.path.join(os.environ["TEMP"], "hotel_library"); os.makedirs(L, exist_ok=True); only = sys.argv[1] if len(sys.argv) > 1 else "all"; T = {}
def real(n, src, tint, rough=(1, 0), size="1k"):        # a real picture, colored
    fetch(src, size, "texture"); d = f"{CACHE}/{src}"; material(f"materials/hotel/h_{n}", *[f"{d}/{t}.jpg" for t in ("diff", "nor_gl", "arm")], tint=tint, rough=rough, metal=False); T[n] = dict(vmat="h_" + n, color=f"{C}/materials/hotel/h_{n}_color.png", rough=.45, metal=0, glow=0)
def plain(n, color, rough, metal=0, glow=0, spots=.03):
    from surfaces import noise
    s = (512, 512); a = np.array([int(color[i:i + 2], 16) / 255 for i in (1, 3, 5)]) * (1 + spots * noise(30, 3, s)[..., None] + spots * .6 * noise(2, 4, s, 6)[..., None]); o = f"materials/hotel/h_{n}"; save(Image.fromarray((np.clip(a, 0, 1) * 255).astype("u1")), f"{C}/{o}_color.png"); save(Image.fromarray((np.clip(rough + .05 * noise(20, 5, s), 0, 1) * 255).astype("u1")), f"{C}/{o}_rough.png"); v = lambda q: "[%.6f %.6f %.6f 0.000000]" % ((q,) * 3)
    open(f"{C}/{o}.vmat", "w", newline="\n").write(f'"Layer0"\n{{\n\t"Shader"\t\t"csgo_vertexlitgeneric.vfx"\n\t"TextureColor"\t\t"{o}_color.png"\n\t"TextureNormal"\t\t"[0.501961 0.501961 0.996078 1.000000]"\n\t"TextureAmbientOcclusion"\t\t"materials/default/default_ao.tga"\n\t"TextureRoughness"\t\t"{o}_rough.png"\n\t"TextureMetalness"\t\t"{v(metal)}"\n' + (f'\t"F_SELF_ILLUM"\t\t"1"\n\t"TextureSelfIllumMask"\t\t"{v(1)}"\n\t"g_flSelfIllumScale"\t\t"{glow}"\n' if glow else "") + "}\n"); T[n] = dict(vmat="h_" + n, color=f"{C}/{o}_color.png", rough=rough, metal=metal, glow=glow)
def page():        # a guest book: ruled lines, names in ink, room numbers
    r = np.random.default_rng(3); a = np.ones((1024, 1024, 3)) * (.89, .84, .72) * (1 + .03 * r.standard_normal((1024, 1024, 1)) * .4); ink = np.array((.13, .14, .22))
    for i in range(1, 32):
        y = i * 32; a[y:y + 1] *= (.74, .78, .84); x = 60 + r.integers(0, 10)
        if r.random() < .8:
            for w in range(r.integers(2, 4)):
                n = int(r.integers(50, 120)); t = np.arange(n * 4) / 4; wave = np.cumsum(r.standard_normal(n * 4)) * .05; q = y - 7 - 6 * np.abs(np.sin(t * .33 + wave)) * (1 + .7 * (np.sin(t * .11 + w) > .8)); X = np.clip((x + t + 2 * np.sin(t * .5)).astype(int), 0, 1023); Y = np.clip(q.astype(int), 0, 1022); a[Y, X] = ink; a[Y + 1, X] = a[Y + 1, X] * .5 + ink * .5; x += n + 26
            X = np.arange(820, 820 + 44); a[np.clip((y - 9 + 5 * np.sin(X * .6 + i)).astype(int), 0, 1023), X] = ink
    plain("page", "#e4d9bd", .8); save(Image.fromarray((np.clip(a, 0, 1) * 255).astype("u1")), f"{C}/materials/hotel/h_page_color.png")
real("walnut", "european_walnut_veneer_04", (.50, .385, .29), (.75, 0), "2k"); real("leather", "brown_leather", (.42, 1.15, 1.5)); real("felt", "velour_velvet", (.25, .9, .5))
plain("paper", "#e4d9bd", .8); page(); plain("iron", "#d8cfba", .42); plain("green", "#2b4133", .4); plain("shade", "#1f6b43", .12, 0, .9); plain("bulb", "#ffdc9c", .3, 0, 3); plain("linen", "#f0d2a0", .85, 0, 1.1, .02); T["brass"] = dict(vmat="w_brass", color=f"{C}/materials/hotel/w_brass_color.png", rough=.3, metal=1, glow=0)
json.dump(T, open(f"{L}/hero_mats.json", "w")); b = sorted(glob.glob("C:/Program Files/Blender Foundation/Blender 5*/blender.exe"))[-1]
r = subprocess.run([b, "-b", "--factory-startup", "--python-exit-code", "7", "-P", f"{HERE}/hero.py", "--", C, L, only], capture_output=True, text=True, errors="replace"); print("\n".join(l for l in r.stdout.splitlines() if l.startswith(("LIB", "PROBLEM"))))
if r.returncode: sys.exit((r.stdout + r.stderr)[-2500:])
J = f"{HERE}/library.json"; old = json.load(open(J)); new = json.load(open(f"{L}/hero.json")); old.update({"h_" + n: q for n, q in new.items()}); open(J, "w", newline="\n").write("{\n" + ",\n".join(f' "{k}": {json.dumps(v)}' for k, v in sorted(old.items())) + "\n}\n")
S = [Image.open(f"{L}/h_{n}.png").convert("RGB") for n in new]; s = Image.new("RGB", (2240, 560 * ((len(S) + 3) // 4)), "white"); [s.paste(i, (560 * (k % 4), 560 * (k // 4))) for k, i in enumerate(S)]; s.save(f"{L}/hero.jpg", quality=90)
for w in ("materials/hotel/h_*.vmat", "models/hotel/h_*.vmdl"): r = subprocess.run([RC, "-nop4", "-i", f"{C}/{w}"], capture_output=True, text=True, errors="replace"); print("\n".join(l for l in r.stdout.splitlines() if "compiled," in l or "rror" in l)[-1500:])
