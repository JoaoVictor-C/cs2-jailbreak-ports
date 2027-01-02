"""All materials of Hotel Miragem, for walls AND for our own models. Real surfaces (Poly Haven, CC0) in OUR colors, plus patterns drawn here.
    python projects/jb_miragem/look/materials.py [NAME ...]          writes materials/miragem/NAME.vmat (world) and m_NAME.vmat (the same for models), materials.json and TEMP/miragem_materials.jpg
    python projects/jb_miragem/look/materials.py compile             only the compiler
    python projects/jb_miragem/look/materials.py area AREA [NAME ...]   the own materials of an area, picture TEMP/miragem_look/AREA_mats.jpg
An area can bring its own: a dict MATERIALS in areas/NAME.py with the same kind of entries.
Entry: src = name at Poly Haven | color = our color (the picture gives only light and dark, keep = how much of its own color stays, contrast) | units = size of one picture in the map | px | rough = (times, plus) | bump | metal | alpha | glow"""
import json, os, subprocess, sys, time
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter as blur
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "../../jb_hotel_cs2/design")); from library import C, CACHE, RC, fetch, save
DIR = "materials/miragem"; REG = os.path.join(HERE, "materials.json")
IVORY, WHITE, SEA, SEAMID, SEALIGHT, BRASS, CORAL, ROSE, WINE, INK, STONE, GOLD = "#efe4cc", "#f6f1e5", "#235f59", "#4a958b", "#a3cfc4", "#c79a52", "#d2593f", "#d3a08c", "#6e1620", "#1d2124", "#cbbda3", "#d8ab55"
T = lambda src, color=None, units=80, px=1024, rough=(1, 0), **k: dict(src=src, color=color, units=units, px=px, rough=rough, **k)
MATS = dict(
    # ---- painted walls and ceilings
    ivory=T("beige_wall_001", IVORY, 96, contrast=.7), white=T("beige_wall_001", WHITE, 96, contrast=.6), ceiling=T("painted_plaster_wall", WHITE, 128, contrast=.5), sea=T("beige_wall_001", SEA, 96, rough=(.7, 0)), seamid=T("beige_wall_001", SEAMID, 96, rough=(.8, 0)), sealight=T("beige_wall_001", SEALIGHT, 96), coral=T("beige_wall_001", CORAL, 96, rough=(.8, 0)), rose=T("beige_wall_001", ROSE, 96), wine=T("beige_wall_001", WINE, 96), ink=T("beige_wall_001", INK, 96, rough=(.6, 0)), ochre=T("beige_wall_001", "#d9a95c", 96),
    facade=T("painted_plaster_wall", "#f0e3c8", 128, contrast=1.1), facade_old=T("white_plaster_02", "#eee0c4", 128, contrast=1.), plaster_old=T("concrete_wall_003", "#e6d9bf", 110, keep=.5),
    # ---- stone
    marble=T("marble_01", "#efe6d3", 100, 2048, (.35, .02), contrast=.8, keep=.3), marble_wall=T("grey_cartago_03", "#dfe3d6", 110, 1024, (.4, 0), contrast=.45), marble_sea=dict(draw="marble", a="#26605a", b="#9fc9bb", units=110, seed=2), marble_white=dict(draw="marble", a="#ece4d4", b="#a59a86", units=90, seed=6, veins=.6, cloud=.3), marble_black=T("dark_rock", "#24282a", 120, 1024, (.3, 0), contrast=.5), ashlar=T("white_sandstone_blocks_02", "#d8c8a9", 130, contrast=.8), blocks=T("large_sandstone_blocks_01", "#cdbd9d", 140, contrast=.8), rubble=T("rustic_stone_wall_02", "#b9a888", 110), granite=T("granite_tile_03", "#a39a8e", 80, contrast=.8), flags=T("floor_tiles_02", "#cfc1a5", 110, contrast=.9), terrace=T("floor_tiles_04", "#e0cba2", 130, contrast=.8, keep=.3), cobble=T("cobblestone_pavement", "#b9a98e", 120), hexstone=T("hexagonal_concrete_paving", "#c9bda6", 110), flagstone=T("monastery_stone_floor", "#8f857a", 130),
    terrazzo=T("marble_tiles", "#d9cfb9", 60, contrast=.7), mosaic=T("rounded_square_tiled_wall", "#e4dcc8", 48, rough=(.45, 0), contrast=.8), mosaic_sea=T("rounded_square_tiled_wall", "#2f8a80", 48, rough=(.3, 0), contrast=.9),
    # ---- tiles
    tile_sea=T("long_white_tiles", "#1f6f68", 62, rough=(.5, 0)), tile_mid=T("long_white_tiles", "#4fa79b", 62, rough=(.5, 0)), tile_white=T("long_white_tiles", "#f1ece0", 62, rough=(.5, 0)), tile_wine=T("long_white_tiles", "#6a1c22", 62, rough=(.5, 0)), tile_floor=T("interior_tiles", "#e2d8c3", 90, rough=(.6, 0)), terracotta=T("terracotta_floor_tiles", "#b5654a", 90), slate_floor=T("granite_tile", "#4a5254", 80),
    # ---- wood
    timber=dict(draw="wood", a="#3f3124", b="#8a7157", units=72, px=1024, seed=11, rough=(.25, 1)), walnut=dict(draw="wood", a="#3a2214", b="#70472b", units=72, px=2048, seed=3), walnut_dark=dict(draw="wood", a="#1c110b", b="#46301f", units=72, px=2048, seed=5), rosewood=dict(draw="wood", a="#3a150d", b="#7a3a22", units=60, px=1024, seed=8), oak=dict(draw="wood", a="#94703f", b="#c49c64", units=60, px=1024, seed=11), parquet=T("herringbone_parquet", "#95724c", 78, 2048, (.8, .08), keep=.25), parquet_dark=T("herringbone_parquet", "#614532", 78, 2048, (.8, .08), keep=.25), parquet_diag=T("diagonal_parquet", "#a17c55", 78, 2048, (.8, .08), keep=.25), planks=T("wood_planks", "#a5794c", 80, keep=.5), planks_old=T("brown_planks_03", "#8a7660", 90), planks_dark=T("dark_wooden_planks", "#4d3a2c", 90), planks_sea=T("green_rough_planks", "#3f7d73", 90), planks_white=T("green_rough_planks", "#f4ecda", 90, contrast=.8), deck=T("weathered_planks", "#9a8468", 80),
    # ---- brick, concrete, rock, ground
    brick=T("red_brick_03", "#a5563c", 90, keep=.4), brick_dark=T("brick_wall_001", "#5f3226", 90, keep=.4), brick_white=T("whitewashed_brick", "#ddd2bd", 90), concrete=T("concrete_floor_worn_001", "#a19a8e", 130), concrete_wall=T("concrete_wall_003", "#b5ab9a", 120, keep=.3), asphalt=T("asphalt_02", "#56544f", 160), gravel=T("floor_pebbles_01", "#c4b193", 90), pebbles=T("clean_pebbles", "#8b8276", 80),
    rock=T("rock_face_03", "#8c8377", 200, 2048), rock_dark=T("dark_rock_02", "#4b423b", 180, 2048, (.8, 0)), rock_wet=T("dark_rock_02", "#3b4a49", 180, 1024, (.35, 0)), rock_red=T("rock_face", "#7a4634", 180, 1024), rock_pale=T("rock_boulder_dry", "#a8a094", 300, 2048), rock_moss=T("mossy_rock", "#6f7558", 200, keep=.7), sugarloaf=T("worn_rock_natural_01", "#8d8a86", 900, 2048, contrast=1.4),
    lawn=T("leafy_grass", "#667f3e", 90, keep=.12), lawn_light=T("leafy_grass", "#7a9149", 90, keep=.12), wild=T("forrest_ground_01", "#6d7d42", 130, keep=.5), forest=T("forest_leaves_02", "#56602f", 130, keep=.5), earth=T("red_laterite_soil_stones", "#8c5537", 110, keep=.4), sand=T("coast_sand_01", "#d9c195", 110), hedge=T("leafy_grass", "#39562c", 50, keep=.1, contrast=1.6),
    # ---- roofs
    roof_clay=T("clay_roof_tiles_02", "#c65f3b", 90, keep=.4), roof_sea=T("long_white_tiles", "#3f8f84", 140, rough=(.9, 0), contrast=1.3), roof_slate=T("roof_slates_02", "#59615f", 90),
    # ---- metal. Needs buildcubemaps, black without
    brass=dict(draw="polish", a="#cda76a", units=48, px=512, metal=1, seed=4), brass_old=T("green_metal_rust", "#a07a3e", 80, 512, (.9, .15), metal=1, contrast=.9), copper=T("green_metal_rust", "#b5683f", 80, 512, (.6, .05), metal=1), steel=T("green_metal_rust", "#a9aeb0", 80, 512, (.6, .05), metal=1, contrast=.5), iron=T("green_metal_rust", "#26292b", 80, 512, (1, .1), contrast=.7), iron_white=T("green_metal_rust", "#f8f3e6", 80, 512, (.8, .05), contrast=.4), iron_sea=T("green_metal_rust", "#245f59", 80, 512, (.8, .05), contrast=.6), iron_coral=T("green_metal_rust", "#c9533b", 80, 512, (.8, .05), contrast=.6), rust=T("rusty_metal_02", "#8a5a3c", 90, keep=.7), plate=T("metal_plate", "#6f6a62", 70, keep=.2), corrugated=T("corrugated_iron", "#9a9f9d", 90),
    # ---- cloth
    velvet_wine=T("velour_velvet", "#74121f", 50, 512, contrast=.9), velvet_sea=T("velour_velvet", "#1d5750", 50, 512, contrast=.9), velvet_coral=T("velour_velvet", "#c4513a", 50, 512, contrast=.9), carpet_wine=T("dirty_carpet", "#6e2229", 64, contrast=.5), carpet_sea=T("dirty_carpet", "#2a6660", 64, contrast=.5), linen=dict(draw="cotton", a="#fdf6e8", units=24, px=512), cloth=dict(draw="damask", paper="#f4eddf", ink="#e6dcc8", units=72), felt=T("velour_velvet", "#17694a", 60, 512, contrast=.6), leather=T("brown_leather", "#5b2f1c", 50, 512, (.8, 0), contrast=.9), leather_sea=T("brown_leather", "#1f4a44", 50, 512, (.8, 0), contrast=.9), canvas=T("hessian_230", "#e9dcc0", 40, 512, contrast=.8),
    paper=T("beige_wall_001", "#e6dabf", 64, 512), bark=T("palm_tree_bark", "#9a8b76", 60),
    # ---- drawn here
    door_sea=T("beige_wall_001", "#21584f", 120, 512, (.45, 0), contrast=.35), sea_deep=dict(draw="flat", color="#0f302b", rough=(0, .6)),
    damask_sea=dict(draw="damask", paper="#3f7f76", ink="#2e6861", units=128), damask_cream=dict(draw="damask", paper="#ece1c8", ink="#d6c39a", units=128), damask_wine=dict(draw="damask", paper="#5f1c22", ink="#85383a", units=128), damask_coral=dict(draw="damask", paper="#dba18a", ink="#cb8871", units=128), stripe_sea=dict(draw="stripe", a="#dfe6d8", b="#8fbdb1", units=64), stripe_rose=dict(draw="stripe", a="#f0e2cd", b="#dcae97", units=64), stripe_awning=dict(draw="stripe", a="#f4ecdc", b="#cf5a40", units=64, cloth=True),
    checker_sea=dict(draw="checker", a="#ece2ce", b="#2b6159", units=128, px=2048), checker_black=dict(draw="checker", a="#ece2ce", b="#2a2b2d", units=128, px=2048), checker_wine=dict(draw="checker", a="#d9c6a4", b="#561a1e", units=128, px=2048),
    calcada=dict(draw="calcada", a="#e8dfcd", b="#34332f", units=256, px=2048), azulejo=dict(draw="azulejo", a="#f0eadb", b="#2c6f78", units=64), azulejo_sea=dict(draw="azulejo", a="#efe8d6", b="#2f8377", units=64),
    runner=dict(draw="runner", a="#b2402f", b="#1f4f49", units=128), rug_sea=dict(draw="rug", a="#1f5750", b="#a8402f", units=(192, 128), px=2048), rug_coral=dict(draw="rug", a="#a33a2c", b="#1e4c46", units=(192, 128), px=2048),
    panel_walnut=dict(draw="panel", base="walnut", units=64), panel_ivory=dict(draw="panel", base="ivory", units=64), panel_sea=dict(draw="panel", base="sea", units=64), panel_dark=dict(draw="panel", base="walnut_dark", units=64), coffer=dict(draw="coffer", base="white", units=128), tin=dict(draw="tin", a="#e9dfc9", units=48),
    # ---- light and glass
    glass=dict(draw="flat", color="#e6f2ec", alpha=.05, rough=(0, .06)), glass_sea=dict(draw="flat", color="#a9dccf", alpha=.14, rough=(0, .08)), glass_amber=dict(draw="flat", color="#e8a850", alpha=.4, rough=(0, .1)), pane_day=dict(draw="pane", units=(96, 96)),
    water=dict(draw="water", color="#2c6f6c", units=512, px=2048, complex=1), water_pool=dict(draw="water", color="#5fb5a8", units=256, px=1024, complex=1),
    lit=dict(draw="flat", color="#ffe2b0", glow=2.2), lit_soft=dict(draw="flat", color="#ffdca6", glow=.9), lit_sea=dict(draw="flat", color="#8ff0dc", glow=1.6), lit_coral=dict(draw="flat", color="#ff7a55", glow=1.6), mirror=dict(draw="flat", color="#dfe5e2", metal=1, rough=(0, .03)), porcelain=dict(draw="flat", color="#f3efe6", rough=(0, .12)), black=dict(draw="flat", color="#121314", rough=(0, .35)), gilded=dict(draw="polish", a="#dcae5c", units=48, px=512, metal=1, seed=9, rough=(1, .06)))
srgb = lambda c: np.array([int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)], "f4"); mix = lambda a, b, k: a * (1 - k[..., None]) + b * k[..., None]
smooth = lambda x, a, b: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))
def noise(size, seed, shape, stretch=1): a = np.random.default_rng(seed).standard_normal(shape).astype("f4"); a = blur(a, (size, size * stretch), mode="wrap"); return (a - a.mean()) / a.std()
def maps(h, units):
    """height in units > normal (green down, as Source 2 wants), soft dark corners"""
    s = h.shape[1] / units; dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * s / 2; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * s / 2; l = np.sqrt(dx * dx + dy * dy + 1); n = np.dstack((-dx / l, -dy / l, 1 / l)); ao = np.clip(1 - (blur(h, s * 1.2, mode="wrap") - h) * 1.1, .35, 1); return n, ao
def photo(src, px):
    fetch(src, "2k" if px > 1024 else "1k", "texture"); d = f"{CACHE}/{src}"; load = lambda f, m: np.asarray(Image.open(f"{d}/{f}.jpg").convert("RGB").resize((px, px), 3)).astype("f4") / 255; c, n, a = load("diff", 0), load("nor_gl", 0), load("arm", 0); n = n.copy(); n[..., 1] = 1 - n[..., 1]; return c, n * 2 - 1, a
def recolor(c, color, contrast=1., keep=0.):
    l = c @ np.array((.3, .59, .11), "f4"); m = l.mean(); k = (np.clip(l / m, .05, 4) ** contrast)[..., None]; k /= k.mean(); out = srgb(color) * k
    return np.clip(out * (1 - keep) + keep * np.clip(c / c.mean((0, 1)), 0, 3) * srgb(color), 0, 1)
def damask(q, px):
    fetch("floral_jacquard", "1k", "texture"); p = np.asarray(Image.open(f"{CACHE}/floral_jacquard/diff.jpg").convert("L")).astype("f4"); b = blur(p, 2, mode="wrap"); lo, hi = np.percentile(b, (12, 88)); m = smooth(b, lo + (hi - lo) * .35, lo + (hi - lo) * .65); m = np.asarray(Image.fromarray((m * 255).astype("u1")).resize((px // 2, px), 3)) / 255; return np.tile(m, (1, 2)).astype("f4")
def draw(name, q):
    """color, height (units), rough"""
    kind = q["draw"]; w, hh = q["units"] if isinstance(q.get("units", 64), tuple) else (q.get("units", 64),) * 2; px = q.get("px", 1024); S = (px * hh // w if w != hh else px, px); y, x = np.mgrid[:S[0], :S[1]].astype("f4"); u, v = x / S[1] * w, y / S[0] * hh; A, B = (srgb(q.get(k, "#ffffff")) for k in "ab")
    if kind == "flat": S = (64, 64); return np.ones((*S, 3), "f4") * srgb(q["color"]), np.zeros(S, "f4"), np.zeros(S, "f4")
    if kind == "damask": m = damask(q, px); n = noise(1.2, 1, S); k = mix(srgb(q["paper"]) * (1 + .012 * n[..., None]), srgb(q["ink"]) * np.ones((*S, 3), "f4"), m * .9); return k, .05 * m + .008 * n, .72 - .22 * m
    if kind == "wood":        # figured veneer under satin varnish, the grain runs along u. a = dark, b = light. models: models_blender.py turns it along each part
        r = q.get("seed", 1); slow, flame, band = noise(px / 26, r, S, 5), noise(px / 60, r + 1, S, 9), noise(px / 9, r + 2, S, 2.5); fiber, pore = noise(.8, r + 3, S, 45), noise(.7, r + 4, S, 12); ring = .5 + .5 * np.sin(2 * np.pi * (v / hh * 11 + .55 * slow)); ring = ring ** 1.7
        m = np.clip(.47 + .26 * (ring - .4) + .09 * flame + .07 * band + .07 * fiber, 0, 1); holes = smooth(pore, 1.5, 2.4); k = mix(A * np.ones((*S, 3), "f4"), B * np.ones((*S, 3), "f4"), m) * (1 - .35 * holes[..., None]); return np.clip(k, 0, 1), -.012 * holes + .002 * fiber, np.clip(.36 - .07 * (ring - .4) + .02 * fiber + .15 * holes, .2, .7)
    if kind == "marble":        # one polished stone without joints: clouds and thin veins that wander. a = the stone, b = the veins
        r = q.get("seed", 1); warp, warp2, cloud, fine = noise(px / 9, r, S), noise(px / 22, r + 1, S), noise(px / 14, r + 2, S), noise(px / 120, r + 3, S); g = q.get("veins", .8); V = np.zeros(S, "f4")
        for (i, j), f, thin, w_ in (((1, 1), 1.5, .05, 1), ((2, -1), 1.1, .035, .6), ((-1, 3), .8, .025, .4)): d = np.abs(np.sin(np.pi * (i * u / w + j * v / hh) + f * warp + .5 * f * warp2 + .05 * fine)); V = np.maximum(V, np.exp(-d / thin) * w_ * np.clip(.5 + .45 * np.roll(cloud, 37 * (i + 3), 1), 0, 1))
        c_ = q.get('cloud', 1); k = A * (1 + .1 * c_ * cloud + .035 * c_ * fine + .05 * c_ * warp2)[..., None]; k = mix(k, B * np.ones((*S, 3), "f4"), V * g); return np.clip(k, 0, 1), np.zeros(S, "f4"), np.clip(.2 + .03 * cloud + .05 * V, .1, .5)
    if kind == "cotton":        # fine cloth: threads that only show from very near, soft creases
        t = 2 * np.pi * 88 / w; weave = np.sin(u * t) * np.sin(v * t); crease, n = noise(px / 16, 2, S), noise(.9, 3, S); k = A * (1 + .018 * weave + .012 * n + .012 * crease)[..., None]; return np.clip(k, 0, 1), .004 * weave + .06 * crease, np.full(S, .82, "f4")
    if kind == "polish":        # metal that somebody polishes every morning: clouds in the shine, no rust
        r = q.get("seed", 1); cloud, hair = noise(px / 18, r, S), noise(.7, r + 1, S, 30); k = A * (1 + .03 * cloud + .004 * hair)[..., None]; return np.clip(k, 0, 1), .0003 * hair, np.clip(.24 + .04 * cloud + .012 * hair, .1, .6)
    if kind == "stripe": t = (u % 32) / 32; m = smooth(np.abs(t - .5), .24, .26); line = np.exp(-((np.abs(t - .5) - .29) * 32 / .35) ** 2); n = noise(1.1, 2, S, 2 if q.get("cloth") else 1); k = mix(A * np.ones((*S, 3), "f4"), B * np.ones((*S, 3), "f4"), m); k = mix(k, B * .8 * np.ones((*S, 3), "f4"), line * .5) * (1 + .015 * n[..., None]); return k, .01 * n, np.full(S, .8, "f4")
    if kind == "checker":
        c, nn, a = photo("marble_01", px); l = c.mean(2); l = l / blur(l, 60, mode="wrap"); c2 = photo("dark_rock", px)[0].mean(2); c2 = c2 / blur(c2, 60, mode="wrap"); s = 32; m = (((u // s) + (v // s)) % 2).astype("f4"); d = np.minimum(np.minimum(u % s, s - u % s), np.minimum(v % s, s - v % s)); g = smooth(d, .05, .3); tone = np.random.default_rng(3).normal(1, .035, (int(hh // s), int(w // s)))[(v // s).astype(int), (u // s).astype(int)]
        k = mix(A * (l ** .6)[..., None], B * np.clip(c2, .4, 3)[..., None] ** .6, m) * tone[..., None]; k = k * (.45 + .55 * g[..., None]); walk = noise(px / 14, 6, S); return np.clip(k, 0, 1), .12 * g, .13 + .035 * walk + .5 * (1 - g)
    if kind == "calcada":        # the waves of the pavements of Rio: small black and white stones laid by hand
        r = np.random.default_rng(5); n = 64; P = np.stack(np.meshgrid(np.arange(n), np.arange(n)), -1).reshape(-1, 2) + .5 + r.uniform(-.24, .24, (n * n, 2)); from scipy.spatial import cKDTree
        Q = np.concatenate([P + (i * n, j * n) for i in (-1, 0, 1) for j in (-1, 0, 1)]) * w / n; d, i = cKDTree(Q).query(np.stack((u.ravel(), v.ravel()), -1), 2, workers=4); e = (d[:, 1] - d[:, 0]).reshape(S).astype("f4"); stone = Q[i[:, 0]]; wave = (stone[:, 1] + 24 * np.sin(stone[:, 0] * 2 * np.pi / 128)) % 64; m = (wave > 32).astype("f4").reshape(S); tone = r.normal(1, .09, n * n)[i[:, 0] % (n * n)].reshape(S); g = smooth(e, .15, .8); k = mix(A * np.ones((*S, 3), "f4"), B * np.ones((*S, 3), "f4"), m) * tone[..., None]; k = mix(srgb("#8d8068") * np.ones((*S, 3), "f4"), k, g); return np.clip(k, 0, 1), .35 * smooth(e, 0, 1.6), .62 - .2 * g
    if kind == "azulejo":        # painted tiles 16 x 16: a flower in the middle, quarter circles in the corners
        s = 16; a = (u % s) / s * 2 - 1; b = (v % s) / s * 2 - 1; r = np.hypot(a, b); th = np.arctan2(b, a); cr = np.hypot(1 - abs(a), 1 - abs(b)); m = smooth(.06 - np.abs(r - (.42 + .16 * np.cos(4 * th))), 0, .03) + smooth(.05 - np.abs(cr - .55), 0, .03) + smooth(.05 - np.abs(cr - .36), 0, .03) * .8 + smooth(.13 - r, 0, .03) + smooth(.2 - cr, 0, .03) + .55 * smooth(.1 - np.abs(r - .27) * (1 + 2 * np.abs(np.sin(2 * th))), 0, .05); m = np.clip(m, 0, 1) * np.clip(.86 + .12 * noise(6, 8, S), 0, 1); d = np.minimum(s / 2 * (1 - abs(a)), s / 2 * (1 - abs(b))); g = smooth(d, .05, .28); tone = np.random.default_rng(9).normal(1, .03, (int(hh // s), int(w // s)))[(v // s).astype(int), (u // s).astype(int)]; k = mix(A * np.ones((*S, 3), "f4"), B * np.ones((*S, 3), "f4"), m) * tone[..., None] * (.5 + .5 * g[..., None]); return np.clip(k, 0, 1), .16 * smooth(d, 0, .8) + .01 * noise(25, 10, S), .1 + .5 * (1 - g)
    if kind in ("runner", "rug"):        # runner: across = u (one picture wide), along = v
        m = np.tile(damask(q, 512), (4, 4))[:S[0], :S[1]]; d = np.minimum(u, w - u) if kind == "runner" else np.minimum(np.minimum(u, w - u), np.minimum(v, hh - v)); gold = srgb("#c99c4f") * np.ones((*S, 3), "f4"); k = mix(A * np.ones((*S, 3), "f4"), A * .72, m * .9); k = np.where((d < 14)[..., None], mix(B * np.ones((*S, 3), "f4"), B * 1.45, m * .8), k)
        t = (v % 16) / 16 if kind == "runner" else ((u + v) % 16) / 16; leaf = smooth(1.9 - np.abs(d - 8.2) - 3.4 * np.abs(t - .5), 0, .5)
        for a, b, e in ((3, .6, .95), (13.6, .7, .95), (16, .25, .8)): k = mix(k, gold, np.exp(-((d - a) / b) ** 4) * e)
        k = mix(k, gold, leaf * .85); pile = noise(.9, 12, S); return np.clip(k * (1 + .06 * pile[..., None]) * (1 + .05 * noise(60, 13, S)[..., None]), 0, 1), .05 * pile, np.full(S, .93, "f4")
    if kind == "panel":        # a raised field in a frame, one picture = one field 64 x 64
        b = MATS[q["base"]]; wood = "src" not in b
        if wood: c, _, rr = draw(q["base"], dict(b, units=(w, hh), px=px)); c = np.rot90(c).copy() if c.shape[0] == c.shape[1] else c; rr = np.rot90(rr).copy() if rr.shape[0] == rr.shape[1] else rr; a = np.repeat(rr[..., None], 3, 2); b = dict(b, rough=(1, 0))
        else: c, nn, a = photo(b["src"], px); c = recolor(c, b["color"], b.get("contrast", 1), b.get("keep", 0))
        d = np.minimum(np.minimum(u, w - u), np.minimum(v, hh - v)) - 6; h = np.interp(d, (-6, -1.2, -.6, 0, .5, 1.1, 1.8, 5.5, 6.2, 7), (0, 0, .35, .1, -.55, -.6, -.5, .15, .2, .2)).astype("f4"); k = c * (1 - .28 * np.exp(-((d - .9) / .8) ** 2))[..., None]; return np.clip(k, 0, 1), h + .006 * (np.rot90(noise(1.5, 14, S, 20)) if S[0] == S[1] else noise(1.5, 14, S, 20)), np.clip(a[..., 1] * b["rough"][0] + b["rough"][1], 0, 1)
    if kind == "coffer": d = np.minimum(np.minimum(u, w - u), np.minimum(v, hh - v)); h = np.interp(d, (0, 9, 10, 13, 16, 20, 23, 64), (0, 0, -1, -1.2, -3.6, -4.4, -5.4, -5.4)).astype("f4"); r = np.hypot(u - w / 2, v - hh / 2); th = np.arctan2(v - hh / 2, u - w / 2); h = h + 1.6 * smooth(15 + 4 * np.cos(8 * th) - r, 0, 4) * (1 - .5 * smooth(6 - r, 0, 3)); k = srgb(WHITE) * np.ones((*S, 3), "f4") * (1 - .05 * smooth(d, 9, 20)[..., None]); return k, h, np.full(S, .75, "f4")
    if kind == "tin": s = 24; a = (u % s) / s * 2 - 1; b = (v % s) / s * 2 - 1; r = np.hypot(a, b); th = np.arctan2(b, a); h = .5 * smooth(.62 + .2 * np.cos(4 * th) - r, 0, .18) - .3 * smooth(.2 - r, 0, .1) + .4 * smooth(np.maximum(abs(a), abs(b)), .9, .97); return A * np.ones((*S, 3), "f4") * (1 + .03 * noise(20, 15, S)[..., None]), h, np.full(S, .4, "f4")
    if kind == "water": k = px / w; h = sum(a * noise(f * k, i, S, 1 + i % 2) for i, (f, a) in enumerate(((26, 1.5), (11, .6), (4.5, .2), (1.8, .05)))); return srgb(q["color"]) * (1 + .05 * noise(40 * k, 9, S)[..., None]), h.astype("f4"), np.full(S, .05, "f4")
    if kind == "pane":        # a window seen from outside by day: dark room, bright curtain at both sides
        t = np.abs(u / w * 2 - 1); fold = .5 + .5 * np.sin(u * 1.9 + 1.2 * np.sin(u * .4)); cur = smooth(t, .42 + .12 * (v / hh) ** 2, .47 + .12 * (v / hh) ** 2); k = mix(srgb("#23302f") * (1.25 - .5 * v / hh)[..., None], srgb("#e6dcc6") * (.55 + .35 * fold)[..., None], cur); return np.clip(k, 0, 1), np.zeros(S, "f4"), np.full(S, .05, "f4")
    raise KeyError(kind)
def vmat(name, q, shader, pre=""):
    L = "Layer1" if "lightmapped" in shader else ""; p = f"{DIR}/{name}"; t = f'"Layer0"\n{{\n\t"Shader"\t\t"{shader}"\n\t"Texture{L}Color"\t\t"{p}_color.png"\n\t"Texture{L}Normal"\t\t"{p}_normal.png"\n\t"Texture{L}Roughness"\t\t"{p}_rough.png"\n\t"Texture{L}AmbientOcclusion"\t\t"{p}_ao.png"\n'
    if q.get("metal"): t += f'\t"F_METALNESS_TEXTURE"\t\t"1"\n\t"Texture{L}Metalness"\t\t"{p}_metal.png"\n'
    if q.get("alpha"): t += f'\t"F_BLEND_MODE"\t\t"1"\n\t"TextureTranslucency"\t\t"{p}_trans.png"\n'
    if q.get("glow"): t += f'\t"F_SELF_ILLUM"\t\t"1"\n\t"TextureSelfIllumMask"\t\t"[1.000000 1.000000 1.000000 0.000000]"\n\t"g_flSelfIllumScale"\t\t"{q["glow"]}"\n'
    open(f"{C}/{DIR}/{pre}{name}.vmat", "w", newline="\n").write(t + f'\t"SystemAttributes"\n\t{{\n\t\t"PhysicsSurfaceProperties"\t\t"{surface(name, q)}"\n\t}}\n}}\n')
def glass(name, q, pre=""):
    """the glass of CS2 itself (content/csgo/workshop/content_examples/breakable_glass): see through, colors what is behind, does not stop the sun. csgo_complex with F_BLEND_MODE stays opaque"""
    c = srgb(q["color"]); v = lambda *a: "[%.6f %.6f %.6f 0.000000]" % a
    open(f"{C}/{DIR}/{pre}{name}.vmat", "w", newline="\n").write(f'"Layer0"\n{{\n\t"Shader"\t\t"csgo_glass.vfx"\n\t"F_DO_NOT_CAST_SHADOWS"\t\t"1"\n\t"g_bFogEnabled"\t\t"1"\n\t"g_flTranslucencyRemap"\t\t"[0.000 1.000]"\n\t"GlassMaskColor"\t\t"{v(*c)}"\n\t"GlassMaskTranslucency"\t\t"{v(*[q["alpha"]] * 3)}"\n\t"GlassMaskTransmission"\t\t"{v(.3, .3, .3)}"\n\t"GlassTintColor"\t\t"{v(*c)}"\n\t"TextureNormal"\t\t"{DIR}/{name}_normal.png"\n\t"TextureRoughness"\t\t"{DIR}/{name}_rough.png"\n\t"g_flModelTintAmount"\t\t"1.000"\n\t"SystemAttributes"\n\t{{\n\t\t"PhysicsSurfaceProperties"\t\t"glass"\n\t}}\n}}\n')
def surface(n, q):
    for w, s in (("carpet", "carpet"), ("rug", "carpet"), ("runner", "carpet"), ("velvet", "carpet"), ("lawn", "grass"), ("wild", "grass"), ("forest", "grass"), ("sand", "sand"), ("gravel", "gravel"), ("pebbles", "gravel"), ("earth", "dirt"), ("glass", "glass"), ("parquet", "wood"), ("planks", "wood"), ("walnut", "wood"), ("rosewood", "wood"), ("oak", "wood"), ("deck", "wood"), ("panel", "wood"), ("tile", "tile"), ("marble", "tile"), ("checker", "tile"), ("mosaic", "tile"), ("azulejo", "tile"), ("iron", "metal"), ("steel", "metal"), ("brass", "metal"), ("plate", "metal"), ("corrugated", "metal"), ("rock", "rock")):
        if w in n: return s
    return "concrete"
def make(name, q):
    px = q.get("px", 1024); w = q.get("units", 64); w = w if isinstance(w, tuple) else (w, w); p = f"{C}/{DIR}/{name}"; u8 = lambda a: Image.fromarray(np.clip(a * 255 + .5, 0, 255).astype("u1")); m = tuple(q.get("rough", (1, 0)))
    if "src" in q: c, n, a = photo(q["src"], px); c = recolor(c, q["color"], q.get("contrast", 1.), q.get("keep", 0.)) if q.get("color") else c; b = q.get("bump", 1.); n = n * (b, b, 1); ao, r = a[..., 0], np.clip(a[..., 1] * m[0] + m[1], .03, 1)
    else: c, h, r = draw(name, q); n, ao = maps(h, w[0]) if q["draw"] != "flat" else (np.dstack([np.zeros(h.shape)] * 2 + [np.ones(h.shape)]), np.ones(h.shape)); r = np.clip(r * (m[0] or 1) + m[1], .03, 1)
    save(u8(c), p + "_color.png"); save(u8(n * .5 + .5), p + "_normal.png"); save(u8(ao), p + "_ao.png"); save(u8(r), p + "_rough.png")
    if q.get("metal"): save(u8(np.full((64, 64), float(q["metal"]))), p + "_metal.png")
    if q.get("alpha"): save(u8(np.full((64, 64), float(q["alpha"]))), p + "_trans.png")
    if q.get("alpha"): glass(name, q); glass(name, q, "m_")
    see = q.get("complex") or q.get("alpha") or q.get("metal") or q.get("glow"); (vmat(name, q, "csgo_complex.vfx" if see else "csgo_lightmappedgeneric.vfx"), vmat(name, q, "csgo_complex.vfx", "m_")) if not q.get("alpha") else None
    return name, dict(units=list(w), glow=q.get("glow", 0), alpha=q.get("alpha", 0), metal=q.get("metal", 0), rough=round(float(r.mean()), 3), color="#%02x%02x%02x" % tuple(int(v * 255) for v in c.reshape(-1, 3).mean(0)))
def registry(): return json.load(open(REG)) if os.path.exists(REG) else {}
def write(todo, area=""):
    from concurrent.futures import ThreadPoolExecutor as E; os.makedirs(f"{C}/{DIR}", exist_ok=True)
    with E(4) as e: done = dict(e.map(lambda i: make(*i), todo.items()))
    lock = REG + ".lock"        # many areas write at the same time: one after the other, or one loses its entries
    while True:
        try: os.close(os.open(lock, os.O_CREAT | os.O_EXCL)); break
        except (FileExistsError, PermissionError):
            try: os.remove(lock) if time.time() - os.path.getmtime(lock) > 30 else time.sleep(.2)
            except OSError: time.sleep(.2)
    old = registry(); [q.update(area=area) for q in done.values() if area]; old.update(done); tmp = REG + f".{os.getpid()}"; open(tmp, "w", newline="\n").write("{\n" + ",\n".join(f' "{k}": {json.dumps(v)}' for k, v in sorted(old.items())) + "\n}\n"); os.replace(tmp, REG); os.remove(lock); return done
def sheet(names, out):
    n = 10; S = Image.new("RGB", (n * 180, 200 * ((len(names) + n - 1) // n)), "white"); D = ImageDraw.Draw(S)
    for i, k in enumerate(names): S.paste(Image.open(f"{C}/{DIR}/{k}_color.png").convert("RGB").resize((176, 176)), (i % n * 180, i // n * 200)); D.text((i % n * 180 + 2, i // n * 200 + 180), k, fill="black")
    S.save(out, quality=88); print(out)
if __name__ == "__main__":
    A = sys.argv[1:]
    if A[:1] == ["area"]:        # the own materials of an area
        sys.path[:0] = [HERE]; import preview, importlib, common, gray, house; M = importlib.import_module("areas." + A[1]).MATERIALS; done = write({n: q for n, q in M.items() if not A[2:] or n in A[2:]}, A[1]); print(len(done), "materials"); sheet(list(done), os.environ["TEMP"] + f"/miragem_look/{A[1]}_mats.jpg"); sys.exit()
    if A != ["compile"]: done = write({n: q for n, q in MATS.items() if not A or n in A}); print(len(done), "materials"); sheet([n for n in MATS if n in done], os.environ["TEMP"] + "/miragem_materials.jpg")
    if A == ["compile"]: r = subprocess.run([RC, "-nop4", "-i", f"{C}/{DIR}/*.vmat"], capture_output=True, text=True, errors="replace"); print("\n".join(l for l in r.stdout.splitlines() if "compiled," in l or "rror" in l)[-1500:])
