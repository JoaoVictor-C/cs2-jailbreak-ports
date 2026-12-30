"""The arena of the angels north of the plaza: Stadium in a sunken bowl, Slither on the hill, Longjump over the open sky. Plan and check: ../../design/arena.py. The three games are the finished ones, fitted by fit.py and fields.py. NOTES.md"""
import math, os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "design"))
import shapely
from shapely.geometry import Polygon, LineString, Point, box as rect
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
import arena as plan                # design/arena.py
from common import *
import art, heaven as h
from sanctuary import PAVE, border, grove
from heaven import GOLD, IVORY, SHINE
import meridian
MARBLE = meridian.STONE
S, Q, J, FLOOR, HILL_Z, LOW_Z, DECK = plan.S, plan.Q, plan.J, plan.FLOOR, plan.HILL_Z, plan.LOW_Z, plan.DECK
MAIN, HILL, LOW, FAR, PIT, BROKEN, GALLERY, WATCH, PULPIT, FEATHER = (getattr(plan, k) for k in "MAIN HILL LOW FAR PIT BROKEN GALLERY WATCH PULPIT FEATHER".split())
flat = plan.flat; ROWS, DEEP = plan.N_STEP, plan.STEP_D; RIM = PIT.buffer(DEEP * (ROWS - 1), join_style=1, quad_segs=4); at = lambda o, x, y: (o[0] + x, o[1] + y)
whole = lambda p: max(getattr(p, "geoms", [p]), key=lambda q: q.area)
HILL_UP = whole(HILL.difference(MAIN.buffer(26 * 7, join_style=1, quad_segs=3)).simplify(1.5)); LOW_DOWN = whole(LOW.difference(MAIN.buffer(26 * 7, join_style=1, quad_segs=3)).simplify(1.5)); SNAKE = Point(Q).buffer(785, 24)
RIM_LAND = MAIN.difference(RIM)
GROUND = [(PIT.difference(BROKEN), FLOOR), (RIM_LAND, 0), (HILL_UP.difference(SNAKE), HILL_Z), (LOW_DOWN, LOW_Z), (FAR, LOW_Z)]        # for the check of the places where people are put
BACK = [[-4700 + 70 * (i % 6) - 175, 2120 + 60 * (i // 6), 4, 90] for i in range(12)]
def height(x, y):
    """the ground below a place"""
    p = Point(x, y)
    if PIT.contains(p): return FLOOR
    if RIM.contains(p): return FLOOR + 16 * math.ceil(p.distance(PIT) / DEEP)
    return HILL_Z if HILL_UP.contains(p) else LOW_Z if LOW.contains(p) or FAR.contains(p) else 0
# Expose the exact edge of the approach to the common perimeter builder.
APPROACH = whole(Polygon([(-5010,1440),(-4690,1440),(-4470,1580),(-4440,2020),
                          (-5150,2040),(-5140,1610)]).difference(MAIN).difference(plan.plaza.LAND))

def build(g, K):
    slab, turned, curb, steps, ramp, rock = (K[k] for k in "slab turned curb steps ramp rock".split())
    assert all(tuple(K["at"][game][:2])==center for game,center in
               (("stadium",S),("slither",Q),("longjump",J)))
    R = random.Random(311)
    road = APPROACH.difference(K["PLAZA"])
    # ------------------------------------------------ ground: the rim, nine rows down to the field, the hill and the low land with their round steps
    slab(PIT.difference(BROKEN), -221, FLOOR, PAVE); slab(RIM_LAND, -221, 0, PAVE); slab(road, -60, 0, PAVE); last = PIT
    for k in range(1, ROWS):
        p = PIT.buffer(DEEP * k, join_style=1, quad_segs=4); slab(p.difference(last).difference(BROKEN), -221, FLOOR + 16 * k, MARBLE)
        if k % 3 == 0: slab(last.buffer(3, join_style=1, quad_segs=4).difference(last.buffer(-1.2, join_style=1, quad_segs=4)).difference(BROKEN), FLOOR + 16 * k - 3, FLOOR + 16 * k + .5, GOLD, GOLD, physics="none")
        last = p
    for land, top, z, up in ((HILL, HILL_UP.difference(SNAKE), HILL_Z, 1), (LOW, LOW_DOWN, LOW_Z, -1)):
        low = -36 if up > 0 else -156; slab(top, low, z, PAVE); old = MAIN; rest = land.difference(HILL_UP if up > 0 else LOW_DOWN)
        for k in range(1, 9):
            p = MAIN.buffer(26 * k, join_style=1, quad_segs=3) if k < 8 else land.buffer(1); q = rest.intersection(p).difference(old); slab(q, low, z if k == 8 else up * 12 * k, MARBLE); old = old.union(p)
    slab(FAR, -156, LOW_Z, PAVE)
    coords = lambda p: list(orient(p).exterior.coords)[:-1]
    rock(coords(MAIN), -222, 2100, 41); rock(coords(HILL), -37, 1500, 42); rock(coords(LOW), -157, 900, 43); rock(coords(FAR), -157, 700, 44); art.island(g, [(x, y) for x, y in coords(road.buffer(-12).segmentize(90))], -61, 330, 45, IVORY, rock=IVORY)
    # ------------------------------------------------ the feather that fell: the way from the far bank to the north of the bowl
    line = LineString(FEATHER); L, W = line.parallel_offset(55, "left", join_style=2), line.parallel_offset(55, "right", join_style=2); a, b = list(L.coords), list(W.coords); a = a if math.dist(a[0], FEATHER[0]) < 90 else a[::-1]; b = b if math.dist(b[0], FEATHER[0]) < 90 else b[::-1]; t, zs = 0, []
    for i in range(len(FEATHER)): zs.append(LOW_Z + (0 - LOW_Z) * min(1, t / (line.length - 180)) + (.6 if i else .4)); t += math.dist(FEATHER[i], FEATHER[i + 1]) if i < len(FEATHER) - 1 else 0
    for i in range(len(FEATHER) - 1): ramp((a[i], b[i]), (a[i + 1], b[i + 1]), zs[i], zs[i + 1], MARBLE)
    n = 53
    for i in range(1, n):
        p, q = line.interpolate(line.length * i / n), line.interpolate(line.length * min(1, i / n + .01)); w = math.atan2(q.y - p.y, q.x - p.x); z = LOW_Z + (0 - LOW_Z) * min(1, i / n * line.length / (line.length - 180)) - 34; big = 250 * math.sin(math.pi * min(1, .16 + .8 * i / n)) ** .7
        if MAIN.buffer(-20).contains(p) or FAR.buffer(-20).contains(p): continue
        for s in (-1, 1): m = w + s * 1.05; h.blade(g, (p.x + 40 * math.cos(m), p.y + 40 * math.sin(m), z), (math.cos(m), math.sin(m), .05 + .03 * (i % 3)), (-math.sin(m), math.cos(m), 0), big * R.uniform(.86, 1.05), 92, 26, 7, n=8)
    # ------------------------------------------------ the bridge of the guards, all of it at 192: gallery over the south rows, pulpit at Slither, lookout at Longjump
    way = unary_union([flat(plan.WEST, 120), flat(plan.EAST, 120)]); w0, e1 = plan.WEST[-1], WATCH.centroid.coords[0]
    landing = rect(e1[0]+110, e1[1]-65, e1[0]+160, e1[1]+65)
    deck = unary_union([way, GALLERY, WATCH, landing]).simplify(.25)
    slab(deck, DECK - 24, DECK, PAVE); slab(deck.buffer(5, join_style=2).difference(deck.buffer(-1, join_style=2)), DECK - 14, DECK - 5, meridian.TRIM, meridian.TRIM, physics="none")
    stair_x, sy = S[0] + 140, S[1] - 1010; d = (plan.WEST[-1][0] - plan.WEST[-2][0], plan.WEST[-1][1] - plan.WEST[-2][1]); yaw = math.atan2(d[1], d[0]); u = (math.cos(yaw), math.sin(yaw)); out = lambda f, s=0: (w0[0] + u[0] * f - u[1] * s, w0[1] + u[1] * f + u[0] * s)
    openings = unary_union([rect(stair_x, sy - 20, stair_x + 130, sy + 14), flat([out(-14), out(30)], 100), rect(e1[0] + 146, e1[1] - 57, e1[0] + 172, e1[1] + 57)]); # Replace the north arc of the lookout parapet with open stone balusters.
    arc = Polygon([e1]+[(e1[0]+220*math.cos(t),e1[1]+220*math.sin(t)) for t in (math.radians(a) for a in (55,90,125))])
    g.model("mer_rail",(*e1,DECK),90,probed=False)
    rail = deck.difference(deck.buffer(-10, join_style=2)).difference(openings.union(arc)); slab(rail, DECK, DECK + 30, MARBLE); slab(rail.buffer(1.5, join_style=2), DECK + 30, DECK + 34, meridian.TRIM, meridian.TRIM, physics="none")
    steps(stair_x, sy - 288, stair_x + 130, sy, "+y", 0, DECK, 12, flush=1)
    for i in range(5):
        turned(*out(14.4 + 28.8*i), HILL_Z-8, DECK-16*(i+1), 28.8, 100, math.degrees(yaw), MARBLE)
    for side in (-60,50):
        ramp((out(0,side),out(0,side+10)),(out(144,side),out(144,side+10)),DECK+28,HILL_Z+28,MARBLE)
    x = e1[0] + 160; steps(x, e1[1] - 55, x + 24 * 18, e1[1] + 55, "+x", DECK, LOW_Z, 18, flush=1)
    # Exclude full stair runs, their landings, game desks and the routes
    # around the bowl. A column must fit both the floor and the bridge.
    busy = unary_union([rect(stair_x,sy-288,stair_x+130,sy),
                        rect(x,e1[1]-55,x+432,e1[1]+55),
                        flat([out(-40),out(200)], 130), WATCH,
                        rect(-8546,2470,-8206,2620),
                        Point(at(Q,-300,-850)).buffer(95)]).buffer(82)
    supports = []
    def support(c):
        foot = Point(c).buffer(26)
        if not deck.contains(foot) or busy.intersects(foot): return
        if any(math.dist(c, other) < 160 for other in supports): return
        for ground,z in ((RIM_LAND,0), (HILL_UP,HILL_Z), (LOW_DOWN,LOW_Z)):
            if ground.contains(foot):
                g.model(f"d1_pier_{DECK-24-z}_16", (*c,z), probed=False)
                supports.append(c)
                return
    for pts in (plan.WEST, plan.EAST):
        line = LineString(pts)
        for dist in range(100, int(line.length), 385):
            support(line.interpolate(dist).coords[0])
    # The gallery spans the seating rows without columns on the treads.
    for side in (-1,1):
        c = at(S, side*350, -1150)
        if RIM_LAND.contains(Point(c).buffer(32)) and not busy.intersects(Point(c).buffer(32)):
            g.model("d1_pier_146_19", (*c,0), probed=False)
            slab(rect(c[0]-31,c[1]-30,c[0]+31,c[1]+185),146,168,MARBLE)
    pulpit = PULPIT.union(rect(-8546, 2495, -8442, 2595)); slab(pulpit, HILL_Z - 10, DECK, PAVE, MARBLE); slab(pulpit.buffer(5, join_style=2).difference(pulpit.buffer(-1, join_style=2)), DECK - 14, DECK - 5, meridian.TRIM, meridian.TRIM, physics="none"); r = pulpit.difference(pulpit.buffer(-10, join_style=2)).difference(rect(-8466, 2493, -8406, 2597)); slab(r, DECK, DECK + 30, MARBLE); slab(r.buffer(1.5, join_style=2), DECK + 30, DECK + 34, meridian.TRIM, meridian.TRIM, physics="none"); steps(-8442, 2495, -8274, 2595, "-x", HILL_Z, DECK, 6, flush=1)
    # ------------------------------------------------ the great seraph watches the game. Its wings lie around the bowl, the left one is whole, the right one broke off with the rock
    eye = at(S, -40, 1420); g.seraph("great", (*eye, 330), 270, 3.9); h.lathe(g, (*eye, 0), [(120, 40), (150, 34), (168, 0)], [GOLD, MARBLE], 40, "default"); h.torus(g, (*eye, 1560), 330, 16, (0, -.25, 1), SHINE, 64, 12); h.torus(g, (*eye, 1560), 390, 6, (0, -.25, 1), GOLD, 64, 8); g.lamp((eye[0], eye[1] - 330, 700), 900, 1500, "255 232 196")
    edge = MAIN.buffer(500, join_style=1).buffer(-425, join_style=1).exterior; e0 = edge.project(Point(eye[0], eye[1] + 400)); gone = HILL.buffer(70)
    def feather(t, k, side):
        """t = way along the edge from the seraph, k = 0 (at the shoulder) to 1 (tip)"""
        p, r, q = (edge.interpolate((e0 + side * (t + w)) % edge.length) for w in (0, -170, 170)); a = math.atan2(q.y - r.y, q.x - r.x); o = a + (math.pi / 2 if side < 0 else -math.pi / 2); o = o if not MAIN.contains(Point(p.x + 60 * math.cos(o), p.y + 60 * math.sin(o))) else o + math.pi
        if gone.contains(p) or BROKEN.buffer(60).contains(p) or plan.ROAD.buffer(120).contains(p) or LOW.buffer(60).contains(p) or way.buffer(190).contains(p): return
        long = 370 + 1060 * (1 - k) ** 1.45 + 165 * math.sin(math.pi * k * 2)
        for m, lift, back in ((1, -60, 0), (.62, -30, 34), (.36, -20, 60)): h.blade(g, (p.x - back * math.cos(o), p.y - back * math.sin(o), lift), (.30 * math.cos(o) + (.16 + .75*k) * math.cos(a), .30 * math.sin(o) + (.16 + .75*k) * math.sin(a), 1), (math.cos(a), math.sin(a), 0), long * m * R.uniform(.96, 1.04), 150 + 130 * m * (1 - .5 * k), long * m * .05 * (1 if side > 0 else -1), 12, n=12)
    whole_way = 4700
    for i in range(24): k = i / 23; feather(300 + (whole_way - 300) * k, k, 1 if edge.is_ccw else -1)
    # A few broken feathers tell the story of the fallen seraph; avoid a
    # continuous feather fence around the whole arena.
    for i in range(3): feather(370 + 190 * i, .16 + .12 * i, -1 if edge.is_ccw else 1)
    for x, y, a, up, l in ((1330, 1010, 40, 58, 420), (1560, -330, 20, 50, 300)):          # what is left of the right wing sticks in the ground
        c = at(S, x, y); m, k = math.radians(a), math.radians(up); d = (math.cos(m) * math.cos(k), math.sin(m) * math.cos(k), math.sin(k)); MAIN.contains(Point(c)) and h.blade(g, (*c, height(*c) - 26), d, (-math.sin(m), math.cos(m), 0), l, l * .26, 40, 9, physics="default")
    # ------------------------------------------------ gate to the plaza, things that stand around, grass and trees
    border(g, slab, [(-5117,1620),(-5050,1650),(-5015,1820),(-5080,1975),(-5118,1970)], 0, 817)
    border(g, slab, [(-4562,1620),(-4488,1610),(-4475,1990),(-4595,1888),(-4610,1720)], 0, 818, (-4540,1810,78,.68))
    blocked = unary_union([way.buffer(20), rect(-5030, 1900, -4350, 2300), busy.buffer(40), PULPIT.buffer(60), rect(-8546, 2470, -8206, 2620), Point(Q).buffer(870), Point(at(Q, -300, -850)).buffer(80), rect(-1548, 2640, -298, 2790), Point(e1).buffer(210), rect(-1248, 3860, -498, 4100), flat(plan.FEATHER, 170), Point(eye).buffer(260), rect(S[0] - 520, S[1] + 1100, S[0] + 520, S[1] + 1200)])
    lawns = 0
    for land, z, spots in ((RIM_LAND.difference(PIT.buffer(DEEP * ROWS + 80)), 0, ((-5640, 2150, 380, 110, -12), (-3750, 2130, 300, 120, 14), (-5700, 4680, 330, 120, 14), (-5080, 4860, 170, 130, 0), (-3260, 2330, 200, 120, 40))), (HILL_UP, HILL_Z, ((-7170, 2480, 180, 130, 10), (-9596, 3560, 170, 420, 0), (-9166, 2760, 260, 130, -40), (-9276, 4330, 300, 150, 30), (-8366, 4500, 300, 110, 15))), (LOW_DOWN, LOW_Z, ((-1248, 2520, 260, 90, 4), (-178, 2620, 130, 90, 0))), (FAR, LOW_Z, ((-1288, 4150, 220, 110, -10), (-348, 4080, 170, 90, 0)))):
        for x, y, rx, ry, t in spots:
            t = math.radians(t); p = Polygon([(x + rx * w * math.cos(a) * math.cos(t) - ry * w * math.sin(a) * math.sin(t), y + rx * w * math.cos(a) * math.sin(t) + ry * w * math.sin(a) * math.cos(t)) for a, w in ((2 * math.pi * i / 16, R.uniform(.82, 1.06)) for i in range(16))]).intersection(land.buffer(-52)).difference(blocked).buffer(-30, join_style=1).buffer(30, join_style=1).simplify(4)
            for q in getattr(p, "geoms", [p]):
                if q.area < 9000: continue
                lawns += 1
                slab(q, z - 6, z + 5, art.GRASS, IVORY, 256)
                grove(g, q, z + 5, 800 + lawns, math.ceil(q.area / 5500))
    # ------------------------------------------------ the edges, clouds, light
    curb(coords(HILL_UP), HILL_Z, [MAIN.buffer(195)])
    curb(coords(LOW_DOWN), LOW_Z, [MAIN.buffer(195), plan.JUMP[-1].buffer(30)])
    curb(coords(FAR), LOW_Z, [plan.JUMP[1].buffer(30), flat(plan.FEATHER, 200)])
    solid = unary_union([MAIN, HILL, LOW, FAR, road, *plan.JUMP.values()])
    for land, z, w in ((MAIN, -330, 280), (HILL, -190, 260), (LOW, -260, 190), (FAR, -260, 190)):
        e = land.buffer(40).exterior; n = round(e.length / 430)
        for i in range(n):
            p = e.interpolate(e.length * (i + R.random() * .6) / n)
            if not solid.contains(p) and not Point(J).buffer(700).contains(p): h.cloud(g, p.x, p.y, z + R.uniform(-60, 0), w * R.uniform(.7, 1.3), R, balls=5)
    for x, y in ((-1348, 3260), (-548, 3420), (-948, 3330)): h.cloud(g, x, y, -560, 260, R, balls=6)
    for x, y, z in ((-4700, 2150, 330), (-6000, 2400, 330), (-8716, 2450, 420), (-8716, 4450, 420), (-2300, 2560, 300), (-848, 4080, 240), (-5600, 4700, 330)): g.lamp((x, y, z), 130, 1100, "255 236 206")
    probe, cube = g.b.probe, g.b.cubemap
    probe((-6640, 1940, -180), (-2800, 5080, 440), 128); probe((-9910, 2220, 60), (-6460, 4720, 560), 128); probe((-3000, 2360, -120), (100, 4420, 420), 112); probe((-5060, 1400, -20), (-4560, 2000, 300), 112); probe((-10450, 1300, -800), (450, 5800, 1800), 256)
    cube((*S, 160), (S[0] - 1700, S[1] - 1150, -200), (S[0] + 1700, S[1] + 1230, 1000), 2); cube((*Q, 330), (Q[0] - 1150, Q[1] - 1250, 40), (Q[0] + 1050, Q[1] + 1200, 1100), 2); cube((*J, 160), (J[0] - 960, J[1] - 940, -500), (J[0] + 960, J[1] + 1080, 900), 2); cube((-4700, 2120, 200), (-10450, 1300, -900), (450, 5800, 2200), 1); print("arena:", lawns, "lawns")
    for x, y, *_ in BACK: assert RIM_LAND.contains(Point(x, y).buffer(20)), (x, y)
    return dict(back=BACK, y=2250)
