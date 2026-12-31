// Lasers: everybody on one square over the clouds, wave after wave of light. Jump, duck, run through gaps, stand still. Last one wins. Places come from build_lasers.py.
import { Instance, Console, Entities, CSInputs, CSDamageTypes, CSDamageFlags, CustomCameraMode, CSMoveType } from "cs_script/point_script";

const GAME = "lasers", MAP = /*MAPDATA*/{};
const DEBUG = true;             // tab TEST, bots, dead players come back
const O = [0, 0, 0];            // middle of the square. The final map moves it
const PLAY = [["mode", "Mode", ["last one", "teams"]], ["speed", "Difficulty", ["easy", "normal", "hard", "insane"], "normal"], ["lives", "Lives", ["1", "2", "3", "5"], "3"], ["order", "Waves", ["mixed", "only jumping", "only running"]], ["safe", "How many can be safe", ["1", "3", "5", "half"]], ["damage", "Losers: damage", ["none", "25", "50", "deadly"]]];
const ADV = [["sweep", "Sweeps", ["on", "off"]], ["gates", "Gates", ["on", "off"]], ["spin", "Spinning cross", ["on", "off"]], ["clock", "Clock hands", ["on", "off"]], ["cells", "Burning floor", ["on", "off"]], ["freeze", "Do not move", ["on", "off"]], ["fence", "Walls at the edge", ["on", "off"]], ["count", "Countdown", ["4", "6"]]];
const MODS = [["blink", "BLINKING", "beams that move go dark now and then"], ["camera", "FROM BEHIND", "everybody sees himself"], ["short", "NO BREAKS", "the next wave comes at once"], ["one", "ALL FOR ONE", "teams: a hit costs everybody in the team a life"]];
/*INCLUDE ../core.js*/
/*INCLUDE ../survive.js*/
Object.assign(SETTINGS, { sv_staminajumpcost: 0, sv_staminalandcost: 0 }); Object.assign(game, { wave: undefined, waves: 0, last: "" });
const A = MAP.half, N = MAP.cells, S = 2 * A / N, RUN = 200;        // half of the square, cells in a row, size of a cell, how fast somebody runs who looks around (250 is the most)
const LEVEL = { easy: 0, normal: 2, hard: 5, insane: 8 }, LOW = [9, 15], HIGH = [58, 64], FULL = [4, 92], RED = [255, 50, 60], VIOLET = [190, 90, 255], DIM = .28, FREE = [70, 90, 140], FIRE = [255, 70, 50], SAFE = [70, 230, 120];
const cellAt = i => [-A + S * (i % N + .5), -A + S * (Math.floor(i / N) + .5)], ease = (t, a) => t <= 0 ? 0 : t < a ? t * t / (2 * a) : t - a / 2;        // seconds of full speed, when it needs `a` seconds to get fast

// ---------------------------------------------------------------- waves. make(level) -> { kind, text, long, beams(t) }. beams = everything that shines t seconds after the start: { n = entity, x, y, yaw, half = half length, z = [low, high], hot }. Nothing in here looks at the clock of the game: the simulator plays them ahead
const WAVES = {
    /** bars over the whole square: red ones are low (jump), violet ones high (duck) */
    sweep(l) {
        const n = Math.min(MAP.bars, 4 + Math.floor(l / 2)), v = 250 + 22 * Math.min(l, 9), gap = Math.max(1.05, 1.7 - .07 * l), axis = random(0, 1), dir = pick([-1, 1]), high = Array.from({ length: n }, (_, i) => i > 0 && Math.random() < .4), warn = 1.3;
        return { kind: "sweep", text: "JUMP  -  violet: DUCK", long: warn + gap * (n - 1) + 2 * A / v + .1, beams: t => high.flatMap((h, i) => { const s = t - warn - gap * i, at = dir * (-A + Math.max(0, s) * v); return s < -warn || Math.abs(at) > A + .1 ? [] : [{ n: "bar_" + i, x: axis ? at : 0, y: axis ? 0 : at, yaw: axis ? 90 : 0, half: A, z: h ? HIGH : LOW, hot: s > 0 }]; }) };
    },
    /** walls of light with one hole. The next hole is never further than somebody can run */
    gates(l) {
        const n = MAP.gates - (l < 2 ? 1 : 0), v = 165 + 7 * Math.min(l, 9), gap = Math.max(1.9, 2.8 - .1 * l), axis = random(0, 1), dir = pick([-1, 1]), warn = 2.6, reach = Math.floor((gap - .7) * RUN / S), holes = []; let at = random(1, N - 3);
        for (let i = 0; i < n; i++) { holes.push(i ? [at] : [1, Math.floor(N / 2) - 1, N - 3]); if (!i) { at = pick(holes[0]); holes[0].splice(0, 3, at, at < N / 2 - 1 ? N - 3 : 1); at = Math.floor(N / 2) - 1; } else { let next; do next = clamp(at + random(-reach, reach), 0, N - 2); while (next === at); at = next; } }
        return { kind: "gates", text: "THROUGH THE HOLE", long: warn + gap * (n - 1) + 2 * A / v + .1, beams: t => holes.flatMap((h, i) => { const s = t - warn - gap * i, d = dir * (-A + Math.max(0, s) * v); if (s < -warn || Math.abs(d) > A + .1) return []; const out = []; for (let k = 0; k < N; k++) if (!h.some(q => k === q || k === q + 1)) { const c = -A + S * (k + .5); out.push({ n: `gate_${i}_${k}`, x: axis ? d : c, y: axis ? c : d, yaw: axis ? 90 : 0, half: S / 2, z: FULL, hot: s > 0 }); } return out; }) };
    },
    /** arms that turn around the middle, low and high ones */
    spin(l) {
        const n = l < 3 ? 2 : l < 7 ? 3 : 4, pass = Math.max(1.05, 1.75 - .08 * l), v = 360 / n / pass * pick([-1, 1]), high = Array.from({ length: n }, (_, i) => i > 0 && l > 1 && Math.random() < .5), a0 = random(0, 359), warn = 1.6;
        return { kind: "spin", text: "JUMP  -  violet: DUCK", long: 11 + l * .4, beams: t => high.map((h, i) => { const a = a0 + 360 / n * i + v * ease(t - warn, 1.5), r = a * Math.PI / 180; return { n: "arm_" + i, x: A / 2 * Math.cos(r), y: A / 2 * Math.sin(r), yaw: a, half: A / 2, z: h ? HIGH : LOW, hot: t > warn }; }) };
    },
    /** high walls that turn like the hands of a clock: run with them, near the middle it is easy */
    clock(l) {
        const n = l < 4 ? 2 : 3, v = (26 + 2 * Math.min(l, 9)) * pick([-1, 1]), a0 = random(0, 359), warn = 2.2, back = l > 3 ? 6 : 99;
        return { kind: "clock", text: "RUN WITH THE CLOCK", long: 11, beams: t => { const s = t - warn, w = s < back ? ease(s, 1.5) : ease(back, 1.5) - Math.max(0, ease(s - back - 1, 1.5)); return Array.from({ length: n }, (_, i) => { const a = a0 + 360 / n * i + v * w, r = a * Math.PI / 180; return { n: "hand_" + i, x: A / 2 * Math.cos(r), y: A / 2 * Math.sin(r), yaw: a, half: A / 2, z: FULL, hot: s > 0 }; }); } };
    },
    /** cells get red, then light comes out of them. From every place a free cell is near enough */
    cells(l) {
        const n = 4 + Math.min(4, Math.floor(l / 2)), warn = Math.max(1.05, 1.9 - .09 * l), fire = .55, step = warn + fire + .25, far = (warn - .45) * RUN, maps = Array.from({ length: n }, () => burning(far));
        return { kind: "cells", text: "RED FLOOR BURNS", long: step * n, cells: t => { const k = Math.floor(t / step), s = t - k * step; return k < n && k >= 0 ? { map: maps[k], state: s < warn ? 1 : s < warn + fire ? 2 : 0, left: warn - s } : undefined; }, beams: () => [] };
    },
    /** the eye opens: whoever moves is hit */
    freeze(l) {
        const n = 3 + Math.min(3, Math.floor(l / 3)), times = []; let t = 1.6; for (let i = 0; i < n; i++) { times.push(t); t += 1.3 + random(8, 22) / 10; }
        return { kind: "freeze", text: "RUN, but at RED do not move", long: t - .8, beams: () => [], eye: s => { const k = times.findIndex(q => s > q - .75 && s < q + 1.2); return k < 0 ? 0 : s < times[k] ? 1 : 2; } };
    },
};
/** which cells burn. far = from every cell a free one must be nearer than this */
function burning(far) {
    const make = pick([() => { const k = random(0, 1); return (x, y) => (x + y) % 2 === k; }, () => { const k = random(0, 2), a = random(0, 1); return (x, y) => (a ? x : y) % 3 !== k; }, () => { const k = random(0, 1); return (x, y) => Math.floor(Math.max(Math.abs(x - (N - 1) / 2), Math.abs(y - (N - 1) / 2))) % 2 === k; }, () => () => Math.random() < .72, () => { const k = random(0, 1); return (x, y) => (Math.floor(x / 2) + Math.floor(y / 2)) % 2 === k; }])(), m = Array.from({ length: N * N }, (_, i) => !!make(i % N, Math.floor(i / N)));
    for (let i = 0; i < N * N; i++) if (m[i] && !m.some((b, j) => !b && distance(i, j) <= far)) m[i] = false; return m;
}
const distance = (i, j) => Math.max(0, Math.hypot((i % N) - (j % N), Math.floor(i / N) - Math.floor(j / N)) * S - S / 2 + 14);

// ---------------------------------------------------------------- hits. A slim body against the line of the beam
/** at = feet, high = height of the body */
function beamHits(b, at, high) {
    if (!b.hot || at[2] + 3 > b.z[1] || at[2] + high < b.z[0]) return false; const a = b.yaw * Math.PI / 180, dx = at[0] - b.x, dy = at[1] - b.y, along = dx * Math.cos(a) + dy * Math.sin(a), side = -dx * Math.sin(a) + dy * Math.cos(a); return Math.abs(along) < b.half + 6 && Math.abs(side) < 11;
}
const cellOf = at => { const x = Math.floor((at[0] + A) / S), y = Math.floor((at[1] + A) / S); return x < 0 || y < 0 || x >= N || y >= N ? -1 : x + y * N; };
function burns(w, t, at) { const c = w.cells?.(t); return c?.state === 2 && at[2] < 90 && !!c.map[cellOf(at)]; }
const bodyOf = p => p.pawn.IsDucked() ? 50 : 68;
function runWave(dt) {
    if (game.phase !== "run") return; if (!game.wave) { if (now >= game.nextAt) nextWave(); return; }
    const w = game.wave, t = now - w.at, was = t - dt;
    for (const p of active()) if (canHit(p)) {
        const high = bodyOf(p), from = p.was ?? p.at; let hit; for (let k = 1; k <= 3 && !hit; k++) { const q = blend(from, p.at, k / 3); hit = w.beams(was + dt * k / 3).some(b => beamHits(b, q, high)); }
        if (hit) struck(p, "the light got you"); else if (burns(w, t, p.at)) struck(p, "the floor burned"); else if (w.eye?.(t) === 2) { const v = p.pawn.GetAbsVelocity(); if (Math.hypot(v.x, v.y) > 40 || Math.abs(v.z) > 60) struck(p, "you moved"); }
    }
    for (const p of game.list) p.was = [...p.at];
    if (w.eye) { const e = w.eye(t); if (e !== w.old) { w.old = e; if (e === 1) { big(undefined, "STOP", "", .7); sound("warn"); } if (e === 2) sound("eye"); if (!e) sound("free"); lights(e === 2 ? RED : e ? [255, 200, 60] : SAFE, 1.6); } }
    if (w.cells) { const s = w.cells(t)?.state; if (s !== w.old) { w.old = s; if (s === 1) sound("warn"); if (s === 2) sound("fire"); } }
    if (t > w.long) endWave();
}
const allowedWaves = () => Object.keys(WAVES).filter(k => options.adv[k] === "on" && (options.play.order === "mixed" || (options.play.order === "only jumping") === ["sweep", "spin"].includes(k)));
const level = () => LEVEL[options.play.speed] + game.waves * .5;
function nextWave() { let l = allowedWaves(); if (!l.length) l = ["sweep"]; if (l.length > 1) l = l.filter(k => k !== game.last); const kind = game.force ?? pick(l); game.last = kind; game.wave = WAVES[kind](Math.floor(level())); game.wave.at = now; game.waves++; big(undefined, `WAVE ${game.waves}`, game.wave.text, 1.4); sound("wave"); }
function endWave() { game.wave = undefined; game.nextAt = now + (options.mods.has("short") ? .15 : 1.4); for (const p of active()) p.score++; lights(WHITE, 1); sound("free"); }

// ---------------------------------------------------------------- what you see
function runLook() {
    const w = game.phase === "run" ? game.wave : undefined, t = w ? now - w.at : 0, on = new Set(), dark = options.mods.has("blink") && now % 1.6 > 1.15;
    for (const b of w?.beams(t) ?? []) { on.add(b.n); const c = b.z === HIGH ? VIOLET : RED, k = b.hot ? 1 : DIM + .2 * Math.sin(now * 14), first = !sent["s" + b.n]; glide(b.n, [b.x, b.y, b.z === FULL ? 0 : (b.z[0] + b.z[1]) / 2], first, [0, b.yaw, 0]); sent["s" + b.n] = true; visible(b.n, !(dark && b.hot)); paint(b.n, c.map(q => q * k)); }
    for (const n of MAP.beams) if (!on.has(n)) { visible(n, false); sent["s" + n] = false; }
    const c = w?.cells?.(t), eye = w?.eye?.(t) ?? 0, idle = !running();
    for (let i = 0; i < N * N; i++) { const [x, y] = [i % N, Math.floor(i / N)], hot = c?.state && c.map[i]; paint("cell_" + i, hot ? c.state === 2 ? FIRE : c.left < .4 && now % .16 < .08 ? [255, 190, 90] : [190, 30, 40] : c?.state ? SAFE.map(q => q * .55) : eye === 2 ? [150, 20, 30] : eye === 1 ? [150, 110, 30] : idle ? idleColor(x, y) : FREE); visible("fire_" + i, c?.state === 2 && c.map[i]); }
    visible("fence", options.adv.fence === "on");
}
/** nobody plays: slow rings of light run over the floor. Only every tenth of a second */
const idleColor = (x, y) => { const k = .5 + .5 * Math.sin(Math.hypot(x - (N - 1) / 2, y - (N - 1) / 2) * 1.3 - Math.floor(now * 8) / 8 * 1.6); return [Math.round(6 * (6 + 10 * k)), Math.round(6 * (9 + 13 * k)), Math.round(6 * (20 + 20 * k))]; };
/** bots of the test: they jump, duck is not possible for them, and look for the green cells */
function runBots() {
    const w = game.wave; if (game.phase !== "run" || !w) return; const t = now - w.at;
    for (const p of active()) if (p.bot && grounded(p)) { const c = w.cells?.(t); if (c?.state === 1 && c.map[cellOf(p.at)]) { let to, best = 1e9; c.map.forEach((b, i) => { const d = b ? 1e9 : distance(cellOf(p.at), i); if (d < best) { best = d; to = cellAt(i); } }); if (to) { const d = Math.hypot(to[0] - p.at[0], to[1] - p.at[1]) || 1; p.pawn.Teleport({ velocity: V((to[0] - p.at[0]) / d * 230, (to[1] - p.at[1]) / d * 230, 0) }); } } else if (w.beams(t + .3).some(b => b.z === LOW && beamHits(b, p.at, 68)) && Math.random() < .5) p.pawn.Teleport({ velocity: V(0, 0, 301) }); }
}

// ---------------------------------------------------------------- game
const rules = {
    name: "LASERS", first: "stay out of the light", go: "GO", about: () => "Wave after wave, always faster. The last one wins.", places: n => { const k = Math.ceil(Math.sqrt(n)); return Array.from({ length: n }, (_, i) => [k < 2 ? 0 : -A * .6 + 1.2 * A * (i % k) / (k - 1), k < 2 ? 0 : -A * .6 + 1.2 * A * Math.floor(i / k) / (k - 1), 4]); },
    begin: () => Object.assign(game, { wave: undefined, waves: 0, last: "", nextAt: 0 }), run: () => { game.nextAt = now + .8; }, close: () => { game.wave = undefined; game.force = undefined; }, report: () => `${game.waves} waves`, won: p => `${p?.score ?? 0} waves`, own: p => `${p.score} waves survived`, pace: () => String(game.waves),
};
const back = () => [random(-A / 3, A / 3), random(-A / 3, A / 3), 4];
const game_ = survive({
    near: p => Math.abs(p.at[0]) < 1200 && Math.abs(p.at[1]) < 1300 && Math.abs(p.at[2]) < 1200,
    help: ["Stay out of the light. No lives left: you are out.", "RED beam: jump over it. VIOLET beam: duck under it.", "Walls of light have one hole. Clock hands: run with them.", "Red floor burns in a moment. Run to the green.", "STOP: do not move at all until the floor is blue again.", "To play: walk into the waiting room. The golden desk starts it."],
    reset: () => { forgetSent(); runLook(); }, tick: { game: runGame, wave: runWave, bots: runBots, players: () => runBorders(p => p.at[2] < MAP.low || Math.max(Math.abs(p.at[0]), Math.abs(p.at[1])) > A + 120, p => Math.abs(p.at[0]) < A + 20 && Math.abs(p.at[1]) < A + 20 && p.at[2] > -60, back), look: runLook, screens: runScreens },
    tests: Object.fromEntries(Object.keys(WAVES).map(k => [k, p => { if (game.phase !== "run") return hint(p, "Only in a game"); game.force = k; game.wave = undefined; game.nextAt = now + .5; }])),
});
run();
