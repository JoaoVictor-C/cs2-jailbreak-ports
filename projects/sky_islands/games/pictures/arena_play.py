"""Tests the ground of the arena for real in the running CS2 (map district1 loaded, I am alone on it): dropped at many places I must stand at the planned height, then I walk the main ways with W, then I fall into the broken part and come back.
    python projects/sky_islands/games/pictures/arena_play.py"""
import os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(H, "../../../../tools"), os.path.join(H, ".."), os.path.join(H, "../district1")]; from cs2_console import Game; import arena_ground as A
g = Game(); g.hear(.3); S, Q, J = A.S, A.Q, A.J
def where(): g.send("getpos_exact"); q = re.findall(r"setpos_exact (\S+) (\S+) ([^;\s]+)", g.hear(.35)); return [round(float(v)) for v in q[-1]] if q else None
def put(x, y, z, yaw=90): g.send("noclip 1"); g.send(f"setpos_exact {x} {y} {z}; setang_exact 0 {yaw} 0"); g.hear(.15); g.send("noclip 0")
for c in ("sv_cheats 1", "god", "jointeam 2 1"): g.send(c); g.hear(.2)
P = [("road", -4840, 1700, 0), ("forecourt", -4700, 2150, 0), ("row", S[0] - 1450, S[1], None), ("way around the field", S[0] - 700, S[1] - 712, None), ("field", S[0] + 90, S[1] + 60, -160), ("goal west", S[0] - 1160, S[1], -160), ("goal east", S[0] + 1160, S[1], -160), ("gallery", S[0], S[1] - 860, 192), ("bridge west", -5900, 2348, 192), ("bridge east", -3400, 2372, 192),
     ("hill", -7000, 2450, 96), ("ring of slither", Q[0] + 730, Q[1], 100), ("pulpit", Q[0], 2550, 192), ("hill north", Q[0] - 220, 4500, 96), ("low land", -2650, 2700, -96), ("south bank", J[0], J[1] - 400, -96), ("north bank", J[0], J[1] + 400, -96), ("far land", J[0] + 20, 3930, -96), ("lookout", J[0] - 40, J[1] - 700, 192), ("feather bridge", -3000, 4560, None), ("north rim", -4900, 4720, 0)]
bad = 0
for n, x, y, z in P:
    z = z if z is not None else -36 if n == "feather bridge" else A.height(x, y); put(x, y, z + 40); g.hear(1.3); q = where(); ok = q and abs(q[2] - z) < 6 and abs(q[0] - x) + abs(q[1] - y) < 40; bad += not ok; print("ok  " if ok else "FAIL", n, "planned", z, "stands at", q)
WALK = [("gate to the field", (-4730, 1500, 20, 90), 9, lambda q: q[1] > 2650 and q[2] < -100), ("up to Slither", (-6330, 3300, 20, 180), 3, lambda q: q[2] > 90), ("down to Longjump", (-3060, 2680, 20, 0), 5, lambda q: q[2] < -75), ("feather to the north", (-3560, 4722, 0, 176.5), 3, lambda q: q[0] < -4080 and q[2] > -10), ("stair to the gallery", (-4495, 2060, 20, 90), 3, lambda q: q[2] > 185), ("stair of the lookout", (-248, 2690, -80, 180), 3.5, lambda q: q[2] > 185), ("bridge down to the hill", (-6500, 2490, 200, 150), 3, lambda q: q[2] < 100), ("stair to the pulpit", (-8206, 2545, 110, 180), 2.6, lambda q: q[2] > 185)]
for n, (x, y, z, yaw), t, good in WALK: put(x, y, z, yaw); g.hear(.5); g.send("+forward"); g.hear(t); g.send("-forward"); g.hear(.2); q = where(); ok = q and good(q); bad += not ok; print("ok  " if ok else "FAIL", "walk:", n, q)
put(-3300, 4350, -300); log = g.hear(3); q = where(); ok = q and q[1] > 2000 and q[1] < 2400 and q[2] == 0 or q and abs(q[2]) < 6 and 2000 < q[1] < 2400; bad += not ok; print("ok  " if ok else "FAIL", "after the fall", q); print(bad, "failed"); g.send("noclip 0")
