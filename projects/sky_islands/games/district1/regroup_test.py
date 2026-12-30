"""Check the eight assembly areas on a local District 1 test server.

Run after the jails have landed, alone on the server. Moves the tester.
"""
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "tools"))
from cs2_console import Game

COURTS = {"sun": (-4090, -770), "west": (-1760, -490), "wing": (-4800, 1790), "chains": (-35,-963), "chapel": (990,182), "hill": (-7220,3470), "bank": (-2150,2980), "east": (1190,960)}


def check(game, x, y, z0):
    game.send(f"setpos_exact {x} {y} {z0+12}")
    game.hear(.58)
    game.send("getpos_exact")
    result = re.findall(r"setpos_exact (\S+) (\S+) ([^;\s]+)", game.hear(.18))
    if not result:
        raise RuntimeError("No position returned by CS2")
    a, b, z = map(float, result[-1])
    return abs(z-z0) < 5 and abs(a-x) + abs(b-y) < 6


if __name__ == "__main__":
    game = Game()
    game.send("sv_cheats 1")
    game.send("noclip 0")
    game.hear(.5)
    failed = []
    for name in sys.argv[1:] or COURTS:
        cx,cy = COURTS[name]
        points = [(cx + i * 56 - 140, cy + j * 56 - 112) for i in range(6) for j in range(5)]
        if name in ("hill","bank","east"):
            # Check four corners and side clearances in addition to the formation.
            points += [(cx+dx,cy+dy) for dx in (-275,0,275) for dy in (-183,0,183)]
        misses = [(x, y) for x, y in points if not check(game, x, y, {"chapel":64,"hill":96,"bank":-96,"east":64}.get(name,0))]
        print(name, len(points)-len(misses), "of", len(points), "clear", misses, flush=True)
        failed.extend(misses)
    sys.exit(bool(failed))
