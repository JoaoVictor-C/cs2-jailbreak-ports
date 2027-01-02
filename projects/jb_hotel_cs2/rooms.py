"""The big rooms of the annex, second floor. Loaded by building.py. Every kind of guest gets another kind of room."""
def bed2(s0, s1, d0, d1, *spots, h=20): SOLID.append((quad(AN, s0, s1, d0, d1), Z, Z + h, "bed")); SPAWN_T.extend((*at(AN, s, d), Z + 4, AN[2] + y) for s, d, y in spots)
def put(s0, s1, d0, d1, h, m="wood", z=0): SOLID.append((quad(AN, s0, s1, d0, d1), Z + z, Z + h, m))
def wall_s(s, d0, d1, gap=None):
    """a wall across the annex with an opening gap = (from, to)"""
    for a, c in ([(d0, d1)] if not gap else [(d0, gap[0]), (gap[1], d1)]): put(s - 4, s + 4, a, c, AIR, "wall")
    if gap: put(s - 4, s + 4, *gap, AIR, "wall", 112)
def windows(side, *spans): [pane(quad(AN, a, c, *((-3, 19) if side < 0 else (805, 827))), Z + 30, Z + 156) for a, c in spans]
def suite(s0, s1, side, kind, w=84): no[0] += 1; bay(f"{no[0]} {kind}", s0, s1, side, Z, "suite" if "SUITE" in kind else "room", w)
# 215, to the pool: living room in the middle, bedroom left, bathroom with a tub right
suite(1306, 1860, -1, "SUITE"); windows(-1, (1330, 1440), (1520, 1700)); wall_s(1470, 16, 316, (180, 250)); wall_s(1740, 16, 316, (200, 260)); bed2(1322, 1420, 90, 190, (1446, 100, 180), (1446, 170, 180)); put(1640, 1730, 26, 60, 18, "bed"); put(1560, 1620, 90, 130, 16); put(1480, 1500, 40, 140, 44); put(1770, 1850, 24, 66, 22, "column"); put(1830, 1856, 240, 310, 34, "column"); LAMP.append((*at(AN, 1395, 210), Z + 150, 1000, 480)); LAMP.append((*at(AN, 1800, 150), Z + 150, 700, 420))
# 216, honeymoon: one big room, round bed on a step, tub in the open
suite(1876, 2470, -1, "HONEYMOON SUITE"); windows(-1, (1910, 2090), (2260, 2440)); SOLID += [(Point(at(AN, 1975, 130)).buffer(104, 6), Z, Z + 8, "wood"), (Point(at(AN, 1975, 130)).buffer(66, 6), Z + 8, Z + 28, "bed"), (Point(at(AN, 2390, 90)).buffer(50, 5), Z, Z + 24, "column")]; SPAWN_T += [(*at(AN, 2100, 90), Z + 4, 190), (*at(AN, 2100, 170), Z + 4, 170)]; put(2450, 2468, 160, 300, 100); put(2230, 2290, 30, 66, 18, "bed")
# 217, to the street: the presidential suite, salon, dining table, piano, bedroom, study
suite(1416, 2090, 1, "PRESIDENTIAL SUITE", 120); windows(1, (1440, 1560), (1640, 1860), (1930, 2070)); wall_s(1600, 508, 808, (600, 680)); wall_s(1900, 508, 808, (600, 680)); bed2(1432, 1540, 690, 796, (1572, 720, 180), (1480, 660, 90)); put(1440, 1560, 510, 536, 100); put(1680, 1800, 640, 690, 30); put(1620, 1660, 740, 800, 40); put(1820, 1890, 760, 796, 18, "bed"); put(1950, 2050, 700, 740, 32); put(2064, 2084, 520, 680, 110); LAMP.append((*at(AN, 1510, 620), Z + 150, 900, 480))
for s in (1695, 1740, 1785): put(s - 11, s + 11, 608, 630, 18, "bed"); put(s - 11, s + 11, 700, 722, 18, "bed")
# 218, the cheap one: four bunk beds
suite(2106, 2470, 1, "BUNK ROOM", 72); windows(1, (2250, 2330))
for s0, s1 in ((2112, 2160), (2416, 2464)):
    for d in (700, 584): put(s0, s1, d, d + 100, 16, "bed"); put(s0, s1, d, d + 100, 74, "bed", 64); [put(a, a + 6, c, c + 6, 84) for a in (s0, s1 - 6) for c in (d, d + 94)]; SPAWN_T.append((*at(AN, 2186 if s0 < 2200 else 2390, d + 50), Z + 4, AN[2] + 90))
