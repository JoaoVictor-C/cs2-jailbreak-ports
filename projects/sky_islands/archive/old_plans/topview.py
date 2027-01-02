# Draws topview.png from the numbers of PLAN.md: python projects/sky_islands/archive/old_plans/topview.py
# x = east, y = north, in game units. Needs Pillow. Also checks that no two places overlap.
import math, random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

S, X0, Y1 = 0.125, -7400, 4500           # pixels per unit, left edge, top edge
W, H = int(13000 * S), int(8900 * S)
MAIN = (0, 0, 3200, 1800)
DOCKS = [("NORTH WEST", "high +400", -2400, 2700), ("NORTH", "near, flat", 0, 2700), ("NORTH EAST", "low -300", 2400, 2700),
         ("SOUTH WEST", "low -300", -2400, -2700), ("SOUTH", "near, flat", 0, -2700), ("SOUTH EAST", "high +400", 2400, -2700)]
GAMES = ["Color temple", "Stone heads", "Sky whale", "Cloud floor", "Vine race", "Wind sumo"]
SURF, GUEST = (-5400, 0, 3000, 4400), (4300, 0, 1400, 1400)

boxes = [MAIN, SURF, GUEST] + [(x, y, 1600, 1600) for _, _, x, y in DOCKS]
for i, a in enumerate(boxes):
    for b in boxes[:i]:
        gap = max(abs(a[0] - b[0]) - (a[2] + b[2]) / 2, abs(a[1] - b[1]) - (a[3] + b[3]) / 2)
        assert gap >= 300, (a, b, gap)

def font(size, bold=True): return ImageFont.truetype("arialbd.ttf" if bold else "arial.ttf", size)
def px(x, y): return ((x - X0) * S, (Y1 - y) * S)

image = Image.new("RGB", (W, H), (28, 92, 190))
draw = ImageDraw.Draw(image)
rng = random.Random(4)
for _ in range(26):                       # clouds
    cx, cy = rng.randrange(W), rng.randrange(H)
    for _ in range(6):
        x, y, r = cx + rng.randrange(-60, 60), cy + rng.randrange(-14, 14), rng.randrange(14, 34)
        draw.ellipse((x - r, y - r * .6, x + r, y + r * .6), fill=(58, 118, 208))

def island(box, color, seed):
    x, y, w, h = box; r = random.Random(seed); waves = [(k, r.uniform(.01, .035), r.uniform(0, 6.28)) for k in (2, 3, 5, 7)]
    def shape(grow, dy=0):
        points = []
        for i in range(120):
            t = i / 120 * math.tau; c, s = math.cos(t), math.sin(t)
            k = grow * (.93 + sum(a * math.sin(n * t + p) for n, a, p in waves)) * (abs(c) ** 3 + abs(s) ** 3) ** (-1 / 3) * .97
            a, b = px(x + c * w / 2 * k, y + s * h / 2 * k); points.append((a, b + dy))
        return points
    draw.polygon(shape(1, 12), fill=(110, 66, 50)); draw.polygon(shape(1), fill=(196, 138, 96)); draw.polygon(shape(.93), fill=color)

def text(x, y, lines, size=20, color="white"):
    a, b = px(x, y); b -= len(lines) * size * .62
    for i, line in enumerate(lines):
        draw.text((a, b), line, font=font(size if not i else int(size * .8), not i), fill=color, anchor="ma", stroke_width=2, stroke_fill=(20, 40, 60)); b += size * 1.25

def road(points, color=(150, 230, 90), width=11):
    for a, b in zip(points, points[1:]):
        n = max(2, int(math.dist(a, b) / 110))
        for i in range(n + 1):
            x, y = px(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n)
            draw.ellipse((x - width / 2, y - width / 2, x + width / 2, y + width / 2), fill=color)

for _, _, x, y in DOCKS:                  # warden's roads
    side = 1 if y > 0 else -1
    road([(x * .5, 750 * side), (x * .8, 1350 * side), (x, 2000 * side)])
road([(-1500, 0), (-4000, 0)]); road([(1500, 0), (3700, 0)], (235, 200, 90))
for y in (2700, -2700):                   # stepping stones
    for x in (-1200, 1200):
        for i in range(-2, 3):
            a, b = px(x + i * 150, y + (i % 2) * 120 - 60); draw.ellipse((a - 7, b - 5, a + 7, b + 5), fill=(196, 138, 96))

island(MAIN, (74, 140, 70), 1); island(SURF, (60, 128, 120), 2); island(GUEST, (150, 130, 60), 3)
for i, (name, about, x, y) in enumerate(DOCKS):
    island((x, y, 1600, 1600), (66, 124, 66), 10 + i); text(x, y, [GAMES[i], f"dock {name.lower()}", about], 21)

def room(x0, y0, x1, y1, color):
    a, b = px(x0, y1), px(x1, y0); draw.rounded_rectangle((*a, *b), 6, fill=color, outline=(30, 50, 40), width=2)
room(-1250, -650, -750, 600, (150, 110, 84)); text(-1000, 0, ["CELLS", "12"], 18)
room(-600, -520, 500, 520, (112, 178, 88)); text(-50, 0, ["YARD", "soccer"], 22)
a, b = px(900, 330); draw.ellipse((a - 34, b - 34, a + 34, b + 34), fill=(235, 235, 225), outline=(180, 40, 40), width=6)
text(900, -40, ["LIGHTHOUSE", "sky table"], 15); room(640, -640, 1220, -260, (120, 120, 130)); text(930, -440, ["ARMORY"], 16)
text(-5400, 0, ["SKY SURF", "never moves"], 28); text(4300, 0, ["MYSTERY", "1 of 3 rounds"], 20)

draw.text((24, 18), "SKY ISLANDS: TOP VIEW, ROUND EXAMPLE", font=font(30), fill="white")
draw.text((24, 56), "North is up. The six islands on the docks swap places every round.", font=font(19, False), fill="white")
x, y = W - 330, H - 150
for color, line in (((150, 230, 90), "road of the warden"), ((235, 200, 90), "road, only with a guest island"), ((196, 138, 96), "stepping stones, risky")):
    draw.ellipse((x, y + 4, x + 14, y + 18), fill=color); draw.text((x + 26, y), line, font=font(18, False), fill="white"); y += 30
draw.line((x, y + 14, x + 1000 * S, y + 14), fill="white", width=4); draw.text((x + 1000 * S + 14, y + 3), "1000 units = 4 s", font=font(18, False), fill="white")
image.save(Path(__file__).with_name("topview.png")); print("ok", W, H)
