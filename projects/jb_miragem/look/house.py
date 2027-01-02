"""The shell of Hotel Miragem: takes the gray map (gray.py) and gives every wall, floor and ceiling its surface, every room its skirting, panels, rails and cornice, every door and window its frame. Then the areas (areas/*.py) fill the rooms.
A style belongs to a room (name as in gray.SPACE) or to a house from outside (FACADES). The areas write their own: STYLES = {"LOBBY": dict(...)}. Keys, all optional:
  floor, floor_turn, floor_scale | ceiling | wall = the big surface | upper = above the picture rail | dado = (material, height) panels at the foot of the wall, fit = width of one panel | skirt | rail | picture = (height above the floor, material) | cornice = (material, size)
  casing = frame around doors and windows, casing_w = its width | sash = window bars | jamb = inside of the openings | arch = True: doors get a round head | bars = (across, up) number of window bars | plain = True: no mouldings at all"""
import importlib, math, os, sys
import shapely, shapely.prepared
from shapely.geometry import LineString, Point, Polygon, box as rect
from shapely.ops import unary_union
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..")]
from kit import *; import kit
AREAS = ["horizon", "front", "lobby", "palmcourt", "rooms", "baths", "restaurant", "salon", "casino", "cellars", "mine", "lake", "halls", "north"]
MITRE = dict(join_style=2, mitre_limit=3)
BASE = dict(floor="marble", ceiling="ceiling", wall="ivory", upper="white", dado=None, fit=64, skirt="white", rail=None, picture=None, cornice=("white", 1.), casing="white", casing_w=8.4, sash="white", jamb="white", arch=False, bars=None, plain=False)
STYLES = {        # by the kind of the room (the color in gray.py). An area overrides single rooms
    "jail": dict(wall="ivory", floor="marble", dado=("tile_sea", 96), rail="tile_mid", skirt="marble_sea", picture=None), "lobby": dict(floor="marble", wall="ivory", dado=("panel_walnut", 64), skirt="walnut", rail="walnut", casing="walnut", sash="walnut"), "court": dict(floor="marble", wall="ivory", skirt="marble_sea"),
    "staff": dict(floor="tile_floor", wall="sealight", dado=("sea", 52), rail="sea", skirt="ink", cornice=None), "carpet": dict(floor="parquet_dark", wall="damask_cream", dado=("panel_ivory", 56), skirt="white", rail="white", cornice=("white", .8)), "room": dict(floor="parquet", wall="stripe_sea", dado=None, skirt="white", picture=(118, "white"), cornice=("white", .7)),
    "garden": dict(floor="terrazzo", wall="sealight", dado=("marble_sea", 40)), "casino": dict(floor="carpet_wine", wall="damask_wine", dado=("panel_dark", 64), skirt="walnut_dark", rail="walnut_dark", casing="walnut_dark", cornice=("walnut_dark", 1.)), "ballroom": dict(floor="parquet", wall="ivory", dado=("panel_ivory", 64), rail="white"), "cinema": dict(floor="planks", wall="wine", skirt="walnut_dark"),
    "free": dict(floor="concrete", wall="facade_old", plain=True), "garage": dict(floor="concrete", wall="brick_white", plain=True), "vault": dict(floor="plate", wall="steel", plain=True), "cellar": dict(floor="flagstone", wall="rubble", ceiling="rubble", plain=True), "shaft": dict(floor="rock_dark", wall="rock_dark", ceiling="rock_dark", plain=True), "pool": dict(floor="mosaic_sea", wall="tile_mid", plain=True), "sports": dict(floor="sand", wall="ivory", plain=True)}
GROUNDS = {"COURT": "calcada", "ROAD": "asphalt", "FAIR": "sand", "CAMP": "wild", "GROUND": "lawn_light", "TERRACE": "flags", "LOW": "lawn"}        # the open air. An area changes it with STYLES = {"COURT": dict(floor=...)}, floor=None: it does this floor itself
OUTSIDE = dict(wall="facade", skirt=None, dado=("blocks", 60), fit=140, rail="white", cornice=None, eaves="white", casing="white", casing_w=7, sash="iron_sea", jamb="white", bars=None)
BLOCKS = dict(wall="ivory", jail="ivory", lobby="ivory", staff="iron_sea", casino="walnut_dark", garden="hedge", free="concrete", floor="marble", step="marble", rail="iron_white", wood="walnut", jetty="deck", rock="rock_dark", column="marble", roof="roof_clay", iron="iron", grille="iron", brick="brick", boat="iron_white", closed="walnut", shine="brass", trim="white", window="lit_soft", door="walnut", linen="linen", sofa="velvet_sea", carpet="carpet_wine", bed="velvet_sea", pool="mosaic_sea", terrace="terrace", stone="blocks", court="marble", glass="glass")        # the gray blocks, until an area hides them
WAYS = {(-580, 120): dict(wall="ivory", floor="marble", ceiling="white"), (416, 584): dict(wall="walnut", floor="granite", ceiling="walnut"), (-1020, 150): dict(wall="walnut", floor="granite", ceiling="walnut"),
    (880, 60): dict(wall="iron_sea", floor="granite", ceiling="iron_sea")}        # short ways behind guard doors: raw stone in a fine frame looked broken
def style(gray, q):
    a = {**BASE, **STYLES.get(q["c"], {})}; a.update(STYLES.get(q["n"], {})); [a.update(STYLES[w]) for w in ("ROOM *",) if q["n"].startswith("ROOM ") and w in STYLES and q["n"] not in STYLES]; x0, y0 = q["p"].bounds[:2]; a.update(WAYS.get((round(x0), round(y0)), {}) if q["n"] == "WAY" else {}); return a
def inner(gray, q):
    """the floor of a room without the walls that stand in it"""
    w = [p for p, z0, z1, m in gray.SOLID if m == "wall" and z0 <= q["z"] + 1 and z1 >= q["top"] - 1]; p = q["p"].difference(unary_union(w).buffer(.05)) if w else q["p"]; return p.buffer(0)
# ---------------------------------------------------------------- walls and their holes
CACHE = {}
def things(gray):
    """everything that can open a wall: (shape, low, high, kind, owner)"""
    if "t" not in CACHE: g = {id(p) for p, a, b in gray.GLASS}; CACHE["t"] = [(p, a, b, "pane" if id(p) in g else "open", None) for p, a, b in gray.OPEN] + [(q["p"], q["z"], q["top"], "space", q) for q in gray.SPACE]
    return CACHE["t"]
def elevation(gray, poly, z, top, me=None, flip=False, more=()):
    """[dict(f, length, holes=[(s0, s1, low, high, kind)], a, b)] one for every straight piece, ring by ring. more = other shapes that cover the wall (neighbour houses): kind "covered" """
    out = []; T = [t for t in things(gray) if t[4] is not me and t[1] < top - .5 and t[2] > z + .5 and t[0].distance(poly) < 6]; near = [m for m in more if m[0].distance(poly) < 6]
    for p in polys(poly):
        p = shapely.geometry.polygon.orient(p.simplify(.2), -1. if flip else 1.)
        for ring in (p.exterior, *p.interiors):
            c = list(ring.coords)[:-1]; W = []
            for a, b in zip(c, c[1:] + c[:1]):
                l = math.dist(a, b)
                if l < .5: continue
                u = ((b[0] - a[0]) / l, (b[1] - a[1]) / l); f = (a[0], a[1], *u); o = (u[1] * 3, -u[0] * 3); line = LineString([(a[0] + o[0], a[1] + o[1]), (b[0] + o[0], b[1] + o[1])]); free = LineString([(a[0] - o[0], a[1] - o[1]), (b[0] - o[0], b[1] - o[1])]); H = []
                for shapes, ln in ((T, line), (near, free)):
                    for t in shapes:
                        if not ln.intersects(t[0]): continue
                        for s in getattr(ln.intersection(t[0]), "geoms", [ln.intersection(t[0])]):
                            if s.geom_type != "LineString" or s.length < 1: continue
                            e = sorted((q[0] - a[0]) * u[0] + (q[1] - a[1]) * u[1] for q in s.coords); H.append((max(0, e[0]), min(l, e[-1]), max(z, t[1]), min(top, t[2]), t[3] if ln is line else "covered"))
                W.append(dict(f=f, length=l, holes=sorted(set(H)), a=a, b=b))
            out.append(W)
    return [dict(w, ring=i, n=j, count=len(W)) for i, W in enumerate(out) for j, w in enumerate(W)]
def solid_parts(w, lo, hi):
    """the rectangles of a wall between two heights that are really wall: [(s0, s1, z0, z1)]"""
    H = [h for h in w["holes"] if h[2] < hi - .05 and h[3] > lo + .05]; cuts = sorted({0, w["length"], *[v for h in H for v in h[:2]]}); R = []
    for a, b in zip(cuts, cuts[1:]):
        if b - a < .3: continue
        m = (a + b) / 2; z = lo; parts = []
        for h in sorted((h for h in H if h[0] <= m <= h[1]), key=lambda h: h[2]):
            if h[2] > z + .3: parts.append((z, h[2]))
            z = max(z, h[3])
        if hi > z + .3: parts.append((z, hi))
        for p in parts:
            if R and R[-1][1] == a and R[-1][2:] == p: R[-1] = (R[-1][0], b, *p)
            else: R.append((a, b, *p))
    return R
def runs(W, lo, hi, gap=0):
    """the ways along all walls of a room where the wall is whole between two heights: [(points, closed)]. gap = space left beside an opening for its frame"""
    out = []
    for r in sorted({w["ring"] for w in W}):
        ring = sorted((w for w in W if w["ring"] == r), key=lambda w: w["n"]); now = []; ways = []
        for w in ring:
            s = 0; f = w["f"]; H = sorted((h for h in w["holes"] if h[2] < hi and h[3] > lo)); on = lambda v: (f[0] + f[2] * v, f[1] + f[3] * v)
            for h in H + [(w["length"], w["length"] + 1, 0, 0, "end")]:
                g = gap if h[4] not in ("end", "covered") else 0; e = min(w["length"], h[0] - g)
                if e > s + .5: now = (now if now and math.dist(now[-1], on(s)) < .1 else ([ways.append(now)] if len(now) > 1 else [1]) and [on(s)]) + [on(e)]
                elif h[4] != "end" and h[0] - g <= 0 and len(now) > 1 and s == 0: ways.append(now); now = []
                s = max(s, h[1] + g) if h[4] != "end" else s
            if s > w["length"] - .1 or (now and math.dist(now[-1], on(w["length"])) > .1): (ways.append(now) if len(now) > 1 else None); now = []
        if len(now) > 1: ways.append(now)
        if ways and len(ways[-1]) > 1 and math.dist(ways[0][0], ways[-1][-1]) < .1:
            if len(ways) == 1: out.append((ways[0][:-1], True)); continue
            ways[0] = ways[-1][:-1] + ways[0]; ways.pop()
        out += [(p, False) for p in ways]
    return out
# ---------------------------------------------------------------- dressing one room (or one house from outside)
def dress(k, W, z, top, s, outside=False):
    up = s["picture"][0] + z if s["picture"] else None; dado, h = s["dado"] or (None, 0); cw = s["casing_w"]
    if dado:
        for w in W:
            for a, b, lo, hi in solid_parts(w, z, z + h):
                m = (a + b) / 2; n = max(1, round((b - a) / s["fit"])); fit = ((b - a) / n, hi - lo) if dado.startswith("panel") else None; k.plate(w["f"], rect(a, lo, b, hi), 0, 1., dado, at=(a if fit else 0, hi if fit else z + h), fit=fit, wall=True)
    if up and s["wall"] != s["upper"]:
        for w in W:
            for a, b, lo, hi in solid_parts(w, z + h, up): k.plate(w["f"], rect(a, lo, b, hi), 0, .6, s["wall"], at=(0, up), wall=True)
    if not s["plain"]:
        for on, prof, mat, height in ((s["skirt"], SKIRT, s["skirt"], z), (s["rail"] and dado, RAIL, s["rail"], z + h), (up, PICTURE, s["picture"] and s["picture"][1], up), (s["cornice"], CORNICE((s["cornice"] or (0, 1))[1]), (s["cornice"] or (0,))[0], top - .1), (s.get("eaves"), EAVES, s.get("eaves"), top - 4)):
            if not on: continue
            lo, hi = height + min(q[1] for q in prof), height + max(q[1] for q in prof); deep = .8 if on == s["rail"] and dado else 0
            for way, closed in runs(W, lo + .2, hi - .2, cw - .2 if s["casing"] and height < top - 20 else 0): k.sweep([(*p, height) for p in way], [(q[0] + (deep if q[0] else 0), q[1]) for q in prof], mat, closed=closed, wall=True)
    if s["casing"] and not s["plain"]:
        seen = set()
        for w in W:
            L = w["length"]
            for a, b, lo, hi, kind in w["holes"]:
                if kind == "covered" or b - a > 420 or b - a < 20 or hi > top - 6 or (round(a), round(b), w["ring"], w["n"]) in seen and kind == "space" or any(o[4] == "covered" and o[0] < b and o[1] > a and o[3] > lo for o in w["holes"]): continue
                if any(o[4] == "pane" and o[0] <= a + 1 and o[1] >= b - 1 and o[2] <= lo + 1 and o[3] >= hi - 1 for o in w["holes"] if kind != "pane"): continue
                seen.add((round(a), round(b), w["ring"], w["n"])); C = CASING_(min(cw, a + 30, L - b + 30) if min(a, L - b) > 2 else cw); door = lo < z + 2; f = w["f"]; P = lambda t, h_: k.on(f, t, 0, h_); n = (-f[3], f[2], 0); clip = lambda t: min(max(t, 0), L)
                if min(a, L - b) < cw - 1: continue        # in a corner: no room for a frame
                if door and s["arch"] and b - a < 260: r = min((b - a) / 2, (hi - lo) * .3); c = k.arch(f, a, b, hi - r, hi, s["jamb"], -16, -.2); way = [(b, lo), *c[::-1], (a, lo)]; k.sweep([P(*q) for q in way], C, s["casing"], n)
                elif door: k.sweep([P(b, lo), P(b, hi), P(a, hi), P(a, lo)], C, s["casing"], n); k.box_on(f, a - cw - 1, b + cw + 1, 0, 3.6, hi + cw, hi + cw + 2, s["casing"])
                else:
                    k.sweep([P(b, lo), P(b, hi), P(a, hi), P(a, lo)], C, s["casing"], n); k.box_on(f, a - cw - 2, b + cw + 2, -4, 5.5, lo - 2.4, lo + .4, s["casing"])
                    if kind == "pane" and s["sash"]: bars(k, f, a, b, lo, hi, s["sash"], s["bars"], -8 if not outside else None)
def bars(k, f, a, b, lo, hi, mat, n=None, d=-8):
    """sash of a window: frame, one strong bar across at 2/3, thin bars"""
    if d is None: return        # outside sees the same bars
    nx, nz = n or (max(1, round((b - a) / 44)), max(1, round((hi - lo) / 54))); D = (d - 2.2, d + 2.2)
    for q in ((a, b, lo, lo + 4), (a, b, hi - 3.5, hi)): k.box_on(f, q[0], q[1], *D, q[2], q[3], mat)
    for s in (a, b - 3.5): k.box_on(f, s, s + 3.5, *D, lo + 4, hi - 3.5, mat)
    for i in range(1, nx): t = a + (b - a) * i / nx; w = 2 if nx % 2 == 0 and i == nx // 2 else .8; k.box_on(f, t - w, t + w, d - w, d + w, lo + 4, hi - 3.5, mat)
    for i in range(1, nz): t = lo + (hi - lo) * i / nz; w = 1.6 if i == nz - 1 and nz > 2 else .8; k.box_on(f, a + 3.5, b - 3.5, d - w * .9, d + w * .9, t - w, t + w, mat)
LIES = ("walnut", "oak", "rosewood", "timber", "planks_dark", "planks_white", "planks_sea")        # woods whose grain runs sideways in the picture
def box_on(k, f, a, b, d0, d1, z0, z1, mat):
    """a bar on a wall. Wood: the grain runs along it, and every bar is cut from another place of the tree"""
    wood = mat.startswith(LIES)
    if b - a > .1: k.plate(f, rect(a, z0, b, z1), d0, d1, mat, turn=int(wood and z1 - z0 > b - a), at=(round(a * 7.3 + z0 * 3.1) % 61, round(a * 5.7 + z0 * 2.3) % 53) if wood else None)
kit.Kit.box_on = box_on
# ---------------------------------------------------------------- the shell: what was carved out of the rock
def facades(gray):
    """the houses seen from outside: name > (shape, foot, top). Neighbours hide each other"""
    b = lambda n: next(q for q in gray.SPACE if q["n"] == n); o = lambda n, t=16: (b(n)["p"].buffer(t, **MITRE), b(n)["top"] + t)
    return {n: (p, 0, t) for n, (p, t) in {"MAIN HOUSE": (gray.MAIN, 704), "BELVEDERE": (gray.BELV, 940), "GUEST WING": (gray.WING, 544), "BATHS": o("OLD BATHS"), "PALM COURT HOUSE": o("PALM COURT"), "POST HOUSE": o("POLICE POST"), "LINK HOUSE": o("LINK"), "OLD WING": o("GUEST FLOOR"), "SALON": o("GRAND SALON"), "STAGE HOUSE": o("STAGE"), "CINEMA HOUSE": o("CINEMA"), "SNAKE HOUSE OUT": o("SNAKE HOUSE"), "STATION OUT": o("RAILWAY STATION"), "CLUB OUT": o("SHOOTING CLUB"), "CARNIVAL OUT": o("CARNIVAL HALL")}.items()}
def ground_at(gray, x, y): p = Point(x, y); return next((h for a, h in ((gray.TERR, -64), (gray.LOW, -224), (gray.SHALLOW, -340), (gray.DEEP, -700), (gray.CANYON, -700)) if a.contains(p)), 0)
def face_material(k, tree, L, x, y, z, n, F):
    """what does a wall look at? the room there, the inside of an opening, or the open air"""
    p = Point(x + n[0] * 2, y + n[1] * 2); hit = [L[i] for i in tree.query(p) if L[i][1] < z < L[i][2] and L[i][0].contains(p)]; room = next((q for q in hit if q[3] == "space"), None)
    if room: s = style(k.gray, room[4]); return s["upper"] if s["picture"] and not s["plain"] else s["wall"]
    if hit:
        near = [L[i] for i in tree.query(p.buffer(40)) if L[i][3] == "space" and L[i][1] <= z <= L[i][2] and L[i][0].distance(p) < 40]; return style(k.gray, min(near, key=lambda q: q[0].distance(p))[4])["jamb"] if near else "white"
    if z < 0: return "blocks" if k.gray.HALL.buffer(900).contains(p) and z > -230 else "rock"
    return "facade" if z > 0 and any(f[0].buffer(3).contains(p) for f in F) else "rock"
def shell(k):
    gray = k.gray; L = things(gray); tree = shapely.STRtree([t[0] for t in L]); F = list(facades(gray).values()); k.area = "shell"; stuff = gray.solids()
    layers = [(p, z0, z1) for p, z0, z1, m in stuff if m == "wall" and not any(p is q[0] for q in gray.SOLID)]; joint = lambda z, i: shapely.prepared.prep(unary_union([q[0] for q in layers if abs(q[i] - z) < .01]).buffer(.05)); k.up, k.down = {z: joint(z, 1) for z in {q[2] for q in layers}}, {z: joint(z, 2) for z in {q[1] for q in layers}}
    for p, z0, z1, m in stuff:
        if m == "glass": continue
        x0, y0, x1, y1 = p.bounds
        if k.far([(x0, y0, z0), (x1, y1, z1)]): continue
        if m == "clip": solid(k, p, z0, z1, CLIP); continue
        if m == "wall" and not any(p is q[0] for q in gray.SOLID):
            for q in gray.parts(p): carve(k, shapely.geometry.polygon.orient(q), z0, z1, tree, L, F)
            continue
        mat = BLOCKS.get(m, "ivory"); mat = mat if m not in ("wall", "floor", "step") else block_material(k, p, z0, z1, m); rest = p; hid = [h for h in k.hidden if h[1] < (z0 + z1) / 2 < h[2] and (h[3] is None or m in h[3]) and h[0].intersection(p).area > .5 * p.area]
        if hid: (solid(k, p, z0, z1, CLIP) if all(h[4] for h in hid) else None); continue
        solid(k, rest, z0, z1, mat)
def block_material(k, p, z0, z1, m):
    c = p.representative_point(); q = next((q for q in k.gray.SPACE if q["z"] - 2 <= (z0 + z1) / 2 <= q["top"] and q["p"].contains(c)), None); s = style(k.gray, q) if q else dict(BASE, wall="blocks", floor="flags"); return s["upper" if s["picture"] else "wall"] if m == "wall" else s.get("step", s["floor"] if not s["floor"].startswith(("carpet", "parquet", "runner")) else "marble") if m == "step" else s["floor"]
def solid(k, p, z0, z1, mat): k.slab(p, z0, z1, mat, solid=True if p.area < 60 or len(getattr(p, "interiors", ())) == 0 and p.convex_hull.area < p.area * 1.001 else "default")
TOPS = {0: "lawn_light", -64: "flags", -224: "lawn", -340: "sand", -700: "pebbles", 300: "rock_moss", 800: "forest", 4500: "rock_moss"}        # the open ground by its height
def carve(k, q, z0, z1, tree, L, F):
    M = ["white"]; num = lambda m: M.index(m) if m in M else (M.append(m), len(M) - 1)[1]; f = []; up, dn = k.uv((0, 0, 1), "marble"), k.uv((0, 0, -1), "ceiling"); zm = (z0 + z1) / 2
    try: P = pieces(q)
    except Exception as e: print("pieces", e); return
    for w in P: f += [((0, 0, 1), [(*a, z1) for a in w], NODRAW if k.up[z1].contains(Polygon(w)) else TOPS.get(round(z1), "white" if z1 > 0 else "rock_dark"), up), ((0, 0, -1), [(*a, z0) for a in w], NODRAW if k.down[z0].contains(Polygon(w)) else "ceiling" if z0 > -130 else "rock_dark", dn)]
    for ring in (q.exterior, *q.interiors):
        c = list(ring.coords)
        for a, b in zip(c, c[1:]): w = [(*a, z0), (*b, z0), (*b, z1), (*a, z1)]; n = normal(w); m = face_material(k, tree, L, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, zm, n, F); f.append((n, w, m, k.uv(n, m)))
    M = list(dict.fromkeys(x[2] for x in f)); f = [(n, w, M.index(m), t) for n, w, m, t in f]
    try: k.mesh(f, M, "default")
    except ValueError:
        for w in P: (carve(k, shapely.geometry.polygon.orient(Polygon(w)), z0, z1, tree, L, F) if len(P) > 1 and Polygon(w).area > 30 else None)
# ---------------------------------------------------------------- all rooms and houses
def rooms(k):
    gray = k.gray; k.area = "rooms and facades"; done = []
    for q in gray.SPACE:
        x0, y0, x1, y1 = q["p"].bounds
        if k.far([(x0, y0, q["z"]), (x1, y1, q["top"])]): continue
        s = style(gray, q); p = inner(gray, q); z = q["z"]; tunnel = any(w in q["n"] for w in ("STAIRS", "TUNNEL", "LIFT")); W = elevation(gray, p, z, q["top"], q) if not (q["n"] in ("WAY", "DROPPER") or tunnel) else None
        if W: dress(k, W, z, q["top"], s)
        if tunnel or q["n"] == "DROPPER": continue
        near = [f.buffer(.4) for f, z0, z1, m in gray.SOLID if z0 <= z + 1 and z1 > z + 1 and not any(h[1] < (z0 + z1) / 2 < h[2] and (h[3] is None or m in h[3]) and h[0].intersection(f).area > .5 * f.area for h in k.hidden)] + [f.buffer(.6) for f, z0, z1 in gray.OPEN if z0 < z - 1 and z1 >= z] + [w["p"] for w in gray.SPACE if w["z"] < z - 1 and w["top"] >= z and w is not q] + [f.buffer(.1) for f, zz in done if zz == z]
        fl = p.difference(unary_union([n for n in near if n.intersects(p)])); doors = [f for f, z0, z1 in gray.OPEN if abs(z0 - z) < 2 and z1 > z + 60 and f.distance(p) < 1]; fl = unary_union([fl, *[d.difference(unary_union([n for n in near if n.intersects(d)])) for d in doors if not any(w["p"].contains(d) and abs(w["z"] - z) < 2 for w in gray.SPACE)]]).buffer(0)
        if s["floor"]: k.floor(fl, z, s["floor"], s.get("floor_turn", 0), scale=s.get("floor_scale", 1.))
        done.append((fl, z))
        if s["ceiling"]:
            high = [f.buffer(.4) for f, z0, z1 in gray.OPEN if z0 < q["top"] and z1 > q["top"] + 1] + [w["p"] for w in gray.SPACE if w["z"] <= q["top"] < w["top"] and w is not q]; k.ceiling(p.difference(unary_union([n for n in high if n.intersects(p)])) if high else p, q["top"], s["ceiling"])
    grounds(k); F = facades(gray)
    for n, (p, z, top) in F.items():
        x0, y0, x1, y1 = p.bounds
        if k.far([(x0, y0, z), (x1, y1, top + 30)]): continue
        s = {**BASE, **OUTSIDE, **STYLES.get(n, {})}; more = [(o, a, b + (30 if b >= top else 0), "covered") for m, (o, a, b) in F.items() if m != n]; z_ = 704 if n == "BELVEDERE" else z; W = elevation(gray, p, z_, top, None, True, more); dress(k, W, z_, top, {**s, **(dict(dado=None) if z_ else {})}, True)
def places(gray):
    """the parts of the open ground: {name: (shape, height)}"""
    if "g" not in CACHE:
        import plans; b = gray; inside = unary_union([q["p"].buffer(16, **MITRE) for q in b.SPACE if q["z"] in (0, 48)]); blocks = unary_union([p for p, z0, z1 in b.MASS if z0 < 1 and z1 > 1]); full = [q for q in b.solids() if q[3] == "wall"]
        def under(zg):
            """the steps that go down from this ground under the open sky. Stairs deep below it, with rock between, cut no hole"""
            L = [(p, z1) for p, z0, z1, m in b.SOLID if m == "step" and z0 < zg - 20 and z1 <= zg + 1]; return unary_union([p.buffer(.3) for p, z1 in L if z1 > zg - 4 or not any(a < zg - 2 < t and q.contains(p.centroid) for q, a, t, _ in full)])
        stairs = under(0); free = b.GROUND.difference(inside).difference(blocks).difference(stairs); road = Polygon(plans.ring(b.RACE)).exterior.buffer(180).intersection(free); court = b.pl("court").intersection(free); out = {"ROAD": (road, 0), "COURT": (court.difference(road), 0), "FAIR": (b.pl("fair").difference(road), 0), "CAMP": (b.pl("camp").difference(road), 0)}
        out["GROUND"] = (free.difference(unary_union([p for p, z in out.values()]).buffer(.05)), 0); out["TERRACE"] = (b.TERR.difference(under(-64)), -64); out["LOW"] = (b.LOW.difference(blocks).difference(under(-224)), -224); CACHE["g"] = out
    return CACHE["g"]
def grounds(k):
    for n, (p, z) in places(k.gray).items():
        m = STYLES.get(n, {}).get("floor", GROUNDS[n]); near = unary_union([f.buffer(.4) for f, z0, z1, _ in k.gray.SOLID if z0 <= z + 1 and z1 > z + 1 and not any(h[1] < (z0 + z1) / 2 < h[2] and h[0].intersection(f).area > .5 * f.area for h in k.hidden)])
        for c in tiles(p.difference(near)) if m else (): k.floor(c, z, m)
def tiles(p, size=1024):
    """big ground in squares: better light, and a preview does not need all of it"""
    x0, y0, x1, y1 = p.bounds; X, Y = [range(math.floor(a / size), math.ceil(b / size)) for a, b in ((x0, x1), (y0, y1))]; return [q for i in X for j in Y for q in polys(p.intersection(rect(i * size, j * size, (i + 1) * size, (j + 1) * size)))]
def defaults(k):
    """simple pictures of the false windows, shut doors and roofs, for everything no area has taken over (k.took)"""
    g = k.gray; k.area = "defaults"
    if "fronts" not in k.took:
        for f, at, a0, a1, z0, z1, bal in g.FRONTS: front(k, f, at, a0, a1, z0, z1, bal)
    if "shut" not in k.took:
        for x, y, z, f, n in g.SHUT: door(k, x, y, z, f, n)
    if "roofs" not in k.took:
        for p, z, h in g.ROOFS: k.slab(p.buffer(18, **MITRE), z, z + 10, "white"); [k.slab(p.buffer(6 - i * 14, **MITRE), z + 10 + i * 12, z + 22 + i * 12, "roof_clay") for i in range(max(1, int(h / 14)))]
def wall_frame(f, at, a): return {90: (a, at, -1, 0), 270: (a, at, 1, 0), 0: (at, a, 0, 1), 180: (at, a, 0, -1)}[f]        # d > 0 of this frame goes AGAINST f: for a thing that looks to f give f + 180
def front(k, f, at, a0, a1, z0, z1, balcony=False, casing="white", pane="pane_day", sash="iron_sea", shutters=None):
    """a window seen from outside, with nothing behind it"""
    m = (a0 + a1) / 2; w = (a1 - a0) / 2; F = wall_frame((f + 180) % 360, at, m); P = lambda s, z: k.on(F, s, 0, z); n = (-F[3], F[2], 0); k.plate(F, rect(-w, z0, w, z1), .2, .9, pane, at=(w, z1), fit=(2 * w, z1 - z0)); k.sweep([P(w, z0), P(w, z1), P(-w, z1), P(-w, z0)], [(x, y * 1.5) for x, y in CASING_(7)], casing, n); k.box_on(F, -w - 10, w + 10, 0, 7, z0 - 3, z0 + .5, casing); k.box_on(F, -w - 9, w + 9, 0, 6, z1 + 7, z1 + 10, casing)
    for s in (-.9, .9): k.box_on(F, s * 1.1 - .9, s * 1.1 + .9, .9, 2.6, z0, z1, sash)
    k.box_on(F, -w, w, .9, 2.2, z0 + (z1 - z0) * .66 - .9, z0 + (z1 - z0) * .66 + .9, sash)
    if balcony: k.box_on(F, -w - 22, w + 22, 0, 44, z0 - 24, z0 - 16, casing); a = [k.on(F, s, d, z0 - 16) for s, d in ((w + 20, 1), (w + 20, 42), (-w - 20, 42), (-w - 20, 1))]; k.rail(a, "iron_sea", 36, "iron", 6, posts=False)
GROOVE = dict(walnut="walnut_dark", walnut_dark="ink", door_sea="sea_deep", ivory="ochre", white="stone")
def leaf_face(k, f, a, b, z0, h, d, mat, deep=.9, lock=1, metal="brass", kick=True):
    """one side of a real door: stiles and rails (grain along each), sunk panels with a moulding, a dark line and a raised field, brass plate with knob and keyhole.
    a < b along the wall, d = the front of the stiles, deep = how far the panels lie behind. lock = 1: the knob is at b, -1: at a, 0: none"""
    w = b - a; sw = 5.4 if w > 50 else 4.4; hw = 4.6; cols = 2 if w > 58 else 1; rows = ((10.5, 35.5), (43.5, h - 6.5)); dark = GROOVE.get(mat, mat) if GROOVE.get(mat, mat) in k.reg else mat; up = (-f[3], f[2], 0); P = lambda s, z: k.on(f, s, d - deep, z0 + z)
    for s0, s1 in ((a, a + sw), (b - sw, b)): k.box_on(f, s0, s1, d - deep, d, z0, z0 + h, mat)
    for c0, c1 in ((0, rows[0][0]), (rows[0][1], rows[1][0]), (rows[1][1], h)): k.box_on(f, a + sw, b - sw, d - deep, d, z0 + c0, z0 + c1, mat)
    for z_, y_ in rows:
        cw = (w - 2 * sw - (cols - 1) * hw) / cols; [k.box_on(f, a + sw + cw, a + sw + cw + hw, d - deep, d, z0 + z_, z0 + y_, mat) for _ in range(cols - 1)]
        for c in range(cols):
            s0 = a + sw + c * (cw + hw); s1 = s0 + cw; ring = lambda m: [P(s1 - m, z_ + m), P(s0 + m, z_ + m), P(s0 + m, y_ - m), P(s1 - m, y_ - m)]
            k.plate(f, rect(s0, z0 + z_, s1, z0 + y_), d - deep, d - deep + .06, dark, wall=True); k.sweep(ring(0), [(0, 0), (0, deep + .28), (.5, deep + .34), (1.1, deep - .1), (1.5, .32), (1.5, 0)], mat, up, closed=True)
            k.sweep(ring(2.5), [(0, 0), (0, .16), (2.2, .62), (2.2, 0)], mat, up, closed=True, smooth=None); k.plate(f, rect(s0 + 4.7, z0 + z_ + 4.7, s1 - 4.7, z0 + y_ - 4.7), d - deep + .05, d - deep + .62, mat, turn=1, at=(c * 31 + 17, 9))
    if kick: k.plate(f, rect(a + 1, z0 + 1, b - 1, z0 + 9), d, d + .18, metal); [k.box_on(f, s - .3, s + .3, d + .18, d + .3, z0 + z - .3, z0 + z + .3, "iron") for s in (a + 2, b - 2) for z in (2, 8)]
    if lock:
        s = b - sw / 2 if lock > 0 else a + sw / 2; z = z0 + 40; k.plate(f, rect(s - .7, z - 5.4, s + .7, z + 2.6).buffer(.55, 4), d, d + .3, metal); k.tube([k.on(f, s, d + .3, z), k.on(f, s, d + .75, z)], 1.15, metal, 16); k.tube([k.on(f, s, d + .7, z), k.on(f, s, d + 2, z)], .5, metal, 10); k.ball(*k.on(f, s, d + 2.9, z), 1.3, metal, 18, 12)
        k.plate(f, Point(s, z - 3).buffer(.38, 4).union(rect(s - .17, z - 4.2, s + .17, z - 3)), d + .3, d + .34, "ink")
def door(k, x, y, z, f, n="", mat="walnut", casing="walnut"):
    """a closed door with frame, hinges, number"""
    F = wall_frame((f + 180) % 360, y if f in (90, 270) else x, x if f in (90, 270) else y); P = lambda s, h: k.on(F, s, 0, z + h); k.plate(F, rect(-38, z, 38, z + 110), .1, .5, mat); k.sweep([P(38, 0), P(38, 110), P(-38, 110), P(-38, 0)], [(a, b * 1.2) for a, b in CASING], casing, (-F[3], F[2], 0))
    leaf_face(k, F, -37.8, 37.8, z + .3, 109.4, 1.3, mat, .8, -1); [k.tube([k.on(F, 37.9, 1.5, z + h - 2.2), k.on(F, 37.9, 1.5, z + h + 2.2)], .42, "brass", 10) for h in (14, 58, 98)]
    if n: k.plate(F, rect(-9, z + 74, 9, z + 84), .9, 1.8, "brass"); k.text(n, *k.on(F, 0, 2, z + 79), f, 17 if len(n) < 4 else 11, "40 26 16 255")
WARM = "255 232 200"
def lamps(k):
    """rooms that no area has lit itself (LIT = {...} in the area): plain lamps in rows, without a model"""
    k.area = "lamps"
    for q in k.gray.SPACE:
        if not q["lamp"] or q["n"] in k.lit: continue
        h = q["top"] - q["z"]; x0, y0, x1, y1 = q["p"].bounds; step = 430 if h < 260 else 680; nx, ny = max(1, round((x1 - x0) / step)), max(1, round((y1 - y0) / step))
        for i in range(nx):
            for j in range(ny):
                p = (x0 + (x1 - x0) * (i + .5) / nx, y0 + (y1 - y0) * (j + .5) / ny)
                if q["p"].buffer(-20).contains(Point(p)): k.lamp(*p, q["z"] + (130 if h < 200 else h - 70 if h < 500 else min(h - 120, 560)), 900 if h < 260 else 1800 if h < 500 else 3600, 800 if h < 260 else 1500 if h < 500 else 1900, WARM)
    for x, y, z, lm, r in k.gray.LAMP:
        q = next((q for q in k.gray.SPACE if q["z"] <= z <= q["top"] and q["p"].contains(Point(x, y))), None)
        if not (q and q["n"] in k.lit) and not any(h[0].contains(Point(x, y)) and h[1] < z < h[2] for h in k.dark): k.lamp(x, y, z, lm * .7, r, WARM)
def leaf(k, x0, y0, x1, y1, z0, z1, mat, metal="brass"):
    """a door that moves, both sides. Wider than 105: two wings with a seam in the middle. Nothing but the knobs stands out of the box"""
    lx = x1 - x0 > y1 - y0; w, t = (x1 - x0, y1 - y0) if lx else (y1 - y0, x1 - x0); h = z1 - z0; m = ((x0 + x1) / 2, (y0 + y1) / 2); n = 2 if w > 105 else 1; deep = .9; c = deep; k.box((x0 + .02, y0 + (c if lx else .02), z0), (x1 - .02, y1 - (c if lx else .02), z1), mat, solid=True) if lx else k.box((x0 + c, y0 + .02, z0), (x1 - c, y1 - .02, z1), mat, solid=True)
    for q in (-1, 1):
        f = (m[0], m[1], q, 0) if lx else (m[0], m[1], 0, q)
        for i in range(n):
            a = -w / 2 + w * i / n; b = a + w / n; e = .22 if n == 2 else 0; leaf_face(k, f, a + (e if i else 0), b - (0 if i else e), z0, h, t / 2, mat, deep, (1 if i == 0 else -1) if n == 2 else q, metal)
def plaque(d, w):
    """size of the letters and half the width of the name plate of a guard door (the builder uses it too)"""
    px = min(.26, (w - 34) / (len(d["words"]) * 44 * .68)); return px, min(w / 2 - 8, len(d["words"]) * 44 * .68 * px / 2 + 7)
def moving(k):
    """the looks of everything the script moves: {name: meshes}"""
    g = k.gray; out = {}; B = lambda p: tuple(round(v, 2) for v in p.bounds)
    for c in g.CELL: x0, y0, x1, y1 = B(c["p"]); out[c["n"]] = k.loose(lambda: leaf(k, x0, y0, x1, y1, c["z0"], c["z1"], "walnut"))
    def guarded(d):
        """the door and a dark enamel plate with a brass edge for its name (the words come from the builder, SIGN_Z in the middle of the leaf)"""
        x0, y0, x1, y1 = B(d["p"]); leaf(k, x0, y0, x1, y1, d["z0"], d["z1"], "door_sea" if d["kind"] == "staff" else "walnut"); lx = x1 - x0 > y1 - y0; w, t = (x1 - x0, y1 - y0) if lx else (y1 - y0, x1 - x0); _, half = plaque(d, w); z = d["at"][2]
        lo, hi = (-7, 20) if d["kind"] != "staff" else (2, 19)
        for q in (-1, 1): f = (d["at"][0], d["at"][1], q, 0) if lx else (d["at"][0], d["at"][1], 0, q); k.plate(f, rect(-half, z + lo, half, z + hi), t / 2 - .6, t / 2 + .35, "brass"); k.plate(f, rect(-half + .7, z + lo + .7, half - .7, z + hi - .7), t / 2 + .3, t / 2 + .55, "ink")
    for d in g.GATE: out[d["n"]] = k.loose(lambda: guarded(d))
    for l in g.LID:
        x0, y0, x1, y1 = B(l["p"]); z0, z1 = l["z0"], l["z1"]
        def make():
            if l["c"] == "grille" and x1 - x0 > 20 and y1 - y0 > 20:        # bars in a frame, lying
                k.box((x0, y0, z0), (x0 + 6, y1, z1), "iron", solid=True); k.box((x1 - 6, y0, z0), (x1, y1, z1), "iron", solid=True); k.box((x0 + 6, y0, z0), (x1 - 6, y0 + 6, z1), "iron", solid=True); k.box((x0 + 6, y1 - 6, z0), (x1 - 6, y1, z1), "iron", solid=True); [k.box((x0 + 6 + (x1 - x0 - 12) * i / 9 - 1.5, y0 + 6, z0 + 2), (x0 + 6 + (x1 - x0 - 12) * i / 9 + 1.5, y1 - 6, z1 - 2), "iron", solid=True) for i in range(1, 9)]
            elif l["c"] == "grille":        # bars, upright
                ax = x1 - x0 > y1 - y0; L = max(x1 - x0, y1 - y0); n = max(2, round(L / 12)); m = ((x0 + x1) / 2, (y0 + y1) / 2); k.box((x0, y0, z0), (x1, y1, z1), CLIP, solid=True)
                for i in range(n): a = -L / 2 + L * (i + .5) / n; k.cyl(m[0] + a * ax, m[1] + a * (not ax), z0, z1, 1.5, "iron", 8)
                for h in (z0 + 8, (z0 + z1) / 2, z1 - 12): k.box((x0, y0, h), (x1, y1, h + 4), "iron")
            else: k.slab(l["p"], z0, z1, dict(wood="walnut", brick="brick_dark", glass="glass").get(l["c"], "walnut"), solid=True)
        out[l["n"]] = k.loose(make)
    for n, f in k.rides.items(): out["ride_" + n] = k.loose(lambda: f(k))        # cable, lift, cage: built where the ride starts. The floor people stand on comes from the map
    return out
def build(g, gray, box=None, only=None):
    """everything. only = names of areas (preview), box = part of the map"""
    k = Kit(g, gray, box); k.took = set(); k.dark = []; k.rides = {}; k.parts = {}; mods = []
    skip = os.environ.get("MIRAGEM_SKIP", "").split()        # for a test build without an area that is in work
    for a in (AREAS if only is None else only):
        if a in skip or not os.path.exists(os.path.join(HERE, "areas", a + ".py")): continue
        m = importlib.import_module("areas." + a); mods.append((a, m)); STYLES.update(getattr(m, "STYLES", {})); k.rides.update(getattr(m, "RIDES", {})); k.took |= set(getattr(m, "TAKES", ())); k.lit |= set(getattr(m, "LIT", ()))
    for a, m in mods: k.area = a; getattr(m, "plan", lambda k: None)(k)        # plan(k): only k.hide and k.hide_text, before anything is built
    shell(k); rooms(k); defaults(k)
    for a, m in mods: k.area = a; m.build(k)
    lamps(k); k.area = "moving"; k.parts = moving(k); [[g.b.link(i) for i in L] for L in k.parts.values()] if box else None        # the map itself puts them into brushes (build_jb_miragem.py)
    k.area = "labels"
    for s, x, y, z, f, size in gray.TEXT:
        if not any(w in s for w in k.hidden_text): k.text(s, x, y, z + (9 if 40 <= size <= 70 and not s.isdigit() else 0), f, size)
    return k
SUN = dict(angle=(54, 327), energy=5.0, color=(1., .9, .76), sky=1.5, exposure=1.1)        # preview only. The map: build_jb_miragem.py
def panes(k):
    """glass for the preview (in the map every pane can be shot, build_jb_miragem.py makes them)"""
    for p, z0, z1 in k.gray.GLASS: q = k.gray.flat(p, z0, z1); k.slab(q[0], q[1], q[2], "glass_sea" if z1 - z0 < 40 else "glass")
    if "water" not in k.took: [k.slab(c, -289, -288, "water") for c in tiles(k.gray.WATER, 4096)]
MAP = dict(sky="materials/skybox/cs_italy_s2_skybox_2.vmat", skylight="1", post="lighting/postprocessing/cs_italy_s2_prefab/cs_italy_s2_postprocess.vpost", exposure=(.7, 1.6), lamps=(.45, 1.), light=dict(brightness="2.0", color="255 236 208", skyintensity="1.1"))        # the light of the map itself. lamps = (how much whiter, how much stronger) for all lamps of all areas
