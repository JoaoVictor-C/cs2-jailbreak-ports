"""Only the FIELD of a finished game, without its terrace, sky and island, for a map where people walk to it (João, 2026-12-29).
The games are not changed: their own build_GAME.py runs here with the shared parts of heaven.py switched off. field() builds and places it, script() wraps its script (d1_GAME.js):
it sees only who is near its field, real teams count, who stands on the field when a guard presses START plays, losers go back to the street."""
import json, os, re, subprocess, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from common import *
import common, art, heaven as h, world, vmap as vm
GAMES_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
DEEP = ("casino","gartic","maze","roulette")
def prefix(n):
    return "d2_" if n in DEEP else "d1_"

def field(n, q):
    """q: at, area (x0, y0, z0, x1, y1, z1 of the game), street [(x, y, z)] = where losers and watchers stand, desks [(x, y, z, look)], zone (x0, y0, x1, y1, z), board (x, y, z, face), clouds(x, y) -> bool, island, edit(source) -> source. Everything in the numbers of the game"""
    src = open(os.path.join(GAMES_DIR, n, f"build_{n}.py"), encoding="utf8").read(); src = q["edit"](src) if "edit" in q else src; got = {}
    street = [list(p) for p in q["street"]]; room = dict(box=list(q["zone"]), gate=[0, 0, -9000], slots=street, podium=street[:3], front=street[3:] or street) if "zone" in q else None
    def terrace(gg, *a, **k):
        for x, y, z, look in q["desks"]: h.desk(gg, x, y, z, look)
        for x, y, z in street[:3]: h.disc(gg, (x, y), 26, z - 4, z - 2.6, GOLD_, GOLD_, 24)
        return dict(room=room, desks=[(x, y, z + 42) for x, y, z, _ in q["desks"]], watch=street, spawn_t=[], spawn_ct=[])
    def board(gg, *a, **k):
        x, y, z, face = q["board"]; s = 1 if face == 90 else -1; gold = lambda lo, hi: gg.b.link(gg.cubes([(lo, hi)], GOLD_)); Y = lambda a, b: (y + min(a * s, b * s), y + max(a * s, b * s))
        # Keep the seven live rows proportional to their stone frame.
        a, b = Y(-22, 0)
        gg.block((x - 240, a, z + 106), (x + 240, b, z + 354), M("dark"))
        a, b = Y(-26, 4)
        for level in (102, 354):
            gold((x - 244, a, z + level), (x + 244, b, z + level + 4))
        feet = q.get("feet", 0)
        for e in (-1, 1):
            h.column(gg, x + e * 258, y - 11 * s, z - feet, 366 + feet, 18)
        for i in range(7):
            height = 319 if not i else 301 - 27 * i
            gg.text("", (x, y + 1.5 * s, z + height), face, .8 if not i else .4,
                    "255 218 153 255" if not i else "255 255 255 255", f"board_{i}", 64)
        return 7
    def finish(gg, data, *a, **k): got.update(g=gg, data=data)
    def hud(gg, name, xml, css):
        import ui; put(f"panorama/layout/custom_game/{prefix(n)}{name}.xml", ui.plain(ui.checked(xml.replace(f"custom_game/{name}.", f"custom_game/{prefix(n)}{name}.")))); put(f"panorama/styles/custom_game/{prefix(n)}{name}.css", ui.clean(css))
        gg.b.point(dict(classname="custom_hud_layout", targetname=name + "_hud", layout=f"panorama/layout/custom_game/{prefix(n)}{name}.vxml", observable=1), (0, 0, 300))
    own = common.ADDON, common.OUT, common.GAME
    if n in DEEP or n == "longjump": import classic; common.ADDON, common.OUT, common.GAME = own        # classic.py writes into its own addon, here everything belongs to this one
    import ui; B = common.Builder; real = [(h, "terrace"), (h, "board"), (h, "cloud"), (art, "island"), (art, "sky"), (common.Game, "finish"), (common.Game, "hud"), (B, "probe"), (B, "cubemap"), (ui, "layout")]; old = [getattr(o, k) for o, k in real]; cloud, layout = h.cloud, ui.layout; argv = sys.argv[:]
    try:
        h.terrace, h.board, art.sky, common.Game.finish, common.Game.hud = terrace, board, lambda *a, **k: None, finish, hud; h.cloud = lambda gg, x, y, *a, **k: cloud(gg, x, y, *a, **k) if q.get("clouds", lambda x, y: False)(x, y) else None
        if not q.get("island"): art.island = lambda *a, **k: None
        B.probe = B.cubemap = lambda *a, **k: None; ui.layout = lambda *a, **k: layout(*a, **{**k, "room": False}); sys.argv = [f"build_{n}.py", "--script"]
        sys.path.insert(0, os.path.join(GAMES_DIR, n)); names = {"__name__": "__main__", "__file__": os.path.join(GAMES_DIR, n, f"build_{n}.py")}; exec(compile(src, f"build_{n}.py", "exec"), names)
    finally:
        for (o, k), f in zip(real, old): setattr(o, k, f)
        sys.argv = argv
    assert (common.ADDON, common.OUT, common.GAME) == own; gg, data = got["g"], got["data"]; "make" in q and "--script" not in sys.argv and q["make"](names)
    if n == "colors": data["desks"] = [(x, y, z + 42) for x, y, z, _ in q["desks"]]; data["out"] = street; terrace(gg)
    script(n, q, data); gg.b.point(dict(classname="point_script", targetname="game_script", cs_script=f"maps/scripts/{n}.vjs"), (0, 0, 200))
    if "--script" not in sys.argv: gg.b.finish(file(n)); json.dump(dict(models=gg.models, say=gg.say, sounds=gg.sounds), open(file(n) + ".json", "w"))
file = lambda n: os.path.join(OUT, "maps", f"{prefix(n)}{n}.vmap")
def job(n): os.makedirs(os.path.join(OUT, "maps"), exist_ok=True); return subprocess.Popen([sys.executable, os.path.abspath(__file__), n] + [a for a in sys.argv if a == "--script"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf8", errors="replace")
def place(g, n, q, job):
    text = job.communicate()[0]
    if job.returncode: raise SystemExit(f"{n} FAILED\n{text}")
    if "--script" in sys.argv: return
    p = file(n); more = json.load(open(p + ".json")); world.place(g, n, dict(at=q["at"], box=(-9000, -9000, 9000, 9000), script=prefix(n), probes=False), p); g.models += [(m, tuple(a + b for a, b in zip(pos, q["at"])), yaw, size) for m, pos, yaw, size in more["models"]]; "make" in q and sound_events(more["say"], more["sounds"]); os.remove(p); os.remove(p + ".json")
GOLD_ = M("h_gold"); ORDER = "colors rope lasers dodge stadium slither longjump".split()
def script(n, q, data):
    read = lambda f: open(os.path.join(GAMES_DIR, n, f), encoding="utf8").read(); js = re.sub(r"/\*INCLUDE (\S+)\*/", lambda m: read(m[1]), read(n + ".js")).replace("/*MAPDATA*/{}", json.dumps(data, separators=(",", ":")))
    def swap(old, new, most=1):
        nonlocal js; assert 1 <= js.count(old) <= most, f"{n}: {js.count(old)} x {old[:70]}"; js = js.replace(old, new)
    line = next(l for l in js.split("\n") if l.startswith("const O = [0, 0, 0];")); O = q["at"]; street = [[p[i] + O[i] for i in range(3)] + [90] for p in q["street"]]
    swap(line, f"const O = {json.dumps(list(O))}, told_ = new Set();" + world.WRAP.replace("/*AREA*/", json.dumps(q["area"])).replace("/*ARRIVE*/", "[[0,0,0,0]]").replace("/*HUB*/", json.dumps(street)).replace("/*TURN*/", str((DEEP if n in DEEP else ORDER).index(n))))
    swap("const allowed = p => p.team === 3 || !players.some(q => q.team === 3 && !q.bot)", "const allowed = p => p.team === 3 || !Instance.GetAllPlayerControllers().some(c => c?.IsConnected() && !c.IsBot() && c.GetPlayerPawn()?.GetTeamNumber() === 3)")        # a guard anywhere on the map counts, not only one who is near this game
    swap("Entities.FindByName(name)", f'Entities.FindByName("{n}_" + name)'); swap("people.set(slot, p = { slot })", "people.set(slot, p = { slot, told: told_.has(slot) || !told_.add(slot) })")        # he walks in and out: the hint comes only once
    swap("if (pawn?.IsValid() && c.IsConnected()) players.push", "if (pawn?.IsValid() && c.IsConnected() && world_.here(pawn)) players.push"); swap('safely("waiting", runWaiting);', 'if (world_.sleeps()) return; safely("waiting", runWaiting);')
    swap("Instance.OnPlayerReset(({ player }) => { wake();", "Instance.OnPlayerReset(({ player }) => { wake(); { const p = people.get(player?.GetPlayerController()?.GetPlayerSlot() ?? -1); if (p) world_.leave(p); } return;")        # a new life begins at the spawn, not in the game
    swap("Instance.OnRoundStart(() => { wake();", "Instance.OnRoundStart(() => { wake(); if (world_.later()) return;"); swap('const WAY = "NOW PRESS R: leave the game, back to the start";', 'const WAY = "NOW PRESS R: leave the game, back to the street";')
    swap("function goOut(p) {", "function goOut(p) { return world_.home(p);"); swap("found.clear();", "if (world_.round) found.clear(); world_.round = false;"); swap("const DEBUG = true;", "const DEBUG = false;")
    if n == "colors": swap("return t.length ? t : DEBUG ? on : []; };", "return t.length ? t : on; };")        # only guards there: then they play
    elif n == "slither": swap("return t.length ? t : DEBUG ? list : []; };", "return t.length ? t : list; };"); swap("const candidates = () => { const list = players.filter(p => p.alive && near(p))", "const candidates = () => { const list = players.filter(p => p.alive && near(p) && Math.hypot(p.at[0], p.at[1]) < 812 && Math.abs(p.at[2]) < 60)")        # only who stands on the ring plays, nobody who walks by
    elif n == "stadium":
        swap("list = t.length > 1 ? t : all", "list = t.length ? t : all"); swap("Nobody is in the waiting room\"", "Nobody stands on the field\""); swap("In the room (", "On the field ("); swap("Nobody is in the waiting room. ", "Nobody is on the field. "); swap('"walk into the waiting room"', '"stand on the field to play"'); swap('"press E at the golden desk"', '"guards: press E at the desk"')
        swap('"by place in room"', '"by half of the field"'); swap("function lockLobby(on) {", "function lockLobby(on) { return;")
    else:
        swap("mixed(t.length > 1 ? t : all)", "mixed(t.length ? t : all)"); swap("Nobody is in the waiting room\"", "Nobody stands on the field\""); swap("In the room (", "On the field ("); swap("Nobody is in the waiting room. ", "Nobody is on the field. ")
        if n != 'casino': swap('"walk into the waiting room", "press E at the golden desk"]', '"stand on the field to play", "guards: press E at the desk", "", `${lobbyList().length} ready`]')
        swap("function lockLobby(on) {", "function lockLobby(on) { return;")        # nothing to lock: the field is open to the street
    if n == "lasers": swap('visible("fence", options.adv.fence === "on");', 'visible("fence", options.adv.fence === "on" && running());'); swap("> A + 120", "> A + 40")        # without a game everybody walks over the glass
    if n == "longjump": swap("function look() {", 'function look() { visible("fence", running());')
    js = js.replace("walk into the waiting room. The golden desk starts it.", "stand on the field. A guard starts it at the desk.")
    assert len(re.findall(r"FindBy\w+\(", js)) == 1; put(f"maps/scripts/{prefix(n)}{n}.js", js)
def colors(src):
    """the square: floor, pit, clock and the four big signs. The signs stand on columns, so that people walk below them"""
    def swap(old, new): nonlocal src; assert src.count(old) == 1, (src.count(old), old[:60]); src = src.replace(old, new)
    a, b = src.index("# ---------------------------------------------------------------- the island: a ring"), src.index("# ---------------------------------------------------------------- four towers with a sign each"); src = src[:a] + "B = H + 16\n" + src[b:]
    a, b = src.index("# ---------------------------------------------------------------- guard stand"), src.index("# parts that wait under the pit"); src = src[:a] + "DESKS = []\n" + src[b:]; up = 124
    # Keep all four columns inside the return lanes. At 700 the west post
    # sits beside the first stair and the south sign cuts the guard bridge.
    swap("D, px = 700, 26", "D, px = 538, 26")
    swap("min(q[1] for q in p), z0), (max(q[0] for q in p), max(q[1] for q in p), z1)", f"min(q[1] for q in p), z0 + {up}), (max(q[0] for q in p), max(q[1] for q in p), z1 + {up})"); swap("0, 420, 18)", f"0, {420 + up}, 18)"); swap('if n != "STAR":', "if True:"); swap("448 + 10 * s_", f"{448 + up} + 10 * s_"); swap("sy * (D - 4), 520)", f"sy * (D - 4), {520 + up})")
    swap("D, D + 24), DARK);", "D, D + 24), DARK); g.block(*slab(-190, 190, 0, 420, D + 24, D + 28), MARBLE); gold(slab(-195, -190, 0, 420, D - 3, D + 28), slab(190, 195, 0, 420, D - 3, D + 28)); h.torus(g, (sx * (D + 29), sy * (D + 29), 330), 92, 5, (sx, sy, 0), GOLD, 40, 8);")        # people see the back of them too
    swap("p = lambda z: (sx * (D - 2), sy * (D - 2), z)", f"p = lambda z: (sx * (D - 2), sy * (D - 2), z + {up})"); swap("right[1] * u, z, j])     # Simon", f"right[1] * u, z + {up}, j])     # Simon"); return src
def dodge(src):
    """the rings and columns that fly past must not touch the land in the north"""
    def swap(old, new): nonlocal src; assert src.count(old) == 1, (src.count(old), old[:60]); src = src.replace(old, new)
    swap("(0, 0, 0), 430, 9, (1, 0, 0), SHINE", "(0, 0, 0), 310, 9, (1, 0, 0), SHINE"); swap("(0, 430 * math.cos(math.radians(a)), 430 * math.sin(math.radians(a)) - 26)", "(0, 310 * math.cos(math.radians(a)), 310 * math.sin(math.radians(a)) - 26)"); swap("y=s * 500, z=-300", "y=-950 + s * 150, z=-300"); return src
def lasers(src):
    # Only the far pair has space for a crystal. Keep the guard bridge,
    # stair landing, and side entrance free on the near side.
    assert src.count("for sy in (-1, 1):") == 1
    return src.replace("for sy in (-1, 1):", "for sy in (1,):").replace(
        "sx * (A + 90), sy * (A + 90)", "sx * (A + 76), sy * (A + 76)")
def cut(src, start, end, new=""):
    """from the line with `start` to the line with `end`"""
    assert src.count(start) == src.count(end) == 1, (src.count(start), src.count(end), start); a, b = src.index(start), src.index(end); return src[:src.rindex("\n", 0, a) + 1] + new + src[src.rindex("\n", 0, b) + 1:]
def stadium(src):
    """the field with its walls, gates and goals. Ground, stands, terrace and gallery come from arena_ground.py: the field lies in a bowl whose edge is 160 higher"""
    line = next(l for l in src.split("\n") if l.startswith("import common; common.ADDON")); src = src.replace(line, "import common"); src = cut(src, "- the ground, always there", "- the wall around the field"); up = 130
    src = cut(src, "- terrace, stand, scoreboard", "- light, effects, sounds, screens", f"""T = h.terrace(g, -756, R); x0, y0, x1, y1, z0 = T["room"]["box"]; mid = 0; BY = 1140
for i, (a, b) in enumerate(((x0 + 12, -4), (4, x1 - 12))): g.brush(f"half_{{i}}", [g.b.mesh([(n, p, 0, art.wrap(n, 512)) for n, p, _ in box((a, y0 + 12, .2), (b, y1 - 12, 1))], [WHITE], "none")], on=False, solid=False, at=(0, 0, 0))        # the two halves, when the teams are made by place
g.block((-440, BY, {170 + up}), (440, BY + 26, {520 + up}), DARK); gold((-450, BY - 5, {520 + up}), (450, BY + 31, {536 + up})); gold((-450, BY - 5, {156 + up}), (450, BY + 31, {170 + up}))
for s in (-1, 1): h.column(g, s * 470, BY + 13, 160, {480 + up}, 26); h.torus(g, (s * 470, BY + 13, {640 + up}), 44, 5, (0, 0, 1), SHINE, 28, 8)
RED, BLUE = "255 80 90 255", "90 150 255 255"
for name, x, z, px, col in (("score_0", -270, 372, 3.0, RED), ("score_1", 270, 372, 3.0, BLUE), ("clock", 0, 390, 1.5, "255 255 255 255"), ("name_0", -270, 484, .8, RED), ("name_1", 270, 484, .8, BLUE), ("sport", 0, 484, .7, "255 205 100 255"), ("line_0", 0, 262, .6, "255 255 255 255"), ("line_1", 0, 212, .6, "255 205 100 255")): g.text("", (x, BY - 1.5, z + {up}), 270, px, col, "board_" + name, 64)
""")
    a = src.index("watch=[(x, 779"); b = src.index("moon=h.SUN", a); return src[:a] + 'watch=T["watch"], room=T["room"], middle=mid, desks=T["desks"]), T["spawn_t"], [], ' + src[b:]
def stadium_files(names): import ball; names["pictures"](); print("ball:", ball.make(common.OUT), "triangles")
def slither(src):
    """the field and its ring, which has three ways in now. The desks are on the pulpit of the guards and on the ground"""
    def swap(old, new): nonlocal src; assert src.count(old) == 1, (src.count(old), old[:60]); src = src.replace(old, new)
    swap("h.poly(g, [(-230, -SOUTH), (230, -SOUTH), (230, -OUTER * .94), (-230, -OUTER * .94)], TOP - 40, TOP - .5, PAVE, MARBLE); gap = 17.5", "WAYS = ((17.5, 122.5), (157.5, 252.5), (287.5, 342.5))"); src = cut(src, "h.arc(g, OUTER - 14, OUTER + 4, -90 + gap", "h.arc(g, WALL - 4, WALL + 8, 0, 360, TOP + 11", "for a, b in WAYS: h.arc(g, OUTER - 14, OUTER + 4, a, b, TOP, TOP + 34, MARBLE, step=6); h.arc(g, OUTER - 16, OUTER + 6, a, b, TOP + 34, TOP + 39, GOLD, step=6, physics='none')\n")
    swap("; h.arc(g, OUTER - 6, OUTER + 4, -90 + gap, 270 - gap, TOP + 39, TOP + 330, CLIP, step=12)", ""); swap("if a not in (90, 270)", "if a not in (0, 90, 150, 270)"); swap("DESKS = [(0, -870, TOP + 42)]", "DESKS = [(0, -905, 96 + 42), (-300, -850, 42)]"); swap("(0, 1100, 120), 270, 1.25", "(0, 1010, 120), 270, 1.25")
    swap("(*P2(1240, a), -30 + 26 * (i % 2))", "(*P2(985 + 30 * i, a), 0)"); swap('g.model("snake_eggs", (s * 236, -SOUTH - 6, TOP + 39)', 'g.model("snake_eggs", (650 * s, 730 * s, 0)'); return cut(src, "for k, (x, y, z, s) in enumerate(((-6200", "- light, effects, sounds, screens")
def longjump(src):
    """the two banks. Their backs have doors to the land, glass closes them while a game runs"""
    def swap(old, new): nonlocal src; assert src.count(old) == 1, (src.count(old), old[:60]); src = src.replace(old, new)
    swap("g.block((-HALF, y0, -40), (HALF, y1, 34), MARBLE); gold(g, (-HALF - 3, y0 - 3, 34), (HALF + 3, y1 + 3, 40)); g.block((-HALF, y0, 40), (HALF, y1, 700), CLIP)", "back_(s, y0, y1)")
    swap("for s in (-1, 1):\n    a, b = sorted((s * EDGE", """FENCE = []
def back_(s, y0, y1):
    ways = ((-440, -200), (180, 420)) if s < 0 else ((-300, -60), (330, 520)); c = [-HALF, *(q for w in ways for q in w), HALF]
    for p, q in zip(c[::2], c[1::2]): g.block((p, y0, -40), (q, y1, 34), MARBLE); gold(g, (p - 3, y0 - 3, 34), (q + 3, y1 + 3, 40)); g.block((p, y0, 40), (q, y1, 255), CLIP)
    for p, q in ways: g.block((p, y0, -40), (q, y1, 0), PAVE); FENCE.append(g.cube((p, y0 + 5, 0), (q, y1 - 5, 255), M("st_glass"))); [h.column(g, x, (y0 + y1) / 2, 0, 150, 12) for x in (p - 10, q + 10)]
for s in (-1, 1):
    a, b = sorted((s * EDGE"""); swap("for x in (-1, 1): g.model(\"hourglass\"", "g.brush(\"fence\", FENCE, on=False, at=(0, 0, 0))\nfor x in (1,): g.model(\"hourglass\""); return src
if __name__ == "__main__":
    sys.modules["fit"] = sys.modules["__main__"]; from fields import GAMES
    field(sys.argv[1], GAMES[sys.argv[1]])
