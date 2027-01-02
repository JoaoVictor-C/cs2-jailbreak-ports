"""Pictures from a running CS2 (started with -tools -insecure -netconport 29000, a map loaded). It brings the game window to the front: behind others the game does not draw.
    python tools/cs2_shots.py OUT_FOLDER "NAME x y z pitch yaw" ... [--before "command" ...]      x y z = the eye
(CS2 takes no capital letters in the name of a picture and crashed after it, so the tool writes them small.)
Makes NAME.jpg without HUD and hands, and all together in sheet.jpg"""
import ctypes, glob, os, shutil, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from cs2_console import Game
from PIL import Image
CS2 = r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\game"
COLS, WAIT = int(os.environ.get("COLS", 2)), float(os.environ.get("WAIT", 1.2)); a = sys.argv[1:]; before = a[a.index("--before") + 1:] if "--before" in a else []; a = a[:a.index("--before")] if "--before" in a else a; out = a[0]; os.makedirs(out, exist_ok=True); g = Game(); im = []
U = ctypes.windll.user32; U.FindWindowW.restype = ctypes.c_void_p; h = ctypes.c_void_p(U.FindWindowW(None, "Counter-Strike 2")); U.keybd_event(0x12, 0, 0, 0); U.SetForegroundWindow(h); U.keybd_event(0x12, 0, 2, 0)
if U.IsIconic(h): U.ShowWindow(h, 9)
time.sleep(1.5); find = lambda n: [f for p in ("csgo", "csgo_addons/*") for f in glob.glob(os.path.join(CS2, p, "screenshots", n + "*.jp*g"))]
for c in ["sv_cheats 1", "cl_drawhud 0", "r_drawviewmodel 0", "cl_firstperson_legs 0", *before]: g.send(c); g.hear(.3)
for q in a[1:]:
    n, x, y, z, p, w = q.split(); tag = f"ai_{n.lower()}_{int(time.time() * 10)}"; g.send(f"setpos_exact {x} {y} {float(z) - 64}; setang_exact {p} {w} 0"); g.hear(WAIT); g.send(f"jpeg_screenshot {tag} 92"); end = time.time() + 8
    while not find(tag) and time.time() < end: g.hear(.2)
    f = find(tag); assert f, "no picture: " + g.hear(.5)[-300:]; g.hear(.3); t = os.path.join(out, n + ".jpg"); shutil.move(f[0], t); im.append(Image.open(t).convert("RGB"))
w = 1920 // COLS; h = round(w * im[0].height / im[0].width); cols = 1 if len(im) == 1 else COLS; sheet = Image.new("RGB", (w * cols, h * ((len(im) + cols - 1) // cols)))
for i, m in enumerate(im): sheet.paste(m.resize((w, h)), (w * (i % cols), h * (i // cols)))
sheet.save(os.path.join(out, "sheet.jpg"), quality=88); print(im[0].size, os.path.realpath(os.path.join(out, "sheet.jpg")))
