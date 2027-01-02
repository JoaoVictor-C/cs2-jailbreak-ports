"""Pictures of our own map in CS2, taken like those of Valve's maps (valve_views.py).    python projects/jb_hotel_cs2/design/look.py OUT MAP VIEWS.txt [cubemaps]
Uses the CS2 that runs, or starts one with the Workshop Tools for jail_sky_games and leaves it open. cubemaps = bakes the reflections first (metal is black without)"""
import os, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); from valve_views import GAME, Game
def say(*L, wait=.5):
    g = Game(); t = ""
    for c in L: g.send(c); t += g.hear(wait)
    g.s.close(); return t
if __name__ == "__main__":
    out, m, views = os.path.abspath(sys.argv[1]), sys.argv[2], [l for l in open(sys.argv[3]).read().split("\n") if l.strip()]
    if "cs2.exe" not in subprocess.run(["tasklist"], capture_output=True, text=True, errors="replace").stdout:
        p = subprocess.Popen([GAME + "/bin/win64/cs2.exe", "-addon", "jail_sky_games", "-tools", "-steam", "-retail", "-insecure", "-netconport", "29000"]); print("CS2 started, process", p.pid); t0 = time.time(); ok = False
        while time.time() - t0 < 150 and not ok:
            try: ok = "READY_77" in say("echo READY_77", wait=1)
            except OSError: time.sleep(2)
        time.sleep(10)
    say("game_type 0; game_mode 0; sv_cheats 1", f"map_workshop jail_sky_games {m}"); t = time.time(); tail = ""
    while time.time() - t < 90 and m not in tail:
        try: tail = say("status", wait=1.5)
        except OSError: time.sleep(2)
    time.sleep(8); say("sv_cheats 1", "mp_warmup_end", "mp_autoteambalance 0", "mp_limitteams 0", "jointeam 2 1", "mp_roundtime 60", "mp_ignore_round_win_conditions 1", "mp_freezetime 0", "r_drawpanorama 0", "mp_restartgame 1"); time.sleep(5)
    if "cubemaps" in sys.argv:
        print(say("buildcubemaps", wait=25)[-600:]); say(f"map_workshop jail_sky_games {m}"); time.sleep(20); say("sv_cheats 1", "mp_warmup_end", "jointeam 2 1", "mp_roundtime 60", "mp_ignore_round_win_conditions 1", "r_drawpanorama 0", "mp_restartgame 1"); time.sleep(6)
    r = subprocess.run([sys.executable, os.path.join(HERE, "../../../tools/cs2_shots.py"), out, *views, "--before", "noclip 1", "r_drawpanorama 0"], capture_output=True, text=True, errors="replace", env={**os.environ, "COLS": "3"}); print(r.stdout[-200:], r.stderr[-600:]); say("r_drawpanorama 1", "cl_drawhud 1", "r_drawviewmodel 1", "cl_firstperson_legs 1", "noclip 0")        # with -tools a copy of the screen is black, the game has to save the picture itself
