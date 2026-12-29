"""Gartic: a big canvas, three rows for the ones who guess, a gallery for the guards. The ink = the line pieces of the paint room of Undertale.
    python build_gartic.py [--script]      then classics.sh gartic"""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from classic import *
Y1 = -560; X = 620; g, T = begin("gartic", Y1, doors=[(-600, -480), (480, 600)]); PAPER, X0, X1, Z0, Z1 = 400, -256, 256, 104, 392; STEPS = [0, .5, 1, 2, 4, 8, 16, 32, 64]
for x0 in (-X, 0):
    for y0 in (Y1, Y1 + 340, Y1 + 680): slab(g, (x0, y0, -40), (x0 + X, y0 + 340, 0))
Y2 = Y1 + 1020; art.island(g, art.ring(-X - 40, Y1 + 20, X + 40, Y2 + 40, 36, 8, .03, cut=1.3), -41, 800, 8, IVORY, rock=IVORY)
for lo, hi in (((-X, Y2 - 14), (X, Y2)), ((-X, Y1), (-X + 14, Y2 - 14)), ((X - 14, Y1), (X, Y2 - 14))): g.block((*lo, 0), (*hi, 34), MARBLE); gold(g, (lo[0] - 3, lo[1] - 3, 34), (hi[0] + 3, hi[1] + 3, 40)); g.block((*lo, 40), (*hi, 700), CLIP)
# the canvas with a golden frame, between two columns
g.block((X0 - 24, PAPER + 2, 80), (X1 + 24, PAPER + 22, Z1 + 24), MARBLE); g.b.link(g.cubes([((X0, PAPER + .4, Z0), (X1, PAPER + 1.6, Z1))], M("ga_paper")))
for lo, hi in (((X0 - 26, Z1), (X1 + 26, Z1 + 26)), ((X0 - 26, Z0 - 26), (X1 + 26, Z0)), ((X0 - 26, Z0), (X0, Z1)), ((X1, Z0), (X1 + 26, Z1))): gold(g, (lo[0], PAPER - 5, lo[1]), (hi[0], PAPER + 1.9, hi[1]))
g.block((X0 + 40, PAPER + 2, 0), (X1 - 40, PAPER + 22, 80), MARBLE); [(h.column(g, s * 420, PAPER + 12, 0, 430, 26), h.torus(g, (s * 420, PAPER + 12, 446), 40, 5, (0, 0, 1), SHINE, 28, 8)) for s in (-1, 1)]
# colors and tools on both sides of the paper: aim and click
INK = [(12, 12, 14), (255, 255, 255), (230, 30, 40), (255, 140, 20), (255, 220, 40), (40, 180, 70), (110, 205, 255), (35, 70, 220), (140, 60, 200), (255, 130, 180), (120, 70, 30), (128, 132, 140)]; TOOLS = []
def tool(kind, value, x, z, w=15): g.brush(f"tool_{len(TOOLS)}", [g.cubes([((x - w, PAPER - 7, z - 15), (x + w, PAPER - 4, z + 15))], WHITE)], solid=False, at=(0, 0, 0)); g.b.link(g.cubes([((x - w - 3, PAPER - 4, z - 18), (x + w + 3, PAPER - 3.2, z + 18))], M("dark"))); TOOLS.append([kind, value, x, z, w])
for i in range(12): tool("color", i, X0 - 92 + 40 * (i % 2), Z1 - 24 - 46 * (i // 2))
for i, (k, v, t) in enumerate((("size", 0, "thin"), ("size", 1, "normal"), ("size", 2, "thick"), ("rubber", 0, "eraser"), ("undo", 0, "undo"), ("clear", 0, "clear"))): tool(k, v, X1 + 74, Z1 - 24 - 46 * i, 40); g.text(t, (X1 + 74, PAPER - 8, Z1 - 24 - 46 * i), 270, .2, "20 24 40 255")
g.block((X0 - 122, PAPER + 2, 80), (X0 - 26.2, PAPER + 10, Z1 + 10), M("dark")); g.block((X1 + 26.2, PAPER + 2, 80), (X1 + 122, PAPER + 10, Z1 + 10), M("dark"))
h.disc(g, (0, 170), 60, .2, 1.4, PLAZA, GOLD, 40, True, physics="none"); g.text("", (0, PAPER - 6, Z1 + 60), 270, .5, "255 205 100 255", "clue", 60)
for j in range(len(STEPS)): g.b.point(dict(classname="prop_dynamic", targetname=f"ink_piece{j}", model=f"models/sky/ink{j}.vmdl", solid=0, StartDisabled=0, disableshadows=1, rendercolor="255 255 255", renderamt=255), (0, PAPER + 60, -300)); g.b.point(dict(classname="point_template", targetname=f"make_ink{j}", Template01=f"ink_piece{j}", spawnflags=2), (0, PAPER + 60, -300))
# rows: the ones behind stand higher. The last one, much higher, is for the guards, with two stairs
SEATS = []
for r, y in enumerate((-120, -210, -300)):
    z = 32 * (r + 1); g.block((-470, y - 45, 0), (470, y + 45, z), MARBLE); gold(g, (-472, y + 45.2, z - 5), (472, y + 47, z))
    SEATS += [[-429 + 78 * i, y, z + 4] for i in range(12)]
for r in range(6): [g.block((-560, -75 - 45 * (r + 1), 0), (-470, -75 - 45 * r, 16 * (r + 1)), PAVE)]        # stair to the rows, in the west
top = 176; n = 11
for i in range(n): g.block((470, -75 - 28 * (i + 1), 0), (560, -75 - 28 * i, 16 * (i + 1)), PAVE)
gy0, gy1 = -75 - 28 * n - 90, -75 - 28 * n; g.block((-560, gy0, top - 20), (560, gy1, top), PAVE); gold(g, (-563, gy0 - 3, top - 28), (563, gy1 + 3, top - 20.3))
for lo, hi in (((-560, gy1 - 8), (470, gy1)), ((-560, gy0), (560, gy0 + 8)), ((-560, gy0 + 8), (-552, gy1 - 8)), ((552, gy0 + 8), (560, gy1))): g.block((*lo, top), (*hi, top + 34), MARBLE); gold(g, (lo[0] - 2, lo[1] - 2, top + 34), (hi[0] + 2, hi[1] + 2, top + 39))
for x in (-540, -180, 180, 540): h.column(g, x, (gy0 + gy1) / 2, 0, top - 28, 20)
for x in range(-560, 561, 280): h.cloud(g, x, Y2 + 80, -120, 230, g.rnd, balls=5)
for s in (-1, 1): g.model("paint_pots", (s * 300, 250, 0), 200 * s, 1.0, solid=False)
g.model("easel", (-470, 230, 0), 300, 1.0, solid=False)
LINES = sign(g, Y2 + 20, 560, False); art.sky(g, (0, 0), tint="255 236 214", haze="255 226 190"); lights(g, [(-300, 100, 420), (300, 100, 420), (-300, -300, 420), (300, -300, 420)]); h.finale(g)
for n_, f, far, v, p in (("good", "ui/armsrace_level_up_e", 3000, .6, 1.3), ("bad", "ui/armsrace_kill_01", 300, .3, .9), ("letter", "ui/menu_accept", 200, .3, 1.5)): g.sound(n_, f, far, v, p)
W, B = ui.W, lambda i, c, x: f'<Button id="{i}" class="{c}">{x}</Button>'
extra = (f'<Panel id="bar" class="Bar Off" hittest="false">{ui.T("clock", "Clock")}{ui.T("info", "Info")}{ui.T("points", "Points")}</Panel>'
    + f'<Panel id="words" class="Words Off">{W("PICK A WORD", "Title")}<Panel class="Row">' + "".join(B(f"w{i}", "Word", ui.T(f"wt{i}", "BtnText")) for i in range(3)) + "</Panel></Panel>"
    + f'<Panel id="guess" class="Guess Off">{ui.T("slots", "Slots")}{ui.T("clue_", "ClueText")}' + "".join('<Panel class="Row Mid">' + "".join(B(f"l{i}", "Letter", ui.T(f"lt{i}", "LetterText")) for i in range(a, a + 7)) + "</Panel>" for a in (0, 7)) + f'<Panel class="Row Mid">{B("back", "Small", W("BACK"))}{B("lang", "Small", ui.T("langtext", "BtnText"))}{B("hide", "Small", W("HIDE (R)"))}</Panel></Panel>')
css = """.Bar { horizontal-align: center; margin-top: 60px; padding: 10px 24px; flow-children: right; BOX opacity: 1; SOFT }
.Bar.Off { opacity: 0; }
.Clock { width: 80px; font-size: 40px; font-weight: bold; color: #ffd86a; vertical-align: center; }
.Info { width: 520px; font-size: 25px; vertical-align: center; text-align: center; }
.Points { width: 150px; font-size: 25px; font-weight: bold; vertical-align: center; text-align: right; }
.Words { horizontal-align: center; vertical-align: center; padding: 24px 30px; flow-children: down; BOX }
.Words.Off { visibility: collapse; }
.Word { width: 340px; height: 90px; margin: 8px; border-radius: 8px; background-color: #1f9d46; }
.Word:hover { background-color: #2cc95b; }
.Guess { horizontal-align: center; vertical-align: bottom; margin-bottom: 60px; padding: 12px 24px; flow-children: down; BOX }
.Guess.Off { visibility: collapse; }
.Slots { horizontal-align: center; font-size: 46px; font-weight: bold; }
.ClueText { horizontal-align: center; font-size: 20px; color: #b9c0d8; }
.Mid { horizontal-align: center; }
.Letter { width: 76px; height: 66px; margin: 4px; border-radius: 8px; background-color: #2a3150; }
.Letter:hover { background-color: #4a5690; }
.Letter.Used { opacity: 0.18; }
.LetterText { horizontal-align: center; vertical-align: center; font-size: 36px; font-weight: bold; }
.Wrong .Slots { color: #ff4055; }
"""
TESTS = (("bots", "8 BOTS"), ("kick", "KICK BOTS"), ("me", "I DRAW NEXT"), ("next", "NEXT TURN"))
g.hud("gartic", ui.layout("gartic", "GARTIC", 5, 5, 2, extra, TESTS, room=True), ui.style(css)); room(g, (-900, Y1 - 540, -60), (900, Y2 + 40, 720), 128)
def mats():
    glow("ga_ink"); glow("ga_paper", (.985, .98, .96)); d = os.path.join(common.OUT, "models", "sky"); os.makedirs(d, exist_ok=True)
    for j, L in enumerate(STEPS):        # a piece lies in the plane that faces x: a line from 0 to its length along y with round ends of radius 1. obj files are read as y z x
        r = [(L + math.cos(t), math.sin(t)) for t in (-math.pi / 2 + math.pi * q / 10 for q in range(11))] + [(math.cos(t), math.sin(t)) for t in (math.pi / 2 + math.pi * q / 10 for q in range(11))]; P = [p for q, p in enumerate(r) if math.dist(p, r[q - 1]) > 1e-4]
        common.put(f"models/sky/ink{j}.obj", "\n".join(["o piece"] + [f"v {y:.4f} {z:.4f} 0.0000" for y, z in P] + [f"vt {y:.4f} {z:.4f}" for y, z in P] + ["usemtl dot"] + [f"f 1/1 {k}/{k} {k + 1}/{k + 1}" for k in range(2, len(P))]) + "\n")
        common.put(f"models/sky/ink{j}.vmdl", '<!-- kv3 encoding:text:version{e21c7f3c-8a33-41c5-9977-a76d3a32aa0d} format:modeldoc28:version{fb63b6ca-f435-4aa0-a2c7-c66ddc651dca} -->\n{\n rootNode =\n {\n  _class = "RootNode"\n  children =\n  [\n   { _class = "MaterialGroupList" children = [\n{ _class = "DefaultMaterialGroup" remaps = [ { from = "dot.vmat" to = "materials/sky_games/ga_ink.vmat" } ] use_global_default = false global_default_material = "" },\n ] },\n' + f'   {{ _class = "RenderMeshList" children = [ {{ _class = "RenderMeshFile" name = "piece" filename = "models/sky/ink{j}.obj" import_scale = 1.0 }} ] }},\n  ]\n }}\n}}\n')
done(g, T, dict(paper=PAPER, sheet=[X0, X1, Z0, Z1], steps=STEPS, ink=INK, tools=TOOLS, seats=SEATS, lines=LINES, north=Y1, low=-220), mats)
