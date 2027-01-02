"""The guest rooms (cells of the prisoners), their corridors, the police post and the old guest floor.
Story: 48 guests were locked into twelve fine hotel rooms in the night of the raid. Every room still tells who lived there before.
Room coordinates: u = from the west wall, s = from the wall with the door (as in gray.furnish). Everything solid is still the gray block below the model."""
import math, random
import shapely
from shapely.geometry import Point, Polygon, LineString, box as rect
import gray as b, layout
import house
from kit import CASING_, CORNICE, PICTURE, RAIL, SKIRT
BOX = ((-2930, -1000, -10), (1330, 1270, 520)); M = "mi_rooms_"; WARM = "255 226 186"; STOP = "materials/tools/toolsplayerclip.vmat"
VIEWS = dict(corridor=(-2000, 905, 64, 2, 0, 80), corridor_west=(-1150, 940, 64, 2, 186, 80), room101=(-2780, 770, 64, 8, 290, 95), room104=(-1860, 770, 64, 8, 300, 95), room108=(-2590, 1050, 64, 8, 50, 95), room112=(-1440, 1050, 64, 8, 40, 95), upper=(-1500, 905, 240, 2, 180, 80), post=(-620, 400, 240, 4, 130, 95), post_map=(-760, 520, 240, 4, 275, 90), east=(480, 700, 240, 2, 0, 80), lounge=(690, 330, 352, 6, 200, 100), linen=(1040, -215, 352, 8, 62, 95), upper_doors=(-2230, 905, 240, 2, 130, 90), room_door=(-2590, 740, 64, 4, 75, 90), guest_hall=(590, -215, 352, 4, 335, 90), royal=(660, -10, 352, 4, 20, 95))
MATERIALS = dict(        # quieter than the big patterns of the map: these walls are seen from two steps away
    rooms_runner=dict(draw="runner", a="#2f6d63", b="#173c39", units=128), rooms_runner_wine=dict(draw="runner", a="#7a2a2a", b="#1f4440", units=128), rooms_rug_ivory=dict(draw="rug", a="#d9ccb0", b="#2f6d63", units=(192, 128), px=2048), rooms_rug_wine=dict(draw="rug", a="#6b2429", b="#1d3a37", units=(192, 128), px=2048),
    rooms_damask_light=dict(draw="damask", paper="#b5d0c3", ink="#98bfb0", units=128), rooms_damask_rose=dict(draw="damask", paper="#ecd6c6", ink="#dfbda9", units=128), rooms_damask_old=dict(draw="damask", paper="#cfb698", ink="#bb9a7c", units=128), rooms_azulejo=dict(draw="azulejo", a="#f2ecdd", b="#5c9f95", units=64))
TAKES = {"shut"}        # house.door looks into the wall, see shut()
FINE = ["through walnut (71 x 39 x 112)", "through walnut (49 x 28 x 112)",        # door frames of the old floor: people walk through the opening, the wall beside it is solid
    "through planks_white (108", '"LIFT"', '"RECEPTION"', '"OLD BATHS"']        # the parapet of the chute: solid, its middle is the hole. Letters of the lobby and the baths
# ---------------------------------------------------------------- four kinds of rooms. kind: (style, bed, wardrobe, desk, curtain, rug, color of the crown)
PAPER = dict(floor="parquet", skirt="white", picture=(118, "white"), cornice=("white", .7), casing="white")
KIND = dict(
    sea=(dict(PAPER, wall="stripe_sea", dado=None), "deco", "walnut", "walnut", "coral", "rooms_rug_ivory"),
    rose=(dict(PAPER, wall="stripe_rose", dado=None, floor="parquet_dark"), "brass", "white", "white", "sea", "rug_sea"),
    club=(dict(PAPER, wall="damask_cream", dado=("panel_walnut", 46), rail="walnut", skirt="walnut", casing="walnut", sash="walnut", floor="parquet_dark"), "club", "dark", "dark", "wine", "rooms_rug_wine"),
    tile=(dict(PAPER, wall="ivory", dado=("rooms_azulejo", 48), rail="white"), "white", "white", "white", "linen", "rug_sea"))
ROOMS = {"101": "sea", "102": "rose", "103": "tile", "104": "club", "105": "club", "106": "rose", "107": "sea", "108": "tile", "109": "club", "110": "tile", "111": "sea", "112": "rose", "202": "tile", "205": "club", "207": "sea", "210": "tile", "212": "sea", "213": "rose", "215": "club", "217": "sea"}
STYLES = {**{"ROOM " + n: KIND[q][0] for n, q in ROOMS.items()},
    "GUEST CORRIDOR": dict(floor="parquet_dark", wall="damask_cream", dado=("panel_ivory", 52), rail="walnut", skirt="walnut", casing="walnut", sash="walnut", cornice=("white", .8), step="walnut"),
    "UPPER CORRIDOR": dict(floor="parquet_dark", wall="rooms_damask_light", dado=("panel_ivory", 52), rail="white", skirt="white", casing="walnut", sash="white", cornice=("white", .8)),
    "EAST CORRIDOR": dict(floor="parquet_dark", wall="rooms_damask_rose", dado=("panel_ivory", 52), rail="white", skirt="white", casing="walnut", sash="white", cornice=("white", .8)),
    "POLICE POST": dict(floor="parquet_dark", wall="ivory", dado=None, picture=None, skirt="walnut", casing="walnut", sash="walnut", cornice=("white", 1.), step="walnut"),
    "STAFF PASSAGE": dict(floor="tile_floor", wall="sealight", dado=("sea", 52), rail="sea", skirt="ink", cornice=None, casing="sea", step="terrazzo"),
    "GUEST FLOOR": dict(floor="planks_dark", wall="rooms_damask_old", dado=("panel_ivory", 48), rail="white", skirt="white", casing="white", sash="white", cornice=("white", 1.1), picture=None)}
LIT = {"ROOM " + n for n in ROOMS} | {"GUEST CORRIDOR", "UPPER CORRIDOR", "EAST CORRIDOR", "POLICE POST", "STAFF PASSAGE", "GUEST FLOOR"}
SP = lambda n: next(q for q in b.SPACE if q["n"] == n)
def plan(k):
    k.hide_text("CABINS", "BIG BELL")
    for n in ROOMS: q = SP("ROOM " + n); x0, y0, x1, y1 = q["p"].bounds; k.hide(x0, y0, x1, y1, q["z"], q["top"]); k.hide_text(n)
    k.hide(-684, 690, -570, 712, 176, 212, ("rail",))        # the rail at the stairs of the post
    k.hide(440, -1000, 1320, 560, 286, 330, ("bed", "linen", "sofa", "wood", "garden", "rail")); k.hide(640, 380, 740, 624, 176, 290, ("carpet",), False) if False else None
    for y in (200, 560): k.dark.append((rect(-740, y - 10, -720, y + 10), 0, 160))
# ---------------------------------------------------------------- helpers
def clip(k, x, y, z, a, d, h, yaw=0): k.box((x - a / 2, y - d / 2, z), (x + a / 2, y + d / 2, z + h), STOP, yaw=yaw, solid=True)
def frame4(p): x0, y0, x1, y1 = p; return dict(e=(x1, y0, 0, 1), w=(x0, y1, 0, -1), n=(x1, y1, -1, 0), s=(x0, y0, 1, 0))        # walls of a room as frames, the room on the left
def face(f): return math.degrees(math.atan2(f[2], -f[3]))        # direction out of a wall
def on_wall(k, name, f, s, z, d=0., size=1., **w): return k.prop(name, *k.on(f, s, d, z), face(f), size, **w)
ART = [("sealight", "seamid", "sea", "hedge"), ("rose", "ochre", "walnut", "sea"), ("linen", "sealight", "seamid", "sand"), ("sealight", "sea", "hedge", "lawn")]
def picture(k, f, s, z, seed, size=1., d=.6):
    """a landscape of the mountains in a gold frame (inside 30 x 22), made of thin layers"""
    R = random.Random(seed); m = ART[seed % 4]; w, h = 15.2 * size, 11.2 * size; k.sweep([k.on(f, a, d - .3, h) for a, h in ((s + w - .6, z - h + .6), (s + w - .6, z + h - .6), (s - w + .6, z + h - .6), (s - w + .6, z - h + .6))], [(0, 0), (0, 1.3), (-.6 * size, 1.2), (-1.6 * size, 2.3), (-2.6 * size, 2), (-3.2 * size, 0)], "gilded", (-f[3], f[2], 0), closed=True); k.plate(f, rect(s - w, z - h, s + w, z + h), d - .3, d + .3, m[0], wall=True)
    if seed % 3: k.plate(f, Point(s + R.uniform(-8, 8) * size, z + 5 * size).buffer(2.3 * size, 6), d + .3, d + .46, "ochre" if seed % 2 else "white", wall=True)
    for i, (top, rough) in enumerate(((4.5, 4), (-1, 2.6), (-5.5, 1.3))): e = .15 * (i + 1); P = [(s - w + e, z - h + e), *[(s - w + e + (2 * w - 2 * e) * j / 9, z + size * (top + rough * (R.uniform(-1, 1) + 1.1 * math.sin(j * (1.1 + .3 * i) + seed)))) for j in range(10)], (s + w - e, z - h + e)]; k.plate(f, Polygon(P), d + .3, d + .63 + .16 * i, m[i + 1], wall=True)
def loop(k, p, z, mat="white", inset=26, prof=((0, -.1), (0, -1.6), (1.2, -2.2), (2.6, -1.9), (3.4, -.9), (3.6, -.1))):
    """a raised line under a ceiling, all around"""
    p = shapely.geometry.polygon.orient(p.buffer(-inset, join_style=2)); k.sweep([(*c, z) for c in list(p.exterior.coords)[:-1]], list(prof), mat, closed=True)
def rug(k, x, y, z, w, l, mat, yaw=0):
    """one whole picture of the rug material (192 x 128) in any size near to it, flat on the floor"""
    q = shapely.affinity.rotate(rect(x - w / 2, y - l / 2, x + w / 2, y + l / 2), yaw, origin=(x, y)); a = math.radians(yaw); c = (x + (-w / 2) * math.cos(a) - (l / 2) * math.sin(a), y + (-w / 2) * math.sin(a) + (l / 2) * math.cos(a)); k.slab(q, z + 1.05, z + 1.9, mat, "wine", turn=-yaw, at=(*c, 0), scale=w / 192)
def plaque(k, n, f, s, z, size=24): k.plate(f, rect(s - 9, z - 5, s + 9, z + 5), .3, 1.3, "brass"); k.plate(f, rect(s - 8, z - 4, s + 8, z + 4), 1.25, 1.5, "ivory"); k.text(n, *k.on(f, s, 2.5, z), face(f), size, "60 36 22 255")
# ---------------------------------------------------------------- one guest room
class Room:
    def __init__(R, k, n):
        q = SP("ROOM " + n); R.k, R.n, R.z, R.top = k, n, q["z"], q["top"]; R.x0, R.y0, R.x1, R.y1 = q["p"].bounds; R.w, R.d = R.x1 - R.x0, R.y1 - R.y0; R.south = R.y0 in (576, 420); R.p = q["p"]; F = frame4(q["p"].bounds); R.east, R.west = F["e"], F["w"]; R.win, R.door = (F["s"], F["n"]) if R.south else (F["n"], F["s"])
    def at(R, u, s): return (R.x0 + u, R.y1 - s if R.south else R.y0 + s)
    def yaw(R, a): return -a if R.south else a        # 0 = to the east, 90 = away from the door
    def put(R, name, u, s, h=0, a=0, size=1., **w): return R.k.prop(name, *R.at(u, s), R.z + h, R.yaw(a), size, **w)
    def side(R, f, s): return (R.d - s if (f is R.east) == R.south else s) if f in (R.east, R.west) else (R.w - s if f[2] < 0 else s)        # s or u of the room > way along a wall frame
    def stop(R, u, s, a, d, h): clip(R.k, *R.at(u, s), R.z, a, d, h)
def guest_room(k, n):
    R = Room(k, n); st, bed, ward, desk, cur, rug_ = KIND[ROOMS[n]]; z, w = R.z, R.w; num = int(n); hand = "s" if R.south else "n"; small = n == "217"; o = 1. if st["dado"] else .6        # o = how thick the wall covering is
    R.put(M + f"bed_{bed}_{hand}", w - .2, 127 if small else 155, 0, 180); loop(k, R.p, R.top, inset=22); c = (R.x0 + w / 2, (R.y0 + R.y1) / 2); k.prop(M + "bowl", *c, R.top, 30 * (num % 7)); k.lamp(*c, R.top - 36, 1700, 460, WARM)
    if small: R.stop(w - 13, 69, 26, 22, 24); rug(k, R.x0 + 100, R.y0 + 92, z, 132, 88, rug_)
    else:
        R.put(M + f"wardrobe_{ward}", 159, .2, 0, 90); R.put(M + f"desk_{desk}", 31.2, 217.8, 0, 270); rug(k, R.x0 + w * .5 - 8, R.y0 + 109 + (8 if R.south else -8), z, 144, 96, rug_, (num * 37) % 7 - 3)
        long = w >= 250; on_wall(k, M + f"window_{cur}_{int(long)}", R.win, R.side(R.win, w / 2), z, 3.5 + (.4 if st["dado"] else 0))
    if n not in ("207", "217", "202"):        # wash place: tiles on the wall, basin, mirror
        s = R.side(R.west, 101); t = "rooms_azulejo" if not st["dado"] else None
        if t: k.plate(R.west, rect(s - 30, z + 9.8, s + 30, z + 58), .3, 1.1, t, at=(0, z + 58), wall=True); k.sweep([k.on(R.west, q, 1.1, h) for q, h in ((s + 30, z + 10), (s + 30, z + 58), (s - 30, z + 58), (s - 30, z + 10))], [(.5, -1), (-1.6, -1), (-1.6, .5), (.5, .5)], "white", (1, 0, 0))
        R.put(M + "basin", 1.2, 101, 0, 0); R.stop(8, 101, 14, 23, 36)
    if bed == "brass": on_wall(k, M + "crown", R.east, R.side(R.east, 155), z, .6)
    elif n not in ("112",): picture(k, R.east, R.side(R.east, 127 if small else 155), z + 82, num, 1.25, .6)
    if z: R.put(M + "door", 21.4, 3.4, 0, 88 - num % 5)        # upstairs the doors stand open
# ---- who lived here. One function for every guest
def g101(k, R):        # the photographer: last pictures still hang on the line to dry
    R.put(M + "tripod", R.w - 32, 40, 0, 155); R.stop(R.w - 32, 40, 24, 24, 62); f = R.west; a, b_ = R.side(f, 128), R.side(f, 214); z = R.z + 96; L = [k.on(f, a + (b_ - a) * i / 10, 4.4 + .0 * i, z - 5 * math.sin(math.pi * i / 10)) for i in range(11)]; k.tube([k.on(f, a, 0, z), *L, k.on(f, b_, 0, z)], .22, "linen", 5)
    for i in range(1, 7): t = a + (b_ - a) * i / 7; h = z - 5 * math.sin(math.pi * i / 7); k.plate(f, rect(t - 4.2, h - 8.6, t + 4.2, h + .3), 4.2, 4.55, "white"); k.plate(f, rect(t - 3.5, h - 6.4, t + 3.5, h - 1.2), 4.5, 4.75, ("sea", "ink", "walnut")[i % 3]); k.plate(f, Polygon([(t - 3.4, h - 6.3), (t + 3.4, h - 6.3), (t + 3.4, h - 4), (t + .6, h - 2.6), (t - 1.6, h - 4.4)]), 4.7, 4.9, ("sealight", "canvas", "rose")[i % 3])
    R.put("Camera_01", 20, 205, 30.1, 300)
def g102(k, R): R.put(M + "vanity", 31, 216.6, 30.1, 270); R.put(M + "suitcase", R.w - 34, 44, 0, 170); R.stop(R.w - 34, 44, 22, 28, 24)        # the singer: her mirror is still lit
def g103(k, R): R.put(M + "toys", R.w - 5, 27, 1.2, 180); R.put("rubber_duck_toy", 12, 101, 30.2, 30, .55); R.put("throw_pillows_01", 31, 181.5, 19.3, 80, .42) if False else None        # the child
def g104(k, R): R.put(M + "cards", 31, 217, 30.1, 270); R.put(M + "suitcase", R.w - 34, 42, 0, 160); R.stop(R.w - 34, 42, 22, 28, 24)        # the gambler
def g105(k, R): R.put(M + "globe", 31, 217, 30.1, 270); f = R.west; books(k, f, R.side(f, 166), R.z + 68, 52)        # the professor
def g106(k, R):        # just married
    R.put(M + "champagne", 31, 217, 30.1, 270); r = random.Random(6); P = [rect(-1, -.7, 1, .7)]; B = []
    for i in range(46): u, s = r.gauss(104, 24), r.gauss(104, 26); x, y = R.at(u, s); B.append(((x - 1, y - .7, R.z + 2.05), (x + .9, y + .7, R.z + 2.35)))
    k.many([q for i, q in enumerate(B) if all(abs(q[0][0] - p[0][0]) > 2.4 or abs(q[0][1] - p[0][1]) > 2 for p in B[:i])], "coral")
def g107(k, R): R.put(M + "telescope", R.w / 2 + 12, 192, 0, 82); R.stop(R.w / 2 + 12, 194, 28, 36, 50); f = R.west; picture(k, f, R.side(f, 166), R.z + 84, 9, 1.1); R.put("binoculars", 22, 206, 30.1, 40)        # the captain on holiday
def g108(k, R):        # the writer: a page for every bad idea
    R.put(M + "typewriter", 33, 217, 30.1, 270); r = random.Random(8); c = (R.x0 + R.w * .5 - 8, R.y0 + 101); carpet = shapely.affinity.rotate(rect(c[0] - 72, c[1] - 48, c[0] + 72, c[1] + 48), (108 * 37) % 7 - 3, origin=c); done = []
    for i in range(40):        # every page lies flat: on the rug or on the floor, never half on its edge or on another page
        x, y = R.at(r.uniform(30, 150), r.uniform(70, 186)); a = r.uniform(0, 180); p = shapely.affinity.rotate(rect(x - 4.3, y - 5.5, x + 4.3, y + 5.5), a); z = R.z + (1.9 if carpet.contains(p) else 1)
        if p.intersects(carpet.exterior) or any(p.distance(q) < 1 for q in done) or len(done) > 12: continue
        done.append(p); k.box((x - 4.3, y - 5.5, z - .1), (x + 4.3, y + 5.5, z + .2), "paper" if i % 3 else "white", yaw=a)
    R.put("wicker_basket_01", 74, 205, 0, 0)
def g109(k, R): R.put(M + "bass", R.w - 20, 24, 0, 148); R.stop(R.w - 24, 28, 30, 30, 70); R.put(M + "gramophone", R.w / 2 + 2, 206, 0, 270, .9) if False else R.put("brass_candleholders", 24, 207, 30.1, 90, .55)        # the musician: too big for the police car
def g110(k, R):        # the old lady: the bird is gone, her plants are well
    R.put(M + "birdcage", R.w - 28, 34, 0, 150); R.stop(R.w - 28, 34, 17, 17, 62); R.put("models/props/de_dust/hr_dust/foliage/potted_plant_02", R.w / 2 + 2, 190, 0, 20, .62); R.put("potted_plant_04", 18, 207, 30.1, 0); R.put("potted_plant_04", 32, 209, 30.1, 130, .8); R.put("models/props/de_dust/hr_dust/foliage/potted_plant_01a", 50, 206, 30.1, 70, .7)
def g111(k, R):        # the football team
    R.put(M + "trophy", 31, 217, 30.8, 270); R.put("football", R.w - 40, 34, 0, 20); f = R.west
    for i, m in enumerate(("sea", "coral", "sea")):        # shirts on hooks
        s = R.side(f, 144 + 25 * i); z = R.z + 92; k.plate(f, Polygon([(s - 6, z - 22), (s + 6, z - 22), (s + 6, z - 7), (s + 9, z - 9), (s + 11, z - 4), (s + 4, z), (s, z - 2), (s - 4, z), (s - 11, z - 4), (s - 9, z - 9), (s - 6, z - 7)]), .8, 1.6, m); k.plate(f, rect(s - 1, z - 13, s + 1, z - 6), 1.5, 1.8, "white"); k.tube([k.on(f, s, .2, z + .6), k.on(f, s, 2.6, z - .6), k.on(f, s, 2.9, z + .6)], .4, "brass", 6); k.plate(f, rect(s - .6, z - 2.6, s + .6, z + .8), .6, 1.5, "walnut")
def g112(k, R): on_wall(k, M + "hats", R.east, R.side(R.east, 155), R.z + 66, .6); R.put(M + "champagne", 31, 217, 30.1, 270) if False else R.put("wooden_bowl_01", 26, 206, 30.1, 0, .8)        # the traveller in hats
def g202(k, R):        # closed for the painters since March: sheets, a ladder
    R.put("wooden_ladder", 20, 128, 0, 0); R.stop(20, 128, 18, 36, 50); R.put(M + "ghostchair", R.w - 30, 40, 0, 120); R.stop(R.w - 30, 40, 30, 30, 36); [k.lathe(*R.at(u, s), R.z + 1, [(3.6, 0), (3.8, 7.6), (4.1, 8), (3.7, 8), (3.4, 6.6), (0, 6.5)], m, 14) for u, s, m in ((44, 112, "steel"), (48, 148, "iron_sea"))]
def g205(k, R): R.put(M + "magic", 31, 217, 30.1, 270); f = R.west; picture(k, f, R.side(f, 166), R.z + 84, 5, 1.1)        # the magician
def g207(k, R):        # the astronomer: the sky of May on the wall
    R.put(M + "telescope", R.w / 2 + 12, 192, 0, 82); R.stop(R.w / 2 + 12, 194, 28, 36, 50); f = R.west; s, z = R.side(f, 180), R.z + 82; k.plate(f, Point(s, z).buffer(25, 10), .6, 1.4, "ink", "brass", wall=True); [k.plate(f, Point(s, z).buffer(r + .35, 10).difference(Point(s, z).buffer(r, 10)), 1.35, 1.6, "brass", wall=True) for r in (7, 14, 21)]; r = random.Random(4)
    for i in range(22): a, q = r.uniform(0, 6.3), r.choice((3.6, 10.4, 17.5, 23)); k.plate(f, Point(s + q * math.cos(a), z + q * math.sin(a)).buffer(r.choice((.5, .7, 1)), 2), 1.35, 1.65, "lit_soft" if i % 3 else "white", wall=True)
def g210(k, R): R.put(M + "easel", R.w - 38, 40, 0, 140); R.stop(R.w - 40, 40, 30, 30, 62); f = R.west; picture(k, f, R.side(f, 168), R.z + 84, 2, 1.1); [k.box((*R.at(64 + 5 * i, 206), R.z + 1), (R.at(64 + 5 * i, 0)[0] + 1.4, R.at(0, 217 - i)[1], R.z + 24 - 4 * i), ("linen", "canvas")[i % 2]) for i in range(2)] if False else None        # the painter
def g212(k, R): R.put(M + "suitcase", R.w - 34, 44, 0, 150); R.stop(R.w - 34, 44, 22, 28, 24); R.put(M + "shoes", 110, 92, 1.9, 60); R.put(M + "cards", 31, 217, 30.1, 270)        # searched twice
def g213(k, R): R.put(M + "gramophone", 24, 205.4, 30.1, 280, .92)        # the widow: it was still playing when they came
def g215(k, R): R.put("treasure_chest", R.w - 26, 34, 0, 120); R.put(M + "globe", 31, 217, 30.1, 270); f = R.west; picture(k, f, R.side(f, 166), R.z + 84, 3, 1.1)        # the explorer
def g217(k, R): R.put(M + "basin", .8, 101); R.stop(8, 101, 14, 23, 36); R.put(M + "suitcase", 24, 160, 0, 300); R.stop(24, 160, 24, 26, 24)        # the smallest room: somebody was about to leave
def books(k, f, s, z, w):
    """a shelf on brackets full of books"""
    k.box_on(f, s - w / 2, s + w / 2, .4, 10, z, z + 1.4, "walnut"); [k.box_on(f, s + a - .8, s + a + .8, .4, 8, z - 6, z + .1, "walnut") for a in (-w / 2 + 6, w / 2 - 6)]; r = random.Random(w); t = s - w / 2 + 1; B = {}
    while t < s + w / 2 - 9:
        q = r.uniform(1.1, 2.3); h = r.uniform(7, 10.5); B.setdefault(r.choice(("wine", "sea", "walnut", "ochre", "ink")), []).append((t, t + q - .08, h, r.uniform(6, 8))); t += q
    for m, L in B.items():
        for a, c, h, d in L: k.box_on(f, a, c, 1, 1 + d, z + 1.35, z + 1.4 + h, m)
# ---------------------------------------------------------------- corridors
def rib(k, x, y0, y1, z, top, mat="white", foot="walnut", w=12):
    """a flat arch across the corridor: two pilasters with feet and a beam with round corners"""
    f = (x - w / 2, y0, 0, 1); L = y1 - y0; h = top - z; d, r, t = 5, 24, 9; q = [(d, z), (d, top - t - r)] + [(d + r - r * math.cos(a), top - t - r + r * math.sin(a)) for a in [math.pi / 2 * i / 8 for i in range(1, 9)]] + [(L - d - r + r * math.sin(a), top - t - r + r * math.cos(a)) for a in [math.pi / 2 * i / 8 for i in range(9)]] + [(L - d, z)]
    k.plate(f, Polygon([*q, (L + .2, z), (L + .2, top), (-.2, top), (-.2, z)]), -w, 0, mat)
    for y, e in ((y0, 1), (y1, -1)):
        for a, c, g, m in ((0, 11, 1.6, foot), (51, 55, 1.4, foot), (top - z - t - r - 4, top - z - t - r, 1.4, "gilded")): k.box((x - w / 2 - g, y - .2 * e, z + a + .05), (x + w / 2 + g, y + e * (d + g), z + c), m, .5)
def runner(k, x0, x1, y, z, w=112, mat="rooms_runner"): k.slab((x0, y - w / 2, x1, y + w / 2), z + 1.05, z + 1.8, mat, "sea", turn=90, at=(x0, y - w / 2, 0), scale=w / 128)
RIBS = (-2700, -2440, -2170, -1762, -1480, -1190, -910, -630); LAMPS = (-2570, -1966, -1335, -770)
def shut(k):
    """the doors of the rooms nobody opens. Thick enough to stand in front of the panels and the rail of the wall"""
    for x, y, z, a, n in k.gray.SHUT:
        f = (x, y, 1, 0) if a == 90 else (x, y, -1, 0); up = (-f[3], f[2], 0); P = lambda s, h: k.on(f, s, 0, z + h); k.plate(f, rect(-38.5, z + 1, 38.5, z + 110.5), 0, 3.9, "walnut", wall=True)
        k.sweep([P(38, 1), P(38, 110), P(-38, 110), P(-38, 1)], [(q, b + 4.2 if b else 0) for q, b in CASING_(8.4)], "walnut", up); k.box_on(f, -47.4, 47.4, 0, 7.6, z + 118.4, z + 120.4, "walnut")
        house.leaf_face(k, f, -38, 38, z + 1, 109.4, 4.8, "walnut", .8, -1); [k.tube([k.on(f, 37.6, 5, z + h - 2.2), k.on(f, 37.6, 5, z + h + 2.2)], .45, "brass", 10) for h in (14, 58, 98)]
        plaque(k, n, f, -59 if n in ("211", "214") else 59, z + 84, 24 if len(n) < 4 else 13)
def corridor(k, z):
    y0, y1 = b.CORR; top = z + 160; f = frame4((-2900, y0, -556, y1)); S, N = f["s"], f["n"]; us = lambda x: x + 2900; un = lambda x: -556 - x; runner(k, -2856, -572, 910, z, 112, "rooms_runner_wine" if z else "rooms_runner")
    for i, x in enumerate(RIBS[:-1] + ((-690,) if z else (-630,))):        # upstairs the last one stands beside the door of the police
       
        rib(k, x, y0, y1, z, top)
        if i in ((1, 4, 6) if not z else (1, 5)): [k.prop(M + "sconce", x, y, z + 80, a) for y, a in ((y0 + 5, 90), (y1 - 5, 270))]
    for x in LAMPS: k.prop(M + "lantern", x, 910, top, 0, 1.3); k.lamp(x, 910, top - 38, 2400, 760, WARM)
    for south, row, free in ((True, b.SOUTH, b.OPEN_S), (False, b.NORTH_, b.OPEN_N)):        # brass numbers beside the doors
        for i, (x, w) in enumerate(row):
            if z and i not in free: continue
            n = str((200 if z else 100) + i + 1 + (0 if south else 6)); plaque(k, n, S if south else N, us(x + 123) if south else un(x + 123), z + 84)
    for x, seed in ((-1060, 3), (-850, 10)): picture(k, S, us(x), z + 84, seed + (z > 0), 1.15)
    on_wall(k, M + "console", f["w"], 100, z, 1.1); [k.prop("models/props/de_dust/hr_dust/foliage/potted_plant_0%d" % (2 if z else 4), -2874, y, z, a) for y, a in ((834, 20), (986, 200))]
    if not z: k.prop(M + "shoes", -2536, 824, 0, 80); k.prop(M + "shoes", -1380, 997, 0, 250); picture(k, N, un(-1130), 84, 6, 1.15)
    else: k.prop(M + "cart", -1120, 992, z, 92); clip(k, -1120, 992, z, 38, 24, 40); k.prop(M + "shoes", -1460, 824, z, 100); picture(k, N, un(-840), z + 84, 7, 1.15); picture(k, N, un(-720), z + 84, 2, 1.15)
    for m in (sum(b.PASS) / 2,): k.prop(M + "lantern", m, 690, z + 140, 0, 1.)        # over the plain lamp of the way to the pool
def east(k):
    x0, y0, x1, y1, z = 436, 620, 1300, 790, 176; f = frame4((x0, y0, x1, y1)); runner(k, 452, 1270, 705, z, 100); [rib(k, x, y0, y1, z, z + 160) for x in (606, 777, 985, 1232)]
    for x in (520, 880, 1110): k.prop(M + "lantern", x, 705, z + 160, 0, 1.25)
    k.lamp(880, 705, z + 122, 3200, 900, WARM); plaque(k, "213", f["n"], x1 - 575, z + 84); plaque(k, "215", f["n"], x1 - 1151, z + 84); plaque(k, "217", f["s"], 1159 - x0, z + 84); picture(k, f["n"], x1 - 690, z + 84, 9, 1.2); picture(k, f["s"], 560 - x0, z + 84, 4, 1.2); on_wall(k, M + "console", f["e"], 85, z, 1.1)
    for x in (606, 985): [k.prop(M + "sconce", x, y, z + 80, a) for y, a in ((y0 + 5, 90), (y1 - 5, 270))]
    k.prop(M + "lantern", 690, 540, 440, 0, 1.2)        # stairs to the old wing
    for x, a in ((640, 1), (740, -1)): L = [(x + a * 3.4, 616, 176 + 36), (x + a * 3.4, 428, 288 + 36)]; k.tube(L, 1.2, "walnut", 8); [k.tube([(x - a * .3, y, h - 3), (x + a * 3.2, y, h - 1)], .5, "brass", 6) for t in (.08, .5, .92) for y, h in ((616 - 188 * t, 212 + 112 * t),)]
# ---------------------------------------------------------------- the police post: staff room of the hotel, taken over at three in the morning
def post(k):
    k.prop("mi_cellars_bulkhead", -576.4, 560, 205, 180, probed=False); k.lamp(-596, 560, 205, 1800, 480, WARM); k.prop("mi_cellars_bulkhead", -676, 660, 110, 0, probed=False); k.lamp(-658, 660, 110, 1500, 420, WARM)        # the stairs were black
    """The one thing: the plan of the whole hotel on the wall, with red strings to every place where a guest is missing."""
    x0, y0, x1, y1 = -884, 90, -576, 790; z = 176; F = frame4((x0, y0, x1, y1)); W, N, S, E_ = F["w"], F["n"], F["s"], F["e"]; way = lambda f, a, c, z0, z1: [k.on(f, q, .1, h) for q, h in ((c, z0), (c, z1), (a, z1), (a, z0))]; un = lambda f: (-f[3], f[2], 0)
    def board(f, a, c, z0, z1): k.plate(f, rect(a - 1, z0 - 1, c + 1, z1 + 1), .02, .3, "felt", wall=True); k.sweep(way(f, a, c, z0, z1), [(0, 0), (0, 2.2), (-1.2, 2.8), (-3.4, 2.4), (-4, 0)], "walnut", un(f), closed=True)
    board(W, y1 - 780, y1 - 374, 210, 292); board(N, x1 + 652, x1 + 866, 214, 292)
    k.many([((-884.2, y - 12 + d - .5, 238.6), (-869.5, y - 12 + d + .5, 239.8)) for y in range(392, 745, 44) for d in (-7, 9)], "brass")        # two pegs for every gun
    k.many([((x + d - .4, 775, (236 if i % 2 else 260) - 5.6), (x + d + .4, 790.2, (236 if i % 2 else 260) - 4.6)) for i, x in enumerate(range(-846, -659, 31)) for d in (-4, 4)], "brass")
    for s, n in ((y1 - 225, "CABINS"), (y1 - 350, "BIG BELL")): k.plate(W, rect(s - 17, 253, s + 17, 263), .25, .7, "brass", wall=True); k.text(n, *k.on(W, s, 1.7, 258), 0, 18, "60 36 22 255")
    for f, a, c in (((-684, 430, 0, 1), 0, 308), ((-676, 738, 0, -1), 0, 308)): k.plate(f, rect(a + .1, z + 1.2, c - .1, z + 34.9), .1, .9, "panel_walnut", at=(0, z + 35), fit=(44, 35), wall=True)
    k.plate((-680, 430, 1, 0), rect(-4.9, z + 1.2, 4.9, z + 34.9), -.9, -.1, "walnut")        # the low wall at the stairs
    map_(k, S, 178, 276); k.prop(M + "policedesk", x1 - .4, 215, z, 180); clip(k, x1 - 23, 215, z, 46, 148, 30); k.prop("GreenChair_01", -606, 314, z, 268); k.prop(M + "files", -850, y0 + 1, z, 90); clip(k, -850, y0 + 9, z, 66, 17, 52)
    k.prop(M + "evidence", -684.6, 560, z, 180); clip(k, -694.6, 560, z, 20, 70, 30); k.prop(M + "coats", -598, 740, z, 20) if False else None
    k.sweep([(-680, 431, z + 36), (-680, 737, z + 36)], [(-5.6, 0), (5.6, 0), (6, 1), (5.4, 2.2), (-5.4, 2.2), (-6, 1)], "walnut"); k.rail([(-675.6, 702, z), (-580.4, 702, z)], "brass", 36)
    for y in (280, 600): k.prop(M + "bowl", -745, y, 376, 20, 1.3); k.lamp(-745, y, 334, 3200, 620, "255 234 206")
    loop(k, rect(x0, y0, x1, y1), 376, inset=34); rug(k, -760, 300, z, 190, 126, "rug_sea", 90)
def map_(k, f, s0, z0):
    """the plan of the hotel, painted on paper: 1 unit = 29 units of the map, north is up"""
    q = 1 / 29; T = lambda p: Polygon([(s0 - (x - 300) * q, z0 + (y - 200) * q) for x, y in p]); R_ = rect(s0 - 116, z0 - 68, s0 + 116, z0 + 68); k.plate(f, R_.buffer(1.5, join_style=2), .1, .8, "paper", wall=True); k.sweep([k.on(f, s, .1, z) for s, z in ((s0 + 116, z0 - 68), (s0 + 116, z0 + 68), (s0 - 116, z0 + 68), (s0 - 116, z0 - 68))], [(0, 0), (0, 2.4), (-1.6, 3.4), (-5, 2.6), (-6, 0)], "walnut", (-f[3], f[2], 0), closed=True)
    C = dict(jail="seamid", guard="sea", way="ochre", rebel="rose", game="canvas", free="sealight"); P = {n: v for n, v in layout.PLACES.items() if v[0] in ("hotel",) or n in ("court", "terrace")}; G = shapely.union_all([T(v[1]).buffer(1.3, join_style=2) for v in P.values()]); k.plate(f, G.intersection(R_.buffer(-2)), .8, 1., "walnut", wall=True)
    for n, v in P.items(): k.plate(f, T(v[1]).intersection(R_.buffer(-3)), 1., 1.3 if n not in ("court", "terrace") else 1.15, C.get(v[4], "canvas") if n not in ("court", "terrace") else "sealight", wall=True)
    k.plate(f, T([(-3600, -1750), (-600, -1750), (-600, -1250), (900, -1400), (900, -1750)]).buffer(0).intersection(R_.buffer(-3)), .8, 1.1, "seamid", wall=True); A = lambda x, y: (s0 - (x - 300) * q, z0 + (y - 200) * q); pins = [A(-2000, 910), A(0, -150), A(2300, -700), A(2500, 1200), A(800, 300), A(-1900, 0)]
    for s, z in pins: k.ball(*k.on(f, s, 3, z), 1.3, "coral", 8, 5); k.tube([k.on(f, s, .9, z), k.on(f, s, 2.4, z)], .25, "steel", 5)
    for (a, c), (e, g) in zip([pins[1]] * 5, [pins[0], *pins[2:]]): k.tube([k.on(f, a, 2.6, c), k.on(f, e, 2.6, g)], .22, "coral", 5)
    k.text("HOTEL MIRAGEM", *k.on(f, s0, 1.9, z0 + 59), face(f), 20, "60 36 22 255"); [k.plate(f, rect(s0 + a - 7, z0 + c - 5, s0 + a + 7, z0 + c + 5), 1.3, 1.5, "white", wall=True) for a, c in ((98, -50), (80, -56), (-96, 48))]
def passage(k):
    """staff way below: tiles, pipes under the ceiling, a bench, the board with the plan of duties nobody reads today"""
    F = frame4((-884, 90, -576, 790)); W = F["w"]
    for d, h, m, r in ((9, 148, "iron_white", 3.2), (17, 150, "copper", 1.6), (23, 150, "copper", 1.2)): k.tube([(-884 + d, 80, h), (-884 + d, 800, h)], r, m, 10)
    for y in (160, 330, 500, 660): k.box((-884.2, y - 1.5, 142), (-856, y + 1.5, 143.4), "iron"); [k.box((x - .6, y - .6, 143.2), (x + .6, y + .6, 160.1), "iron") for x in (-857.5,)]
    k.prop("painted_wooden_bench", -872, 500, 0, 0); k.prop(M + "basket", -860, 420, 0, 84); clip(k, -860, 420, 0, 34, 28, 30); k.prop(M + "basket", -858, 374, 0, 100); clip(k, -858, 374, 0, 34, 28, 30)
    s = 790 - 500; k.plate(W, rect(s - 34, 62, s + 34, 108), .05, 1.8, "oak", "walnut", wall=True); r = random.Random(3); [k.plate(W, shapely.affinity.rotate(rect(s + a - 5, h - 6.4, s + a + 5, h + 6.4), r.uniform(-5, 5)), 1.75, 1.95 + .1 * (i % 2), ("paper", "white", "sealight")[i % 3], wall=True) for i, (a, h) in enumerate(((-25, 94), (-12, 96), (2, 92), (16, 97), (27, 90), (-20, 76), (-4, 75), (11, 77), (25, 73)))]
    for y in (250, 600): k.prop(M + "lantern", -780, y, 160, 0, 1.2)
    k.lamp(-780, 425, 120, 1500, 620, "255 236 214") if False else [k.lamp(-780, y, 124, 1600, 460, "255 236 214") for y in (250, 600)]
# ---------------------------------------------------------------- the old guest floor, 1906: faded wallpaper, sheets over the furniture, a bed for an emperor who never came
ZG, TG = 288, 508; E = layout.E; TU = layout.TURN; A_ = math.radians(TU); DU, DV = (math.cos(A_), math.sin(A_)), (-math.sin(A_), math.cos(A_))
def gput(k, name, u, v, h=0, a=0, size=1., stop=None, **w):        # a = direction in the turned wing: 0 = along u
    x, y = E(u, v); k.prop(name, x, y, ZG + h, TU + a, size, **w); (k.box((x - stop[0] / 2, y - stop[1] / 2, ZG), (x + stop[0] / 2, y + stop[1] / 2, ZG + stop[2]), STOP, yaw=TU + a, solid=True) if stop else None)
def hang(k, name, u, v, size=1., rod=0, a=0):
    x, y = E(u, v); k.prop(name, x, y, TG - rod, TU + a, size); (k.cyl(x, y, TG - rod - 1, TG - 3, .6, "brass_old", 8), k.cyl(x, y, TG - 3, TG - .05, 4, "brass_old", 16, .6)) if rod else None; return x, y
def guest_floor(k):
    Nf = lambda u, v: (*E(u, v), *DU); Sf = lambda u, v: (*E(u, v), -DU[0], -DU[1])        # a wall whose free side looks to +v / to -v
    for a, c, v0, v1 in ((640, 720, -56, -46), (830, 910, -56, -46), (1020, 1100, -56, -46), (640, 720, 198, 208), (1215, 1270, 198, 208)):        # frames and the cornice over the five doors
        for f, s0, s1 in ((Nf(a, v1), 0, c - a), (Sf(c, v0), 0, c - a)):
            up = (-f[3], f[2], 0); k.sweep([k.on(f, q, 0, h) for q, h in ((s1, ZG + .1), (s1, ZG + 112), (s0, ZG + 112), (s0, ZG + .1))], [(-x, y) for x, y in CASING_(8.4)], "walnut", up); k.sweep([k.on(f, s0 - 11, 0, TG - .1), k.on(f, s1 + 11, 0, TG - .1)], CORNICE(1.1), "white", wall=True)
        m = (v0 + v1) / 2; [k.slab(Polygon([E(u, v0 - 1.55), E(u + 3.2 * d, v0 - 1.55), E(u + 3.2 * d, v1 + 1.55), E(u, v1 + 1.55)]), ZG + 1, ZG + 112, "walnut") for u, d in ((a, 1), (c, -1))]; k.slab(Polygon([E(a + 3.1, v0 - 1.55), E(c - 3.1, v0 - 1.55), E(c - 3.1, v1 + 1.55), E(a + 3.1, v1 + 1.55)]), ZG + 109, ZG + 111.95, "walnut")
    lounge(k, Nf, Sf); royal(k, Nf, Sf); linen(k, Nf, Sf); k.rail([(*E(782, 96), ZG), (*E(1202, 96), ZG)], "iron", 36, "iron", 8)
    for i, (u0, u1) in enumerate(((690, 0), (870, 0), (1050, 0))):        # three small rooms to the lake
        gput(k, M + "bed_old", u0 + 47, -243.4, 0, 90); w = (735, 875, 1075)[i]; on_wall(k, M + "curtain", Nf(600, -252), w - 600, ZG, 3.6, 1.22, tint=("255 214 200", "220 240 232", "255 236 205")[i]); u = (610, 870, 1160)[i]; hang(k, M + "bowl", (640, 870, 1120)[i], -150, 1.2, 36); k.lamp(*E((640, 870, 1120)[i], -150), TG - 82, 2000, 480, WARM)
    gput(k, "painted_wooden_cabinet", 792.4, -150, 0, 0); gput(k, "ClassicNightstand_01", 1160, -240, 0, 90); gput(k, M + "suitcase", 1240, -100, 0, 250, stop=(20, 28, 24)); gput(k, "SchoolChair_01", 800, -100, 0, 40) if False else gput(k, "Rockingchair_01", 836, -208, 0, 50)
    hang(k, M + "lantern", 640, 75, 1.5, 24); hang(k, M + "lantern", 1000, 20, 1.5, 24); k.lamp(*E(1000, 20), TG - 72, 3600, 760, WARM); f = Nf(400, -46)
    for s, n in ((170, 1), (375, 4), (565, 9), (790, 2)): picture(k, f, s, ZG + 88, n, 1.5, .2)
    runner_u(k, 600, 1240, 20, 96)
def runner_u(k, u0, u1, v, w): k.slab(Polygon([E(u0, v - w / 2), E(u1, v - w / 2), E(u1, v + w / 2), E(u0, v + w / 2)]).intersection(b.OLD.buffer(-14)), ZG + 1.05, ZG + 1.8, "rooms_runner", "sea", turn=90 - TU, at=(*E(u0, v - w / 2), 0), scale=w / 128)
def lounge(k, Nf, Sf):
    """guests played billiard here all night, the fire is still warm"""
    f = (452, 543, 0, -1); s = 543 - 330; on_wall(k, M + "fireplace", f, s, ZG, 1.1); k.box((452, 280, ZG), (466, 380, ZG + 62), STOP, solid=True); k.lamp(484, 330, ZG + 22, 260, 200, "255 150 80") if False else None
    picture(k, f, s, ZG + 96, 6, 2., .2); [k.prop("brass_vase_01", 461, 330 + d, ZG + 60.6, 0) for d in (-34,)]; k.prop("mantel_clock_01", 462, 330, ZG + 60.6, 0, 1.4); k.prop("marble_bust_01", 461, 364, ZG + 60.6, 10, .9)
    gput(k, M + "billiard", 450, 280, 0, 90); x, y = E(450, 280); k.prop(M + "billiardlamp", x, y, TG - 40, TU + 90); [(k.cyl(*E(450 + d, 280), TG - 42, TG - 2, .5, "brass", 8), k.cyl(*E(450 + d, 280), TG - 3, TG - .05, 3, "brass", 14, .5)) for d in (-24, 24)]; k.lamp(x, y, TG - 128, 2200, 460, "255 236 200")
    gput(k, "sofa_03", 490, 405, 0, 270, .94); gput(k, "sofa_03", 529, 540, 0, 180, 1.); gput(k, "coffee_table_round_01", 460, 530, 0, 20); gput(k, "brass_goblets", 464, 534, 19.3, 70, .8); rug(k, *E(455, 480), ZG, 250, 166, "rug_coral", TU + 90)
    c = hang(k, M + "chandelier", 440, 480, 1.2, 10); k.lamp(*c, TG - 92, 4800, 760, WARM); gput(k, "models/props/de_dust/hr_dust/foliage/potted_plant_03", 512, 654, 0, 40, .9)
def royal(k, Nf, Sf):
    """the bed of the emperor: kept ready for forty years"""
    gput(k, M + "canopy", 875, 685, 0, 270); rug(k, *E(800, 470), ZG, 260, 173, "rug_coral", TU); c = hang(k, M + "chandelier", 745, 440, 1.15, 8); k.lamp(*c, TG - 88, 4600, 760, WARM); gput(k, M + "ghostchair", 905, 500, 0, 190, stop=(30, 30, 36)); gput(k, M + "ghosttable", 590, 430, 0, 0, stop=(32, 58, 31)); gput(k, M + "ghosttall", 740, 676, 0, 270, stop=(28, 58, 78)); gput(k, "ornate_mirror_01", 560.6, 430, 62, 0, 1.6)
    f = (*E(940, 208), *DV); picture(k, f, 130, ZG + 92, 11, 2.1, .2); picture(k, Nf(640, 208), 180, ZG + 92, 8, 1.6, .2); gput(k, "ClassicNightstand_01", 800, 678, 0, 270); gput(k, "brass_candleholders", 800, 680, 28.1, 270, .6)
def linen(k, Nf, Sf):
    """the linen room: everything folded, one chute down to the laundry"""
    Q = lambda a, c, d, e: Polygon([E(a, c), E(d, c), E(d, e), E(a, e)]); p = Q(970, 590, 1054, 674).difference(Q(980, 600, 1044, 664)).difference(Q(970, 580, 1054, 602)); k.slab(p, ZG + 1, ZG + 30, "planks_white"); k.slab(p.buffer(1, join_style=2), ZG + 30, ZG + 32, "walnut")
    for u in (1010, 1108): gput(k, M + "linenshelf", u, 209.1, 0, 90, stop=None); x, y = E(u, 218); k.box((x - 46, y - 9, ZG), (x + 46, y + 9, ZG + 84), STOP, yaw=TU, solid=True)
    for u, v, a in ((975, 420, 10), (980, 470, -14), (1150, 560, 40)): gput(k, M + "basket", u, v, 0, a, stop=(28, 36, 30))
    c = hang(k, M + "bowl", 1090, 440, 1.4, 30); k.lamp(*c, TG - 78, 3600, 640, WARM)
def jambs(k):
    """walnut lining in the doorways of the cells, in front of and behind the slot where the leaf slides (before: a white strip of wall at both sides of every door)"""
    for n, c in enumerate(k.gray.CELL):
        x0, y0, x1, y1 = c["p"].bounds; x0, x1 = x0 + 1, x1 - 1; a, b = next((p.bounds[1] + 1, p.bounds[3] - 1) for p, lo, hi in k.gray.OPEN if lo == c["z0"] and abs(p.bounds[0] - x0) < 1.5 and p.bounds[1] < y0 and p.bounds[3] > y1)
        for lo, hi in ((a - 1.55, y0 - .15), (y1 + .15, b + 1.55)):
            for u, v in ((x0, x0 + 1.7), (x1 - 1.7, x1)): k.box((u, lo, c["z0"] + 1), (v, hi, c["z1"] - .05), "walnut")
            k.box((x0 + 1.7, lo, c["z1"] - 1.7), (x1 - 1.7, hi, c["z1"] - .05), "walnut")
def build(k):
    for n in ROOMS: guest_room(k, n); globals()["g" + n](k, Room(k, n))
    jambs(k); shut(k); corridor(k, 0); corridor(k, 176); east(k); post(k); passage(k); guest_floor(k)
