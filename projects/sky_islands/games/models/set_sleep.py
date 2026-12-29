"""The hall where the angels sleep (armory of District 1, João 2026-12-29). Beds stand with the head at a wall: origin = floor at the wall, +x = to the foot. The sleepers have the same origin, their mattress is at 44."""
from kit import *
SKIN = "cream"; UP = (180, -90, 0)        # UP: a feather that lies flat, its tip looks to +x, its front looks up

@model("bed", "sleep", note="bed of an angel: marble, gold, a fan of feathers at the head, a hook for the halo", budget=9000)
def bed(k):
    k.box((88, 0, 17), (164, 88, 18), "marble", bevel=3); k.box((88, 0, 27.6), (167, 91, 3), "gold", bevel=1); k.pillow((90, 0, 36), (158, 84, 17), "cloud", square=.2, n=32); k.pillow((26, 0, 48), (30, 62, 13), "snow", turn=(0, 14, 0), square=.4, n=24)
    for x in (14, 162):
        for s in (-1, 1): k.lathe([(5, 0), (6.4, 3), (4, 7), (5.6, 14), (5.6, 30), (3.4, 34), (4.8, 38), (0, 43 if x > 99 else 52)], "gold", 12, at=(x, s * 42, 0))
    k.box((5, 0, 44), (5, 92, 72), "marble", bevel=2)
    for i in range(9):
        a = -76 + 19 * i; k.feather((8.4 + .35 * (i % 2), 0, 58), 44 - abs(a) * .1, 14, "cream", "gold", turn=(a, 0, 0), bend=.04, sweep=0, fine=1)
    k.lathe([(9, 0), (9, 2), (5, 5), (0, 6)], "gold", 20, at=(8.5, 0, 60), turn=(0, 90, 0)); k.scroll((172, -13, 13), 13, "gold", turn=(0, 0, 90)); k.scroll((172, 13, 13), 13, "gold", turn=(0, 0, 90), side=-1)
    k.hull_box((88, 0, 22), (168, 92, 44)); k.hull_box((5, 0, 50), (8, 92, 100))

def halo(k): k.ring((15, 0, 100), 13, 1.3, "glow:warm", 36, 6, turn=(0, 78, 0))
def head(k, x, y, z, face="up", hair="honey", way=0):
    """a head on the pillow. face = up or down, way = so far it is turned to the side"""
    def make():
        k.ball((0, 0, 0), 7.2, SKIN, 22, 12, size=(1.14, .92, .96)); k.pillow((-2.4, 0, -1.6 if face == "up" else 2.2), (15.5, 15.6, 13.5), hair, square=.9, n=20)
        for i in range(11):        # locks on the pillow
            a = math.radians(98 + 16.4 * i); l = k.R.uniform(9, 15); c, s = math.cos(a), math.sin(a); k.tube(curve([(c * 5, s * 5.4, 0), (c * 9, s * 9, -1.5), (c * (8 + l * .5), s * (8 + l * .5) + 2, -4.2), (c * (7 + l), s * (7 + l), -4.6)], 7), [2.5, 2.8, 2.7, 2.5, 2.1, 1.6, 1, .4], hair, 6)
        if face == "up":
            k.lathe([(1.2, 0), (.8, 1.6), (.3, 2.4)], SKIN, 6, at=(1.2, 0, 6.2), turn=(0, -12, 0)); k.tube([(4.6, -1.5, 5.7), (4.8, 0, 6), (4.6, 1.5, 5.7)], .3, "stone", 5)
            for s in (-1, 1): k.tube([(-.6, s * 1.5, 6.6), (.3, s * 2.8, 6.4), (-.6, s * 4.1, 5.5)], .36, "honey", 5)
    for p in k.group(make): p.turn(way, 0, 0).move(x, y, z)
    k.tube([(x + 3, y, z - 2), (x + 9, y * .6, z - 5), (x + 15, y * .3, z - 7)], [3.9, 3.8, 5], SKIN, 12)
def robe(k, rows, cloth="marble", trim="gold"):
    """lying body along +x. rows = (x, middle y, middle z, half width, half height)"""
    N = 40; ring = lambda x, y, z, a, b, w: [(x + (1.4 * math.cos(9 * t) if w > .1 else 0), y + a * (1 + w * math.cos(9 * t)) * math.cos(t), z + b * (1 + w * math.cos(9 * t)) * math.sin(t)) for t in [2 * math.pi * i / N for i in range(N)]]
    R = [ring(*q, .015 + .14 * i / len(rows)) for i, q in enumerate(rows)]; k.loft(R, cloth); k.tube([Vector(p) + Vector((-.6, 0, 0)) for p in R[-1]], 1.1, trim, 5, closed=True)
def blanket(k, rows, mat="cream", tip="gold", count=7, wide=17, long=46, reach=72):
    """feathers like the tiles of a roof over a lying body, the last row has golden tips"""
    for r, (x, y, z, a, b) in enumerate(rows):
        for i in range(count + r % 2):
            u = reach - 5 * (r % 2); t = -u + 2 * u * i / (count - 1 + r % 2); m = math.radians(t); last = r == 0
            for p in k.group(lambda: k.feather((0, 0, 0), long * (1.12 if last else 1), wide, mat if r % 2 == 0 else "cloud", tip if last else None, turn=UP, bend=.14, sweep=.03, thick=1.6, fine=1)): p.turn(0, 2.5, 0).turn(-t, 0, 0).move(x + .3 * (i % 2), y + a * math.sin(m), z + b * math.cos(m) + .22 * (i % 2))
def spread(k, x, y, z, side, size, down=10, mat="cream", back=0):
    """an open wing that lies flat beside the sleeper"""
    return k.wing((x, y, z), size, mat, side, turn=(-side * down, -90, back), count=10)

@model("angel_sleep_a", "sleep", note="sleeps on the back, one wing is the blanket, the other one hangs over the edge", budget=16000)
def angel_sleep_a(k):
    B = [(40, 0, 49, 7, 5), (46, 0, 50, 15, 7), (56, 0, 51, 17, 8.6), (74, 0, 50.5, 13, 8), (92, 1, 51, 15, 8.6), (118, 3, 50.5, 12.5, 7.6), (146, 4, 49.5, 14, 6.4)]; robe(k, B); head(k, 29, 0, 60, "up", "honey", 14); halo(k)
    blanket(k, [(x, y, 49, 19, 12.5 + .5 * i) for i, (x, y) in enumerate(((108, 3), (90, 1), (72, 0), (57, 0)))], count=8, wide=21, long=48, reach=80); spread(k, 52, 17, 56, 1, 66, 9)
    k.tube(curve([(50, -15, 52), (60, -26, 53), (70, -20, 63), (75, -6, 67.5)], 10), [4.2, 4.3, 4.4, 4.3, 4.2, 4.1, 4, 4.2, 4.6, 4.9, 5], "marble", 12); k.ball((77, -2, 68.6), 2.9, SKIN, 10, 6, size=(1, 1.5, .7)); [k.tube([(150 - 2 * i, 4 + s * 5, 49), (158 - i, 4 + s * 6, 52 + i)], [2.6, 2], SKIN, 8) for i, s in enumerate((-1, 1))]

@model("angel_sleep_b", "sleep", note="curled up in both wings, only hair and feet look out", budget=18000)
def angel_sleep_b(k):
    k.pillow((84, 0, 51), (88, 44, 22), "cloud", square=.8, n=28); head(k, 28, 3, 60, "up", "bark", -30); halo(k)
    for q, rows in ((1, [(100, 0, 49, 22, 14), (84, 0, 49, 26, 17), (68, 0, 49, 27.5, 18.5), (53, 0, 49, 26, 18.5), (42, 0, 49, 20, 15)]),): blanket(k, rows, "cream", "gold", 9, 21.5, 45, 80)
    [k.tube([(134, 2 + s * 5, 48), (146 + 2 * s, 2 + s * 6, 48.6), (149 + 2 * s, 2 + s * 6, 52)], [2.8, 2.5, 1.9], SKIN, 8) for s in (-1, 1)]

@model("angel_sleep_c", "sleep", note="fell onto the bed like a star, face down, both wings open", budget=18000)
def angel_sleep_c(k):
    B = [(40, 0, 49, 7, 5), (46, 0, 50, 15, 6.6), (56, 0, 51, 17, 8), (74, 0, 50.5, 13, 7.4), (92, -1, 51, 15, 9), (118, -4, 50, 13, 7.4), (150, -6, 49.4, 16, 6)]; robe(k, B, "marble"); head(k, 30, 2, 58, "down", "sun"); halo(k)
    for s in (-1, 1):
        spread(k, 57, s * 7, 59, s, 74, 13); k.tube(curve([(50, s * 14, 51), (44, s * 27, 51), (32, s * 37, 52), (20, s * 40, 51)], 9), [4.4, 4.4, 4.4, 4.3, 4.2, 4.3, 4.6, 4.8, 5, 5], "marble", 12); k.ball((17, s * 40.4, 51), 3, SKIN, 10, 6, size=(1.4, 1, .7)); k.tube([(148, -6 + s * 6, 48.6), (163, -6 + s * 9, 47.6)], [2.6, 2], SKIN, 8)
    k.tube([(68, -3, 58.8), (69, 0, 59.2), (68, 3, 58.8)], 1.2, "gold", 6)

@model("bed_fallen", "sleep", note="goes onto the thirteenth bed: nobody there, black feathers and a broken halo", budget=6000)
def bed_fallen(k):
    R = k.R
    for i in range(17): k.feather((R.uniform(34, 140), R.uniform(-30, 30), 45.6 + .5 * i), R.uniform(22, 34), 9, "ink" if i % 3 else "night", None, "ash", turn=(180, -90, R.uniform(0, 360)), bend=.1, fine=1)
    k.tube([(92 + 14 * math.cos(a), -4 + 14 * math.sin(a), 56 + 1.6 * math.sin(2 * a)) for a in [math.radians(20 + 13 * i) for i in range(21)]], 1.4, "ash", 6); k.tube([(118 + 14 * math.cos(a), 14 + 14 * math.sin(a), 55.6) for a in [math.radians(200 + 11 * i) for i in range(6)]], 1.4, "ash", 6)

@model("angel_sword", "sleep", note="sword of an angel, as long as three players. Hangs with the point down, origin = middle of the back", budget=5000, sharp=30)
def angel_sword(k):
    k.loft([[(-1.2, 0, 42), (3, -11, 42), (5, 0, 42), (3, 11, 42)], [(-1.2, 0, 20), (3, -8.6, 20), (5, 0, 20), (3, 8.6, 20)], [(-1.2, 0, -84), (3, -7.4, -84), (4.8, 0, -84), (3, 7.4, -84)], [(2, 0, -110)]], "snow"); k.loft([[(4.6, -1.5, 40), (6, 0, 40), (4.6, 1.5, 40)], [(4.4, -1.1, -76), (5.6, 0, -76), (4.4, 1.1, -76)]], "glow:warm")
    for s in (-1, 1): k.wing((-1, s * 2, 44), 40, "gold", s, turn=(-s * 34, 0, 0), count=7, tip=None, shaft="cream", down="cream")
    k.lathe([(5, 0), (6, 3), (3.2, 6), (3.6, 32), (3, 34), (6, 38), (6.6, 43), (4, 48), (0, 49)], "gold", 14, at=(3, 0, 44)); k.ball((8.4, 0, 46), 4.4, "gem:sky", 14, 8, size=(.7, 1, 1)); k.ball((9, 0, 87), 2.6, "gem:sun", 10, 6)
    [k.ring((3, 0, 53 + 5 * i), 3.5, .7, "wine", 14, 5) for i in range(5)]
