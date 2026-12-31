"""Shape of the open book on the guard desk. Used inside Blender (set_desk.py) and by the map builder (heaven.desk), which lays the written pages onto it."""
import math
LEAN = 30; HALF, LONG = 24.5, 30.0        # leans so many degrees, half as wide, so long
MIDDLE = 42                               # height of the middle of the book over the floor, MAP.desks needs it
def page(u): u = abs(u); return .5 + 2.9 * (1 - math.exp(-u / 2.4)) - 1.7 * (u / HALF) ** 2        # height of the paper over the cover, u = away from the fold
def across(n=13): return [HALF * (i / (n - 1)) ** 1.5 for i in range(n)]                       # more points near the fold, there it is round
