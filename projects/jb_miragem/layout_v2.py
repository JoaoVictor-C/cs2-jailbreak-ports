"""OLD, version 2: only the Blender pictures (scene.py, north.py) still read it. The map itself: layout.py. The whole map as numbers (CS2 units). Everything reads this file: pictures (scene.py), plans and ways (check.py), later the map itself.
x = east, y = north, the lake is in the south. Ground floor z = 0."""
import math
TURN = -28        # the east wing bends towards the lake
def E(u, v): a = math.radians(TURN); return (u * math.cos(a) - v * math.sin(a), u * math.sin(a) + v * math.cos(a))
R = lambda x0, y0, x1, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
W = lambda u0, v0, u1, v1: [E(u0, v0), E(u1, v0), E(u1, v1), E(u0, v1)]
C = lambda x, y, r, n=32, ry=None: [(x + r * math.cos(2 * math.pi * i / n), y + (ry or r) * math.sin(2 * math.pi * i / n)) for i in range(n)]
# key: (level, polygon, floor z, height, kind, name, game or use)
PLACES = dict(
    baths=("hotel", R(-2900, -560, -900, 560), 0, 560, "jail", "Old Baths", "12 cells, the empty pool is the yard"),
    post=("hotel", R(-900, 90, -560, 480), 176, 200, "guard", "Police post", "armory, window to both halls"),
    link=("hotel", R(-900, -260, -540, 90), 0, 170, "way", "", ""),
    hall=("hotel", C(0, 0, 560), 0, 1060, "way", "Palm Hall", "every way starts here"),
    court=("outside", R(-800, 760, 1000, 2100), 0, 0, "way", "Arrival court", "the bridge is gone"),
    gallery=("hotel", W(540, -260, 1320, 200), 0, 270, "way", "Winter garden", "board games"),
    kitchen=("hotel", W(600, 200, 1320, 700), 0, 270, "rebel", "Kitchen", "knives are locked away"),
    salon=("hotel", W(1320, -800, 3080, 700), 0, 560, "game", "Grand Salon", "Colors on the dance floor"),
    stage=("hotel", W(3080, -560, 3480, 460), 48, 512, "game", "Stage", "Gartic"),
    rooms=("guest", W(540, -260, 1320, 700), 288, 220, "rebel", "Guest floor", "8 rooms, hide and seek"),
    terrace=("outside", [(-1000, -560), (-1000, -900), (-880, -1060), (560, -1060), (800, -1250), E(1320, -700), E(1320, -250), (400, -470), (-400, -480)], -64, 0, "way", "Terrace", "giant chess"),
    lawn=("outside", R(-3700, -3060, -600, -1260), -224, 0, "game", "Sports lawn", "football, volleyball, hockey"),
    shore=("outside", R(-560, -1560, 780, -1260), -224, 0, "way", "Lake walk", "jump rope on the long jetty"),
    wipe=("outside", R(900, -3900, 2600, -2200), -288, 0, "game", "Wipeout", "over the lake"),
    rock=("outside", C(-200, -5100, 760), 1900, 0, "game", "Sugarloaf", "Sky climb, last request on top"),
    casino=("under", C(0, 0, 980), -560, 430, "game", "Midnight Club", "casino, the wheel you stand on"),
    vault=("under", R(1140, -500, 2540, 800), -560, 300, "game", "Vault", "Lasers"),
    cellar=("under", R(-2560, -2060, -960, -560), -560, 260, "game", "Wine cellar", "Maze, walls of barrels"),
    boiler=("under", R(-2760, -460, -1000, 340), -480, 330, "game", "Boiler room", "Dodge course in the steam"),
    cave=("under", W(1700, -780, 2700, 200), -270, 230, "rebel", "Boat cave", "under the salon, arches to the lake"),
    # ---- the north grounds
    station=("north", R(-3700, 2650, -400, 3950), 0, 500, "game", "Railway station", "Hide and run on the platform"),
    club=("north", R(0, 2650, 3300, 4000), 0, 420, "game", "Shooting club", "Arenas and aim training"),
    carnival=("north", R(-2100, 4250, 1900, 5950), 0, 700, "game", "Carnival hall", "Deathrace between the floats"),
    towers=("north", R(-2700, 900, -1200, 1700), 0, 1300, "game", "Water towers", "Puzzle tower, two teams"),
    bridge=("north", R(2250, 710, 3850, 2150), 0, 0, "game", "Broken bridge", "Longjump over the river"),
    snakes=("outside", C(-3950, 150, 900), 0, 700, "game", "Snake house", "Slither"),
    tennis=("north", R(1100, 1000, 2100, 2000), 0, 0, "free", "Tennis court", "free for a new game"),
    cinema=("hotel", W(1500, 760, 2800, 1560), 0, 400, "free", "Cinema", "free for a new game"),
    ice=("under", R(-400, -2250, 800, -1100), -560, 300, "free", "Ice cellar", "free for a new game"),
    # ---- the old gem mine, far below
    minehall=("mine", R(-1700, -700, -300, 700), -1500, 500, "way", "Mine hall", "lift, lamps, small trains"),
    shaft=("mine", C(-2300, 0, 420), -1500, 300, "game", "Big shaft", "Dropper, 5600 deep"),
    pillars=("mine", R(0, -1300, 2500, 1300), -1500, 700, "game", "Crystal cave", "Bhop from pillar to pillar"),
    chutes=("mine", R(-5200, -6000, 1000, -1500), -3400, 1900, "game", "Stone slides", "Surf, three courses"),
    shed=("mine", R(-1600, 900, -400, 2100), -1500, 400, "free", "Engine shed", "free for a new game"))
RACE = [(-700, 2330), (900, 2330), (2000, 2360), (3050, 2390), (3950, 2760), (4050, 3600), (3650, 4400), (2700, 4750), (2350, 5500), (1900, 6250), (600, 6420), (-900, 6250), (-2300, 6300), (-3300, 5700), (-3500, 4900), (-4250, 4300), (-4300, 3200), (-3800, 2480), (-2200, 2330)]        # Kart: the Grand Prix road around the north grounds
CABINS = [(-2880, 210), (-2650, 250), (-2380, 210), (-2150, 240), (-1700, 210), (-1470, 230), (-1220, 260)]        # x, width on the ground floor
UPPER = [(-2880, 250), (-2610, 210), (-2380, 230), (-2130, 210), (-1900, 210)]; CABIN_Y = (340, 560); GALLERY_Z = 176
BASIN = (-2420, -400, -1220, 170); DEPTH = 96
# points and ways on foot. kind: open = always, guard = guards open it, team = only guards, vent = loud, has to be broken, drop = one way down, ride = cable car
P = dict(cells=(-1900, 300, 0), pool=(-1800, -110, -96), bathdoor=(-900, -80, 0), post=(-730, 280, 176), hallw=(-480, -60, 0), hall=(0, -260, 0), halln=(0, 500, 0), halls=(0, -540, 0), halle=(*E(540, 0), 0),
    court=(0, 1000, 0), garden=(*E(930, -30), 0), salondoor=(*E(1320, 0), 0), salon=(*E(2200, 0), 0), stage=(*E(3150, 0), 48), kitchen=(*E(960, 450), 0), rooms=(*E(900, 230), 288), stairtop=(250, 400, 288),
    terrace=(0, -760, -64), steps=(-300, -1120, -64), shore=(300, -1420, -224), lawn=(-1700, -1950, -224), jetty=(900, -1900, -250), wipe=(1300, -2100, -250), cable=(-940, -820, -50), rock=(-120, -4500, 300),
    stairdown=(-420, 420, 0), club=(-420, 480, -560), wheel=(0, -300, -560), vaultdoor=(1080, 100, -560), vault=(1750, 100, -560), cellardoor=(-900, -520, -560), cellar=(-1700, -1250, -560), boilerdoor=(-1400, -460, -480),
    boiler=(-1900, -60, -480), service=(-1060, 200, -480), caveramp=(850, -560, -560), cave=(*E(2100, -200), -270), cavemouth=(*E(2200, -900), -288), stageback=(*E(3350, -300), 48),
    gatew=(-500, 2150, 0), gatee=(1000, 2150, 0), station=(-1800, 3000, 0), duels=(1400, 3000, 0), yard=(-200, 3900, 0), carnival=(-200, 4700, 0), raceline=(0, 2330, 0), towers=(-1600, 1250, 0), bridge=(2450, 1500, 0), tennis=(1500, 1500, 0), snakes=(-3300, 300, 0), westpath=(-3050, 700, 0), lawnw=(-3100, -1300, -224),
    cinema=(*E(1900, 1000), 0), ice=(250, -1300, -560), icedoor=(200, -1000, -560), lifttop=(-1250, -500, -480), liftdown=(-1250, -400, -1500), minehall=(-1000, 0, -1500), shaft=(-1850, 0, -1500), pillars=(150, 0, -1500), chutes=(-1400, -1500, -1500), shed=(-1000, 1000, -1500), minetunnel=(-500, -1000, -560))
WAYS = [("cells", "pool", 1, "open"), ("cells", "bathdoor", 1, "open"), ("pool", "bathdoor", 1, "open"), ("bathdoor", "hallw", 1, "open"), ("post", "bathdoor", 1.35, "team"), ("post", "hallw", 1.35, "team"), ("hallw", "hall", 1, "open"), ("hallw", "halln", 1, "open"),
    ("hall", "halls", 1, "open"), ("hall", "halle", 1, "open"), ("halln", "halle", 1.1, "open"), ("halln", "court", 1, "open"), ("halle", "garden", 1, "open"), ("garden", "salondoor", 1, "open"), ("salondoor", "salon", 1, "open"), ("salon", "stage", 1, "open"), ("garden", "kitchen", 1, "open"),
    ("halle", "stairtop", 1.3, "open"), ("stairtop", "rooms", 1, "open"), ("rooms", "kitchen", 1.6, "drop"), ("halls", "terrace", 1, "open"), ("garden", "terrace", 1.05, "open"), ("terrace", "steps", 1, "open"), ("steps", "shore", 1.1, "open"), ("steps", "lawn", 1, "open"), ("shore", "lawn", 1, "open"), ("shore", "jetty", 1, "open"), ("jetty", "wipe", 1, "open"),
    ("terrace", "cable", 1, "open"), ("halln", "stairdown", 1, "open"), ("hallw", "stairdown", 1, "open"), ("stairdown", "club", 2.0, "guard"), ("club", "wheel", 1, "open"), ("wheel", "vaultdoor", 1, "open"), ("vaultdoor", "vault", 1, "guard"), ("wheel", "cellardoor", 1, "open"), ("cellardoor", "cellar", 1, "open"),
    ("cellar", "boilerdoor", 1, "open"), ("boilerdoor", "boiler", 1, "open"), ("pool", "boiler", 1.3, "vent"), ("post", "service", 1.1, "team"), ("service", "boiler", 1, "open"), ("service", "boilerdoor", 1, "open"), ("wheel", "caveramp", 1, "open"), ("caveramp", "cave", 1.3, "open"), ("cable", "rock", 1, "ride"), ("cave", "cavemouth", 1, "open"), ("cavemouth", "jetty", 1.5, "swim"), ("club", "stageback", 1.05, "team"), ("stageback", "stage", 1, "open"), ("kitchen", "salon", 1.05, "open"),
    ("court", "gatew", 1, "open"), ("court", "gatee", 1, "open"), ("gatew", "raceline", 1, "guard"), ("gatee", "raceline", 1, "guard"), ("raceline", "station", 1, "open"), ("raceline", "duels", 1, "open"), ("raceline", "yard", 1, "open"), ("station", "yard", 1, "open"), ("duels", "yard", 1, "open"), ("yard", "carnival", 1, "open"),
    ("court", "towers", 1, "open"), ("towers", "westpath", 1, "open"), ("westpath", "snakes", 1, "open"), ("snakes", "lawnw", 1.1, "open"), ("lawnw", "lawn", 1, "open"), ("court", "tennis", 1, "open"), ("tennis", "bridge", 1, "open"), ("kitchen", "cinema", 1.1, "open"), ("cinema", "tennis", 1.1, "open"), ("cinema", "salon", 1.1, "open"),
    ("wheel", "icedoor", 1, "open"), ("icedoor", "ice", 1, "open"), ("service", "lifttop", 1, "open"), ("boilerdoor", "lifttop", 1, "open"), ("lifttop", "liftdown", 1, "guard"), ("liftdown", "minehall", 1, "open"), ("minehall", "shaft", 1, "open"), ("minehall", "pillars", 1, "open"), ("minehall", "chutes", 1, "open"), ("minehall", "shed", 1, "open"), ("icedoor", "minetunnel", 1, "open"), ("minetunnel", "minehall", 1.25, "open"), ("post", "halln", 1.2, "team")]
