"""The hall where the angels sleep = armory of the guards (João, 2026-12-29: "a really big one, it is where the angels sleep"). NOTES.md, part Armory.
Twelve beds with sleepers, one for each stone in the hall of names, each with a weapon on the stone beside it. The thirteenth bed is empty. Night sky in the vault, a gallery, a balcony above Colors, and one secret way in from the ring of feathers."""
import math, random
from common import *
import heaven as h, art
from heaven import MARBLE, GOLD, PAVE, SHINE, IVORY
Z, X0, X1, Y0, Y1, W, NL, NR, UP, TOP = 192, -2340, -1404, 0, 1500, 24, -2090, -1660, 176, 400        # floor, outside, wall, the two rows of columns, gallery, ceiling of the aisles
MID = (NL + NR) / 2; RAD = (NR - NL) / 2; COLS = [275, 525, 775, 1025, 1275]; GATE = (-1800, -1680, 150); WINDOW = (-1690, -1590)
ISLE = [(-1950, -95), (-1560, -95), (-1385, -45), (-1366, 700), (-1380, 1535), (-1800, 1548), (-2370, 1530), (-2392, 800), (-2368, -45)]
STONES = [(-1590, 1700, 345, 42), (-1640, 1590, 368, 44)]                  # from the ring (320) to the broken window
SPAWN = [(x, y, Z + 4, 90) for y in (330, 405, 480, 555) for x in (-1941, -1897, -1853, -1809)]
BEDS = [("e", 150, "a", "M4A4"), ("e", 400, "c", "AWP"), ("w", 400, "b", "M4A1-S"), ("w", 650, "a", "AK-47"), ("e", 900, "b", "DEAGLE"), ("w", 900, "c", "SCOUT"), ("e", 1150, "a", "AUG"), ("w", 1150, "b", "MP9"), ("g", 400, "c", "P90"), ("g", 650, "b", "XM1014"), ("g", 900, "a", "FAMAS"), ("g", 1150, "c", "USP-S")]
WEAPON = {"M4A4": ("m4a1", "m4a4/weapon_rif_m4a4"), "M4A1-S": ("m4a1_silencer", "m4a1_silencer/weapon_rif_m4a1_silencer"), "AK-47": ("ak47", "ak47/weapon_rif_ak47"), "AWP": ("awp", "awp/weapon_snip_awp"), "SCOUT": ("ssg08", "ssg08/weapon_snip_ssg08"), "AUG": ("aug", "aug/weapon_rif_aug"), "MP9": ("mp9", "mp9/weapon_smg_mp9"),
          "P90": ("p90", "p90/weapon_smg_p90"), "XM1014": ("xm1014", "xm1014/weapon_shot_xm1014"), "FAMAS": ("famas", "famas/weapon_rif_famas"), "DEAGLE": ("deagle", "deagle/weapon_pist_deagle"), "USP-S": ("usp_silencer", "usp_silencer/weapon_pist_usp_silencer")}
# label: size of the floating weapon, its box in the model (measured, resourceinfo): x from, to, z from, to
SHAPE = {"M4A4": (2.0, 1.5, 36.8, 4, 15.3), "M4A1-S": (1.75, -13.7, 33.8, -3.7, 8), "AK-47": (2.1, -11.6, 26.1, -6.5, 4.4), "AWP": (1.6, -10.2, 43.6, 2.6, 12.7), "SCOUT": (1.65, -12.7, 36.4, -3.2, 8.7), "AUG": (2.3, -12.7, 18.4, -5.7, 7.4), "MP9": (2.7, -9.3, 12.9, -3.6, 6.9),
         "P90": (3.0, -3.2, 16.4, .2, 8.2), "XM1014": (2.0, -13.5, 23.7, -5.7, 5), "FAMAS": (2.1, -11.7, 23.4, -6.3, 7.2), "DEAGLE": (4.0, -2.5, 8.9, -1.6, 4.5), "USP-S": (3.0, 1.5, 19.3, -1.9, 5)}
def materials():
    import numpy as np; from PIL import Image, ImageDraw
    n = 1024; soft = art.noise(n, 71, 2.2); a = np.array((13, 20, 52.)) * (.75 + .6 * soft)[..., None] + np.array((60, 40, 96.)) * np.clip(soft - .55, 0, 1)[..., None]; im = Image.fromarray(np.clip(a, 0, 255).astype("u1")); d = ImageDraw.Draw(im); R = random.Random(12)
    for i in range(330):
        x, y = R.uniform(14, n - 14), R.uniform(14, n - 14); r = R.choice((1, 1, 1.6, 2.2)) if i > 26 else R.uniform(7, 12); c = R.choice(((255, 226, 150), (255, 240, 205), (190, 214, 255)))
        if i > 26: d.ellipse((x - r, y - r, x + r, y + r), fill=c)
        else: d.polygon([(x + (r if k % 2 == 0 else r * .26) * math.cos(math.pi * k / 4), y + (r if k % 2 == 0 else r * .26) * math.sin(math.pi * k / 4)) for k in range(8)], fill=(255, 214, 120))
    # the window behind a weapon: a rising sun that fades into the night, with rays, rings and stars
    m = 1024; y, x = (np.mgrid[:m, :m] + .5) / m * 2 - 1; q, an = np.hypot(x, y), np.arctan2(y, x); ray = (.5 + .5 * np.cos(an * 24)) ** 3 * .55 + (.5 + .5 * np.cos(an * 12 + .3)) ** 6 * .45; mixer = lambda a, b, t: np.array(a, float) * (1 - t[..., None]) + np.array(b, float) * t[..., None]; step = lambda a, b: np.clip((q - a) / (b - a), 0, 1) ** 1.0
    c = mixer((255, 250, 226), (255, 206, 104), step(.05, .34)); c = c * (1 - step(.3, .62)[..., None]) + np.array((196, 92, 84.)) * step(.3, .62)[..., None]; c = c * (1 - step(.52, .82)[..., None]) + np.array((44, 34, 104.)) * step(.52, .82)[..., None]; c = c * (1 - step(.78, 1)[..., None]) + np.array((14, 18, 54.)) * step(.78, 1)[..., None]
    c = c + (np.array((255, 214, 130.)) - c) * (ray * np.clip((q - .16) / .2, 0, 1) * np.clip((.96 - q) / .5, 0, 1) * .8)[..., None]
    for k in (.44, .7, .9): c = c + (np.array((255, 226, 150.)) - c) * np.exp(-((q - k) / .0065) ** 2)[..., None]
    w = Image.fromarray(np.clip(c, 0, 255).astype("u1")); e = ImageDraw.Draw(w)
    for i in range(90): a_, b_ = R.uniform(0, 6.283), R.uniform(.72, .97); r_ = R.choice((1.2, 1.8, 2.6, 5)); X, Y = m / 2 * (1 + b_ * math.cos(a_)), m / 2 * (1 + b_ * math.sin(a_)); e.polygon([(X + (r_ if k % 2 == 0 else r_ * .3) * math.cos(math.pi * k / 4), Y + (r_ if k % 2 == 0 else r_ * .3) * math.sin(math.pi * k / 4)) for k in range(8)], fill=(255, 240, 205))
    glow("d1_sun", picture=w); z = np.exp(-(q / .42) ** 2) * np.clip((1 - q) / .3, 0, 1); glow("d1_halo", picture=Image.fromarray(np.full((m, m, 3), (255, 226, 160), "u1")), mask=Image.fromarray(np.clip(z * 200, 0, 255).astype("u1")))
    glow("d1_night", picture=im); lit("d1_carpet", (74, 104, 196), line=1)
def prism(g, pts, y0, y1, mats, pick, physics="default", tx=None):
    """convex outline in x and z, pulled along y. pick(normal) = number of the material"""
    c = [sum(p[i] for p in pts) / len(pts) for i in (0, 1)]; pts = sorted(pts, key=lambda p: math.atan2(p[1] - c[1], p[0] - c[0])); f = []
    def add(w, out): v = normal(w); w = w if sum(a * b for a, b in zip(v, out)) > 0 else w[::-1]; v = normal(w); f.append((v, w, pick(v), tx(v) if tx and tx(v) else art.wrap(v, 512)))
    add([(x, y0, z) for x, z in pts], (0, -1, 0)); add([(x, y1, z) for x, z in pts], (0, 1, 0))
    for a, b in zip(pts, pts[1:] + pts[:1]): add([(a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], y1, b[1]), (a[0], y1, a[1])], ((a[0] + b[0]) / 2 - c[0], 0, (a[1] + b[1]) / 2 - c[1]))
    g.b.link(g.b.mesh(f, mats, physics))
def wall(g, axis, at, lo, hi, holes, top=TOP + 20):
    """wall from lo to hi along the axis, at = its two sides. holes = (from, to, low, high), heights above the floor"""
    def part(a, b, z0, z1):
        if b - a > .5 and z1 - z0 > .5: g.block((a, at[0], Z + z0) if axis == "x" else (at[0], a, Z + z0), (b, at[1], Z + z1) if axis == "x" else (at[1], b, Z + z1), MARBLE)
    p = lo
    for a, b, z0, z1 in sorted(holes): part(p, a, 0, top); part(a, b, 0, z0); part(a, b, z1, top); p = b
    part(p, hi, 0, top)
def build(g, slab, rock, rect, poly, panes, dark, own, turning):
    IN = (X0 + W, X1 - W, Y0 + W, Y1 - W); guns = []; night, carpet = M("d1_night"), M("d1_carpet")
    slab(poly(ISLE), Z - 60, Z, PAVE); rock(ISLE, Z - 61, 1150, 60)
    # walls. The door in the south, the balcony and tall windows in the east, the broken window in the north
    windows = [(y - 45, y + 45, 66, 300) for y in (275, 525, 775, 1025)]; wall(g, "x", (Y0, Y0 + W), X0, X1, [(GATE[0], GATE[1], 0, GATE[2]), (-2040, -1950, 90, 330)]); wall(g, "x", (Y1 - W, Y1), X0, X1, [(*WINDOW, UP, UP + 130)]); wall(g, "y", (X0, X0 + W), Y0 + W, Y1 - W, []); wall(g, "y", (X1 - W, X1), Y0 + W, Y1 - W, [*windows, (590, 710, 0, 150)])
    for a, b, lo, hi in windows: g.block((X1 - 15, (a + b) / 2 - 4, Z + lo), (X1 - 7, (a + b) / 2 + 4, Z + hi), GOLD); g.block((X1 - 16, a, Z + 200), (X1 - 6, b, Z + 207), GOLD); g.block((X1 - 12, a, Z + 207), (X1 - 9, b, Z + hi), panes[int(a) // 250 % 3])
    g.block((-2040, 10, Z + 90), (-1950, 13, Z + 330), panes[2]); g.block((-1999, 6, Z + 90), (-1991, 17, Z + 330), GOLD)
    # roof: flat above the aisles, half a barrel with the night above the middle
    for a, b in ((X0 + W, NL - 18), (NR + 18, X1 - W)): g.block((a, Y0 + W, Z + TOP), (b, Y1 - W, Z + TOP + 20), MARBLE)
    n = 16; at = lambda r, i: (MID + r * math.cos(math.pi * i / n), Z + TOP + r * math.sin(math.pi * i / n))
    for i in range(n):
        a, b = at(RAD, i), at(RAD, i + 1); t = [(q - p) / math.dist(a, b) for p, q in zip(a, b)]; s = i * math.dist(a, b); m = [(p + q) / 2 for p, q in zip(a, b)]; inner = lambda v, m=m: (v[0] * (m[0] - MID) + v[2] * (m[1] - Z - TOP)) < -.9 * RAD and abs(v[1]) < .5
        prism(g, [a, b, at(RAD + 18, i), at(RAD + 18, i + 1)], Y0 + W, Y1 - W, [MARBLE, night], lambda v: int(inner(v)), tx=lambda v: ((0, 1, 0, 0), (t[0], 0, t[1], s - a[0] * t[0] - a[1] * t[1]), 760, 760) if inner(v) else None)
    e = math.sqrt((RAD + 18) ** 2 - 400)
    for y0, y1 in ((Y0, Y0 + W), (Y1 - W, Y1)): prism(g, [(MID - e, Z + TOP + 20), (MID + e, Z + TOP + 20), *[at(RAD + 18, i) for i in range(1, n)]], y0, y1, [MARBLE], lambda v: 0)
    for y in (*COLS, 40, 1460):        # golden ribs
        for i in range(n): prism(g, [at(RAD - .4, i), at(RAD - .4, i + 1), at(RAD - 9, i), at(RAD - 9, i + 1)], y - 7, y + 7, [GOLD], lambda v: 0, "none")
    for i in range(1, 8): prism(g, [at(RAD + 18.4, 2 * i - .12), at(RAD + 18.4, 2 * i + .12), at(RAD + 26, 2 * i - .12), at(RAD + 26, 2 * i + .12)], Y0 - 6, Y1 + 6, [GOLD], lambda v: 0, "none")
    for x in (NL, NR): g.block((x - 14, Y0 + W, Z + TOP - 28), (x + 14, Y1 - W, Z + TOP - .6), MARBLE); g.block((x - 17, Y0 + W, Z + TOP - 36), (x + 17, Y1 - W, Z + TOP - 28.3), GOLD); [h.column(g, x, y, Z, TOP - 36, 22) for y in COLS]
    for x0, y0, x1, y1 in ((X0 - 12, Y0 - 12, MID - RAD - 22, Y1 + 12), (MID + RAD + 22, Y0 - 12, X1 + 12, Y1 + 12)): g.block((x0, y0, Z + TOP + 20.3), (x1, y1, Z + TOP + 32), MARBLE); g.block((x0 - 5, y0 - 5, Z + TOP + 32), (x1 + 5 * (x1 > MID + RAD + 30), y1 + 5, Z + TOP + 41), GOLD); g.block((x0 + 14, y0 + 14, Z + TOP + 41), (x1 - 14, y1 - 14, Z + TOP + 56), MARBLE)
    for x in (X0 - 8, X1 + 8, GATE[0] - 30, GATE[1] + 30): h.column(g, x, Y0 - 22, Z, TOP + 20 if x in (X0 - 8, X1 + 8) else 214, 20)
    g.block((GATE[0] - 58, -50, Z + 214), (GATE[1] + 58, -.4, Z + 236), MARBLE); g.block((GATE[0] - 62, -54, Z + 236), (GATE[1] + 62, -.4, Z + 243), GOLD); g.model("wings", (sum(GATE[:2]) / 2, -30, Z + 262), 270, 2.4, solid=False); g.text("ARMORY", (sum(GATE[:2]) / 2, -1.5, Z + 186), 270, .5, "196 138 40 255", "", 64)
    # outside: flat pillars, a golden band, rings of light on the empty walls
    def pillar(lo, hi): g.block((*lo, Z), (*hi, Z + TOP - 22), MARBLE); g.block((lo[0] - 3, lo[1] - 3, Z + TOP - 22), (hi[0] + 3, hi[1] + 3, Z + TOP - 10), GOLD); g.block((lo[0] - 3, lo[1] - 3, Z), (hi[0] + 3, hi[1] + 3, Z + 18), MARBLE)
    for y in (32, 208, 342, 458, 842, 958, 1092, 1210, 1330, 1450): pillar((X1, y - 13), (X1 + 9, y + 13))
    for y in (120, 340, 560, 780, 1000, 1220, 1420): pillar((X0 - 9, y - 13), (X0, y + 13))
    for x in (-2160, -1905, -1560): pillar((x - 13, Y0 - 9), (x + 13, Y0))
    for x in (-2200, -1940, -1500): pillar((x - 13, Y1), (x + 13, Y1 + 9))
    h.torus(g, (-1480, -4, Z + 220), 46, 5, (0, 1, 0), GOLD, 44, 8); h.torus(g, (-2245, -4, Z + 220), 46, 5, (0, 1, 0), GOLD, 44, 8); h.torus(g, (-1810, Y1 + 4, Z + 240), 70, 6, (0, 1, 0), GOLD, 44, 8)
    h.torus(g, (MID, -16, Z + TOP + 130), 84, 8, (0, 1, 0), SHINE, 56, 10); h.torus(g, (MID, -14, Z + TOP + 130), 104, 5, (0, 1, 0), GOLD, 56, 10)
    # the gate, it goes up into the wall
    a, b, high = GATE; c = ((a + b) / 2, 12, Z + high / 2); k = 9; g.brush("armory_door", [g.cubes([((a + 5 + (b - a - 15) / k * i, 9, Z + 1), (a + 10 + (b - a - 15) / k * i, 15, Z + high - 1)) for i in range(k + 1)] + [((a, 7.5, Z + q), (b, 16.5, Z + q + 6)) for q in (8, 72, 134)], GOLD), g.cube((a, 9, Z + 1), (b, 15, Z + high - 1), "materials/tools/toolsplayerclip.vmat")], at=c); gates = [dict(name="armory_door", at=list(c), to=[c[0], c[1], c[2] + high - 8])]
    # gallery: over the west beds and along the north wall, stairs in the south west
    for i in range(11): g.block((IN[0], 50 + 20 * i, Z + max(0, 16 * i - 40)), (-2206, 70 + 20 * i, Z + 16 * (i + 1)), MARBLE)
    slab(poly([(IN[0], 270), (-2112, 270), (-2112, 1336), (IN[1], 1336), (IN[1], IN[3]), (IN[0], IN[3])]), Z + UP - 16, Z + UP, PAVE); g.block((-2112, 270, Z + UP - 12), (-2108, 1336, Z + UP - 4), GOLD); g.block((-2112, 1332, Z + UP - 12), (IN[1], 1336, Z + UP - 4), GOLD)
    for lo, hi in (((-2122, 280), (-2112, 1336)), ((-2206, 270), (-2112, 280)), ((-2112, 1336), (IN[1], 1346))): g.block((*lo, Z + UP), (*hi, Z + UP + 32), MARBLE); g.block((lo[0] - 1.5, lo[1] - 1.5, Z + UP + 32), (hi[0] + 1.5, hi[1] + 1.5, Z + UP + 37), GOLD)
    for x in (NL, NR): h.column(g, x, 1360, Z, UP - 16, 16)
    # balcony above Colors
    slab(rect(X1, 520, -1285, 780), Z - 24, Z, PAVE)
    for lo, hi in (((-1295, 520), (-1285, 780)), ((X1, 520), (-1295, 530)), ((X1, 770), (-1295, 780))): g.block((*lo, Z), (*hi, Z + 32), MARBLE); g.block((lo[0] - 1.5 * (lo[0] > X1), lo[1] - 1.5, Z + 32), (hi[0] + 1.5, hi[1] + 1.5, Z + 37), GOLD)
    # beds and weapons
    def bed(row, y, who, number):
        x, yaw, z = ((IN[1], 180, Z) if row == "e" else (IN[0], 0, Z + (UP if row == "g" else 0))); d = -1 if row == "e" else 1; g.model("bed", (x, y, z), yaw, 1.0, probed=True); g.model("angel_sleep_" + who if who else "bed_fallen", (x, y, z), yaw, 1.0, solid=False)
        if number: g.text(number, (x + d * .8, y, z + 132), yaw, .26, "196 138 40 255", "", 64)
        if row != "w" and number: g.model("angel_sword", (x + d * 2, y, z + (264 if row == "e" else 194) - (30 if row == "g" else 0)), yaw, 1.05 if row == "e" else .5, solid=False)
    def shrine(label, x, y, z, face):
        """a weapon floats and turns in front of a window of light. x = where the window hangs, face 0 = it looks to +x, 180 = to -x"""
        s = 1 if face == 0 else -1; n = f"gun_{len(guns)}"; mid = z + 112; R = 54; c = x + s * 52; at = lambda r, a, d: (x + s * d, y + r * math.cos(a), mid + r * math.sin(a)); N = 40; ring = lambda d: [at(R, 2 * math.pi * i / N, d) for i in range(N)]
        F, B = ring(6), ring(0); tx = ((0, s, 0, -y * s + R), (0, 0, -1, mid + R), 2 * R, 2 * R); f = [((s, 0, 0), F if s > 0 else F[::-1], 0, tx), ((-s, 0, 0), B[::-1] if s > 0 else B, 1)]
        for i in range(N): j = (i + 1) % N; w = [B[i], B[j], F[j], F[i]]; w = w if normal(w)[1] * (F[i][1] - y) + normal(w)[2] * (F[i][2] - mid) > 0 else w[::-1]; f.append((normal(w), w, 1))
        g.b.link(g.b.mesh(f, [M("d1_sun") if label else dark, GOLD], "none")); h.torus(g, (x + s * 5, y, mid), R + 1, 4.5, (1, 0, 0), GOLD, 48, 8)
        for i in range(13): a = math.radians(-24 + 19 * i); h.blade(g, at(R + 2, a, 2), (0, math.cos(a), math.sin(a)), (0, -math.sin(a), math.cos(a)), 30 if i % 2 == 0 else 21, 13, 0, 3, n=6)
        h.lathe(g, (c, y, z), [(25, 34), (29, 31), (29, 28), (19, 24), (15, 14), (19, 8), (30, 5), (32, 0)], [GOLD, GOLD, MARBLE, GOLD, MARBLE, GOLD, MARBLE], 28, "default")
        g.block((min(c + s * 30, c + s * 34), y - 25, z + 15), (max(c + s * 30, c + s * 34), y + 25, z + 29), dark); g.block((min(c + s * 27, c + s * 33), y - 27, z + 13), (max(c + s * 27, c + s * 33), y + 27, z + 31), GOLD)
        if not label: h.torus(g, (c, y - 4, z + 36), 17, 1.8, (.3, .1, 1), IVORY, 30, 6); return        # the thirteenth: no sun, no weapon
        h.torus(g, (c, y, z + 34.5), 20, 1.8, (0, 0, 1), SHINE, 36, 6); g.text(label, (c + s * 34.6, y, z + 22), face, .15, "255 205 100 255", "", 64)
        def wheel(r, count, long, wide, k):
            h.torus(g, (x + s * k, y, mid), r, 1.3, (1, 0, 0), SHINE, 44, 6)
            for i in range(count):
                a = 2 * math.pi * i / count; l = long if i % 2 == 0 else long * .6; q = [(x + s * (k + d), y + (r + e) * math.cos(a) - t * math.sin(a), mid + (r + e) * math.sin(a) + t * math.cos(a)) for d, e, t in ((0, 0, -wide / 2), (1, 0, 0), (0, 0, wide / 2), (-1, 0, 0))]; o = (x + s * k, y + (r + l) * math.cos(a), mid + (r + l) * math.sin(a)); u = (x + s * k, y + (r - l * .55) * math.cos(a), mid + (r - l * .55) * math.sin(a)); f = []
                for j in range(4):
                    for tip in (o, u): w = [q[j], q[(j + 1) % 4], tip]; m = normal(w); c_ = [sum(z_[t] for z_ in w) / 3 - (o[t] + u[t]) / 2 for t in range(3)]; w = w if sum(m[t] * c_[t] for t in range(3)) > 0 else w[::-1]; f.append((normal(w), w, 0))
                g.b.link(g.b.mesh(f, [GOLD], "none"))
        turning(n + "_a", own(lambda: wheel(39, 16, 9, 3.6, 11)), (x + s * 11, y, mid), "x", 80); turning(n + "_b", own(lambda: wheel(25, 12, 8, 3, 15)), (x + s * 15, y, mid), "x", 110, True)
        def feathers():
            h.torus(g, (c, y, z + 52), 36, .8, (0, 0, 1), SHINE, 40, 5)
            for i in range(6): a = math.pi * i / 3; h.blade(g, (c + 36 * math.cos(a), y + 36 * math.sin(a), z + 42 + 4 * (i % 2)), (-.35 * math.sin(a), .35 * math.cos(a), 1), (-math.sin(a), math.cos(a), 0), 23, 8, 3, 1.6, GOLD if i % 2 else SHINE, n=7)
        turning(n + "_f", own(feathers), (c, y, z + 52), "z", 60)
        turning(n + "_w", own(lambda: g.b.link(g.cubes([((c - 1, y - 1, z + 107), (c + 1, y + 1, z + 109))], "materials/tools/toolsnodraw.vmat"))), (c, y, z + 108), "z", 70, True)
        w, m = WEAPON[label]; k, lo, hi, low, up = SHAPE[label]; e = g.b.point(dict(classname="prop_dynamic_override", targetname=n + "_model", parentname=n + "_w", model=f"weapons/models/{m}.vmdl", solid=0, disableshadows=0, StartDisabled=0, skin=0, fademindist=-1, fademaxdist=0, fadescale=1, rendercolor="255 255 255", renderamt=255), (c, y - (lo + hi) / 2 * k, z + 108 - (low + up) / 2 * k), (0, 90, 0))
        import struct; g.E[e]["a"]["scales"][1] = struct.pack("<3f", k, k, k); guns.append(dict(weapon="weapon_" + w, at=[c, y, z + 108], face=face, size=k, name=n))
        for i, (ux, uy) in enumerate(((0, 1), (1, 0))): q = 40; art.sheet(g, f"{n}_beam_{i}", [(c - ux * q, y - uy * q, z + 218), (c - ux * q, y - uy * q, z + 36), (c + ux * q, y + uy * q, z + 36), (c + ux * q, y + uy * q, z + 218)], h.BEAM, (ux, uy, 0, -(c * ux + y * uy) + q), (0, 0, -1, z + 218), 2 * q, 182)
        g.fx(n + "_dust", "particles/ambient_fx/dustmotes_64.vpcf", (c, y, z + 110)); setp(g.E, g.E[g.b.kids[-1]], "start_active", 1); g.lamp((c + s * 46, y, z + 150), 900, 300, "255 244 224"); g.lamp((c, y, z + 62), 60, 130, "255 214 130")
    for i, (row, y, who, label) in enumerate(BEDS):
        bed(row, y, who, "I II III IV V VI VII VIII IX X XI XII".split()[i]); y += -125 if row == "e" and y >= 900 else 125
        shrine(label, *((IN[0], y, Z + UP, 0) if row == "g" else (NL + 24, y, Z, 0) if row == "w" else (NR - 24, y, Z, 180)))
    bed("e", 1400, None, ""); shrine(None, NR - 24, 1275, Z, 180)
    # in the middle: a sword nobody can lift, a carpet, sheep to count
    y = 1130; h.lathe(g, (MID, y, Z), [(30, 40), (52, 34), (60, 22), (78, 16), (84, 0)], [MARBLE, MARBLE, GOLD, MARBLE], 28, "default"); g.model("angel_sword", (MID, y, Z + 200), 270, 1.75, solid=False); h.torus(g, (MID, y, Z + 420), 70, 6, (0, 0, 1), SHINE, 48, 10)
    slab(rect(MID - 62, 90, MID + 62, 1030), Z - 4, Z + 1, carpet, GOLD, physics="none"); [slab(rect(MID + o - 3, 90, MID + o + 3, 1030), Z - 4, Z + 1.5, GOLD, GOLD, physics="none") for o in (-65, 65)]
    for x, y, a in ((-1590, 262, 40), (-1945, 905, 200), (-2165, 1345, 300)): g.model("sheep", (x, y, Z), a, 1.0)
    g.model("harp", (-2230, 1420, Z), 300, 1.2); g.model("armor", (-2060, 60, Z), 60, 1.0); g.model("armor", (-1470, 62, Z), 120, 1.0); g.model("candle_tree", (-2010, 1290, Z), 0, .9); g.model("candle_tree", (-1735, 1290, Z), 0, .9); g.model("telescope", (-1335, 730, Z), 0, 1.0)
    for i, (x, y, z, r) in enumerate(STONES): p = [(x + r * math.cos(2 * math.pi * k / 9 + .3 * i), y + r * math.sin(2 * math.pi * k / 9 + .3 * i)) for k in range(9)]; slab(poly(p), z - 22, z, PAVE); rock(p, z - 23, 100, 80 + i)
    for y in (180, 520, 860, 1220): g.lamp((MID, y, Z + 350), 1150, 1200, "255 243 228"); g.lamp((NR + 130, y, Z + 250), 480, 760, "255 242 226")
    for y in (420, 780, 1140): g.lamp((NL - 110, y, Z + 140), 230, 520, "255 234 208"); g.lamp((NL - 100, y, Z + 370), 420, 700, "255 242 226")
    g.lamp((-1500, 1300, Z + 130), 40, 340, "150 170 255")        # the thirteenth bed: cold and nearly dark
    g.b.probe((X0, Y0, Z - 6), (X1, Y1, Z + TOP + RAD + 20), 56); g.b.cubemap((MID, 640, Z + 150), (X0, Y0, Z - 10), (X1, Y1, Z + 640), 3); return gates, guns
