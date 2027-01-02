"""Tries the new things in the running CS2 (map loaded, -netconport 29000, nobody playing): inn, bell, well, luggage, dumbwaiter, prize, hidden room, armory, infirmary.   python projects/jb_hotel_cs2/try_in_game.py
It presses E like a player and reads where the player stands afterwards. It restarts the round: never while somebody plays."""
import math, os, re, subprocess, sys
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
import json
F = "C:/Program Files (x86)/Steam/steamapps/common/Counter-Strike Global Offensive/content/csgo_addons/jail_sky_games/maps/scripts/jb_hotel_cs2.js"
M = json.loads(re.search(r"^const MAP = (\{.*\});$", open(F, encoding="utf8").read(), re.M)[1]); PRESS = {p["n"]: p["at"] for p in M["press"]}; STAND = {p["n"]: p.get("stand") for p in M["press"]}


def console(*c, last="1"):
    r = subprocess.run([sys.executable, os.path.join(D, "..", "..", "tools", "cs2_console.py"), last, *c], capture_output=True, text=True, errors="replace", timeout=100).stdout
    return [q for q in r.splitlines() if "resource" not in q]


def aim(at, pos):
    dx, dy, dz = at[0] - pos[0], at[1] - pos[1], at[2] - pos[2] - 64
    return f"setpos_exact {pos[0]:.1f} {pos[1]:.1f} {pos[2]:.1f};setang {-math.degrees(math.atan2(dz, math.hypot(dx, dy))):.1f} {math.degrees(math.atan2(dy, dx)):.1f} 0"


def use(at, pos): return [aim(at, pos), "wait 0.6", "+use", "wait 0.2", "-use", "wait 0.4"]


def spots(lines): return [tuple(float(v) for v in re.match(r"setpos (\S+) (\S+) ([^;\s]+)", q).groups()) for q in lines if q.startswith("setpos ")]


def off(name):
    """noclip and god are switches, also with a 0 behind them ("noclip 0" can switch it ON), and the console answers late. setpos_exact also switches noclip ON when the place is partly inside something solid: stand free. So: do I fall, do I get hurt? 2027-01-01"""
    for _ in range(3):
        if name == "noclip": p = spots(console("setpos_exact -2000 -1250 200", "wait 0.8", "getpos")); good = p and p[0][2] < 150
        else: h = [int(re.search(r"health (\d+)", q)[1]) for q in console("say guns", "wait 0.3", "hurtme 10", "wait 0.3", "say guns", "wait 0.3") if "you: health" in q]; good = len(h) == 2 and h[1] < h[0]
        if good: return
        console(name, "wait 0.3")
    print("FAIL could not switch off", name)


if __name__ == "__main__":
    near = lambda p, q, r=60: math.hypot(p[0] - q[0], p[1] - q[1]) < r and abs(p[2] - 64 - q[2]) < 40; ok = lambda n, c, more="": print("ok  " if c else "FAIL", n, more)
    hitting = ["+attack", "wait 0.1", "-attack", "wait 0.7"]; you = lambda L: next((q for q in reversed(L) if "you: health" in q), ""); part = sys.argv[1] if len(sys.argv) > 1 else ""
    q = M["cells"][0]; side = lambda p: (p[0] - q["mid"][0]) * q["out"][0] + (p[1] - q["mid"][1]) * q["out"][1]; RUN = [f"setpos_exact {q['mid'][0] - q['out'][0] * 60:.1f} {q['mid'][1] - q['out'][1] * 60:.1f} 1;setang 0 {math.degrees(math.atan2(q['out'][1], q['out'][0])):.1f} 0", "wait 0.3", "+forward", "wait 0.9", "-forward", "getpos"]; DOOR = q
    console("-use", "wait 0.1", "-use", "-attack", "-forward", "-duck", "wait 0.2", "sv_cheats 1", "mp_warmup_end", "jointeam 2 1", "wait 1.5"); off("noclip"); off("god")
    if part != "guard":
        # three rounds: in which bed, and can I walk out after the cells opened (alone: 3 seconds)
        c = []
        for _ in range(3): c += ["mp_restartgame 1", "wait 2.6", "getpos"]
        c += ["wait 4", "say guns", "wait 0.6"]; L = console(*c); s = spots(L); beds = [next((b for b in M["beds"] if near(p, b["at"])), None) for p in s]; ok("every round in the inn", len(s) == 3 and all(beds))
        info = next((q for q in reversed(L) if "order:" in q), ""); order = [w.strip() for w in info.split("order:")[-1].split("|")[0].split(",")]; print("    ", info)
        # the four things, then into the hidden room
        c = []
        for n in order: c += use(PRESS[n], STAND[n])
        hid = next(q["at"] for q in M["lids"] if q.get("locked")); c += ["say guns", f"setpos_exact {hid[0]} {hid[1] - 50} -447;setang 0 90 0", "wait 0.4", "+forward", "wait 1", "-forward", "getpos"]
        L = console(*c); s = spots(L); ok("the hidden room opens, I walk in", s and s[0][1] > hid[1] + 40, s[:1]); ok("the scout is there", sum("hidden room" in q for q in L) == len(M["cache"]))
        # a door of the inn. I run against it from inside: closed at the start, open 3 seconds later when there is no guard. side = how far I got out of the room
        c = RUN
        L = console("mp_restartgame 1", "wait 7", *c); s = spots(L); ok("nobody is a guard: the doors open by themselves", len(s) == 1 and side(s[0]) > 30, [round(side(p)) for p in s])
        # the cover of the well: closed, broken with the knife, then I fall down
        v = next(l["at"] for l in M["lids"] if l["n"] == "well_cover"); stand = (v[0] - 84, v[1], 1); hitting = ["+attack", "wait 0.1", "-attack", "wait 0.7"]; over = [f"setpos_exact {v[0]} {v[1]} 30", "wait 1.6", "getpos"]
        L = console("slot3", "wait 1", *over, aim((v[0] - 34, v[1], v[2]), stand), "wait 0.5", *hitting * 7, *over); s = spots(L); ok("well: the cover holds, then the knife breaks it and I fall to the tunnel", len(s) == 2 and s[0][2] > 60 and s[1][2] < -300, [round(p[2]) for p in s])
        # suitcases: one of them has the pistol. Then the dumbwaiter takes it up
        cases = [p for p in M["press"] if p["kind"] == "case"]; you = lambda L: next((q for q in reversed(L) if "you: health" in q), ""); k = next((re.search(r"luggage: (\w+)", q)[1] for q in reversed(console("wait 16", "say guns", "wait 0.5")) if "luggage: " in q), "case_0"); q = next(p for p in cases if p["n"] == k)
        a_ = you(console(*use(q["at"], q["stand"]), *use(q["at"], q["stand"]), "say guns", "wait 0.5")); ok("suitcase " + k + " has the pistol", "hkp2000" in a_ and "knife" in a_, a_)
        d, u = (next(p for p in M["press"] if p["n"] == n) for n in ("lift_down", "lift_up")); L = console("slot2", "wait 1", *use(d["at"], d["stand"]), "say guns", "wait 5", "say guns", "wait 0.5"); ys = [q for q in L if "you: health" in q]; ok("dumbwaiter: the pistol goes up", len(ys) == 2 and "hkp2000" not in ys[0] and any("dumbwaiter" in q for q in L), ys[:1]); a_ = you(console(*use([u["at"][0], u["at"][1], u["at"][2] - 2], u["stand"]), "say guns", "wait 0.5")); ok("and can be taken there", "hkp2000" in a_, a_)
        # the prize: nothing through the glass, then broken
        z = next(w for w in M["stash"] if w["n"] == "prize"); at_, st_ = z["at"][0], (z["at"][0][0] + 76, z["at"][0][1], -31); a_ = you(console(*use(at_, st_), "say guns", "wait 0.5")); L = console("slot3", "wait 1", aim((at_[0] + 40, at_[1], 20), st_), "wait 0.5", *hitting * 7, *use(at_, st_), "say guns", "wait 0.5"); ok("prize: closed, then broken, then mine", a_ and "awp" not in a_ and "awp" in you(L), you(L))
    # as a guard: the one bell, from the gallery
    if part == "prisoner": sys.exit()
    c = RUN; b = PRESS["cells"]; sb = (b[0] + 38, b[1], 225); L = console("jointeam 3 1", "wait 1", "mp_restartgame 1", "wait 7", "say guns", "wait 0.3", *c, *use(b, sb), "wait 1", *c, *use(b, sb), "wait 1.2", *c); s = spots(L); ok("the bell opens and closes the inn", len(s) == 3 and side(s[0]) < 0 and side(s[1]) > 30 and side(s[2]) < 0, [round(side(p)) for p in s]); ok("guards start armed", any("health 150 armor 100" in q and "m4a1" in q and "deagle" in q for q in L), you(L))
    off("god")
    # armory and infirmary, still as a guard: two guns, armor, a grenade, then hurt on a bed, then medicine. "guns" in the chat also tells what I have
    R = {r["w"]: r["at"] for r in M["racks"]}; bed = M["heal"][0]; cab = M["cabinet"]; AN = math.radians(-10); off = lambda p, s, d: (p[0] + math.cos(AN) * s + math.sin(AN) * d, p[1] + math.sin(AN) * s - math.cos(AN) * d, 225)
    a_ = you(console("wait 1", *use(R["awp"], off(R["awp"], 0, -60)), *use(R["deagle"], off(R["deagle"], 60, 0)), *use(R["armor"], off(R["armor"], 0, 56)), *use(R["hegrenade"], off(R["hegrenade"], 0, 56)), "say guns", "wait 0.6")); ok("armory: awp, deagle, armor, grenade", all(w in a_ for w in ("awp", "deagle", "hegrenade", "armor 100")), a_)
    h = [int(re.search(r"health (\d+)", you(console(*c)) or "health -1")[1]) for c in ((f"setpos_exact {bed[0]} {bed[1]} {bed[2] + 1}", "hurtme 60", "say guns", "wait 0.5"), ("wait 4", "say guns", "wait 0.5"), ("wait 12", "say guns", "wait 0.5"))]; ok("a bed heals", 0 < h[0] < h[1] <= h[2], h)
    a_ = you(console(*use(cab, off(cab, 56, 0)), "say guns", "wait 0.6")); ok("medicine", "healthshot" in a_, a_)
