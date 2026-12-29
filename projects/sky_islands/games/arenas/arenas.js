// Arenas: ladder, cup, king of the hill, teams, all against all. Ten small arenas for the ladder and the cup, five big ones for one fight at a time while the others watch. Nobody dies in a fight: the last hit is a knockout. Places come from build_arenas.py and places.py.
import { Instance, Console, Entities, CSInputs, CSDamageTypes, CSDamageFlags, CSHitGroup, CustomCameraMode, CSMoveType } from "cs_script/point_script";

const GAME = "arenas", MAP = /*MAPDATA*/{};
const DEBUG = true;             // tab TEST, bots, dead players come back
const O = [0, 0, 0];            // middle of the island. The final map moves it
const GUNS = {                  // name on the screen: what everybody gets
    pistols: ["glock", "usp_silencer", "p250", "fiveseven", "tec9", "cz75a"], deagle: ["deagle"], rifles: ["ak47", "m4a1", "m4a1_silencer", "galilar", "famas"], awp: ["awp"], scout: ["ssg08"], smg: ["mp9", "mac10", "mp7", "ump45", "p90"], shotgun: ["nova", "xm1014", "mag7"], revolver: ["revolver"], knife: [],
}, NICE = { usp_silencer: "USP", m4a1_silencer: "M4A1-S", m4a1: "M4A4", ssg08: "SCOUT", galilar: "GALIL", cz75a: "CZ75", ak47: "AK-47", fiveseven: "FIVE-SEVEN", tec9: "TEC-9", xm1014: "XM1014", mag7: "MAG-7", ump45: "UMP-45", mac10: "MAC-10" };
const LADDER = new Set(["1 against 1", "2 against 2"]), CUP = "knockout cup", KING = "king of the hill", TEAMS = "team against team", ALL = "all against all", NEW = "new every round";
const PLAY = [["mode", "Mode", [...LADDER, CUP, KING, TEAMS, ALL]], ["place", "Big arena", [NEW, ...(MAP.big ?? []).map(b => b.name)]], ["guns", "Guns", [NEW, ...Object.keys(GUNS)]], ["rounds", "Rounds", ["3", "5", "7", "10", "until stop"], "5"], ["time", "Seconds per fight", ["20", "30", "45", "60"], "30"], ["safe", "Who is safe", ["first half", "all but the last", "first 5", "first 3", "only the winner"]], ["damage", "Damage for the others", ["none", "25", "50", "deadly"]]];
const ADV = [["hp", "Health", ["35", "100", "200", "300"], "100"], ["best", "Best of", ["1", "3", "5"]], ["cover", "Cover", [NEW, "wall", "corners", "pillars", "long wall", "none"]], ["head", "Only heads count", ["off", "on"]], ["heal", "Even fights after time", ["more health wins", "both go down"]], ["zoom", "Knife too", ["on", "off"]], ["count", "Countdown", ["3", "5"], "3"], ["wait", "Who has to wait", ["trains his aim", "watches"]]];
const MODS = [["moon", "MOON", "low gravity"], ["one", "ONE HIT", "every hit is enough"], ["vampire", "VAMPIRE", "your hits heal you"], ["camera", "FROM BEHIND", "you see yourself"]];
/*INCLUDE ../core.js*/
const COVERS = ["wall", "corners", "pillars", "long wall"], RISE = .7, SHOWN = 1.6;
const game = { phase: "off", round: 0, order: [], out: [], fights: [], big: undefined, gun: undefined, party: false }, up = MAP.covers.map(() => 0), shut = MAP.doors.map(() => 0), sent = {};       // up = how far each cover is out of the floor, shut = how far each wall between two arenas is up (0 to 1)
const mode = () => options.play.mode, need = () => Math.ceil(+options.adv.best / 2), isBig = f => f.big !== undefined, timeOf = f => seconds() * (isBig(f) ? 2 : 1), inside = (f, k) => f.sides[k].some(p => still(p) && p.out !== f), living = f => f.sides.map((_, k) => k).filter(k => inside(f, k));       // living = the sides that still have somebody in the fight
const running = () => game.phase !== "off", seconds = () => +options.play.time, health = () => options.mods.has("one") ? 1 : +options.adv.hp, fightOf = p => game.fights.find(f => !f.over && f.sides.some(s => s.includes(p))), sideOf = (f, p) => f.sides.findIndex(s => s.includes(p));
const still = p => p.pawn.IsValid() && alive(p) && !p.gone;

/** cuts the ladder into fights: rank 0 first. 2 against 2 needs a wide place, there are four. What does not fit waits */
function cut(order) {
    const wide = options.play.mode === "2 against 2" ? MAP.wide.map((_, i) => i) : [], used = new Set(), list = []; let i = 0;
    for (;;) {
        const left = order.length - i;
        if (left >= 4 && wide.length) { const w = wide.shift(), four = order.slice(i, i += 4); MAP.wide[w].forEach(c => used.add(c)); list.push({ wide: w, cells: MAP.wide[w], sides: [[four[0], four[3]], [four[1], four[2]]] }); continue; }
        const cell = MAP.cells.findIndex((_, k) => !used.has(k) && (!(options.play.mode === "2 against 2") || left < 4 || !wide.some(w => MAP.wide[w].includes(k)))); if (left < 2 || cell < 0) return { fights: list, bench: order.slice(i) };
        used.add(cell); list.push({ cells: [cell], sides: [[order[i]], [order[i + 1]]] }); i += 2;
    }
}
/** the new ladder: winners change with the losers of the arena above. Who waited comes in for the losers of the lowest arenas */
function ladder(fights, bench) {
    const out = [...(fights[0]?.won ?? [])]; fights.forEach((f, i) => { out.push(...(fights[i + 1]?.won ?? []), ...f.lost); });
    const rest = new Set(fights.flatMap(f => f.lost).slice(-bench.length || Infinity)); return [...out.filter(p => !rest.has(p)), ...bench, ...out.filter(p => rest.has(p))];
}
/** one fight on a big arena. "new every round": never the same one twice in a row */
function bigPlace() { const k = MAP.big.findIndex(b => b.name === options.play.place); return game.lastBig = k >= 0 ? k : pick(MAP.big.map((_, i) => i).filter(i => i !== game.lastBig)); }
/** who fights whom in this round, and who watches */
function plan(order) {
    const m = mode(), one = (sides, bench = []) => ({ fights: [{ big: bigPlace(), sides }], bench });
    if (m === ALL) return one(order.map(p => [p])); if (m === KING || m === CUP && order.length === 2) return one([[order[0]], [order[1]]], order.slice(2));
    if (m === TEAMS) { const t = [0, 1].map(k => order.filter(p => p.group === k)); for (const k of [0, 1]) while (t[k].length > t[1 - k].length + 1) { const p = t[k].pop(); p.group = 1 - k; t[1 - k].push(p); } return one(t); }        // somebody left: the teams stay even
    return cut(order);
}
/** a round is over: the new order. true = the game is over too */
function after() {
    const fs = game.fights, bench = game.bench.filter(still), n = +options.play.rounds, m = mode(), won = fs.flatMap(f => f.won), lost = fs.flatMap(f => f.lost);
    if (LADDER.has(m)) { game.order = ladder(fs, bench); return n && game.round >= n; }
    if (m === CUP) { game.out = [...lost, ...game.out]; game.order = [...bench, ...won]; return game.order.length < 2; }       // who had nobody to fight is the first one next time
    if (m === KING) { game.order = [...won, ...bench, ...lost]; return n && ((won[0]?.wins ?? 0) >= n || game.round >= Math.max(n, 2 * game.order.length)); }
    return n && game.round >= n;
}
const ranking = () => (LADDER.has(mode()) ? game.order : mode() === CUP ? [...game.order, ...game.out] : [...game.order].sort((a, b) => (b.wins ?? 0) - (a.wins ?? 0))).filter(still);
function placeOf(f, side, i) {
    if (isBig(f)) { const b = MAP.big[f.big], list = f.sides.length === 2 ? b.starts[side] : b.free, [x, y] = list[(f.sides.length === 2 ? i : side) % list.length]; return { at: [x + b.at[0], y + b.at[1], 4], yaw: f.sides.length === 2 ? side ? 270 : 90 : Math.round(Math.atan2(-y, -x) * 180 / Math.PI) }; }
    const n = f.sides[side].length, x = f.cells.reduce((s, c) => s + MAP.cells[c][0], 0) / f.cells.length + (n > 1 ? (i ? 80 : -80) : 0), y = MAP.cells[f.cells[0]][1]; return { at: [x, y + (side ? 1 : -1) * MAP.start, 4], yaw: side ? 270 : 90 };
}
const seat = i => { const list = game.big === undefined ? MAP.seats : MAP.big[game.big].seats; return list[((i % list.length) + list.length) % list.length]; };       // who watches a big fight stands on its gallery
// the range in the north: who waits in this round shoots at targets, one lane for each. The script looks along his eyes, so no bullet has to hit a thing
const lanes = [], trains = p => lanes.some(l => l?.p === p);
function toRange(p) {
    const r = MAP.range; if (!r || options.adv.wait !== "trains his aim" || trains(p)) return trains(p); let i = 0; while (lanes[i]) i++; if (i >= r.lanes.length) return false;
    lanes[i] = { p, i, hits: 0, shots: 0, began: now }; toSeat(p, 0); move(p, r.lanes[i], 90); const gun = game.gun ?? "deagle"; p.pawn.GiveNamedItem("weapon_" + gun, true); show("aim_" + i); newTarget(lanes[i]); return true;
}
function newTarget(l) { const r = MAP.range, x = r.lanes[l.i][0], old = l.at; do l.at = [x + random(-r.wide, r.wide), r.y, random(r.z[0], r.z[1])]; while (old && Math.hypot(l.at[0] - old[0], l.at[2] - old[2]) < 60); l.since = now; put("aim_" + l.i, l.at); }
function endLane(l) { if (!l || lanes[l.i] !== l) return; lanes[l.i] = undefined; show("aim_" + l.i, false); tell("aimtext_" + l.i, "SetMessage", ""); if (still(l.p)) { unarm(l.p); if (l.shots) hint(l.p, `Aim training: ${l.hits} of ${l.shots} shots hit`, 3); } }
const closeRange = () => { for (const l of [...lanes]) endLane(l); };
let rulesAt = 0; function runRange() { if (running() && now > rulesAt) { rulesAt = now + 1; rules(true); }        // in the hub Hide and run switches friendly fire off when it ends
    for (const l of [...lanes]) if (l) { if (!still(l.p) || !near(l.p)) { endLane(l); continue; } const s = MAP.range.lanes[l.i]; if (Math.abs(l.p.at[0] - s[0]) > 70 || Math.abs(l.p.at[1] - s[1]) > 100) move(l.p, s, 90); if (now - l.since > 4) newTarget(l); } }
Instance.OnGunFire(({ weapon }) => safely("range", () => {
    const l = lanes.find(l => l && l.p.slot === weapon.GetOwner()?.GetPlayerController()?.GetPlayerSlot()); if (!l) return; weapon.SetClipAmmo(Math.max(2, weapon.GetData().GetMaxClipAmmo())); l.shots++; if (aimOff(l.p, l.at, 2000) > MAP.range.size + 1) { tell("aimtext_" + l.i, "SetMessage", `${l.hits} / ${l.shots}`); return; }
    l.hits++; tell("aimtext_" + l.i, "SetMessage", `${l.hits} / ${l.shots}`); effect("spark", 6, l.at, .4); sound("click", l.p.at); newTarget(l);
}));
function unarm(p) { if (p.pawn.IsValid()) p.pawn.DestroyWeapons(); }
function arm(p) { unarm(p); if (game.gun) p.pawn.GiveNamedItem("weapon_" + game.gun, true); if (!game.gun || options.adv.zoom === "on") p.pawn.GiveNamedItem("weapon_knife", !game.gun); }
function toSeat(p, i, keep) { unarm(p); p.pawn.SetMaxHealth(100); p.pawn.SetHealth(keep ? 1 : 100); const s = seat(i); move(p, s.slice(0, 3), s[3]); css(p, "duel", "Off", !keep); css(p, "friendbox", "Off"); }       // keep = his team still fights, he goes on watching the bars
const rules = on => { for (const [k, v] of Object.entries({ mp_friendlyfire: on, ff_damage_reduction_bullets: on ? 1 : .1, ff_damage_reduction_other: on ? 1 : .25, mp_autokick: false })) safely("rule " + k, () => Console.SetConvar(k, v)); };

function start(p) {
    if (running()) return hint(p, "Stop the game first"); const all = lobbyList(), t = all.filter(q => q.team === 2), list = t.length > 1 ? t : all;
    if (list.length < 2) return hint(p, single() ? "A duel needs two players" : "Two players must stand in the waiting room", 4); game.order = mixed(list); game.out = []; game.round = 0; game.party = false; forget("party"); rules(true); game.order.forEach((q, i) => { q.wins = 0; q.group = i % 2; }); prepare();
}
/** a player to his start, without a gun, full health */
function ready(f, p, side, i) { const q = placeOf(f, side, i); p.out = undefined; p.old = undefined; p.start = q.at; move(p, q.at, q.yaw); unarm(p); p.pawn.SetMaxHealth(Math.max(100, health())); p.pawn.SetHealth(health()); camera(p, options.mods.has("camera") ? 1 : 0); }
const whereName = f => isBig(f) ? MAP.big[f.big].name : f.no === 1 && LADDER.has(mode()) ? "TOP ARENA" : `ARENA ${f.no}`;
function prepare() {
    game.order = game.order.filter(still); if (game.order.length < 2) return finish(); game.round++; const { fights, bench } = plan(game.order); game.fights = fights; game.bench = bench; game.big = fights[0].big; game.phase = "count"; game.at = now + +options.adv.count; game.said = undefined;
    const kind = options.play.guns === NEW ? pick(Object.keys(GUNS).filter(k => k !== game.kind)) : options.play.guns; game.kind = kind; game.gun = GUNS[kind].length ? pick(GUNS[kind]) : undefined;
    if (game.big !== undefined) game.want = -1; else { const c = options.adv.cover === NEW ? pick(COVERS.filter(k => k !== game.cover)) : options.adv.cover; game.cover = c; game.want = COVERS.indexOf(c); }
    fights.forEach((f, k) => { f.no = k + 1; f.points = f.sides.map(() => 0); f.sides.forEach((s, side) => s.forEach((p, i) => { ready(f, p, side, i);
        const foes = f.sides.flatMap((x, n) => n === side ? [] : x), against = f.sides.length > 2 ? "EVERYBODY" : foes.length > 2 ? `${foes.length} ENEMIES` : foes.map(x => x.name).join(" + "), mates = s.filter(x => x !== p); say(p, "foe", against); say(p, "mine", mates.length > 1 ? `you + ${mates.length}` : mates.length ? "you + " + mates[0].name : "you"); css(p, "duel", "Off", false); big(p, "VS " + against, `${whereName(f)}  -  ${gunName()}`, 2); })); });
    closeRange(); bench.forEach((p, i) => { const train = game.big === undefined && toRange(p) || mode() === KING && toRange(p); if (!train) toSeat(p, i); hint(p, train ? "Aim training until your next fight: hit the red targets" : mode() === KING ? "Watch: the winner stays, then it is the next one's turn" : mode() === CUP ? game.big === undefined ? "Nobody left for you: you are in the next round" : "The final" : "You wait this round, the next one is yours", 4); });
    game.out.forEach((p, i) => { if (still(p) && (game.big !== undefined || !toRange(p))) toSeat(p, bench.length + i); });        // out of the cup: the range. The final: everybody sees it
    sound("round");
}
const gunName = () => game.gun ? NICE[game.gun] ?? game.gun.toUpperCase() : "KNIFE";
function begin() { game.phase = "fight"; for (const f of game.fights) { f.ends = now + timeOf(f); for (const p of f.sides.flat()) if (still(p)) arm(p); } big(undefined, "FIGHT", gunName(), .8); sound("go"); lights([255, 226, 150], 1.6); later(.5, () => lights([255, 236, 200], 1)); }
/** one side has won. force = the whole fight, also when it is best of 3 */
function decide(f, side, why, force) {
    if (f.over || f.hold && !force) return; f.points[side]++; if (!force && f.sides.length === 2 && f.points[side] < need() && f.sides.every(s => s.some(still))) return again(f, side, why);
    f.over = true; f.hold = undefined; f.won = f.sides[side].filter(still); f.lost = f.sides.flatMap((s, k) => k === side ? [] : s).filter(still); const steps = LADDER.has(mode()), last = f.no === game.fights.length;
    for (const p of f.won) { p.wins = (p.wins ?? 0) + 1; result(p, true, steps && f.no === 1 ? "YOU HOLD THE TOP" : f.sides.length > 2 ? "LAST ONE STANDING" : "YOU WIN", steps && f.no > 1 ? `up to arena ${f.no - 1}` : why); unarm(p); effect("spark", 6, add(p.at, [0, 0, 60]), 1); }
    for (const p of f.lost) { if (f.sides.length < 3 || p.out !== f) result(p, false, "YOU LOSE", steps && !last ? `down to arena ${f.no + 1}` : mode() === CUP ? "out of the cup" : why); unarm(p); }
    if (f.won.length) sound("win1", f.won[0].at); const round = game.round; later(1.4, () => { if (game.round === round && running()) for (const p of f.sides.flat()) if (still(p) && !(game.big === undefined && game.fights.some(q => !q.over) && toRange(p))) toSeat(p, game.order.indexOf(p)); });
}
/** same health at the end and the menu says "both go down": two losers */
function nobody(f) { f.over = true; f.won = []; f.lost = f.sides.flat().filter(still); for (const p of f.lost) { result(p, false, "NOBODY WINS", "same health"); unarm(p); } const round = game.round; later(1.4, () => { if (game.round === round && running()) for (const p of f.lost) if (still(p) && !(game.big === undefined && game.fights.some(q => !q.over) && toRange(p))) toSeat(p, game.order.indexOf(p)); }); }
/** best of 3 or 5: a point, then the same two sides once more */
function again(f, side, why) {
    f.hold = "break"; f.sides.forEach((s, k) => s.forEach(p => { if (still(p)) { result(p, k === side, `${f.points[k]} : ${f.points[1 - k]}`, why); unarm(p); } })); for (const p of f.sides[side]) if (still(p)) { sound("win1", p.at); break; }
    later(1.5, () => { if (f.over || !game.fights.includes(f)) return; f.sides.forEach((s, k) => s.forEach((p, i) => { if (still(p)) ready(f, p, k, i); })); f.hold = "ready"; f.at = now + 2; });
}
function knock(f, p, why = "knockout") {       // out, but alive
    if (f.over || f.hold || p.out === f) return; p.out = f; p.pawn.SetHealth(1); unarm(p); sound("knock", p.at); effect("spark", 6, add(p.at, [0, 0, 50]), 1); const left = living(f);
    if (left.length < 2) return decide(f, left[0] ?? sideOf(f, p), why); result(p, false, "KNOCKED OUT", f.sides.length > 2 ? `${left.length} are left` : "your team still fights"); later(.6, () => { if (!f.over && !f.hold && p.out === f && still(p)) toSeat(p, game.order.indexOf(p), true); });
}
const power = (f, side) => f.sides[side].reduce((s, p) => s + (still(p) && p.out !== f ? p.pawn.GetHealth() : 0), 0);
const pin = f => { for (const p of f.sides.flat()) if (still(p) && p.start && Math.hypot(p.at[0] - p.start[0], p.at[1] - p.start[1]) > 3) p.pawn.Teleport({ position: V(...add(O, p.start)), velocity: V(0, 0, 0) }); };
function runGame() {
    if (game.phase === "count") {
        const left = Math.ceil(game.at - now); game.fights.forEach(pin);
        if (left !== game.said) { game.said = left; if (left > 0 && left < 3) { big(undefined, String(left), gunName(), .7); sound("beep"); } } if (now >= game.at) begin();
    } else if (game.phase === "fight") {
        for (const f of game.fights) if (!f.over) {
            if (f.hold) { if (f.hold === "ready") { pin(f); if (now >= f.at) { f.hold = undefined; f.ends = now + timeOf(f); for (const p of f.sides.flat()) if (still(p)) { arm(p); big(p, "FIGHT", gunName(), .8); } } } continue; }
            if (isBig(f)) for (const p of f.sides.flat()) if (!f.over && !f.hold && still(p) && p.out !== f && p.at[2] < -60) knock(f, p, "fell down"); if (f.over || f.hold) continue;
            const left = living(f); if (left.length < 2) { decide(f, left[0] ?? 0, "nobody left"); continue; }
            if (now >= f.ends) { const best = left.reduce((a, k) => power(f, k) > power(f, a) ? k : a, left[0]), even = left.filter(k => power(f, k) === power(f, best)).length > 1; if (even && f.sides.length === 2 && options.adv.heal === "both go down") nobody(f); else decide(f, best, even ? "same health: the higher rank stays" : "more health"); }
        }
        if (game.fights.every(f => f.over)) { game.phase = "pause"; for (const f of game.fights) { f.won = f.won.filter(still); f.lost = f.lost.filter(still); } const over = after(); later(2.6, () => over ? finish() : prepare()); }
    }
}
function safeCount(n) { return ({ "first half": Math.ceil(n / 2), "all but the last": n - 1, "first 5": 5, "first 3": 3, "only the winner": 1 })[options.play.safe]; }
function finish() {
    const list = ranking(), rounds = game.round, m = mode(); close(); if (!list.length) return; const safe = clamp(safeCount(list.length), 1, list.length), d = DAMAGES[options.play.damage]; game.party = true; game.last = list.map(p => p.name); toPodium(list, safe); celebrate(list[0], m === CUP ? "wins the cup" : `wins the arenas after ${rounds} rounds`);
    list.forEach((p, i) => { if (i) result(p, i < safe, `PLACE ${i + 1}`, i < safe ? "safe" : d ? "not safe" : "", 4); }); if (d) later(4.6, () => { for (const p of list.slice(safe)) if (alive(p)) hurt(p, d); }, "party"); later(5, () => { game.party = false; lights([255, 236, 200], 1); }, "party");
}
function close() {        // everything back, from every phase
    forget("game"); closeRange(); game.big = undefined; for (const p of people.values()) { p.out = p.start = p.old = undefined; css(p, "duel", "Off"); css(p, "friendbox", "Off"); } if (running()) [...game.order, ...game.out].forEach((p, i) => { if (still(p)) { toSeat(p, i); camera(p, 0); } }); game.phase = "off"; game.fights = []; game.bench = []; game.want = -1; rules(false);
}
function stop() { if (running()) { close(); big(undefined, "STOPPED", "", 1.2); } }

// who may hurt whom. A fighter only hits his own enemy, prisoners never hit each other outside. Guards keep their normal rights
Instance.OnModifyPlayerDamage(e => {
    if (!running()) return; const slot = x => x?.GetPlayerController?.()?.GetPlayerSlot?.(), v = people.get(slot(e.player)), a = people.get(slot(e.attacker)); if (!v || !a || v === a) return; if (trains(a) || trains(v)) return { abort: true }; const f = fightOf(a), g = fightOf(v);
    if (!f && !g) return v.team === a.team ? { abort: true } : undefined; if (!f && a.team === 3 && v.team === 2) return;
    if (game.phase !== "fight" || f !== g || f.hold || a.out === f || v.out === f || sideOf(f, a) === sideOf(f, v)) return { abort: true }; if (options.adv.head === "on" && e.hitGroup !== CSHitGroup.HEAD && game.gun) return { abort: true };
    const hp = v.pawn.GetHealth(), d = Math.min(hp, e.damage); if (options.mods.has("vampire")) a.pawn.SetHealth(Math.min(health(), a.pawn.GetHealth() + Math.ceil(d / 2)));
    if (options.mods.has("one") || Math.round(e.damage) >= hp) { Instance.QueueAfterThinks(() => safely("knock", () => { if (running() && !f.over && v.out !== f && still(v)) knock(f, v); })); return { abort: true }; }
    return { damageFlags: e.damageFlags | CSDamageFlags.IGNORE_ARMOR };
});
Instance.OnWeaponDrop(({ weapon, dropper }) => { const p = people.get(dropper?.GetPlayerController?.()?.GetPlayerSlot()); if (p && fightOf(p)) later(.1, () => { if (weapon.IsValid() && !weapon.GetOwner()) weapon.Remove(); }, "effect"); });       // no gun leaves the arena

// cover comes out of the floor, walls between two arenas go down
function glide(list, k, want, dt, name, low) { const to = clamp(list[k] + clamp(want - list[k], -dt / RISE, dt / RISE), 0, 1); if (to === list[k] && sent[name] !== undefined) return; list[k] = to; const z = low * (1 - to) ** 2; if (sent[name] !== z) { sent[name] = z; put(name, [0, 0, z]); } }
function runFloor(dt) { const want = running() ? game.want ?? -1 : (Math.floor(now / 10) + (game.show ?? 0)) % (MAP.covers.length + 1) - 1;       // nobody plays: a little show
    MAP.covers.forEach((h, i) => glide(up, i, i === want ? 1 : 0, dt, "cover_" + i, -h)); MAP.doors.forEach((h, i) => glide(shut, i, game.fights.some(f => f.wide === i) ? 0 : 1, dt, "door_" + i, -h)); }
function boardLines() {
    if (!running()) return game.last?.length ? ["LAST GAME", ...game.last.slice(0, MAP.lines - 1).map((n, i) => `${i + 1}   ${n}`)] : ["ARENAS", "go into the waiting room", "press E at the desk"]; const f = game.fights[0], n = +options.play.rounds;
    const head = `ROUND ${game.round}${n && mode() !== CUP && mode() !== KING ? " OF " + n : ""}   ${gunName()}`, team = s => s.length > 2 ? `${s.length} players` : s.map(p => p.name.slice(0, 10)).join(" + ");
    if (f && !isBig(f)) return [head, ...game.fights.slice(0, MAP.lines - 1).map((f, i) => `${i + 1}   ${f.sides.map(s => (f.over && f.won.some(p => s.includes(p)) ? "> " : "") + team(s)).join("  vs  ")}`)];
    return [head, f ? whereName(f) : "", f?.sides.length === 2 ? f.sides.map(team).join("  vs  ") : `${game.order.length} against each other`, ...ranking().slice(0, MAP.lines - 3).map(p => `${p.wins ?? 0}   ${p.name}`)];
}
function runScreens() {
    if (now < (game.screenAt ?? 0)) return; game.screenAt = now + .2;
    for (const f of game.fights) { const left = Math.max(0, Math.ceil(game.phase === "fight" && !f.hold && f.ends ? f.ends - now : timeOf(f))), alone = f.sides.length > 2, full = health(), live = living(f), score = need() > 1 && !alone; if (!f.over) f.sides.forEach((s, k) => {
        const m = power(f, k), e = alone ? live.filter(x => x !== k).length : power(f, 1 - k), mine = m / (full * s.length), theirs = alone ? e / (f.sides.length - 1) : e / (full * f.sides[1 - k].length);
        for (const p of s) if (still(p)) {
            say(p, "clock", String(left)); say(p, "arena", whereName(f) + (score ? `   ${f.points[k]} : ${f.points[1 - k]}` : "")); say(p, "myhp", String(Math.max(0, m))); say(p, "foehp", alone ? `${e} LEFT` : String(Math.max(0, e))); for (let i = 0; i < MAP.bars; i++) { css(p, "me" + i, "On", mine > i / MAP.bars); css(p, "fo" + i, "On", theirs > i / MAP.bars); }
            const friend = s.length > 1 && p.out !== f && game.phase === "fight" ? s.find(q => q !== p && still(q) && q.out !== f && aimOff(p, add(q.at, [0, 0, 42]), 1500) < 30) : undefined; if (friend) say(p, "friend", "FRIEND  " + friend.name); css(p, "friendbox", "Off", !friend); } }); }        // everybody looks the same, so the name says who is in his own team
    const lines = boardLines(); for (let i = 0; i < MAP.lines; i++) { const t = lines[i] ?? "", k = "line" + i; if (sent[k] !== t) { sent[k] = t; for (const s of [0, 1]) tell(`board_${s}_${i}`, "SetMessage", t); } }
}
function runPlayers(dt) {
    if (game.phase === "fight") for (const f of game.fights) if (!f.over && !f.hold) for (const p of f.sides.flat()) if (still(p) && p.out !== f) {
        const b = isBig(f) ? MAP.big[f.big] : {}; if (b.moon || options.mods.has("moon")) moon(p, dt); if (!b.ice) continue;
        const v = p.pawn.GetAbsVelocity(); if (grounded(p) && p.old) { const k = 1 - Math.exp(-2.6 * dt), x = p.old.x + (v.x - p.old.x) * k, y = p.old.y + (v.y - p.old.y) * k; p.pawn.Move({ velocity: V(x, y, v.z) }); p.old = { x, y }; } else p.old = { x: v.x, y: v.y };        // the same ice as the soap in Wipeout
    }
    for (const p of players) if (p.alive && p.at[2] < MAP.low && near(p)) { const s = seat(p.slot); move(p, s.slice(0, 3), s[3]); }
}
const game_ = {
    near: p => p.at[0] > -3750 && p.at[0] < 1300 && Math.abs(p.at[1]) < 1890 && p.at[2] > -2600 && p.at[2] < 900,
    help: ["Stand in the waiting room, then somebody starts the game at the desk.", "Nobody dies: the last hit is a knockout. Everybody has the same gun.", "Ladder: win and go one arena up, lose and go one down.", "Cup: lose and you are out. King of the hill: the winner stays.", "Big arenas: falling down is a knockout too. The others watch.", "Nobody to fight in this round? Shoot at the targets of the range until it is your turn."],
    about: () => lobbyNames() + (LADDER.has(mode()) ? "Up to 20 fight at the same time." : mode() === CUP ? "Lose once and you are out. The final is in a big arena." : mode() === KING ? "The winner stays. Rounds = so many wins end the game." : "Everybody fights in one big arena. Most wins is the best."), locked: key => running() && ["mode", "safe", "best"].includes(key), changed: () => {}, start, stop,
    abort: () => { lanes.fill(undefined); game.phase = "off"; game.party = false; game.big = undefined; game.out = []; game.fights = []; game.bench = []; game.want = -1; for (const p of people.values()) p.out = p.start = p.old = undefined; rules(false); }, tick: { game: runGame, floor: runFloor, players: runPlayers, screens: runScreens, range: runRange },
    reset: () => { for (let i = 0; i < (MAP.range?.lanes.length ?? 0); i++) show("aim_" + i, !!lanes[i]); for (const k of Object.keys(sent)) delete sent[k]; if (!game.party) lights([255, 236, 200], 1); }, spawned: p => { p.out = p.start = p.old = undefined; game.order = game.order.filter(q => q !== p); game.out = game.out.filter(q => q !== p); }, left: p => { endLane(lanes.find(l => l?.p === p)); p.gone = true; game.order = game.order.filter(q => q !== p); game.out = game.out.filter(q => q !== p); },
    tests: { win: p => { const f = fightOf(p); if (f && game.phase === "fight") decide(f, sideOf(f, p), "test", true); else hint(p, "Only in a fight"); }, all: () => { if (game.phase === "fight") for (const f of game.fights) decide(f, random(0, f.sides.length - 1), "test", true); }, cover: () => { if (running()) game.want = ((game.want ?? -1) + 1) % MAP.covers.length; else game.show = (game.show ?? 0) + 1; }, seat: p => toSeat(p, random(0, 40)), room: p => toLobby(p, random(0, 31)), walk: p => { if (running()) return hint(p, "Stop the game first"); const b = MAP.big[game.walk = ((game.walk ?? -1) + 1) % MAP.big.length], q = b.starts[0][0]; move(p, [q[0] + b.at[0], q[1] + b.at[1], 4], 90); big(p, b.name, "", 2); } },
};
run();
