"""The gray hotel as numbers: spaces that are carved out of solid masses, stairs, windows, and a walking test.   python building.py  -> checks, seconds on foot, floors.png
x = east, y = north, foyer floor = 0. A storey is 224 (208 of air, 16 of floor). Version 2 (2027-01-01): version 1 was a ring around a lobby, João: "too symmetric, too artificial, not truly a hotel".
THE STORY OF THE HOUSE, every odd thing in the plan comes from it: 1. the OLD HOUSE, an L: foyer with mezzanine, stair hall, rooms on a corridor. 2. Its yard got a glass roof: the PALM COURT. 3. Casino and billiard room were built on at the back, the ballroom over the kitchen.
4. The ANNEX follows the bent street, so it leaves the house at an angle: shops below, guest rooms above. 5. The theatre at its end, the pool in the yard between, the sports hall behind the garden. Halls of games keep straight axes (their scripts need that)."""
import heapq, math, os, sys, itertools
import numpy as np, shapely, shapely.affinity
from shapely.geometry import Polygon as P, box, Point, LineString; from shapely.ops import unary_union as U
D = os.path.dirname(os.path.abspath(__file__)); H, AIR, T = 224, 208, 16; MITRE = dict(join_style=2, mitre_limit=3); STAR = (-620, 60)
# a wall to measure along: start, direction in degrees. s = along it, d = to the right of it
AN = (16, -564, -10); STREET = (-1400, -1330, 180); BACK = (-1444, 1376, -90); STAFF = (300, 1100, 90)
def at(f, s, d): a = math.radians(f[2]); u, v = math.cos(a), math.sin(a); return f[0] + u * s + v * d, f[1] + v * s - u * d
quad = lambda f, s0, s1, d0, d1: P([at(f, s0, d0), at(f, s1, d0), at(f, s1, d1), at(f, s0, d1)])
CELL, SPACE, OPEN, SOLID, GLASS, TEXT, MASS, TREE, SPAWN_T, FAKE, RUNNER, LAMP, FLIGHTS, CLIPS, FENCE = [], [], [], [], [], [], [], [], [], [], [], [], [], [], []        # TEXT = (words, x, y, z, direction it looks to, size)
def space(name, p, z, top, color="wall", sky=False, lamp=True): SPACE.append(dict(n=name, p=p, z=z, top=top, c=color, sky=sky, lamp=lamp)); return p
def hole(x0, y0, x1, y1, z0, z1): OPEN.append((box(x0, y0, x1, y1), z0, z1))
def pane(p, z0, z1): OPEN.append((p, z0, z1)); GLASS.append((p, z0, z1))
def stair(P0, along, across, width, z, n=28, rise=8, tread=14, deep=16):
    """a flight, closed below. deep = how far its body goes below the floor it starts on (0 on the ground)"""
    for i in range(n): a = [P0[k] + along[k] * tread * i for k in (0, 1)]; b = [a[k] + along[k] * tread for k in (0, 1)]; SOLID.append((P([a, b, [b[k] + across[k] * width for k in (0, 1)], [a[k] + across[k] * width for k in (0, 1)]]), z - deep, z + rise * (i + 1), "step"))
    m = [P0[k] + across[k] * width / 2 for k in (0, 1)]; FLIGHTS.append((tuple(m), tuple(m[k] + along[k] * tread * n for k in (0, 1)), z, z + rise * n))
def well(name, f, s0, s1, lanes, zs, doors, color, top, land=88):
    """staircase beside wall f. Flights change between two lanes"""
    d0, d1 = lanes[0][0], lanes[1][1]; space(name, quad(f, s0, s1, d0, d1), zs[0], top, color); u = [at(f, 1, 0)[i] - at(f, 0, 0)[i] for i in (0, 1)]; v = [at(f, 0, 1)[i] - at(f, 0, 0)[i] for i in (0, 1)]; SOLID.append((quad(f, s0 + land, s1 - land, lanes[0][1], lanes[1][0]), zs[0], top, "wall"))
    for i, z in enumerate(zs):
        up = i % 2 == 0; end = (s0, s0 + land) if up else (s1 - land, s1); l = lanes[i % 2]
        if i: SOLID.append((quad(f, *end, d0, d1), z - T, z, "floor"))
        if z in doors: OPEN.append((quad(f, sum(end) / 2 - 38, sum(end) / 2 + 38, -3, 19), z, z + 112))
        if i < len(zs) - 1: stair(at(f, s0 + land if up else s1 - land, l[0]), u if up else [-q for q in u], v, l[1] - l[0], z, tread=(s1 - s0 - 2 * land) / 28, deep=16 if i else 0)
        else: q = (s0 + land, s0 + land + 8) if up else (s1 - land - 8, s1 - land); SOLID.append((quad(f, *q, *l), z - T, z + 40, "rail"))        # the last landing ends at a hole
def down(x, y0, y1, way, z, top=0):
    """steps down from a door in the wall x = const into a lower hall. way = +1 to the east"""
    n = (top - z) // 8 - 1
    for i in range(n): w = (i + 1) * 14; SOLID.append((box(min(x, x + way * w), y0, max(x, x + way * w), y1), z, z + 8 * (n - i), "step"))
def down_y(y, x0, x1, way, z, top=0):
    n = (top - z) // 8 - 1
    for i in range(n): w = (i + 1) * 14; SOLID.append((box(x0, min(y, y + way * w), x1, max(y, y + way * w)), z, z + 8 * (n - i), "step"))
# ---------------------------------------------------------------- 1. the old house: entrance, foyer with mezzanine, stair hall
MASS += [(box(-1416, -1346, 16, -544), -16, 680), (box(-1776, -576, -1268, 1392), 432, 680)]
WALLS = [U([box(-1416, -1346, 16, -544), box(-1776, -576, -1268, 1392)]), quad(AN, -30, 2496, 0, 824).difference(box(-500, -1400, 16, 0))]
space("ENTRANCE", box(-1210, -1600, -830, -1346), 0, 184, "lobby"); hole(-1130, -1350, -910, -1320, 0, 136); pane(box(-1150, -1618, -890, -1598), 0, 136); SOLID.append((box(-1290, -1800, -750, -1616), 168, 184, "wood"))
space("FOYER", box(-1400, -1330, -440, -560), 0, 432, "lobby"); SOLID += [(U([box(-1400, -1330, -440, -1170), box(-1400, -1330, -1240, -560)]), 208, 224, "floor"), (U([box(-1240, -1170, -440, -1162), box(-1240, -1170, -1232, -560)]), 224, 264, "rail")]
SOLID += [(box(x - 12, y - 12, x + 12, y + 12), 0, 208, "column") for x, y in ((-1228, -1158), (-960, -1158), (-690, -1158), (-1228, -860))]; SOLID += [(box(-1330, -1010, -1290, -660), 0, 44, "wood"), (box(-760, -900, -700, -740), 0, 18, "bed"), (box(-640, -900, -580, -740), 0, 18, "bed"), (box(-560, -1290, -470, -1200), 0, 40, "wood")]
[pane(box(x, -1349, x + 84, -1327), z, z + (104 if z < 99 else 120)) for x, zs in ((-1370, (44, 264)), (-1060, (264,)), (-1230, (264,)), (-900, (264,)), (-790, (44, 264)), (-640, (44, 264)), (-530, (264,))) for z in zs]
space("STAIR HALL", box(-424, -1330, 0, -560), 0, 656, "lobby"); hole(-444, -736, -420, -576, 0, 150); hole(-444, -1322, -420, -1180, 224, 344); pane(box(-360, -1260, -60, -620), 656, 680)
[pane(box(x, -1349, x + 84, -1327), 270, 590) for x in (-380, -140)]; stair((-424, -752), (0, -1), (1, 0), 190, 0, deep=0); stair((-190, -1144), (0, 1), (1, 0), 190, 224); SOLID += [(box(-424, -1330, 0, -1144), 208, 224, "floor"), (box(-234, -1144, -190, -752), 0, 264, "wall"), (U([box(-424, -1330, -226, -560), box(-424, -752, 0, -560)]), 432, 448, "floor"), (box(-234, -1330, -226, -752), 448, 488, "rail")]
# ---------------------------------------------------------------- 2. the palm court with the long gallery on one side and the loggia to the pool on the other
COURT = space("PALM COURT", box(-1268, -544, 132, 636), -24, 432, "garden", lamp=False); hole(-1010, -564, -690, -540, 0, 160); down_y(-544, -1010, -690, 1, -24); pane(box(-1100, -400, -40, 500), 432, 448)
space("LONG GALLERY", box(-1444, -544, -1284, 1510), 0, AIR, "arcade"); hole(-1394, -564, -1290, -540, 0, 128); space("UPPER GALLERY", box(-1444, -544, -1284, 1510), 224, 224 + AIR, "lobby"); hole(-1394, -564, -1290, -540, 224, 344)
for y0, y1 in ((-430, -250), (-60, 190), (330, 560)): hole(-1290, y0, -1264, y1, 0, 150); down(-1268, y0, y1, 1, -24)
for y0, y1 in ((-500, -330), (-280, -110), (-60, 110), (160, 330), (380, 550)): hole(-1290, y0, -1264, y1, 264, 400)
MASS.append((box(132, -560, 700, 1100), -16, 448)); space("LOGGIA BAR", box(148, -544, 684, 400), 0, AIR, "library"); SOLID.append((box(420, 120, 620, 160), 0, 44, "wood"))
for y0, y1 in ((-470, -250), (-170, 90)): hole(128, y0, 152, y1, 0, 150); down(132, y0, y1, -1, -24)
for y0, y1 in ((-500, -360), (-310, -130), (-80, 100), (230, 350)): hole(680, y0, 704, y1, 0, 150)
space("CHANGING ROOMS", box(316, 416, 684, 636), 0, AIR, "pool"); hole(680, 480, 704, 560, 0, 112)
space("CROSS PASSAGE", U([box(-1300, 652, 684, 812), box(148, 796, 300, 1400)]), 0, AIR, "arcade"); hole(-1290, 660, -1264, 800, 0, 136); hole(680, 664, 704, 800, 0, 136); hole(-470, 630, -250, 656, 0, 150); down_y(636, -470, -250, -1, -24)
TREE += [(-1120, 470), (-980, -420), (-250, 440), (-60, -380), (-130, 330)]; SOLID += [(Point(x, y).buffer(r, 3), -24, 16, "tree") for x, y, r in ((-1090, 440, 90), (-190, 390, 120), (-90, -400, 70), (-980, -400, 64))]
# ---------------------------------------------------------------- 3. casino, billiard room, ballroom over the kitchen
space("CASINO", box(-3100, -640, -1460, 760), -32, 416, "casino"); hole(-1464, 110, -1440, 330, 0, 136); down(-1460, 110, 330, -1, -32); SOLID += [(box(-1640, -640, -1460, 760), 208, 224, "staff"), (box(-1648, -640, -1640, 760), 208, 264, "rail")]; hole(-1464, 170, -1440, 250, 224, 336)
space("BILLIARD ROOM", box(-2560, 1392, -1460, 2432), 0, 416, "roulette"); hole(-1464, 1400, -1440, 1500, 0, 128); SOLID += [(box(-1620, 1392, -1460, 2432), 208, 224, "staff"), (box(-1628, 1392, -1620, 2432), 208, 264, "rail")]; hole(-1464, 1410, -1440, 1490, 224, 336)
space("BALLROOM FOYER", box(-1268, 652, -300, 1084), 224, 224 + AIR, "ballroom"); hole(-1290, 700, -1264, 1030, 224, 380); space("BALLROOM", box(-1268, 1100, 132, 2500), 224, 864, "ballroom"); hole(-960, 1080, -640, 1104, 224, 380)
space("KITCHEN", box(-1268, 828, -140, 2000), 0, AIR, "staff"); hole(-1180, 808, -1090, 832, 0, 112); hole(-144, 1500, -116, 1590, 0, 112); space("GARDEN PASSAGE", box(-120, 796, 80, 2520), 0, AIR, "arcade"); space("LAUNDRY", box(-820, 2016, -140, 2480), 0, AIR, "staff"); hole(-144, 2200, -116, 2290, 0, 112)
well("BACK STAIRS", BACK, 16, 600, ((16, 158), (174, 316)), [0, 224, 448], {0, 224, 448}, "lobby", 656)
# ---------------------------------------------------------------- the way of the staff: from the annex along the first floor, windows to both yards
space("SERVICE PASSAGE", box(148, -544, 300, 1700), 224, 224 + AIR, "staff"); [pane(box(128, y, 152, y + 170), 264, 390) for y in (-480, -210, 60, 330)]; space("CAMERA ROOM", box(316, -544, 684, 200), 224, 224 + AIR, "staff"); hole(296, -240, 320, -160, 224, 336); pane(box(680, -460, 704, 120), 264, 390)
space("STAFF POOL BALCONY", box(316, 300, 684, 520), 224, 224 + AIR, "staff"); hole(296, 370, 320, 450, 224, 336); hole(680, 320, 704, 500, 264, 400); hole(128, 1180, 152, 1270, 224, 336)
well("STAFF STAIRS", STAFF, 16, 600, ((16, 158), (174, 316)), [-448, -224, 0, 224, 448], {-448, 0, 224, 448}, "staff", 656)
# ---------------------------------------------------------------- 4. the annex on the bent street: lifts where old and new meet, shops, staff, rooms
MASS += [(quad(AN, -30, 2496, 0, 824).difference(box(-500, -1400, 16, 0)), -16, 904)]
def roof(p, z, n, keep=None):
    for i in range(n): q = p.buffer(-8 - 11 * i, **MITRE); SOLID.append((q.difference(keep) if keep else q, z + 20 * i, z + 20 * i + 20, "roof"))
roof(WALLS[0], 680, 7, box(-400, -1300, -20, -580)); SOLID += [(box(-284, 652, 132, 1084), 224, 448, "roof"), (box(-400, -624, -362, -580), 680, 726, "roof"), (box(-400, -668, -362, -624), 680, 726, "roof"), (box(-400, -624, -362, -580), 726, 772, "roof")]; roof(WALLS[1], 904, 6)
def band(p, z0, z1, out): SOLID.append((p.buffer(out, **MITRE).difference(p.buffer(-1, **MITRE)), z0, z1, "column"))
for p, zs in ((WALLS[0], ((430, 444, 8), (664, 680, 16))), (WALLS[1], ((206, 220, 8), (430, 440, 5), (888, 904, 16)))): [band(p, *z) for z in zs]        # cornices
LIFT = P([(16, -1330), (16, -590), at(AN, 300, 16), at(AN, 300, 808), (30, at(AN, 300, 808)[1])]).intersection(quad(AN, -200, 300, 16, 808)).difference(box(-500, -2000, 16, 0))
for z, n in ((0, "LIFTS"), (224, "LIFTS 1st"), (448, "LIFTS 2nd")): space(n, LIFT, z, z + AIR, "lobby"); space(n + " way", box(150, -680, 286, -524), z, z + AIR, "lobby" if z != 224 else "staff")
hole(-4, -736, 20, -590, 0, 136); hole(-4, -1310, 20, -1170, 224, 344); hole(-4, -736, 20, -600, 448, 560)
END = box(2300, -1478, 2536, -1340)
for z, n, c in ((0, "SHOPPING ARCADE", "arcade"), (224, "STAFF CORRIDOR", "staff"), (448, "ANNEX CORRIDOR", "lobby")): space(n, U([quad(AN, 280, 2480, 332, 492)] + ([END] if z < 448 else [])), z, z + AIR, c)
def bay(name, s0, s1, side, z, color, w=72, h=112, glass=0):
    """a room of the annex. side -1 = to the pool, +1 = to the street"""
    d0, d1 = ((16, 316) if side < 0 else (508, 808)); space(name, quad(AN, s0, s1, d0, d1), z, z + AIR, color); m = (s0 + s1) / 2; OPEN.append((quad(AN, m - w / 2, m + w / 2, *((313, 335) if side < 0 else (489, 511))), z, z + h)); x, y = at(AN, m, 335 if side < 0 else 489); TEXT.append((name, x, y, z + h + 20, AN[2] + (-90 if side < 0 else 90), 50))
    if z == 448 and name[:3].isdigit(): a_ = math.radians(AN[2]); d_ = 324 if side < 0 else 500; CELL.append((int(name[:3]), quad(AN, m - w / 2, m + w / 2, d_ - 3, d_ + 3), ((w - 6) * math.cos(a_), (w - 6) * math.sin(a_))))
    if glass: pane(quad(AN, m - glass / 2, m + glass / 2, *((-3, 19) if side < 0 else (805, 827))), z + 36, z + 150)
bay("TEA ROOM", 320, 800, -1, 0, "library", 200, 130, 300); bay("BARBER", 816, 1090, -1, 0, "shaft"); bay("READING ROOM", 1106, 1900, -1, 0, "library", 110, 120, 500); bay("PHONES", 1916, 2150, -1, 0, "arcade"); bay("LUGGAGE ROOM", 2166, 2470, -1, 0, "shaft", 100)
bay("STREET BAR", 320, 980, 1, 0, "casino", 220, 130, 420); bay("TAILOR", 996, 1230, 1, 0, "arcade", 72, 112, 130); bay("FLOWERS", 1246, 1450, 1, 0, "garden", 72, 112, 110); bay("VIP LOUNGE", 1466, 2120, 1, 0, "ballroom", 120, 120, 400); bay("SHOP", 2136, 2400, 1, 0, "arcade", 72, 112, 150)
bay("GUARD OFFICE", 836, 1300, 1, 224, "staff", 110, 112, 360); bay("STAFF CANTEEN", 480, 1060, -1, 224, "staff", 72, 112, 260); bay("INFIRMARY", 1076, 1700, -1, 224, "clinic", 110, 112, 360); bay("STAFF BEDS", 1716, 2000, -1, 224, "staff", 72, 112, 120); bay("LOCKERS", 1316, 1800, 1, 224, "staff")
def table(x, y, z, n=3, turn=0):
    SOLID.append((Point(x, y).buffer(24, 3), z, z + 30, "wood"))
    for i in range(n): a = math.radians(turn + 360 / n * i); SOLID.append((Point(x + 46 * math.cos(a), y + 46 * math.sin(a)).buffer(12, 2), z, z + 18, "bed"))
for x, y, t in ((-880, 380, 10), (-700, 470, 50), (-540, 300, 80), (-330, -330, 0), (-180, -240, 35)): table(x, y, -24, 3, t)
for x, y, t in ((240, -440, 0), (250, -130, 40), (420, -330, 70), (560, -60, 20), (260, 300, 50)): table(x, y, 0, 4, t)
for s, d, t in ((400, 90, 0), (560, 110, 30), (710, 80, 60)): table(*at(AN, s, d), 0, 4, t)
for s, d, t in ((400, 730, 20), (520, 745, 0), (640, 712, 50)): table(*at(AN, s, d), 0, 3, t)
for s0, s1, d0, d1, h, m in ((1110, 1380, 18, 46, 110, "wood"), (1620, 1896, 18, 46, 110, "wood"), (1250, 1330, 190, 226, 18, "bed"), (1430, 1470, 110, 200, 18, "bed"), (1600, 1690, 170, 210, 30, "wood"), (400, 800, 560, 590, 44, "wood"), (1540, 1640, 740, 780, 18, "bed"), (1800, 1900, 740, 780, 18, "bed"), (860, 1080, 40, 70, 44, "wood"), (2180, 2250, 200, 290, 60, "wood")): SOLID.append((quad(AN, s0, s1, d0, d1), 0, h, m))
SOLID += [(quad(AN, 560, 900, 70, 110), 224, 254, "wood"), (box(2900, -60, 3160, -24), 0, 44, "wood"), (box(560, -440, 640, 60), 224, 254, "wood"), (box(-1100, 1100, -700, 1150), 0, 38, "wood"), (box(-1000, 1500, -500, 1560), 0, 38, "wood")]
RUNNER += [(U([box(-1400, -962, -430, -906), box(-1392, -962, -1336, 1340)]), 448), (quad(AN, 300, 2460, 384, 440), 448), (box(-1392, -540, -1336, 1480), 224), (box(-1040, -1322, -1000, -566), 0)]
# ---------------------------------------------------------------- guest rooms, second floor: rooms on both sides in the old house, a long corridor to the back, and the annex
Z = 448; space("SECOND FLOOR", U([box(-1444, -1014, -416, -854), box(-1444, -1014, -1284, 1376)]), Z, Z + AIR, "lobby"); [pane(box(-1288, y, -1264, y + 150), Z + 36, Z + 150) for y in (-420, -60, 300)]; no = [200]
def bed(p): SOLID.append((p, Z, Z + 20, "bed"))
def bath(at2, a0, a1, side, depth=104):
    """bathroom behind the door wall. at2(a, b): a = along that wall, b = into the room. side = where its own door is (+1 = at a1)"""
    q = lambda a, b, c, d: P([at2(a, c), at2(b, c), at2(b, d), at2(a, d)]); SOLID.append((q(a0, a1, depth, depth + 8), Z, Z + AIR, "wall")); w = (a1 - 8, a1) if side > 0 else (a0, a0 + 8)
    SOLID.append((q(*w, 0, 22), Z, Z + AIR, "wall")); SOLID.append((q(*w, 82, depth), Z, Z + AIR, "wall")); SOLID.append((q(*w, 22, 82), Z + 108, Z + AIR, "wall")); t = (a0, a0 + 28) if side > 0 else (a1 - 28, a1); SOLID.append((q(*t, 24, 100), Z, Z + 22, "column")); LAMP.append((*at2((a0 + a1) / 2, 50), Z + 150, 260, 260))
KIND = {201: 'twin', 202: 'double', 203: 'twin', 204: 'double', 205: 'corner', 206: 'single', 207: 'double', 208: 'balcony', 209: 'balcony', 210: 'triple'}
def room(x0, y0, x1, y1, dr, win):
    """a room for two in the old house. dr = door, win = window, as boxes"""
    no[0] += 1; space(str(no[0]), box(x0, y0, x1, y1), Z, Z + AIR, "room"); hole(*dr, Z, Z + 112); f_ = dr[2] - dr[0] > dr[3] - dr[1]; c_ = (dr[0] + dr[2]) / 2, (dr[1] + dr[3]) / 2; CELL.append((no[0], box(dr[0], c_[1] - 3, dr[2], c_[1] + 3) if f_ else box(c_[0] - 3, dr[1], c_[0] + 3, dr[3]), (66, 0) if f_ else (0, 66))); pane(box(*win), Z + 36, Z + 150); cx, cy = (dr[0] + dr[2]) / 2, (dr[1] + dr[3]) / 2; flat = dr[2] - dr[0] > dr[3] - dr[1]; away = (0, 1 if cy < (y0 + y1) / 2 else -1) if flat else (1 if cx < (x0 + x1) / 2 else -1, 0)
    TEXT.append((str(no[0]), cx - away[0] * 13, cy - away[1] * 13, Z + 132, math.degrees(math.atan2(-away[1], -away[0])), 50)); mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    o, e, p0 = (x0, x1, cx) if flat else (y0, y1, cy); sgn = away[1] if flat else away[0]; wall = (y0 if sgn > 0 else y1) if flat else (x0 if sgn > 0 else x1); L, R = p0 - 44 - o, e - p0 - 44; a0, a1 = (o, o + min(L, 120)) if L > R else (e - min(R, 120), e)
    if max(L, R) > 84: bath((lambda a, b: (a, wall + sgn * b)) if flat else (lambda a, b: (wall + sgn * b, a)), a0, a1, 1 if L > R else -1)
    W, B = e - o, (y1 - y0) if flat else (x1 - x0); pt = (lambda a, b: (o + a, wall + sgn * b)) if flat else (lambda a, b: (wall + sgn * b, o + a)); q = lambda a, c, b, d: P([pt(a, b), pt(c, b), pt(c, d), pt(a, d)]); yaw = TEXT[-1][4] + 180; kind = KIND[no[0]]
    low = L > R; side = lambda a, c: (a, c) if not low else (W - c, W - a)        # side(0, 20) = along the wall without the bathroom
    def person(a, b, t=0): SPAWN_T.append((*pt(a, b), Z + 4, yaw + 180 + t))
    if kind == "single": bed(q(4, 52, B - 110, B - 10)); person(W - 50, B - 60); SOLID.append((q(W - 26, W - 2, B - 170, B - 110), Z, Z + 30, "wood"))
    elif kind in ("twin", "triple"):
        for a in (.1, .9): bed(q(W * a - 24, W * a + 24, B - 116, B - 16)); person(W * (a * .6 + .2), B - 66)
        SOLID.append((q(W / 2 - 16, W / 2 + 16, B - 34, B - 4), Z, Z + 26, "wood"))
        if kind == "triple": bed(q(*side(2, 50), B - 236, B - 136)); person(side(78, 78)[0], B - 186)
    else:
        bed(q(W / 2 - 50, W / 2 + 50, B - 112, B - 8)) if kind != "corner" else bed(q(*side(4, 108), B - 108, B - 4)); m = W / 2 if kind != "corner" else side(56, 56)[0]; person(max(20, m - 78) if kind != "corner" else m + (80 if not low else -80), B - 56); person(min(W - 20, m + 78) if kind != "corner" else m, B - (56 if kind != "corner" else 136)); SOLID.append((q(*side(2, 26), B - 230, B - 150), Z, Z + 32, "wood"))
for x0, x1, dx in ((-1400, -1096, 200), (-1080, -770, 70), (-754, -440, 230)): room(x0, -1330, x1, -1030, (x0 + dx - 36, -1033, x0 + dx + 36, -1011), ((x0 + x1) / 2 - 50, -1349, (x0 + x1) / 2 + 50, -1327))
for x0, x1, dx in ((-1268, -950, 60), (-934, -640, 240), (-624, -440, 90)): room(x0, -838, x1, -560, (x0 + dx - 36, -857, x0 + dx + 36, -835), ((x0 + x1) / 2 - 50, -563, (x0 + x1) / 2 + 50, -541))
for y0, y1, dy in ((-560, -250, 240), (-234, 60, 60), (76, 400, 170), (416, 744, 70)): room(-1760, y0, -1460, y1, (-1463, y0 + dy - 36, -1441, y0 + dy + 36), (-1779, (y0 + y1) / 2 - 60, -1757, (y0 + y1) / 2 + 60))
for n_, y0, y1 in ((208, -234, 60), (209, 76, 400)): space(f"BALCONY {n_}", box(-1950, y0, -1792, y1), Z, Z + 6, "library", sky=True); hole(-1795, y0 + 12 if n_ == 208 else y1 - 62, -1757, y0 + 62 if n_ == 208 else y1 - 12, Z, Z + 112)
def annex(s0, s1, side, beds):
    no[0] += 1; m = (s0 + s1) / 2; bath(lambda a, b: at(AN, a, 508 + b if side > 0 else 316 - b), max(s0, m - 166), m - 46, 1, 92); bay(str(no[0]), s0, s1, side, Z, "room", glass=130)
    for i in range(beds): s = s0 + (s1 - s0) * (i % 2 * 2 + 1) / 4; d = (70 if i < 2 else 190) if side < 0 else (754 if i < 2 else 634); SPAWN_T.append((*at(AN, s, d), Z + 4, AN[2] + (-90 if side < 0 else 90))); q = s0 + 26 if i % 2 == 0 else s1 - 26; bed(quad(AN, q - 24, q + 24, d - 50, d + 50))
annex(320, 620, 1, 2); annex(420, 740, -1, 2); annex(636, 1130, 1, 4); annex(756, 1290, -1, 4); bay("HOUSEKEEPING", 1146, 1400, 1, Z, "staff")
CLOSED = []
exec(compile(open(os.path.join(D, "rooms.py"), encoding="utf8").read(), "rooms.py", "exec"))
for z in (224, 448, 672): FAKE += [(quad(AN, s, s + 80, 824, 826), z + 40, z + 150) for s in range(1380 if z == 224 else 2500 if z == 448 else 120, 2400, 190)] + [(quad(AN, s, s + 80, -2, 0), z + 40, z + 150) for s in range(2060 if z == 224 else 2500 if z == 448 else 120, 2420, 190)]        # dark windows on the facade
# ---------------------------------------------------------------- 5. pool yard, theatre, garden, sports hall, old lift shaft, terrace
south = lambda x: -564 - math.tan(math.radians(10)) * (x - 16) + 20
space("POOL YARD", P([(716, south(716)), (2500, south(2500)), (2500, 1860), (716, 1860), (716, 1116), (700, 1116), (700, -480), (716, -480)]), 0, 220, "pool", sky=True)
space("THEATRE FOYER", box(2532, -664, 3200, 60), 0, AIR, "cinema"); hole(2496, -260, 2536, -60, 0, 136); space("THEATRE", box(2532, -1700, 3772, -680), -48, 416, "cinema"); hole(2840, -684, 3060, -660, 0, 136); down_y(-680, 2840, 3060, -1, -48); down(2532, -1470, -1350, 1, -48); hole(2510, -1470, 2536, -1350, 0, 128)
SOLID += [(box(2532, -1700, 2700, -900), 208, 224, "staff"), (box(2700, -1700, 2708, -900), 208, 264, "rail"), (box(2532, -900, 2708, -892), 208, 264, "rail")]; hole(2510, -1460, 2536, -1360, 224, 336)
space("GARDEN", box(-1384, 2516, 1700, 3100), 0, 200, "garden", sky=True); space("SPORTS HALL", box(-300, 3116, 2420, 5466), 0, 700, "sports"); hole(300, 3096, 640, 3120, 0, 190); pane(box(60, 3500, 2060, 5080), 700, 716)
space("OLD LIFT SHAFT", box(-2400, 2448, -1400, 3448), 0, 416, "shaft"); hole(-1404, 2660, -1380, 2860, 0, 136); SOLID.append((Point(-1940, 2950).buffer(396, 8).difference(Point(-1940, 2950).buffer(380, 8)), 0, 12, "rail"))
space("ROOF TERRACE", U([box(148, -544, 684, 1084), box(148, 1060, 300, 1230)]), Z, Z + 46, "library", sky=True)
TREE += [(-900, 2800), (-420, 2980), (60, 2680 + 90), (760, 2960), (1240, 2700), (1560, 2990), (860, -560), (1900, -700), (2380, 1700)]; SOLID += [(box(x, y, x + 110, y + 44), 0, 16, "bed") for x, y in ((780, -380), (780, -300), (780, 180), (2360, 300), (2360, 380), (2360, 900))]
C0, C1 = -448, -148; space("CELLAR", box(-700, -300, 500, 700), C0, C1, "cellar"); space("CELLAR way", box(148, 690, 300, 1230), C0, C0 + 160, "cellar"); space("VAULT way", box(-1676, 0, -690, 160), C0, C0 + 160, "cellar"); space("VAULT", box(-2900, -560, -1660, 680), C0, C1, "vault"); space("FLOOR 13 way", box(-500, 690, -340, 916), C0, C0 + 160, "cellar"); space("FLOOR 13", box(-1560, 900, 120, 2580), C0, C1, "floor13"); space("GARAGE way", box(490, 100, 716, 340), C0, C0 + 200, "cellar"); space("GARAGE", box(700, -300, 2400, 800), C0, C0 + 240, "garage")
SOLID += [(Point(x, y).buffer(12, 2), -24 if COURT.contains(Point(x, y)) else 0, 130, "wood") for x, y in TREE] + [(Point(x, y).buffer(74, 3), 130, 214, "tree") for x, y in TREE]
LAMP += [(x, y, z, 1100, 620) for x, y, z in ((-1100, -1250, 150), (-620, -1250, 150), (-1320, -830, 150))] + [(x, y, z, 1500, 800) for x, y, z in ((-330, -660, 170), (-330, -1230, 180), (-95, -1230, 390), (-95, -660, 390), (-330, -1000, 420), (-110, -900, 610), (-330, -660, 600))]
def lamps(p, gap=300):
    """places for the lamps of a low room or corridor: every spot of the floor has one near, they hang away from the walls"""
    x0, y0, x1, y1 = p.bounds; C = [(x, y) for x in np.arange(x0 + 30, x1, 40) for y in np.arange(y0 + 30, y1, 40) if p.contains(Point(x, y))]
    if not C: return [p.representative_point().coords[0]]
    C = np.array(C); far = np.minimum(shapely.distance(shapely.points(C), p.boundary), 150); dist = np.hypot(*(C[:, None] - C[None]).transpose(2, 0, 1)); need = np.ones(len(C), bool); out = []
    while need.any(): i = int(np.argmax(((dist < gap) & need).sum(1) * (.3 + far / 150))); out.append(tuple(C[i])); need &= dist[i] >= gap
    return out
FIELD = [(box(-1018, 1352, -118, 2252), 224, "ballroom"), (Point(-2160, 1912).buffer(440, 8), 0, "roulette"), (box(860, 60, 2320, 1760), 0, "pool"), (box(3232, -1560, 3732, -820), -48, "cinema"), (box(-2680, -340, -1880, 460), C0, "vault"), (box(-1424, 1036, -16, 2444), C0, "floor13"), (box(-180, 3600, 2300, 5124), 0, "sports")]
# carpets: from the star to the doors, they go the way people walk
ROAD = [("casino", [STAR, (-1030, 220), (-1444, 220)]), ("roulette", [(-1364, 220), (-1364, 1450), (-1444, 1450)]), ("ballroom", [(-850, -560), (-850, -660), (-500, -660), (-430, -660)]), ("pool", [STAR, (-60, -40), (690, -40)]), ("garden", [STAR, (-360, 420), (-360, 732), (-20, 732), (-20, 2500)]), ("cinema", [(-430, -690), (100, -690), at(AN, 260, 412), at(AN, 2440, 412), (2510, -1410)])]
STRIPE = []
for c, L in ROAD:
    p = LineString(L).buffer(11, cap_style=2, join_style=2); STRIPE += [(p.intersection(COURT), c, -24), (p.difference(COURT.buffer(17)), c, 0)]
for n, x, y, z, f, s_ in (("PALM COURT", -850, -567, 184, 270, 80), ("RECEPTION", -1397, -840, 120, 0, 70), ("CASINO", -1441, 220, 166, 0, 80), ("BILLIARD ROOM", -1441, 1450, 156, 0, 50), ("BALLROOM", -800, 1077, 410, 270, 80), ("GARDEN", -20, 815, 150, 270, 50), ("POOL", 677, -220, 180, 180, 70), ("THEATRE", *at(AN, 2250, 412), 180, 170, 60), ("THEATRE", 2497, -160, 170, 180, 90), ("SPORTS HALL", 470, 3097, 196, 270, 60), ("OLD LIFT SHAFT", -1381, 2760, 160, 0, 70), ("STAIRS", -443, -656, 176, 180, 60), ("LOGGIA BAR", 129, -40, 180, 180, 70), ("SHOPS, THEATRE", -3, -663, 160, 180, 50)): TEXT.append((n, x, y, z, f, s_))
def curve_(L, n=3):
    for _ in range(n): L = [L[0]] + [(a[0] * k + c[0] * (1 - k), a[1] * k + c[1] * (1 - k)) for a, c in zip(L, L[1:]) for k in (.75, .25)] + [L[-1]]
    return LineString(L)
exec(compile(open(os.path.join(D, "under.py"), encoding="utf8").read(), "under.py", "exec"))
exec(compile(open(os.path.join(D, "hidden.py"), encoding="utf8").read(), "hidden.py", "exec"))
# ---------------------------------------------------------------- 6. outside
def parts(p): return [q for q in getattr(p, "geoms", [p]) if q.geom_type == "Polygon" and q.area > 30]
exec(compile(open(os.path.join(D, "grounds.py"), encoding="utf8").read(), "grounds.py", "exec"))
# ---------------------------------------------------------------- carving
def pane_(p, a, b):
    """the glass itself, 4 thick: flat in a roof, upright in a wall"""
    if b - a < 40: return p, a + (b - a) / 2 - 2, a + (b - a) / 2 + 2, "glass"
    c = list(p.minimum_rotated_rectangle.exterior.coords)[:4]; c = c if math.dist(c[0], c[1]) > math.dist(c[1], c[2]) else c[1:] + c[:1]; m = lambda u, v: ((u[0] + v[0]) / 2, (u[1] + v[1]) / 2); return LineString([m(c[0], c[3]), m(c[1], c[2])]).buffer(2, cap_style=2), a, b, "glass"
def solids():
    """everything solid as (polygon, low, high, material)"""
    outer = [(q["p"].buffer(T, **MITRE), q["z"] - T, q["top"] + (0 if q["sky"] else T)) for q in SPACE] + MASS; inner = [(q["p"], q["z"], q["top"]) for q in SPACE] + [(q["p"].difference(U([w["p"].buffer(T + 1, **MITRE) for w in SPACE if not w["sky"] and q["z"] + 100 < w["z"] < q["top"] + 60])), q["top"], q["top"] + 40) for q in SPACE if q["sky"]] + OPEN; zs = sorted({z for _, a, b in outer + inner for z in (a, b)}); out = []; last = None
    for a, b in zip(zs, zs[1:]):
        s = [p for p, z0, z1 in outer if z0 <= a and z1 >= b]; h = [p for p, z0, z1 in inner if z0 <= a and z1 >= b]
        if not s: last = None; continue
        q = U(s).difference(U(h)) if h else U(s); q = shapely.set_precision(q, .5); w = shapely.set_precision(q.buffer(-1.2, **MITRE).buffer(1.2, **MITRE), .5); q = w if abs(w.area - q.area) < 900 and w.symmetric_difference(q).area < 900 else q        # the opening sometimes fills a hole: then not
        if last and last[2] == a and last[0].symmetric_difference(q).area < 30: last[2] = b
        else: last = [q, a, b, "wall"]; out.append(last)
    return [tuple(q) for q in out] + SOLID + [pane_(*q) for q in GLASS] + [(p, a, b, "clip") for p, a, b in CLIPS]
# ---------------------------------------------------------------- the walking test: the body of a player (32 wide, 72 high) from the star, steps up to 18, no jumping, no falling
Q = 16
X0, Y0, X1, Y1 = -4400, -3500, 7100, 6000
def closed(): return [(q["p"], q["z0"], q["z1"], "lid") for q in LID]
def over():
    """invisible walls: nobody climbs over the walls of the yards. Not along a house (its own wall is high enough): who jumps from a roof has to get down everywhere. And none between the roof terrace and the glass roof of the court"""
    def house(q): return U([w["p"].buffer(T + 7, **MITRE) for w in SPACE if not w["sky"] and w["top"] >= q["z"] + 180] + [p.buffer(7, **MITRE) for p, lo, hi in MASS if hi >= q["z"] + 200 and lo > -60] + ([box(90, -560, 156, 1100)] if q["n"] == "ROOF TERRACE" else []))
    return [(LineString([a, c]).buffer(5, cap_style=3).difference(q["p"].buffer(-1)).difference(h), q["top"], q["top"] + 420, "clip") for q in SPACE if q["sky"] for h in [house(q)] for r in [list(q["p"].exterior.coords)] for a, c in zip(r, r[1:])]
def gates(): return [(q["p"], q["z0"], q["z1"], "gate") for q in GATE]
def floor(q):
    """the floor of a space without the holes in it: a color over a hole looks like a lid (pond, hidden stairs, pit)"""
    z = q["z"]; h = [p for p, a, b in OPEN if a < z - 1 and b >= z] + [w["p"] for w in SPACE if w["z"] < z - 1 and w["top"] > z and w is not q]; return q["p"].difference(U(h).buffer(.5, **MITRE)) if h else q["p"]
def standing(stuff, high=72):
    """{cell: [(floor, ceiling)]} for a body 30 wide and so high"""
    W, L = (X1 - X0) // Q, (Y1 - Y0) // Q; col = {}
    for p, a, b, _ in stuff:
        for q in parts(p.buffer(15, **MITRE)):
            x0, y0, x1, y1 = q.bounds; i0, i1, j0, j1 = max(0, int((x0 - X0) // Q)), min(W, int((x1 - X0) // Q) + 1), max(0, int((y0 - Y0) // Q)), min(L, int((y1 - Y0) // Q) + 1); gx, gy = np.meshgrid(X0 + (np.arange(i0, i1) + .5) * Q, Y0 + (np.arange(j0, j1) + .5) * Q, indexing="ij")
            for i, j in zip(*np.nonzero(shapely.contains_xy(q, gx, gy))): col.setdefault((int(i) + i0, int(j) + j0), []).append((a, b))
    stand = {}
    for c, l in col.items():
        l.sort(); m = []
        for a, b in l:
            if m and a <= m[-1][1] + .01: m[-1][1] = max(m[-1][1], b)
            else: m.append([a, b])
        stand[c] = [(q[1], (m[i + 1][0] if i + 1 < len(m) else 1e9)) for i, q in enumerate(m) if (m[i + 1][0] if i + 1 < len(m) else 1e9) - q[1] >= high]
    return stand
def walk(stuff, start=STAR, z=-24, block=()):
    stand = standing(stuff + list(block)); s = (int((start[0] - X0) // Q), int((start[1] - Y0) // Q)); s = (*s, next(f for f, _ in stand[s] if abs(f - z) < 4)); far = {s: 0.}; q = [(0., s)]; roof = {(c, f): t for c, l in stand.items() for f, t in l}
    while q:
        d, (i, j, f) = heapq.heappop(q)
        if d > far[i, j, f]: continue
        for a, b in itertools.product((-1, 0, 1), repeat=2):
            if not (a or b): continue
            for g, t in stand.get((i + a, j + b), ()):
                if abs(g - f) <= 18 and min(t, roof[(i, j), f]) - max(f, g) >= 72 and d + Q * math.hypot(a, b) < far.get((i + a, j + b, g), 1e9): far[i + a, j + b, g] = d + Q * math.hypot(a, b); heapq.heappush(q, (far[i + a, j + b, g], (i + a, j + b, g)))
    return {(X0 + (i + .5) * Q, Y0 + (j + .5) * Q, f): d / 250 for (i, j, f), d in far.items()}
def reach(far):
    K = np.array(list(far)); t = np.array(list(far.values())); out = {}
    for q in SPACE:
        k = (abs(K[:, 2] - q["z"]) < 20) & shapely.contains_xy(q["p"], K[:, 0], K[:, 1]); out[q["n"]] = (t[k].min() if k.any() else None, k.sum() * Q * Q / q["p"].area)
    return out
COLORS = dict(wall="#8f8f8c", lobby="#b79a62", floor="#a8a49a", staff="#4f86c4", casino="#a33b4b", roulette="#c8683a", pool="#3aa0b8", cinema="#c49a35", library="#6c7f4a", ballroom="#8159b8", arcade="#b9a88a", shaft="#6d7886", garden="#5f9e5a", sports="#4d9a62", room="#d9c08a", suite="#a8526a", cellar="#77716a", vault="#4b93a3", floor13="#8f3b7f", garage="#62666e", clinic="#a9cfc9", vent="#8d9499", lawn="#58804a", plot="#b08a4e")
def draw(far):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    f, ax = plt.subplots(2, 2, figsize=(25, 20.5), facecolor="#14171f"); K = np.array(list(far))
    for a, (z, name) in zip(ax.flat, ((0, "GROUND FLOOR"), (224, "FIRST FLOOR: ballroom, staff"), (448, "SECOND FLOOR: guest rooms"), (C0, "CELLAR"))):
        a.set_facecolor("#14171f"); a.set_aspect("equal"); a.axis("off"); a.set_title(name, color="#e8c87a", fontsize=19, weight="bold"); a.set_xlim(*((-4400, 7100) if z == 0 else (-3200, 4750))); a.set_ylim(*((-3500, 6000) if z == 0 else (-1900, 3600)))
        L = [q for q in sorted(SPACE, key=lambda q: q["n"] != "GROUNDS") if -60 < q["z"] - z <= 0 or (q["n"].endswith(("STAIRS", "STAIR HALL")) and q["z"] <= z < q["top"])]
        if z == 224: L = [dict(n="", p=U([box(-1400, -1330, -440, -1170), box(-1400, -1330, -1240, -560)]), c="lobby")] + L
        for q in L:
            for g in parts(q["p"]): a.fill(*g.exterior.xy, color=COLORS[q["c"]], ec="#f2ead8", lw=1)
            if q["n"] == "GROUNDS":
                for w, _, c in RUNNER[-2:]:
                    for g in parts(w): a.fill(*g.exterior.xy, color="#cdbf9f"); [a.fill(*i.xy, color=COLORS["lawn"]) for i in g.interiors]
                for n, w, _ in PLOTS: a.fill(*w.exterior.xy, color=COLORS["plot"], ec="white", lw=2); a.text(w.centroid.x, w.centroid.y, n.replace("PLOT ", "PLOT\n"), color="white", ha="center", va="center", fontsize=9, weight="bold")
                a.scatter([p.x for p in woods], [p.y for p in woods], s=60, color="#2f5a31"); a.fill(*HILL_TOP.exterior.xy, color="#86a76a"); continue
            if "way" not in q["n"] and q["n"] != "SPORTS HALL": c = q["p"].representative_point(); w = q["p"].bounds[2] - q["p"].bounds[0]; a.text(c.x, c.y, q["n"].replace(" ", "\n") if w < 900 else q["n"], color="white", ha="center", va="center", fontsize=7 if w < 560 else 9 if w < 900 else 14, weight="bold")
        for p, lo, hi, m in SOLID:
            if m == "step" and z - 40 <= lo < z + 200 and lo >= z - 50:
                for g in parts(p): a.fill(*g.exterior.xy, color="#e9dcc0", ec="#70644c", lw=.4)
        if z == 0: a.plot(*STAR, marker="*", ms=20, color="#ffe28a")
        k = abs(K[:, 2] - z) < 52; a.plot(K[k, 0][::7], K[k, 1][::7], ".", ms=.5, color="#ffffff", alpha=.25)
    f.tight_layout(); f.savefig(D + "/floors.png", dpi=62, facecolor="#14171f")
def gaps(stuff):
    """every flight, from 30 before its first step to 30 behind the last one: the floor may never fall away or jump by more than one step"""
    bad = []; keep = [(shapely.prepare(p), p, hi) for p, lo, hi, m in stuff if m not in ("glass", "clip")]
    for a, c, za, zc in FLIGHTS:
        l = math.dist(a, c); near = [(p, hi) for _, p, hi in keep if p.distance(LineString([a, c])) < 40]; last = None
        for s in np.arange(-30, l + 30.1, 2): p = Point(a[0] + (c[0] - a[0]) * s / l, a[1] + (c[1] - a[1]) * s / l); z = za + (zc - za) * min(1, max(0, s / l)); h = max((t for q, t in near if t < z + 17 and q.covers(p)), default=-9e9); (bad.append((tuple(round(v) for v in (*p.coords[0], z)), round(h - z))) if abs(h - z) > 17 or last is not None and abs(h - last) > 9 else None); last = h
    return bad
def bottomless(stuff):
    """places where somebody can walk out of the world: every opening and every space needs something solid below it"""
    out = []; stuff = [q for q in stuff if q[3] not in ("glass", "clip")]; tree = shapely.STRtree([q[0] for q in stuff])
    for p, z, deep in [(floor(q), q["z"], 100) if q["z"] > 200 and "STAIR" not in q["n"] and not q["sky"] else (q["p"], q["z"], 500) for q in SPACE] + [(p, a, 500) for p, a, b in OPEN if a < -60]:        # upstairs the floor itself has to be there, not only some ground far below
        low = U([s.intersection(p.envelope.buffer(5)) for s, lo, hi, _ in (stuff[i] for i in tree.query(p, "intersects")) if lo < z + 1 and hi > z - deep]); g = p.difference(low.buffer(1)); g = g.buffer(-4).buffer(4)
        if g.area > 200: c = g.representative_point(); out.append((round(c.x), round(c.y), z, round(g.area)))
    return out
def unused(far):
    """flights nobody can walk: the way from one end to the other has to be about as long as the flight"""
    out = []; K = np.array(list(far)); t = np.array(list(far.values()))
    for a, c, za, zc in FLIGHTS:
        e = [t[k].min() if (k := (np.hypot(K[:, 0] - p[0], K[:, 1] - p[1]) < 26) & (abs(K[:, 2] - z) < 20)).any() else None for p, z in ((a, za), (c, zc))]
        if None in e or abs(e[0] - e[1]) > math.hypot(math.dist(a, c), zc - za) / 250 * 1.3 + .5: out.append((tuple(round(v) for v in a), za, e))
    return out
if __name__ == "__main__":
    import time; t0 = time.time(); stuff = solids(); far = walk(stuff, block=closed()); free = walk(stuff); R = {**reach(free), **{n: v for n, v in reach(far).items() if n not in HIDDEN}}; holes = gaps(stuff); deep_ = bottomless(stuff); print('places without a floor:', deep_[:8]); print(len(FLIGHTS), 'flights of stairs, gaps:', holes[:6]); idle = unused(free); print('flights nobody can walk:', idle); thin = [(round(p.centroid.x), round(p.centroid.y), lo, m) for p, lo, hi, m in stuff if p.area > 0 and not parts(p)]; print('too thin, not in the map:', len(thin), thin[:5]); bad = (['TOO THIN'] if any(t[3] != 'wall' for t in thin) else []) + (['NO FLOOR'] if deep_ else []) + (['STAIRS WITH A GAP'] if holes else []) + (['STAIRS NOBODY CAN WALK'] if idle else []) + [n for n, (t, a) in R.items() if n not in SHUT_OFF and (t is None or a < (.25 if "STAIRS" in n else .35))]
    for n, (t, a) in sorted(R.items(), key=lambda q: q[1][0] or 99): print(f"{n:22s} {'NOT REACHED' if t is None else f'{t:5.1f} s'}  {a * 100:4.0f} % of the floor")
    K = np.array([k for k in far if k[2] == 448]); print("second floor", len(K), "| spawns", len(SPAWN_T), "| solids", len(stuff), "| problems:", bad, "| %.0f s" % (time.time() - t0)); draw(far); sys.exit(bool(bad) or not len(K))
