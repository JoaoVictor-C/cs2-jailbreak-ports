"""Films the real game (film_game.js behind the script, taken out again at the end). CS2 runs with -netconport 29000, the map chess is loaded.
    python film_game.py OUT_FOLDER [SHOTS or all] [STILL]        SHOTS = queen,rook ...   STILL = 16: only every 16th picture, to look at the cameras. OUT_FOLDER/sounds.json = what is heard when"""
import ctypes, glob, json, os, re, shutil, sys, time
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "../../../../tools")); from cs2_console import Game
CS2 = r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive"; J = CS2 + r"\content\csgo_addons\jail_sky_games\maps\scripts\chess.js"; out = sys.argv[1]; only = sys.argv[2] if len(sys.argv) > 2 and sys.argv[2] != "all" else ""; still = sys.argv[3] if len(sys.argv) > 3 else "0"; os.makedirs(out, exist_ok=True)
src = open(J, encoding="utf8").read(); assert "FILM" not in src and "ROBOT" not in src; film = open(os.path.join(H, "film_game.js"), encoding="utf8").read().replace('/*ONLY*/""', json.dumps(only)).replace("/*STILL*/0", still)
g = Game(); U = ctypes.windll.user32; U.FindWindowW.restype = ctypes.c_void_p; h = ctypes.c_void_p(U.FindWindowW(None, "Counter-Strike 2")); U.keybd_event(0x12, 0, 0, 0); U.SetForegroundWindow(h); U.keybd_event(0x12, 0, 2, 0); log = ""
PICS = CS2 + r"\game\csgo*\**\screenshots\film_*.jp*g"; [os.remove(f) for f in glob.glob(PICS, recursive=True)]        # left over from a film that was stopped
for c in ("sv_cheats 1", "god", "mp_warmup_end", "jointeam 2 1", "cl_drawhud 0", "r_drawpanorama 0", "r_drawviewmodel 0", "cl_firstperson_legs 0", "cl_showfps 0"): g.send(c); g.hear(.15)
g.hear(1)
try:
    open(J, "w", encoding="utf8", newline="\n").write(src + "\n" + film); g.send("host_timescale " + ("1" if still != "0" else ".2")); t = time.time(); rest = ""; asked = 0
    while "ALL DONE" not in log and time.time() - t < 540: 
        new = g.hear(.004); log += new; rest = (rest + new)[-4000:]
        for n in re.findall(r"FILM PICTURE (film_\w+)\.", rest): asked += 1; g.send(f"jpeg_screenshot {n} 94")
        rest = rest[rest.rfind("FILM PICTURE"):] if re.search(r"FILM PICTURE [^.]*$", rest) else ""
finally:
    open(J, "w", encoding="utf8", newline="\n").write(src)
    for c in ("host_timescale 1", "cl_drawhud 1", "r_drawpanorama 1", "r_drawviewmodel 1", "cl_firstperson_legs 1", "god"): g.send(c); g.hear(.15)
    g.hear(3)
print("\n".join(l[:200] for l in log.splitlines() if "PROBLEM" in l or "problem" in l or "SyntaxError" in l or "FILM" in l and "PICTURE" not in l)); print("asked for", asked); p = os.path.join(out, "sounds.json"); heard = json.load(open(p)) if os.path.exists(p) else {}
for n, c, s in re.findall(r"FILM SHOT (\w+) (\d+) (\[.*\])", log): heard[n] = [int(c), json.loads(s)]
json.dump(heard, open(p, "w"))
for f in glob.glob(PICS, recursive=True): shutil.move(f, os.path.join(out, re.sub(r"_0000\.jpe?g$", ".jpg", os.path.basename(f))))
print(len(glob.glob(out + "/*.jpg")), "pictures")
