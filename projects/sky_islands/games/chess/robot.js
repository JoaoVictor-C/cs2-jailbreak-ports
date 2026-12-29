// only for robot.py: a player robot for the real game. It is put behind the script for some minutes and taken out again. It plays with the buttons of the screen
{ const R = { i: -1, state: "wait", at: 0, bad: new Set(), shot: 0, checks: 0, clicks: 0 }, log = t => Console.Log("ROBOT " + t), me = () => players.find(p => !p.bot), hurry = { ...(MAP.levels.find(l => l.name === "hard") ?? MAP.levels.at(-1)) }; hurry.nodes = Math.min(hurry.nodes, 6000);
const wrong = t => { if (!R.bad.has(t)) { R.bad.add(t); log("PROBLEM " + t); } };
function places() { for (const a of actors.values()) { if (!a.on) continue; const e = named(a.name)[0]; if (!e) { wrong("no entity " + a.name); continue; } if (a.name.startsWith("rock") || a.name.startsWith("hand") || a.name.startsWith("shard")) continue; const q = e.GetAbsOrigin(), d = Math.hypot(q.x - O[0] - a.at[0], q.y - O[1] - a.at[1], q.z - O[2] - a.at[2]); if (d > 3) wrong(`${a.name} is ${d.toFixed(1)} units off`); } R.checks++; }
function move1(p, m) {
    const n = game.sans.length, side = p.side, k = s => press(p, "q" + buttonOf(side, s)); R.clicks++; if (isChess()) { if (p.sel !== (m & 127)) k(m & 127); k(m >> 7 & 127); if (m >> 14 & 7) press(p, "pr" + [5, 2, 4, 3].indexOf(m >> 14 & 7)); }
    else if (m.col !== undefined) tapTable(p, -1, m.col); else if (m.from < 0) k(m.to); else { if (p.sel !== m.from) k(m.from); for (const s of m.path) if (game.sans.length === n) k(s); } if (game.sans.length === n) wrong(`${game.what}: a click did nothing`);
}
game_.tick.robot = () => {
    const p = me(); if (!p || now < R.at) return;
    if (R.state === "wait") { if (!p.alive || p.team < 2) return; p.fit ??= 10; if (++R.i >= GAMES.length) { options.play.loser = "taken by the hand"; if (!p.seated) sit(p, 0); press(p, "gm0"); press(p, "play"); R.state = "resign"; R.at = now + 5; return; } options.adv.choose = "on"; options.adv.pace = "fast"; options.play.loser = "nothing"; sit(p, R.i % 2); if (!p.seated) return wrong("can not sit"); press(p, "gm" + R.i); press(p, "vs1"); press(p, "tc4"); R.state = "lobby"; R.at = now + 4; log("lobby " + GAMES[R.i]); return; }
    if (R.state === "lobby") { press(p, "play"); if (!game.on) return wrong("does not start"); R.state = "play"; R.brain = undefined; log("begin " + game.what); return; }
    if (R.state === "play") {
        if (!game.on) { R.state = "over"; return; } if (theatre() || game.g.turn !== p.side) return; if (R.seen !== game.sans.length) { R.seen = game.sans.length; if (!show3.fx.length) places(); if (R.seen >= 6 && R.shot <= R.i) { R.shot = R.i + 1; log("shot " + R.i); } }
        R.brain ??= isChess() ? think(copyOf(game.g), hurry) : search(game.g.copy(), hurry); const t = Date.now(); while (Date.now() - t < 3) { const q = R.brain.next(); if (q.done) { R.brain = undefined; move1(p, q.value); break; } } return;
    }
    if (R.state === "over") { if (theatre()) return; log(`end ${game.what}: ${game.over.why}, winner ${game.over.winner}, robot ${p.side}, ${game.sans.length} moves`); R.state = "next"; R.at = now + 3; return; }
    if (R.state === "next") { press(p, "leave3"); if (p.seated || hud().IsInputCaptureEnabled(p.slot) || p.pawn.GetCustomCamera().GetMode() !== CustomCameraMode.DISABLED) wrong("not free after leaving"); R.state = "wait"; R.at = now + 1.5; return; }
    if (R.state === "resign") { press(p, "resign"); press(p, "resign"); log("gave up"); R.state = "thrown"; R.at = now + 1; R.t = now; return; }
    if (R.state === "thrown") { if (!p.alive) { log(`thrown off, dead after ${(now - R.t).toFixed(1)} s`); R.state = "back"; R.t = now; } else if (now > R.t + 25) { wrong("the hand did not kill"); R.state = "done"; log("ALL DONE"); } return; }
    if (R.state === "back") { if (p.alive && !R.life) { R.life = now; log(`back after ${(now - R.t).toFixed(1)} s`); } else if (R.life && !p.alive) { wrong("died again after coming back"); R.state = "done"; } else if (R.life && now > R.life + 8) { if (p.at[2] < 150) wrong("stands at " + p.at.map(Math.round)); log("stands at " + p.at.map(Math.round)); R.state = "done"; } else if (!R.life && now > R.t + 20) { wrong("does not come back"); R.state = "done"; } if (R.state === "done") log(`ALL DONE ${R.checks} checks of all places, ${R.clicks} moves, ${R.bad.size} problems`); }
}; log("in"); }
