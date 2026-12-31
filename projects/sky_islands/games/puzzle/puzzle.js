// Crystal workshop: team against team, like Overcooked. Orders come in: fetch crystals, cut or melt them, set them into a golden frame, bring it to the altar. Both teams get the same orders. Places come from build_puzzle.py.
import { Instance, Console, Entities, CSInputs, CSDamageTypes, CSDamageFlags, CustomCameraMode, CSMoveType } from "cs_script/point_script";

const GAME = "puzzle", MAP = /*MAPDATA*/{};
const DEBUG = true;             // tab TEST, bots, dead players come back
const O = [0, 0, 0];            // middle of the workshop. The final map moves it
const PLAY = [["size", "Teams", ["auto", "1 v 1", "2 v 2", "3 v 3", "4 v 4"]], ["speed", "Difficulty", ["easy", "normal", "hard", "insane"], "normal"], ["time", "Time", ["3 min", "5 min", "8 min"], "5 min"], ["damage", "Losers: damage", ["none", "25", "50", "deadly"]]];
const ADV = [["gates", "Gates", ["by difficulty", "on", "off"]], ["burn", "Things burn", ["on", "off"]], ["lost", "Order too late", ["-10 points", "nothing"]], ["count", "Countdown", ["4", "6"]]];
const MODS = [["knows", "ONE KNOWS", "only one of each team sees the orders"], ["swap", "CRATES MOVE", "the crystals change places"], ["hot", "HOT FIRE", "melts fast, burns fast"], ["rush", "RUSH HOUR", "orders come much faster"]];
/*INCLUDE ../core.js*/
const WHITE = [255, 250, 235], game = { phase: "off", list: [], sides: [], orders: [] }, sent = {};
const running = () => game.phase !== "off", playing = p => game.list.includes(p), still = p => p.pawn?.IsValid() && alive(p) && !p.gone, active = s => game.list.filter(p => !p.out && still(p) && (s === undefined || p.side === s));
const once = (key, value, action) => { if (sent[key] !== value) { sent[key] = value; action(); } }, forgetSent = () => { for (const k of Object.keys(sent)) delete sent[k]; }, visible = (name, on) => once("v" + name, !!on, () => show(name, !!on));
const glide = (name, at, jump, yaw = 0) => once("p" + name, [...at, yaw].map(x => x.toFixed(1)).join(), () => { const o = { position: V(...add(O, at)), angles: { pitch: 0, yaw, roll: 0 } }; for (const e of named(name)) jump ? e.Teleport(o) : e.Move(o); });
// n = [fewest, most] parts of an order, ways = raw, cut, melted, long = seconds for one order, every = seconds between two for one player, cut and melt = seconds, burn = seconds until it is coal
const LEVEL = { easy: { n: [2, 2], ways: [0, 1, 1], long: 100, every: 34, cut: 1.2, melt: 5, burn: 25 }, normal: { n: [2, 3], ways: [0, 1, 1, 2, 2], long: 90, every: 34, cut: 1.6, melt: 6, burn: 16 }, hard: { n: [3, 3], ways: [1, 1, 2, 2], long: 85, every: 36, cut: 2, melt: 7, burn: 11, gates: true }, insane: { n: [3, 4], ways: [1, 2], long: 85, every: 36, cut: 2.4, melt: 8, burn: 8, gates: true } };
const COLORS = ["RUBY", "SAPPHIRE", "EMERALD", "TOPAZ"], WAYS = ["RAW", "CUT", "MELTED", "BURNT"], RAW = 0, CUT = 1, MELTED = 2, COAL = 3, MOST = 4, QUEUE = 4, FRAMES = 4, SIDES = ["RED", "BLUE"], SHAPES = ["raw", "cut", "orb"], SWAP = 25;
const level = () => { const l = LEVEL[options.play.speed], hot = options.mods.has("hot"); return hot ? { ...l, melt: l.melt * .6, burn: l.burn * .5 } : l; }, gatesOn = () => options.adv.gates === "on" || options.adv.gates !== "off" && !!level().gates, points = n => 10 * n;
const stations = MAP.stations.map((s, id) => ({ ...s, id, item: undefined, t: 0 })), sideStations = s => stations.filter(q => q.side === s);
const part = (c, w = RAW) => ({ c, w }), isFrame = i => !!i?.parts, code = i => i.c * 4 + i.w, recipe = l => l.map(code).sort((a, b) => a - b).join(), nameOf = i => isFrame(i) ? i.parts.length ? "THE FRAME" : "AN EMPTY FRAME" : i.w === COAL ? "COAL" : `${WAYS[i.w]} ${COLORS[i.c]}`;
const itemsOf = s => [...sideStations(s).map(q => q.item), ...active(s).map(p => p.item)].filter(Boolean), colorOf = s => s.kind === "crate" ? game.places?.[s.slot] ?? s.slot : 0;

// ---------------------------------------------------------------- hands. what E does here now -> [text, action] or [text] when it does nothing
function deed(p, s) {
    const h = p.item, i = s.item, give = x => () => { p.item = x; sound("take", p.at); }, room = isFrame(h) && h.parts.length < MOST, into = (x, after) => [`ADD ${nameOf(x)}`, () => { h.parts.push(x); after?.(); sound("set", p.at); }], lay = () => { s.item = h; s.t = 0; p.item = undefined; sound("put", p.at); }, empty = () => { s.item = undefined; s.t = 0; };
    if (s.kind === "crate") { const x = part(colorOf(s)); if (h && !isFrame(h)) return h.w === RAW ? ["PUT IT BACK", give(undefined)] : ["YOUR HANDS ARE FULL"]; if (h && !room) return ["THE FRAME IS FULL"]; if (itemsOf(p.side).flatMap(q => q.parts ?? [q]).filter(q => q.c === x.c).length >= MAP.pool) return ["TOO MANY OF THESE LIE AROUND"]; return h ? into(x) : [`TAKE ${nameOf(x)}`, give(x)]; }
    if (s.kind === "frames") return h ? isFrame(h) && !h.parts.length ? ["PUT IT BACK", give(undefined)] : ["YOUR HANDS ARE FULL"] : itemsOf(p.side).filter(isFrame).length >= FRAMES ? [`ONLY ${FRAMES} FRAMES FOR EACH TEAM`] : ["TAKE A FRAME", give({ parts: [] })];
    if (s.kind === "trash") return h ? [isFrame(h) && h.parts.length ? "EMPTY THE FRAME" : `THROW AWAY ${nameOf(h)}`, () => { if (isFrame(h) && h.parts.length) h.parts = []; else p.item = undefined; sound("trash", p.at); }] : ["NOTHING TO THROW AWAY"];
    if (s.kind === "altar") return isFrame(h) && h.parts.length ? ["DELIVER", () => deliver(p, s)] : ["BRING A FILLED FRAME"];
    if (s.kind === "cut" || s.kind === "fire") {
        const done = s.kind === "cut" ? CUT : MELTED; if (!i) return !h ? [s.kind === "cut" ? "CUTTER: BRING A RAW CRYSTAL" : "FURNACE: BRING A RAW CRYSTAL"] : isFrame(h) || h.w !== RAW ? ["ONLY RAW CRYSTALS"] : [s.kind === "cut" ? "PUT IT ON THE CUTTER" : "PUT IT INTO THE FURNACE", lay];
        if (i.w === RAW) return s.kind === "fire" ? ["IT IS MELTING"] : h ? ["YOUR HANDS ARE FULL"] : ["HOLD E: CUT", () => {}, true]; if (i.w === done && room) return into(i, empty); return h ? ["YOUR HANDS ARE FULL"] : [`TAKE ${nameOf(i)}`, () => { p.item = i; empty(); sound("take", p.at); }];
    }
    if (!h) return i ? [`TAKE ${nameOf(i)}`, () => { p.item = i; empty(); sound("take", p.at); }] : ["AN EMPTY TABLE"]; if (!i) return [`PUT DOWN ${nameOf(h)}`, lay];
    if (isFrame(h) && !isFrame(i) && i.w !== COAL) return room ? into(i, empty) : ["THE FRAME IS FULL"]; if (isFrame(i) && !isFrame(h) && h.w !== COAL) return i.parts.length < MOST ? [`ADD ${nameOf(h)}`, () => { i.parts.push(h); p.item = undefined; sound("set", p.at); }] : ["THE FRAME IS FULL"]; return ["THE TABLE IS FULL"];
}
function aimed(p) { let best, off = 46; for (const s of stations) if (s.side === p.side && Math.hypot(s.x - p.at[0], s.y - p.at[1]) < 125) { const o = aimOff(p, [s.x, s.y, 50], 150); if (o < off) { off = o; best = s; } } return best; }
function deliver(p, s) {
    const t = game.sides[p.side], want = recipe(p.item.parts), k = t.queue.findIndex(o => recipe(o.parts) === want); if (k < 0) { result(p, false, "NOBODY ORDERED THIS", "look at the orders, empty it at the bin", 1.8); return sound("wrong", p.at); }
    const [o] = t.queue.splice(k, 1), n = o.parts.length, tip = Math.ceil(points(n) * .5 * clamp((o.end - now) / o.long, 0, 1)), all = Math.round((points(n) + tip) * t.bonus); t.score += all; t.made++; p.made++; p.item = undefined; sound("deliver", p.at); effect("spark", 6, [s.x, s.y, 80], .4); for (const q of active(p.side)) result(q, true, `+${all}`, `${p.name.slice(0, 14)} delivered`, 1.2);
}
function runHands(dt) {
    for (const p of active()) {
        const s = game.phase === "run" && !p.menu ? aimed(p) : undefined, d = s && deed(p, s); p.act = d ? (d[1] && !d[2] ? "E: " : "") + d[0] : ""; if (!d || p.bot) continue;
        if (d[2]) { if (holdKey(p)) { s.t += dt; if (now > (s.noise ?? 0)) { s.noise = now + .28; sound("cut", p.at); effect("spark", 6, [s.x, s.y, 62], .2); } if (s.t >= level().cut) { s.item.w = CUT; s.t = 0; sound("ready", p.at); } } }
        else if (d[1] && useKey(p)) d[1]();
    }
}
// ---------------------------------------------------------------- furnaces, orders, gates, crates
function newOrder() { const l = level(), n = random(...l.n), parts = Array.from({ length: n }, () => part(random(0, 3), pick(l.ways))); return { parts }; }
function runWork(dt) {
    if (game.phase !== "run") return; const l = level();
    for (const s of stations) if (s.kind === "fire" && s.item && s.item.w !== COAL) { s.t += dt; if (s.item.w === RAW && s.t >= l.melt) { s.item.w = MELTED; sound("ready", [s.x, s.y, 60]); } else if (s.item.w === MELTED && options.adv.burn === "on" && s.t >= l.melt + l.burn) { s.item.w = COAL; sound("wrong", [s.x, s.y, 60]); effect("spark", 6, [s.x, s.y, 60], .5); } }
    game.sides.forEach((t, side) => {
        const n = active(side).length; if (!n) return; for (const o of t.queue.filter(o => now > o.end)) { t.queue.splice(t.queue.indexOf(o), 1); t.missed++; if (options.adv.lost !== "nothing") t.score = Math.max(0, t.score - 10); for (const p of active(side)) result(p, false, "TOO LATE", options.adv.lost !== "nothing" ? "-10" : "", 1.2); }
        if (t.queue.length < QUEUE && (now >= t.nextAt || !t.queue.length)) { const o = game.orders[t.next] ??= newOrder(); t.next++; t.queue.push({ parts: o.parts, long: l.long, end: now + l.long }); t.nextAt = now + l.every / (options.mods.has("rush") ? 2 : 1) / Math.max(1, game.most) ** .8; for (const p of active(side)) sound("order", p.at); }
    });
    if (options.mods.has("swap") && now >= game.swapAt) { game.swapAt = now + SWAP; let q; do q = mixed([0, 1, 2, 3]); while (q.every((c, k) => c === game.places[k])); game.places = q; big(active(), "", "the crystals have moved", 1.2); }
    if (gatesOn() && now >= game.gateAt) { game.gateAt = now + 20; game.open = 1 - game.open; sound("gate"); } if (now >= game.end) finish();
}
/** one of two ways around the tables is closed. A gate never closes on somebody: it waits until he is gone */
function runGates() { const on = gatesOn() && running(); for (const g of MAP.gates) { const want = on && game.open !== g.way, someone = players.some(p => p.alive && Math.abs(p.at[0] - g.x) < g.hx + 20 && Math.abs(p.at[1] - g.y) < g.hy + 20); if (!want) g.shut = false; else if (!someone) g.shut = true; visible(g.n, g.shut); } }

// ---------------------------------------------------------------- what one sees. Every shape has a name, a thing takes a free one
let taken = {}; const shape = kind => { const n = taken[kind] ?? 0; taken[kind] = n + 1; return n < (MAP.shapes[kind] ?? 0) ? `${kind}_${n}` : undefined; };
function lay(kind, at, yaw) { const n = shape(kind); if (!n) return; const far = !sent["at" + n] || Math.hypot(...at.map((x, i) => x - sent["at" + n][i])) > 60; sent["at" + n] = at; glide(n, at, far, yaw); visible(n, true); }
function draw(i, at, yaw = 0) {
    if (isFrame(i)) { lay("frame", at, yaw); i.parts.forEach((q, k) => { const a = (yaw + 45 + 90 * k) * Math.PI / 180; lay(SHAPES[q.w] + q.c, add(at, [11 * Math.cos(a), 11 * Math.sin(a), 5]), yaw); }); } else lay(i.w === COAL ? "coal" : SHAPES[i.w] + i.c, at, yaw);
}
function runLook() {
    taken = {}; if (running()) { for (const s of stations) if (s.item) draw(s.item, [s.x, s.y, s.kind === "fire" ? 62 : 52], (now * 40) % 360); for (const p of active()) if (p.item) { const e = p.pawn.GetEyeAngles(), y = e.yaw * Math.PI / 180; draw(p.item, add(p.at, [56 * Math.cos(y), 56 * Math.sin(y), 30]), e.yaw); } }
    for (const [kind, n] of Object.entries(MAP.shapes)) for (let k = taken[kind] ?? 0; k < n; k++) { visible(`${kind}_${k}`, false); sent[`at${kind}_${k}`] = undefined; }
    for (const s of stations) { if (s.kind === "crate") for (let c = 0; c < 4; c++) visible(`bowl_${s.id}_${c}`, colorOf(s) === c); if (s.kind === "cut" || s.kind === "fire") { const l = level(), i = running() ? s.item : undefined, text = !i ? "" : s.kind === "cut" ? i.w === RAW ? `${Math.floor(s.t / l.cut * 10) * 10} %` : "READY" : i.w === RAW ? `${Math.ceil(l.melt - s.t)}` : i.w === COAL ? "BURNT" : options.adv.burn === "on" && s.t > l.melt + l.burn - 5 ? "BURNS!" : "READY"; once("w" + s.id, text, () => tell("work_" + s.id, "SetMessage", text)); if (s.kind === "fire") visible("flame_" + s.id, !!i && i.w !== COAL); } }
}
const clock = s => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, "0")}`;
function runScreens() {
    if (now < (game.screenAt ?? 0)) return; game.screenAt = now + .1; const on = running(), left = game.phase === "run" ? Math.max(0, game.end - now) : game.long ?? 0;
    for (const p of players) if (near(p)) {
        const own = on && playing(p) && !p.out, t = own ? game.sides[p.side] : undefined, sees = own && (!options.mods.has("knows") || game.knows[p.side] === p || !active(p.side).includes(game.knows[p.side])); css(p, "run", "Off", !on); css(p, "orders", "Off", !own); css(p, "act", "Off", !own || !p.act); if (!on) continue; say(p, "red", String(game.sides[0].score)); say(p, "blue", String(game.sides[1].score)); say(p, "clock", clock(left)); if (!own) continue; say(p, "acttext", p.act || " ");
        for (let i = 0; i < QUEUE; i++) { const o = t.queue[i]; css(p, "o" + i, "Off", !o); if (!o) continue; const s = Math.max(0, Math.ceil(o.end - now)); say(p, "s" + i, sees ? `${s}` : "?"); css(p, "o" + i, "Late", s <= 20); for (let k = 0; k < MOST; k++) { const q = o.parts[k], id = `o${i}p${k}`; css(p, id, "Off", !q); if (!q) continue; for (let c = 0; c < 4; c++) css(p, id, "c" + c, sees && q.c === c); for (let w = 0; w < 3; w++) css(p, id, "w" + w, sees && q.w === w); } }
    }
    const names = s => active(s).map(p => p.name.slice(0, 12)).join(", "), lines = on ? ["CRYSTAL WORKSHOP", clock(left), `RED ${game.sides[0].score}   :   ${game.sides[1].score} BLUE`, `delivered  ${game.sides[0].made} : ${game.sides[1].made}`, "RED  " + names(0), "BLUE  " + names(1)] : ["CRYSTAL WORKSHOP", "walk into the waiting room", "press E at the golden desk"]; for (let i = 0; i < MAP.lines; i++) once("b" + i, lines[i] ?? "", () => tell("board_" + i, "SetMessage", lines[i] ?? ""));
}

// ---------------------------------------------------------------- game
const most = () => options.play.size === "auto" ? 4 : +options.play.size[0];
function start(p) {
    if (running()) return hint(p, "Stop the game first"); const all = lobbyList(), t = all.filter(q => q.team === 2), list = mixed(t.length > 1 ? t : all).slice(0, 2 * most()); if (!list.length) return hint(p, "Nobody is in the waiting room", 4);
    lockLobby(false); forget("party"); for (const s of stations) { s.item = undefined; s.t = 0; } const n = [Math.ceil(list.length / 2), Math.floor(list.length / 2)], side = k => ({ score: 0, queue: [], made: 0, missed: 0, next: 0, nextAt: 0, bonus: n[k] && n[k] < n[1 - k] ? 1.25 : 1 });
    Object.assign(game, { phase: "count", list, sides: [side(0), side(1)], orders: [], began: now, size: list.length, alone: list.length === 1, most: n[0], open: 0, places: [0, 1, 2, 3], long: +options.play.time[0] * 60 }); const at = [0, 0];
    list.forEach((q, i) => { q.out = q.gone = false; q.item = undefined; q.act = ""; q.made = 0; q.side = i % 2; q.start = MAP.starts[q.side][at[q.side]++]; if (q.menu) menu(q, false); card(q, false); move(q, q.start, 90); big(q, `${SIDES[q.side]} TEAM`, game.sides[q.side].bonus > 1 ? "one less than the others: 25 % more points" : "", 2); }); game.knows = [0, 1].map(s => active(s)[0]);
    const c = +options.adv.count; for (let i = 0; i < c; i++) later(i + .01, () => { sound("beep"); if (i) big(undefined, String(c - i), "", .8); }); later(c, () => { Object.assign(game, { phase: "run", end: now + game.long, gateAt: now + 20, swapAt: now + SWAP }); sound("go"); big(undefined, "GO", options.mods.has("knows") ? "one of you sees the orders: tell the others" : "", 1.2); }); for (const s of [60, 30, 10]) later(c + game.long - s, () => { sound("beep"); big(undefined, `${s} SECONDS`, "", 1); });
}
function finish() {
    const [a, b] = game.sides, lead = a.score - b.score || a.made - b.made, side = game.alone ? 0 : lead > 0 ? 0 : lead < 0 ? 1 : undefined, list = active().sort((x, y) => y.made - x.made), order = side === undefined ? list : [...list.filter(p => p.side === side), ...list.filter(p => p.side !== side)], safe = side === undefined ? list.length : list.filter(p => p.side === side).length, d = DAMAGES[options.play.damage], alone = game.alone;
    Console.Log(`CRYSTAL WORKSHOP ${Object.values(options.play).join(" ")}: ${game.size} players, ${a.score} : ${b.score}, delivered ${a.made} : ${b.made}, too late ${a.missed} : ${b.missed}`); close(); if (!order.length) return;
    toPodium(order, safe); celebrate(order[0], alone ? `${a.score} points` : side === undefined ? `DRAW   ${a.score} : ${b.score}` : `${SIDES[side]} TEAM WINS   ${a.score} : ${b.score}`); if (d && !alone) later(2.5, () => { for (const p of order.slice(safe)) if (still(p)) hurt(p, d); }, "party");
}
function close() { forget("game"); for (const p of game.list) { p.out = false; p.item = undefined; p.act = ""; } for (const s of stations) { s.item = undefined; s.t = 0; } game.phase = "off"; game.list = []; game.places = undefined; forgetSent(); lights(WHITE, 1); }
function stop() { if (!running()) return; const l = game.list.filter(still); close(); l.forEach((p, i) => toLobby(p, i)); big(undefined, "STOPPED", "", 1); }
/** who leaves or dies lets go of his thing: it is gone, a new one comes from the crate */
function gone(p) { if (playing(p) && !p.out) { p.out = true; p.item = undefined; } }
function runGame() {
    if (!running()) return; for (const p of game.list) if (!p.out && !still(p)) gone(p); if (!active().length) return close(); if (!game.alone && game.phase === "run" && [0, 1].some(s => !active(s).length)) finish();
}
function runBorders() {
    const inside = p => Math.abs(p.at[0]) < MAP.x + 10 && Math.abs(p.at[1]) < MAP.y + 10 && p.at[2] > -60; for (const p of players) if (p.alive) { if (playing(p) && !p.out && running()) { const s = p.side ? 1 : -1; if (!inside(p) || p.at[0] * s < 0) move(p, p.start, 90); } else if (p.at[2] < MAP.low || running() && inside(p)) move(p, pick(MAP.watch), 90); }
}
const game_ = {
    near: p => Math.abs(p.at[0]) < 1200 && Math.abs(p.at[1]) < 1300 && Math.abs(p.at[2]) < 1200,
    help: ["Two workshops, the same orders for both teams. Orders: on the left side of your screen.", "E takes and puts down. Square = raw, diamond = cut, circle = melted.", "Cutter: put a raw crystal on it, then hold E. Furnace: put it in and wait, but not too long: it burns.", "Take a golden frame, add the crystals, bring it to the altar.", "Fast delivery gives a tip. Too late costs 10 points.", "To play: walk into the waiting room. The golden desk starts it."],
    about: () => lobbyNames() + "The team with more points wins.", start, stop, locked: key => running() && ["size", "speed", "time"].includes(key), changed: () => {},
    abort: () => { for (const p of people.values()) p.out = p.gone = false; close(); }, reset: () => { forgetSent(); runLook(); }, spawned: gone, left: p => { p.gone = true; gone(p); },
    tick: { game: runGame, hands: runHands, work: runWork, gates: runGates, borders: runBorders, look: runLook, screens: runScreens },
    tests: { order: p => { if (game.phase !== "run" || !playing(p)) return hint(p, "Only in a game"); const o = game.sides[p.side].queue[0]; if (o) p.item = { parts: o.parts.map(q => ({ ...q })) }; }, fire: () => { for (const s of stations) if (s.kind === "fire" && game.phase === "run") { s.item = part(random(0, 3)); s.t = level().melt - 1; } }, gates: () => { game.gateAt = 0; }, end: () => { if (game.phase === "run") game.end = now + 5; } },
};
run();
