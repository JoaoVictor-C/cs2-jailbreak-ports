"""The world: every minigame on its own island around the hub, all in ONE map (João, 2026-12-27). Used by hub/build_hub.py.
The games are NOT changed for it. place() takes the finished maps/GAME.vmap, moves it to its place and puts "GAME_" before every name. script() wraps maps/scripts/GAME.js:
it sees only the players on its island, everybody is a player (no guards), and it sleeps while nobody is there. So after a change of a game: build the game, then the hub."""
import collections, json, math, os, re, shutil, struct
from common import *
import vmap as vm
def ring_(a, r=7200, dx=0, dy=0, z=0): return (round(r * math.cos(math.radians(a)) + dx), round(r * math.sin(math.radians(a)) + dy), z)
BOX = (-2000, -2000, 2000, 2000)
# angle = direction of the portal in the hub and of the island. home = portal back: x, y, floor, direction it looks to. arrive = where players appear (from the middle of the game)
row = lambda xs, ys, z, yaw: [(x, y, z, yaw) for y in ys for x in xs]
GAMES = {
    "colors": dict(title="COLORS", info="do what the floor says", angle=112.5, home=(-420, -640, 0, 45), arrive=row(range(-240, 281, 80), (-560, -640), 4, 90)),
    "arenas": dict(title="ARENAS", info="duels, teams, cup, all against all", angle=157.5, dx=700, box=(-4300, -2400, 2000, 2400), home=(796, -752, 190, 135), arrive=row(range(-640, 385, 128), (-772,), 194, 90)),
    "slither": dict(title="SLITHER", info="eat, grow, cut them off", angle=202.5, home=(-222, -870, 4, 0), arrive=row((-150, -100, -50, 50, 100, 150, 200), (-905, -835), 8, 90)),
    "hiderun": dict(title="HIDE AND RUN", info="run while the angel is blind", angle=247.5, box=(-2000, -2800, 2000, 2800), home=(470, 1790, 0, 270), arrive=row(range(-540, 421, 120), (1645, 1705), 4, 270)),
    "deathrace": dict(title="DEATHRACE", info="jump with the music", angle=292.5, dx=-1300, box=(-1500, -1700, 4100, 1700), home=(-794, -602, 0, 0), r=42, arrive=[(x, -585 + 43 * k, 4, 0) for k in range(5) for x in (-712, -644)]),
    "wipeout": dict(title="WIPEOUT", info="the water is waiting", angle=337.5, home=(-416, -1010, 180, 0), arrive=row(range(-275, 386, 55), (-1050, -1012), 184, 90)),
    "climb": dict(title="SKY CLIMB", info="up to the moon", angle=22.5, box=(-2300, -2300, 2300, 2300), home=(-359, -436, 0, 300), arrive=[(300, -188, 3, 58), (341, -213, 3, 58), (382, -238, 3, 58), (422, -264, 3, 58), (237, -263, 3, 42), (269, -299, 3, 42), (301, -334, 3, 42), (333, -370, 3, 42), (155, -318, 3, 26), (176, -361, 3, 26), (197, -404, 3, 26), (218, -448, 3, 26)]),        # behind the gate THE TOWER, like the start (João, 2026-12-28)
    "chess": dict(title="BOARD GAMES", info="chess, checkers and more", angle=67.5, addon="jail_sky_chess", at=(0, 0, 10300), home=(-660, -620, 170, 45), arrive=row(range(-520, 601, 80), (-740,), 174, 90)),
}
# the board games have their own night sky, a ball of radius 6000, and pieces that float 3700 away (João, 2026-12-27: "too close to the others"). So they are high over the hub, where nothing else is inside that ball
for n, q in GAMES.items(): q.setdefault("at", ring_(q["angle"], dx=q.get("dx", 0))); q.setdefault("box", BOX); q["low"], q["high"] = -2600, 6600
WHOLE = {"info_map_parameters", "env_sky", "light_environment", "post_processing_volume", "info_player_start", "team_select", "end_of_match", "info_player_terrorist", "info_player_counterterrorist", "env_gradient_fog"}       # once in the whole map, the hub has them
content = lambda addon: os.path.join(CS2, "content", "csgo_addons", addon)

def place(g, n, q=None, file=None):
    """the finished map of a game into the map of the hub. q, file: another place and another map (district1/fit.py)"""
    q = q or GAMES[n]; O = q["at"]; S = vm.load(file or os.path.join(content(q.get("addon", ADDON)), "maps", n + ".vmap"))["E"]; E = g.E; kids = vm.world(S)["a"]["children"][1]; x0, y0, x1, y1 = q["box"]; keep = []; lost = collections.Counter(); classes = collections.Counter()
    def middle(i):
        e = S[i]; ms = [k for k in ([i] if e["t"] == "CMapMesh" else e["a"]["children"][1]) if S[k]["t"] == "CMapMesh"]
        if not ms: return vm.origin(e)
        b = [vm.bounds(S, S[k]) for k in ms]; return [(min(p[0][a] for p in b) + max(p[1][a] for p in b)) / 2 for a in range(3)]
    for i in kids:
        e = S[i]
        if e["t"] not in ("CMapMesh", "CMapEntity"): raise ValueError(f"{n}: what is {e['t']}?")
        c = vm.cls(S, e) if e["t"] == "CMapEntity" else ""; name = vm.name(S, e) if c else ""; m = middle(i)
        if c in WHOLE: continue
        if name.startswith("sky_") or not name and not (x0 < m[0] < x1 and y0 < m[1] < y1): lost[c or "shape", name.rstrip("0123456789")] += 1; continue        # sky and far islands: the hub has its own. Parts with a name stay: scripts park them far away
        keep.append(i); classes[c] += 1
    names = {vm.name(S, S[i]) for i in keep if S[i]["t"] == "CMapEntity"} - {""}; scripts = 0
    for i in keep:
        e = S[i]
        if e["t"] != "CMapEntity": continue
        assert not e["a"]["connectionsData"][1], "connections are not renamed yet"
        for k, v in vm.props(S, e).items():
            if v[1] in names and k in ("targetname", "target", "filtername", "soundscape", "MainSoundscapeName", "parentname"): v[1] = n + "_" + v[1]
            elif k == "cs_script": v[1] = f"maps/scripts/{q.get('script', 'world_')}{n}.vjs"; scripts += 1
    assert scripts == 1
    copy_nodes(g, S, keep, O, q.get('materials', {}))
    at = lambda x, y, z: (x + O[0], y + O[1], z + O[2])
    if q.get("probes", True) and not classes["env_combined_light_probe_volume"]: g.b.probe(at(max(x0, -1300), max(y0, -2400), -200), at(min(x1, 1300), min(y1, 2400), 900), 128)
    if q.get("probes", True) and not classes["env_cubemap_box"]: g.b.cubemap(at(0, 0, 260), at(x0, y0, -600), at(x1, y1, 1400), 1)
    print(f"{n}: {len(keep)} parts at {O}, {sum(v for k, v in classes.items() if k)} entities, left out {dict(lost)}")

def copy_nodes(g, S, keep, O, swap=None):
    E = g.E
    # everything below the kept nodes moves over, with new numbers
    new = {}; todo = list(keep)
    while todo:
        i = todo.pop()
        if i in new: continue
        new[i] = len(E) + len(new)
        for v in S[i]["a"].values():
            if v[0] == 1 and isinstance(v[1], int) and v[1] >= 0: todo.append(v[1])
            elif v[0] == 33: todo += [j for j in v[1] if isinstance(j, int) and j >= 0]
    top = max(struct.unpack("<i", e["a"]["nodeID"][1])[0] for e in E if "nodeID" in e["a"])
    for i in new:
        e = S[i]; E.append(e); a = e["a"]
        for v in a.values():
            if v[0] == 1 and isinstance(v[1], int) and v[1] >= 0: v[1] = new[v[1]]
            elif v[0] == 33: v[1] = [new[j] if isinstance(j, int) and j >= 0 else j for j in v[1]]
        if "nodeID" in a: top += 1; a["nodeID"][1] = struct.pack("<i", top)
        if e["t"] in ("CMapMesh", "CMapEntity") and "origin" in a: a["origin"][1] = vm.pvec(*(p + o for p, o in zip(vm.vec(a["origin"][1]), O)))
        if "materials" in a and swap: a["materials"][1] = [swap.get(m, m) for m in a["materials"][1]]
    g.b.kids += [new[i] for i in keep]

WRAP = """
// ---- the world (games/world.py): only who stands on this island exists for this game, and it sleeps while nobody is here
const AREA = /*AREA*/, ARRIVE = /*ARRIVE*/, HUB = /*HUB*/, world_ = { arrive: 0, awake: true, round: true, due: 0,
    here(pawn) { const q = pawn.GetAbsOrigin(), x = q.x - O[0], y = q.y - O[1], z = q.z - O[2]; return x > AREA[0] && y > AREA[1] && z > AREA[2] && x < AREA[3] && y < AREA[4] && z < AREA[5]; },
    member(controller) { return people.has(controller?.GetPlayerSlot() ?? -1); },
    back(pawn) { if (!pawn?.IsValid() || !world_.member(pawn.GetPlayerController())) return false; const a = ARRIVE[world_.arrive++ % ARRIVE.length]; if (!world_.here(pawn)) people.get(pawn.GetPlayerController().GetPlayerSlot()).earOf = undefined, pawn.Teleport({ position: V(a[0] + O[0], a[1] + O[1], a[2] + O[2]), angles: { pitch: 0, yaw: a[3], roll: 0 }, velocity: V(0, 0, 0) }); return true; },      // a new life begins at the spawn in the hub: he goes back to his game
    leave(p) {
        safely("leave", () => { p.menu = p.menu || false; menu(p, false); card(p, false); p.view = undefined; camera(p, 0); }); safely("left", () => { if (typeof game_ !== "undefined") game_.left?.(p); else game.inside.delete(p.slot); });
        const h = hud(); h?.SetInputCaptureEnabled(p.slot, false); h?.ResetForPlayer(p.slot); p.alive = false; people.delete(p.slot);
    },
    home(p) { world_.leave(p); if (!p.pawn?.IsValid()) return; const a = HUB[world_.arrive++ % HUB.length]; p.pawn.Teleport({ position: V(a[0], a[1], a[2]), angles: { pitch: 0, yaw: a[3], roll: 0 }, velocity: V(0, 0, 0) }); },      // help card, then R
    later() { if (people.size) { world_.awake = world_.round = true; return false; } now = Instance.GetGameTime(); world_.due = now + .5 + /*TURN*/ * .5; return true; },      // a new round: eight games that all put back everything in the same moment were a lag spike. An empty island waits for its turn
    sleeps() {
        for (const p of [...people.values()]) if (!players.includes(p)) world_.leave(p);
        if (world_.due && (players.length || now >= world_.due)) { world_.due = 0; world_.awake = false; world_.round = true; safely("round", clean); world_.round = false; world_.until = now + 4; }
        if (players.length) { world_.awake = true; return false; } if (world_.due) { Instance.SetNextThink(now + .05); return true; } if (world_.awake) { world_.awake = false; safely("empty", clean); world_.until = now + 4; }        // the last one left: everything back to the beginning
        if (now < world_.until) return false; Instance.SetNextThink(now + .2); return true;
    } };
"""
def script(n):
    """maps/scripts/world_GAME.js. Every change must fit exactly once, otherwise the core of the game was changed and this needs a look"""
    q = GAMES[n]; js = open(os.path.join(content(q.get("addon", ADDON)), "maps", "scripts", n + ".js"), encoding="utf8").read(); x0, y0, x1, y1 = q["box"]
    def swap(old, new, most=1):       # chess has its own copy of the start beside the one of core.js
        nonlocal js; assert 1 <= js.count(old) <= most, f"{n}: {js.count(old)} x {old[:60]}"; js = js.replace(old, new)
    line = next(l for l in js.split("\n") if l.startswith("const O = [0, 0, 0];")); swap(line, f"const O = {json.dumps(q['at'])};" + WRAP.replace("/*AREA*/", json.dumps([x0, y0, q["low"], x1, y1, q["high"]])).replace("/*ARRIVE*/", json.dumps(q["arrive"])).replace("/*HUB*/", json.dumps([[round(r * math.cos(math.radians(a))), round(r * math.sin(math.radians(a))), 8, 90] for r in (330, 390) for a in range(218, 323, 26)])).replace("/*TURN*/", str(list(GAMES).index(n))))
    swap("Entities.FindByName(name)", f'Entities.FindByName("{n}_" + name)'); swap("p.team = pawn.GetTeamNumber()", "p.team = 2; p.real = pawn.GetTeamNumber()")
    swap("if (pawn?.IsValid() && c.IsConnected()) players.push", "if (pawn?.IsValid() && c.IsConnected() && world_.here(pawn)) players.push"); swap('safely("waiting", runWaiting);', 'if (world_.sleeps()) return; safely("waiting", runWaiting);')
    swap("Instance.OnPlayerReset(({ player }) => { wake();", "Instance.OnPlayerReset(({ player }) => { wake(); world_.back(player);", 2); swap('safely("spawn", () => { if (!player.IsValid()) return;', 'safely("spawn", () => { if (!world_.back(player)) return;', 2)
    swap("Instance.OnRoundStart(() => { wake();", "Instance.OnRoundStart(() => { wake(); if (world_.later()) return;", 2)        # a new round while it sleeps: stay awake until everything is in its place
    swap('const WAY = "NOW PRESS R: leave the game, back to the start";', 'const WAY = "NOW PRESS R: back to the hub";'); swap("function goOut(p) {", "function goOut(p) { return world_.home(p);"); swap("found.clear();", "if (world_.round) found.clear(); world_.round = false;")        # looking for thousands of names again is slow, only a new round makes new things
    # strangers play this map: no tab TEST (win, bots), no test commands in the chat. The dead still come back after 3 seconds, that hung on DEBUG too
    if "const DEBUG = true;" in js: swap("const DEBUG = true;", "const DEBUG = false;"); swap("wake(); if (DEBUG) later(3, ", "wake(); later(3, ")
    if "OnPlayerChat" in js: swap("const pawn = player?.GetPlayerPawn(); if (!pawn) return;", "const pawn = player?.GetPlayerPawn(); if (!pawn || !world_.member(player)) return;")
    assert len(re.findall(r"FindBy\w+\(", js)) == 1, n + ": another way to find entities"; put(f"maps/scripts/world_{n}.js", js)

def borrow_chess():
    """the board games live in their own addon: their files come along, source and compiled"""
    A, G = content("jail_sky_chess"), os.path.join(CS2, "game", "csgo_addons", "jail_sky_chess")
    for src, dst in ((A, OUT), (G, GAME)):
        for d in ("materials/chess", "models/chess", "sounds/chess", "panorama/images/custom_game"):
            if os.path.isdir(os.path.join(src, d)): shutil.copytree(os.path.join(src, d), os.path.join(dst, d), dirs_exist_ok=True)
    # its night sky: only seen from inside (otherwise a purple ball hangs over the hub), and without the warm haze of the hub
    p = "materials/chess/sky.vmat"; t = open(os.path.join(A, p), encoding="utf8").read(); assert t.count('\t"F_RENDER_BACKFACES"\t\t"1"\n') == 1; put(p, t.replace('\t"F_RENDER_BACKFACES"\t\t"1"\n', '\t"g_bFogEnabled"\t\t"0"\n'))
    for f in ("panorama/layout/custom_game/chess.xml", "panorama/styles/custom_game/chess.css"): shutil.copy(os.path.join(A, f), os.path.join(OUT, f))
    old, own = os.path.join(A, "materials", "sky_games"), os.path.join(OUT, "materials", "sky_games"); text = {f: open(os.path.join(old, f), "rb").read() for f in os.listdir(old)}; same = lambda f: os.path.exists(os.path.join(own, f)) and open(os.path.join(own, f), "rb").read() == text[f]; swap = {}
    for f in text:       # a material with the same name that looks different in the two addons gets an own name
        if not f.endswith(".vmat"): continue
        parts = [f] + [os.path.basename(p) for p in re.findall(r"materials/sky_games/[\w.]+", text[f].decode("utf8"))]
        if all(same(p) for p in parts): continue
        body = text[f].decode("utf8")
        for p in parts[1:]: open(os.path.join(OUT, "materials", "chess", "w_" + p), "wb").write(text[p]); body = body.replace("materials/sky_games/" + p, "materials/chess/w_" + p)
        put(f"materials/chess/w_{f}", body); swap[f"materials/sky_games/{f}"] = f"materials/chess/w_{f}"
    GAMES["chess"]["materials"] = swap; p = os.path.join(OUT, "soundevents", "soundevents_addon.vsndevts"); s = open(p, encoding="utf8").read(); block = r'^\t"(\w+)\.\w+" = *\n\t\{\n.*?^\t\}\n'
    mine = "".join(m[0] for m in re.finditer(block, open(os.path.join(A, "soundevents", "soundevents_addon.vsndevts"), encoding="utf8").read(), re.M | re.S) if m[1] == "Chess"); assert mine
    s = re.sub(block, lambda m: "" if m[1] == "Chess" else m[0], s, flags=re.M | re.S); k = s.rindex("}"); open(p, "w", encoding="utf8", newline="\n").write(s[:k] + mine + s[k:]); print("chess: files copied, own materials", list(swap))
