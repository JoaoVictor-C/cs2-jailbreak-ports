"""The plaza west of District 1: twelve monster jails stand in their docks around the well of the thirteenth. Plan, sizes and check: ../../design/plaza.py (run it after every change of the outline). NOTES.md
The jails are finished models of ../jails (its models must be compiled in the same addon). Here they only stand in the dock with doors that the guards open. Their games and the dance through the sky live in the test map `jails`."""
import json, math, os, random, struct, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "design"))
import shapely
from shapely.geometry import Polygon, LineString, Point, box as rect
from shapely.ops import unary_union
import plaza as plan                # design/plaza.py
from common import *
import art, heaven as h
from sanctuary import PAVE, border, grove
from heaven import MARBLE, GOLD, IVORY, SHINE
C, DOCK, SIZE, HIGH, spot = plan.C, plan.DOCK, plan.J, plan.HIGH, plan.spot
WELL, UPPER, ROAD, TERRACE, WALK = plan.WELL, plan.UPPER, plan.ROAD, plan.TERRACE, plan.WALK; DECK = 192          # the bridges of the guards are all at 192
E = WELL.centroid.coords[0]; at = lambda x, y: (C[0] + x, C[1] + y)
flat = lambda pts, w: LineString(pts).buffer(w / 2, cap_style=2, join_style=2)
def out(n, r, side=0): return spot(DOCK[n][0], DOCK[n][1] + r, side)
TONGUE = {n: flat([out(n, -190), out(n, 0)], 190) for n in DOCK if DOCK[n][2] < HIGH}
LAND = plan.LAND.difference(unary_union([plan.jail(n, 34) for n in DOCK])).union(unary_union(list(TONGUE.values()) + [ROAD.buffer(1)])); LAND = max(getattr(LAND, "geoms", [LAND]), key=lambda q: q.area).buffer(-6, join_style=2).buffer(6, join_style=2); LAND = Polygon(LAND.exterior).simplify(4)
TOP = UPPER.union(unary_union([TONGUE[n] for n in ("serpent", "spider")])).intersection(LAND)
ORDER = "eye mask dragon ram wolf kraken moth crown whale serpent spider hand".split(); ROMAN = "I II III IV V VI VII VIII IX X XI XII".split()
FOLK = {}; NORTH = rect(-5010, 1400, -4660, 1900)          # the road to the arena (design/arena.py)
def jails(src):
    """where people wake up, for the builder: (x, y, z, yaw)"""
    T = []
    for n in DOCK:
        q = data(src, n); a = DOCK[n][0] + 180; c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); o = out(n, q["front"])
        for x, y in q["spawn"][:SIZE[n][0]]: T.append((o[0] + x * c - y * s, o[1] + x * s + y * c, DOCK[n][2] + 5, (math.degrees(math.atan2(-y, q["door"] - x)) + a) % 360))
    return T
def data(src, n):
    if n in FOLK: return FOLK[n]
    q = json.load(open(os.path.join(src, "models", "jails", n + ".json")))
    if n == "dragon":
        R = q["top"]; part = lambda model, off=(0, 0, 0), size=1: dict(tag=os.path.basename(model)[:-5], model=model, off=list(off), yaw=0, size=size, solid=6)
        q = dict(front=R + 20, door=q["hinge"], lamps=[[*h.P2(120, 45 + 90 * i), 150] for i in range(4)], fires=[[x, y, 42] for x, y, _ in q["bowls"]], spawn=[[172, 34], [172, -34], [0, 172], [0, -172]], pieces=[part(f"models/jails/dragon_{k}.vmdl") for k in ("jail", "things", "hoard")] + [part("models/dragon/head.vmdl", q["head"], q["size"])], more=[])
    else: q["lamps"] = [q["lamp"]]; q["more"] = dict(mask=[("mask_small", q.get("masks"))], whale=[("whale_white", q.get("white")), ("whale_black", q.get("black"))]).get(n, [])
    FOLK[n] = q; return q
def materials():
    """the eye at the bottom of the well"""
    import numpy as np; from PIL import Image
    m = 1024; y, x = (np.mgrid[:m, :m] + .5) / m * 2 - 1; r, a = np.hypot(x, y), np.arctan2(y, x); n = art.noise(m, 77, 2, (1, 1)); n = (n - n.min()) / (n.max() - n.min()); fib = .5 + .5 * np.sin(a * 46 + 9 * n + 5 * r); c = np.zeros((m, m, 3)); mix = lambda c, col, t: c * (1 - t[..., None]) + np.array(col, float) * t[..., None]; up = lambda v, p, q: np.clip((v - p) / (q - p), 0, 1)
    c = mix(c, (20, 6, 30), up(.98 - r, 0, .1)); c = mix(c, (150, 40, 14), up(.84 - r, 0, .12)); c = mix(c, (255, 128, 20), up(.74 - r, 0, .25) * (.35 + .65 * fib)); c = mix(c, (255, 226, 110), up(.44 - r, 0, .22) * (.4 + .6 * fib)); slit = (np.abs(x) / (.17 * np.sqrt(np.clip(1 - (y / .72) ** 2, 0, 1)) + 1e-6)); c = mix(c, (6, 2, 8), np.where(np.abs(y) < .72, up(1.12 - slit, 0, .14), 0)); c = mix(c, (255, 250, 230), np.exp(-(((x + .24) / .06) ** 2 + ((y + .34) / .09) ** 2)))
    glow("d1_eye", picture=Image.fromarray(np.clip(c, 0, 255).astype("u1")))
def build(g, K, src):
    """K = the tools of build_district1.py. Gives the doors of the jails, the button and where fallen people come back"""
    slab, turned, statue, curb, chain, arch, steps, own, turning, R = (K[q] for q in "slab turned statue curb chain arch steps own turning R".split()); DARK = M("dark"); ground = LAND.difference(WELL)
    # ------------------------------------------------ ground, the upper part with round steps, and the rock with the shaft of the well
    slab(ground, -60, 0, PAVE); slab(TOP, 0, 96, PAVE); last = TOP; busy = unary_union([WELL.buffer(50), *[TONGUE[n] for n in TONGUE if DOCK[n][2] == 0]])
    for k in range(1, 8): p = TOP.buffer(30 * k, join_style=1, quad_segs=3).intersection(ground).difference(busy).simplify(1.5); slab(p.difference(last), 0, 96 - 12 * k, MARBLE); last = last.union(p)
    p = LAND.buffer(12, join_style=2); A = sorted({round(math.degrees(math.atan2(y - E[1], x - E[0])) % 360, 1) for x, y in p.simplify(12).exterior.coords[:-1]} | {i * 5. for i in range(72)}); A = [a for a, b in zip(A, [-9] + A) if a - b > .8]
    def hit(poly, a, far):
        l = LineString([E, (E[0] + 9000 * math.cos(math.radians(a)), E[1] + 9000 * math.sin(math.radians(a)))]).intersection(poly); q = [w for s in getattr(l, "geoms", [l]) for w in s.coords if math.dist(w, E) > 5]; return max(q, key=lambda w: math.dist(w, E))
    ro = [hit(p, a, 1) for a in A]; ri = [hit(WELL, a, 0) for a in A]; low, tip = art.under(ro, -61, 2500, 91, 8); sh = lambda k, z: [(E[0] + (x - E[0]) * k, E[1] + (y - E[1]) * k, z) for x, y in ri]
    art.loft(g, (*E, -1000), [sh(.62, -1000), sh(.72, -700), sh(.9, -330), sh(1, -61), [(*q, -61) for q in ro], *low], tip, [DARK] + [IVORY] * (len(low) + 4))
    # ------------------------------------------------ the well: an eye looks up from its bottom. Four rings turn over it, great chains go down, one is broken
    n = 48; q = [(E[0] + 300 * math.cos(2 * math.pi * i / n), E[1] + 300 * math.sin(2 * math.pi * i / n)) for i in range(n)]; f = [((0, 0, 1), [(*w, -970) for w in q], 0, ((1, 0, 0, -E[0] + 300), (0, -1, 0, E[1] + 300), 600, 600)), ((0, 0, -1), [(*w, -985) for w in q[::-1]], 1)]
    for i in range(n): a, b = q[i], q[(i + 1) % n]; w = [(*a, -985), (*b, -985), (*b, -970), (*a, -970)]; f.append((normal(w), w, 1))
    g.b.link(g.b.mesh(f, [M("d1_eye"), DARK], "none")); g.lamp((*E, -840), 900, 700, "255 150 60"); g.lamp((*E, -300), 420, 800, "255 176 90")
    for k, (z, r, v) in enumerate(((-140, 372, 5), (-330, 322, 8), (-540, 268, 12), (-760, 212, 18))):
        def rune(r=r, z=z):
            h.torus(g, (*E, z), r, 7, (0, 0, 1), GOLD, 56, 8); h.torus(g, (*E, z), r - 15, 2.4, (0, 0, 1), SHINE, 56, 5)
            for i in range(12): a = math.pi * i / 6; h.blade(g, (E[0] + (r - 8) * math.cos(a), E[1] + (r - 8) * math.sin(a), z), (-math.cos(a), -math.sin(a), .25), (-math.sin(a), math.cos(a), 0), 74 if i % 2 else 48, 24, 0, 5, GOLD, n=6)
        turning(f"well_{k}", own(rune), (*E, z), "z", v, k % 2 == 1)
    for i, a in enumerate((14, 86, 162, 233, 301)):
        q = hit(WELL.buffer(34), a, 0); m = math.radians(a); turned(*q, 0, 46, 84, 70, a, MARBLE); turned(*q, 46, 56, 66, 54, a, GOLD); far = (E[0] + 150 * math.cos(m), E[1] + 150 * math.sin(m), -880) if i != 2 else (q[0] - 150 * math.cos(m), q[1] - 150 * math.sin(m), -250); chain((q[0], q[1], 62), far, 34, 7)
    rim = WELL.buffer(26, join_style=2).difference(WELL); gap = unary_union([flat([(E[0] - 900, E[1] + 40), (E[0] + 900, E[1] - 20)], 124)]); slab(rim.difference(gap), 0, 30, MARBLE); slab(rim.buffer(2, join_style=2).difference(gap).difference(WELL.buffer(-2)), 30, 36, GOLD, GOLD)
    b = flat([(E[0] - 900, E[1] + 40), (E[0] + 900, E[1] - 20)], 104).intersection(WELL.buffer(20)); crack = Polygon([(E[0] - 62, E[1] - 90), (E[0] + 30, E[1] - 90), (E[0] + 84, E[1] + 90), (E[0] - 34, E[1] + 90)]); b = b.difference(crack); slab(b, -26, .8, PAVE); slab(b.buffer(4, join_style=2).difference(b.buffer(-3, join_style=2)).intersection(WELL), -20, 2, GOLD, GOLD, physics="none")          # the broken bridge: the gap is a jump of about 105
    # ------------------------------------------------ the great angel floats over the well and holds the halo
    g.prop(h.ANGEL, (*E, 560), 8, 5.2); h.lathe(g, (*E, 0), [(196, 596), (262, 588), (270, 566), (232, 540), (236, 520), (150, 470), (120, 430), (128, 414), (60, 350), (34, 300), (42, 284), (6, 190)], [GOLD, GOLD, MARBLE, SHINE, MARBLE, MARBLE, GOLD, MARBLE, MARBLE, GOLD, GOLD], 36)        # it stands on a hanging bowl
    for k in range(12): a = math.pi * k / 6; h.blade(g, (E[0] + 225 * math.cos(a), E[1] + 225 * math.sin(a), 545), (math.cos(a), math.sin(a), .5 if k % 2 else .12), (-math.sin(a), math.cos(a), 0), 190 if k % 2 else 260, 90, 30, 7)
    h.torus(g, (*E, 2060), 520, 26, (.12, 0, 1), SHINE, 72, 12); h.torus(g, (*E, 2060), 600, 8, (.12, 0, 1), GOLD, 72, 8)
    def rays():
        for i in range(24): a = math.pi * i / 12; h.blade(g, (E[0] + 620 * math.cos(a), E[1] + 620 * math.sin(a), 2060), (math.cos(a), math.sin(a), .1), (-math.sin(a), math.cos(a), 0), 330 if i % 2 else 200, 74, 0, 10, GOLD if i % 2 else h.FEATHER)
    turning("halo_rays", own(rays), (*E, 2060), "z", 3)
    for i in range(3):
        a = math.radians(40 + 120 * i); p = (E[0] + 250 * math.cos(a), E[1] + 250 * math.sin(a))
        for s in (0, math.pi / 2): d = (math.cos(a + s) * 90, math.sin(a + s) * 90); l = math.hypot(*d); u = (d[0] / l, d[1] / l, 0); art.sheet(g, f"well_light_{i}_{int(s > 0)}", [(p[0] - d[0], p[1] - d[1], 1900), (p[0] - d[0], p[1] - d[1], 10), (p[0] + d[0], p[1] + d[1], 10), (p[0] + d[0], p[1] + d[1], 1900)], h.BEAM, (*u, -(p[0] * u[0] + p[1] * u[1]) + 90), (0, 0, -1, 1900), 180, 1890)
    # ------------------------------------------------ docks: a gate with a number for each jail, stairs to the four big ones
    def gate(n, z, back=112, high=236, wide=122):
        yaw = DOCK[n][0]
        for s in (-1, 1): h.column(g, *out(n, -back, s * wide), z, high, 18)
        q = out(n, -back); turned(*q, z + high, z + high + 28, 40, 2 * wide + 56, yaw, MARBLE); turned(*q, z + high + 28, z + high + 37, 46, 2 * wide + 64, yaw, GOLD); h.torus(g, (*q, z + high + 92), 40, 5, (math.cos(math.radians(yaw)), math.sin(math.radians(yaw)), 0), SHINE, 32, 8); f = out(n, -back - 20.8); g.text(ROMAN[ORDER.index(n)], (*f, z + high + 14), yaw + 180, .4, "150 100 28 255", "", 64)
    for n in DOCK:
        if DOCK[n][2] < HIGH: gate(n, DOCK[n][2])
    for n, (r0, z0) in dict(whale=(1520, 0), hand=(1470, 96), kraken=(1420, 0), dragon=(1475, 0)).items():
        a, r, z = DOCK[n]; k = round((z - z0) / 15); r1 = r - 250; deep = (r1 - r0) / k; q = data(src, n); front = q["front"]; print("stairs", n, k, "steps", round(deep, 1), "deep")
        for i in range(k): turned(*spot(a, r0 + deep * (i + .5)), max(z0, z0 + (z - z0) * (i + 1) / k - 120) if i > 5 else z0, z0 + (z - z0) * (i + 1) / k - (0 if i < k - 1 else .6), deep, 200, a, MARBLE)
        for s in (-1, 1):
            for i in range(1, 6): m = i / 6; x = spot(a, r0 + (r1 - r0) * m, s * 112); zz = z0 + (z - z0) * m; h.lathe(g, (*x, zz - 110), [(7, 178), (16, 168), (16, 160), (10, 154), (12, 20), (20, 0)], [GOLD, GOLD, MARBLE, MARBLE, GOLD], 14, "default")
        l = flat([spot(a, r1), spot(a, r)], 420).difference(flat([spot(a, r1 - 5), spot(a, r1 + 90)], 900).difference(flat([spot(a, r1 - 9), spot(a, r1 + 95)], 260)))
        if n == "dragon":        # its jail has a round front
            o = spot(a, r + front); l = flat([spot(a, r1), spot(a, r + 60)], 520).difference(Point(o).buffer(front - 14, 24)); lip = Point(o).buffer(front - 14, 24).difference(Point(o).buffer(front - 41, 24)).intersection(flat([spot(a, r1), spot(a, r + 60)], 520)); slab(lip, z - 6, z, GOLD, GOLD)
        l = max(getattr(l, "geoms", [l]), key=lambda q: q.area); slab(l, z - 50, z, PAVE); rk = [(x, y) for x, y in shapely.geometry.polygon.orient(l.convex_hull.buffer(-6).segmentize(70)).exterior.coords[:-1]]; art.island(g, rk, z - 51, 520, 60 + k, IVORY, rock=IVORY); gate(n, z, 120 if n != "dragon" else 150)
    # ------------------------------------------------ the twelve jails
    DOORS, cells, flights = [], 0, []
    for n in DOCK:
        q = data(src, n); a, r, z = DOCK[n]; face = a + 180; c, s = math.cos(math.radians(face)), math.sin(math.radians(face)); o = out(n, q["front"]); w = lambda p: (o[0] + p[0] * c - p[1] * s, o[1] + p[0] * s + p[1] * c, z + p[2])
        parts = []
        flights.append(dict(name=n, dock=[*o, z], face=face, parts=parts,
                            seats=[w([x, y, 5]) for x, y in q["spawn"][:SIZE[n][0]]]))
        def thing(tag, model, off, yaw=0, size=1, solid=6, pitch=0, far=0):
            parts.append([f"cell_{n}_{tag}", *w(off), (yaw + face) % 360, pitch])
            k = g.b.point(dict(classname="prop_dynamic", targetname=f"cell_{n}_{tag}", model=model, solid=solid, disableshadows=0, StartDisabled=0, skin=0, fademindist=far * .85 if far else -1, fademaxdist=far, fadescale=1, rendercolor="255 255 255", renderamt=255), w(off), (pitch, (yaw + face) % 360, 0)); g.E[k]["a"]["scales"][1] = struct.pack("<3f", size, size, size)
        for i, p in enumerate(q["pieces"]): thing(f"p{i}", p["model"], p["off"], p["yaw"], p["size"], p["solid"] or 0, p.get("pitch", 0), 2600 if p["tag"] in ("dragon_things", "dragon_hoard", "things", "inside") else 0)
        for tag, places in q["more"]:
            for i, p in enumerate(places or ()): thing(f"{tag}_{i}", f"models/jails/{tag}.vmdl", p[:3], p[3] if len(p) > 3 else 0, 1, 0, 0, 1500)
        for i, t in enumerate((45, -45)): thing(f"door_{i}", "models/jails/dragon_door.vmdl", (q["door"], t, 0), 180 * i); DOORS.append(dict(name=f"cell_{n}_door_{i}", at=[round(v, 2) for v in w((q["door"], t, 0))], yaw=round((180 * i + face) % 360, 2), turn=100 if i == 0 else -100))
        for p in q["lamps"]: g.lamp(w(p), 200 if len(q["lamps"]) > 1 else 380, 460, "200 150 255" if q.get("purple") else "255 214 160")
        for i, p in enumerate(q.get("fires", [])): parts.append([f"cell_{n}_fire_{i}", *w(p), 0, 0]); g.fx(f"cell_{n}_fire_{i}", "particles/burning_fx/env_fire_tiny.vpcf", w(p)); setp(g.E, g.E[g.b.kids[-1]], "start_active", 1)
        cells += 1
    # ------------------------------------------------ the terrace of the guards, with the button for all doors, and their bridge to the armory
    deck = unary_union([TERRACE, WALK]).simplify(2); slab(deck, DECK - 24, DECK, PAVE); slab(deck.buffer(5, join_style=2).difference(deck.buffer(-1, join_style=2)).difference(K["WALK"].buffer(8)), DECK - 14, DECK - 5, GOLD, GOLD, physics="none"); sx, sy = at(1150, 212)
    stair = rect(sx - 210, sy, sx, sy + 130); dock_ = unary_union([rect(sx - 30, sy + 8, sx + 70, sy + 122), K["WALK"].buffer(12), flat([(-1800, -130), (-1700, -110)], 118)]); base = rect(sx, sy, sx + 130, sy + 130); slab(base.difference(deck), DECK - 24, DECK, PAVE); deck = deck.union(base)
    rail = deck.difference(deck.buffer(-10, join_style=2)).difference(dock_); slab(rail, DECK, DECK + 30, MARBLE); slab(rail.buffer(1.5, join_style=2), DECK + 30, DECK + 34, GOLD, GOLD, physics="none"); steps(sx - 210, sy, sx, sy + 130, "-x", DECK, 0, 12, flush=1)
    for x, y in ((1230, 200), (1500, 172), (1740, 215), (1500, 590), (1340, 535), (1620, 480)): x, y = at(x, y); LAND.buffer(-26).contains(Point(x, y)) and h.column(g, x, y, 0, DECK - 24, 18)
    bx, by = at(1330, 290); h.lathe(g, (bx, by, DECK), [(17, 46), (21, 42), (12, 36), (10, 12), (19, 6), (21, 0)], [GOLD, GOLD, MARBLE, GOLD, MARBLE], 24, "default"); g.model("prism_a", (bx, by, DECK + 58), 0, .3, solid=False); g.text("OPEN ALL JAILS", (bx + 14.5, by, DECK + 25), 0, .13, "150 100 28 255", "open_text", 64)
    tx, ty = at(1560, 420); g.model("throne_white", (tx, ty, DECK), 200, 1.0, solid=True); g.model("telescope", (*at(1250, 455), DECK), 170, 1.0); [g.model("candle_tree", (*at(x, y), DECK), 0, .9, solid=False) for x, y in ((1455, 470), (1640, 300))]
    # ------------------------------------------------ the way to District 1
    for a, b in ((ROAD.exterior.coords[0], ROAD.exterior.coords[3]), (ROAD.exterior.coords[1], ROAD.exterior.coords[2])):
        l = math.dist(a, b); yaw = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])); up = 1 if a[1] > -500 else -1
        for i in range(5):
            t = (i + .5) / 5; x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t - up * 12
            if (i + up) % 4 != 2: turned(x, y, 0, 34, l / 5 * .9, 16, yaw, MARBLE); turned(x, y, 34, 39, l / 5 * .84, 20, yaw, GOLD)
            if i % 2 == 0: g.model("lantern", (x, y - up * 40, 0), 90 if up < 0 else 270, 1.1)
    art.island(g, [(x, y) for x, y in shapely.geometry.polygon.orient(ROAD.buffer(-14).segmentize(90)).exterior.coords[:-1]], -61, 360, 33, IVORY, rock=IVORY)
    # ------------------------------------------------ things on the ground: the sun where everybody has to stand, water, lawns, statues, a ruined row of columns
    sun = at(770, -330); h.disc(g, sun, 285, -8, 1.4, h.PLAZA, GOLD, 48, True, "none"); h.torus(g, (*sun, 1), 296, 5, (0, 0, 1), GOLD, 64, 6)
    pool = at(520, 880); h.lathe(g, (*pool, 0), [(176, 26), (176, 0)], GOLD, 32, "default"); h.lathe(g, (*pool, 0), [(168, 30), (190, 30), (196, 24), (196, 0)], MARBLE, 32, "default"); h.disc(g, pool, 160, 30, 32, art.WATER, MARBLE, 24)
    if "fish_fountain" in own_models(): g.model("fish_fountain", (*pool, 32), 250, .9, solid=True)
    keep = unary_union([*TONGUE.values(), WELL.buffer(120), TOP.buffer(235), Point(sun).buffer(330), Point(pool).buffer(220), *[s.buffer(40) for s in plan.STAIRS.values()], TERRACE.buffer(-20), stair.buffer(60), flat([at(2150, -30), at(200, -20)], 260), flat([at(500, 560), at(80, 1500)], 170), ROAD])
    for k, (x, y, rx, ry, t) in enumerate(((330, 1310, 210, 330, -20), (960, 760, 170, 260, 30), (-560, -1190, 330, 150, -30), (560, -1130, 330, 170, 15), (-1250, -560, 190, 130, 10), (1250, -640, 200, 120, 40))):
        o = at(x, y); p = Polygon([(o[0] + (rx * math.cos(a) * w) * math.cos(math.radians(t)) - ry * math.sin(a) * w * math.sin(math.radians(t)), o[1] + (rx * math.cos(a) * w) * math.sin(math.radians(t)) + ry * math.sin(a) * w * math.cos(math.radians(t))) for a, w in ((2 * math.pi * i / 16, R.uniform(.82, 1.06)) for i in range(16))]).intersection(LAND.buffer(-60)).difference(keep).buffer(-45, join_style=1).buffer(45, join_style=1).simplify(4)
        for q in getattr(p, "geoms", [p]):
            if q.area < 14000: continue
            slab(q, -6, 5, art.GRASS, IVORY, 256)
            if k in (0, 2) and q.area > 36000:
                # Canopy is set back from the stair landings.
                from shapely.ops import polylabel
                root = polylabel(q, tolerance=4)
                if root.distance(q.boundary) > 64:
                    g.prop(art.MODEL["tree"], (root.x, root.y, 1), 32 + k * 55, .64, probed=True)
                    q = q.difference(root.buffer(18))
            grove(g, q, 5, 540 + k, math.ceil(q.area / 5600))
    for i in range(9):          # a row of columns that once was a hall, along the south
        a = -103 + 4.6 * i; x, y = spot(a, 1290 + 60 * math.sin(i * 1.3)); k = (1, 1, .55, 1, .3, 1, 1, .7, 1)[i]
        if keep.buffer(24).contains(Point(x, y)) or not LAND.buffer(-50).contains(Point(x, y)): continue
        if k == 1: h.column(g, x, y, 0, 290, 21)
        else: h.lathe(g, (x, y, 0), [(9, 290 * k + 9), (18, 290 * k), (21, 26), (24, 24), (24, 18), (29, 16), (29, 0)], [MARBLE, MARBLE, GOLD, GOLD, MARBLE, MARBLE], 14, "default")
    for x, y, yaw, l in ((-120, -1130, 20, 150), (60, -1225, 75, 100), (420, -980, 130, 120), (-1180, -330, 40, 110), (1180, 40, 15, 90)): turned(*at(x, y), 0, 42, l, 46, yaw, MARBLE)
    statue(*at(120, 1500), 0, 250, .95)
    # The tree and low wall frame the left of the entrance from the west arch.
    border(g, slab, [at(x,y) for x,y in ((1170,-380),(1290,-540),(1470,-490),(1650,-376),(1380,-295))],
           0, 619, (*at(1360,-415), 84, 1.12))
    # Three braziers make a deliberate approach to the well; six scattered
    # identical fires turned the plaza into an asset showroom.
    for x, y in ((1010, 130), (-1080, -760), (-120, 860)): g.model("brazier", (*at(x, y), 0), 0, 1.05); g.lamp((*at(x, y), 190), 135, 520, "255 224 184"); g.fx(f"plaza_fire_{x}", "particles/burning_fx/env_fire_small.vpcf", (*at(x, y), 95)); setp(g.E, g.E[g.b.kids[-1]], "start_active", 1)
    # ------------------------------------------------ the edge, the gate in the north to the arena, clouds and light
    o = [(round(x, 1), round(y, 1)) for x, y in shapely.geometry.polygon.orient(LAND.difference(rect(-2705, -700, -2000, -200)).simplify(8)).exterior.coords[:-1]]; curb(o, 0, [*TONGUE.values(), NORTH.buffer(30), TOP.buffer(230), ROAD.buffer(30), rect(-2780, -760, -2600, -240), *[flat([spot(a, 1300), spot(a, 1700)], 260) for a in (47.6, -137.5, -46.5)]], 21, .3); o = [(round(x, 1), round(y, 1)) for x, y in shapely.geometry.polygon.orient(TOP.simplify(8)).exterior.coords[:-1]]; curb(o, 96, [ground.difference(TOP).buffer(20), *[TONGUE[n].buffer(20) for n in ("serpent", "spider")], flat([spot(138, 1300), spot(138, 1700)], 260)], 22, .3)
    nx, ny = at(20, 1870)
    for s in (-1, 1): h.column(g, nx + s * 150, ny, 0, 380, 26)
    g.block((nx - 200, ny - 30, 380), (nx + 200, ny + 30, 412), MARBLE); g.block((nx - 208, ny - 36, 412), (nx + 208, ny + 36, 424), GOLD); h.torus(g, (nx, ny, 510), 66, 7, (0, 1, 0), SHINE, 40, 10);
    e = LAND.buffer(26).exterior; box_ = unary_union([plan.jail(n, 20) for n in DOCK] + [s.buffer(60) for s in plan.STAIRS.values()] + [ROAD.buffer(60), NORTH.buffer(60)]); n = round(e.length / 380)
    for i in range(n):
        x, y = e.interpolate(e.length * (i + R.random() * .6) / n).coords[0]
        if not box_.contains(Point(x, y)): h.cloud(g, x, y, -150 + R.uniform(-60, 0), R.uniform(150, 260), R, balls=5)
    for n in DOCK: x, y = out(n, data(src, n)["front"]); [h.cloud(g, x + R.uniform(-320, 320), y + R.uniform(-320, 320), DOCK[n][2] - 330 - R.uniform(0, 120), R.uniform(200, 320), R, balls=5) for _ in range(2)]
    for x, y in ((900, 300), (-300, 700), (-1150, 100), (-600, -1050), (350, -1200), (1400, -300)): g.lamp((*at(x, y), 330), 130, 1100, "255 236 206")
    q = lambda x0, y0, z0, x1, y1, z1, v: g.b.probe((C[0] + x0, C[1] + y0, z0), (C[0] + x1, C[1] + y1, z1), v)
    q(-1720, -1720, -20, 2200, 1950, 560, 112); q(-500 + E[0] - C[0], -500 + E[1] - C[1], -1000, 500 + E[0] - C[0], 500 + E[1] - C[1], 0, 128); q(-3400, -3400, -300, 2400, 3400, 1500, 256); g.b.cubemap((*at(900, -250), 260), (C[0] - 3400, C[1] - 3400, -900), (C[0] + 2700, C[1] + 3400, 2200), 1)
    back = [[*at(x, y), 4, 180] for x, y in ((1900, -60), (1830, -60), (1760, -60), (1900, -130), (1830, -130), (1760, -130), (1690, -60), (1690, -130))]
    for x, y, *_ in back: assert ground.contains(Point(x, y).buffer(20))
    return dict(center=C, flights=flights, cells=DOORS, open=[bx, by, DECK + 46], back=back, split=(C[0] + 2140 - 2150) / 2)
