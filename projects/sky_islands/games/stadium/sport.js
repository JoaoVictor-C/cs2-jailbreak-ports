// ---------------------------------------------------------------- sport.js: two teams on the field of the stadium. Included after core.js, before the sport.
// Every sport puts itself into `sports`: { name, help, begin(), place(), run(dt), drop() = game is over, off() = another sport comes, spots?(side, n, kick), goal?, pause?, keeps? (who scores also begins), push, loose, seraph (goalkeeper), toMe (test) }
// phases: off, count (before the start), ready (everybody on his place, short), play, goal (somebody scored, all run free), pens (football.js)
const SIDES = ["RED", "BLUE"], TEAM = [[255, 60, 75], [60, 130, 255]], WHITE = [255, 250, 235], GOLDEN = [255, 215, 90];
const game = { phase: "off", list: [], score: [0, 0], clock: 0, golden: false }, sent = {};
const sports = {}; let sport; const FLOORS = ["football", "volleyball", "hockey"];
const running = () => game.phase !== "off", playing = p => game.list.includes(p), still = p => p.pawn?.IsValid() && alive(p) && !p.gone, active = () => game.list.filter(still), sideOf = s => active().filter(p => p.side === s);
const once = (key, value, action) => { if (sent[key] !== value) { sent[key] = value; action(); } }, forgetSent = () => { for (const k of Object.keys(sent)) delete sent[k]; };
const visible = (name, on) => once("v" + name, !!on, () => show(name, !!on)), paint = (name, c) => once("c" + name, c.map(Math.round).join(), () => tint(name, c));
const penalties = () => options.play.mode === "penalties" && sport === sports.football, held = () => game.phase === "count" || game.phase === "ready";
const onField = p => Math.abs(p.at[0]) < MAP.x + MAP.deep && Math.abs(p.at[1]) < MAP.y + 20 && p.at[2] > -60 && p.at[2] < 900;
/** red has the west half (-x) and plays to the east. The first of the team that kicks off stands at the ball, the others in rows of four behind him */
function spots(side, n, kick) {
    const s = side ? 1 : -1, out = []; if (kick) out.push([s * 90, 0, 4]);
    for (let row = 0; out.length < n; row++) { const k = Math.min(4, n - out.length); for (let j = 0; j < k; j++) out.push([s * (240 + 190 * row), (j - (k - 1) / 2) * 250, 4]); }
    return out;
}
function takePlaces(kick) { for (const s of [0, 1]) { const l = sideOf(s), q = (sport.spots ?? spots)(s, l.length, kick === s); mixed(l).forEach((p, i) => { p.start = q[i]; move(p, q[i], s ? 180 : 0); }); } }
function split(list) {        // two teams of the same size, or by the half of the waiting room where somebody stands. Bots do not walk: they fill up
    const place = options.play.teams !== "mixed"; if (place && list.length > 1) { const bots = list.filter(p => p.bot), men = list.filter(p => !p.bot); for (const p of men) p.side = p.at[0] < MAP.middle ? 0 : 1; const n = [0, 1].map(s => men.filter(p => p.side === s).length); for (const p of bots) { p.side = n[0] <= n[1] ? 0 : 1; n[p.side]++; } if (n[0] && n[1]) return; }
    const first = random(0, 1); mixed(list).forEach((p, i) => p.side = (i + first) % 2);
}
function start(p) {
    if (running()) return hint(p, "Stop the game first"); const all = lobbyList(), t = all.filter(q => q.team === 2), list = t.length > 1 ? t : all; if (!list.length) return hint(p, "Nobody is in the waiting room", 4);
    split(list); lockLobby(false); forget("party"); Object.assign(game, { phase: "count", list, score: [0, 0], golden: options.play.mode === "golden goal", began: now, size: list.length, alone: list.length === 1, clock: 60 * +options.play.minutes, kick: random(0, 1), over: false });
    if (game.alone) list[0].side = 0;
    for (const q of list) { q.gone = false; q.goals = q.saves = q.own = 0; if (q.menu) menu(q, false); card(q, false); arm(q); if (options.adv.glow === "on") safely("glow", () => q.pawn.Glow({ r: TEAM[q.side][0], g: TEAM[q.side][1], b: TEAM[q.side][2] })); }
    sport.begin(); if (game.alone) game.kick = 0; if (!penalties()) { takePlaces(game.kick); sport.place(); }
    const n = +options.adv.count; for (let i = 0; i < n; i++) later(i + .01, () => { sound("beep"); for (const q of who()) big(q, String(n - i), playing(q) ? `you are ${SIDES[q.side]}` : "", .8); }); later(n, () => { sound("whistle"); big(undefined, "GO", "", .8); if (penalties()) sport.pens(); else game.phase = "play"; });
}
/** another sport on the same field: only what can be seen and touched changes */
function setSport() {
    const name = options.play.sport; if (sport !== sports[name]) { sport?.off(); sport = sports[name]; }
    for (const f of FLOORS) visible("floor_" + f, f === name); visible("set_volleyball", name === "volleyball"); visible("set_goals", name !== "volleyball"); for (const i of [0, 1]) { visible("net_" + i, name !== "volleyball"); visible("seraph_" + i, false); } tell("snd_cheer", "StopSound"); if (name !== "hockey") for (const i of [0, 1]) visible("puck_" + i, false); if (name !== "volleyball") visible("volley", false); sport.drop();
}
/** a knife in the hand: with it nobody shoots by accident, a click is a kick. Guns stay in the pocket */
function arm(p) { safely("arm", () => { let k = p.pawn.FindWeaponBySlot(CSGearSlot.KNIFE); if (!k) { p.pawn.GiveNamedItem("weapon_knife", true); return; } p.pawn.SwitchToWeapon(k); }); }
const scorer = p => p ? p.name.slice(0, 14) : "";
/** a goal for `side`. by = who touched the ball last */
function scored(side, by, why = "") {
    if (game.phase !== "play") return; game.score[side]++; game.phase = "goal"; const own = by && by.side !== side; if (by) own ? by.own++ : by.goals++; const text = by ? own ? `own goal: ${scorer(by)}` : scorer(by) : why; game.last = text ? `Last: ${text}` : "";
    Console.Log(`${sport.name} goal ${game.score.join(":")} ${text}`); sound("goal", [0, 0, 200]); const pause = sport.pause ?? 2.4; big(undefined, sport.goal ?? "GOAL!", `${text}   ${game.score.join(" : ")}`, pause - .2); light(TEAM[side], 2.2); effect("confetti", 6, [side ? -MAP.x + 60 : MAP.x - 60, 0, 170], 4);
    const most = options.play.goals === "no limit" ? Infinity : +options.play.goals; if (game.golden || game.score[side] >= most) return later(pause, finish);
    later(pause, () => { light(WHITE, 1); game.phase = "ready"; game.kick = sport.keeps ? side : game.alone ? 0 : 1 - side; takePlaces(game.kick); sport.place(); big(undefined, "READY", sport.faceoff ? "" : `${SIDES[game.kick]} has the ball`, 1); later(1.3, () => { game.phase = "play"; sound("whistle"); }); });
}
function light(c, bright) { lights(c, bright); paint("rim", c === WHITE ? GOLDEN : c); for (const i of [0, 1]) if (sport !== sports.volleyball) paint("net_" + i, c === WHITE ? [255, 255, 255] : c); }
function finish() {
    if (game.over || !running()) return; const [a, b] = game.score, left = [0, 1].map(s => sideOf(s).length), win = game.alone ? 0 : game.left ?? (a === b ? undefined : a > b ? 0 : 1), list = active().sort((p, q) => (q.side === win) - (p.side === win) || q.goals - p.goals || q.saves - p.saves), alone = game.alone, d = DAMAGES[options.play.damage]; game.over = true;
    Console.Log(`${sport.name} ${Object.values(options.play).join(" ")}: ${game.size} players, ${a}:${b}, ${(now - game.began).toFixed(0)} s, ${win === undefined ? "draw" : SIDES[win] + " wins"}`); const best = list[0]; close(); if (!list.length) return;
    const safe = win === undefined || alone ? list.length : left[win]; toPodium(list, safe); sound("whistle");
    if (win === undefined) { big(undefined, "DRAW", `${a} : ${b}`, 4); return; } celebrate(best, alone ? `${a} goals` : `${SIDES[win]} TEAM WINS   ${a} : ${b}`); light(TEAM[win], 2); later(5, () => light(WHITE, 1), "party");
    if (d && !alone) later(2.5, () => { for (const p of list.slice(safe)) if (still(p)) hurt(p, d); }, "party");
}
function close() { forget("game"); for (const p of game.list) { if (p.pawn?.IsValid()) safely("glow", () => p.pawn.Unglow()); } sport.drop(); game.phase = "off"; game.list = []; game.left = undefined; game.pen = undefined; game.last = ""; forgetSent(); light(WHITE, 1); }
function stop() { if (!running()) return; const l = active(); close(); l.forEach((p, i) => toLobby(p, i)); big(undefined, "STOPPED", "", 1); }
/** the clock only runs while the ball is in the game. A draw at the end: the next goal wins, for two minutes at most */
function runClock(dt) {
    if (!running() || game.over) return; if (!active().length) return finish(); if (!game.alone) { const empty = [0, 1].find(s => !sideOf(s).length); if (empty !== undefined) { game.left = 1 - empty; return finish(); } }
    if (game.phase !== "play") return; const was = game.clock; game.clock -= dt; for (const s of [10, 5, 4, 3, 2, 1]) if (was > s && game.clock <= s) { sound("beep"); if (s === 10) for (const p of men()) hint(p, "10 seconds left", 2); }
    if (game.clock > 0) return; if (game.extra || game.score[0] !== game.score[1] || game.alone) return finish(); game.extra = game.golden = true; game.clock = 120; sound("whistle"); big(undefined, "GOLDEN " + (sport.keeps ? "POINT" : "GOAL"), "the next one wins", 2.5);
}
const men = () => active().filter(p => !p.bot);
/** the gates to the field: open for all while no game runs. In a game a guard goes through with E */
function runGates() {
    const on = running(); for (const i of [0, 1]) { visible("gate_" + i, on); once("gt" + i, on, () => tell("gate_text_" + i, "SetMessage", on ? "GUARDS: E" : "OPEN")); }
    if (on) for (const p of players) if (p.alive && p.team === 3 && !playing(p) && useKey(p)) { const g = MAP.gates.find(([a, b]) => p.at[0] > a - 20 && p.at[0] < b + 20), y = p.at[1] + MAP.y + 10; if (g && Math.abs(y) < 90 && p.at[2] < 60) move(p, [(g[0] + g[1]) / 2, -MAP.y - 10 + (y < 0 ? 55 : -55), 4], y < 0 ? 90 : 270); }
}
/** who waits for the start stays on his place, which prisoner does not play sits on the stand, who fell comes back */
function runBorders(dt) {
    for (const p of players) if (p.alive && (near(p) || playing(p)) && p.pawn.GetMoveType() !== CSMoveType.NOCLIP) {
        if (playing(p)) { if (held() && p.start && !penalties()) { if (Math.hypot(p.at[0] - p.start[0], p.at[1] - p.start[1]) > 24) move(p, p.start); } else if (!onField(p)) move(p, [(p.side ? 1 : -1) * 300, 0, 4], p.side ? 180 : 0); if (options.mods.has("moon")) moon(p, dt); }
        else if (p.at[2] < MAP.low || running() && p.team !== 3 && onField(p) && Math.abs(p.at[1]) < MAP.y) move(p, pick(MAP.watch), 270);
    }
}
const clockText = () => { const t = Math.max(0, Math.ceil(game.clock)); return `${Math.floor(t / 60)}:${String(t % 60).padStart(2, "0")}`; };
function runScreens() {
    if (now < (game.screenAt ?? 0)) return; game.screenAt = now + .1; const on = running(), pens = on && penalties(), clock = !on ? "" : pens ? "PENALTIES" : clockText(), state = !on ? "" : game.golden && !pens ? "NEXT GOAL WINS" : sport.text(); visible("half_0", !on && options.play.teams !== "mixed"); visible("half_1", !on && options.play.teams !== "mixed"); paint("half_0", TEAM[0]); paint("half_1", TEAM[1]);
    for (const p of players) if (near(p)) { css(p, "score", "Off", !on); css(p, "pens", "Off", !pens); if (!on) continue; say(p, "s0", String(game.score[0])); say(p, "s1", String(game.score[1])); say(p, "clock", clock); say(p, "state", state || (playing(p) ? `you are ${SIDES[p.side]}` : "you watch")); if (pens) sport.marks(p); }
    const l = on ? active().filter(p => p.goals).sort((a, b) => b.goals - a.goals)[0] : undefined, board = { score_0: on ? String(game.score[0]) : "", score_1: on ? String(game.score[1]) : "", clock: on ? pens ? "" : clock : "", name_0: "RED", name_1: "BLUE", sport: sport.name, line_0: on ? game.last || state || "" : "walk into the waiting room", line_1: on ? l ? `Best: ${scorer(l)}, ${l.goals}` : "" : "press E at the golden desk" };
    for (const [k, t] of Object.entries(board)) once("b" + k, t, () => tell("board_" + k, "SetMessage", t));
}
Instance.OnModifyPlayerDamage(e => { if (!running()) return; const slot = x => x?.GetPlayerController?.()?.GetPlayerSlot?.(), a = people.get(slot(e.attacker)), v = people.get(slot(e.player)); if (a && a !== v && (playing(a) || v && playing(v) && a.team !== 3)) return { abort: true }; });        // knives are for the ball. A guard keeps his normal rights
