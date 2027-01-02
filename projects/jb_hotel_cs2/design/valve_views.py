"""Stands where Valve's artists put their own "screenshot" cameras (or at spawns) in the maps that come with CS2, and takes pictures. Only to study the look.
    python projects/jb_hotel_cs2/design/valve_views.py OUT MAP ... [attach]      starts and closes its own CS2, or attach = uses the one that runs"""
import ctypes, ctypes.wintypes, os, subprocess, sys, time
from PIL import Image, ImageGrab
ctypes.windll.user32.SetProcessDPIAware()
HERE = os.path.dirname(os.path.abspath(__file__)); TOOLS = os.path.join(HERE, "../../../tools"); sys.path[:0] = [TOOLS]
import source2 as s2; from cs2_console import Game
GAME = "C:/Program Files (x86)/Steam/steamapps/common/Counter-Strike Global Offensive/game"
num = lambda v: [float(x) for x in (v if isinstance(v, (list, tuple)) else str(v).split())][:3]
def cameras(m, most=9):
    E = s2.entities(s2.files(f"{GAME}/csgo/maps/{m}.vpk")); L = [e for e in E if e.get("classname") == "point_camera"]; L.sort(key=lambda e: "screenshot" not in str(e.get("targetname")))
    L = [(num(e["origin"]), num(e["angles"])) for e in L][:most]
    if len(L) < 4:
        for e in E:
            if str(e.get("classname", "")).startswith("info_player_") or e.get("classname") == "info_deathmatch_spawn":
                o, a = num(e["origin"]), num(e["angles"]); o[2] += 64
                if all(sum((p - q) ** 2 for p, q in zip(o, v[0])) > 350 ** 2 for v in L) and len(L) < most: L.append((o, [0, a[1], 0]))
    if len(L) < 6:        # nearly no cameras and no spawns: the middle of the rooms
        r = subprocess.run([sys.executable, os.path.join(HERE, "study_views.py"), f"{GAME}/csgo/maps/{m}.vpk", str(most)], capture_output=True, text=True).stdout
        L += [(num(q[1:4]), num([q[4], q[5], 0])) for q in map(str.split, r.splitlines())][:most - len(L)]
    return [f"{m}_{i} {o[0]:.0f} {o[1]:.0f} {o[2]:.0f} {a[0]:.1f} {a[1]:.1f}" for i, (o, a) in enumerate(L)]
def front():
    """brings CS2 to the front. True only when it really is there: never photograph another window"""
    U = ctypes.windll.user32; U.FindWindowW.restype = U.GetForegroundWindow.restype = ctypes.c_void_p; h = U.FindWindowW(None, "Counter-Strike 2")
    if not h: return None
    w = ctypes.c_void_p(h)
    if U.GetForegroundWindow() != h: U.keybd_event(0x12, 0, 0, 0); U.SetForegroundWindow(w); U.keybd_event(0x12, 0, 2, 0); time.sleep(1.2)
    return h if U.GetForegroundWindow() == h else None
def grab():
    end = time.time() + 300
    while not (h := front()):
        assert time.time() < end, "CS2 is not the front window"; time.sleep(12)
    r = ctypes.wintypes.RECT(); p = ctypes.wintypes.POINT(0, 0); U = ctypes.windll.user32; U.GetClientRect(ctypes.c_void_p(h), ctypes.byref(r)); U.ClientToScreen(ctypes.c_void_p(h), ctypes.byref(p))
    return ImageGrab.grab((p.x, p.y, p.x + r.right, p.y + r.bottom), all_screens=True).convert("RGB")
def shoot(out, views, wait=2.0):
    """pictures of the map that is loaded now: "NAME x y z pitch yaw", x y z = the eye"""
    os.makedirs(out, exist_ok=True); g = Game(); im = []; front()
    for c in ("sv_cheats 1", "cl_drawhud 0", "r_drawviewmodel 0", "cl_firstperson_legs 0", "god", "noclip 1"): g.send(c); g.hear(.3)
    for q in views:
        n, x, y, z, a, w = q.split(); g.send(f"setpos_exact {x} {y} {float(z) - 64}; setang_exact {a} {w} 0"); g.hear(wait); i = grab(); i.save(f"{out}/{n}.jpg", quality=92); im.append(i)
    g.s.close(); c = 2 if len(im) < 5 else 3; w = 1920 // c; h = round(w * im[0].height / im[0].width); s = Image.new("RGB", (w * c, h * ((len(im) + c - 1) // c))); [s.paste(i.resize((w, h), 3), (w * (k % c), h * (k // c))) for k, i in enumerate(im)]; s.save(f"{out}/sheet.jpg", quality=90); return f"{len(im)} pictures"
def run(out, maps):
    """MAP or WORKSHOP_ID/MAP (its cameras from OUT/MAP_views.txt) in the CS2 that runs now"""
    t0 = time.time()
    for m in maps:
        g = Game(); g.send("game_type 0; game_mode 0; sv_cheats 1"); item, _, m = m.rpartition("/"); g.send(f"map_workshop {item} {m}" if item else f"map {m}"); t = time.time(); tail = ""
        while time.time() - t < 90 and f"maps/{m}" not in tail and f": {m} |" not in tail: g.send("status"); tail = g.hear(1.5)
        g.hear(5)
        for c in ("sv_cheats 1", "bot_kick", "mp_autoteambalance 0", "mp_limitteams 0", "mp_warmup_end", "jointeam 2 1", "mp_roundtime 60", "mp_ignore_round_win_conditions 1", "mp_freezetime 0", "r_drawpanorama 0", "mp_restartgame 1"): g.send(c); g.hear(.4)
        g.hear(5); g.s.close()
        print(m, shoot(f"{out}/{m}", open(f"{out}/{m}_views.txt").read().split(chr(10))[:9] if item else cameras(m)), f"{time.time() - t0:.0f} s", flush=True)
if __name__ == "__main__":
    out, maps = os.path.abspath(sys.argv[1]), sys.argv[2:]
    if "attach" in maps: maps.remove("attach"); run(out, maps); sys.exit()
    if "cs2.exe" in subprocess.run(["tasklist"], capture_output=True, text=True, errors="replace").stdout: sys.exit("CS2 IS OPEN")
    p = subprocess.Popen([GAME + "/bin/win64/cs2.exe", "-steam", "-insecure", "-netconport", "29000"]); g = None; t0 = time.time()
    while time.time() - t0 < 90 and not g:
        try: g = Game()
        except OSError: time.sleep(1)
    log = ""
    while "READY_77" not in log and time.time() - t0 < 110: g.send("echo READY_77"); log += g.hear(1)
    g.hear(8); g.s.close()
    run(out, maps)
    subprocess.run(["powershell", "-NoProfile", "-Command", f"$q = Get-Process -Id {p.pid} -ErrorAction SilentlyContinue; if ($q) {{ [void]$q.CloseMainWindow(); if (-not $q.WaitForExit(12000)) {{ Stop-Process -Id {p.pid} -Force }} }}"])
