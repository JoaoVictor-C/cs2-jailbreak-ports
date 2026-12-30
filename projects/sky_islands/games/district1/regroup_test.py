"""Check the three assembly areas on a local District 1 test server.

Run after the jails have landed, alone on the server. Moves the tester.
"""
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "tools"))
from cs2_console import Game

COURTS = {"sun": (-4090, -770), "west": (-1760, -490), "wing": (-4800, 1790), "chains": (-35,-963), "chapel": (990,182)}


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
    for name, (cx, cy) in COURTS.items():
        points = [(cx + i * 56 - 140, cy + j * 56 - 112) for i in range(6) for j in range(5)]
        misses = [(x, y) for x, y in points if not check(game, x, y, 64 if name=="chapel" else 0)]
        print(name, 30-len(misses), "of 30 clear", misses, flush=True)
        failed.extend(misses)
    sys.exit(bool(failed))
