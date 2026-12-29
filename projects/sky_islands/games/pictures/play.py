"""A real start of a classic game in the running CS2 (map loaded, tools open): I go into the waiting room and the script starts a game with me alone (no bots: rule of João). Prints what the script logged and every problem. Pictures while it runs. The script of the addon is put back afterwards.
    python projects/sky_islands/games/pictures/play.py maze OUT "options.play.mode = 'hunted'" 12 "NAME seconds x y z pitch yaw | own" ..."""
import ctypes, glob, os, shutil, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../../tools")); from cs2_console import Game
CS2 = r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive"; name, out, setup, long, *views = sys.argv[1:]; addon = "jail_sky_stadium" if name == "stadium" else "jail_sky_classics"; J = rf"{CS2}\content\csgo_addons\{addon}\maps\scripts\{name}.js"; os.makedirs(out, exist_ok=True)
src = open(J, encoding="utf8").read(); assert src.rstrip().endswith("run();") and "PLAYTEST" not in src; g = Game(); log = ""
demo = "\n/*PLAYTEST*/{ let begun = false; const go = () => { const me = players.find(p => !p.bot && p.alive); if (!me || begun) return; begun = true; toLobby(me, 0); later(.5, () => { " + setup + "; game_.changed?.(); me.pawn.SetMoveType?.(2); game_.start(me); Console.Log('PLAYTEST started ' + game.phase + ' with ' + game.list.length); }, 'demo'); }; const old = game_.tick.screens; game_.tick.screens = dt => { old(dt); if (now > (globalThis.t0 ??= now + 4)) go(); }; }\n"
U = ctypes.windll.user32; U.FindWindowW.restype = ctypes.c_void_p; h = ctypes.c_void_p(U.FindWindowW(None, "Counter-Strike 2")); U.keybd_event(0x12, 0, 0, 0); U.SetForegroundWindow(h); U.keybd_event(0x12, 0, 2, 0)
for c in ("sv_cheats 1", "cl_drawhud 1", "r_drawpanorama 1", "noclip 0", "god", "jointeam 2 1"): g.send(c); g.hear(.25)
try:
    open(J, "w", encoding="utf8", newline="\n").write(src[:src.rstrip().rfind("run();")] + "run();" + demo); start = time.time(); find = lambda n: [f for p in ("csgo", "csgo_addons/*") for f in glob.glob(os.path.join(CS2, "game", p, "screenshots", n + "*.jp*g"))]; begun = None
    while time.time() < start + 25 and begun is None: log += g.hear(.3); begun = time.time() if "PLAYTEST started" in log else None
    if begun is None: print("IT DID NOT START"); 
    else:
        for q in views:
            n, s, *v = q.split(); wait = begun + float(s) - time.time(); log += g.hear(max(.05, wait)); 
            if n[0] in "+-": g.send(n); continue        # "+forward 7" presses a key at second 7, "-forward 9" lets it go
            if v != ["own"]: x, y, z, p, w = v; g.send("noclip 1"); g.send(f"setpos_exact {x} {y} {float(z) - 64}; setang_exact {p} {w} 0"); log += g.hear(.35)
            tag = f"ai_{n}_{int(time.time() * 10)}"; g.send(f"jpeg_screenshot {tag} 92"); end = time.time() + 6
            while not find(tag) and time.time() < end: log += g.hear(.15)
            if find(tag): shutil.move(find(tag)[0], os.path.join(out, n + ".jpg"))
        log += g.hear(max(.1, begun + float(long) - time.time()))
finally:
    open(J, "w", encoding="utf8", newline="\n").write(src); log += g.hear(1)
keep = [l for l in log.splitlines() if any(k in l for k in ("problem", "PLAYTEST", name.upper(), "Error", "error", "Exception"))]; print("\n".join(dict.fromkeys(l[:220] for l in keep)) or "nothing logged")
