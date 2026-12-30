"""Walk both ways across the stair landings in a solo local District 1 session.
Pass --gates for the 20 gates and junctions or --courts for the court and north crossing routes. Run after the jails have landed, with CS2 in the foreground. No jumping.
"""
import math
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "tools"))
from cs2_console import Game
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import plaza_ground as plaza

# Endpoints are on level ground, beyond the first and last tread.
ROUTES = {
    "armory": ((-2258, 55, 192), (-2258, 313, 368)),
    "gallery": ((-4495, 2050, 0), (-4495, 2475, 192)),
    "lookout": ((-228, 2690, -96), (-818, 2690, 192)),
    "pulpit": ((-8216, 2545, 96), (-8516, 2545, 192)),
    "hill": ((-6790, 2662, 96), (-6560, 2524, 192)),
    "west": ((-1185, 150, 0), (-1185, -330, 192)),
    "chapel": ((2594, 410, 64), (2234, 410, 192)),
    "terrace": ((-3990, -163, 0), (-3650, -163, 192)),
    "dodge": ((-450, -1700, -160), (-450, -1370, 0)),
}
for name, start in dict(whale=1520, hand=1470, kraken=1420, dragon=1475).items():
    angle, radius, height = plaza.DOCK[name]
    ROUTES[name] = ((*plaza.spot(angle,start-68), 96 if name=="hand" else 0),
                    (*plaza.spot(angle,radius-180), height))


CROSSINGS = {
    "hill": ((-6440,3490,0), (-7790,3490,96)),
    "bank": ((-3000,2780,0), (-1780,2980,-96)),
    "east": ((360,730,0), (1620,760,64)),
    "upper": ((790,410,192), (2220,410,192)),
}

# Walk the four straight spans between turns, including both landings.
def crossing_spans():
    from arena_ground import FEATHER, LOW_Z
    lengths = [math.dist(a,b) for a,b in zip(FEATHER,FEATHER[1:])]
    points = [(*p,LOW_Z * max(0,1-sum(lengths[:i])/(sum(lengths)-180)))
              for i,p in enumerate(FEATHER)]
    return {f"north{i+1}": pair for i,pair in enumerate(zip(points,points[1:]))}


# Cross the seam and finish on the landed gangway, short of its doors.
GATES = {
    "west": ((-2230,-485,0),(-2010,-485,0)),
    "north": ((*plaza.at(20,1770),0),(*plaza.at(20,1970),0)),
}
GATES.update({
    "gallery_west": ((-5300,2463,192),(-4960,2571,192)),
    "gallery_east": ((-4070,2487,192),(-4410,2573,192)),
    "armory_apron": ((-1910,-169,192),(-1570,-222,192)),
    "armory_gate": ((-1740,-195,192),(-1740,-50,192)),
    "terrace_bridge": ((-3240,-177,192),(-2820,-144,192)),
    "colors_bend": ((490,205,192),(595,366,192)),
})
for name, (_, _, z) in plaza.DOCK.items():
    GATES[name] = ((*plaza.out(name,-188),z),(*plaza.out(name,104),z))


def walk(game, a, b):
    length = math.dist(a[:2], b[:2])
    dx, dy = ((b[i]-a[i])/length for i in range(2))
    yaw = math.degrees(math.atan2(dy, dx))
    game.send("noclip 1")
    game.send(f"setpos_exact {a[0]} {a[1]} {a[2]+8}; setang_exact 0 {yaw} 0")
    game.hear(.2)
    game.send("noclip 0")
    game.hear(.55)
    best, last = -1, None
    try:
        game.send("+forward")
        end = time.monotonic() + 3 + length/110
        while time.monotonic() < end:
            game.send("getpos_exact")
            samples = re.findall(r"setpos_exact (\S+) (\S+) ([^;\s]+)",game.hear(.12))
            for sample in samples:
                x,y,z = map(float,sample)
                along = (x-a[0])*dx + (y-a[1])*dy
                off = abs((x-a[0])*dy - (y-a[1])*dx)
                if along >= best:
                    best, last = along, list(map(round,(x,y,z)))
                if along >= length-30 and off < 36 and abs(z-b[2]) < 8:
                    return True, last
                if off > 160 or z < min(a[2],b[2])-65:
                    return False, last
        return False, last
    finally:
        game.send("-forward")
        game.hear(.2)


if __name__ == "__main__":
    game = Game()
    game.send("sv_cheats 1")
    fails = []
    gates = "--gates" in sys.argv
    routes = {**CROSSINGS, **crossing_spans()} if "--courts" in sys.argv else GATES if gates else ROUTES
    for name in [arg for arg in sys.argv[1:] if arg not in ("--gates", "--courts")] or routes:
        a,b = routes[name]
        for way, source, dest in (("out" if routes is not ROUTES else "up",a,b), ("in" if routes is not ROUTES else "down",b,a)):
            ok, where = walk(game,source,dest)
            print(name, way, "OK" if ok else "FAIL", where, flush=True)
            if not ok:
                fails.append((name,way))
    sys.exit(bool(fails))
