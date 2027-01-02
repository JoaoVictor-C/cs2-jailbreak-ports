"""HOTEL MIRAGEM, version 3: the whole map as numbers (CS2 units). Plans (plans.py) and the gray map (gray.py, build_jb_miragem.py) read this file. The Blender pictures still show version 2 (layout_v2.py).
x = east, y = north, the lake is in the south. Ground floor z = 0. 1000 units = 4 s of running.
RULE: every hall for a game has walls along x and y (our game scripts only know straight boxes) and room for the REAL size of its game, see GAMES."""
import math
TURN = -28        # the winter garden bends towards the lake, the halls behind it stand straight again
def E(u, v): a = math.radians(TURN); return (u * math.cos(a) - v * math.sin(a), u * math.sin(a) + v * math.cos(a))
R = lambda x0, y0, x1, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
W = lambda u0, v0, u1, v1: [E(u0, v0), E(u1, v0), E(u1, v1), E(u0, v1)]
C = lambda x, y, r, n=32, ry=None: [(x + r * math.cos(2 * math.pi * i / n), y + (ry or r) * math.sin(2 * math.pi * i / n)) for i in range(n)]
on = lambda u, x: E(u, 0)        # only to read
def line(v, x): return (x, E(0, v)[1] + (x - E(0, v)[0]) * math.tan(math.radians(TURN)))        # where the line v = const of the bent wing meets x
# key: (level, polygon, floor z, height, kind, name, game or use). kind free = a hall that waits for a new big game
PLACES = dict(
    baths=("hotel", R(-2900, -560, -900, 560), 0, 560, "jail", "Old Baths", "12 cells, the empty pool is the yard"),
    post=("hotel", R(-884, 90, -576, 860), 176, 200, "guard", "Police post", "office and armory, opens onto the balcony of the baths"),
    link=("hotel", R(-884, -260, -556, 74), 0, 170, "way", "", ""),
    hall=("hotel", C(0, 0, 552), 0, 1060, "way", "Palm Hall", "every way starts here"),
    court=("outside", R(-140, 1040, 1100, 2100), 0, 0, "way", "Arrival court", "the bridge is gone"),
    gallery=("hotel", [E(540, -252), line(-252, 1314), line(192, 1314), E(540, 192)], 0, 272, "way", "Winter garden", "board games, stairs to the guest floor"),
    kitchen=("hotel", [E(600, 208), line(208, 1314), line(692, 1314), E(600, 692)], 0, 272, "rebel", "Kitchen", "laundry chute from the guest floor"),
    rooms=("guest", [E(560, -252), line(-252, 1314), line(692, 1314), E(600, 692)], 288, 220, "rebel", "Guest floor", "5 rooms"),
    salon=("hotel", R(1330, -1700, 3330, 300), 0, 700, "game", "Grand Salon", "Colors on the dance floor"),
    stage=("hotel", R(3346, -1200, 3746, -200), 48, 512, "game", "Stage", "Gartic"),
    cinema=("hotel", R(1500, 332, 3500, 2132), 0, 700, "free", "Cinema", "free for a big game"),
    terrace=("outside", [(-1000, -560), (-1000, -900), (-880, -1060), (560, -1060), (800, -1250), (1330, -1250), line(-252, 1330), line(-252, 420), (-400, -480)], -64, 0, "way", "Terrace", "giant chess"),
    lawn=("outside", R(-3700, -3100, -600, -1260), -224, 0, "game", "Sports lawn", "football, volleyball, hockey"),
    shore=("outside", R(-500, -2000, 780, -1340), -224, 0, "way", "Lake walk", "jump rope"),
    wipe=("outside", R(800, -4600, 2700, -2660), -288, 0, "game", "Wipeout", "over the lake"),
    rock=("outside", C(-200, -5300, 1000), 4500, 0, "game", "Sugarloaf", "Sky climb in the split of the rock, last request"),
    snakes=("outside", C(-4350, 150, 1192), 0, 600, "game", "Snake house", "Slither"),
    casino=("under", [(x, y if y > 0 else y * 1030 / 1400) for x, y in C(0, 0, 980, 48, 1400)], -560, 430, "game", "Midnight Club", "casino, the wheel you stand on"),
    vault=("under", R(1140, -484, 2540, 916), -560, 300, "game", "Vault", "Lasers"),
    cellar=("under", R(-2560, -2060, -960, -576), -560, 260, "game", "Wine cellar", "Maze, walls of barrels"),
    boiler=("under", R(-2760, -460, -1016, 340), -480, 330, "game", "Boiler room", "Dodge course in the steam"),
    cave=("under", R(1700, -1650, 2800, -600), -340, 300, "rebel", "Boat cave", "under the salon, the way out"),
    ice=("under", R(-900, -3000, 900, -1500), -760, 300, "free", "Ice cellar", "free for a new game"),
    # ---- the north grounds
    station=("north", R(-4000, 2700, -400, 4300), 0, 500, "game", "Railway station", "Hide and run on the platforms"),
    club=("north", R(0, 2700, 3900, 4400), 0, 420, "game", "Shooting club", "Arenas and aim training"),
    carnival=("north", R(-2400, 4750, 2000, 6950), 0, 700, "game", "Carnival hall", "Deathrace between the floats"),
    fair=("north", R(2300, 4750, 4450, 6750), 0, 0, "free", "Fairground", "free for a big game"),
    camp=("north", R(-4650, 4700, -2750, 6600), 0, 0, "free", "Circus tent", "free for a big game"),
    towers=("north", R(-2750, 900, -1250, 1750), 0, 1300, "game", "Water towers", "Puzzle tower, two teams"),
    bridge=("north", R(3700, 760, 5340, 2060), -700, 700, "game", "Broken bridge", "Longjump over the canyon"),
    # ---- the old gem mine, far below
    minehall=("mine", R(-1700, -700, -300, 700), -1500, 500, "way", "Mine hall", "lift, lamps, small trains"),
    shaft=("mine", C(-2400, 0, 640), -1500, 350, "game", "Big shaft", "Dropper, 5600 deep"),
    pillars=("mine", R(0, -1400, 2700, 1400), -1700, 1000, "game", "Crystal cave", "Bhop from pillar to pillar"),
    chutes=("mine", R(-5600, -7600, 1200, -1500), -3400, 2500, "game", "Stone slides", "Surf, one course above the other"),
    shed=("mine", R(-2700, 900, -100, 3300), -1500, 850, "free", "Engine shed", "free for a big game"),
    deep=("mine", R(-5750, -1300, -3150, 1300), -1500, 900, "free", "Gem cathedral", "free for a big game"))
RACE = [(-700, 2430), (1500, 2430), (3300, 2450), (4300, 2640), (4950, 3500), (5060, 5200), (5000, 6600), (4300, 7250), (2500, 7400), (0, 7360), (-2500, 7390), (-4300, 7250), (-5050, 6300), (-5080, 4600), (-4950, 3200), (-4300, 2550), (-2600, 2430)]        # Kart: the Grand Prix road around the north grounds
# THE PARKING PLACES: game: (place, middle x y z, size x y z). Sizes measured from the built test maps (2027-01-01). world.place() can put the finished map of a game exactly there. gray.py checks that every box fits
GAMES = dict(colors=("salon", (2330, -700, 0), (1600, 1600, 500)), roulette=("casino", (0, 0, -560), (912, 912, 300)), casino=("casino", (0, 860, -560), (900, 500, 300)), lasers=("vault", (1840, 216, -560), (900, 900, 280)), maze=("cellar", (-1760, -1390, -560), (1150, 1150, 200)),
    dodge=("boiler", (-2050, -60, -480), (1300, 760, 300)), stadium=("lawn", (-2150, -2180, -224), (2720, 1650, 400)), rope=("shore", (140, -1670, -224), (1260, 600, 300)), wipeout=("wipe", (1750, -3630, -288), (1700, 1700, 500)), slither=("snakes", (-4350, 150, 0), (1600, 1600, 400)),
    climb=("rock", (-200, -5300, 300), (1164, 1102, 4183)), hiderun=("station", (-2200, 3500, 0), (3000, 1200, 400)), arenas=("club", (1950, 3550, 0), (3400, 1500, 400)), deathrace=("carnival", (-200, 5850, 0), (3817, 1656, 600)), tower=("towers", (-2000, 1325, 0), (1349, 675, 1169)),
    longjump=("bridge", (4520, 1410, -700), (1440, 943, 650)), dropper=("shaft", (-2400, 0, -7100), (760, 760, 5600)), bhop=("pillars", (1400, 0, -1700), (2537, 2419, 900)), gartic=("stage", (3546, -700, 48), (380, 900, 480)))
BIG = ("cinema", "fair", "camp", "shed", "deep")        # every one holds a box of 1800 x 1800 or more: two of our usual games (1600) never need more
CABINS = [(-2880, 210), (-2650, 250), (-2380, 210), (-2150, 240), (-1700, 210), (-1470, 230), (-1220, 260)]        # x, width on the ground floor
UPPER = [(-2880, 250), (-2610, 210), (-2380, 230), (-2130, 210), (-1900, 210)]; CABIN_Y = (340, 560); GALLERY_Z = 176
BASIN = (-2420, -400, -1220, 170); DEPTH = 96
# ------------------------------------------------------------------ THE JAIL LAYER: secrets, guns, ways. Why: JAIL.md
# JOGO DO BICHO, the old animal lottery of Rio. Every area hides 3 tiles, every round ONE of them shows an animal. 3 animals open the drawer in the club, all 5 open the boat.
# area: [(x, y, floor z, direction the tile looks to, hint)]. The tile hangs 50 above the floor
TILES = dict(HOTEL=[(-2892, -500, 0, 0, "baths, behind the last window"), (*E(1290, 650), 0, 180 + TURN, "kitchen, the dark corner"), (1338, 200, 0, 0, "salon, beside the kitchen")],
    LAKE=[(-3692, -3000, -224, 0, "far corner of the lawn"), (-3290, 820, 0, 225, "behind the snake house"), (-980, -1000, -224, 180, "under the terrace")],
    NORTH=[(-3992, 4200, 0, 0, "end of the station"), (3892, 4300, 0, 180, "end of the shooting club"), (1992, 6850, 0, 180, "behind the carnival floats")],
    CASINO=[(-2552, -2000, -560, 0, "end of the wine cellar"), (2532, 850, -560, 180, "vault, behind the lasers"), (892, -2900, -760, 180, "ice cellar")],
    MINE=[(-2692, 3200, -1500, 0, "engine shed"), (-3158, -1150, -1500, 180, "gem cathedral, beside the door"), (-308, 600, -1500, 180, "mine hall, behind the trains")])
RULES = dict(cells=60, first=20, guard=150, vent=150, slash=30, stab=60, small=5, drawer=3, boat=20, alarm=10)
# guns for prisoners: three, weak, without spare rounds. lid = has to be open first
GUNS = [dict(n="tackle box", w="usp_silencer", clip=12, at=(2740, -660, -262), lid=""), dict(n="drawer", w="p250", clip=13, at=(0, 1280, -518), lid="drawer"), dict(n="prize", w="ssg08", clip=5, at=(2440, 216, -512), lid="prize")]
SMALL = [(-2860, -540, 0), (*E(1260, -230), 0), (*E(640, 660), 288), (-2740, -440, -480), (3300, 270, 0), (-980, -2040, -560), (3680, 4100, 0), (-420, 2730, 0), (-3600, 3200, 0), (-1660, -660, -1500), (1180, 880, -560), (-3100, -500, 0)]        # one flashbang, smoke or healthshot for every 5 prisoners
