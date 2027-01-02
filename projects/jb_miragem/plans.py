"""Plans of the levels as SVG, straight from layout.py.   python plans.py -> page/plan_ground.svg, plan_under.svg, plan_mine.svg"""
import math, os
from layout import *
HERE = os.path.dirname(os.path.abspath(__file__)); INK, PALE = "#17302f", "#f5ead2"
FILL = dict(jail="#f3b27a", guard="#8fb0d6", way=PALE, game="#86c9b8", rebel="#e79a8a", last="#d8c26a", free="#ffffff")
AT = dict(baths=(-1900, -480), wing=(-1900, 910), lobby=(-60, 560), dining=E(640, 450), laundry=E(1010, 590), hall=(-60, -340), casino=(0, -560), terrace=(-30, -800), shore=(110, -1410), kitchen=E(1100, 335), gallery=E(930, -30), salon=(2330, -700), lawn=(-2150, -2180), vault=(1840, 300), cave=(2250, -1100), deep=(-4450, 250))        # where the name stands, else the middle
SPLIT = ("Winter garden", "Police post", "Grand Salon", "Broken bridge", "Water towers", "Arrival court", "Snake house", "Palm Court", "Hotel bar")
SIZE = dict(post=88, gallery=105, kitchen=75, stage=115, shore=115, baths=120, hall=130, wing=130, lobby=130, dining=80, laundry=62, luggage=70, bar=100, terrace=130)
def ring(q, k=8):        # a smooth closed line through the points
    o = []; n = len(q)
    for i in range(n):
        p = [q[(i + j) % n] for j in (-1, 0, 1, 2)]
        for t in (j / k for j in range(k)): o.append(tuple(.5 * (2 * p[1][c] + (p[2][c] - p[0][c]) * t + (2 * p[0][c] - 5 * p[1][c] + 4 * p[2][c] - p[3][c]) * t * t + (3 * p[1][c] - p[0][c] - 3 * p[2][c] + p[3][c]) * t ** 3) for c in (0, 1)))
    return o
def svg(name, levels, box, ground, ghost=(), ways=(), before=(), after=()):
    x0, y0, x1, y1 = box; X = lambda p: f"{p[0] - x0:.0f},{y1 - p[1]:.0f}"; line = lambda q: "M" + " L".join(X(p) for p in q); o = []; a = o.append; ink = INK if "hotel" in levels else PALE
    poly = lambda q, **k: a(f'<polygon points="{" ".join(X(p) for p in q)}" ' + " ".join(f'{n.replace("_", "-")}="{v}"' for n, v in k.items()) + "/>"); path = lambda q, w, c, more="": a(f'<path d="{line(q)}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linejoin="round" {more}/>')
    def text(p, s, fs, c=INK, more='text-anchor="middle"'):
        ls = s.split("|"); [a(f'<text x="{p[0] - x0:.0f}" y="{y1 - p[1] + fs * .35 + (i - (len(ls) - 1) / 2) * fs:.0f}" font-size="{fs}" fill="{c}" {more}>{t}</text>') for i, t in enumerate(ls)]
    K = dict(poly=poly, path=path, text=text, x1=x1, x0=x0, y0=y0, y1=y1)
    a(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {x1 - x0} {y1 - y0}" font-family="Georgia,serif"><rect width="100%" height="100%" fill="{ground}"/>')
    for f in before: f(**K)
    for k in ghost: poly(PLACES[k][1], fill="none", stroke="#c9b6a4", stroke_width=10, stroke_dasharray="40 30")
    here = [(k, v) for k, v in PLACES.items() if v[0] in levels]
    for k, v in here: poly(v[1], fill=FILL[v[4]], stroke=INK, stroke_width=22 if v[0] != "outside" else 10, stroke_linejoin="round")
    for q in ways: path(q, 110, PALE)
    for f in after: f(**K)
    for k, v in here:
        if not v[5]: continue
        q = v[1]; n = v[5].replace(" ", "|") if v[5] in SPLIT else v[5]; text(AT.get(k, ((min(p[0] for p in q) + max(p[0] for p in q)) / 2, (min(p[1] for p in q) + max(p[1] for p in q)) / 2)), n, SIZE.get(k, 165), more='text-anchor="middle" font-weight="700"')
    a(f'<path d="M{x1 - x0 - 1180} {y1 - y0 - 130} h1000" stroke="{ink}" stroke-width="18"/>'); text((x1 - 680, y0 + 230), "4 s of running", 125, ink); a("</svg>"); open(f"{HERE}/page/{name}.svg", "w", encoding="utf8").write("\n".join(o))
def lake(poly, text, x0, x1, y0, **_):
    poly([(x0, -3200), (-500, -3200), (-500, -2000), (780, -2000), (780, -1250), (1330, -1250), (1330, -1700), (3746, -1700), (3746, 300), (x1, 300), (x1, y0), (x0, y0)], fill="#9fd0cf"); text((3700, -5400), "Lake", 210, "#2c6b6a", 'text-anchor="middle" font-style="italic"')
def dots(poly, text, area):
    for a, l in TILES.items():
        if a in area: [poly(C(x + (70 if f == 0 else -70 if f == 180 else 0), y, 62), fill="#ffd75e", stroke=INK, stroke_width=14) for x, y, z, f, h in l]
    for g in GUNS:
        if {"tackle box": "under", "drawer": "under", "prize": "under"}[g["n"]] in area: x, y, z = g["at"]; poly([(x, y + 95), (x + 85, y - 60), (x - 85, y - 60)], fill="#d6432f", stroke=INK, stroke_width=14)
def road(path, text, **_):
    q = ring(RACE); q.append(q[0]); path(q, 360, "#5d5b5a"); path(q, 14, "#f4f1ea", 'stroke-dasharray="90 70"'); text((-150, 7365), "Grand Prix road", 170, "#ffffff", 'text-anchor="middle" font-weight="700" stroke="#5d5b5a" stroke-width="50" paint-order="stroke"')
def inside(poly, text, path, **_):
    poly(R(*BASIN), fill="#5db3a6", stroke=INK, stroke_width=8); [poly(R(x, y, x + w, y + 218), fill="#fff6e6", stroke=INK, stroke_width=8) for row, y in ((SOUTH, 576), (NORTH_, 1026)) for x, w in row]; text((-1820, -110), "Pool", 110); poly(C(0, 0, 160), fill="#c8963e", stroke=INK, stroke_width=10); text((0, 0), "Eye", 95)
    path([(-700, -1146), (-200, -4300)], 16, INK, 'stroke-dasharray="50 34"'); text((-620, -3600), "Cable car", 140, INK, 'text-anchor="end"')
def wheel(poly, text, **_): poly(C(0, 0, 260), fill="#c8963e", stroke=INK, stroke_width=10); text((0, 0), "Wheel", 120); poly(R(-1330, -452, -1170, -292), fill="#c8963e", stroke=INK, stroke_width=10); text((-1440, -372), "Mine lift", 110, INK, 'text-anchor="end"'); dots(poly, text, ("CASINO", "under"))
def lift(poly, text, **_): poly(R(-1330, -452, -1170, -292), fill="#c8963e", stroke=INK, stroke_width=10); text((-1130, -372), "Lift", 130, INK, 'text-anchor="start"'); dots(poly, text, ("MINE",))
if __name__ == "__main__":
    os.makedirs(f"{HERE}/page", exist_ok=True)
    svg("plan_ground", ("hotel", "outside", "north"), (-5700, -6500, 5700, 7800), "#dfe8cf", before=(lake, road), after=(inside, lambda poly, text, **_: dots(poly, text, ("HOTEL", "LAKE", "NORTH"))))
    svg("plan_under", ("under",), (-3100, -3200, 3100, 1600), "#5d4a3f", ("baths", "hall"), ([(-360, 1000), (-360, 1300)], [(-640, -700), (-1000, -700)], [(-1450, -620), (-1450, -400)], [(900, 125), (1190, 125)], [(520, -840), (1740, -840)], [(0, -980), (0, -1560)], [(-950, 190), (-1060, 190)], [(-2850, -1910), (-2510, -1910)], [(-2850, -1910), (-2850, -300)], [(-900, 810), (-1690, 810), (-1690, 300)]), after=(wheel,))
    svg("plan_mine", ("mine",), (-5900, -7800, 2900, 3500), "#3b3340", (), ([(-1650, 0), (-1800, 0)], [(-350, 0), (60, 0)], [(-1000, 650), (-1000, 950)], [(-1000, -650), (-1000, -1560)], [(-3000, 0), (-3200, 0)]), after=(lift,))
