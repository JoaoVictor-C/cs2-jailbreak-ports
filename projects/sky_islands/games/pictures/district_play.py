"""Starts the games of District 1 and of the arena for real in the running CS2 (map district1 loaded, I am alone on it), prints what the scripts log and takes pictures. The scripts are put back afterwards.
    python projects/sky_islands/games/pictures/district_play.py OUT [GAME ...]"""
import ctypes, glob, os, shutil, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../../tools")); from cs2_console import Game
CS2 = r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive"; out = sys.argv[1]; os.makedirs(out, exist_ok=True)
# where I stand on the field, then (name, seconds after the start, own view or x y z pitch yaw)
PLAN = dict(colors=("-350 250 8", [("colors_a", 6, "-1050 -330 420 24 40"), ("colors_b", 9, "200 -450 262 14 128")]), lasers=("1330 980 70", [("lasers_a", 9, "1000 420 262 14 60"), ("lasers_b", 13, "800 1000 170 8 0")]), rope=("1000 -950 8", [("rope_a", 6, "440 -780 110 0 -20"), ("rope_b", 9, "1000 -1330 150 4 90")]), dodge=("-450 -1850 -150", [("dodge_a", 8, "-330 -1370 262 20 256"), ("dodge_b", 12, "-900 -1500 160 12 -38")]),
    stadium=("-4900 3300 -152", [("stadium_a", 6, "own"), ("stadium_b", 9, "-4900 2690 256 14 80"), ("stadium_c", 12, "-5650 3000 0 14 30")]), volleyball=("-4900 3300 -152", [("volley_a", 6, "own"), ("volley_b", 10, "-4700 2690 256 16 90")]), hockey=("-4900 3300 -152", [("hockey_a", 6, "own"), ("hockey_b", 10, "-4700 2690 256 16 90")]),
    slither=("-7480 2770 110", [("slither_a", 7, "own"), ("slither_b", 12, "own")]), longjump=("-2100 2950 -88", [("longjump_a", 6, "own"), ("longjump_b", 9, "-2060 2640 256 12 90")]))
FILE = dict(volleyball="stadium", hockey="stadium"); SETUP = dict(volleyball="options.play.sport = 'volleyball'; setSport(); ", hockey="options.play.sport = 'hockey'; setSport(); "); COUNT = dict(colors="game.inside.size", slither="game.snakes.length")
g = Game(); U = ctypes.windll.user32; U.FindWindowW.restype = ctypes.c_void_p; h = ctypes.c_void_p(U.FindWindowW(None, "Counter-Strike 2")); U.keybd_event(0x12, 0, 0, 0); U.SetForegroundWindow(h); U.keybd_event(0x12, 0, 2, 0)
for c in ("sv_cheats 1", "god", "cl_drawhud 1", "r_drawpanorama 1", "r_drawviewmodel 0", "cl_showfps 0", "jointeam 2 1"): g.send(c); g.hear(.25)
find = lambda n: [f for p in ("csgo", "csgo_addons/*") for f in glob.glob(os.path.join(CS2, "game", p, "screenshots", n + "*.jp*g"))]; log = ""
for n in sys.argv[2:] or PLAN:
    at, shots = PLAN[n]; J = rf"{CS2}\content\csgo_addons\jail_sky_games\maps\scripts\d1_{FILE.get(n, n)}.js"; src = open(J, encoding="utf8").read(); assert "PLAYTEST" not in src; mine = ""
    demo = "\n/*PLAYTEST*/ later(2.5, () => { const me = players.find(p => !p.bot && p.alive); if (!me) return Console.Log('PLAYTEST nobody here'); me.pawn.SetMoveType(2); " + SETUP.get(n, "") + "start(me); Console.Log('PLAYTEST started " + n + " ' + me.at.map(Math.round)); later(4, () => Console.Log('PLAYTEST " + n + " runs: ' + " + COUNT.get(n, "game.list.length") + "), 'demo'); }, 'demo');\n"
    g.send("noclip 1"); g.send(f"setpos_exact {at}"); g.hear(1)
    try:
        body = src + demo if n != "colors" else (lambda k: src[:k] + "settings(); clean(); " + demo.strip() + src[k + 21:])(src.rindex("settings(); clean(); "))        # the clean of Colors throws every waiting thing away
        open(J, "w", encoding="utf8", newline="\n").write(body); t = time.time()
        while "PLAYTEST" not in mine and time.time() < t + 25: mine += g.hear(.2)
        t = time.time()
        for name, s, v in shots:
            mine += g.hear(max(.05, t + s - .4 - time.time())); q = f"ai_{name}_{int(t)}"
            if v != "own": x, y, z, p, w = v.split(); g.send("noclip 1"); g.send(f"setpos_exact {x} {y} {float(z) - 64}; setang_exact {p} {w} 0"); g.hear(.4)
            g.send(f"jpeg_screenshot {q} 92"); e = time.time() + 6
            while not find(q) and time.time() < e: mine += g.hear(.1)
            if find(q): time.sleep(.2); shutil.move(find(q)[0], os.path.join(out, name + ".jpg"))
    finally: open(J, "w", encoding="utf8", newline="\n").write(src); mine += g.hear(1.5)
    print(n, "|", " | ".join(dict.fromkeys(l.strip()[:200] for l in mine.splitlines() if "PLAYTEST" in l or " problem" in l)) or "nothing logged")
for c in ("r_drawviewmodel 1", "noclip 0"): g.send(c)
