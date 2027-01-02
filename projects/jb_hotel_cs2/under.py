"""THE UNDERGROUND, for everything the management must not know: speakeasy, fight club, black market, card den, workshop for false keys, smugglers' tunnel. Loaded by building.py.
Guards come in through the wine cellar or the garage. Prisoners also have three ways of their own: behind the counter of the street bar, in the luggage room, under the garden shed."""
U0 = C0
space("WINE CELLAR", box(-640, -600, 60, -332), U0, U0 + 170, "cellar"); hole(-420, -336, -260, -296, U0, U0 + 130)
space("SPEAKEASY", box(-800, -1340, -40, -640), U0, U0 + 210, "library"); hole(-560, -644, -480, -596, U0, U0 + 112)
space("SPEAKEASY way", quad(AN, -10, 130, 700, 800), U0, U0 + 160, "cellar")
space("FIGHT way", box(-60, -1100, 260, -970), U0, U0 + 140, "cellar"); space("FIGHT CLUB", box(240, -1270, 1000, -560), U0, U0 + 290, "shaft"); space("FIGHT PIT", box(410, -1130, 830, -700), U0 - 32, U0 + 290, "casino", lamp=False)
SOLID.append((box(410, -1130, 830, -700).difference(box(440, -1100, 800, -730)), U0 - 32, U0 - 16, "step")); SOLID += [(box(x - 7, y - 7, x + 7, y + 7), U0, U0 + 62, "wood") for x in (400, 840) for y in (-1140, -690)]
SOLID += [(box(270, -1240, 390, -1200), U0, U0 + 20, "wood"), (box(270, -640, 620, -600), U0, U0 + 20, "wood"), (box(930, -1000, 970, -700), U0, U0 + 20, "wood")]        # benches
space("MARKET way", box(980, -1020, 1220, -900), U0, U0 + 140, "cellar"); MARKET = space("BLACK MARKET", P([(1190, -1290), (1960, -1440), (2010, -1130), (1640, -1085), (1640, -640), (1180, -620)]), U0, U0 + 180, "arcade"); space("MARKET way 2", quad(AN, 1500, 1610, 26, 122), U0, U0 + 160, "cellar")
for x, y, w, d in ((1230, -720, 90, 60), (1420, -700, 110, 50), (1540, -820, 60, 110), (1400, -1210, 130, 54), (1620, -1260, 130, 54), (1880, -1200, 60, 90)): SOLID += [(box(x, y, x + w, y + d), U0, U0 + 40, "wood"), (box(x - 8, y - 8, x + w + 8, y + d + 8), U0 + 108, U0 + 114, "closed")] + [(box(a, c, a + 6, c + 6), U0 + 40, U0 + 108, "wood") for a in (x, x + w - 6) for c in (y, y + d - 6)]
space("CARD way", box(1620, -790, 1740, -690), U0, U0 + 130, "cellar"); space("CARD DEN", box(1720, -800, 2400, -350), U0, U0 + 170, "casino"); hole(2120, -354, 2210, -290, U0, U0 + 112); MASS.append((box(2104, -354, 2226, -290), U0 - 16, U0 + 128))
space("WORKSHOP way", box(1930, -1400, 2070, -1290), U0, U0 + 130, "cellar"); space("FALSE KEYS", box(2050, -1640, 2660, -1180), U0, U0 + 180, "garage")
SOLID += [(box(2090, -1630, 2480, -1580), U0, U0 + 38, "wood"), (box(2300, -1440, 2400, -1340), U0, U0 + 64, "rail"), (box(2180, -1230, 2420, -1190), U0, U0 + 90, "wood")]
TUNNEL = curve_([(2620, -1420), (3000, -1350), (3350, -800), (3500, 0), (3650, 790), (3960, 800)]).buffer(64, cap_style=2, join_style=2).difference(box(2000, -2000, 2640, 0)); space("SMUGGLERS TUNNEL", TUNNEL.union(box(2630, -1480, 2700, -1356)), U0, U0 + 150, "cellar"); space("UNDER THE SHED", box(3930, 716, 4190, 900), U0, U0 + 150, "garage"); hole(4022, 697, 4098, 720, U0, U0 + 112); TEXT.append(("UP TO THE PARK", 4060, 719, U0 + 128, 90, 46)); space("STASH way", box(3200, -760, 3400, -670), U0, U0 + 120, "cellar"); space("THE STASH", box(2860, -860, 3220, -500), U0, U0 + 150, "garage")
SOLID += [(box(x, y, x + 44, y + 44), U0, U0 + h, "wood") for x, y, h in ((2880, -840, 44), (2880, -790, 80), (2940, -850, 44), (3100, -560, 44), (3050, -550, 80), (2100, -760, 40))]
# the shed in the park, its floor is a staircase
MASS.append((box(4000, 368, 4632, 700), -16, 224)); well("GARDEN SHED STAIRS", (4000, 700, 0), 16, 616, ((16, 158), (174, 316)), [U0, -224, 0], {U0, 0}, "garage", AIR); TEXT.append(("GARDEN SHED", 4060, 703, 130, 90, 50))
def dive(f, s0, d0, d1, z0, z1):
    """a hidden flight of steps, from the floor of a room down into the ground. s falls while it goes down. Returns where it ends"""
    n = (z0 - z1) // 8; L = []
    for j in range(0, n, 4):
        a, c = s0 - 14 * j, s0 - 14 * min(n, j + 4); hi, lo = z0 - 8 * j, z0 - 8 * min(n, j + 4); q = quad(f, c, a, d0, d1); MASS.append((q.buffer(16, **MITRE), lo - 16, min(hi + 144, max(z0, lo + 16)))); OPEN.append((q.buffer(.5, **MITRE), lo, min(hi + 128, z0 + 8)))
        for i in range(j, min(n, j + 4)):
            SOLID.append((quad(f, s0 - 14 * (i + 1), s0 - 14 * i, d0, d1), lo - 16, z0 - 8 * (i + 1), "step"))
    FLIGHTS.append((at(f, s0, (d0 + d1) / 2), at(f, s0 - 14 * n, (d0 + d1) / 2), z0, z1)); return s0 - 14 * n
E1 = dive(AN, 896, 706, 796, 0, U0)
def rail(f, s, d0, d1, h=40): SOLID.append((quad(f, s - 250, s, d0, d1), 0, h, "wood"))
rail(AN, 896, 694, 702)
SOLID += [(box(-760, -1320, -300, -1270), U0, U0 + 16, "wood"), (box(-700, -720, -600, -680), U0, U0 + 44, "wood"), (box(-420, -720, -120, -680), U0, U0 + 44, "wood")]        # stage and bar
for x, y, t in ((-660, -1120, 0), (-470, -1000, 30), (-250, -1120, 60), (-650, -890, 20), (-230, -880, 45)): table(x, y, U0, 4, t)
for x, y, t in ((1880, -680, 0), (2100, -520, 40), (2280, -680, 70), (1850, -450, 10)): table(x, y, U0, 4, t)
SOLID += [(Point(x, y).buffer(26, 4), U0, U0 + 62, "wood") for x, y in ((-610, -560), (-610, -500), (-610, -440), (-350, -570), (-290, -570), (-230, -570), (10, -560), (10, -500), (10, -440), (10, -380))]
TEXT += [("WINE CELLAR", -340, -293, U0 + 142, 90, 50), ("NO POLICE", -520, -646, U0 + 128, 270, 46), ("FIGHT CLUB", 236, -1035, U0 + 152, 180, 46), ("BLACK MARKET", 1176, -960, U0 + 152, 180, 46), ("CARD DEN", 1716, -740, U0 + 142, 180, 40), ("FALSE KEYS", 2046, -1345, U0 + 142, 180, 40)]
