"""Shared by the classic games (longjump, dropper, bhop, surf, roulette, casino, maze, gartic). They live in their own addon jail_sky_classics: they can be built while CS2 shows another addon.
    from classic import *;  g, T = begin("bhop", y1=-400);  ...  done(g, T, DATA)          build: classics.sh bhop"""
import math, os, random, shutil, struct, sys
import common; common.ADDON = "jail_sky_classics"; common.OUT = os.environ.get("GAMES_OUT") or os.path.join(common.CS2, "content", "csgo_addons", common.ADDON); common.GAME = os.path.join(common.CS2, "game", "csgo_addons", common.ADDON)
from common import *
import art, ui, heaven as h
from heaven import MARBLE, GOLD, PAVE, PLAZA, IVORY, SHINE, SOFT, P2
CLIP, NODRAW, WHITE, DARK, GLASS = "materials/tools/toolsplayerclip.vmat", art.NODRAW, M("white"), M("dark"), M("c_glass")
def begin(name, y1=None, X=820, deep=520, doors=(), seed=5): g = Game(name); g.rnd = random.Random(seed); return g, h.terrace(g, y1, g.rnd, X, deep, doors) if y1 is not None else None
def own(g, make):
    """shapes for a brush entity instead of the world"""
    n = len(g.b.kids); make(); k = g.b.kids[n:]; del g.b.kids[n:]; return k
def gold(g, lo, hi): g.b.link(g.cubes([(lo, hi)], GOLD))
def slab(g, lo, hi, mat=PAVE): g.block(lo, hi, mat); gold(g, (lo[0] - 3, lo[1] - 3, lo[2] - 8), (hi[0] + 3, hi[1] + 3, lo[2] - .3))
def dynamic(g, name, model, pos, yaw=0, size=1.0, on=True):
    """one of our own models that the script moves"""
    k = g.b.point(dict(classname="prop_dynamic", targetname=name, model=f"models/sky/{model}.vmdl", solid=0, disableshadows=0, StartDisabled=int(not on), skin=0, fademindist=-1, fademaxdist=0, fadescale=1, rendercolor="255 255 255", renderamt=255), pos, (0, yaw, 0)); g.E[k]["a"]["scales"][1] = struct.pack("<3f", size, size, size); g.models.append((model, tuple(pos), yaw, size)); return k
import heaven
def plate(g, message, pos, face, px=.3, color="255 255 255 255", name="", w=0, h=0, up=0):
    """a text on a dark plate with a golden edge: floating letters alone can not be read in front of marble and clouds. w h = size of the plate (0 = made for this text, -1 = no plate, it stands on another one), up = middle of the plate above the text"""
    if w >= 0:
        w = w or len(message) * px * 44 + 16; h = h or px * 60 + 10; a = math.radians(face); f, s = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a)); at = lambda d, q: (pos[0] + f[0] * d + s[0] * q, pos[1] + f[1] * d + s[1] * q); z = pos[2] + up
        box = lambda d0, d1, W, H, m: heaven.poly(g, [at(d0, -W / 2), at(d1, -W / 2), at(d1, W / 2), at(d0, W / 2)], z - H / 2, z + H / 2, m, physics="none"); box(-4, -1, w, h, M("dark")); box(-6, -4.1, w + 6, h + 6, GOLD)
    g.text(message, pos, face, px, color, name)
def lights(g, places, reach=1200, lumens=360):
    assert len(places) == 4; [g.lamp(p, lumens, reach, "255 250 235", f"live_{i}", True) for i, p in enumerate(places)]
def room(g, lo, hi, voxel=96): g.b.probe(lo, hi, voxel); g.b.cubemap(tuple((a + b) / 2 for a, b in zip(lo, hi)), lo, hi, 1)
def copies(g):
    src = os.path.join(common.CS2, "content", "csgo_addons", "jail_sky_games"); files = [f"models/sky/{n}{e}" for n in {m[0] for m in g.models} for e in (".vmdl", ".obj", "_phys.obj")] + ["materials/sky_models/" + f for f in os.listdir(f"{src}/materials/sky_models") if f.endswith((".vmat", ".png"))]
    for f in files:
        a, b = f"{src}/{f}", f"{common.OUT}/{f}"
        if not os.path.exists(a): assert f.endswith("_phys.obj"), f + " is missing, run models/build_models.sh first"; continue
        os.makedirs(os.path.dirname(b), exist_ok=True)
        if not os.path.exists(b) or open(a, "rb").read() != open(b, "rb").read(): shutil.copy(a, b)
def done(g, T, data, materials=None, spawn_ct=None):
    if "--script" not in sys.argv: lit("dark", (30, 38, 56), line=1); glow("white"); glow("c_glass", (.80, .92, 1), alpha=.12); art.materials(); h.materials(); materials and materials(); copies(g)
    g.finish(dict(low=-200, watch=T["watch"], room=T["room"], desks=T["desks"], **data) if "low" not in data else dict(watch=T["watch"], room=T["room"], desks=T["desks"], **data), T["spawn_t"], spawn_ct or T["spawn_ct"], moon=h.SUN, sun=(52, 128))
def sign(g, y, z=250, clouds=True):
    """the board of heaven.board without a rock: it hangs in the air, so people can run and fall below it"""
    g.block((-300, y, z), (300, y + 26, z + 310), M("dark")); gold(g, (-308, y - 5, z + 310), (308, y + 31, z + 324)); gold(g, (-308, y - 5, z - 12), (308, y + 31, z)); [gold(g, (s * 304 - 6, y - 5, z), (s * 304 + 6, y + 31, z + 310)) for s in (-1, 1)]
    for i in range(7): g.text("", (0, y - 1.5, z + 266 - (0 if not i else 22 + 34 * i)), 270, 1.0 if not i else .5, "255 205 100 255" if not i else "255 255 255 255", f"board_{i}", 64)
    if clouds: [h.cloud(g, x, y + 60, z - 50, 170, g.rnd, balls=4) for x in (-260, 0, 260)]
    return 7
def hull(g, corners, faces, mats):
    """a convex body for a brush entity: corners, faces = lists of corner numbers, one material for each face"""
    mid = [sum(p[i] for p in corners) / len(corners) for i in range(3)]; out = []; names = list(dict.fromkeys(mats))
    for f, m in zip(faces, mats):
        p = [tuple(corners[i]) for i in f]; n = normal(p)
        if sum(a * (q - c) for a, q, c in zip(n, p[0], mid)) < 0: p.reverse(); n = normal(p)
        out.append((n, p, names.index(m), art.wrap(n, 512)))
    return g.b.mesh(out, names, "convex_single")
def round_floor(g, c, r, z0, z1, top, side, n=48, picture=False):
    """a round floor to stand on. One flat disc gets no collision in CS2, so: the disc only to look at, 24 invisible wedges to stand on"""
    h.disc(g, c, r, z0, z1, top, side, n, picture, physics="none")
    for i in range(24): h.poly(g, [c, P2(r, 15 * i, c), P2(r, 15 * i + 15, c)], z0, z1, NODRAW, physics="convex_single")
