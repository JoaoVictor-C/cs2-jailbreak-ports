"""Check individual jumps beneath Rope. Solo test server, after the jails have landed."""
import ast
import math
import re
import time
from pathlib import Path
from stairs_test import Game


def stones():
    # Read the generated plan without importing the map builder and writing a map.
    source = Path(__file__).with_name("build_district1.py").read_text(encoding="utf8")
    assignment = next(node for node in ast.parse(source).body if isinstance(node, ast.Assign)
                      and any(isinstance(t, ast.Name) and t.id == "SECRET" for t in node.targets))
    return [(483,-1190,0), *ast.literal_eval(assignment.value), (1510,-1240,0)]


def jump(game, a, b, lead):
    dx,dy = b[0]-a[0], b[1]-a[1]
    angle = math.atan2(dy,dx)
    x,y = a[0]-lead*math.cos(angle), a[1]-lead*math.sin(angle)
    game.send("noclip 1")
    game.send(f"setpos_exact {x} {y} {a[2]+6}; setang_exact 0 {math.degrees(angle)} 0")
    game.hear(.16)
    game.send("noclip 0")
    game.hear(.4)
    game.send("getpos_exact")
    start = re.findall(r"setpos_exact (\S+) (\S+) ([^;\s]+)",game.hear(.15))
    if not start or abs(float(start[-1][2])-a[2])>4:
        return False, "not standing on the starting stone"
    try:
        game.send("+forward")
        time.sleep(.13)
        game.send("+jump")
        time.sleep(.15)
    finally:
        game.send("-jump")
        game.send("-forward")
    game.hear(.94)
    game.send("getpos_exact")
    result = re.findall(r"setpos_exact (\S+) (\S+) ([^;\s]+)",game.hear(.22))
    x,y,z = map(float,result[-1])
    return math.hypot(x-b[0],y-b[1]) < 62 and abs(z-b[2]) < 4, (round(x),round(y),round(z))


if __name__ == "__main__":
    game = Game()
    game.send("sv_cheats 1")
    points = stones()
    failed = []
    for i,(a,b) in enumerate(zip(points,points[1:])):
        for lead in (25, 5, 37):
            ok,at = jump(game,a,b,lead)
            if ok:
                break
        print(i+1, "OK" if ok else "FAIL", at, "lead",lead,flush=True)
        if not ok:
            failed.append(i+1)
    raise SystemExit(bool(failed))
