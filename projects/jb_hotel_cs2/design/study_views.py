"""Camera places for maps without cameras: the middle of the rooms, where the author put the reflection points.    python study_views.py FILE.vpk [COUNT]    prints NAME x y z pitch yaw"""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../tools")); import source2 as s2
num = lambda v: [float(x) for x in (v if isinstance(v, (list, tuple)) else str(v).split())][:3]
E = s2.entities(s2.files(sys.argv[1])); n = int(sys.argv[2]) if len(sys.argv) > 2 else 8; L = []
S = [num(e["origin"]) for e in E if str(e.get("classname", "")).startswith("info_player_")] + [num(e["origin"]) for e in E if e.get("classname") == "info_deathmatch_spawn"]; mid = [sum(s[i] for s in S) / len(S) for i in (0, 1)]; far = max(math.dist(s[:2], mid) for s in S) + 900
for e in E:
    if e.get("classname") not in ("env_cubemap_box", "env_cubemap"): continue
    o = num(e["origin"]); lo, hi = [num(e.get(k, "0 0 0")) for k in ("box_mins", "box_maxs")]; a = [hi[0], hi[1], -lo[0], -lo[1]]; size = (hi[0] - lo[0]) * (hi[1] - lo[1])
    if math.dist(o[:2], mid) > far or size < 250 ** 2: continue
    L.append((size, o, (0, 90, 180, 270)[a.index(max(a))] + 18))
L.sort(key=lambda q: abs(math.log(q[0] / 700 ** 2))); got = []
for s, o, y in L:
    if all(math.dist(o, g[0]) > 380 for g in got) and len(got) < n: got.append((o, y))
for o, y in [(s, 0) for s in S]:
    if len(got) < n and all(math.dist(o, g[0]) > 700 for g in got): got.append(([o[0], o[1], o[2] + 64], math.degrees(math.atan2(mid[1] - o[1], mid[0] - o[0]))))
for i, (o, y) in enumerate(got): print(f"{i} {o[0]:.0f} {o[1]:.0f} {o[2]:.0f} 3 {y:.0f}")
