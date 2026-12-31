// Maze: new walls in every round, some of them move while people are inside. Places come from build_maze.py.
import { Instance, Console, Entities, CSInputs, CSDamageTypes, CSDamageFlags, CustomCameraMode, CSMoveType } from "cs_script/point_script";

const GAME = "maze", MAP = /*MAPDATA*/{};
const DEBUG = true;             // tab TEST, bots, dead players come back
const O = [0, 0, 0];            // middle of the maze. The final map moves it
const PLAY = [["mode", "Mode", ["to the middle", "all together", "hunted"]], ["minutes", "Minutes", ["2", "3", "4", "1"]], ["lives", "Lives (hunted)", ["1", "2", "3"], "2"], ["safe", "How many are safe", ["1", "3", "5", "half"], "3"], ["speed", "Difficulty", ["easy", "normal", "hard"], "normal"], ["damage", "Losers: damage", ["none", "25", "50", "deadly"]]];
const ADV = [["move", "Walls move every", ["30 s", "20 s", "45 s", "never"]], ["much", "How many walls move", ["8", "14", "4"]], ["loops", "Ways around", ["some", "many", "none"]], ["bulls", "Minotaurs", ["1", "2", "3"]], ["light", "Light over the goal", ["on", "off"]], ["count", "Countdown", ["4", "6"]]];
const MODS = [["storm", "WALLS GO MAD", "they move every 8 seconds"], ["fog", "NO TIME SHOWN", "nobody knows how long it takes"]];
/*INCLUDE ../core.js*/
/*INCLUDE ../survive.js*/
const N = MAP.n, C = MAP.cell, EAST = N * (N - 1), EDGES = EAST * 2, mz = { open: Array(EDGES).fill(true), z: Array(EDGES).fill(-1), warn: new Map(), goal: [5, 5], bulls: [] }, game_modes = { middle: () => options.play.mode === "to the middle", hunted: () => options.play.mode === "hunted", together: () => options.play.mode === "all together" };
const cellAt = (x, y) => [-MAP.half + C * (x + .5), -MAP.half + C * (y + .5)], cellOf = at => [clamp(Math.floor((at[0] + MAP.half) / C), 0, N - 1), clamp(Math.floor((at[1] + MAP.half) / C), 0, N - 1)], id = (x, y) => y * N + x;
/** the wall between a field and its neighbor (0 east, 1 north, 2 west, 3 south). -1 = the outside wall */
function edgeOf(x, y, d) { if (d === 2) return x ? edgeOf(x - 1, y, 0) : -1; if (d === 3) return y ? edgeOf(x, y - 1, 1) : -1; if (d === 0) return x < N - 1 ? y * (N - 1) + x : -1; return y < N - 1 ? EAST + y * N + x : -1; }
const STEP = [[1, 0], [0, 1], [-1, 0], [0, -1]], sides = e => { if (e < EAST) { const y = Math.floor(e / (N - 1)), x = e % (N - 1); return [[x, y], [x + 1, y]]; } const k = e - EAST, y = Math.floor(k / N), x = k % N; return [[x, y], [x, y + 1]]; };
/** how far every field is from one of them */
function spread([x, y], open = mz.open) { const far = Array(N * N).fill(-1), q = [[x, y]]; far[id(x, y)] = 0; for (let i = 0; i < q.length; i++) { const [a, b] = q[i]; for (let d = 0; d < 4; d++) { const e = edgeOf(a, b, d); if (e < 0 || !open[e]) continue; const n = [a + STEP[d][0], b + STEP[d][1]]; if (far[id(...n)] < 0) { far[id(...n)] = far[id(a, b)] + 1; q.push(n); } } } return far; }
function dig() {
    const open = Array(EDGES).fill(false), seen = new Set(), stack = [[random(0, N - 1), random(0, N - 1)]]; seen.add(id(...stack[0])); while (stack.length) { const [x, y] = stack.at(-1), l = [0, 1, 2, 3].filter(d => edgeOf(x, y, d) >= 0 && !seen.has(id(x + STEP[d][0], y + STEP[d][1]))); if (!l.length) { stack.pop(); continue; } const d = pick(l), n = [x + STEP[d][0], y + STEP[d][1]]; open[edgeOf(x, y, d)] = true; seen.add(id(...n)); stack.push(n); }
    const more = { none: 0, some: 7, many: 24 }[options.adv.loops]; for (const e of mixed([...Array(EDGES).keys()].filter(e => !open[e])).slice(0, more)) open[e] = true; return open;
}
/** the best of twelve mazes: the longest way for the one who starts nearest, and long ways for all */
function longest(starts) { let best, most = -1; for (let i = 0; i < 12; i++) { const open = dig(), far = spread(mz.goal, open), l = starts.map(c => far[id(...c)]), k = Math.min(...l) * 2 + l.reduce((a, b) => a + b) / l.length; if (k > most) { most = k; best = open; } } return best; }
/** some walls go up, others down. A wall only closes when still every field can be reached, and never on somebody */
function shift() {
    const next = [...mz.open], n = +options.adv.much, near_ = e => { const [a, b] = sides(e), p = cellAt(...a), q = cellAt(...b), m = [(p[0] + q[0]) / 2, (p[1] + q[1]) / 2]; return [...active(), ...mz.bulls].some(k => Math.hypot(k.at[0] - m[0], k.at[1] - m[1]) < 90); }; let up = 0, down = 0;
    for (const e of mixed([...Array(EDGES).keys()])) { if (next[e] && up < n / 2 && !near_(e)) { next[e] = false; if (spread([0, 0], next).includes(-1)) next[e] = true; else up++; } else if (!next[e] && down < n / 2) { next[e] = true; down++; mz.fresh = e; } if (up + down >= n) break; }
    mz.warn = new Map(next.map((o, e) => [e, o]).filter(([e, o]) => o !== mz.open[e])); sound("wall"); later(2, () => { for (const [e, o] of mz.warn) mz.open[e] = o || near_(e); mz.warn.clear(); mz.settle = now + 1; sound("wall"); });
}
function runWalls(dt) {
    const up = running(); visible("gate", up); for (let e = 0; e < EDGES; e++) { const to = !up || mz.open[e] ? -1 : 0, z = mz.z[e]; if (z !== to) mz.z[e] = to > z ? Math.min(to, z + dt * 1.7) : Math.max(to, z - dt * 1.7); const on = mz.z[e] > -.995; visible("w_" + e, on); if (on) { const [a, b] = sides(e), p = cellAt(...a), q = cellAt(...b); glide("w_" + e, [(p[0] + q[0]) / 2, (p[1] + q[1]) / 2, mz.z[e] * (MAP.h + 2)]); paint("w_" + e, mz.warn.has(e) && Math.floor(now * 6) % 2 ? [255, 110, 90] : [255, 255, 255]); } }
    if (now < (mz.settle ?? 0)) for (const p of active()) for (let d = 0, c = cellOf(p.at); d < 4; d++) { const e = edgeOf(...c, d), m = cellAt(...c); if (e >= 0 && !mz.open[e] && (d % 2 ? Math.abs(p.at[1] - m[1]) : Math.abs(p.at[0] - m[0])) > C / 2 - 21 && Math.sign(STEP[d][d % 2]) === Math.sign(p.at[d % 2] - m[d % 2])) move(p, [d % 2 ? p.at[0] : m[0] + STEP[d][0] * 36, d % 2 ? m[1] + STEP[d][1] * 36 : p.at[1], p.at[2] + 1]); }
    if (game.phase === "run" && now > mz.next) { mz.next = now + (options.mods.has("storm") ? 8 : parseInt(options.adv.move) || 1e9); shift(); }
}
const NEED = () => game.alone ? 1 : clamp(options.play.safe === "half" ? Math.ceil(game.size / 2) : +options.play.safe, 1, Math.max(1, game.size - 1)), arrived = () => active().filter(p => p.home);
function runGoal() {
    const [x, y] = cellAt(...mz.goal), on = running(); visible("goal", true); visible("beam", on && options.adv.light === "on"); glide("goal", [x, y, 1]); glide("beam", [x, y, 1]); paint("goal", Math.floor(now * 2) % 2 ? [255, 215, 90] : [255, 240, 190]); if (game.phase !== "run") return;
    for (const p of active()) if (!p.home && Math.hypot(p.at[0] - x, p.at[1] - y) < 44) { p.home = 1000 - arrived().length; const k = 1001 - p.home; sound("goal", p.at); effect("confetti", 6, add(p.at, [0, 0, 60]), 2.5); result(p, true, game_modes.middle() ? `PLACE ${k}` : "YOU ARE OUT", clockText(now - game.ran), 2); p.score = k; later(1.2, () => { if (still(p) && playing(p)) move(p, MAP.watch[(k * 3) % MAP.watch.length], 90); }); }
}
const clockText = t => `${Math.floor(t / 60)}:${String(Math.floor(t % 60)).padStart(2, "0")}`;
// ---- the Minotaur walks from field to field to the nearest one. Slower than a runner, but it never stops
const FAST = { easy: 135, normal: 170, hard: 205 };
function runBulls(dt) {
    for (let i = 0; i < 3; i++) visible("bull_" + i, !!mz.bulls[i]); if (game.phase !== "run") return; mz.bulls.forEach((b, i) => {
        const prey = active().filter(p => !p.home && now > (p.free ?? 0)); if (now < b.rest) return; const goal = b.to ? cellAt(...b.to) : undefined; if (!goal || Math.hypot(goal[0] - b.at[0], goal[1] - b.at[1]) < 3) { const c = cellOf(b.at), far = spread(c), t = prey.map(p => [p, far[id(...cellOf(p.at))]]).filter(q => q[1] >= 0).sort((p, q) => p[1] - q[1])[mz.bulls.length > 1 && i && prey.length > i ? i : 0]?.[0] ?? prey[0], ways = [0, 1, 2, 3].filter(d => edgeOf(...c, d) >= 0 && mz.open[edgeOf(...c, d)]), back = t && spread(cellOf(t.at)); if (!ways.length) return; const d = t && options.play.speed !== "easy" || t && Math.random() < .7 ? ways.sort((p, q) => back[id(c[0] + STEP[p][0], c[1] + STEP[p][1])] - back[id(c[0] + STEP[q][0], c[1] + STEP[q][1])])[0] : pick(ways); if (t && id(...cellOf(t.at)) === id(...c)) b.to = undefined, b.chase = t; else { b.to = [c[0] + STEP[d][0], c[1] + STEP[d][1]]; b.chase = undefined; } }
        const g = b.chase ? [b.chase.at[0], b.chase.at[1]] : b.to ? cellAt(...b.to) : b.at, dx = g[0] - b.at[0], dy = g[1] - b.at[1], l = Math.hypot(dx, dy) || 1, k = Math.min(l, FAST[options.play.speed] * dt); if (b.chase) { const c = cellOf(b.at), m = cellAt(...c); b.at[0] = clamp(b.at[0] + dx / l * k, m[0] - 30, m[0] + 30); b.at[1] = clamp(b.at[1] + dy / l * k, m[1] - 30, m[1] + 30); if (id(...cellOf(b.chase.at)) !== id(...c) || b.chase.out || b.chase.home) { b.chase = undefined; b.to = c; } } else { b.at[0] += dx / l * k; b.at[1] += dy / l * k; }
        if (l > 1) b.yaw = Math.atan2(dy, dx) * 180 / Math.PI; glide("bull_" + i, [b.at[0], b.at[1], 3 * Math.abs(Math.sin(now * 7))], false, [0, Math.round(b.yaw ?? 0), 0]);
        for (const p of prey) if (Math.hypot(p.at[0] - b.at[0], p.at[1] - b.at[1]) < 50 && p.at[2] < 90) { sound("bull", p.at); b.rest = now + 1.5; b.to = cellOf(b.at); b.chase = undefined; struck(p, "the Minotaur"); if (!p.out) move(p, [...cellAt(...farFrom()), 4]); break; }
    });
}
/** a field far away from every Minotaur, but not the goal */
function farFrom() { const f = mz.bulls.map(b => spread(cellOf(b.at))), g = spread(mz.goal), l = mixed([...Array(N * N).keys()]).filter(i => g[i] > 6); return [i => i % N, i => Math.floor(i / N)].map(q => q((l.length ? l : [0]).sort((a, b) => Math.min(...f.map(k => k[b])) - Math.min(...f.map(k => k[a])))[0])); }
const RING = [...Array(N * N).keys()].map(i => [i % N, Math.floor(i / N)]).filter(([x, y]) => !x || !y || x === N - 1 || y === N - 1).sort((a, b) => Math.atan2(a[1] - 5, a[0] - 5) - Math.atan2(b[1] - 5, b[0] - 5));
const rules = {
    name: "MAZE", first: "find the light", go: "GO", about: () => game_modes.middle() ? "The first ones in the middle are safe." : game_modes.hunted() ? "Find the way out before the Minotaur finds you." : "Everybody who gets out in time is safe.", lines: undefined,
    places: n => { mz.warn.clear(); mz.next = 1e9; mz.bulls = []; const mid = game_modes.middle(); mz.goal = mid ? [5, 5] : pick([[0, 0], [N - 1, 0], [0, N - 1], [N - 1, N - 1]]); mz.open = longest(mid ? RING : [[5, 5], [4, 5], [5, 4], [6, 5], [5, 6]]); if (mid) return Array.from({ length: n }, (_, i) => [...cellAt(...RING[Math.floor(i * RING.length / Math.max(n, 1)) % RING.length]), 4]); const l = [...Array(N * N).keys()].map(i => [i % N, Math.floor(i / N)]).filter(c => c[0] > 2 && c[0] < 8 && c[1] > 2 && c[1] < 8).sort((a, b) => Math.hypot(a[0] - 5, a[1] - 5) - Math.hypot(b[0] - 5, b[1] - 5)); return Array.from({ length: n }, (_, i) => { const c = cellAt(...l[i % l.length]), k = Math.floor(i / l.length); return [c[0] + (k ? 34 : 0), c[1], 4]; }); },
    begin: () => {}, run: () => { game.ran = now; game.end = now + 60 * +options.play.minutes; mz.next = now + (options.mods.has("storm") ? 8 : parseInt(options.adv.move) || 1e9); if (game_modes.hunted()) { const far = spread([5, 5]), l = [...Array(N * N).keys()].filter(i => i !== id(...mz.goal)).sort((a, b) => far[b] - far[a]); mz.bulls = Array.from({ length: +options.adv.bulls }, (_, i) => { const c = l[i * 3]; return { at: cellAt(c % N, Math.floor(c / N)), rest: now + 3 }; }); } }, close: () => { mz.bulls = []; mz.warn.clear(); mz.next = 1e9; mz.goal = [5, 5]; },
    over: left => now > game.end || (game_modes.middle() ? arrived().length >= Math.min(NEED(), left.length) : left.length > 0 && left.every(p => p.home)) || game_modes.hunted() && !left.length, safe: l => game_modes.middle() ? undefined : Math.max(1, l.filter(p => p.home).length),
    report: () => `${arrived().length} of ${game.size} arrived`, won: p => p?.home ? `arrived as number ${1001 - p.home}` : "nobody arrived", own: p => { if (p.home) return "you made it"; const [x, y] = cellAt(...mz.goal); return `${Math.round(Math.hypot(p.at[0] - x, p.at[1] - y) / 40)} m to the light`; }, pace: () => game.phase !== "run" ? "" : options.mods.has("fog") ? "?" : clockText(Math.max(0, game.end - now)),
};
const game_ = survive({
    near: p => Math.abs(p.at[0]) < 1300 && p.at[1] > -1700 && p.at[1] < 1300 && Math.abs(p.at[2]) < 1200,
    help: ["Find the way to the light.", "Walls that shine red move in a moment.", "There is always a way, also after they moved.", "HUNTED: the Minotaur is slower than you, but it never stops.", "ALL TOGETHER: everybody who gets out in time is safe.", "To play: walk into the waiting room. The golden desk starts it."],
    reset: () => { forgetSent(); }, locked: key => running() && ["mode", "lives", "safe", "speed", "minutes"].includes(key), tick: { game: runGame, walls: runWalls, goal: runGoal, bulls: runBulls, borders: () => runBorders(p => !p.home && (p.at[2] < MAP.low || Math.abs(p.at[0]) > MAP.half + 40 || Math.abs(p.at[1]) > MAP.half + 40), p => p.team !== 3 && !p.home && Math.abs(p.at[0]) < MAP.half && Math.abs(p.at[1]) < MAP.half && p.at[2] > -60 && p.at[2] < 160, () => [...cellAt(...cellOf([0, 0])), 4]), screens: runScreens },
    tests: { shift: () => { if (game.phase === "run") mz.next = now; }, time: () => { if (game.phase === "run") game.end = now; }, goal: p => { if (game.phase === "run") move(p, [...cellAt(...mz.goal), 4]); } },
});
run();
