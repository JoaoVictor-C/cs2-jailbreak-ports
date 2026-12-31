"""Follow a single prisoner from spawn through landing on a local test server."""
from pathlib import Path
import json
import math
import re
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "tools"))
from cs2_console import Game

SCRIPT = Path("C:/Program Files (x86)/Steam/steamapps/common/Counter-Strike Global Offensive/content/csgo_addons/jail_sky_games/maps/scripts/district1.js")


def follow():
    data = json.loads(re.search(r"^const MAP = (.*);$", SCRIPT.read_text(encoding="utf8"), re.M)[1])
    seats = [(j["name"], seat) for j in data["plaza"]["flights"] for seat in j["seats"]]
    game = Game()
    for cmd in ("sv_cheats 1", "noclip 0", "jointeam 2 1", "mp_restartgame 1"):
        game.send(cmd)
        game.hear(.2)
    start = time.monotonic()
    samples = []
    for t in (4, 12, 19, 24, 30, 35, 40, 43):
        log = game.hear(max(.1, start + t - time.monotonic()))
        game.send("getpos_exact")
        log += game.hear(.5)
        for line in log.splitlines():
            if "problem:" in line or "Exception" in line:
                print(line)
        match = re.findall(r"setpos_exact (\S+) (\S+) ([^;\s]+)", log)
        if not match:
            raise RuntimeError("No position returned by CS2")
        p = list(map(float, match[-1]))
        print(t, [round(a) for a in p], flush=True)
        samples.append(p)
    name, seat = min(seats, key=lambda j: math.dist(j[1], samples[-1]))
    print("Nearest seat", name, seat)
    assert samples[0][2] > 1800 and math.dist(samples[0], samples[3]) > 500
    assert math.dist(samples[-1], seat) < 14


if __name__ == "__main__":
    follow()
