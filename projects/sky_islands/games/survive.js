// ---------------------------------------------------------------- survive.js: lives, teams, winner and podium for the games where the last one wins (rope, lasers, dodge). Included after core.js.
// Games where people arrive somewhere: p.home = the higher the earlier, rules.safe(list) = how many are safe (maze).
// The game gives: `rules` = { name, go, places(n) -> start places, begin(), run(), close(), out(p), over(left) -> true = also finished, lines() -> board }, and in PLAY: mode, lives, safe, damage
const TWO_TEAMS = "teams", WHITE = [255, 250, 235], game = { phase: "off", list: [], lost: [] }, sent = {};
const running = () => game.phase !== "off", playing = p => game.list.includes(p), still = p => p.pawn?.IsValid() && alive(p) && !p.gone, active = () => game.list.filter(p => !p.out && still(p)), teams = () => options.play.mode === TWO_TEAMS;
const once = (key, value, action) => { if (sent[key] !== value) { sent[key] = value; action(); } }, forgetSent = () => { for (const k of Object.keys(sent)) delete sent[k]; };
const visible = (name, on) => once("v" + name, !!on, () => show(name, !!on)), paint = (name, c) => once("c" + name, c.map(Math.round).join(), () => tint(name, c));
/** puts a moving thing, only when it really moved */
const glide = (name, at, jump, angles) => once("p" + name, [...at, ...(angles ?? [])].map(x => x.toFixed(2)).join(), () => { const o = { position: V(...add(O, at)) }; if (angles) o.angles = { pitch: angles[0], yaw: angles[1], roll: angles[2] }; for (const e of named(name)) jump ? e.Teleport(o) : e.Move(o); });
const safeCount = n => clamp(options.play.safe === "half" ? Math.ceil(n / 2) : +options.play.safe, 1, Math.max(1, n - 1)), lifeText = n => `${n} ${n === 1 ? "LIFE" : "LIVES"} LEFT`;
function out(p, why) {
    if (p.out || !playing(p)) return; p.out = true; p.lives = 0; game.lost.push(p); result(p, false, "OUT", why, 2); sound("out", p.at); if (still(p)) { effect("spark", 6, add(p.at, [0, 0, 40]), .4); camera(p, 0); move(p, MAP.watch[game.lost.length % MAP.watch.length], 90); }
}
/** a hit: one life, then a moment nothing can hurt him. With the modifier `one` the whole team pays */
function struck(p, why) {
    const all = teams() && options.mods.has("one") ? active().filter(q => q.side === p.side) : [p]; sound("hit", p.at); effect("spark", 6, add(p.at, [0, 0, 20]), .3);
    for (const q of all) { q.lives--; q.free = now + 1.3; if (q.lives <= 0) out(q, why); else result(q, false, lifeText(q.lives), why, 1.1); }
}
const canHit = p => now > (p.free ?? 0);
function fell(p, back) { if (p.out) return; p.lives--; sound("hit", p.at); if (p.lives <= 0) return out(p, "you fell"); p.free = now + 1.5; result(p, false, lifeText(p.lives), "you fell", 1.1); move(p, back()); }
function start(p) {
    if (running()) return hint(p, "Stop the game first"); const all = lobbyList(), t = all.filter(q => q.team === 2), list = mixed(t.length > 1 ? t : all); if (!list.length) return hint(p, "Nobody is in the waiting room", 4);
    lockLobby(false); forget("party"); Object.assign(game, { phase: "count", list, lost: [], began: now, size: list.length, alone: list.length === 1 }); const places = rules.places(list.length); rules.begin();
    list.forEach((q, i) => { q.out = q.gone = false; q.home = undefined; q.lives = +options.play.lives; q.score = 0; q.free = 0; q.side = i % 2; q.start = places[i]; if (q.menu) menu(q, false); card(q, false); move(q, q.start, 90); if (options.mods.has("camera") && !q.bot) camera(q, 1); if (teams()) big(q, i % 2 ? "BLUE TEAM" : "RED TEAM", "", 2); });
    const n = +options.adv.count; for (let i = 0; i < n; i++) later(i + .01, () => { sound("beep"); big(undefined, String(n - i), i ? "" : rules.first, .8); }); later(n, () => { game.phase = "run"; sound("go"); big(undefined, rules.go, "", .8); rules.run(); });
}
function ranking() { const left = active().sort((a, b) => (b.home ?? 0) - (a.home ?? 0) || b.lives - a.lives || b.score - a.score); return [...left, ...[...game.lost].reverse().filter(p => !left.includes(p))].filter(still); }
function finish() {
    const list = ranking(), left = active(), side = teams() ? left.length ? left[0].side : game.lost.at(-1)?.side : undefined, order = teams() ? [...list.filter(p => p.side === side), ...list.filter(p => p.side !== side)] : list, safe = teams() ? list.filter(p => p.side === side).length : rules.safe?.(list) ?? safeCount(list.length), d = DAMAGES[options.play.damage];
    Console.Log(`${rules.name} ${Object.values(options.play).join(" ")}: ${game.size} players, ${rules.report()}, ${(now - game.began).toFixed(0)} s, winner ${order[0]?.name ?? "nobody"}`); const alone = game.alone, small = rules.won(order[0]); close(); if (!order.length) return;
    toPodium(order, alone ? 1 : safe); celebrate(order[0], teams() ? `${side ? "BLUE" : "RED"} TEAM WINS` : small); if (d && !alone) later(2.5, () => { for (const p of order.slice(safe)) if (still(p)) hurt(p, d); }, "party");
}
function close() { forget("game"); for (const p of game.list) { p.out = false; camera(p, 0); } game.phase = "off"; game.list = []; game.lost = []; rules.close(); forgetSent(); lights(WHITE, 1); }
function stop() { if (!running()) return; const l = game.list.filter(still); close(); l.forEach((p, i) => toLobby(p, i)); big(undefined, "STOPPED", "", 1); }
function runGame() {
    for (const p of game.list) if (!p.out && !still(p)) { p.out = true; game.lost.push(p); }
    if (game.phase !== "run") return; const left = active(); if (rules.over?.(left)) return finish(); if (teams() && !game.alone) { if (new Set(left.map(p => p.side)).size < 2) finish(); } else if (left.length <= (game.alone ? 0 : Math.min(1, safeCount(game.size)))) finish();
}
/** who waits for the start stands still, who fell loses a life, who does not play is not on the field. gone(p) = he left the field, inside(p) = he is on it */
function runBorders(gone, inside, back) {
    for (const p of players) if (p.alive) {
        if (playing(p) && !p.out && running()) { if (game.phase === "count") { if (Math.hypot(p.at[0] - p.start[0], p.at[1] - p.start[1]) > 40 || p.at[2] < p.start[2] - 24) move(p, p.start); } else if (gone(p)) fell(p, back); }
        else if (p.at[2] < MAP.low || running() && inside(p) && !p.bot) move(p, pick(MAP.watch), 90);
    }
}
function runScreens() {
    if (now < (game.screenAt ?? 0)) return; game.screenAt = now + .1; const on = running(), left = active();
    for (const p of players) if (near(p)) { css(p, "run", "Off", !on); if (!on) continue; const own = playing(p); say(p, "left", `${left.length} OF ${game.size} LEFT`); say(p, "own", own ? p.out ? "you are out" : rules.own(p) : "you watch"); say(p, "hearts", own ? `LIVES ${Math.max(0, p.lives)}` : ""); say(p, "pace", rules.pace()); rules.screen?.(p); }
    const lines = on ? [rules.name, `${left.length} of ${game.size} left`, rules.report(), ...[...left].sort((a, b) => b.lives - a.lives || b.score - a.score).slice(0, 4).map(p => `${p.name.slice(0, 14)}   ${"I".repeat(p.lives)}`)] : [rules.name, "walk into the waiting room", "press E at the golden desk"]; for (let i = 0; i < MAP.lines; i++) once("b" + i, lines[i] ?? "", () => tell("board_" + i, "SetMessage", lines[i] ?? ""));
}
/** the parts of game_ that are the same for all of them */
const survive = more => ({
    about: () => lobbyNames() + (teams() ? "Two teams, the last team wins." : rules.about()), start, stop,
    locked: key => running() && ["mode", "speed", "lives", "safe"].includes(key), changed: key => { if (key === "camera" && running()) for (const p of active()) if (!p.bot) camera(p, options.mods.has("camera") ? 1 : 0); },
    abort: () => { for (const p of people.values()) p.out = p.gone = false; close(); }, spawned: p => { if (playing(p) && !p.out) { p.out = true; game.lost.push(p); } }, left: p => { p.gone = true; if (playing(p) && !p.out) { p.out = true; game.lost.push(p); } }, ...more });
