"""Own models of an area: areas' furniture and architecture that is round, carved or repeated.   python projects/jb_miragem/look/models_build.py AREA [NAME,NAME]
Reads models/AREA.py, writes .obj and .vmdl into the addon and models/AREA.json (the list for kit.prop). Then a picture of all: TEMP/miragem_look/models_AREA.jpg. Compiling for CS2 comes later (build.sh), the preview does not need it.
models/AREA.py:
    from kit import *                     # the modelling kit for Blender: ../../sky_islands/games/models/kit.py
    @model("sofa", budget=3000, sharp=40)          # becomes k.prop("mi_sofa", ...)
    def sofa(k): k.box((x, y, z of the MIDDLE), (size x, y, z), "walnut", bevel=.5); k.lathe([(radius, height), ...], "brass", 16, at=(0, 0, 0)); k.pillow(...); k.tube(...); k.hull_box((0, 0, 9), (20, 60, 18))
+x is the front, z = 0 the floor, units = units of the map. Materials = the names of materials.py. hull_box / hull_cyl = what people bump into (none = only to look at). No bpy.ops, no other imports than math and random needed."""
import glob, json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
if __name__ == "__main__":
    import materials as mats; area = sys.argv[1]; only = sys.argv[2] if len(sys.argv) > 2 else "all"; L = os.path.join(os.environ["TEMP"], "miragem_look", "models_" + area); os.makedirs(L, exist_ok=True); J = f"{HERE}/models/{area}.json"; reg = mats.registry(); json.dump({n: dict(q, file=f"{mats.C}/{mats.DIR}/{n}_color.png") for n, q in reg.items()}, open(f"{L}/mats.json", "w")); open(f"{L}/todo.json", "w").write("{}")
    b = sorted(glob.glob("C:/Program Files/Blender Foundation/Blender 5*/blender.exe"))[-1]; r = subprocess.run([b, "-b", "--factory-startup", "--python-exit-code", "7", "-P", f"{HERE}/models_blender.py", "--", mats.C, L, only, area], capture_output=True, text=True, errors="replace"); print("\n".join(l for l in r.stdout.splitlines() if l.startswith(("MODEL", "PROBLEM", "SECONDS"))))
    if r.returncode: sys.exit((r.stdout + r.stderr)[-2500:])
    old = json.load(open(J)) if os.path.exists(J) else {}; new = json.load(open(f"{L}/new.json")); old = {**old, **new} if only != "all" else new; open(J, "w", newline="\n").write("{\n" + ",\n".join(f' "{k}": {json.dumps(v)}' for k, v in sorted(old.items())) + "\n}\n")
    from PIL import Image, ImageDraw; S = []
    for n in new: i = Image.open(f"{L}/{n}.png").convert("RGB"); ImageDraw.Draw(i).text((8, 8), f"{n}  {new[n]['tris']}", fill=(20, 20, 20)); S.append(i)
    w = min(4, len(S)); s = Image.new("RGB", (560 * w, 560 * ((len(S) + w - 1) // w)), "white"); [s.paste(i, (560 * (k % w), 560 * (k // w))) for k, i in enumerate(S)]; s.thumbnail((1680, 4000)); out = os.path.join(os.path.dirname(L), f"models_{area}.jpg").replace("\\", "/"); s.save(out, quality=88); print("picture:", out)
