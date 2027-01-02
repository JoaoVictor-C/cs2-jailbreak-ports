"""Casino: CLUB STAIRS, MIDNIGHT CLUB, VAULT.
At one in the morning of 1 May the band still played and the chips still lay on the tables, when the police came down the stairs."""
import math, sys
import numpy as np, shapely, shapely.affinity
from shapely.geometry import LineString, Point, Polygon, box as rect
from shapely.ops import unary_union
FINE = ["WALK THROUGH: people run through black",        # the strings of bulbs hang 330 above the floor
    "WALK THROUGH: people run through casino_casino_lamp",        # the shades hang over the middle of the tables, and these are solid
    "WALK THROUGH: people run through casino_rock",        # the rock above the staff door, over the heads
    "WALK THROUGH: people run through steel (26 x 252", "WALK THROUGH: people run through steel (16 x 216"]        # the ring around the door of the vault: its hole is open, left and right of it a clip stops people
FINE.append('LETTERS: "LIFT" hangs')        # the sign of the lift one floor up, not a part of this area (halls)
BOX = ((-1060, -1120, -600), (2600, 1460, 152))
VIEWS = {"west": (-760, 330, -496, 0, -20), "south": (120, -900, -496, -4, 96), "north": (60, 560, -496, -6, 92), "bar": (-560, 60, -496, 2, 215), "stairs_in": (330, 380, -496, -14, 55), "landing": (560, 620, 64, 22, 82), "vaultdoor": (560, 180, -496, 0, -12), "vault": (1230, -380, -496, 0, 50)}
STYLES = {"MIDNIGHT CLUB": dict(floor="casino_carpet", ceiling="casino_night", wall="casino_rock", upper="casino_rock", dado=("panel_walnut", 130), fit=64, skirt="walnut_dark", rail=None, cornice=None, casing=None, sash=None, step="walnut"),
    "CLUB STAIRS": dict(floor="casino_carpet", wall="casino_damask", upper="casino_damask", ceiling="casino_night", step="walnut"), "VAULT": dict(floor="checker_black", floor_turn=45, wall="steel", ceiling="plate", plain=True)}
LIT = {"MIDNIGHT CLUB", "CLUB STAIRS", "VAULT"}
MATERIALS = dict(casino_rock=dict(src="rock_face", color="#8d6a4f", units=170, rough=(1, 0), keep=.3, contrast=1.1), casino_wine=dict(src="grey_cartago_03", color="#6f2a28", units=110, rough=(.35, 0), contrast=.7), casino_enamel=dict(src="beige_wall_001", color="#14573c", units=96, rough=(.35, 0), contrast=.5), casino_velvet=dict(src="velour_velvet", color="#7a2424", units=50, contrast=1.1),
    casino_damask=dict(draw="damask", paper="#82403a", ink="#ab6a50", units=128), casino_carpet=dict(draw="casino_fans", a="#743230", b="#a04c40", c="#b58a4e", units=96, px=2048), casino_green=dict(draw="casino_fans", a="#245c50", b="#347e6c", c="#b58a4e", units=96, px=2048), casino_night=dict(draw="casino_night", units=640, px=2048),
    casino_board=dict(draw="casino_board", units=(400, 176), px=2048), **{f"casino_poster{i}": dict(draw=f"casino_poster{i}", units=(44, 66), px=1024) for i in (1, 2, 3)})
# ================================================================ drawn materials of this area
def draw(old, M):
    """the patterns only this area needs: carpet of fans, sky of the night, the board of the 25 animals, posters"""
    from PIL import Image, ImageDraw, ImageFont
    def new(name, q):
        kind = q["draw"]
        if not kind.startswith("casino_"): return old(name, q)
        w, h = q["units"] if isinstance(q["units"], tuple) else (q["units"],) * 2; px = q["px"]; S = (px * h // w if w != h else px, px); s = px / w; y, x = np.mgrid[:S[0], :S[1]].astype("f4"); u, v = x / s, y / s; c = lambda t: np.array(M.srgb(t)); one = np.ones((*S, 3), "f4"); flat = np.zeros(S, "f4")
        font = lambda size, f="georgiab.ttf": ImageFont.truetype("C:/Windows/Fonts/" + f, int(size * s))
        if kind == "casino_fans":        # fans that lie over each other like scales
            R = w / 4; k = one * c(q["a"]); done = np.zeros(S, bool); L = flat.copy()
            for row in range(13, -5, -1):
                cy = row * R / 2; cx = (np.round((u - (row % 2) * R) / (2 * R)) * 2 + row % 2) * R; d = np.hypot(u - cx, v - cy) / R; a = np.arctan2(u - cx, cy - v); m = (d < 1) & ~done & (v <= cy + R); done |= m; near = lambda r, b: np.exp(-((d - r) / b) ** 4); ray = np.exp(-((np.abs(((a / math.pi * 14) % 1) - .5) * 2 - 0) / .32) ** 4) * (d > .4) * (d < .74); line = np.clip(near(.965, .022) + .75 * near(.8, .014) + .55 * near(.36, .016), 0, 1)
                t = one * c(q["a"]); t = M.mix(t, one * c(q["b"]), np.clip(ray + near(.88, .05) * .8 + (d < .34) * .7, 0, 1) * .8); t = M.mix(t, one * c(q["c"]), line * .78); k[m] = t[m]; L[m] = line[m]
            pile = M.noise(.9, 12, S); k = k * (1 + .07 * pile[..., None]) * (1 + .07 * M.noise(70, 13, S)[..., None]); return np.clip(k, 0, 1), .05 * pile + .04 * L, np.full(S, .93, "f4")
        I = Image.new("RGB", (S[1], S[0])); D = ImageDraw.Draw(I); P = lambda *a: [(p * s, r * s) for p, r in a]; G, IV, IN = "#d3a455", "#efe2c6", "#1d2326"; text = lambda at, t, size, col, f="georgiab.ttf": D.text((at[0] * s, at[1] * s), t, font=font(size, f), fill=col, anchor="mm"); star = lambda cx, cy, r, n, q_, col: D.polygon(P(*[(cx + (r if i % 2 == 0 else r * q_) * math.sin(math.pi * i / n), cy - (r if i % 2 == 0 else r * q_) * math.cos(math.pi * i / n)) for i in range(2 * n)]), fill=col)
        def done(rough=.6, soft=.02): k = np.asarray(I).astype("f4") / 255; return np.clip(k * (1 + soft * M.noise(3, 3, S)[..., None]) * (1 + 2 * soft * M.noise(90, 4, S)[..., None]), 0, 1), flat, np.full(S, rough, "f4")
        if kind == "casino_night":        # painted sky: deep blue green, golden stars, never a row
            D.rectangle((0, 0, *S[::-1]), fill="#2f6c73"); r = np.random.default_rng(7); pts = []
            while len(pts) < 46:
                p = r.uniform(14, w - 14, 2)
                if all(math.dist(p, o) > 52 for o in pts): pts.append(p); i = len(pts); star(*p, (11, 7.5, 6, 5)[0 if i < 5 else 1 if i < 14 else 2 + i % 2], 8 if i < 14 else 4, .36, "#e2b565")
            for p in r.uniform(5, w - 5, (170, 2)): D.ellipse([(p[0] - .9) * s, (p[1] - .9) * s, (p[0] + .9) * s, (p[1] + .9) * s], fill="#c9a260")
            k, h_, ro = done(.7); return np.clip(k * (1 + .16 * M.noise(150, 5, S)[..., None]), 0, 1), h_, ro
        if kind == "casino_board":        # the 25 groups of the animal lottery with their names, painted by hand
            N = "AVESTRUZ ÁGUIA BURRO BORBOLETA CACHORRO CABRA CARNEIRO CAMELO COBRA COELHO CAVALO ELEFANTE GALO GATO JACARÉ LEÃO MACACO PORCO PAVÃO PERU TOURO TIGRE URSO VEADO VACA".split(); D.rectangle((0, 0, *S[::-1]), fill="#20352f"); cw, ch = w / 5, h / 5
            for i, n in enumerate(N):
                a, b = i % 5 * cw, i // 5 * ch; D.rounded_rectangle([(a + 2.5) * s, (b + 2.2) * s, (a + cw - 2.5) * s, (b + ch - 2.2) * s], 3 * s, fill=("#ead9b4", "#e3cc9f", "#eedfc0")[(i * 7) % 3], outline=G, width=int(.9 * s)); D.ellipse([(a + 7) * s, (b + 6) * s, (a + 30.2) * s, (b + ch - 6) * s], fill=("#7c2422", "#1f5a4b", "#2a2e31")[i % 3]); text((a + 18.6, b + ch / 2 - .6), f"{i + 1:02d}", 15, "#f0dfb6"); text((a + 53, b + ch / 2), n, 9.4 if len(n) < 8 else 7.4, "#33201a")
            return done(.45)
        D.rectangle((0, 0, *S[::-1]), fill=IV); i = int(kind[-1]); base = ("#17383d", "#6d2421", "#23443b")[i - 1]; D.rectangle([2 * s, 2 * s, (w - 2) * s, (h - 2) * s], fill=base); D.rectangle([3 * s, 3 * s, (w - 3) * s, (h - 3) * s], outline=G, width=int(.5 * s))
        if i == 1: D.ellipse([12 * s, 8 * s, 32 * s, 28 * s], fill="#f0dca8"); D.polygon(P((3.5, 47), (9, 40), (15, 38), (19, 27), (23, 22), (28, 24), (31, 33), (35, 39), (40.5, 43), (40.5, 50), (3.5, 50)), fill="#0e2024"); D.rectangle([3.5 * s, 49 * s, 40.5 * s, 52 * s], fill="#3f7c78"); D.line(P((3.5, 33), (23, 22.4)), fill=G, width=int(.3 * s)); text((22, 56), "RIO", 7, IV); text((22, 61), "À MEIA-NOITE", 3.2, G)
        if i == 2: [star(22, 27, r, 16, .55, col) for r, col in ((19, "#8d3a2c"), (14, G))]; D.ellipse([13 * s, 18 * s, 22.4 * s, 28 * s], fill=IN); D.ellipse([21.6 * s, 18 * s, 31 * s, 28 * s], fill=IN); D.polygon(P((22, 9), (30.4, 21.4), (13.6, 21.4)), fill=IN); D.polygon(P((22, 24), (26, 36), (18, 36)), fill=IN); text((22, 47), "CLUBE", 6.4, IV); text((22, 54), "BACARÁ  ROLETA", 3.3, G); text((22, 59.4), "TODAS AS NOITES", 2.9, IV)
        if i == 3: D.pieslice([8 * s, -2 * s, 36 * s, 26 * s], 0, 180, fill=G); D.rectangle([21.2 * s, 25 * s, 22.8 * s, 42 * s], fill=G); D.ellipse([14 * s, 40 * s, 30 * s, 44 * s], fill=G); [D.ellipse([(a - r) * s, (b - r) * s, (a + r) * s, (b + r) * s], fill=IV) for a, b, r in ((16, 9, 1.3), (22, 6, 1.7), (27, 10, 1.1), (19, 14, 1), (25, 16, 1.4), (31, 5.6, .9), (13, 5.6, .9))]; text((22, 51.5), "BAILE", 7, IV); text((22, 58.6), "1 DE MAIO", 4, G)
        return done(.7)
    new.casino = True; return new
for m_ in (sys.modules.get("__main__"), sys.modules.get("materials")):        # materials.py runs as __main__ when it writes them
    if m_ and hasattr(m_, "MATS") and hasattr(m_, "draw") and not hasattr(m_.draw, "casino"): m_.draw = draw(m_.draw, m_)
# ================================================================ the oval of the hall
Z, TOP = -560, -130; V = [(980 * math.cos(math.radians(7.5 * i)), (1400 if i < 24 else 1030) * math.sin(math.radians(7.5 * i))) for i in range(48)]; OVAL = Polygon(V); CX = 452; STAIR = rect(CX, 580, CX + 360, 1000); WHEEL = Point(0, 0); GAME = rect(-450, 610, 450, 1110)
un = lambda x, y: (lambda l: (x / l, y / l))(math.hypot(x, y)); add = lambda p, d, t: (p[0] + d[0] * t, p[1] + d[1] * t); deg = lambda d: math.degrees(math.atan2(d[1], d[0]))
def inward(i):
    """the direction from corner i of the hall into the room"""
    a, b = V[i - 1], V[(i + 1) % 48]; d = un(b[0] - a[0], b[1] - a[1]); return (-d[1], d[0])
def bay(i): a, b = V[i % 48], V[(i + 1) % 48]; return (*a, *un(b[0] - a[0], b[1] - a[1])), math.dist(a, b)        # wall between two corners as a frame: s runs from corner i, the room is on its left
def inset(d): return OVAL.buffer(-d, join_style=2)
def circle(r, n=96): return Point(0, 0).buffer(r, n // 4)
def wall_prop(k, name, i, s, d=0, z=Z, size=1., **o): f, L = bay(i); x, y, _ = k.on(f, s, d, 0); return k.prop(name, x, y, z, deg((-f[3], f[2])), size, **o)
def bulbs(k, points, r=2.6, mat="lit", n=8):
    """many round lamps as ONE mesh"""
    F = []; w = [(r * .75, -r * .7), (r, 0), (r * .75, r * .7)]; A = [2 * math.pi * i / n for i in range(n)]; uv = ((1, 0, 0, 0), (0, 1, 0, 0), 64, 64)
    for x, y, z in points:
        R = [[(x + q * math.cos(a), y + q * math.sin(a), z + h) for a in A] for q, h in w]
        for p, q in zip(R, R[1:]):
            for i in range(n): j = (i + 1) % n; c = [p[i], p[j], q[j], q[i]]; m = [sum(t[e] for t in c) / 4 - (x, y, z)[e] for e in range(3)]; F.append((un3(m), c, 0, uv))
        for p, e in ((R[0], -1), (R[-1], 1)): t = (x, y, z + e * r); F += [(un3([(p[i][g] + p[(i + 1) % n][g] + t[g]) / 3 - (x, y, z)[g] for g in range(3)]), [p[i], p[(i + 1) % n], t], 0, uv) for i in range(n)]
    return k.mesh(F, [mat], smooth=.8) if F else None
def un3(v): l = math.sqrt(sum(a * a for a in v)) or 1; return tuple(a / l for a in v)
def inlay(k, shapes, z, up, mat, gap=.15):
    """many flat pieces of one stone in a floor as ONE mesh, a hair of joint between them"""
    F = []; n_ = "materials/tools/toolsnodraw.vmat"; t = k.uv((0, 0, 1), mat)
    for p in shapes:
        p = p.buffer(-gap, join_style=2)
        for q in getattr(p, "geoms", [p]):
            if q.geom_type != "Polygon" or q.area < 2: continue
            c = list(shapely.geometry.polygon.orient(q).exterior.coords)[:-1]; F += [((0, 0, 1), [(*a, z + up) for a in c], 0, t), ((0, 0, -1), [(*a, z + .1) for a in c], 1, t)]
            for a, b in zip(c, c[1:] + c[:1]): d = un(b[0] - a[0], b[1] - a[1]); F.append(((d[1], -d[0], 0), [(*a, z + .1), (*b, z + .1), (*b, z + up), (*a, z + up)], 0, t))
    return k.mesh(F, [mat, n_])
def wedge(r0, r1, a0, a1, n=1): a0, a1 = math.radians(a0), math.radians(a1); A = [a0 + (a1 - a0) * i / n for i in range(n + 1)]; return Polygon([(r0 * math.cos(a), r0 * math.sin(a)) for a in A] + [(r1 * math.cos(a), r1 * math.sin(a)) for a in A[::-1]])
def line(k, p, z, up, w=3, mat="brass"): k.floor(p.buffer(0).exterior.buffer(w / 2, join_style=2), z, mat, up=up)        # a metal strip in the floor
def steps(k, a, u, w, z0, z1, inset):
    """carpet over steps that go down (the kit puts stone and carpet into the same plane there). The steps themselves are walnut by the style, the last ones reach below the floor and get their wood here"""
    n = math.ceil((z0 - z1) / 8); h = (z0 - z1) / n; l = (-u[1], u[0]); s = 1 if w > 0 else -1
    for i in range(n - 1):
        t = z0 - h * (i + 1)
        for d0, d1, m, e in ((s * inset, w - s * inset, "casino_carpet", .9), *(((-.3 * s, w + .3 * s, "walnut", .45),) if t < Z + 12 else ())): X = [(a[0] + u[0] * p + l[0] * d, a[1] + u[1] * p + l[1] * d) for p, d in ((14 * i + .8, d0), (14 * i + 14 + e * .8, d1))]; k.box((*map(min, *X), t - h + .1), (*map(max, *X), t + e), m, .25)
def post(k, f, s0, s1, d0, d1, z0, z1, mat): k.plate(f, rect(s0, z0, s1, z1), d0, d1, mat, solid=True)        # people bump into it
CLIP = "materials/tools/toolsplayerclip.vmat"
def panel(k, f, s0, s1, z0, z1, d, mat="walnut", field="walnut_dark"):
    """a framed field on a wall: field, and a raised moulding around it"""
    up = (-f[3], f[2], 0); k.box_on(f, s0, s1, d - .2, d + .5, z0, z1, field); k.sweep([k.on(f, *q) for q in ((s1, d, z0), (s1, d, z1), (s0, d, z1), (s0, d, z0))], [(0, 0), (0, 1.8), (2, 1.6), (3.4, .2), (3.4, 0)], mat, up, closed=True)
def portal(k, a, b, z, h, deep=14, w=15, out=8):
    """walnut frame with a line of brass and bulbs around an opening of the hall, a and b = its two sides on the wall (against the clock)"""
    L = math.dist(a, b); f = (*a, *un(b[0] - a[0], b[1] - a[1])); up = (-f[3], f[2], 0)
    for s0, s1 in ((-w, .6), (L - .6, L + w)): post(k, f, s0, s1, -deep, out, z, z + h + 1, "walnut"); k.box_on(f, s0 - 1, s1 + 1, 1 - deep, out + 1.4, z, z + 9, "walnut_dark"); k.box_on(f, s0 + 6.4, s1 - 6.4, out - .2, out + .9, z + 14, z + h - 8, "brass")
    k.box_on(f, -w - 2, L + w + 2, -deep, out + 2, z + h - .6, z + h + 13, "walnut"); k.box_on(f, -w - 4, L + w + 4, -deep, out + 5, z + h + 13, z + h + 17, "walnut_dark"); k.box_on(f, -w, L + w, out + 1.8, out + 2.9, z + h + 2, z + h + 3.4, "brass"); n = max(3, round(L / 17)); bulbs(k, [k.on(f, L * (i + .5) / n, out + 3.4, z + h + 8) for i in range(n)], 2.2); return f, L
# ================================================================ MIDNIGHT CLUB. The one thing: daylight falls through the Eye and its crown of lamps onto a star of marble
PIER = [0, 2, 4, 8, 10, 14, 16, 18, 20, 22, 32, 34, 38, 42, 44, 46]; CORBEL = [12, 24, 26, 28, 30, 36, 40]        # every second corner. CORBEL: only the upper part, a door, the bar or the board is below
def joint(i): return add(V[i], inward(i), 84)        # here the arm of a pier ends and the beam of the ceiling begins
def club_floor(k):
    bar = BAR.buffer(1); free = lambda p: p.difference(unary_union([STAIR.intersection(rect(620, 672, 644, 928)), rect(-952, 148, -808, 232), STAGE.buffer(.5), bar, BOOTH.buffer(.5), FLIGHT3])).buffer(0); ring = lambda a, b: circle(a).difference(circle(b)); g = GAME.buffer(30, join_style=2)
    k.floor(free(OVAL.buffer(-.5).difference(inset(118)).difference(g)), Z, "parquet_dark", up=1.5); k.floor(free(inset(118).difference(inset(126)).difference(g)), Z, "marble_black", up=1.5); k.floor(free(inset(125).difference(inset(128)).difference(g)), Z, "brass", up=1.9)
    # the place of the wheel
    k.floor(ring(574, 566), Z, "brass", up=2.2); k.floor(ring(567, 462), Z, "marble_black", up=1.8); inlay(k, [wedge(474, 556, 360 / 37 * i + .7, 360 / 37 * (i + 1) - .7, 3) for i in range(37) if i % 2 == 0 and i], Z, 2.2, "marble"); inlay(k, [wedge(474, 556, 360 / 37 * i + .7, 360 / 37 * (i + 1) - .7, 3) for i in range(37) if i % 2], Z, 2.2, "casino_wine"); inlay(k, [wedge(474, 556, .7, 360 / 37 - .7, 3)], Z, 2.2, "marble_sea"); k.floor(ring(464, 457), Z, "brass", up=2.5)
    k.floor(circle(458), Z, "marble_sea", up=1.6); star = lambda r, q, n, a0=0: [(lambda a, b: [Polygon([(0, 0), (r * math.cos(a), r * math.sin(a)), (q * math.cos(a + b), q * math.sin(a + b))]), Polygon([(0, 0), (r * math.cos(a), r * math.sin(a)), (q * math.cos(a - b), q * math.sin(a - b))])])(math.radians(a0 + 360 * i / n), math.pi / n) for i in range(n)]
    k.floor(ring(420, 414), Z, "brass", up=2.); A = star(446, 190, 16, 11.25); S = star(400, 110, 8); hide = unary_union([p for q in S for p in q]).buffer(.2); mid = circle(74); cut = lambda L, j, *w: [q[j].difference(unary_union(w)) for q in L]
    for L, a, b, w in ((A, "marble_black", "brass_old", (hide, mid)), (S, "marble", "casino_wine", (mid,))): inlay(k, cut(L, 0, *w), Z, 2.3, a, .25); inlay(k, cut(L, 1, *w), Z, 2.3, b, .25)
    k.floor(ring(74, 68), Z, "brass", up=2.6); k.floor(circle(68.5), Z, "marble_black", up=2.3); k.floor(ring(46, 43), Z, "brass", up=2.7); k.floor(Point(0, 0).buffer(30, 6), Z, "brass", up=2.7)
    # the place of the tables in the north: a green carpet in a frame of wood and brass
    k.floor(free(g.difference(GAME.buffer(6)).difference(circle(575))), Z, "parquet_dark", up=1.6); k.floor(free(GAME.buffer(6, join_style=2).difference(GAME.buffer(2, join_style=2))), Z, "brass", up=2.); k.floor(free(GAME.buffer(2.1, join_style=2)), Z, "casino_green", up=1.7); k.floor(free(g.buffer(3, join_style=2).difference(g.buffer(-.7, join_style=2)).difference(circle(575))), Z, "brass", up=2.)
def club_walls(k):
    import house; W = k.walls("MIDNIGHT CLUB")
    shelf = [(0, -432), (2, -431.6), (4, -427), (12, -424), (25, -422), (28, -420), (29.5, -416), (29.5, -412), (27, -410), (0, -410)]
    for way, closed in house.runs(W, -429, -408): k.sweep([(*p, 0) for p in way], shelf, "walnut", closed=closed, wall=True); k.sweep([(*p, -434.5) for p in way], [(0, 0), (1.8, .4), (1.8, 2), (0, 2.4)], "brass", closed=closed, wall=True)
    for j, (way, closed) in enumerate(house.runs(W, -408, -145)): way = [p for n, p in enumerate(way) if n == 0 or math.dist(p, way[n - 1]) > 2]; k.rock(way if math.dist(way[0], way[1]) > 8 else way[1:], -411, -131.5, "casino_rock", 20, 46, 13 + j, closed)
    for i in PIER: d = inward(i); k.prop("mi_casino_pier", *add(V[i], d, .6), Z, deg(d)); w = (-d[1], d[0]); k.slab(Polygon([add(add(V[i], d, a), w, b) for a, b in ((-1, -17), (7, -17), (7, 17), (-1, 17))]), Z, -424, CLIP, solid=True)
    for i in CORBEL: d = inward(i); k.prop("mi_casino_corbel", *add(V[i], d, .6), Z, deg(d))
    # doors
    on = lambda i, s: k.on(bay(i)[0], s, 0, 0)[:2]
    portal(k, on(35, 38), on(36, 90), Z, 130); portal(k, on(29, 14), on(30, 43), Z, 130); portal(k, on(39, 118), on(41, 58), Z, 130); f = (-966, 230, 0, -1)
    for s0, s1 in ((-16, .6), (79.4, 96)): post(k, f, s0, s1, -8, 20, Z, -350, "walnut"); k.box_on(f, s0 + 6.6, s1 - 6.6, 19.8, 21, Z + 12, -352, "brass")
    k.box_on(f, -18, 98, -8, 24, -360.6, -340, "walnut"); bulbs(k, [k.on(f, 10 + 15 * i, 25, -350) for i in range(5)], 2.2); steps(k, (-950, 230), (1, 0), -80, -480, -560, 9)
    f, L = bay(22); k.rock([k.on(f, 120, 0, 0)[:2], V[23], k.on(bay(23)[0], 50, 0, 0)[:2]], -341, -131.5, "casino_rock", 18, 46, 9)
def club_ceiling(k):
    hole = STAIR.buffer(14, join_style=2); edge = STAIR.buffer(3.7, join_style=2); band = OVAL.buffer(-.5).difference(inset(92)).difference(edge).difference(BOOTH.buffer(1)); ring = lambda a, b: Point(0, 0).buffer(a, 24).difference(Point(0, 0).buffer(b, 24 if b > 160 else 8))
    k.slab(band, -143, TOP - .2, "walnut"); inner = inset(88).difference(edge.buffer(.5, join_style=2)); [k.slab(p, -149, TOP - .3, "walnut_dark") for p in (inner.difference(inset(104)),)]; k.slab(inset(30).difference(inset(33)).difference(edge.buffer(.5, join_style=2)), -144.2, -142.8, "brass"); k.slab(inset(78).difference(inset(81)).difference(edge.buffer(.5, join_style=2)), -144.2, -142.8, "brass"); k.slab(inset(94).difference(inset(97)).difference(edge.buffer(.5, join_style=2)), -150.2, -148.8, "brass")
    k.slab(hole.difference(STAIR.buffer(-.6, join_style=2)).intersection(inset(1)), -147, TOP - .4, "walnut"); k.slab(STAIR.buffer(8, join_style=2).difference(STAIR.buffer(5, join_style=2)).intersection(inset(1)), -148.2, -146.8, "brass")
    ribs = []
    for i in range(0, 48, 2): a = joint(i); t = math.atan2(a[1], a[0]); b = (322 * math.cos(t), 322 * math.sin(t)); d = un(b[0] - a[0], b[1] - a[1]); ribs.append(LineString([add(a, d, 8), b]))
    for l in ribs: [k.slab(l.buffer(w, cap_style=2).difference(hole.buffer(-.3)).difference(inset(92).exterior.buffer(2)), z0, z1, m) for w, z0, z1, m in ((7, -143, TOP - .5, "walnut"), (1.2, -144.2, -142.8, "brass"))]
    k.slab(ring(340, 306), -152, TOP - .6, "walnut"); k.slab(ring(332, 328), -153.2, -151.8, "brass"); k.slab(ring(316, 312), -153.2, -151.8, "brass"); k.slab(ring(307, 176), -133, TOP - .6, "casino_velvet"); inlay2 = [Polygon([(180 * math.cos(a - .05), 180 * math.sin(a - .05)), (180 * math.cos(a + .05), 180 * math.sin(a + .05)), (r * math.cos(a), r * math.sin(a))]) for i in range(48) for a, r in [(2 * math.pi * i / 48, 300 if i % 2 == 0 else 246)]]; [k.slab(p, -135, -132.8, "gilded") for p in inlay2]
    k.slab(ring(182, 158), -142, TOP - .6, "walnut"); k.slab(ring(166, 150.1), -149, TOP - .7, "brass")
    c = list(shapely.geometry.polygon.orient(Point(0, 0).buffer(150, 8)).exterior.coords)        # the shaft of the Eye: brass and mirrors, two rings of bulbs
    for i, (a, b) in enumerate(zip(c, c[1:])): l = math.dist(a, b); k.plate((*a, *un(b[0] - a[0], b[1] - a[1])), rect(.02, TOP + .1, l - .02, -13), 0, 1.4, "brass_old" if i % 2 else "mirror")
    for z in (-118, -72, -28): k.sweep([(*p, z) for p in c[:-1]], [(1, -2.4), (3, -2), (3.8, 0), (3, 2), (1, 2.4)], "brass", closed=True); bulbs(k, [((145 - 1.2) * math.cos(a), (145 - 1.2) * math.sin(a), z) for a in [2 * math.pi * (i + .5) / 32 for i in range(32)]], 2.5)
    k.prop("mi_casino_crown", 0, 0, -130.8)
    for i in range(0, 48, 2):        # strings of bulbs from the piers to the crown
        a = (*joint(i), -152); t = math.atan2(a[1], a[0]) + .09; b = (294 * math.cos(t), 294 * math.sin(t), -191); L = LineString([a[:2], b[:2]])
        if L.intersects(hole) or i in (4, 8): continue
        n = max(5, round(L.length / 46)); P = [tuple(u + (v - u) * j / (2 * n) for u, v in zip(a, b)) for j in range(2 * n + 1)]; P = [(x, y, z - (26 + L.length * .05) * (1 - (2 * j / (2 * n) - 1) ** 2)) for j, (x, y, z) in enumerate(P)]; k.tube(P, .45, "black", 5); k.many([((x - .8, y - .8, z - 2.6), (x + .8, y + .8, z + .4)) for x, y, z in P[1:-1:2]], "black"); bulbs(k, [(x, y, z - 4.6) for x, y, z in P[1:-1:2]], 2.5)
# ---- the bar in the west
off = lambda i, d: add(V[i], inward(i), d / math.cos(math.radians(3.7))); strip = lambda d0, d1, a=24, b=28: Polygon([off(i, d0) for i in range(a, b + 1)] + [off(i, d1) for i in range(b, a - 1, -1)]); BAR = strip(0, 86)
def bar(k):
    for i in range(24, 28): wall_prop(k, "mi_casino_backbar", i, bay(i)[1] / 2, .8 + 1)
    for i in range(24, 29):        # narrow pillars where two bays meet
        d = inward(i); c = add(V[i], d, 9); k.box((c[0] - 9.5, c[1] - 9, Z), (c[0] + 9.5, c[1] + 9, -431), "walnut", .5, yaw=deg(d)); c = add(V[i], d, 18.4); k.box((c[0] - .5, c[1] - 2, Z + 12), (c[0] + .5, c[1] + 2, -440), "brass", .2, yaw=deg(d))
    for i in range(24, 28): q = lambda d0, d1: Polygon([off(i, d0), off(i + 1, d0), off(i + 1, d1), off(i, d1)]); k.slab(q(62, 82), Z, Z + 42, "walnut", solid=True); k.slab(q(1, 62), Z, TOP, "materials/tools/toolsplayerclip.vmat", solid=True)
    way = [(*off(i, 72), Z + 42) for i in range(24, 29)]; k.sweep(way, [(-13, 0), (13.5, 0), (14.6, 1), (14.6, 2.6), (13.6, 3.6), (-13, 3.6), (-14, 2.6), (-14, 1)], "marble_black"); foot = [(*off(i, 82), Z) for i in range(24, 29)]; k.sweep(foot, [(0, 0), (1.6, 0), (1.6, 7), (.8, 8), (0, 8)], "walnut_dark"); k.sweep([(*p[:2], Z + 38) for p in foot], [(0, 0), (1.2, .4), (1.2, 2), (0, 2.4)], "brass"); k.tube([(*off(i, 92), Z + 9) for i in range(24, 29)], 1.1, "brass", 10)
    for i in range(24, 28):
        a, b = off(i, 82), off(i + 1, 82); L = math.dist(a, b); f = (*a, *un(b[0] - a[0], b[1] - a[1])); n = 4
        for j in range(n): panel(k, f, 7 + (L - 8) / n * j, (L - 8) / n * (j + 1) + 1, Z + 11, Z + 35, 0, field="casino_velvet")
        for s in (6, L / 2, L - 6): k.tube([k.on(f, s, 0, Z + 9), k.on(f, s, 10, Z + 9)], .7, "brass", 8)
    for i, s in ((24, 1), (28, -1)):        # the two ends are closed
        d = inward(i); t = (d[1] * s, -d[0] * s); c = V[i]; f = (*add(c, d, 0 if s > 0 else 85), *(d if s < 0 else d)); q = Polygon([add(c, d, 1), add(c, d, 84), add(add(c, d, 84), t, -6), add(add(c, d, 1), t, -6)]); k.slab(q, Z, Z + 42.5, "walnut", solid=True); k.slab(q.buffer(1.2, join_style=2).difference(strip(56, 90)), Z + 42, Z + 45.6, "marble_black")
    for j in range(9): i, s = 24 + j * 4 // 9, (j * 4 / 9) % 1; a, b = off(i, 110), off(i + 1, 110); p = (a[0] + (b[0] - a[0]) * (.1 + .8 * s), a[1] + (b[1] - a[1]) * (.1 + .8 * s)); p = add(p, inward(i), 9 if j in (3, 7) else 0); k.prop("mi_casino_stool", *p, Z + 1.5, 37 * j)
    top = Z + 45.55; put = lambda i, s, d, name, yaw=0, size=1., z=top, **o: k.prop(name, *k.on((*off(i, 72), *bay(i)[0][2:]), s, d, 0)[:2], z, yaw, size, **o)
    put(25, 60, 0, "CashRegister_01", deg(inward(25)) + 180, .9, solid=False); put(24, 62, 2, "brass_goblets", 20); put(26, 30, -2, "wine_bottles_01", 200); put(26, 88, 2, "h_lamp_desk", deg(inward(26)) + 180); put(24, 24, -1, "h_lamp_desk", deg(inward(24)) + 180); put(27, 70, 1, "brass_vase_02", 0, .8)
# ---- the board of the animals in the north
BOOTH = rect(-216, 1304, 216, 1400).intersection(OVAL)
def booth(k):
    k.slab(BOOTH, Z, TOP - .1, "walnut", solid=True); f = (0, 1304, -1, 0); up = (0, -1, 0); k.box((-200, 1296, -470), (200, 1304.2, -380), "casino_enamel", solid=True); frame = lambda s, z0, z1, d, w, mat: k.sweep([k.on(f, *q) for q in ((s, d, z0), (s, d, z1), (-s, d, z1), (-s, d, z0))], [(0, 0), (0, w * .55), (-w * .4, w * .7), (-w, w * .4), (-w, 0)], mat, up, closed=True)
    k.plate(f, rect(-200, -372, 200, -196), 0, 2, "casino_board", at=(200, -196), fit=(400, 176)); frame(201, -373, -195, 1, 9, "gilded"); frame(201, -471, -379, 7, 7, "brass"); frame(214, -484, -184, .1, 11, "walnut_dark")
    P = [k.on(f, s, 3.4, z) for s in (-211.4, 211.4) for z in np.linspace(-478, -190, 15)] + [k.on(f, s, 3.4, z) for s in np.linspace(-195, 195, 19) for z in (-186.6, -481.4)]; bulbs(k, P, 2.3)
    k.plate(f, [(-120, -183.5), (120, -183.5), (104, -166), (60, -152), (0, -147), (-60, -152), (-104, -166)], 0, 5, "walnut_dark"); k.text("LOTERIA DA CASA", 0, 1298.4, -169, 270, 34)
    for s in (-120, 0, 120): k.tube([k.on(f, s, 0, -178), k.on(f, s, 20, -170), k.on(f, s, 34, -178)], .9, "brass", 8); k.lathe(*k.on(f, s, 34, -190), [(7, 0), (6.4, 3), (2, 9), (1, 12)], "casino_enamel", 16); k.ball(*k.on(f, s, 34, -190), 3, "lit", 10, 6); k.lamp(*k.on(f, s, 36, -198), 1500, 600, WARM)
    for s in (-176, -108, 108, 176): panel(k, f, s - 30, s + 30, Z + 14, -492, .1, field="casino_velvet")
    k.box_on(f, -216, 216, 0, 2.4, Z, Z + 9, "walnut_dark")
    k.box((-60, 1256, Z), (60, 1303.3, -522.2), "walnut", solid=True); g = (0, 1256, -1, 0); k.box_on(g, -61, 61, 0, 1.2, Z, Z + 5, "walnut_dark"); [panel(k, g, s - 17.5, s + 17.5, Z + 8, -525, .1) for s in (-39, 0, 39)]; [k.ball(*k.on(g, s, 1.6, -541), 1.3, "brass", 8, 6) for s in (-39, 0, 39)]
# ---- the stage of the band
STAGE = Point(-745, 1010).buffer(245, 12).intersection(OVAL.buffer(-.3)); SH = 16
def stage(k):
    rim = Point(-745, 1010).buffer(245, 12).exterior.intersection(OVAL.buffer(-1)); rim = max(getattr(shapely.line_merge(rim), "geoms", [shapely.line_merge(rim)]), key=lambda l: l.length); c = list(rim.coords); c = c if Point(-600, 800).distance(Point(add(c[len(c) // 2], un(c[len(c) // 2][0] + 745, c[len(c) // 2][1] - 1010), 9))) < Point(-600, 800).distance(Point(c[len(c) // 2])) else c
    k.slab(STAGE, Z, Z + SH, "planks", "casino_velvet", solid="default"); out = 1 if (c[1][0] - c[0][0]) * (c[0][1] - 1010) - (c[1][1] - c[0][1]) * (c[0][0] + 745) > 0 else -1; c = c if out > 0 else c[::-1]
    k.sweep([(*p, Z + SH) for p in c], [(-8, .6), (1.8, .6), (2.6, -.6), (2.4, -3), (0, -4), (0, -.2), (-8, -.2)], "brass"); k.sweep([(*p, Z) for p in c], [(-.7, 0), (1.4, 0), (1.4, 3.4), (-.7, 4)], "walnut_dark"); l = LineString(c); n = round(l.length / 24); bulbs(k, [(*l.interpolate(l.length * (i + .5) / n).buffer(.01).centroid.coords[0], Z + 8.4) for i in range(n)], 3.2)
    mid = V[18]; d = inward(18); x0 = (mid[0], mid[1]); at = lambda a, b: add(add(mid, d, a), (-d[1], d[0]), b)        # a = from the wall to the hall, b = to the left of it
    way = V[16:21]; full = LineString(way); I = full.intersection(STAGE.buffer(1)); s0, s1 = sorted(full.project(Point(q)) for q in (list(getattr(I, "geoms", [I])[0].coords)[0], list(getattr(I, "geoms", [I])[-1].coords)[-1])); s0 += 24; s1 -= 24; m = round((s1 - s0) / 5); Q = []
    for j in range(m + 1): s = s0 + (s1 - s0) * j / m; p = full.interpolate(s); e = full.interpolate(min(full.length, s + 2)); e0 = full.interpolate(max(0, s - 2)); t = un(e.x - e0.x, e.y - e0.y); Q.append(add((p.x, p.y), (-t[1], t[0]), 17 + 3.4 * math.sin(j * 1.25) + 1.2 * math.sin(j * .37)))
    k.sweep([(*p, 0) for p in Q], [(0, Z + SH + .3), (1, Z + SH + .3), (1, -430), (0, -430)], "casino_velvet"); k.sweep([(*p, Z + SH + 4) for p in Q], [(-.5, 0), (1.6, 0), (1.6, 5), (-.5, 5)], "gilded")
    rail = [add((full.interpolate(s).x, full.interpolate(s).y), inward(round(16 + 4 * s / full.length)), 17) for s in np.linspace(s0 - 5, s1 + 5, 7)]; k.tube([(*p, -432) for p in rail], 1.4, "brass", 8); [k.tube([(*p, -432), (*add(p, inward(16 + j), -17), -432)], 1, "brass", 6) for p, j in ((rail[1], 1), (rail[3], 2), (rail[5], 3))]; [k.ball(*p, -432, 2.6, "brass", 10, 6) for p in (rail[0], rail[-1])]
    # the shell behind the singer: a fan of ivory and brass with bulbs
    c0 = at(36, 0); f = (*c0, d[1], -d[0]); z = Z + SH; f = (*c0, -d[1], d[0]) if (-(d[0]) * d[0] - d[1] * d[1]) > 0 else f; n = 7
    for i in range(n):
        a, b = math.radians(8 + 164 / n * i + 1), math.radians(8 + 164 / n * (i + 1) - 1); r = 92 + 12 * math.sin((a + b) / 2); m_ = (a + b) / 2; k.plate(f, [(14 * math.cos(a), z + 9 + 14 * math.sin(a)), (r * math.cos(a), z + 9 + r * math.sin(a)), ((r + 6) * math.cos(m_), z + 9 + (r + 6) * math.sin(m_)), (r * math.cos(b), z + 9 + r * math.sin(b)), (14 * math.cos(b), z + 9 + 14 * math.sin(b))], 0, 3 + (i % 2), "ivory" if i % 2 == 0 else "gilded")
    k.plate(f, [(-96, z), (96, z), (94, z + 24), (-94, z + 24)], -3, 6, "walnut"); k.box_on(f, -96, 96, 5.8, 7, z + 19, z + 21, "brass"); bulbs(k, [k.on(f, (86 + 10 * math.sin(a)) * math.cos(a), 5.4, z + 9 + (86 + 10 * math.sin(a)) * math.sin(a)) for a in [math.radians(20 + 164 / 7 * (i + .5) - 12) for i in range(7)]], 2.4)
    k.text("MIDNIGHT CLUB", *k.on(f, 0, 7, z + 10), deg((-f[3], f[2])), 26); y = deg(d); g = lambda a, b, name, turn=0, **o: k.prop(name, *at(a, b), z, y + turn, **o); g(82, 46, "mi_casino_drums", -14); g(74, -62, "mi_casino_bass", 16); g(140, -6, "mi_casino_mic"); [g(a, b, "mi_casino_stand", t) for a, b, t in ((118, -66, 10), (112, -100, 24), (128, 78, -18))]
# ---- tables, machines, wheel of fortune, cashier, pictures
def game_table(k, x, y, yaw, seed, empty=()):
    """a card table, its dealer stands at the wall side. yaw = direction from the wall into the hall"""
    R = np.random.default_rng(seed); u = (math.cos(math.radians(yaw)), math.sin(math.radians(yaw))); w = (-u[1], u[0]); k.prop("mi_casino_table", x, y, Z + 1., yaw); k.prop("mi_casino_lamp", x, y, TOP - .6, yaw); k.lamp(x, y, Z + 86, 1600, 500, WARM)
    for j, (a, b, t) in enumerate(((45, 23, 180), (45, -23, 180), (0, 67, 270), (0, -67, 90))):
        if j in empty: continue
        o = float(R.uniform(0, 3)) + (16 if j == seed % 4 else 0); l = math.hypot(a, b) if a else 1; a += o * (a > 0); b += o * (b / abs(b)) * (a == 0); k.prop("mi_casino_chair", x + u[0] * a + w[0] * b, y + u[1] * a + w[1] * b, Z + 1., yaw + t + float(R.uniform(-9, 9)) + (22 if j == seed % 4 else 0))
def poster(k, f, s, z, n):
    o = f[0] * f[2] + f[1] * f[3] + s + 22; up = (-f[3], f[2], 0); q = [k.on(f, *c) for c in ((s - 22, 1.9, z), (s + 22, 1.9, z), (s + 22, 1.9, z + 66), (s - 22, 1.9, z + 66))]; b = [k.on(f, *c) for c in ((s - 22, .5, z), (s + 22, .5, z), (s + 22, .5, z + 66), (s - 22, .5, z + 66))]; uv = ((-f[2], -f[3], 0, o), (0, 0, -1, z + 66), 44, 66); nd = "materials/tools/toolsnodraw.vmat"
    k.mesh([(up, q, 0, uv), (tuple(-a for a in up), b, 1, uv)] + [(un3([(q[j][e] + q[(j + 1) % 4][e]) / 2 - sum(t[e] for t in q) / 4 for e in range(3)]), [b[j], b[(j + 1) % 4], q[(j + 1) % 4], q[j]], 1, uv) for j in range(4)], [f"casino_poster{n}", nd]); k.sweep([k.on(f, *c) for c in ((s + 22, .8, z), (s + 22, .8, z + 66), (s - 22, .8, z + 66), (s - 22, .8, z))], [(0, 0), (0, 1.8), (-1.6, 2.6), (-3.4, 1.4), (-3.4, 0)], "gilded", up, closed=True)
TABLES = [(792, -250, 1, (0,)), (735, -478, 2, ()), (775, 300, 3, (2,)), (300, -815, 4, ()), (-300, -815, 5, (1,)), (-775, 420, 6, ())]
def club_things(k):
    for x, y, s, e in TABLES: i = min(range(48), key=lambda i: math.dist(V[i], (x, y))); game_table(k, x, y, deg(inward(i)), s, e)
    f, L = bay(2); [wall_prop(k, "mi_casino_slot", 2, 44 + 29 * i, 1.4, Z + 1.5) for i in range(5)]; wall_prop(k, "mi_casino_fortune", 9, 57, 1.4, Z + 1.5); wall_prop(k, "mi_casino_cashier", 37, 55, 1.4, Z + 1.4, .9); f, L = bay(37); k.text("CAIXA", *k.on(f, 55, 13.2, Z + 1.4 + 110), deg((-f[3], f[2])), 20)
    for i, s in ((8, 62), (15, 62), (32, 62), (43, 66), (46, 68), (21, 92)): wall_prop(k, "mi_casino_mirror", i, s, 1, Z + 42)
    for i, s, n in ((14, 66, 1), (42, 60, 2), (45, 68, 1), (47, 62, 3), (20, 120, 2), (33, 62, 3), (31, 62, 1)): poster(k, bay(i)[0], s, Z + 46, n)
WARM = "255 214 160"
def club_light(k):
    k.lamp(0, 0, -32, 60000, 1700, "255 244 224")        # the day in the Eye: the edge of the shaft makes a round pool on the star
    for a in range(45, 360, 90): k.lamp(300 * math.cos(math.radians(a)), 300 * math.sin(math.radians(a)), -226, 10500, 1700, WARM)
    for i in (0, 2, 10, 14, 18, 22, 26, 32, 36, 42, 46): d = inward(i); k.lamp(*add(V[i], d, 52), -318, 3800, 1400, WARM)
    for i in (24, 26): f, L = bay(i); k.lamp(*k.on(f, L * .6, 44, Z + 104), 2200, 600, WARM)
    d = inward(18); p = add(V[18], d, 125); k.prop("mi_casino_lamp", *p, TOP - .6, deg(d), .62); k.lamp(*p, TOP - 224, 3500, 800, WARM)
# ================================================================ CLUB STAIRS. The one thing: a show staircase, its edges full of bulbs, down into the hall
ZZ = [0, -144, -280, -424, -560]; FLIGHT3 = rect(642, 674, 812, 926)
def stairs(k):
    A = (CX, 0., 0., 1.); E = (CX + 360, 0., 0., -1.)        # frames that look out of the west and the east edge
    for i in range(4):
        up = i % 2 == 0; z0, z1 = ZZ[i], ZZ[i + 1]; a = (CX, 674) if up else (CX + 190, 926); steps(k, a, (0, 1 if up else -1), -170 if up else 170, z0, z1, 16); y0, y1 = (674, 926) if up else (926, 674); H = lambda y: z0 + (z1 - z0) * (y - y0) / (y1 - y0)
        band = lambda lo, hi, a=674.35, b=925.65: Polygon([(a, H(a) + lo), (b, H(b) + lo), (b, H(b) + hi), (a, H(a) + hi)]); east = lambda p: shapely.affinity.scale(p, -1, 1, origin=(0, 0))
        # panels and a hand rail that go down with the steps, where there is a wall
        side = [((CX, 0., 0., -1.) if up else (CX + 360, 0., 0., 1.), rect(-9999, TOP + 2, 9999, 200) if up else unary_union([rect(-9999, TOP + 2, 9999, 200), rect(788, -9999, 9999, 200)])), ((CX + 170, 0., 0., 1.) if up else (CX + 190, 0., 0., -1.), None)]
        for f, only in side:
            fl = f[3] < 0; W_ = lambda p: east(p) if fl else p
            for lo, hi, d0, d1, m in ((-8, 44, .1, 1.2, "walnut"), (43, 46.5, .1, 3, "walnut_dark"), (6, 8, 1, 1.9, "brass")):
                p = band(lo, hi); p = p.intersection(only) if only is not None else p; k.plate(f, W_(p), d0, d1, m) if p.area > 10 else None
            ys = [y for y in np.linspace(690, 910, 8) if only is None or only.contains(Point(y, H(y) + 30))]
            if len(ys) > 1: sg = -1 if fl else 1; k.tube([k.on(f, sg * y, 4.2, H(y) + 34) for y in (ys[0] - 10, *ys, ys[-1] + 10)], 1.1, "brass", 8); [k.tube([k.on(f, sg * y, .5, H(y) + 31), k.on(f, sg * y, 4.2, H(y) + 33.4)], .6, "brass", 6) for y in ys[::2]]
        # the open side in the hall: a board along the steps, full of bulbs, and a smooth underside
        if i:
            f = A if up else E; fl = f[3] < 0; W_ = lambda p: east(p) if fl else p; k.plate(f, W_(band(-36, 5)), -1, 3, "walnut_dark"); [k.plate(f, W_(band(a, b)), 2.8, 4.2, "brass") for a, b in ((2.4, 4.4), (-35, -33))]; n = 16; bulbs(k, [k.on(f, (-1 if fl else 1) * (674 + 252 * (j + .5) / n), 4.6, H(674 + 252 * (j + .5) / n) - 15) for j in range(n)], 2.9)
            if i < 3: k.plate(f, W_(band(-36, -34.2)), -169.9, -1, "walnut")
    # landings: a board around them, panels below
    for z, r, sides in ((-280, rect(CX, 580, CX + 360, 688), "swe"), (-424, rect(CX, 912, CX + 360, 1000), "wn"), (-144, rect(CX, 912, CX + 360, 1000), "w")):
        k.slab(r.intersection(rect(CX + .1, 0, 9999, 9999)) if z != -144 else r.buffer(-.2, join_style=2), z - 18, z - 16.1, "walnut"); x0, y0, x1, y1 = r.bounds; F = {"s": ((x1, y0, -1, 0), x1 - x0), "e": ((x1, y1, 0, -1), y1 - y0), "w": ((x0, y0, 0, 1), y1 - y0), "n": ((x0, y1, 1, 0), 232)}        # frames that look out of the landing
        for s in sides:
            ff, L1 = F[s]; hi = z + 5 if z != -144 else TOP; k.plate(ff, rect(.35 if s in "sn" else -3, z - 20, L1 - .35 if s in "sn" else L1 + 3, hi), -1, 3, "walnut_dark"); n = round(L1 / 16)
            bulbs(k, [k.on(ff, L1 * (j + .5) / n, 4.4, z - 8) for j in range(n)], 2.9); k.box_on(ff, 0, L1, 2.8, 4.2, hi - 2.4, hi - .6, "brass") if z != -144 else None; k.box_on(ff, 0, L1, 2.8, 4.2, z - 19, z - 17, "brass")
    for x, y, a, b in ((CX + 7, 587, TOP, -280), (CX + 353, 587, TOP, -280), (CX + 7, 993, -162, -424)): k.cyl(x, y, b, a, 1.5, "brass", 10); k.lathe(x, y, b + .8, [(4.4, 0), (4, 1.6), (1.6, 3)], "brass", 14); k.lathe(x, y, a - 3, [(1.6, 0), (4, 1.6), (4.4, 3)], "brass", 14)        # the landings hang from rods
    # the wall in the middle: cap, ends
    k.box((CX + 167, 671, 35.4), (CX + 193, 929, 40), "walnut_dark", 1); [k.box((CX + 168.5, y - 1.6, Z), (CX + 191.5, y + 1.6, 35.7), "walnut", .3) for y in (673.6, 926.4)]; [k.box((CX + 178.6, y - .5, Z + 10), (CX + 181.4, y + .5, 30), "brass", .2) for y in (671.8, 928.2)]
    # the room at the top
    k.ceiling(rect(CX, 580, CX + 360, 1000), 150, "casino_night"); U = [((CX, 674, 0, -1), 94, ((4, 90),)), ((CX, 580, 1, 0), 360, ()), ((CX + 360, 580, 0, 1), 94, ())]
    for f, L, holes in U:
        if not holes: k.box_on(f, 0, L, 0, 1.1, 1, 64, "walnut"); [panel(k, f, L / round(L / 46) * j + 4, L / round(L / 46) * (j + 1) - 4, 12, 58, 1) for j in range(round(L / 46))]; k.box_on(f, 0, L, 0, 3.2, 63.5, 67, "walnut_dark"); k.box_on(f, 0, L, 0, 2.4, 1, 8, "walnut_dark")
    k.sweep([(CX, 1000, 150), (CX, 580, 150), (CX + 360, 580, 150), (CX + 360, 1000, 150)], [(0, -13), (1.2, -12), (3, -7), (8, -2.6), (9, -1.2), (9, -.2), (0, -.2)], "walnut_dark", closed=True)
    k.sweep([(CX, 584, 0), (CX, 584, 128), (CX, 670, 128), (CX, 670, 0)], [(0, 0), (9, 0), (8, 2.4), (4, 1.6), (0, 2.2)], "walnut_dark", (1, 0, 0)) ; k.rail([(CX + 193, 672, 0), (CX + 358, 672, 0)], "brass", 38, "brass", 9)
    for x, y, z, f in ((CX + 85, 1000, -52, 270), (CX + 275, 1000, -340, 270), (CX + 275, 1000, -40, 270)): k.prop("mi_casino_bulbs", x, y - .2, z, f, 1.15 if z > -300 else .9); k.lamp(x, y - 30, z, 1500, 700, "255 200 150")
    poster(k, (CX, 580, 1, 0), 60, 76, 1); poster(k, (CX, 580, 1, 0), 300, 76, 2); poster(k, (CX + 360, 580, 0, 1), 47, 76, 3)
    for x, y, l, lm in ((CX + 85, 627, 46, 5000), (CX + 275, 800, 250, 8000)):        # ball lamps
        k.lathe(x, y, 146, [(1, -2), (6, 1), (6.4, 3.9)], "brass", 18); k.cyl(x, y, 150 - l, 146, .6, "brass", 8); k.lathe(x, y, 150 - l - 4, [(3, 0), (5, 2), (3, 5)], "brass", 16); k.ball(x, y, 150 - l - 12, 9.5, "lit_soft", 18, 10); k.lathe(x, y, 150 - l - 25, [(0, 0), (2, 2), (3, 4.4)], "brass", 12); k.lamp(x, y, 150 - l - 34, lm, 1000, WARM)
# ================================================================ VAULT. The one thing: the round door in the hall, and behind it walls of a thousand small doors
X0, Y0, X1, Y1 = 1140, -484, 2540, 916
def vault_door(k):
    f = (967, 60, 0, 1); hole = rect(.6, Z, 129.4, Z + 129.4); m = Point(65, Z + 65); over = rect(-300, Z, 400, 200); ring = lambda a, b: m.buffer(a, 24).difference(m.buffer(b, 24)).intersection(over)
    k.plate(f, m.buffer(108, 24).intersection(over).difference(hole), -14, 2, "steel"); k.plate(f, ring(126, 96), -14, 12, "steel"); k.plate(f, ring(122, 118), 11.8, 13.4, "brass"); k.plate(f, ring(102, 98), 11.8, 13.4, "brass")
    for i in range(20):
        a = math.radians(-26 + 232 * i / 19); k.tube([k.on(f, 65 + 110 * math.cos(a), 11, Z + 65 + 110 * math.sin(a)), k.on(f, 65 + 110 * math.cos(a), 15, Z + 65 + 110 * math.sin(a))], 3.4, "brass", 8)
    [k.plate(f, rect(a, Z, b, Z + 160), -4, 13, CLIP, solid=True) for a, b in ((-61, 0), (130, 191))]; k.prop("mi_casino_door", 955.5, -66, Z + 1.5, 180 - 4, solid=True)
    for y, s in ((60, 1), (190, -1)):        # the short way through the steel
        g = (982 if s > 0 else 1140, y, 1 if s > 0 else -1, 0)
        for a, b in ((0, 72), (96, 158)) if s > 0 else ((0, 62), (86, 158)): k.box_on(g, a, b, 0, 1.6, Z + .9, -430.2, "steel"); [k.box_on(g, t, t + 5, 1.4, 3.4, Z + 1, -430.3, "brass_old") for t in (a + 2, b - 7)]
def vault(k):
    w = [((X0, Y1, 0, -1), "w"), ((X0, Y0, 1, 0), "s"), ((X1, Y0, 0, 1), "e"), ((X1, Y1, -1, 0), "n")]; top = Z + 204.6
    for f, n in w:
        for i in range(10):
            c = 70 + 140 * i; x, y, _ = k.on(f, c, .4, 0); yaw = deg((-f[3], f[2])); gate_ = n == "w" and 700 < c < 880; tile = n == "e" and i == 9; cage = (n == "n" and 3 <= i <= 6) or (n == "s" and 6 <= i <= 7)
            if gate_: continue
            if tile: k.box_on(f, c - 63, c + 63, 0, 1.5, Z + 1, top, "iron_sea"); [k.box_on(f, a, a + 2, 1.4, 3, Z + 1, top, "brass") for a in (c - 62, c + 60)]; continue
            if not cage: k.prop("mi_casino_safes_open" if (i * 3 + len(n) + "wsen".index(n) * 2) % 7 == 0 else "mi_casino_safes", x, y, Z + .9, yaw)
        for i in range(11):
            c = 140 * i
            if n == "w" and 726 - 8 < c < 856 + 8 or (n == "n" and 4 <= i <= 6) or (n == "s" and i == 7): continue
            a, b = max(c - 7.2, 9 if i == 0 else 0), min(c + 7.2, 1400 - (9 if i == 10 else 0)); k.box_on(f, a, b, 0, 9, Z + .9, top, "steel"); k.box_on(f, a + 4, b - 4, 8.8, 10.2, Z + 14, top - 10, "brass") if b - a > 10 else None
    k.sweep([(*p, top) for p in ((X0, Y0), (X1, Y0), (X1, Y1), (X0, Y1))], [(0, 0), (10, 0), (11, 2), (11, 9), (15, 11), (15, 14), (0, 14)], "steel", closed=True); k.sweep([(*p, top + 4) for p in ((X0, Y0), (X1, Y0), (X1, Y1), (X0, Y1))], [(10.8, 0), (12.2, 0), (12.2, 3), (10.8, 3)], "brass", closed=True)
    for a, b in (((X0, Y0), (X0 + 9, 59)), ((X0, 191), (X0 + 9, Y1)), ((X1 - 9, Y0), (X1, 783)), ((X0 + 9, Y0), (X1 - 9, Y0 + 9)), ((X0 + 9, Y1 - 9), (X1 - 9, Y1))): k.slab((*a, *b), Z, top, CLIP, solid=True)        # the thin boxes stop people like a wall
    # inside of the door
    f = (X0, 190, 0, -1); m = Point(65, Z + 65); h = rect(0, Z, 130, Z + 130); over = rect(-900, Z + .9, 900, 200); r = lambda a, b: m.buffer(a, 24).difference(m.buffer(b, 24)).intersection(over); k.plate(f, rect(-58.8 + .1, Z + .9, 220.8 - .1 - 32, top - .6).difference(h.buffer(-.6, join_style=2)), 0, 3, "iron_sea"); k.plate(f, r(112, 93), 0, 9, "steel"); k.plate(f, r(106, 102), 8.8, 10.2, "brass")
    # floor: the field of the lasers is plain and dark
    c = rect(1390, -234, 2290, 666); k.floor(c.buffer(26, join_style=2).difference(c.buffer(6, join_style=2)), Z, "marble_sea", up=1.5); k.floor(c.buffer(6.1, join_style=2).difference(c.buffer(2, join_style=2)), Z, "brass", up=1.9); k.floor(c.buffer(2.1, join_style=2), Z, "granite", up=1.5); R = rect(X0 + 11, Y0 + 11, X1 - 11, Y1 - 11); k.floor(rect(X0 + .5, Y0 + .5, X1 - .5, Y1 - .5).difference(R.buffer(-50, join_style=2)).difference(rect(2389, 189, 2491, 243)), Z, "marble_black", up=1.5); k.floor(R.buffer(-49.9, join_style=2).difference(R.buffer(-53, join_style=2)), Z, "brass", up=1.9)
    # ceiling: beams of steel, nine round lamps
    bx = [1140 + 1400 * i / 6 for i in range(1, 6)]; by = [Y0 + 1400 * i / 6 for i in range(1, 6)]; grid = unary_union([rect(x - 9, Y0 + .5, x + 9, Y1 - .5) for x in bx] + [rect(X0 + .5, y - 9, X1 - .5, y + 9) for y in by]); k.slab(grid, -276, -260.2, "steel"); [k.slab(unary_union([rect(x - 12, Y0 + .5, x + 12, Y1 - .5) for x in bx] + [rect(X0 + .5, y - 12, X1 - .5, y + 12) for y in by]), -278, -275.9, "iron_sea")]
    for i in range(3):
        for j in range(3): x, y = 1140 + 1400 * (2 * i + 1) / 6, Y0 + 1400 * (2 * j + 1) / 6; k.lathe(x, y, -289, [(16, 0), (24, 2), (26, 6), (26, 11.1)], "brass", 28); k.lathe(x, y, -297, [(0, 0), (9, 1), (16, 4), (20, 9)], "lit_soft", 24); k.lamp(x, y, -322, 9000, 1400, "255 228 190") if (i + j) % 2 == 0 else None
    treasury(k, w[3][0], 420, 980, 70, 1); treasury(k, w[1][0], 840, 1120, 60, 2); prize(k)
def treasury(k, f, s0, s1, deep, seed):
    """a cage full of gold: bars of brass, pallets, sacks, a light"""
    top = Z + 204; clip = "materials/tools/toolsplayerclip.vmat"; x = [k.on(f, *c, 0)[:2] for c in ((s0, 0), (s1, 0), (s1, deep), (s0, deep))]; k.slab(Polygon(x), Z, -260, clip, solid=True); k.box_on(f, s0, s1, 0, 1.2, Z + 1, top, "casino_velvet"); k.box_on(f, s0, s1, 1, 3, Z + 1, Z + 9, "walnut_dark"); n = round((s1 - s0) / 140); B = []
    F = (*k.on(f, s0, deep, 0)[:2], f[2], f[3]); L = s1 - s0
    for i in range(n + 1): a = L * i / n; k.box_on(F, max(0, a - 5), min(L, a + 5), -10, 0, Z + 1, top, "steel"); k.box_on(F, a - 1.5 if 0 < i < n else (1.6 if i == 0 else L - 4.4), a + 1.5 if 0 < i < n else (4.4 if i == 0 else L - 1.6), -.2, 1, Z + 12, top - 8, "brass")
    for z, h in ((Z + 1, 8), (Z + 100, 4), (top - 8, 8)): k.box_on(F, 4, L - 4, -8, -2, z, z + h, "steel")
    m = round(L / 11); ok = [L * j / m for j in range(1, m) if all(abs(L * j / m - L * i / n) > 7 for i in range(n + 1))]; lo = lambda p, q: tuple(map(min, p, q)); hi = lambda p, q: tuple(map(max, p, q)); pr = [(k.on(F, a - .8, -5.8, z0), k.on(F, a + .8, -4.2, z1)) for a in ok for z0, z1 in ((Z + 8.5, Z + 100.5), (Z + 103.5, top - 7.5))]; k.many([(lo(p, q), hi(p, q)) for p, q in pr], "brass"); k.slab(Polygon(x), top, top + .5, "steel")
    yaw = deg((-f[3], f[2])); R = np.random.default_rng(seed); at = lambda s, d: k.on(f, s0 + s, d, 0)[:2]; z = Z + 1.5
    for i in range(n):
        c = L * (i + .5) / n
        if (i + seed) % 3 == 0: k.prop("treasure_chest", *at(c - 26, 24), z, yaw + 4, solid=False); [k.prop("mi_casino_sack", *at(c + a, b), z, 50 * a, s) for a, b, s in ((16, 18, 1.05), (34, 22, .95), (27, 40, .9))]
        elif (i + seed) % 3 == 1: k.prop("mi_casino_gold", *at(c - 24, 26), z, yaw, solid=False); k.prop("mi_casino_gold", *at(c + 24, 25), z, yaw + 3, solid=False)
        else: k.prop("mi_casino_gold", *at(c + 20, 26), z, yaw - 2, solid=False); [k.prop("mi_casino_sack", *at(c + a, b), z, 70 * a, 1) for a, b in ((-20, 18), (-38, 22))]
        k.cyl(*at(c, deep / 2), top - 9, top + .2, 1, "brass", 8); k.lathe(*at(c, deep / 2), top - 16, [(9, 0), (8, 3), (2, 8)], "casino_enamel", 18); k.ball(*at(c, deep / 2), top - 15, 3.4, "lit", 10, 6)
    k.lamp(*at(L / 2, deep / 2 + 4), top - 24, 2600, 600, WARM)
def prize(k):
    x0, y0, x1, y1 = 2390, 190, 2490, 242; k.box((x0, y0, Z), (x1, y1, -520.2), "marble_sea", solid=True); [k.slab(rect(x0 - a, y0 - a, x1 + a, y1 + a).difference(rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1)), z, z + h, m) for a, z, h, m in ((3, Z + 1, 7, "brass_old"), (2, -526, 5.6, "brass"))]
    k.lathe(2440, 216, -268, [(3, -6), (6, 3), (6.4, 7.9)], "brass", 16); k.cyl(2440, 216, -400, -270, .7, "brass", 8); k.lathe(2440, 216, -414, [(15, 0), (14, 4), (4, 12), (2, 15)], "casino_enamel", 22); k.ball(2440, 216, -411, 4.6, "lit", 12, 8); k.lamp(2440, 216, -424, 2000, 500, WARM)
# ================================================================
def plan(k):
    k.hide(-201, 1295, 201, 1305, -471, -379, clip=False); k.hide(-61, 1255, 61, 1301, -561, -521, clip=False); k.hide(2389, 189, 2491, 243, -561, -519, clip=False); k.hide(CX + 189, 669, CX + 361, 675, -1, 41, {"rail"})
def build(k): club_floor(k); club_walls(k); club_ceiling(k); bar(k); booth(k); stage(k); club_things(k); club_light(k); stairs(k); vault_door(k); vault(k)
