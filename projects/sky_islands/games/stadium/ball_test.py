"""The ball with the real physics of CS2, about a minute, no bots. The map must be loaded in a CS2 started by pictures.sh. It adds a test to the script of the addon and takes it away again; the match it started stays, for pictures.
    python projects/sky_islands/games/stadium/ball_test.py [keep] [seraph]      seraph = only the goalkeeper"""
import os, sys, time
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "../../../../tools")); from cs2_console import Game
J = r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\content\csgo_addons\jail_sky_stadium\maps\scripts\stadium.js"
DEMO = r"""
{ let begun = false; const say_ = t => Console.Log("BALLTEST " + t), b = balls[0], fresh = () => { forget("game"); game.phase = "play"; game.clock = 400; };
  // name, place, speed, seconds, seraph
  const T = [["roll 300", [-900, -400, 12], [300, 0, 0], 4], ["drop from 200", [0, 300, 200], [0, 0, 0], 2.5], ["side glass 1480", [0, 0, 60], [0, 1480, 250], 1.5], ["side marble 1480", [0, 0, 12], [0, 1480, 0], 1.5], ["end glass 1480", [500, 400, 60], [1480, 0, 250], 1.5], ["corner 1480", [500, 0, 40], [1000, 1090, 150], 1.5], ["post 1480", [500, 148, 40], [1480, 0, 150], 1.5], ["bar 1480", [700, 0, 124], [1480, 0, 130], 1.5], ["goal 1480", [700, 0, 40], [1480, 0, 150], 1.2], ["goal 300 slow", [950, 60, 12], [300, 0, 0], 2], ["over the glass", [0, 300, 60], [0, 700, 700], 2.5], ["over the goal", [700, 0, 60], [700, 0, 700], 2.5], ["curve", [-600, 0, 12], [927, -207, 114], 1.6, 0, 1], ["shot 950 over the field", [-900, 200, 12], [950, 0, 114], 3], ["long ball", [-900, 200, 12], [560, 0, 520], 3]];
  if (/*ONLY*/false) T.length = 0;
  for (const skill of ["easy", "normal", "hard"]) for (const y of [50, 75, 95, 115, 130]) { const a = Math.atan2(y, 600); T.push([`seraph ${skill} ${y}`, [500, 0, 12], [950 * Math.cos(a), 950 * Math.sin(a), 114], 1.4, skill]); }
  const go = () => { if (begun) return; const me = players[0]; if (!me?.alive) return later(1, go, "demo"); begun = true; options.play.goals = "no limit"; options.play.minutes = "8"; options.adv.keeper = "none"; const f = lobbyList; toLobby(me, 0); later(.7, () => { start(me); say_("start " + game.phase); later(5, () => run_(0), "demo"); }, "demo"); };
  const run_ = i => { if (i >= T.length) { options.adv.keeper = "seraph"; options.adv.skill = "normal"; fresh(); sport.place(); say_("END"); return; } const [n, at, v, s, keeper, bend] = T[i]; fresh(); options.adv.keeper = keeper ? "seraph" : "none"; if (keeper) options.adv.skill = keeper; seraphs[1].y = 0; seraphs[1].seen = []; putBall(b, at);
    later(.25, () => { putBall(b, at); hit(b, game.list[0], v, ""); b.glide = Math.hypot(v[0], v[1]) > 500; if (bend) b.spin = { x: 0, y: KICK.curve, until: now + KICK.bend }; let t0 = now, m = { x: 0, y: 0, z: 0, low: 999 }, tops = [], pz = at[2], up = false, goal = false, stop = 0, end; const saves0 = game.saveAt;
      game_.tick.test = () => { if (game.phase === "goal") goal = true; m.x = Math.max(m.x, Math.abs(b.at[0])); m.y = Math.max(m.y, Math.abs(b.at[1])); m.z = Math.max(m.z, b.at[2]); m.low = Math.min(m.low, b.at[2]); if (up && b.at[2] < pz) tops.push(Math.round(pz)); up = b.at[2] > pz; pz = b.at[2]; };
      later(s, () => { delete game_.tick.test; say_(`${n}: at ${b.at.map(Math.round)} v ${b.v.map(Math.round)} max x ${m.x | 0} y ${m.y | 0} z ${m.z | 0} low ${m.low.toFixed(1)} tops ${tops.slice(0, 4)} goal ${goal}${keeper ? " saved " + (game.saveAt !== saves0) : ""}`); fresh(); later(.05, () => run_(i + 1), "demo"); }, "demo"); }, "demo"); };
  say_("0"); later(1, go, "demo"); }
"""
src = open(J, encoding="utf8").read(); assert src.rstrip().endswith("run();") and "BALLTEST" not in src; g = Game(); log = ""
for c in ("sv_cheats 1", "mp_warmup_end", "noclip 0", "jointeam 2 1"): g.send(c); g.hear(.3)
g.hear(2)
try:
    open(J, "w", encoding="utf8", newline="\n").write(src + (DEMO.replace("/*ONLY*/false", "true") if "seraph" in sys.argv else DEMO)); t = time.time()
    while "BALLTEST END" not in log and time.time() - t < 100: log += g.hear(.2)
finally:
    if "keep" not in sys.argv: open(J, "w", encoding="utf8", newline="\n").write(src)
for l in log.splitlines():
    if "BALLTEST" in l or "stadium: " in l or "invoked with bad" in l or "rror:" in l: print(l[:230])
