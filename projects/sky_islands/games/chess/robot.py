"""Plays all four games to the end in the real CS2 (robot.js behind the script, taken out again at the end). CS2 runs with -netconport 29000 and the map chess is loaded.
    python projects/sky_islands/games/chess/robot.py OUT_FOLDER [SPEED]        SPEED = host_timescale, 2 = twice as fast"""
import ctypes, glob, os, shutil, sys, time
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "../../../../tools")); from cs2_console import Game
CS2 = r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive"; J = CS2 + r"\content\csgo_addons\jail_sky_games\maps\scripts\chess.js"; out = sys.argv[1]; speed = sys.argv[2] if len(sys.argv) > 2 else "2"; os.makedirs(out, exist_ok=True)
src = open(J, encoding="utf8").read(); assert "ROBOT" not in src; g = Game(); log = ""; U = ctypes.windll.user32; U.FindWindowW.restype = ctypes.c_void_p; h = ctypes.c_void_p(U.FindWindowW(None, "Counter-Strike 2")); U.keybd_event(0x12, 0, 0, 0); U.SetForegroundWindow(h); U.keybd_event(0x12, 0, 2, 0)
for c in ("sv_cheats 1", "noclip 0", "cl_drawhud 1", "r_drawpanorama 1", "cl_showfps 1", "mp_warmup_end", "jointeam 2 1"): g.send(c); g.hear(.2)
g.hear(3)
try:
    open(J, "w", encoding="utf8", newline="\n").write(src + "\n" + open(os.path.join(H, "robot.js"), encoding="utf8").read()); t = time.time(); told = 0
    while "ALL DONE" not in log and time.time() - t < 1500:
        log += g.hear(.3); lines = [l for l in log.splitlines() if "ROBOT" in l or "chess:" in l and "problem" in l]
        for l in lines[told:]:
            print(f"{time.time() - t:6.1f}", l.strip()[-200:], flush=True)
            if "ROBOT in" in l: g.send(f"host_timescale {speed}")
            for k in ("lobby", "shot", "end"):
                if "ROBOT " + k in l: g.hear(1.2 if k == "end" else .6); g.send(f"jpeg_screenshot robot_{k}_{int(time.time())} 90")
        told = len(lines)
finally:
    open(J, "w", encoding="utf8", newline="\n").write(src); g.send("host_timescale 1"); g.send("cl_showfps 0"); g.hear(4)
for f in sorted(glob.glob(CS2 + r"\game\csgo*\**\screenshots\robot_*.jp*g", recursive=True), key=os.path.getmtime): shutil.move(f, os.path.join(out, os.path.basename(f))); print(os.path.basename(f))
