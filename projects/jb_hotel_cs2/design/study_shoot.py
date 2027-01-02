"""Pictures of unpacked Workshop maps (study_maps.py): starts CS2 once for each map, because it only finds a folder that is there at the start.    python study_shoot.py OUT NAME:MAP ...        needs OUT/NAME.txt from study_views.py"""
import os, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); from valve_views import GAME, Game
def say(*L, wait=.5):
    g = Game(); t = ""
    for c in L: g.send(c); t += g.hear(wait)
    g.s.close(); return t
out = os.path.abspath(sys.argv[1])
for q in sys.argv[2:]:
    n, m = q.split(":"); assert "cs2.exe" not in subprocess.run(["tasklist"], capture_output=True, text=True, errors="replace").stdout, "CS2 IS OPEN"
    p = subprocess.Popen([GAME + "/bin/win64/cs2.exe", "-addon", "study_" + n, "-tools", "-retail", "-steam", "-insecure", "-netconport", "29000"]); t0 = time.time(); ok = False
    while time.time() - t0 < 120 and not ok:
        try: ok = "READY_77" in say("echo READY_77", wait=1)
        except OSError: time.sleep(1.5)
    time.sleep(6); say("game_type 0; game_mode 0; sv_cheats 1", f"map_workshop study_{n} {m}"); tail = ""; t = time.time()
    while time.time() - t < 100 and f": {m} |" not in tail and p.poll() is None:
        try: tail = say("status", wait=2)
        except OSError: time.sleep(2)
    if p.poll() is not None: print(n, "CS2 STOPPED, exit code", p.poll()); continue
    time.sleep(8); print(n, "loaded" if f": {m} |" in tail else "NOT LOADED " + tail[-300:]); say("sv_cheats 1", "bot_kick", "mp_autoteambalance 0", "mp_limitteams 0", "mp_warmup_end", "jointeam 2 1", "mp_roundtime 60", "mp_ignore_round_win_conditions 1", "mp_freezetime 0", "r_drawpanorama 0", "mp_restartgame 1"); time.sleep(6)
    if f": {m} |" in tail: r = subprocess.run([sys.executable, os.path.join(HERE, "../../../tools/cs2_shots.py"), f"{out}/{n}", *[l for l in open(f"{out}/{n}.txt").read().split("\n") if l], "--before", "noclip 1", "r_drawpanorama 0"], capture_output=True, text=True, errors="replace", env={**os.environ, "COLS": "3"}); print(r.stdout[-160:], r.stderr[-400:], f"{time.time() - t0:.0f} s", flush=True); say("r_drawpanorama 1", "cl_drawhud 1", "r_drawviewmodel 1", "cl_firstperson_legs 1", "noclip 0")
    subprocess.run(["powershell", "-NoProfile", "-Command", f"$q = Get-Process -Id {p.pid} -ErrorAction SilentlyContinue; if ($q) {{ [void]$q.CloseMainWindow(); if (-not $q.WaitForExit(15000)) {{ Stop-Process -Id {p.pid} -Force }} }}"]); time.sleep(3)
