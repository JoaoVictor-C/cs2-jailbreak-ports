"""Picture of the block map from above, out of blocks.json: python projects/sky_islands/archive/map/picture.py  ->  map.png (higher = brighter)"""
import json, os
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); G = json.load(open(os.path.join(H, "blocks.json"))); K = 5
DOCKS = dict(colors=(-2400, 2700, 400), arenas=(0, 2700, 0), race=(2400, 2700, -300), wipeout=(-2400, -2700, -300), slither=(0, -2700, 0), hall=(2400, -2700, 400))
im = Image.new("RGB", (12400 // K, 8200 // K), (120, 170, 225)); d = ImageDraw.Draw(im); X = lambda x: (x + 7100) / K; Y = lambda y: (4100 - y) / K; F = ImageFont.truetype("arial.ttf", 26)
L = [(lo, hi, DOCKS.get(n, (0, 0, 0)), n) for n, l in G["blocks"].items() for lo, hi in l]
for lo, hi, o, n in sorted(L, key=lambda q: q[1][2]):
    h = hi[2]; c = (95, 125, 95) if hi[0] - lo[0] > 1300 and hi[2] <= 0 else tuple(int(min(255, 120 + max(0, h) * .35) * f) for f in (1, .93, .8))
    if h < -400: c = (80, 100, 130)
    d.rectangle((X(lo[0] + o[0]), Y(hi[1] + o[1]), X(hi[0] + o[0]), Y(lo[1] + o[1])), fill=c, outline=tuple(v * 2 // 3 for v in c))
for x, y, z in G["rings"]: d.ellipse((X(x) - 28, Y(y) - 28, X(x) + 28, Y(y) + 28), outline=(255, 220, 40), width=5)
for x, y, z in G["spawns"]["t"]: d.ellipse((X(x) - 3, Y(y) - 3, X(x) + 3, Y(y) + 3), fill=(255, 150, 0))
for x, y, z in G["spawns"]["ct"]: d.ellipse((X(x) - 3, Y(y) - 3, X(x) + 3, Y(y) + 3), fill=(0, 90, 255))
for t, x, y in [*[(n.upper(), o[0] - 760, o[1] + 940) for n, o in DOCKS.items()], ("MAIN ISLAND", -400, 200), ("CELLS", -800, -660), ("ARMORY", 1280, 950), ("SKY TABLE", 560, 780), ("HIDE AND RUN", -5700, 100), ("SKY CLIMB", 3650, 850)]: d.text((X(x), Y(y)), t, fill=(20, 20, 30), font=F)
im.save(os.path.join(H, "map.png"))
