"""The test room for the look of the hotel: one corner of the foyer with the reception, finished, so that everything else can be measured by it.
    bash projects/jb_hotel_cs2/design/room.sh [good|fast]        then: map_workshop jail_sky_games hotel_look
The story of the room: late afternoon, a guest is checking in (bags on the floor, the book is open), two others left in the middle of a game of chess."""
import json, os, sys
D = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [D, os.path.join(D, "..", "..", "sky_islands", "games")]
import common; from common import *; from dress import *
common.HERE = D; g = Game("hotel_look", "materials/skybox/sky_cbble_sunset.vmat"); g.skylight = "2.4"; LIB = json.load(open(os.path.join(D, "library.json")))
W, L, TOP = 640, 512, 256; PARQUET = "materials/cbble/wood/wood_floor_3.vmat"; RUNNER = "models/de_cbble/interior_architecture/carpet_runner/carpet_runner.vmat"
def put_(name, x, y, z=0, yaw=0, size=1., solid=None, color="255 255 255", tilt=(0, 0)):
    """furniture: a short name of our library (library.json) or the path of a model of Valve"""
    q = LIB.get(name); k = g.prop(q["model"] if q else f"models/{name}.vmdl", (x, y, z), yaw, size, tilt, color)
    if (q and q["hulls"]) if solid is None else solid: setp(g.E, g.E[k], "solid", 6)
def slab(lo, hi, mat, w, h, turn=False, shift=(0, 0), physics="convex_single"):        # floors and carpets: texture from above
    u, v = ((0, 1, 0, -shift[1]), (1, 0, 0, -shift[0])) if turn else ((1, 0, 0, -shift[0]), (0, -1, 0, shift[1])); g.b.link(g.b.mesh([(n, p, 0, (u, v, w, h)) if abs(n[2]) else (n, p, 0) for n, p, _ in box(lo, hi)], [mat], physics))
# ---- the shell
NORTH, EAST, SOUTH, WEST = (W, L, -1, 0), (W, 0, 0, 1), (0, 0, 1, 0), (0, L, 0, -1); WIN = [(W - x - 42, W - x + 42, 66, 198) for x in (480, 190)]; DOOR = (78, 146, 0, 112)
wall(g, NORTH, W, TOP, WIN); wall(g, EAST, L, TOP, [DOOR]); wall(g, SOUTH, W, TOP); wall(g, WEST, L, TOP)
for a, b, lo, hi in WIN: window(g, NORTH, a, b, lo, hi, None)
frame(g, EAST, *DOOR)
for x in (-16, W): [g.block((x, y, -16), (x + 16, y + 16, TOP + 16), PLASTER) for y in (-16, L)]
slab((0, 0, -16), (320, L, 0), H("marble"), 128, 128); slab((320, 0, -16), (W, L, 0), PARQUET, 128, 128); slab((W, 64, -16), (W + 90, 160, 0), PARQUET, 128, 128); block(g, (318.6, 0, -.3), (321.4, L, .3), BRASS, None, bevel=.2)
for d, w in ((17, 3.2), (23, 1)):        # two dark strips follow the walls, as in old houses (seen in de_palais)
    for lo, hi in (((324, d, -.2), (W - d, d + w, .3)), ((324, L - d - w, -.2), (W - d, L - d, .3)), ((W - d - w, d + w, -.2), (W - d, L - d - w, .3))): block(g, lo, hi, "materials/hotel/h_walnut.vmat", None, bevel=.05)
slab((-16, -16, TOP), (W + 16, L + 16, TOP + 16), PLASTER, 128, 128)
# a closed shell around it: the walls are made of pieces, and the sun shines through the joints (a bright line above the door)
for lo, hi in (((W + 16, -32, -16), (W + 40, L + 32, TOP + 16)), ((-32, -32, -16), (W + 16, -16, TOP + 16)), ((-32, -16, -16), (-16, L + 32, TOP + 16)), ((-16, L + 16, 210), (W + 16, L + 32, TOP + 16)), ((-16, L + 16, -16), (W + 16, L + 32, 62))): g.block(lo, hi, PLASTER)
for x in (160, 480):        # beams
    block(g, (x - 9, 0, TOP - 12), (x + 9, L, TOP + 2), TRIM, "cream", bevel=1.2, grain=1)
    for s in (-1, 1): sweep(g, (x + s * 9, 0, 0, 1) if s < 0 else (x + 9, L, 0, -1), 0, L, [(0, TOP - 6), (.8, TOP - 5.6), *[(.9 + 4 * (1 - math.cos(math.radians(a))), TOP - 5 + 4 * math.sin(math.radians(a))) for a in range(0, 91, 18)], (5.6, TOP - .6), (5.6, TOP), (0, TOP)][:-1] + [(0, TOP)], row="cream", ends=(0, 0), start=6)
for f, l in ((NORTH, W), (SOUTH, W), (WEST, L)): grime(g, f, 0, l)
for a, b in ((0, 78), (146, L)): grime(g, EAST, a, b)
# ---- carpets
slab((214, 78, .05), (W + 20, 146, .8), RUNNER, 68, 34, True, (0, 78), "none"); R = (376, 262); slab((*R, .05), (R[0] + 192, R[1] + 128, .9), H("rug"), 192, 128, False, (R[0], R[1] + 128), "none")
# ---- reception
DY = 250; put_("h_desk", 88, DY); put_("h_keyrack", .6, DY, 76); g.text("ROOM KEYS", (11.9, DY, 76 + 69.6), 0, .05, "214 176 102 255", size=40); put_("h_lamp_desk", 92, DY - 62, 46.4, 12); put_("h_ledger", 91, DY + 4, 46.4, 4); put_("h_bell", 99, DY - 22, 46.4); put_("generic/retro_phone_01/retro_phone_01", 88, DY + 58, 46.4, 168)
put_("brass_vase_01", 87, DY + 78, 46.4, 30, .8); put_("h_sconce", .3, DY - 104, 138); put_("h_sconce", .3, DY + 104, 138); put_("vintage_telephone_wall_clock", 4, 74, 80, 0, 1.1)
# ---- windows, curtains, heat
for x in (480, 190):
    for side, n in ((-1, "left"), (1, "right")): put_(f"de_cbble/cbble_curtains/cbble_curtain_long/cbble_curtain_long_{n}", x + side * 53, L - 1, .5, 270, 1.27, color="112 34 36")
    put_("de_cbble/cbble_curtains/cbble_curtain_long/cbble_curtain_long_rod_small", x, L - 1, .5, 270, 1.27); put_("h_radiator", x, L - 2, 0, 270)
put_("vintage_grandfather_clock_01", 334, L - 11.5, 0, 269, 1.08)
# ---- seats
cx, cy = R[0] + 96, R[1] + 64; put_("Sofa_01", cx - 6, cy - 62, 0, 91, 1.12); put_("coffee_table_round_01", cx, cy + 2, .9, 20, .92); put_("ArmChair_01", cx - 62, cy + 40, .5, -28, 1.08); put_("ArmChair_01", cx + 66, cy + 34, .5, 197, 1.08); put_("chess_set", cx - 2, cy + 3, 18.7, 62); put_("brass_goblets", cx + 13, cy - 11, 18.7, 15, .55)
put_("Ottoman_01", cx + 84, cy - 48, 0, 24, .9); put_("generic/book_kit_01/book_open_01", cx + 84, cy - 48, 22.3, 41, .8)
put_("h_planter", 602, 474, 0, 20, 1.15); put_("pachira_aquatica_01", 602, 474, 16.2, 75, 1.95); put_("potted_plant_02", 30, 484, 0, 40, 1.35)
# ---- wall behind the sofa side, next to the door
put_("ClassicConsole_01", 400, 14, 0, 90); put_("ornate_mirror_01", 400, 1.5, 76, 90, 2.5); put_("marble_bust_01", 384, 14, 37.4, 74, .95); put_("brass_candleholders", 418, 13, 37.4, 84, .62); put_("h_sconce", 346, .3, 132, 90); put_("h_sconce", 454, .3, 132, 90)
put_("fancy_picture_frame_01", 200, 1.2, 104, 90, 2.9); put_("fancy_picture_frame_02", 128, 2.6, 101, 90, 1.5); put_("de_inferno/inferno_paintings_01/inferno_painting_02", 274, .4, 127, 90)
put_("GothicCommode_01", W - 14, 226, 0, 180, .84); put_("mantel_clock_01", W - 14, 220, 40.2, 176, 1.5); put_("antique_ceramic_vase_01", W - 13, 240, 40.2, 10, .9); put_("de_inferno/inferno_paintings_01/inferno_painting_05", W - .4, 300, 128, 180)
put_("vintage_suitcase", 158, 172, 0, 96); put_("dining_chair_02", 40, 30, 0, 52)
# the door, half open on one side
put_("h_door", W + 5, 78.2, .3, 0); put_("h_door", W + 5, 145.8, .3, 180)
put_("Chandelier_01", 320, 256, TOP - 31.4 * 2.1, 14, 2.1); put_("de_cbble/interior_architecture/ceiling_arches/expo_ceiling_rosette", 320, 256, TOP + .1, 0, .8)
# ---- light: the sun does the work, lamps only warm the corners
WARM = "255 230 200"
for p, lm, r in (((320, 256, 180), 1700, 900), ((99, DY - 62, 55), 260, 220), ((20, DY - 104, 150), 220, 420), ((20, DY + 104, 150), 220, 420), ((346, 20, 144), 220, 420), ((454, 20, 144), 220, 420)): g.lamp(p, lm, r, WARM)
g.b.probe((-2, -2, -2), (W + 2, L + 2, TOP + 2), 32); g.b.cubemap((320, 200, 90), (-20, -20, -8), (W + 20, L + 20, TOP + 8), 2)
for x in (480, 190): g.block((x - 42, L + 14, 66), (x + 42, L + 16, 198), "materials/tools/toolsplayerclip.vmat")
T = [(240 + 40 * i, 180 + 40 * j, 4, 180) for i in range(3) for j in range(3)]; CT = [(230 + 40 * i, 380 + 34 * j, 4, 200) for i in range(3) for j in range(2)]
g.finish({}, T, CT, moon=dict(brightness="9", color="255 212 160", skyintensity="4"), sun=(33, 248))
