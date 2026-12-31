"""Test map of the twelve jails. They hang 1700 over a long plaza, six on each side, with the prisoners in them. Every jail plays its game there. OPEN: they fly down to their docks and the doors open.
First the models (draw.sh, jail_dragon.py, NOTES.md), then build.sh jails. The script moves every part of the jails, nothing has a parent."""
import os, struct, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from common import *
import art, ui, heaven as h
from heaven import MARBLE, GOLD, PAVE
f3 = lambda v: "[%.6f %.6f %.6f 0.000000]" % (tuple(v) if isinstance(v, tuple) else (v,) * 3); load = lambda n: json.load(open(os.path.join(OUT, "models", "jails", n + ".json")))
def looks():
    """materials of the jails: one set for all of them"""
    import numpy as np; from PIL import Image
    d = os.path.join(OUT, "materials", "jails"); os.makedirs(d, exist_ok=True); n = 512; y, x = np.mgrid[:n, :n] / n; plank = np.floor(y * 8); e = np.abs(y * 8 % 1 - .5) * 2; grain = art.noise(n, 61, 2, (1, 9)); tone = np.array([.86, 1.06, .94, 1.12, .9, 1.02, 1.1, .96])[plank.astype(int)]; w = np.array((104, 62, 36.)) * (tone * (.72 + .55 * grain) * np.where(e > .94, .4, 1))[..., None]; Image.fromarray(np.clip(w, 0, 255).astype("u1")).save(os.path.join(d, "wood_color.png"))
    m = (np.asarray(Image.open(os.path.join(OUT, "materials", "sky_games", "h_marble_color.png")).convert("RGB")) / 255.) ** 2.2 * np.array((.60, .60, .63)); Image.fromarray((np.clip(m, 0, 1) ** (1 / 2.2) * 255).astype("u1")).save(os.path.join(d, "marble_color.png"))        # darker than in the hub: in the sun it was only white
    LOOK = dict(marble=("materials/jails/marble_color.png", .3, 0, 0), warm=((.62, .52, .40), .4, 0, 0), dark=((.10, .09, .10), .4, 0, 0), gold=((.96, .67, .35), .22, .75, .06), egg=((.26, .05, .08), .16, 0, 0), ember=((1, .22, .03), .5, 0, 1), burnt=((.10, .08, .07), .8, 0, 0), bone=((.7, .62, .47), .5, 0, 0), wood=("materials/jails/wood_color.png", .55, 0, 0),
        red=((.36, .012, .02), .7, 0, 0), straw=((.55, .36, .12), .8, 0, 0), silk=((.62, .61, .65), .6, 0, 0), purple=((.62, .16, 1), .4, 0, .8), moss=((.07, .16, .04), .9, 0, 0), iron=((.12, .12, .13), .4, .5, 0), scale=((.03, .24, .13), .25, 0, 0), chitin=((.05, .018, .03), .2, 0, 0), amber=((1, .55, .12), .4, 0, .8), mask=((.60, .52, .42), .4, 0, 0), arm=((.34, .07, .27), .25, 0, 0), arm_=((.42, .06, .16), .3, 0, 0), purple_=((.12, .03, .2), .7, 0, 0), rune_=((.5, .62, .68), .4, 0, 0),
        leaf=((.07, .24, .045), .45, 0, 0), leaf_=((.16, .36, .06), .45, 0, 0), bark=((.12, .08, .045), .85, 0, 0), ivory=((.84, .80, .70), .25, 0, 0), ebony=((.018, .015, .018), .18, 0, 0))
    for m, (c, r, metal, light) in LOOK.items():
        k = dict(Shader="csgo_vertexlitgeneric.vfx", TextureColor=c if isinstance(c, str) else f3(c), TextureNormal="[0.501961 0.501961 0.996078 1.000000]", TextureAmbientOcclusion="materials/default/default_ao.tga", TextureRoughness=f3(r), TextureMetalness=f3(metal), F_SPECULAR_DIRECT=1, F_SPECULAR_INDIRECT=1, **(dict(F_SELF_ILLUM=1, TextureSelfIllumMask=f3(light)) if light else {})); put(f"materials/jails/{m}.vmat", '"Layer0"\n{\n' + "".join(f'\t"{a}"\t\t"{v}"\n' for a, v in k.items()) + "}\n")
    put("materials/jails/rune.vmat", '"Layer0"\n{\n\t"Shader"\t\t"csgo_unlitgeneric.vfx"\n\t"F_UNLIT"\t\t"1"\n\t"TextureColor"\t\t"[0.550000 0.880000 1.000000 1.000000]"\n\t"F_BLEND_MODE"\t\t"0"\n}\n')
    for m, (c, see) in dict(glass=((.70, .88, 1), .16), water=((.05, .30, .34), .78), honey=((1, .66, .24), .42)).items(): put(f"materials/jails/{m}.vmat", f'"Layer0"\n{{\n\t"Shader"\t\t"csgo_unlitgeneric.vfx"\n\t"F_UNLIT"\t\t"1"\n\t"TextureColor"\t\t"[{c[0]:.6f} {c[1]:.6f} {c[2]:.6f} 1.000000]"\n\t"F_BLEND_MODE"\t\t"1"\n\t"F_RENDER_BACKFACES"\t\t"1"\n\t"TextureTranslucency"\t\t"[{see:.6f} {see:.6f} {see:.6f} 0.000000]"\n}}\n')
def dragon():
    """the Dragon is older and has its own file: the same data as the others, and the places of the coins, away from bowls and chests"""
    D = load("dragon"); piece = lambda tag, model, off=(0, 0, 0), size=1, move=None: dict(tag=tag, model=model, off=list(off), yaw=0, size=size, solid=6, move=move); R = D["top"]; near = lambda p, l, d: any(math.dist(p, q[:2]) < d for q in l)
    P = [h.P2(r, a) for r, n, s in ((126, 10, 0), (166, 12, 15), (204, 12, 0)) for a in (s + 360 * i / n for i in range(n))]; spots = [[round(x, 1), round(y, 1), 30] for x, y in P if not near((x, y), D["bowls"], 46) and not near((x, y), D["chests"], 52)] + [[*(round(v, 1) for v in h.P2(58, 60 * i + 30)), 50] for i in range(6)]
    J = dict(name="dragon", people=4, door=D["hinge"], front=R + 20, side=R + 30, cell=[D["inside"] - 6] * 2, round=D["inside"], lamps=[[*h.P2(120, 45 + 90 * i), 150] for i in range(4)], spots=spots, burn=[[x, y] for x, y, _ in D["bowls"]], fires=[[x, y, 42] for x, y, _ in D["bowls"]], spawn=[[172, 34], [172, -34], [0, 172], [0, -172]], check=[["floor", 215, 0, 60, -2, 2], ["hill", 40, 0, 150, 15, 45], ["roof", -120, 0, 700, 170, 520], ["edge", 330, 60, 60, -2, 2]])
    J["pieces"] = [piece(n, f"models/jails/dragon_{n}.vmdl") for n in ("jail", "things", "hoard")] + [piece("monster", "models/dragon/head.vmdl", D["head"], D["size"], "breathe")]; J["extra"] = [("coin", "dragon_coin", [[*p, 0] for p in spots[:10]], True)]; return J
def jail(n):
    if n == "dragon": return dragon()
    J = load(n); J["lamps"] = [J["lamp"]]; J["extra"] = dict(mask=[("small", "mask_small", J.get("masks"), False)] + [(f"odd{k}", f"mask_odd{k}", [[0, 0, 80, 0]], True) for k in range(J.get("odd", 0))], hand=[("cross", "hand_cross", [[0, 0, 44, 0]] * 5, True), ("round", "hand_round", [[0, 0, 44, 0]] * 5, True)], whale=[("white", "whale_white", J.get("white"), False), ("black", "whale_black", J.get("black"), False)], kraken=[("field", "kraken_field", [[0, 0, 0, 60 * i] for i in range(6)], True), ("arm", "kraken_arm", [[0, 0, -160, 60 * i] for i in range(5)], True)]).get(n, []); return J
def box(n, J):
    """lowest and highest corner of a jail with its monster, for the dance: nothing may touch"""
    import numpy as np; M = os.path.join(OUT, "models"); m = next(q for q in J["pieces"] if q["tag"] == "monster"); read = lambda f: np.array([[float(v) for v in l.split()[1:4]] for l in open(os.path.join(M, f), encoding="utf8") if l.startswith("v ")])[:, [2, 0, 1]]
    a = read(f"jails/{n}_jail.obj"); b = read(m["model"][7:-5] + ".obj") * m["size"]; t = math.radians(m.get("pitch", 0)); b = np.stack([b[:, 0] * math.cos(t) + b[:, 2] * math.sin(t), b[:, 1], b[:, 2] * math.cos(t) - b[:, 0] * math.sin(t)], 1) + np.array(m["off"]); v = np.vstack([a, b]); lo, hi = v.min(0), v.max(0); hi[0] = max(hi[0], J["front"]); return [[round(float(x)) for x in lo], [round(float(x)) for x in hi]]
W, HIGH, GAP = 440, 1700, 110; ROWS = (("eye", "wolf", "dragon", "spider", "whale", "moth"), ("crown", "ram", "hand", "serpent", "kraken", "mask")); g = Game("jails"); JAILS = []; T_ = []; VIEWS = []
PATH = [(-700, 0, HIGH), (-1500, 0, 900), (-900, 0, 0), (0, 0, 0)]          # seen from the dock. The way down is a curve: at the end it slides into the dock from behind
sides = lambda J, s: (lambda q: q if s > 0 else (-q[1], -q[0]))(J["side"] if isinstance(J["side"], (list, tuple)) else (-J["side"], J["side"]))
def moving(name, model, at, yaw, size=1.0, solid=6, off=False, pitch=0):
    k = g.b.point(dict(classname="prop_dynamic", targetname=name, model=model, solid=solid, disableshadows=0, StartDisabled=int(off), skin=0, fademindist=-1, fademaxdist=0, fadescale=1, rendercolor="255 255 255", renderamt=255), at, (pitch, yaw, 0)); g.E[k]["a"]["scales"][1] = struct.pack("<3f", size, size, size)
for s, row in zip((1, -1), ROWS):
    L = [(jail(n), n) for n in row]; long = sum(b - a for J, _ in L for a, b in (sides(J, s),)) + GAP * (len(L) - 1); y = -long / 2
    for J, n in L:
        a, b = sides(J, s); dock = [-s * (W + J["front"]), round(y - a), 0]; y += b - a + GAP; up = [dock[0] + s * PATH[0][0], dock[1], HIGH]; w = lambda q: (up[0] + s * q[0], up[1] + s * q[1], up[2] + q[2]); P = []; yaw0 = 0 if s > 0 else 180
        def piece(tag, model, off, yaw=0, size=1, solid=6, move=None, hidden=False, pitch=0): moving(f"{n}_{tag}", model, w(off), yaw + yaw0, size, solid, hidden, pitch); P.append([tag, *(round(float(v), 2) for v in off), yaw, 0, move or 0, pitch])
        for q in J["pieces"]: piece(q["tag"], q["model"], q["off"], q["yaw"], q["size"], q["solid"], q["move"], False, q.get("pitch", 0))
        for tag, model, at, hidden in J["extra"]: [piece(f"{tag}_{i}", f"models/jails/{model}.vmdl", p[:3], p[3], 1, 0, None, hidden) for i, p in enumerate(at)]
        for i, t in enumerate((45, -45)): piece(f"door_{i}", "models/jails/dragon_door.vmdl", (J["door"], t, 0), 180 * i)
        for i, p in enumerate(J["lamps"]): g.lamp(w(p), 260 if len(J["lamps"]) > 1 else 520, 520, "200 150 255" if J.get("purple") else "255 214 160", f"{n}_lamp_{i}", True); P.append([f"lamp_{i}", *p, 0, 0, 0])
        for i, p in enumerate(J.get("fires", [])): g.fx(f"{n}_fire_{i}", "particles/burning_fx/env_fire_tiny.vpcf", w(p)); setp(g.E, g.E[g.b.kids[-1]], "start_active", 1); P.append([f"fire_{i}", *p, 0, 0, 0])
        sign = [J["door"] - 34, 0, 156]; g.text("E: TEST MENU", w(sign), 180 + yaw0, .1, "255 225 150 255", f"{n}_sign", 64); P.append(["sign", *sign, 270, 90, 0])
        T_ += [(*w((x, y_, 4)), math.degrees(math.atan2(-y_, -x)) + yaw0) for x, y_ in J["spawn"][:J["people"]]]
        d = dict(name=n, s=s, dock=dock, front=J["front"], side=[a if s > 0 else -b, b if s > 0 else -a], cell=J["cell"], spawn=J["spawn"], sign=sign, lamps=len(J["lamps"]), pieces=P, check=J["check"], box=box(n, J), purple=J.get("purple", 0)); d.update({k: J[k] for k in ("round", "use", "masks", "keys", "board", "spots", "travel", "odd", "piano", "burn") if k in J}); JAILS.append(d)
        e = w((J["front"] + 660, -640, 330)); t = w((-20, 0, 110)); VIEWS.append("%s %d %d %d 14 %d" % (n, *e, math.degrees(math.atan2(t[1] - e[1], t[0] - e[0])))); e = w((J["door"] * .45, 14, 66)); m = next(q["off"] for q in J["pieces"] if q["tag"] == "monster"); t = w((m[0], m[1], min(m[2], 90 + .8 * abs(m[0] - J["door"])))); VIEWS.append("%s_in %d %d %d %d %d" % (n, *e, -math.degrees(math.atan2(t[2] - e[2], math.dist(t[:2], e[:2]))), math.degrees(math.atan2(t[1] - e[1], t[0] - e[0]))))          # inside: at the monster
# ---------------------------------------------------------------- the plaza: a long square with twelve docks
END = max(abs(j["dock"][1]) + max(abs(v) for v in j["side"]) for j in JAILS) + 40; CLIP = "materials/tools/toolsplayerclip.vmat"; ys = [-END + 2 * END * i / 8 for i in range(9)]
for a, b in zip(ys, ys[1:]): h.poly(g, [(-W, a), (W, a), (W, b), (-W, b)], -40, 0, PAVE, MARBLE)
for s in (1, -1):
    hole = sorted((j["dock"][1] - (430 if j["name"] == "dragon" else 78), j["dock"][1] + (430 if j["name"] == "dragon" else 78)) for j in JAILS if j["s"] == s); edges = [-END] + [v for q in hole for v in q] + [END]
    for a, b in zip(edges[::2], edges[1::2]): x = sorted((-s * W, -s * (W - 16))); g.block((x[0], a, 0), (x[1], b, 42), MARBLE); g.block((x[0] - 1, a, 42), (x[1] + 1, b, 46), GOLD); g.block((x[0], a, 46), (x[1], b, 500), CLIP)
for lo, hi in ((-END, -END + 16), (END - 16, END)): g.block((-W + 16, lo, 0), (W - 16, hi, 42), MARBLE); g.block((-W + 16, lo, 42), (W - 16, hi, 500), CLIP)
for j in JAILS:
    x, y = -j["s"] * (W - 60), j["dock"][1]; wide = 460 if j["name"] == "dragon" else 150; [h.column(g, x, y + k * wide, 0, 210, 20) for k in (-1, 1)]; g.block((x - 12, y - wide - 24, 210), (x + 12, y + wide + 24, 238), MARBLE); g.block((x - 14, y - wide - 26, 238), (x + 14, y + wide + 26, 246), GOLD); g.text(j["name"].upper(), (x + j["s"] * 13.5, y, 224), 0 if j["s"] > 0 else 180, .36, "120 84 24 255", "", 64)
D = next(j for j in JAILS if j["name"] == "dragon"); A0, STEP = 76, 8; R0, R1 = D["front"] - 41, D["front"] - 14; cx, cy = D["dock"][0], D["dock"][1]; arc = [-A0 + STEP * i for i in range(2 * A0 // STEP + 1)]; at = lambda p: (cx + p[0], cy + p[1])
def edge(a): c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); k = min(D["front"] / c, 430 / max(1e-6, abs(s))); return (k * c, k * s)
for a, b in zip(arc, arc[1:]):          # the half round bay of the Dragon, its lip lies over the first step of the jail
    h.poly(g, [at(h.P2(R0, a)), at(h.P2(R1 + 2, a)), at(h.P2(R1 + 2, b)), at(h.P2(R0, b))], -6, 0, GOLD); q0, q1 = edge(a), edge(b); h.poly(g, [at(p) for p in [h.P2(R1, a), q0] + ([(D["front"], math.copysign(430, a))] if (abs(q0[0] - D["front"]) < 1) != (abs(q1[0] - D["front"]) < 1) else []) + [q1, h.P2(R1, b)]], -40, 0, PAVE, MARBLE)
h.desk(g, 0, -70, 0, 270); g.block((-20, 60, 0), (20, 100, 40), MARBLE); g.block((-24, 56, 40), (24, 104, 46), GOLD); g.model("prism_a", (0, 80, 58), 0, .4, solid=False) if "prism_a" in own_models() else None; g.text("OPEN ALL", (0, 54, 26), 270, .16, "255 215 120 255", "open_text", 64)
for i in range(6): g.fx(f"breath_{i}", "particles/burning_fx/env_fire_small.vpcf", (0, 0, -900))
g.b.point(dict(classname="info_target", targetname="scope"), (0, 0, 900))
art.sky(g, (0, 0), tint="255 236 214", haze="255 226 190"); g.skylight = ".8"; g.b.probe((-W, -END, -20), (W, END, 420), 96); g.b.cubemap((0, 0, 130), (-2200, -END - 400, -900), (2200, END + 400, 900), 3); [g.b.cubemap((0, k * END * .62, 130), (-2200, k * END * .62 - END * .38, -900), (2200, k * END * .62 + END * .38, 900), 2) for k in (-1, 1)]
for s in (-1, 1): x = sorted((s * W, s * 2300)); g.b.probe((x[0], -END - 200, -760), (x[1], END + 200, 2500), 160)
g.b.probe((-4600, -4600, 900), (4600, 4600, 4000), 320); g.b.cubemap((0, 0, 2100), (-4600, -4600, 900), (4600, 4600, 4000), 1)          # the sky where the jails hang and dance: random places, so one light and one reflection for all of it
BELL = "ambient/common/tones/brass_bell_"
for n, f, far, v, p in (("growl", [f"ambient/common/animal/dog_growl_behind_wall_{i}" for i in (1, 2, 3)], 2500, 1, .5), ("howl", [f"ambient/common/animal/wolf_0{i}" for i in (1, 2, 3)], 2500, .8, .8), ("caught", "ui/armsrace_kill_01", 1500, .8, .6), ("coin", "ui/coin_pickup_01", 900, .5, 1.2), ("beep", "ui/counter_beep", 1500, .5, .9), ("go", "ui/counter_beep_done", 1500, .7, 1), ("win", "ui/armsrace_level_up_e", 1800, .8, 1), ("click", "ui/menu_accept", 500, .6, 1), ("horn", "ambient/cbble/chain_gate_b_02", 9000, 1, .7), ("wind", "ambient/common/wind/wind_gust_02", 4000, .8, .8), ("land", "ambient/cbble/chain_gate_a_03", 3000, 1, .8), ("gate", "doors/metal_door_open_01", 1500, .9, .9), ("fire", "ambient/common/energy/zap3", 2000, .8, .6),
    ("chain", "ambient/cbble/chain_gate_a_05", 1500, .8, 1.2), ("gong", BELL + "c", 4000, 1, .5), ("tone_0", BELL + "c", 1800, .9, 1), ("tone_1", BELL + "d", 1800, .9, 1.12), ("tone_2", BELL + "e", 1800, .9, 1.26), ("tone_3", BELL + "f", 1800, .9, 1.5), *((f"piano_{i}", "jails/piano", 2200, .8, round(2 ** ((i - 6) / 12), 4)) for i in range(13)), ("sizzle", [f"player/burn_damage{i}" for i in range(1, 6)], 900, .7, 1), ("crack", "physics/glass/glass_bottle_break1", 1500, .9, .7), ("chime", "ambient/common/tones/windchime1", 1200, .8, 1)): g.sound(n, f, far, v, p)
extra = f'<Panel id="gold" class="Gold Off" hittest="false">{ui.T("state", "State")}<Panel class="Row">{ui.T("own", "Own")}{ui.T("best", "Best")}{ui.T("left", "LeftT")}</Panel></Panel>'
css = """.Gold { horizontal-align: center; margin-top: 96px; padding: 8px 24px; flow-children: down; BOX border: 3px solid #40c060; }
.Gold.Off { visibility: collapse; }
.Gold.Stir { border: 3px solid #ffc030; }
.Gold.Look { border: 3px solid #ff3030; background-color: #5a0808f0; }
.State { horizontal-align: center; font-size: 34px; font-weight: bold; color: white; }
.Own { width: 170px; font-size: 24px; color: #ffd86a; font-weight: bold; }
.Best { width: 210px; font-size: 24px; color: #b9c0d8; }
.LeftT { width: 60px; font-size: 24px; color: white; text-align: right; }
"""
TESTS = [("go" + j["name"], j["name"].upper()) for j in JAILS] + [("bots", "8 BOTS T"), ("cts", "3 BOTS CT"), ("kick", "KICK BOTS"), ("fire", "FIRE BREATH"), ("charge", "CHARGE"), ("open", "OPEN ALL"), ("again", "NEW ROUND")]
g.hud("jails", ui.layout("jails", "THE TWELVE JAILS", 4, 2, 0, extra, TESTS), ui.style(css)); CT = [(70 * (i % 3) - 70, 260 + 80 * (i // 3), 4, 270) for i in range(12)]; VIEWS += ["plaza 0 %d 260 8 90" % (-END + 60), "docks 300 0 120 -4 150"]
if __name__ == "__main__":
    if "--script" not in sys.argv: art.materials(); h.materials(); looks(); sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "monsters")); __import__("skins").make(OUT); __import__("sounds").make(os.path.join(OUT, "sounds", "jails"))
    with open(os.path.join(HERE, "pictures", "jails.txt"), "w", newline="\n") as f: f.write("\n".join(VIEWS) + "\n")
    print(len(T_), "places for T, plaza", round(2 * END), "long,", sum(len(j["pieces"]) for j in JAILS), "parts")
    g.finish(dict(jails=JAILS, path=PATH, end=round(END), desks=[[0, -70, 42]], open=[0, 80, 40], back=[[90 * (i % 4) - 135, 160 + 80 * (i // 4), 4] for i in range(8)]), T_, CT, moon=dict(brightness="1.8", color="255 232 205", skyintensity="1.1"), sun=(50, 104))
