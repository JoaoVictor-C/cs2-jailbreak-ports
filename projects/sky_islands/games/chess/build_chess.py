"""Chess, own test map.
    python build_chess.py [--script | --map]      --script = only script and screens, --map = everything but the models and pictures      then build.sh in this folder"""
import json, math, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, "..")]
import common
from common import *
import shutil, ui, chess_ui as cu, shapes as S, assets, sounds
g = Game("chess"); C = lambda n: f"materials/chess/{n}.vmat"; DARK, FLOOR, WHITE, GLASS = M("dark"), C("slab"), M("white"), M("glass"); CELL, GOLD, PALE = C("cell"), C("frame"), C("pale"); CLIP = "materials/tools/toolsplayerclip.vmat"
RT, OUTER, IX, IY = 170, 800, 664, 486        # height of the gallery, its outer and inner edges
# ---------------------------------------------------------------- the board: 64 fields that the script colors. A polished stone under a thin sheet that shines by itself, so it is never dark
for i in range(64):
    x, y = -384 + 96 * (i % 8), -384 + 96 * (i // 8); g.brush(f"cell_{i}", [g.cube((x + .6, y + .6, -14), (x + 95.4, y + 95.4, -.3), CELL), g.b.mesh(box((x + .6, y + .6, -.25), (x + 95.4, y + 95.4, 0)), [GLASS], "none")], color="236 238 212" if (i + i // 8) % 2 else "106 150 76")
def ring(a, b, z0, z1, mat, make=None):
    make = make or g.block; make((-b, -b, z0), (b, -a, z1), mat); make((-b, a, z0), (b, b, z1), mat); make((-b, -a, z0), (-a, a, z1), mat); make((a, -a, z0), (b, a, z1), mat)
ring(384, 392, -20, 3, GOLD); ring(392, 424, -44, 1, DARK); ring(424, 430, -44, 5, GOLD); g.block((-392, -392, -60), (392, 392, -15), DARK)
for a, z in ((360, -60), (300, -110), (210, -170), (100, -240)): g.block((-a, -a, z - 56), (a, a, z), DARK); g.cubes([((-a - 3, -a - 3, z - 8), (a + 3, a + 3, z - 4))], GOLD)
for n, c in (("from", "190 255 120"), ("to", "190 255 120"), ("check", "255 40 30")):
    r = lambda lo, hi: g.cube((*lo, .4), (*hi, 1.4), WHITE); g.brush("mark_" + n, [r((-47, -47), (47, -42)), r((-47, 42), (47, 47)), r((-47, -42), (-42, 42)), r((42, -42), (47, 42))], on=False, solid=False, color=c, at=(0, 0, 0))
for s in (-1, 1): x0, x1 = sorted((s * 482, s * 640)); g.block((x0, -372, -26), (x1, 372, 0), DARK); g.cubes([((x0 - 2, -374, -8), (x1 + 2, 374, -5))], GOLD)          # where the taken pieces stand
# ---------------------------------------------------------------- the gallery and two thrones
for s in (-1, 1):
    y0, y1 = sorted((s * IY, s * OUTER)); g.block((-OUTER, y0, RT - 36), (OUTER, y1, RT), FLOOR); x0, x1 = sorted((s * IX, s * OUTER)); g.block((x0, -IY, RT - 36), (x1, IY, RT), FLOOR)
    for a, b in (((-IX, s * IY - 2), (IX, s * IY + 2)), ((-OUTER, s * OUTER - 2), (OUTER, s * OUTER + 2)), ((s * IX - 2, -IY), (s * IX + 2, IY)), ((s * OUTER - 2, -OUTER), (s * OUTER + 2, OUTER))): g.cubes([((*a, RT), (*b, RT + 3))], GOLD); g.block((*a, RT + 3), (*b, 620), CLIP)
    for t in (-1, 1): x, y = s * 752, t * 752; g.model("candle_tree", (x, y, RT), 0, 1.4); g.lamp((x * .93, y * .93, RT + 230), 330, 900, "255 215 170")
SEATS = []
for i, s in enumerate((-1, 1)):
    y, mat = s * 560, CLIP; g.model(("throne_white", "throne_black")[i], (0, y, RT), 90 if s < 0 else 270, solid=False); f = lambda x0, a, x1, b, z0, z1, m: g.block((x0, *sorted((y + s * a, y + s * b))[:1], RT + z0), (x1, sorted((y + s * a, y + s * b))[1], RT + z1), m)
    f(-90, -50, 90, 60, 0, 14, mat); f(-70, -38, 70, 52, 14, 28, mat)        # the model (models/set_chess.py) with invisible blocks in it
    f(-46, 38, 46, 52, 28, 190, mat)
    for k in (-1, 1): x0, x1 = sorted((k * 52, k * 68)); f(x0, -20, x1, 38, 28, 70, mat)
    g.text(("WHITE", "BLACK")[i], (0, y + s * 55, RT + 120), 270 if s < 0 else 90, .5, "255 215 120 255", "", 64); g.text("PRESS E TO PLAY", (0, y + s * 55, RT + 85), 270 if s < 0 else 90, .28, "255 255 255 255", "", 64); g.lamp((0, y + s * 40, RT + 250), 260, 700, "255 220 170")
    SEATS.append(dict(at=[0, y, RT + 30], orb=[0, y + s * 40, RT + 90], out=[0, s * 720, RT + 4]))
DESKS = [(-735, 0), (735, 0)]
for i, (x, y) in enumerate(DESKS): g.block((x - 16, y - 16, RT), (x + 16, y + 16, RT + 38), DARK); g.brush(f"desk_{i}", [g.cube((x - 20, y - 20, RT + 38), (x + 20, y + 20, RT + 46), WHITE)], color="80 255 130", at=(x, y, RT + 42))
# our own models (../models/set_chess.py): the crystal king floats east of the table, out of both cameras. Two small things in empty corners, the south west one is the portal of the hub
KX, KZ, KQ = 1700, -150, 3.4; g.model("king_crystal", (KX, 0, KZ), 180, KQ, solid=False); g.turning("king_ring", "king_ring", (KX, 0, KZ + 120 * KQ), "z", 5, size=KQ)
g.model("chess_clock", (745, -585, RT), 142); g.model("book_table", (-745, 585, RT), 300)
def sky_models():
    """they are made for the other addon (models/build_models.sh), this one gets copies"""
    src = os.path.join(common.CS2, "content", "csgo_addons", "jail_sky_games"); names = {m[0] for m in g.models}; files = [f"models/sky/{n}{e}" for n in names for e in (".vmdl", ".obj", "_phys.obj")] + ["materials/sky_models/" + f for f in os.listdir(f"{src}/materials/sky_models") if f.endswith((".vmat", ".png"))]
    for f in files:
        a, b = f"{src}/{f}", f"{common.OUT}/{f}"
        if not os.path.exists(a): assert f.endswith("_phys.obj"), f + " is missing, run models/build_models.sh first"; continue
        os.makedirs(os.path.dirname(b), exist_ok=True)
        if not os.path.exists(b) or open(a, "rb").read() != open(b, "rb").read(): shutil.copy(a, b)
# ---------------------------------------------------------------- everything that moves
def prop(name, model, at=(0, 0, -400), on=False, shadow=True, size=1): g.b.point(dict(classname="prop_dynamic", targetname=name, model=f"models/chess/{model}.vmdl", solid=0, disableshadows=int(not shadow), StartDisabled=int(not on), skin=0, fademindist=-1, fademaxdist=0, fadescale=1, rendercolor="255 255 255", renderamt=255, scales=f"{size} {size} {size}"), at)
SHARDS = 26
for c in "wb":
    for k, n in dict(p=8, n=3, b=3, r=3, q=4, k=1).items():
        for i in range(n): prop(f"pc_{k}_{c}_{i}", f"{k}_{c}")
    for q in S.hand_parts(): prop(f"hand_{c}_{q}", f"hand_{c}_{q}")
    for i in range(SHARDS): prop(f"shard_{c}_{i}", f"shard_{c}_{i % 4}", shadow=False)
    for k in S.CUT: prop(f"cut_{k}_{c}_up", f"{k}_{c}_up"); prop(f"cut_{k}_{c}_low", f"{k}_{c}_low")
prop("dome", "dome", (0, 0, 0), True, False)
ROCKS = [("k_w", (2600, 2100, -300), 9, 16, 5), ("q_b", (-2700, 1900, 500), 10, -20, -4), ("n_w", (-2300, -2300, 200), 11, 24, 6), ("r_b", (2500, -2300, 700), 9, -14, -7), ("b_w", (300, 3500, 1000), 9, 30, 5), ("p_b", (-200, -3400, -500), 12, -26, 8), ("q_w", (3400, 1500, 1500), 8, 12, -5), ("k_b", (-3700, 100, -700), 9, -18, 4)]
for i, (m, at, size, *_ ) in enumerate(ROCKS): prop(f"rock_{i}", m, at, True, False, size)
COINS = 24
for c in "wb": [prop(f"coin_{c}_{i}", f"coin_{c}") for i in range(COINS)]
for i in range(64): prop(f"flip_{i}", "flip")
for i in range(21): prop(f"chip_{i}", "chip")
prop("frame4", "frame4", (0, 0, -640))
# ---------------------------------------------------------------- light, effects, sounds
for k, (x, y) in enumerate(((-280, -280), (280, -280), (280, 280), (-280, 280))): g.lamp((x, y, 430), 900, 1300, "200 210 255", f"live_{k}", True)
for kind, n, file in (("confetti", 4, "confetti/photo_solo_confetti"), ("spark", 6, "sparks/photo_solo_sparks"), ("bolt", 3, "lightning/photo_solo_lightning")):
    for i in range(n): g.fx(f"{kind}_{i}", f"particles/pet_photo/{file}.vpcf")
LOUD = dict(place=.45, lift=.3, tick=.3, low=.4, slam=.9, gong=.9, shatter=.7, drum=.6, scrape=.4, whoosh=.45)
for n in sounds.SOUNDS: g.sound(n, "chess/" + n, 3600, LOUD.get(n, .6), 1.)
for n, f, far, v in (("click", "ui/menu_accept", 500, .6), ("win", "ui/armsrace_level_up_e", 3500, .7), ("party", "ui/chickens/photobooth_fx_confetti_01", 3500, .6)): g.sound(n, f, far, v, 1.)
TESTS = (("kill", "NEXT KILL"), ("crown", "PAWN TO QUEEN"), ("checkers", "CHECKERS"), ("reversi", "REVERSI"), ("four", "FOUR IN A ROW"), ("mate", "CHECKMATE"), ("draw", "DRAW"), ("grab", "GRAB ME"), ("watch", "COMPUTERS PLAY"), ("near", "MATE IN 1"), ("bots", "8 BOTS"), ("kick", "KICK BOTS"))
g.hud("chess", cu.layout(6, 8, 3, TESTS), cu.style()); g.b.probe((-900, -900, -320), (900, 900, 760), 64); g.b.probe((1200, -500, -250), (2200, 500, 1000), 192); g.b.cubemap((0, 0, 300), (-900, -900, -320), (900, 900, 760), 1)
def materials():
    import numpy as np; from PIL import Image
    lit("dark", (30, 32, 44), 1); glow("white"); glow("glass", (1, 1, 1), alpha=.42); out = common.OUT; col, _, rough = assets.stone("main_w"); grey = col.mean(2, keepdims=True); os.makedirs(f"{out}/materials/chess", exist_ok=True)
    for n, c in (("cell", np.repeat(.55 + .45 * grey / grey.max(), 3, 2)), ("pale", col), ("frame", np.ones((16, 16, 3)) * (1., .72, .30))): assets.save(c, f"{out}/materials/chess/{n}_color.png")
    assets.vmat(out, "cell", "csgo_complex", TextureColor="materials/chess/cell_color.png", TextureRoughness="[0.1800 0.1800 0.1800 0.0000]"); slab, _, _ = assets.stone("skin_b"); assets.save(np.clip(slab * .7, 0, 1) ** (1 / 2.2), f"{out}/materials/chess/slab_color.png"); assets.vmat(out, "slab", "csgo_complex", TextureColor="materials/chess/slab_color.png", TextureRoughness="[0.2600 0.2600 0.2600 0.0000]"); assets.vmat(out, "pale", "csgo_complex", TextureColor="materials/chess/pale_color.png", TextureRoughness="[0.3000 0.3000 0.3000 0.0000]"); assets.vmat(out, "frame", "csgo_complex", TextureColor="materials/chess/frame_color.png", g_flMetalness="1.000", TextureRoughness="[0.2500 0.2500 0.2500 0.0000]")
if __name__ == "__main__":
    if "--script" not in sys.argv:
        if "--map" not in sys.argv: assets.make(common.OUT)
        materials(); sky_models(); sounds.make(os.path.join(common.OUT, "sounds", "chess"))
    poses, worst = S.poses(); print("fingers miss the piece by", round(float(worst), 2)); clean = lambda v: [clean(q) for q in v] if hasattr(v, "__len__") else round(float(v), 3)
    data = dict(fingers=[clean(f[:2]) for f in S.FINGERS], thumb=clean(S.THUMB[:2]), hold=clean(S.HOLD), lean=S.LEAN, poses={k: clean(v) for k, v in poses.items()}, grip=S.GRIP, cut=S.CUT, shards=SHARDS, lines=cu.NM, levels=json.load(open(os.path.join(H, "levels.json"))), cam=cu.CAM, cam4=cu.CAM4, coins=COINS, seats=SEATS, desks=[[x, y, RT + 42] for x, y in DESKS], rocks=[dict(at=a, size=s, lean=l, spin=q) for _, a, s, l, q in ROCKS], floor=RT)
    g.finish(data, [(-600 + 80 * i, s * 740, RT + 4, -90 * s) for s in (-1, 1) for i in range(16)], [(s * 700, -280 + 80 * i, RT + 4, 90 + 90 * s) for s in (-1, 1) for i in range(8)], moon=dict(brightness="1.5", color="255 232 205", skyintensity=".9"))
