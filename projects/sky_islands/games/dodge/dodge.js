// Dodge course: a flight through the sky. The platform stands still and the world comes to it: walls, logs, presses, blades, stones. A new order on every flight, who is still on board at the end has won. Places come from build_dodge.py.
import { Instance, Console, Entities, CSInputs, CSDamageTypes, CSDamageFlags, CustomCameraMode, CSMoveType } from "cs_script/point_script";

const GAME = "dodge", MAP = /*MAPDATA*/{};
const DEBUG = true;             // tab TEST, bots, dead players come back
const O = [0, 0, 0];            // middle of the platform. The final map moves it
const PLAY = [["mode", "Mode", ["flight", "last one", "teams"]], ["speed", "Difficulty", ["easy", "normal", "hard", "insane"], "normal"], ["lives", "Lives", ["1", "2", "3", "5"], "3"], ["length", "Flight: parts", ["5", "8", "12"], "8"], ["safe", "How many can be safe", ["1", "3", "5", "half"], "half"], ["damage", "Losers: damage", ["none", "25", "50", "deadly"]]];
const ADV = [["walls", "Walls", ["on", "off"]], ["logs", "Logs", ["on", "off"]], ["rams", "Presses", ["on", "off"]], ["blades", "Blades", ["on", "off"]], ["stones", "Stones", ["on", "off"]], ["mix", "Logs and stones", ["on", "off"]], ["fence", "Walls at the edge", ["off", "on"]], ["count", "Countdown", ["4", "6"]]];
const MODS = [["fog", "BLIND FLIGHT", "things appear late"], ["camera", "FROM BEHIND", "everybody sees himself"], ["short", "NO BREAKS", "the next part comes at once"], ["one", "ALL FOR ONE", "teams: a hit costs everybody in the team a life"]];
/*INCLUDE ../core.js*/
/*INCLUDE ../survive.js*/
Object.assign(SETTINGS, { sv_staminajumpcost: 0, sv_staminalandcost: 0 }); Object.assign(game, { part: undefined, parts: 0, last: "", fly: 0, pace: .35 });
const X = MAP.x, Y = MAP.y, LANES = MAP.lanes, LANE = 2 * Y / LANES, RAMS = MAP.rams, RAM = 2 * X / RAMS, FAR = MAP.far, RUN = 200;       // half sizes of the platform, ways beside each other, width of one, rams, from where things come
const LEVEL = { easy: 0, normal: 2, hard: 5, insane: 8 }, LOW = [0, 16], HIGH = [58, 130], FULL = [0, 150], WARN = [255, 60, 50], SHADE = [255, 170, 40];
const laneY = k => -Y + LANE * (k + .5), ramX = k => -X + RAM * (k + .5), smooth = t => { t = clamp(t, 0, 1); return t * t * (3 - 2 * t); };

// ---------------------------------------------------------------- parts. make(level) -> { kind, text, long, things(t) }. things = everything t seconds after the start: { n = entity, at, angles, hot, x, y, hx, hy, z = [low, high] } , or { n, at, mark = color } for a warning on the floor. They do not look at the clock of the game: the simulator plays them ahead
const row = (n, x, y, hx, hy, z, more) => ({ n, at: [x, y, 0], x, y, hx, hy, z, hot: true, ...more });
const PARTS = {
    /** rows of columns, hurdles and beams that fly at you. One way is always free, and near enough to the last one */
    walls(l) {
        const v = 300 + 20 * Math.min(l, 9), gap = Math.max(1.35, 2.15 - .08 * l), n = Math.min(MAP.rows, 6 + Math.floor(l / 3)), reach = Math.max(1, Math.floor((gap - .55) * RUN / LANE)), rows = []; let free = random(0, LANES - 1), pool = [0, 0, 0];
        for (let i = 0; i < n; i++) { const open = new Set([free]); if (!i || l < 3 && Math.random() < .5) open.add((free + 2) % LANES); if (!i) open.add((free + 4) % LANES); rows.push(Array.from({ length: LANES }, (_, k) => { if (open.has(k)) return; const kind = Math.random() < .62 ? 0 : random(1, 2); return { n: ["column_", "hurdle_", "beam_"][kind] + pool[kind]++ % MAP.pool[kind], z: [FULL, LOW, HIGH][kind] }; })); free = clamp(free + random(-reach, reach), 0, LANES - 1); }
        const start = 1.6; return { kind: "walls", text: "FIND THE WAY", long: start + gap * (n - 1) + (2 * X + 120) / v, things: t => rows.flatMap((r, i) => { const x = X + 40 - v * (t - start - gap * i); return x > FAR || x < -FAR ? [] : r.flatMap((q, k) => q ? [row(q.n, x, laneY(k), 17, LANE / 2 - 3, q.z)] : []); }) };
    },
    /** logs roll over the whole platform (jump), beams fly over it (duck), from the front, later also from behind */
    logs(l) {
        const n = Math.min(MAP.logs, 5 + Math.floor(l / 2)), v = 300 + 22 * Math.min(l, 9), gap = Math.max(1.08, 1.75 - .07 * l), high = Array.from({ length: n }, (_, i) => i > 0 && Math.random() < .35), dir = l > 3 && Math.random() < .5 ? -1 : 1, start = 1.6; let a = 0, b = 0; const names = high.map(h => h ? "bar_" + b++ : "log_" + a++);
        return { kind: "logs", text: dir > 0 ? "JUMP  -  violet: DUCK" : "FROM BEHIND!", long: start + gap * (n - 1) + (2 * X + 120) / v, things: t => names.flatMap((name, i) => { const x = dir * (X + 40 - v * (t - start - gap * i)); return Math.abs(x) > FAR ? [] : [row(name, x, 0, high[i] ? 7 : 11, Y + 20, high[i] ? [58, 66] : LOW, high[i] ? {} : { angles: [(-x / 16 * 180 / Math.PI) % 360, 0, 0] })]; }) };
    },
    /** marble presses slam down over the whole width. The floor shows where */
    rams(l) {
        const n = 5 + Math.min(4, Math.floor(l / 2)), warn = Math.max(.95, 1.7 - .08 * l), stay = .35, step = warn + stay + .45, most = l < 3 ? RAMS - 2 : RAMS - 1, all = Array.from({ length: RAMS }, (_, k) => k), hits = []; let free = all; for (let i = 0; i < n; i++) { let h, open; do { h = mixed(all).slice(0, random(2, i ? most : RAMS - 2)); open = all.filter(k => !h.includes(k)); } while (!free.every(k => open.some(q => Math.abs(q - k) < 2))); hits.push(h); free = open; }        // from every free place the next one is right beside
        return { kind: "rams", text: "OFF THE RED STRIPES", long: step * n + .1, things: t => { const i = Math.floor(t / step), s = t - i * step; return i < 0 || i >= n ? [] : hits[i].flatMap(k => { const out = s < warn ? 0 : s < warn + .12 ? (s - warn) / .12 : 1 - smooth((s - warn - .12 - stay) / .3), x = ramX(k); return [{ n: "ram_" + k, at: [x, 0, 460 * (1 - out)], x, y: 0, hx: RAM / 2 - 8, hy: Y, z: FULL, hot: s > warn && s < warn + .12 + stay }, ...(s < warn + stay ? [{ n: "stripe_" + k, at: [x, 0, 0], mark: s > warn - .35 && s % .14 < .07 ? [255, 220, 120] : WARN }] : [])]; }); } };
    },
    /** moons of gold swing across while they fly past */
    blades(l) {
        const n = Math.min(MAP.blades, 4 + Math.floor(l / 2)), v = 150 + 9 * Math.min(l, 9), gap = Math.max(1.6, 2.5 - .09 * l), w = 1.5 + .09 * Math.min(l, 9), wide = Y - 20, start = 2, swing = Array.from({ length: n }, () => [random(0, 628) / 100, pick([-1, 1])]);
        return { kind: "blades", text: "WAIT, THEN PASS", long: start + gap * (n - 1) + (2 * X + 120) / v, things: t => swing.flatMap(([p, d], i) => { const x = X + 40 - v * (t - start - gap * i), a = d * Math.sin(w * t + p); if (Math.abs(x) > FAR) return []; const y = wide * a, roll = Math.asin(clamp(y / MAP.arm, -1, 1)); return [{ n: "blade_" + i, at: [x, 0, MAP.arm + 48], angles: [0, 0, roll * 180 / Math.PI], x, y, hx: 9, hy: 50, z: FULL, hot: true }]; }) };
    },
    /** stones fall on the circles */
    stones(l) { return stones(l, 6 + Math.min(5, Math.floor(l / 2)), Math.min(MAP.stones, 5 + Math.floor(l / 2)), "RUN OUT OF THE CIRCLES"); },
    /** logs, and a few stones at the same time */
    mix(l) { const a = PARTS.logs(Math.max(0, l - 3)), b = stones(Math.max(0, l - 4), 9, 3, ""); return { kind: "mix", text: "LOGS AND STONES", long: a.long, things: t => [...a.things(t), ...(t < a.long - 2 ? b.things(t) : [])] }; },
};
function stones(l, n, many, text) {
    const warn = Math.max(1.05, 1.8 - .08 * l), step = warn + .55, falls = Array.from({ length: n }, () => { const list = []; for (let i = 0; i < 60 && list.length < many; i++) { const q = [random(-X + 40, X - 40), random(-Y + 40, Y - 40)]; if (!list.some(o => Math.hypot(o[0] - q[0], o[1] - q[1]) < 150)) list.push(q); } return list; });
    return { kind: "stones", text, long: step * n + .1, things: t => { const i = Math.floor(t / step), s = t - i * step; return i < 0 || i >= n ? [] : falls[i].flatMap(([x, y], k) => { const z = s < warn ? 900 * (1 - s / warn) ** 1.4 : s < warn + .25 ? 0 : -500 * (s - warn - .25); return [{ n: "stone_" + k, at: [x, y, z], angles: [s * 90 % 360, 0, 0], x, y, hx: 52, hy: 52, round: true, z: [0, 100], hot: s > warn - .06 && s < warn + .25 }, ...(s < warn + .25 ? [{ n: "ring_" + k, at: [x, y, 0], mark: s > warn - .35 && s % .14 < .07 ? [255, 240, 200] : SHADE }] : [])]; }); } };
}
/** a slim body (22 wide, 3 units of the feet do not count) against one thing */
function thingHits(o, at, high) { if (!o.hot || at[2] + 3 > o.z[1] || at[2] + high < o.z[0]) return false; const dx = Math.abs(at[0] - o.x), dy = Math.abs(at[1] - o.y); return o.round ? Math.hypot(dx, dy) < o.hx + 6 : dx < o.hx + 11 && dy < o.hy + 11; }

// ---------------------------------------------------------------- the flight
const allowedParts = () => Object.keys(PARTS).filter(k => options.adv[k] === "on" && (k !== "mix" || game.parts > 3)), level = () => LEVEL[options.play.speed] + game.parts * .5, flight = () => options.play.mode === "flight";
function runPart(dt) {
    if (game.phase !== "run") return; if (!game.part) { if (now >= game.nextAt) flight() && game.parts >= +options.play.length ? game.landed = true : nextPart(); return; }
    const w = game.part, t = now - w.at, was = t - dt, steps = [1, 2, 3].map(k => w.things(was + dt * k / 3).filter(o => o.hot));
    for (const p of active()) if (canHit(p)) { const high = p.pawn.IsDucked() ? 50 : 68, from = p.was ?? p.at; if (steps.some((l, k) => { const q = blend(from, p.at, (k + 1) / 3); return l.some(o => thingHits(o, q, high)); })) struck(p, "that hurt"); }
    for (const p of game.list) p.was = [...p.at]; const hot = new Set(steps[2].map(o => o.n)); if (["rams", "stones", "mix"].includes(w.kind) && [...hot].some(n => /ram|stone/.test(n) && !w.hot?.has(n))) { sound("boom"); if (w.kind !== "rams") for (const o of steps[2]) if (/stone/.test(o.n) && !w.hot?.has(o.n)) effect("spark", 6, [o.x, o.y, 10], .3); } w.hot = hot;
    if (t > w.long) { game.part = undefined; game.nextAt = now + (options.mods.has("short") ? .2 : 1.6); for (const p of active()) p.score++; sound("free"); }
}
function nextPart() { let l = allowedParts(); if (!l.length) l = ["logs"]; if (l.length > 1) l = l.filter(k => k !== game.last); const kind = game.force ?? pick(l); game.last = kind; game.part = PARTS[kind](Math.floor(level())); game.part.at = now; game.parts++; big(undefined, flight() ? `${game.parts} OF ${options.play.length}` : `PART ${game.parts}`, game.part.text, 1.5); sound("wave"); }
function runLook(dt = 0) {
    const w = game.phase === "run" ? game.part : undefined, on = new Set(), late = options.mods.has("fog") ? X + 230 : 1e9;
    for (const o of w?.things(now - w.at) ?? []) { if (Math.abs(o.at[0]) > late) continue; on.add(o.n); glide(o.n, o.at, !sent["s" + o.n], o.angles ?? [0, 0, 0]); sent["s" + o.n] = true; visible(o.n, true); if (o.mark) paint(o.n, o.mark); }
    for (const n of MAP.things) if (!on.has(n)) { visible(n, false); sent["s" + n] = false; }
    game.pace += clamp((game.phase === "run" ? 1 + .05 * level() : .3) - game.pace, -.5 * dt, .5 * dt); game.fly += dt * 420 * game.pace; const L = MAP.loop;       // rings of light and columns fly past, slowly when nobody plays
    for (const s of MAP.scenery) { const q = ((s.x - game.fly) % L + L) % L - L / 2, wrapped = q > (s.was ?? q) + 100; s.was = q; for (const e of named(s.n)) { const o = { position: V(...add(O, [q, s.y, s.z])) }; if (s.turn) o.angles = { pitch: 0, yaw: 0, roll: (now * s.turn) % 360 }; wrapped || !sent["w" + s.n] ? e.Teleport(o) : e.Move(o); } sent["w" + s.n] = true; }
    visible("fence", options.adv.fence === "on");
}
/** bots of the test: jump over what is low, walk out of the circles and stripes */
function runBots() {
    const w = game.part; if (game.phase !== "run" || !w) return; const soon = w.things(now - w.at + .3), then = w.things(now - w.at + .9).filter(o => o.hot && o.z[1] > 20);
    for (const p of active()) if (p.bot && grounded(p)) { if (soon.some(o => o.hot && o.z[1] < 20 && thingHits(o, p.at, 68))) { p.pawn.Teleport({ velocity: V(0, 0, 301) }); continue; } if (!then.some(o => thingHits(o, p.at, 68))) continue; for (let i = 0; i < 12; i++) { const a = i * Math.PI / 6, q = [p.at[0] + 120 * Math.cos(a), p.at[1] + 120 * Math.sin(a), 0]; if (Math.abs(q[0]) < X - 20 && Math.abs(q[1]) < Y - 20 && !then.some(o => thingHits(o, q, 68))) { p.pawn.Teleport({ velocity: V(230 * Math.cos(a), 230 * Math.sin(a), 0) }); break; } } }
}

// ---------------------------------------------------------------- game
const rules = {
    name: "DODGE COURSE", first: "hold on", go: "FLY", about: () => flight() ? `${options.play.length} parts. Who is on board at the end has won.` : "Always faster. The last one on board wins.",
    places: n => { const k = Math.ceil(Math.sqrt(n * 1.4)), m = Math.ceil(n / k); return Array.from({ length: n }, (_, i) => [k < 2 ? 0 : -X * .75 + 1.5 * X * (i % k) / (k - 1), m < 2 ? 0 : -Y * .7 + 1.4 * Y * Math.floor(i / k) / (m - 1), 4]); },
    begin: () => Object.assign(game, { part: undefined, parts: 0, last: "", nextAt: 0, landed: false }), run: () => { game.nextAt = now + 1; }, close: () => { game.part = undefined; game.force = undefined; game.landed = false; },
    over: () => game.landed, report: () => `${game.parts} parts`, won: p => flight() ? `${p?.score ?? 0} parts, ${p?.lives ?? 0} lives left` : `${p?.score ?? 0} parts`, own: p => `${p.score} parts survived`, pace: () => flight() ? `${game.parts}/${options.play.length}` : String(game.parts),
};
const game_ = survive({
    near: p => Math.abs(p.at[0]) < 1200 && Math.abs(p.at[1]) < 1300 && Math.abs(p.at[2]) < 1200,
    help: ["The platform flies. Do not get hit, do not fall off.", "Walls: one way is always free. Low: jump. High: duck.", "Presses come down on red stripes, stones fall on the circles.", "Golden blades swing: wait, then pass.", "Who is still on board at the end has won.", "To play: walk into the waiting room. The golden desk starts it."],
    reset: () => { forgetSent(); runLook(); }, tick: { game: runGame, part: runPart, bots: runBots, players: () => runBorders(p => p.at[2] < MAP.low || Math.abs(p.at[1]) > Y + 160 || Math.abs(p.at[0]) > X + 160, p => Math.abs(p.at[0]) < X + 20 && Math.abs(p.at[1]) < Y + 20 && p.at[2] > -60, () => [random(-X / 3, X / 3), random(-Y / 3, Y / 3), 4]), look: runLook, screens: runScreens },
    tests: Object.fromEntries(Object.keys(PARTS).map(k => [k, p => { if (game.phase !== "run") return hint(p, "Only in a game"); game.force = k; game.part = undefined; game.nextAt = now + .5; }])),
});
run();
