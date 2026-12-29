// Puzzle tower: two towers with the same puzzles, the first team at the top wins. Buttons move blocks for some time, plates only while somebody (or a ball) is on them, levers, a code, lifts. Places come from build_tower.py. The blocks are engine trains: they carry people.
import { Instance, Console, Entities, CSInputs, CSDamageTypes, CSDamageFlags, CustomCameraMode, CSMoveType } from "cs_script/point_script";

const GAME = "tower", MAP = /*MAPDATA*/{};
const DEBUG = true;             // tab TEST, bots, dead players come back
const O = [0, 0, 0];            // The final map moves it
const PLAY = [["size", "Teams", ["auto", "1 v 1", "2 v 2", "3 v 3", "4 v 4"]], ["speed", "Difficulty", ["easy", "normal", "hard", "insane"], "normal"], ["high", "Floors", ["4", "6", "8"], "8"], ["time", "Time", ["10 min", "15 min", "5 min"]], ["damage", "Losers: damage", ["none", "25", "50", "deadly"]]];
const ADV = [["finish", "Who must arrive", ["the whole team", "one of the team"]], ["fall", "Who falls", ["starts the floor again", "goes one floor down"]], ["hints", "Hints", ["on", "off"]], ["count", "Countdown", ["4", "6"]]];
const MODS = [["blind", "NO CLOCK", "nobody sees how long the blocks stay"], ["short", "HURRY", "the blocks leave much sooner"], ["moon", "MOON", "low gravity"], ["heavy", "HEAVY BALL", "no jumping while you carry it"]];
/*INCLUDE ../core.js*/
const WHITE = [255, 250, 235], game = { phase: "off", list: [], sides: [] }, sent = {}, SIDES = ["RED", "BLUE"];
const running = () => game.phase !== "off", playing = p => game.list.includes(p), still = p => p.pawn?.IsValid() && alive(p) && !p.gone, active = s => game.list.filter(p => !p.out && still(p) && (s === undefined || p.side === s));
const once = (key, value, action) => { if (sent[key] !== value) { sent[key] = value; action(); } }, forgetSent = () => { for (const k of Object.keys(sent)) delete sent[k]; }, visible = (name, on) => once("v" + name, !!on, () => show(name, !!on));
// slack = how much more time than a good player needs, pulls = levers to pull, most = blocks that one lever moves at most, code = colors to remember
const LEVEL = { easy: { slack: 2.4, pulls: 2, most: 2, code: 3 }, normal: { slack: 1.8, pulls: 2, most: 3, code: 4 }, hard: { slack: 1.45, pulls: 3, most: 3, code: 5 }, insane: { slack: 1.2, pulls: 4, most: 3, code: 6 } }, level = () => LEVEL[options.play.speed];
const NEED = { left: 6.2, right: 5.2, chain: 3.3, chain2: 3.9, relay: 7, lock2: 3.6 };        // seconds a good player needs from the button to the last block, measured by the simulator
const FLOORS = [["STEPS", "Two buttons, two kinds of blocks. They do not stay long"], ["LEVERS", "Every lever moves several blocks. All four must be out"], ["THE BALL", "Bring the ball to the plate, then take the lift"], ["PLATES", "Somebody must stay on the plate. Help the last one from above"], ["CHAIN", "One button leads to the next one"], ["THE CODE", "The order of the colors is written on the back of the stone"], ["RELAY", "Get the ball and be back before the blocks leave"], ["THE LOCK", "Plate, button, and a lever at the top"]];
const top = () => +options.play.high, stay = key => NEED[key] * level().slack * (options.mods.has("short") ? .75 : 1), floorOf = (side, k) => MAP.floors.find(f => f.side === side && f.k === k), COLORS = ["red", "blue", "green", "yellow"];

// ---------------------------------------------------------------- one tower: what is pressed, which blocks are out
const newTower = side => ({ side, until: {}, pulled: [0, 0, 0, 0], solved: {}, typed: [], wrong: 0, balls: MAP.balls.filter(b => b.side === side).map(b => ({ ...b, home: [b.x, b.y, b.z], at: [b.x, b.y, b.z], by: undefined })), best: 0 });
/** levers: random ones that can be solved with exactly so many pulls. Both teams get the same */
function newLevers() {
    const l = level(), bits = m => [0, 1, 2, 3].filter(i => m >> i & 1).length; for (;;) { const masks = Array.from({ length: 4 }, () => { let m; do m = random(1, 15); while (bits(m) > l.most); return m; }), begin = random(0, 14); let least = 9; for (let s = 0; s < 16; s++) { let q = begin; for (let i = 0; i < 4; i++) if (s >> i & 1) q ^= masks[i]; if (q === 15) least = Math.min(least, bits(s)); } if (least === l.pulls && new Set(masks).size === 4) return { masks, begin }; }
}
const leverBits = t => t.pulled.reduce((q, on, i) => on ? q ^ game.levers.masks[i] : q, game.levers.begin);
const solo = t => active(t.side).length === 1, ballThere = (t, b) => !b.solo || solo(t) || b.used, onPlate = (t, s) => t.balls.some(b => !b.by && ballThere(t, b) && Math.hypot(b.at[0] - s.x, b.at[1] - s.y) < 44 && Math.abs(b.at[2] - s.z) < 40) || active(t.side).some(p => Math.abs(p.at[0] - s.x) < 40 && Math.abs(p.at[1] - s.y) < 40 && Math.abs(p.at[2] - s.z) < 14);
const left = (t, key) => Math.max(0, (t.until[key] ?? 0) - now);
function isOut(t, b) {
    switch (b.group) { case "lever": return !!t.solved.lever || !!(leverBits(t) >> b.i & 1); case "ball": return t.lift?.ball?.up; case "relayLift": return t.lift?.relay?.up; case "plate": return t.plates.plate || t.plates.plate2; case "code": return !!t.solved.code; case "lock": return !!t.solved.lock || t.plates.lock; case "lock2": return !!t.solved.lock || left(t, "lock2") > 0; default: return left(t, b.group) > 0; }
}
/** a lift goes up and down as long as its plate is pressed, with a rest at both ends */
function runLift(t, key, pressed, b) { const l = (t.lift ??= {})[key] ??= { up: false, at: now }; const there = arrived(b); if (!pressed) { l.up = false; l.at = now + .8; } else if (!there) l.at = now + 2.4; else if (now > l.at) { l.up = !l.up; l.at = now + 2.4; sound("move", [b.x, b.y, b.z]); } }
const where = b => { const e = named(b.n)[0]; if (!e) return; const q = e.GetAbsOrigin(); return [q.x - O[0], q.y - O[1], q.z - O[2]]; }, goal = b => b.out ? b.to : [b.x, b.y, b.z], arrived = b => { const q = where(b); return !q || Math.hypot(...q.map((v, i) => v - goal(b)[i])) < 4; };
const blocks = MAP.blocks.map(b => ({ ...b, out: false, still: 0, last: [0, 0, 0], sentOut: undefined }));
/** sends a block out or home. The engine moves it. When something stopped it on the way it gets the order again */
function runBlocks(dt) {
    for (const b of blocks) { const t = game.sides[b.side], want = running() && !!t && !!isOut(t, b); if (want !== b.out) { b.out = want; b.still = 1; if (running() && b.group !== "ball" && b.group !== "relayLift" && now > (t?.noise ?? 0)) { t.noise = now + .25; sound(want ? "move" : "leave", b.to); } }
        const q = where(b); if (!q) continue; b.still = Math.hypot(...q.map((v, i) => v - b.last[i])) < .02 ? b.still + dt : 0; b.last = q; if (Math.hypot(...q.map((v, i) => v - goal(b)[i])) < 4) { b.sentOut = b.out; continue; } if (b.sentOut !== b.out || b.still > .4) { b.sentOut = b.out; b.still = 0; tell(b.n, b.out ? "StartForward" : "StartBackward"); tell(b.n, "SetSpeedReal", b.speed); } }
}
function runTowers() {
    for (const t of game.sides) { t.plates = {}; for (const s of MAP.things) if (s.side === t.side && s.kind === "plate") { const on = game.phase === "run" && onPlate(t, s); if (on && !t["p" + s.id]) sound("plate", [s.x, s.y, s.z]); t["p" + s.id] = on; t.plates[s.key] = t.plates[s.key] || on; }
        runLift(t, "ball", t.plates.ball, blocks.find(b => b.side === t.side && b.group === "ball")); runLift(t, "relay", t.plates.relay, blocks.find(b => b.side === t.side && b.group === "relayLift")); if (!t.solved.lever && leverBits(t) === 15) { t.solved.lever = true; for (const p of active(t.side)) { sound("solved", p.at); big(p, "", "ALL BLOCKS ARE OUT", 1.4); } }
        for (const key of Object.keys(NEED)) { const l = Math.ceil(left(t, key)); if (l !== t["c" + key]) { t["c" + key] = l; if (l > 0 && l <= 3) for (const p of active(t.side)) if (keysOf(p.floor).includes(key)) sound("tick", p.at); } } }
}
const keysOf = k => [["left", "right"], [], [], [], ["chain", "chain2"], [], ["relay"], ["lock2"]][k] ?? [];
// ---------------------------------------------------------------- hands: what E does here now -> [text, action]
const carried = p => game.sides[p.side].balls.find(b => b.by === p);
const spots = t => [...MAP.things.filter(s => s.side === t.side && s.kind !== "plate").map(s => ({ s, at: [s.x, s.y, s.z + 40] })), ...t.balls.filter(b => !b.by && ballThere(t, b)).map(b => ({ b, at: [b.at[0], b.at[1], b.at[2] + 14] }))];
function aimed(p) { let best, off = 34; for (const q of spots(game.sides[p.side])) { if (Math.hypot(q.at[0] - p.at[0], q.at[1] - p.at[1]) > 100 || Math.abs(q.at[2] - p.at[2] - 30) > 70) continue; const o = aimOff(p, q.at, 135); if (o < off) { off = o; best = q; } } return best; }
function deed(p, q) {
    const t = game.sides[p.side], b = carried(p); if (b) { const plate = MAP.things.find(s => s.side === p.side && s.kind === "plate" && Math.hypot(s.x - p.at[0], s.y - p.at[1]) < 110 && Math.abs(s.z - p.at[2]) < 30); return [plate ? "PUT THE BALL ON THE PLATE" : "PUT DOWN THE BALL", () => putDown(p, b, plate)]; }
    if (!q) return; if (q.b) return ["TAKE THE BALL", () => { q.b.by = p; q.b.used = true; sound("take", p.at); }]; const s = q.s;
    if (s.kind === "button") return ["PRESS", () => { t.until[s.key] = now + stay(s.key); sound("press", p.at); flash(s); }];
    if (s.kind === "lever") return s.key === "lock" ? t.solved.lock ? ["OPEN FOR ALL"] : ["PULL", () => { t.solved.lock = true; t["on" + s.id] = true; sound("press", p.at); sound("solved", p.at); }] : t.solved.lever ? ["DONE"] : ["PULL", () => { t.pulled[s.i] ^= 1; t["on" + s.id] = !!t.pulled[s.i]; sound("press", p.at); }];
    if (t.solved.code) return ["DONE"]; if (now < t.wrong) return ["WAIT"]; return [`PRESS ${COLORS[s.i].toUpperCase()}`, () => { flash(s); sound("press", p.at); if (game.code[t.typed.length] !== s.i) { t.typed = []; t.wrong = now + 1.5; sound("wrong", p.at); return result(p, false, "WRONG", "from the start again", 1.2); } t.typed.push(s.i); if (t.typed.length === game.code.length) { t.solved.code = true; for (const o of active(p.side)) { sound("solved", o.at); big(o, "", "THE CODE IS RIGHT", 1.4); } } }];
}
const flash = s => { s.flash = now + .35; };
/** the highest solid floor under a place that does not move */
function ground(at) { let z; for (const q of MAP.solid) if (at[0] > q[0] && at[1] > q[1] && at[0] < q[3] && at[1] < q[4] && q[5] <= at[2] + 24 && q[5] > at[2] - 90 && (z === undefined || q[5] > z)) z = q[5]; return z; }
function putDown(p, b, plate) { const a = p.pawn.GetEyeAngles().yaw * Math.PI / 180, front = add(p.at, [44 * Math.cos(a), 44 * Math.sin(a), 0]), q = plate ? [plate.x, plate.y, plate.z] : ground(front) !== undefined ? [front[0], front[1], ground(front)] : ground(p.at) !== undefined ? [p.at[0], p.at[1], ground(p.at)] : undefined; if (!q) return hint(p, "Not here: find a floor that does not move", 1.5); b.by = undefined; b.at = q; sound("put", p.at); }
const drop = p => { if (p.side === undefined) return; const b = game.sides[p.side]?.balls.find(b => b.by === p); if (b) { b.by = undefined; b.at = [...b.home]; } };
function runHands() { for (const p of active()) { const d = game.phase === "run" && !p.menu ? deed(p, aimed(p)) : undefined; p.act = d ? (d[1] ? "E: " : "") + d[0] : ""; if (d?.[1] && !p.bot && useKey(p)) d[1](); } }

// ---------------------------------------------------------------- the way up
/** on which floor does he stand now? undefined = in the air, on a block, on a side rock */
const standsOn = p => grounded(p) ? MAP.floors.find(f => f.side === p.side && Math.abs(p.at[0] - f.x) < f.hx + 16 && Math.abs(p.at[1] - f.y) < f.hy + 16 && Math.abs(p.at[2] - f.z) < 12)?.k : undefined;
function runClimb(dt) {
    if (!running()) return; for (const p of active()) {
        if (game.phase === "count") { if (Math.hypot(p.at[0] - p.start[0], p.at[1] - p.start[1]) > 60) move(p, p.start, 90); continue; } if (options.mods.has("moon")) moon(p, dt); if (options.mods.has("heavy") && carried(p)) { const v = p.pawn.GetAbsVelocity(); if (v.z > 150) p.pawn.Teleport({ velocity: V(v.x, v.y, 0) }); }
        const k = standsOn(p); if (k !== undefined && k > p.floor) { p.floor = k; const t = game.sides[p.side]; if (k > t.best) { t.best = k; t.bestAt = now; } if (k < top()) { sound("floor", p.at); tellFloor(p); } else { sound("solved", p.at); result(p, true, "AT THE TOP", active(p.side).some(q => q.floor < top()) ? "help the others" : "", 2); } }
        const f = floorOf(p.side, p.floor); if (p.at[2] < f.z - 110 || Math.abs(p.at[0] - f.x) > 420 || Math.abs(p.at[1]) > 560) back(p);
    }
    if (game.phase !== "run") return; for (const s of [0, 1]) { const l = active(s); if (l.length && (options.adv.finish === "one of the team" ? l.some(p => p.floor >= top()) : l.every(p => p.floor >= top()))) return finish(s); }
    if (now >= game.end) { const [a, b] = game.sides.map(t => active(t.side).reduce((n, p) => n + p.floor, 0) / Math.max(1, active(t.side).length)); finish(game.alone ? undefined : a > b ? 0 : b > a ? 1 : undefined); }
}
function back(p) { if (p.floor > 0 && options.adv.fall !== "starts the floor again" && p.floor < top()) p.floor--; drop(p); const f = floorOf(p.side, p.floor); sound("fall", p.at); move(p, [f.x + random(-60, 60), f.y, f.z + 4], f.k % 2 ? 270 : 90); }
const tellFloor = p => big(p, `${p.floor + 1}   ${FLOORS[p.floor][0]}`, options.adv.hints === "on" ? p.floor === 3 && solo(game.sides[p.side]) ? "You are alone: use the ball" : FLOORS[p.floor][1] : "", 2.6);
// ---------------------------------------------------------------- what one sees
const glide = (name, at, jump) => once("p" + name, at.map(x => x.toFixed(1)).join(), () => { for (const e of named(name)) jump ? e.Teleport({ position: V(...add(O, at)) }) : e.Move({ position: V(...add(O, at)) }); });
function runLook() {
    const on = running(); for (const s of MAP.things) { const t = game.sides[s.side], lit = on && (s.kind === "plate" ? t["p" + s.id] : s.kind === "lever" ? t["on" + s.id] : s.kind === "button" ? left(t, s.key) > 0 : now < (s.flash ?? 0) || t.solved.code); visible(`th_${s.id}_on`, lit); visible(`th_${s.id}_off`, !lit); }
    for (const b of MAP.balls) { const t = game.sides[b.side], q = t?.balls.find(o => o.id === b.id), there = !!q && ballThere(t, q); visible("ball_" + b.id, there); if (!there) continue; const e = q.by?.pawn.GetEyeAngles(), a = (e?.yaw ?? 0) * Math.PI / 180, at = q.by ? add(q.by.at, [42 * Math.cos(a), 42 * Math.sin(a), 34]) : add(q.at, [0, 0, 15]); glide("ball_" + b.id, at, !q.by || !q.was); q.was = !!q.by; }
    for (const side of [0, 1]) { for (let i = 0; i < MAP.lamps; i++) for (let c = 0; c < 4; c++) visible(`code_${side}_${i}_${c}`, on && game.code?.[i] === c && active(side).some(p => p.floor >= 5)); const f = floorOf(side, top()); once("goal" + side, f.k, () => put("goal_" + side, [f.x, f.y, f.z])); }
}
const clock = s => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, "0")}`;
function runScreens() {
    if (now < (game.screenAt ?? 0)) return; game.screenAt = now + .1; const on = running(), best = s => active(s).length ? active(s).map(p => p.floor) : [0], t = game.phase === "run" ? Math.max(0, game.end - now) : 60 * parseInt(options.play.time);
    for (const p of players) if (near(p)) { css(p, "run", "Off", !on); const own = on && playing(p) && !p.out; css(p, "act", "Off", !own || !p.act); if (!on) continue; say(p, "red", `${Math.max(...best(0))}/${top()}`); say(p, "blue", `${Math.max(...best(1))}/${top()}`); say(p, "clock", clock(t)); if (!own) { css(p, "stay", "Off"); continue; } say(p, "acttext", p.act || " "); const l = keysOf(p.floor).map(k => left(game.sides[p.side], k)).filter(x => x > 0), s = l.length && !options.mods.has("blind") ? Math.min(...l) : 0; css(p, "stay", "Off", !s); if (s) say(p, "staytext", s.toFixed(1)); css(p, "stay", "Late", s < 3); }
    const names = s => active(s).map(p => `${p.name.slice(0, 12)} ${p.floor}`).join(", "), lines = on ? ["PUZZLE TOWER", clock(t), "RED   " + names(0), "BLUE   " + names(1)] : ["PUZZLE TOWER", "walk into the waiting room", "press E at the golden desk"]; for (let i = 0; i < MAP.lines; i++) once("b" + i, lines[i] ?? "", () => tell("board_" + i, "SetMessage", lines[i] ?? ""));
}

// ---------------------------------------------------------------- game
function start(p) {
    if (running()) return hint(p, "Stop the game first"); const all = lobbyList(), t = all.filter(q => q.team === 2), most = options.play.size === "auto" ? 4 : +options.play.size[0], list = mixed(t.length > 1 ? t : all).slice(0, 2 * most); if (!list.length) return hint(p, "Nobody is in the waiting room", 4); lockLobby(false); forget("party");
    Object.assign(game, { phase: "count", list, sides: [newTower(0), newTower(1)], levers: newLevers(), code: Array.from({ length: level().code }, () => random(0, 3)), began: now, end: now + 1e4, size: list.length, alone: list.length === 1 }); const at = [0, 0];
    list.forEach((q, i) => { q.out = q.gone = false; q.act = ""; q.side = i % 2; q.floor = 0; const f = floorOf(q.side, 0); q.start = [f.x - 90 + 60 * at[q.side]++, f.y - 20, f.z + 4]; if (q.menu) menu(q, false); card(q, false); move(q, q.start, 90); big(q, `${SIDES[q.side]} TEAM`, "first at the top wins", 2); });
    const c = +options.adv.count; for (let i = 0; i < c; i++) later(i + .01, () => { sound("beep"); if (i) big(undefined, String(c - i), "", .8); }); later(c, () => { game.phase = "run"; game.began = now; game.end = now + 60 * parseInt(options.play.time); sound("go"); active().forEach(tellFloor); });
}
function finish(side) {
    const list = active().sort((a, b) => b.floor - a.floor), order = side === undefined ? list : [...list.filter(p => p.side === side), ...list.filter(p => p.side !== side)], safe = side === undefined ? list.length : list.filter(p => p.side === side).length, d = DAMAGES[options.play.damage], alone = game.alone, time = clock(now - game.began), won = list.some(p => p.floor >= top());
    Console.Log(`PUZZLE TOWER ${Object.values(options.play).join(" ")}: ${game.size} players, ${side === undefined ? "nobody" : SIDES[side]} wins after ${time}, floors ${[0, 1].map(s => active(s).map(p => p.floor).join(" ")).join(" : ")}`); close(); if (!order.length) return; toPodium(order, safe); celebrate(order[0], alone ? won ? `at the top in ${time}` : "time over" : side === undefined ? "DRAW" : `${SIDES[side]} TEAM WINS   ${time}`); if (d && !alone) later(2.5, () => { for (const p of order.slice(safe)) if (still(p)) hurt(p, d); }, "party");
}
function close() { forget("game"); for (const p of game.list) { p.out = false; p.act = ""; } game.phase = "off"; game.list = []; game.sides = []; forgetSent(); lights(WHITE, 1); }
function stop() { if (!running()) return; const l = game.list.filter(still); close(); l.forEach((p, i) => toLobby(p, i)); big(undefined, "STOPPED", "", 1); }
function gone(p) { if (playing(p) && !p.out) { drop(p); p.out = true; } }
function runGame() { if (!running()) return; for (const p of game.list) if (!p.out && !still(p)) gone(p); if (!active().length) return close(); if (!game.alone && game.phase === "run") for (const s of [0, 1]) if (!active(s).length) return finish(1 - s); }
function runBorders() { const inside = p => Math.abs(p.at[1]) < 520 && Math.abs(p.at[0]) < 1300; for (const p of players) if (p.alive && !(playing(p) && !p.out && running()) && (p.at[2] < MAP.low || running() && inside(p))) move(p, pick(MAP.watch), 90); }
const game_ = {
    near: p => Math.abs(p.at[0]) < 1500 && Math.abs(p.at[1]) < 1300 && p.at[2] > -900 && p.at[2] < 2600,
    help: ["Two towers with the same puzzles. The first team at the top wins.", "E: press buttons, pull levers, take and put down the ball.", "Buttons move blocks for a short time. You see how long they stay.", "Plates work only while somebody stands on them, or a ball lies there.", "Who falls starts the floor again. Friends can press for you.", "To play: walk into the waiting room. The golden desk starts it."],
    about: () => lobbyNames() + "The first team at the top wins.", start, stop, locked: key => running() && ["size", "speed", "high", "time"].includes(key), changed: () => {},
    abort: () => { for (const p of people.values()) p.out = p.gone = false; close(); }, reset: () => { forgetSent(); for (const b of blocks) b.sentOut = undefined; runLook(); }, spawned: gone, left: p => { p.gone = true; gone(p); },
    tick: { game: runGame, towers: runTowers, hands: runHands, blocks: runBlocks, climb: runClimb, borders: runBorders, look: runLook, screens: runScreens },
    tests: { up: p => { if (game.phase !== "run" || !playing(p)) return hint(p, "Only in a game"); if (p.floor < top()) { const f = floorOf(p.side, p.floor + 1); move(p, [f.x, f.y, f.z + 4], f.k % 2 ? 270 : 90); } }, open: p => { const t = game.sides[p.side]; if (t) { t.solved = { lever: true, code: true, lock: true }; for (const k of Object.keys(NEED)) t.until[k] = now + 30; } }, end: () => { if (game.phase === "run") game.end = now + 3; } },
};
run();
