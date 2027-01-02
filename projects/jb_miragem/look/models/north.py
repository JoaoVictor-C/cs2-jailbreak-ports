"""Own models of the north: what hangs, turns or stands around in fair and circus. +x = front, z = 0 the floor (gondola: 0 = its pin)"""
import math
from kit import *
@model("north_gondola", budget=2600)
def gondola(k):
    """hangs from its pin: two arms, a round basket with a door line, a striped hood"""
    k.cyl((0, -40, 0), 4, 80, "brass", 10, turn=(-90, 0, 0)); [k.tube([(0, y, 0), (0, y * .9, -24), (0, y * .9, -50)], 2.4, "iron_white", 8) for y in (-37, 37)]; k.cyl((0, 0, -34), 3, 14, "brass", 8)
    for i in range(12): a = 2 * math.pi * i / 12; b = a + math.pi / 6; r = 52; k.loft([[(0, 0, -20), (r * math.cos(a), r * math.sin(a), -44), (r * math.cos(b), r * math.sin(b), -44)], [(0, 0, -23), (r * math.cos(a), r * math.sin(a), -48), (r * math.cos(b), r * math.sin(b), -48)]], "coral" if i % 2 else "ivory")
    k.ring((0, 0, -47), 52, 2.2, "gilded", 24, 6); [k.cyl((40 * math.cos(a), 40 * math.sin(a), -94), 1.6, 50, "iron_white", 8) for a in [math.pi / 4 + math.pi / 2 * i for i in range(4)]]
    k.lathe([(30, 0), (38, 4), (44, 16), (46, 36), (47, 37), (47, 40), (41, 40), (40, 36), (38, 16), (30, 8)], "seamid", 24, (0, 0, -130)); k.ring((0, 0, -90), 45, 2.4, "ivory", 24, 6); k.cyl((0, 0, -131.5), 28, 12, "walnut", 20)
@model("north_booth", budget=3600)
def booth(k):
    """a booth of the fair, shut for the night: counter, two shutters, striped awning, a board on top"""
    k.box((-6, 0, 6), (84, 150, 12), "walnut_dark", bevel=1); k.box((-6, 0, 30), (78, 144, 40), "panel_sea", bevel=.6); k.box((0, 0, 53), (98, 156, 6), "walnut", bevel=1.5); k.box((-10, 0, 100), (64, 136, 92), "planks_sea"); k.box((-4, 0, 149), (88, 152, 8), "ivory", bevel=1)
    for y in (-34, 34): k.box((23, y, 99), (3, 62, 80), "ivory", bevel=.6); [k.box((25, y, 68 + 12.5 * i), (2.4, 54, 7), "seamid", bevel=.4) for i in range(6)]
    k.box((26, 0, 92), (3, 6, 5), "brass", bevel=.6); [k.box((28, y, 104), (7, 7, 97), "ivory", bevel=1) for y in (-71, 71)]
    for i in range(12): y = -78 + 13 * i; k.loft([[(32, y, 146), (32, y + 13, 146), (78, y + 13, 120), (78, y, 120)], [(32, y, 143.5), (32, y + 13, 143.5), (77, y + 13, 117.5), (77, y, 117.5)]], "coral" if i % 2 else "ivory"); k.cyl((78.3, y + 6.5, 119.5), 6.4, 1.2, "coral" if i % 2 else "ivory", 12, turn=(0, 90, 0))
    for y in (-71, 71): k.tube([(31, y, 118), (76, y, 121)], 1.4, "iron", 6)
    k.box((30, 0, 170), (5, 130, 36), "coral", bevel=1.5); k.box((33, 0, 170), (3, 118, 25), "ivory", bevel=.5); [k.ball((34, -60 + 15 * i, 187.5), 2.6, "lit", 8, 6) for i in range(9)]; [k.box((22, y, 168), (14, 5, 30), "walnut") for y in (-50, 50)]
    k.hull_box((-4, 0, 76), (96, 152, 152))
@model("north_wagon", budget=5200)
def wagon(k):
    """a wagon of the circus: carved box, round roof, four spoked wheels, steps folded up"""
    k.box((0, 0, 40), (170, 62, 8), "walnut_dark", bevel=1); k.box((0, 0, 86), (164, 70, 86), "coral", bevel=1.5); k.loft([[(x, 42 * math.cos(math.pi * i / 10), 127 + 20 * math.sin(math.pi * i / 10)) for i in range(11)] for x in (-92, 92)], "seamid")
    for s in (-1, 1):
        k.box((0, s * 36, 46), (170, 4, 7), "gilded", bevel=1); k.box((0, s * 36, 126), (170, 4, 7), "gilded", bevel=1); [k.box((x, s * 36, 86), (7, 4, 76), "gilded", bevel=1) for x in (-81, -28, 28, 81)]; k.box((0, s * 35.5, 86), (48, 3, 58), "ivory"); [k.cyl((x, s * 35, 86), 17, 2.5, "ivory", 20, turn=(-90 * s, 0, 0)) for x in (-54, 54)]; [k.cyl((x, s * 37, 86), 9, 2, "gilded", 8, turn=(-90 * s, 0, 0)) for x in (-54, 54)]
        for x in (-56, 56):
            k.ring((x, s * 37, 24), 21, 3, "walnut_dark", 24, 6, turn=(90, 0, 0)); k.cyl((x, s * 32, 24), 5, 9, "gilded", 12, turn=(-90 * s, 0, 0)); [k.tube([(x, s * 37, 24), (x + 20 * math.cos(a), s * 37, 24 + 20 * math.sin(a))], 1.5, "ochre", 6) for a in [math.pi * i / 4 for i in range(8)]]
    [k.cyl((x, -34, 24), 2.6, 68, "iron", 8, turn=(-90, 0, 0)) for x in (-56, 56)]; [k.box((x, y, 31), (10, 6, 14), "walnut_dark") for x in (-56, 56) for y in (-20, 20)]; k.box((84, 0, 88), (4, 34, 74), "walnut", bevel=.6); k.ball((87, 12, 86), 2, "brass", 8, 6); k.tube([(80, 0, 38), (126, 0, 20), (142, 0, 4)], 2.6, "walnut_dark", 8); k.ring((142, 0, 3.2), 5, 1.4, "iron", 12, 6)
    k.hull_box((0, 0, 74), (176, 80, 148))
@model("north_carousel", budget=20000, sharp=35)
def carousel(k):
    """r = 150, 330 high: a deck, a mirrored drum, ten horses on brass poles, a striped hat with scallops and bulbs"""
    k.cyl((0, 0, 0), 152, 14, "walnut", 40, bevel=2); k.ring((0, 0, 12), 152, 3, "gilded", 40, 6); k.lathe([(40, 0), (40, 12), (34, 16), (34, 170), (46, 180), (46, 190)], "ivory", 20, (0, 0, 13)); [k.box((35 * math.cos(a), 35 * math.sin(a), 110), (3, 15, 100), "mirror", turn=(0, 0, math.degrees(a))) for a in [2 * math.pi * i / 10 for i in range(10)]]
    for i in range(20):
        a, b = 2 * math.pi * i / 20, 2 * math.pi * (i + 1) / 20; P = lambda r, z, t: (r * math.cos(t), r * math.sin(t), z); c = "coral" if i % 2 else "ivory"; R = [(160, 206), (110, 236), (60, 268), (16, 306)]; k.loft([[P(r, z, a), P(r, z, b), P(r - 2, z - 5, b), P(r - 2, z - 5, a)] for r, z in R], c); k.loft([[P(r, z, a), P(r, z, b), P(r, z - 26, b), P(r, z - 34, (a + b) / 2), P(r, z - 26, a)] for r, z in ((161, 207), (158, 207))], "ochre" if i % 2 else "seamid"); k.ball(P(163, 207, a), 3, "lit", 8, 5)
    k.cyl((0, 0, 198), 156, 4, "ivory", 40); k.lathe([(18, 0), (18, 8), (10, 12), (14, 22), (6, 34), (2, 40), (0, 64)], "gilded", 14, (0, 0, 302))
    for i in range(10):
        a = 2 * math.pi * i / 10; r = 112 if i % 2 else 88; z = 62 + 9 * (i % 3); col = ("ivory", "seamid", "porcelain", "ochre", "rose")[i % 5]; n = len(k.parts); k.tube([(0, 0, 13 - z), (0, 0, 200 - z)], 1.5, "brass", 8); k.ball((0, 0, 0), 11, col, 12, 8, size=(1.9, .8, .95)); k.tube([(14, 0, 3), (22, 0, 14), (26, 0, 24)], [7.5, 5.5, 4.2], col, 8); k.ball((31, 0, 24), 4.6, col, 10, 6, turn=(0, 30, 0), size=(1.8, .8, .9)); k.tube([(13, 0, 12), (18, 0, 22), (23, 0, 30)], [1.5, 2.6, 1.6], "walnut", 6); k.tube([(-19, 0, 3), (-28, 0, 0), (-30, 0, -12)], [2, 3, 1], "walnut", 6); k.ball((0, 0, 8.2), 7, "velvet_coral", 10, 6, size=(1.2, 1.05, .5))
        for x, y, p in ((12, 5, 9), (12, -5, 14), (-13, 5, -10), (-13, -5, -4)): k.tube([(x, y, -4), (x + p * .7, y, -15), (x + p * .2, y, -26)], [3.6, 2.2, 1.9], col, 6)
        for p in k.parts[n:]: p.turn(z=90).move(r, 0, z).turn(z=math.degrees(a))
    k.lathe([(155, 0), (155, 212)], "walnut") if False else None; k.hull_cyl((0, 0, 0), 152, 200)
