"""The desk of the guards (João, 2026-12-29: "it looks kinda bad"): an open book of rules, held by two wings with a halo. The writing comes from heaven.desk."""
from kit import *
from desk_shape import *

@model("desk", note="guard desk: book of rules on a stand with wings, the written pages are made by heaven.desk", budget=9000)
def desk(k):
    # foot and stem
    k.lathe([(16.5, 0), (17, .6), (17, 2.2), (16.2, 3), (13.4, 3.2), (13, 3.8), (13, 5), (12.2, 5.8), (8, 6.6), (5.4, 9), (4.6, 12)], "marble", 32); k.ring((0, 0, 3.3), 14.6, .7, "gold", 36, 6); k.ring((0, 0, 11.6), 4.9, .8, "gold", 24, 6)
    k.fluted((0, 0, 11.8), 4.3, 16.4, "marble", 12, .13, .84); k.lathe([(3.7, 27.4), (4.7, 28), (4.7, 29), (3.9, 29.6), (4.6, 31.4), (7.4, 33.4), (7.6, 34.4), (5, 35.4)], "gold", 24)
    for i in range(8): a = 45 * i + 22.5; k.feather((3.6 * math.cos(math.radians(a)), 3.6 * math.sin(math.radians(a)), 12.2), 9, 4, "gold", None, "gold", turn=(0, 7, a), bend=-.16, sweep=0, fine=0)
    # wings behind the book, a halo over it
    for s in (-1, 1): k.wing((-9, s * 5, 31), 31, "cloud", s, turn=(s * -12, -16, 0), count=9)
    k.ring((-19, 0, 54), 7, .7, "glow:warm", 32, 6, turn=(0, 6, 0))        # so low that it does not cover the board of the game
    # the leaning part: x = down the page, y = to the right of the reader, z = out of the page
    def lean():
        k.box((0, 0, -4.1), (28, 40, 2.4), "marble", .9); k.box((0, 0, -2.4), (25, 37, 1.4), "gold", .4)
        k.box((0, 0, -1.05), (LONG + 2.6, 2 * HALF + 2.8, 1.5), "night", .5)
        for x in (-1, 1):
            for y in (-1, 1): k.box((x * (LONG / 2 - .9), y * (HALF - .9), -1.05), (4.8, 4.8, 1.9), "gold", .5)
        for s in (-1, 1):
            U = [max(.12, u) for u in across()]
            for j, (low, high, grow, m) in enumerate(((-.35, .12, 0, "paper"),)):
                ring = lambda x: [(x, s * (u + grow), page(u) - high) for u in U] + [(x, s * (HALF + grow), low), (x, s * .12, low)]
                k.loft([ring(-LONG / 2), ring(LONG / 2)], m)
        k.box((LONG / 2 + 2.6, 0, -1.2), (1.8, 33, 2.8), "gold", .6)
        for s in (-1, 1): k.scroll((LONG / 2 + 2.6, s * 16.4, -1.4), 6.4, "gold", turn=(-90 * s, 0, 90 - 90 * s) if 0 else (0, 0, 90 * s), r=.12)
        k.tube([(LONG / 2 - 6, .5, page(0) + 1.6), (LONG / 2 + 1, .5, page(0) + 1.5), (LONG / 2 + 3.9, .7, .4), (LONG / 2 + 5, 1, -4)], [.5, .7, .8, .9], "wine", 4)
        k.lathe([(2.6, -3.4), (3.2, -2.6), (3.2, 1.2), (2.2, 2.2), (2.2, 3), (2.7, 3.4), (1.4, 3.4)], "gold", 18, at=(-6, HALF + 5.4, 0)); k.box((-6, HALF + 1.6, -3), (3.4, 9, 1.2), "gold", .4)
    for p in k.group(lean): p.turn(0, LEAN, 0).move(0, 0, MIDDLE)
    a = math.radians(LEAN); k.feather((-6 * math.cos(a) + 2.4 * math.sin(a), HALF + 5.4, 42 + 6 * math.sin(a) + 1.6), 25, 6.6, "cream", "sky", "gold", turn=(-12, -14, 24), bend=.16, sweep=.2, fine=2)
    k.hull_cyl((0, 0, 0), 16, 6); k.hull_cyl((0, 0, 6), 6, 30); k.hull_box((0, 0, MIDDLE - .6), (33, 52, 4), (0, LEAN, 0))
