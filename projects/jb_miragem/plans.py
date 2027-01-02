"""Plans of the three levels as SVG, straight from layout.py.   python plans.py -> page/plan_ground.svg, page/plan_under.svg"""
import math, os
from layout import *
HERE = os.path.dirname(os.path.abspath(__file__))
FILL = dict(jail="#f3b27a", guard="#8fb0d6", way="#f5ead2", game="#86c9b8", rebel="#e79a8a", last="#d8c26a"); INK = "#17302f"
LABEL = {"lawn": (-1800, -2010), "court": (100, 1400), "terrace": (-30, -800), "shore": (110, -1410), "wipe": (1650, -2680), "kitchen": E(960, 450), "gallery": E(930, -30), "salon": E(2200, -50), "stage": E(3280, -50), "cave": (290, -1390)}
SHORT = {"Winter garden": ("Winter", "garden"), "Lookout rock": ("Lookout", "rock"), "Police post": ("Police", "post"), "Grand Salon": ("Grand", "Salon")}
def svg(name, levels, box, ghost=()):
    x0, y0, x1, y1 = box; X = lambda p: f"{p[0] - x0:.0f},{y1 - p[1]:.0f}"; poly = lambda q: " ".join(X(p) for p in q); o = []
    a = o.append; a(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {x1 - x0} {y1 - y0}" font-family="Georgia,serif" fill="{INK}"><rect width="100%" height="100%" fill="{"#dfe8cf" if "outside" in levels else "#5d4a3f"}"/>')
    if "outside" in levels:
        sh = [(x0, -2900), (-900, -2850), (-560, -2300), (-250, -1620), (800, -1600), (2000, -1620), (3200, -1750), (x1, -1800), (x1, y0), (x0, y0)]; a(f'<polygon points="{poly(sh)}" fill="#9fd0cf"/>'); a(f'<text x="{1500 - x0}" y="{y1 + 3800}" font-size="150" font-style="italic" fill="#2c6b6a" text-anchor="middle">Lake</text>')
    for k in ghost: a(f'<polygon points="{poly(PLACES[k][1])}" fill="none" stroke="#c9b6a4" stroke-width="10" stroke-dasharray="40 30"/>')
    for k, (lv, q, z, h, kind, n, use) in PLACES.items():
        if lv not in levels or k == "rooms": continue
        a(f'<polygon points="{poly(q)}" fill="{FILL[kind]}" stroke="{INK}" stroke-width="{22 if lv != "outside" else 8}" stroke-linejoin="round"/>')
    if "hotel" in levels:
        a(f'<polygon points="{poly(R(*BASIN))}" fill="#5db3a6" stroke="{INK}" stroke-width="8"/>'); [a(f'<polygon points="{poly(R(x, 340, x + w, 560))}" fill="#fff6e6" stroke="{INK}" stroke-width="8"/>') for x, w in CABINS]; a(f'<text x="{-1820 - x0}" y="{y1 + 90}" font-size="100" text-anchor="middle">Pool</text>')
        a(f'<path d="M{X((-940, -820))} L{X((280, -4130))}" stroke="{INK}" stroke-width="14" stroke-dasharray="50 34" fill="none"/>'); m = (-420, -2930); a(f'<text x="{m[0] - x0 - 40}" y="{y1 - m[1]}" font-size="110" text-anchor="end">Cable car</text>')
    else:        # the ways under the ground
        for q in ([(-420, 480), (-300, 300)], [(-720, -420), (-800, -620)], [(-1300, -560), (-1400, -460)], [(760, 100), (860, 100)], [(200, -720), (240, -900)]): a(f'<path d="M{" L".join(X(p) for p in q)}" stroke="#f5ead2" stroke-width="110" fill="none"/>')
    a(f'<polygon points="{poly(C(0, 0, 160 if "hotel" in levels else 260))}" fill="#c8963e" stroke="{INK}" stroke-width="10"/>'); a(f'<text x="{-x0}" y="{y1 + 34}" font-size="{92 if "hotel" in levels else 100}" text-anchor="middle">{"Eye" if "hotel" in levels else "Wheel"}</text>')
    for k, (lv, q, z, h, kind, n, use) in PLACES.items():
        if lv not in levels or k == "rooms" or not n: continue
        cx, cy = LABEL.get(k, (sum(p[0] for p in q) / len(q), sum(p[1] for p in q) / len(q)))
        if k == "baths": cy = -485
        if k == "hall": cy = -330
        if k == "casino": cy = -450
        ls = SHORT.get(n, (n,)); fs = {"post": 92, "stage": 110, "rock": 130, "gallery": 110, "kitchen": 110, "shore": 120}.get(k, 140); [a(f'<text x="{cx - x0:.0f}" y="{y1 - cy + fs * .35 + (i - (len(ls) - 1) / 2) * fs:.0f}" font-size="{fs}" font-weight="700" text-anchor="middle">{t}</text>') for i, t in enumerate(ls)]
    a(f'<path d="M{x1 - x0 - 1180} {y1 - y0 - 130} h1000" stroke="{INK if "outside" in levels else "#f5ead2"}" stroke-width="16"/><text x="{x1 - x0 - 680}" y="{y1 - y0 - 170}" font-size="110" text-anchor="middle" fill="{INK if "outside" in levels else "#f5ead2"}">4 s of running</text></svg>')
    open(f"{HERE}/page/{name}.svg", "w", encoding="utf8").write("\n".join(o))
os.makedirs(f"{HERE}/page", exist_ok=True)
svg("plan_ground", ("hotel", "outside"), (-3200, -4850, 3600, 2250))
svg("plan_under", ("under",), (-3200, -2150, 2200, 950), ("baths", "hall"))
