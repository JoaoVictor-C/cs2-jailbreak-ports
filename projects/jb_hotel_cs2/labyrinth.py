"""THE LABYRINTH (João, 2027-01-01: "make more tunnels and make them like a labyrinth"): crooked passages under the pool yard and the garden. Loaded by hidden.py.
Three ways in: garage, Floor 13, under the garden shed. Who follows the lamps gets from one to the other, everything else is dim. No dead ends (João: "reduce a lot of the dead ends, add only bifurcations"): where a way would end, it goes on to the neighbour that is the farthest away on foot.
North of it: LOST AND FOUND, where four things are hidden between the luggage. Pressed in the order that hangs in the speakeasy (another one every round) they open the HIDDEN ROOM. Another SEED = another labyrinth."""
import random as rnd
SEED, CELLS, XN, YN = rnd.Random(11), 178, 16, 9; LX, LY = 760, 900
node = {(i, j): (LX + CELLS * i + SEED.uniform(-24, 24), LY + CELLS * j + SEED.uniform(-24, 24)) for i in range(XN) for j in range(YN)}
near_ = lambda c: [(c[0] + a, c[1] + e) for a, e in ((1, 0), (-1, 0), (0, 1), (0, -1)) if (c[0] + a, c[1] + e) in node]
DOOR = {"garage": (5, 0), "floor 13": (0, 5), "shed": (15, 1), "garden": (0, 8)}        # where the ways in meet the labyrinth
for c in SEED.sample(sorted(set(node) - set(DOOR.values())), 22):        # solid rock, so that it is no chessboard. Everything has to stay connected
    p = node.pop(c); seen = {DOOR["garage"]}; q = list(seen)
    while q:
        for n in near_(q.pop()):
            if n not in seen: seen.add(n); q.append(n)
    if len(seen) < len(node): node[c] = p
link, live = set(), [DOOR["garage"]]; seen = set(live); key_ = lambda a, c: (min(a, c), max(a, c))
while live:        # a tree: long crooked ways, sometimes a new branch somewhere older
    c = live[-1] if SEED.random() < .72 else SEED.choice(live); f_ = [n for n in near_(c) if n not in seen]
    if f_: n = SEED.choice(f_); link.add(key_(c, n)); seen.add(n); live.append(n)
    else: live.remove(c)
rest = sorted({key_(c, n) for c in node for n in near_(c)} - link); SEED.shuffle(rest); loops, crawl = rest[:9], rest[9:17]; link |= set(loops)        # a few loops, so that nobody can be trapped, and eight low holes to crawl through
def route(a, c, L):
    back = {a: None}; q = [a]
    for n in q:
        for m in near_(n):
            if m not in back and key_(n, m) in L: back[m] = n; q.append(m)
    w = [c]
    while back[w[-1]]: w.append(back[w[-1]])
    return w
for c in sorted(node):        # no dead ends: every place has two ways on, as long as there is a neighbour without a rock between
    if sum(c in l for l in link) == 1 and c not in DOOR.values():
        f_ = [n for n in near_(c) if key_(c, n) not in link]
        if f_: link.add(key_(c, max(f_, key=lambda n: (len(route(c, n, link)), n))))
crawl = [l for l in crawl if l not in link]
def bent(a, c, k=18): m = [(a[i] + c[i]) / 2 for i in (0, 1)]; l = math.dist(a, c); o = SEED.uniform(-k, k); return [a, (m[0] - (c[1] - a[1]) / l * o, m[1] + (c[0] - a[0]) / l * o), c]
tube = lambda L, w: LineString(L).buffer(w / 2, cap_style=1, join_style=1, quad_segs=2)
N = lambda k: node[DOOR[k]]
WAYS_IN = [curve_([(1650, 786), (1650, 840), N("garage")]), LineString([(112, 1870), (430, 1880), (600, 1800), N("floor 13")]), LineString([(4060, 890), (4050, 1050), (3800, 1090), (3640, 1010), N("shed")])]
ROOMS_ = {SEED.choice(sorted(c for c in node if x0 <= c[0] <= x1 and 2 <= c[1] <= 7)): n for (x0, x1), n in zip(((1, 3), (5, 7), (9, 11), (13, 14)), ("rats", "old bottles", "candles", "the bed"))}        # one in every quarter
HN = min((c for c in node if c[1] == 8 and 2000 < node[c][0] < 2600), key=lambda c: abs(c[0] - 10)); HX, HY = node[HN]        # lost and found lies north of this place
MAZE = U([box(HX - 42, HY, HX + 42, HY + 66)] + [tube(bent(node[a], node[c]), SEED.uniform(74, 98)) for a, c in sorted(link)] + [q.buffer(44, cap_style=2, join_style=1, quad_segs=2) for q in WAYS_IN] + [Point(node[c]).buffer(98, 2) for c in ROOMS_]).simplify(1.5)
space("LABYRINTH", MAZE, U0, U0 + 140, "cellar", lamp=False); FULL = P(MAZE.exterior).buffer(16, **MITRE); MASS.append((FULL, U0 - 16, U0 + 156))
for a, c in crawl: w = tube(bent(node[a], node[c]), 60); OPEN.append((w.difference(MAZE.buffer(-4)), U0, U0 + 60)); MASS.append((w.buffer(16), U0 - 16, U0 + 156))        # with its own rock: a hole at the outer edge had no floor
TRUE = set().union(*[set(route(DOOR["garage"], DOOR[k], link)) for k in DOOR]); deg = {c: sum(c in l for l in link) for c in node}; ENDS = [c for c in node if deg[c] == 1 and c not in DOOR.values()]
for c in node:
    if c in TRUE: LAMP.append((*node[c], U0 + 112, 420, 340))
    elif (c[0] + c[1]) % 2 == 0: LAMP.append((*node[c], U0 + 112, 90, 300))
for q in WAYS_IN:
    for s in np.arange(60, q.length, 260): k = q.interpolate(s); LAMP.append((k.x, k.y, U0 + 112, 420, 340))
for c, n in ROOMS_.items():
    x, y = node[c]; SOLID += [(box(x + 30, y + 20, x + 62, y + 52), U0, U0 + 32, "wood"), (box(x - 60, y - 50, x - 24, y - 26), U0, U0 + 20, "wood")]; LAMP.append((x, y, U0 + 112, 420, 340))
# LOST AND FOUND (João: "an actual underground room, with hidden objects, if you click it it will open ANOTHER room with the scout and TP"): shelves full of forgotten luggage, four things hidden between it. Plain shapes, João makes the models
HIDDEN = {"HIDDEN ROOM"}; hx = lambda x0, y0, x1, y1: box(HX + x0, HY + y0, HX + x1, HY + y1); space("LOST AND FOUND", hx(-360, 108, 360, 628), U0, U0 + 184, "shaft"); hole(HX - 42, HY + 60, HX + 42, HY + 112, U0, U0 + 112); MASS.append((hx(-58, 40, 58, 112), U0 - 16, U0 + 128)); TEXT.append(("LOST AND FOUND", HX, HY + 67, U0 + 124, 270, 30))
# thing: (x, y, height of its foot, where you stand, the way its name looks)
THING = dict(SKULL=(-250, 238, 28, (-250, 170), 270), CLOCK=(334, 604, 0, (290, 560), 225), BOTTLE=(120, 368, 96, (120, 310), 270), CANDLE=(-180, 498, 62, (-180, 566), 90)); lug = rnd.Random(5)
for x0, x1, y in ((-330, -60, 220), (60, 330, 220), (-200, 200, 350), (-330, -60, 480), (60, 330, 480)):
    SOLID += [(hx(x0, y, x1, y + 36), U0 + t - 4, U0 + t, "wood") for t in (28, 62, 96)] + [(hx(x, y, x + 4, y + 36), U0, U0 + 92, "rail") for x in (x0, (x0 + x1) // 2, x1 - 4)]
    for t in (0, 28, 62, 96):
        x = x0 + 8
        while x < x1 - 40:
            w, h, d = lug.randint(24, 46), lug.randint(13, 22), lug.randint(0, 8)
            if not any(y < q[1] < y + 36 and q[2] == t and x - 16 < q[0] < x + w + 16 for q in THING.values()) and not any(x < m < x + w for m in ((x0 + x1) // 2, (x0 + x1) // 2 + 4)) and lug.random() < .8: SOLID.append((hx(x, y + 4 + d, x + w, y + 24 + d), U0 + t, U0 + t + h, lug.choice(("closed", "wood", "water", "tree", "column", "rail"))))
            x += w + lug.randint(3, 16)
SOLID += [(hx(-350, 560, -300, 618), U0, U0 + 46, "wood"), (hx(290, 590, 322, 622), U0, U0 + 40, "wood")]
for n, (x, y, t, stand, face) in THING.items():
    p_ = Point(HX + x, HY + y); z = U0 + t; PRESS.append(dict(n=n, kind="thing", at=[round(HX + x, 1), round(HY + y, 1), z + 12], stand=[round(HX + stand[0], 1), round(HY + stand[1], 1), U0 + 1])); SIGN.append(("thing_" + n, n, HX + x, HY + y, z + 38, face, 30))
    SOLID += dict(SKULL=[(p_.buffer(9, 3), z, z + 13, "column")], CLOCK=[(box(p_.x - 8, p_.y - 5, p_.x + 8, p_.y + 5), z, z + 26, "closed")], BOTTLE=[(p_.buffer(7, 3), z, z + 17, "tree"), (p_.buffer(3.2, cap_style=3), z + 17, z + 27, "tree")], CANDLE=[(p_.buffer(5, cap_style=3), z, z + 20, "column"), (p_.buffer(3.2, cap_style=3), z + 20, z + 26, "shine")])[n]
# the second room: its door is a piece of the wall, only the script opens it. Only a scout (João: everything else is too strong)
space("HIDDEN ROOM", hx(-260, 644, 260, 1000), U0, U0 + 170, "suite"); hole(HX - 42, HY + 624, HX + 42, HY + 648, U0, U0 + 112); lid("panel_hidden", "panel", hx(-42, 630, 42, 636), U0, U0 + 112, (HX, HY + 633, U0 + 60)); LID[-1].update(c="wall", locked=1)
SOLID += [(hx(-50, 800, 50, 840), U0, U0 + 36, "wood")]; CACHE = [(round(HX, 1), round(HY + 820, 1), U0 + 36, "ssg08")]
"""places far away from every way in, also far from each other"""
DEEP = []
for c in sorted((c for c in node if c not in ROOMS_), key=lambda c: -min(len(route(DOOR[k], c, link)) for k in DOOR)):
    if all(abs(c[0] - q[0]) + abs(c[1] - q[1]) > 2 for q in DEEP): DEEP.append(c)
MEET = node[DEEP[2]]
