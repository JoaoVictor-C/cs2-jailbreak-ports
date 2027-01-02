"""The materials of the hotel walls and floors, made from a height map: shape > normal map, dark corners, worn edges, dust. So every scratch has a reason, nothing is painted by chance.
    python projects/jb_hotel_cs2/design/surfaces.py [NAME ...]      trim, brass, wallpaper, marble, plaster, rug, grime. Writes materials/hotel/w_*.vmat and %TEMP%/hotel_library/surfaces.jpg
TRIM = one picture with all wood shapes side by side (a "trim sheet"): 2048 x 2048 pixel = 128 x 128 units. Rows from the bottom in units, see ROWS"""
import os, sys
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as blur, zoom
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); from library import C, CACHE, RC, save
import subprocess
N = 2048; PX = N / 128        # pixels per unit
# name = (from, to) in units. panel: a wall 48 high with two panels of 64. rail: the strip on top of it. plain: painted wood for skirting, posts and the back of things. case: frame around doors and windows
ROWS = dict(panel=(0, 48), rail=(48, 54), case=(54, 64), plain=(64, 96), cream=(96, 128))
rng = np.random.default_rng(7)
def noise(size, seed=0, shape=(N, N), stretch=1):
    """soft noise that fits at the borders. size = pixels of one spot, stretch > 1 = long spots along x"""
    a = np.random.default_rng(seed).standard_normal(shape); a = blur(a, (size, size * stretch), mode="wrap"); return (a - a.mean()) / a.std()
def grain(seed): return noise(1.3, seed, stretch=60) * .6 + noise(4, seed + 1, stretch=50) * .4
smooth = lambda x, a, b: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))
def panels(u, v, w, h, edge):
    """height (units) of raised panels in a frame. u, v = place in units, w x h = one field"""
    du = np.minimum(u % w, w - u % w); dv = np.minimum(v, h - v); d = np.minimum(du, dv) - edge        # distance to the edge of the frame
    z = np.where(d < 0, 0, 0.); z = z - .9 * smooth(d, 0, .5); z = z + .45 * np.exp(-((d - 1.1) / .38) ** 2); z = z + .75 * smooth(d, 2.6, 5.2); return z
def maps(h, units=128):
    """height in units > normal map (green points down, as Source 2 wants), ambient shadow, edges that stick out, hollows"""
    px = h.shape[1] / units; gy, gx = np.gradient(np.pad(h, 2, mode="wrap") * px); gx, gy = gx[2:-2, 2:-2], gy[2:-2, 2:-2]; n = np.dstack([-gx, -gy, np.ones_like(h)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    ao = np.ones_like(h); cur = np.zeros_like(h)
    for s in (.35, .9, 2.4): b = blur(h, s * px, mode="wrap"); ao *= 1 - np.clip((b - h) / s * 1.1, 0, .5); cur += (h - b) / s
    return n, ao, np.clip(cur, 0, 1), np.clip(-cur, 0, 1)
def write(name, color, h, rough, metal=None, units=128, shader="csgo_lightmappedgeneric.vfx", surface="wood", bump=1., alpha=None, blend=False):
    out = f"materials/hotel/w_{name}"; p = f"{C}/{out}"; n, ao, *_ = maps(h * bump, units); L = "Layer1" if "lightmapped" in shader else ""
    u8 = lambda a: Image.fromarray(np.clip(a * 255 + .5, 0, 255).astype("u1")); save(u8(color), p + "_color.png"); save(u8(n * .5 + .5), p + "_normal.png"); save(u8(ao), p + "_ao.png"); save(u8(rough), p + "_rough.png")
    t = f'"Layer0"\n{{\n\t"Shader"\t\t"{shader}"\n\t"Texture{L}Color"\t\t"{out}_color.png"\n\t"Texture{L}Normal"\t\t"{out}_normal.png"\n\t"Texture{L}Roughness"\t\t"{out}_rough.png"\n\t"Texture{L}AmbientOcclusion"\t\t"{out}_ao.png"\n'
    if metal is not None: save(u8(metal), p + "_metal.png"); t += f'\t"F_METALNESS_TEXTURE"\t\t"1"\n\t"Texture{L}Metalness"\t\t"{out}_metal.png"\n'
    if alpha is not None: save(u8(alpha), p + "_trans.png"); t += f'\t"F_BLEND_MODE"\t\t"1"\n\t"TextureTranslucency"\t\t"{out}_trans.png"\n'
    open(p + ".vmat", "w", newline="\n").write(t + f'\t"SystemAttributes"\n\t{{\n\t\t"PhysicsSurfaceProperties"\t\t"{surface}"\n\t}}\n}}\n'); SEEN[name] = (color, ao, n)
SEEN = {}
srgb = lambda c: np.array([int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)])
mix = lambda a, b, k: a * (1 - k[..., None]) + b * k[..., None]
flip = lambda a: a[::-1].copy()        # row 0 of a picture is the top, our units count from the bottom
def trim():
    y, x = np.mgrid[:N, :N]; u, v = x / PX, y / PX; h = np.zeros((N, N)); row = lambda n: (v >= ROWS[n][0]) & (v < ROWS[n][1])
    a, b = ROWS["panel"]; h = np.where(row("panel"), panels(u, v - a, 64, b - a, 5), h)
    for name, prof in (("rail", ((0, .15), (.1, .8), (.22, .3), (.34, .95), (.8, 1.), (.92, .6), (1, .1))), ("case", ((0, .2), (.06, .9), (.16, .9), (.2, .35), (.3, .5), (.62, .5), (.68, 1.1), (.86, 1.1), (1, .1)))):
        a, b = ROWS[name]; q = (v - a) / (b - a); h = np.where(row(name), blur(np.interp(q[:, :1], *zip(*prof)), (3, 0)) * 1.0, h)
    h = h + (.012 * grain(1) + .02 * noise(40, 3)) * np.where(row("cream"), .22, 1); n, ao, out, deep = maps(h)
    # paint: dark green, thin where hands and shoes touch it, the old lighter coat and the wood under it come through at the edges
    green, light, wood = srgb("#3a5745"), srgb("#4d6b57"), srgb("#8a6a45"); spots = noise(60, 5) * .5 + noise(14, 6) * .5; k = mix(green * np.ones((N, N, 1)), light, np.clip(.3 + .16 * noise(90, 8) + .1 * noise(3, 9, stretch=20), 0, 1))
    wear = np.clip((out * 2.1 - .46 + spots * .2) * 3, 0, 1); k = mix(k, light * 1.25, np.clip(wear * .8, 0, 1)); bare = np.clip((out * 2.1 - .92 + spots * .27 + .1 * noise(3, 11)) * 5, 0, 1); k = mix(k, wood * (1 + .12 * grain(12)[..., None]), bare * .9)
    dirt = np.clip(deep * 1.5 + np.clip(.1 - .05 * v, 0, 1) * (v < 2), 0, 1); k = k * (1 - .5 * dirt[..., None]); cream = row("cream"); c = srgb("#e6dcc6") * (1 + .014 * noise(70, 14)[..., None] + .004 * noise(3, 15, stretch=6)[..., None]); c = mix(c, srgb("#b9a684"), np.clip(noise(120, 16) * .12, 0, .3)); k = np.where(cream[..., None], c, k)
    r = .46 + .05 * noise(50, 20) + .025 * grain(21) + .22 * bare + .15 * dirt; r = np.where(cream, .62 + .03 * noise(60, 22), r); write("trim", flip(k), flip(h), flip(r))
def brass():
    y, x = np.mgrid[:1024, :1024]; s = (1024, 1024); h = .004 * noise(1, 30, s, stretch=40); k = srgb("#c79a52") * (1 + .05 * noise(80, 31, s)[..., None]); old = np.clip(noise(70, 32, s) * .3 + noise(9, 33, s) * .08 + noise(2, 35, s) * .07, 0, 1); k = mix(k, srgb("#8a6833"), old * .7)
    write("brass", k, h, .3 + .3 * old + .04 * noise(1, 34, s, stretch=40), np.clip(1 - old * .15, 0, 1), units=64, surface="metal", shader="csgo_complex.vfx")        # metal needs this shader: with csgo_lightmappedgeneric it is black in the game
def wallpaper():
    """the damask of a real cloth (floral_jacquard, Poly Haven, CC0) printed in gold beige on cream paper, rolls 32 units wide, one pattern per roll, with seams, sun and hands have changed it a little"""
    p = np.array(Image.open(f"{CACHE}/floral_jacquard/diff.jpg").convert("L")).astype("f4") / 255; big = blur(p, 2, mode="wrap"); lo, hi = np.percentile(big, (12, 88)); print_ = smooth(big, lo + (hi - lo) * .35, lo + (hi - lo) * .65); q = Image.fromarray((print_ * 255).astype("u1")).resize((N // 4, N // 2), 3); m = np.tile(np.array(q) / 255, (2, 4)); y, x = np.mgrid[:N, :N]
    paper = srgb("#dfd9ca") * (1 + .014 * noise(1.2, 41)[..., None] + .02 * noise(150, 42)[..., None]); ink = srgb("#bfb195"); worn = np.clip(.86 + .1 * noise(70, 43) + .05 * noise(6, 44), 0, 1); k = mix(paper, ink * np.ones((N, N, 1)), m * worn * .78)
    roll = N // 4; d = np.minimum(x % roll, roll - x % roll); tone = np.repeat(np.array([1, .985, 1.01, .99]), roll)[None, :, None]; k = k * tone * (1 - .16 * np.exp(-(d / 1.6) ** 2))[..., None]; h = .05 * m + .01 * noise(1.2, 45) - .07 * np.exp(-(d / 2.) ** 2); write("wallpaper", k, h, .74 - .2 * m * worn + .02 * noise(5, 46), surface="plaster")
def marble():
    """a real worn checker floor (floor_tiles_06, Poly Haven, CC0), its gray stones colored cream and dark green. Veins drawn by a formula looked false at once"""
    d = f"{CACHE}/floor_tiles_06/"; c, nn, arm = [np.array(Image.open(d + f + ".jpg").convert("RGB")).astype("f4") / 255 for f in ("diff", "nor_gl", "arm")]; l = c.mean(2); s = N // 4; best = None
    y, x = np.mgrid[:N, :N]
    for oy in range(0, s, 8):
        for ox in range(0, s, 8): w = ((((x[::8, ::8] - ox) // s) + ((y[::8, ::8] - oy) // s)) % 2) * 2 - 1; q = (w * l[::8, ::8]).mean(); best = max(best or (-9,), (abs(q), ox, oy, q > 0))
    _, ox, oy, up = best; light = ((((x - ox) // s) + ((y - oy) // s)) % 2 == 1) == up; light = blur(light.astype("f4"), 1.5, mode="wrap"); print("stones start at", ox, oy, "contrast", round(best[0], 3))
    m = [float((l * w).sum() / w.sum()) for w in (light, 1 - light)]; warm = c - l[..., None]
    k = mix(srgb("#31483a") * ((l / m[1]) ** 1.25)[..., None] + warm * .9, srgb("#d8ccb2") * ((l / m[0]) ** .8)[..., None] + warm * .5, light); walk = np.clip(.5 + .3 * noise(160, 80) + .12 * noise(30, 81), 0, 1)
    write("marble", np.roll(k, (-oy, -ox), (0, 1)) * (1 - .05 * walk[..., None]), np.zeros((N, N)), np.roll(np.clip(.16 + (arm[..., 1] - arm[..., 1].mean()) * .9 + .14 * walk, .08, 1), (-oy, -ox), (0, 1)), surface="tile")
    nn[..., 1] = 1 - nn[..., 1]; nn = np.roll(nn, (-oy, -ox), (0, 1)); nn[..., :2] = .5 + (nn[..., :2] - .5) * .45; save(Image.fromarray((nn * 255).astype("u1")), f"{C}/materials/hotel/w_marble_normal.png"); save(Image.fromarray((np.roll(arm[..., 0], (-oy, -ox), (0, 1)) * 255).astype("u1")), f"{C}/materials/hotel/w_marble_ao.png")
def plaster():
    k = srgb("#ece5d6") * (1 + .012 * noise(160, 50)[..., None] + .006 * noise(8, 51)[..., None]); stain = np.clip(noise(200, 52) - 1.3, 0, 1); write("plaster", mix(k, srgb("#c9b48c"), stain * .4), .008 * noise(18, 53) + .0035 * noise(2, 54), .8 + .03 * noise(30, 55), surface="plaster")
def grime():
    """dust and shoe polish for the foot of walls: see through, lies 0.1 in front of a wall or on a floor. Full at the bottom, gone at the top"""
    s = (512, 2048); y, x = np.mgrid[:512, :2048]; q = y / 512; a = np.clip(q ** 2.2 * (.75 + .28 * noise(40, 90, s, 2)) + .1 * noise(9, 91, s) * q ** 2, 0, 1) * .62; write("grime", srgb("#2e2519") * np.ones((*s, 1)), np.zeros(s), np.full(s, .9), alpha=a, shader="csgo_static_overlay.vfx", units=128)
def rug():
    """carpet 192 x 128 units, one picture = the whole carpet: dark red field with the damask, green border between gold lines, short pile, paler where people walk"""
    H, W = 1024, 2048; u = W / 192; y, x = np.mgrid[:H, :W]; d = np.minimum(np.minimum(x, W - 1 - x), np.minimum(y, H - 1 - y)) / u; s = (H, W)
    p = np.array(Image.open(f"{CACHE}/floral_jacquard/diff.jpg").convert("L").resize((410, 640), 3)).astype("f4"); b = blur(p, 1.2, mode="wrap"); lo, hi = np.percentile(b, (15, 85)); m = smooth(b, lo + (hi - lo) * .35, lo + (hi - lo) * .65); m = np.tile(m, (3, 6)); m = m[(m.shape[0] - H) // 2:][:H, (m.shape[1] - W) // 2:][:, :W]
    red, rose, green, leaf, gold = [srgb(c) for c in ("#5a1f24", "#7d3a35", "#26382d", "#4a5f47", "#b08d4c")]; k = mix(red * np.ones((H, W, 1)), rose, m * .85); inside = d > 15; k = np.where((d < 15)[..., None], mix(green * np.ones((H, W, 1)), leaf, m * .8), k)
    for a, w in ((2.6, .7), (4.4, .3), (13, .3), (15, .8), (17.2, .25)): k = mix(k, gold * np.ones((H, W, 1)), np.exp(-((d - a) / w) ** 4) * .9)
    k = np.where((d < 1.2)[..., None], green * .8, k); pile = noise(.8, 100, s) * .5 + noise(1.6, 101, s, 3) * .5; cx, cy = (x / W - .5) * 2, (y / H - .5) * 2; feet = np.exp(-((cy * 1.1 - .25 * cx) ** 2) * 2.2) * (.7 + .25 * noise(70, 102, s)); k = k * (1 + .07 * pile[..., None]) * (1 + .07 * noise(50, 103, s)[..., None]); k = mix(k, k.mean(2, keepdims=True) * np.array((1.25, 1.1, .95)) + .03, np.clip(feet * .26, 0, .35))
    write("rug", k, .05 * pile + .05 * m, np.clip(.93 + .02 * pile, 0, 1), units=192, surface="carpet")
ALL = dict(rug=rug, trim=trim, brass=brass, wallpaper=wallpaper, marble=marble, plaster=plaster, grime=grime)
if __name__ == "__main__":
    for n in sys.argv[1:] or ALL: ALL[n]()
    T = []
    for n, (c, ao, nn) in SEEN.items(): l = np.clip(nn @ (np.array([-.5, -.55, .67])), 0, 1); T.append(Image.fromarray((np.clip((c * (.35 + .95 * l[..., None]) * ao[..., None]), 0, 1) * 255).astype("u1")).resize((900, 900 * c.shape[0] // c.shape[1])))
    S = Image.new("RGB", (900 * min(3, len(T)), 900 * ((len(T) + 2) // 3))); [S.paste(t, (900 * (i % 3), 900 * (i // 3))) for i, t in enumerate(T)]; os.makedirs(os.environ["TEMP"] + "/hotel_library", exist_ok=True); S.save(os.environ["TEMP"] + "/hotel_library/surfaces.jpg", quality=90)
    r = subprocess.run([RC, "-nop4", "-i", f"{C}/materials/hotel/w_*.vmat"], capture_output=True, text=True, errors="replace"); print("\n".join(l for l in r.stdout.splitlines() if "compiled," in l or "rror" in l)[-1500:])
