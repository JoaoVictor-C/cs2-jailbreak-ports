"""Tests the plaza for real in the running CS2 (map district1 loaded, I am alone on it): new round = I wake up in a jail behind closed doors, E on the button opens all jails, falling into the well brings me back. Prints my places, takes pictures.
    python projects/sky_islands/games/pictures/plaza_play.py OUT"""
import glob, json, os, re, shutil, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../../tools")); from cs2_console import Game
CS2 = r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive"; out = sys.argv[1]; os.makedirs(out, exist_ok=True); g = Game(); g.hear(.3)
P = json.loads(re.search(r"^const MAP = (.*);$", open(CS2 + r"\content\csgo_addons\jail_sky_games\maps\scripts\district1.js", encoding="utf8").read(), re.M)[1])["plaza"]
def shot(n):
    q = f"ai_{n}_{int(time.time())}"; g.send(f"jpeg_screenshot {q} 90"); t = time.time()
    while time.time() < t + 6:
        g.hear(.3); f = [w for p in ("csgo", "csgo_addons/*") for w in glob.glob(os.path.join(CS2, "game", p, "screenshots", q + "*.jp*g"))]
        if f: time.sleep(.2); shutil.move(f[0], os.path.join(out, n + ".jpg")); return
LOOK = []
def where(): g.send("getpos_exact"); t = g.hear(.6); q = re.findall(r"setpos_exact (\S+) (\S+) ([^;\s]+)", t); a = re.findall(r"setang_exact (\S+) (\S+)", t); LOOK[:] = a[-1:] or LOOK; return [round(float(v)) for v in q[-1]] if q else None
for c in ("sv_cheats 1", "cl_drawhud 0", "r_drawviewmodel 0", "god", "noclip 0", "jointeam 2 1"): g.send(c); g.hear(.2)
g.send("mp_restartgame 1"); log = g.hear(4); me = where(); LOOK0 = LOOK[0]; print("wake up at", me); shot("cell_closed")
g.send("noclip 1"); g.hear(.2); x, y, z = P["open"]; g.send(f"setpos_exact {x + 50} {y} {z - 40}; setang_exact 0 180 0"); g.hear(.5); g.send("+use"); g.hear(.15); g.send("-use"); log += g.hear(2)
if me: g.send(f"setpos_exact {me[0]} {me[1]} {me[2]}; setang_exact {LOOK0[0]} {LOOK0[1]} 0"); g.hear(1.5); shot("cell_open")
g.send("setpos_exact -5250 -770 -500; setang_exact 60 0 0"); g.hear(.3); g.send("noclip 0"); log += g.hear(3.5); print("after the fall into the well at", where()); shot("after_fall")
for c in ("cl_drawhud 1", "r_drawviewmodel 1", "noclip 0"): g.send(c)
print("problems:", [l for l in log.splitlines() if " problem" in l][:5])
