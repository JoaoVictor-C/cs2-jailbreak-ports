// Longjump: everybody jumps over the gap, next round back again, and the gap grows. Who falls or waits too long loses a life. Last one wins. Places come from build_longjump.py.
import { Instance, Console, Entities, CSInputs, CSDamageTypes, CSDamageFlags, CustomCameraMode, CSMoveType } from "cs_script/point_script";

const GAME = "longjump", MAP = /*MAPDATA*/{};
const DEBUG = true;             // tab TEST, bots, dead players come back
const O = [0, 0, 0];            // middle of the gap. The final map moves it
const PLAY = [["mode", "Mode", ["last one", "teams"]], ["speed", "Difficulty", ["easy", "normal", "hard"], "normal"], ["lives", "Lives", ["1", "2", "3", "5"], "2"], ["safe", "How many can be safe", ["1", "3", "5", "half"]], ["damage", "Losers: damage", ["none", "25", "50", "deadly"]]];
const ADV = [["time", "Seconds per jump", ["6", "8", "12"], "8"], ["grow", "The gap grows", ["slowly", "fast"]], ["hop", "Hold jump = hop", ["on", "off"]], ["count", "Countdown", ["4", "6"]]];
const MODS = [["moon", "MOON", "everybody jumps high and lands late"], ["camera", "FROM BEHIND", "everybody sees himself"], ["blind", "ONE JUMP", "who lands on his own side again loses a life"], ["one", "ALL FOR ONE", "teams: a fall costs everybody in the team a life"]];
/*INCLUDE ../core.js*/
/*INCLUDE ../survive.js*/
Object.assign(SETTINGS, { sv_staminajumpcost: 0, sv_staminalandcost: 0 }); Object.assign(game, { gone: 0, round: 0, widest: 0, from: 0, best: 0, who: "" });
const RED = [255, 60, 60], GOLDEN = [255, 215, 90], START = { easy: 0, normal: 2, hard: 5 }, gap = () => MAP.first + MAP.step * game.gone, removed = s => s ? Math.floor(game.gone / 2) : Math.ceil(game.gone / 2), edge = s => MAP.first / 2 + MAP.step * removed(s), signOf = s => s ? 1 : -1;
const spot = (s, i, n) => [n < 2 ? 0 : -MAP.half + 60 + (2 * MAP.half - 120) * (i % 16) / Math.min(15, Math.max(1, n - 1)), signOf(s) * (MAP.end - 50 - 70 * Math.floor(i / 16)), 4];
function look() { for (const s of [0, 1]) { for (let i = 0; i < MAP.n; i++) { visible(`piece_${s}_${i}`, i >= removed(s)); paint(`piece_${s}_${i}`, game.warn && i < removed(s) + (game.warn[s] ?? 0) && Math.floor(now * 6) % 2 ? RED : [255, 255, 255]); } glide("edge_" + s, [0, signOf(s) * edge(s), 0]); paint("edge_" + s, game.phase === "run" && !game.warn && s !== game.from ? [70, 230, 120] : GOLDEN); } }
/** one round: everybody stands at `from` and has to be on the other side when the time is over */
function round() { game.round++; game.warn = undefined; if (game.gone >= 2 * MAP.n) game.widest++; game.until = now + Math.max(1, +options.adv.time - game.widest); /* the widest gap: the time gets shorter, so every game ends */ game.list.forEach(p => { p.done = false; p.took = undefined; }); sound("go"); for (const p of active()) big(p, `${gap()} UNITS`, "jump over", 1.2); }
function endRound() {
    game.until = undefined; const late = active().filter(p => !p.done); for (const p of late) { struck(p, "too late"); if (!p.out) move(p, spot(1 - game.from, late.indexOf(p), late.length), game.from ? 90 : 270); } if (game.phase !== "run") return; for (const p of active()) p.score = game.round; game.from = 1 - game.from;
    const add = Math.min(2 * MAP.n - game.gone, options.adv.grow === "fast" ? 2 : 1), before = [0, 1].map(removed); game.gone += add; const after = [0, 1].map(removed); game.gone -= add; game.warn = [after[0] - before[0], after[1] - before[1]]; if (add) sound("crack", [0, 0, 60]);
    for (const p of active()) { p.free = now + 1.8; const y = p.at[1] * signOf(game.from); if (y < edge(game.from) + 40) hint(p, "Step back, the edge falls", 1.5); } later(1.7, () => { game.gone += add; if (add) sound("fall", [0, 0, 40]); round(); });
}
function runJumps() {
    look(); if (game.phase !== "run") return;
    for (const p of active()) {
        const s = p.at[1] < 0 ? 0 : 1, floor = grounded(p) && p.at[2] > -10; if (options.adv.hop === "on" && !p.bot) hop(p, true, 420);
        if (floor) { if (p.took && p.flew && s !== p.took.s) { const d = Math.abs(p.at[1] - p.took.y) + 32; result(p, true, `${d.toFixed(0)} units`, d > game.best ? "the best one" : "", 1.2); sound("land", p.at); if (d > game.best) { game.best = d; game.who = p.name.slice(0, 12); } } else if (p.flew && p.took && options.mods.has("blind") && s === p.took.s && s === game.from && game.until && !p.done && Math.abs(p.took.y) < edge(s) + 60) { struck(p, "one jump only"); } p.took = { s, y: p.at[1] }; p.flew = false; if (s !== game.from && game.until) p.done = true; }
        else p.flew = true;
        if (p.bot && floor && game.until && s === game.from && now > (p.botAt ?? 0)) { p.botAt = now + 2; const far = MAP.end - 60; move(p, [p.at[0], signOf(s) * (edge(s) + 4), 2]); later(.05, () => { if (still(p)) p.pawn.Teleport({ velocity: V(0, -signOf(s) * (gap() * 1.36 + 10 + Math.random() * 70 - 25), 301) }); }); }
    }
    if (game.until && (now > game.until || active().length && active().every(p => p.done))) endRound();
}
const rules = {
    name: "LONGJUMP", first: "jump over the gap", go: "GO", about: () => "Over the gap and back, always wider. The last one wins.", places: n => Array.from({ length: n }, (_, i) => spot(0, i, n)), begin: () => { Object.assign(game, { gone: START[options.play.speed], round: 0, widest: 0, from: 0, warn: undefined, until: undefined, best: 0, who: "" }); }, run: round, close: () => { Object.assign(game, { gone: 0, warn: undefined, until: undefined }); },
    report: () => `gap ${gap()}` + (game.best ? `, best ${game.best.toFixed(0)} ${game.who}` : ""), won: p => `${p?.score ?? 0} rounds, gap ${gap()}`, own: p => game.until ? p.done ? "good, wait" : `${Math.max(0, game.until - now).toFixed(0)} s to jump` : "the edge falls", pace: () => String(gap()),
};
const back = p => spot(1 - game.from, random(0, 15), 16);
const game_ = survive({
    near: p => Math.abs(p.at[0]) < 1200 && Math.abs(p.at[1]) < 1300 && Math.abs(p.at[2]) < 1200,
    help: ["Jump over the gap before the time is over.", "Next round you jump back, and the gap is wider.", "Longer: turn the mouse and press A or D in the air.", "Red edge: it falls in a moment, step back.", "Who falls or waits too long loses a life.", "To play: walk into the waiting room. The golden desk starts it."],
    reset: () => { forgetSent(); look(); }, tick: { game: runGame, jumps: runJumps, moon: dt => { if (options.mods.has("moon") && game.phase === "run") for (const p of active()) moon(p, dt); }, borders: () => runBorders(p => { if (p.at[2] > MAP.low) return false; if (game.until) p.done = true; return true; }, p => Math.abs(p.at[0]) < MAP.half && Math.abs(p.at[1]) < MAP.end + 5 && p.at[2] > -60, back), screens: runScreens },
    tests: { wide: () => { game.gone = Math.min(2 * MAP.n, game.gone + 2); }, time: () => { if (game.until) game.until = now; } },
});
run();
