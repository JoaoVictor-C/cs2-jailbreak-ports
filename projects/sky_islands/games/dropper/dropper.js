// Dropper: everybody falls through the same shaft and steers around what is in the way. Every round is new and faster. Last one wins. Shapes come from build_dropper.py.
import { Instance, Console, Entities, CSInputs, CSDamageTypes, CSDamageFlags, CustomCameraMode, CSMoveType } from "cs_script/point_script";

const GAME = "dropper", MAP = /*MAPDATA*/{};
const DEBUG = true;             // tab TEST, bots, dead players come back
const O = [0, 0, 0];            // middle of the floor that opens. The final map moves it
const PLAY = [["mode", "Mode", ["last one", "teams"]], ["speed", "Difficulty", ["easy", "normal", "hard", "insane"], "normal"], ["lives", "Lives", ["1", "2", "3", "5"], "3"], ["safe", "How many can be safe", ["1", "3", "5", "half"]], ["damage", "Losers: damage", ["none", "25", "50", "deadly"]]];
const ADV = [["move", "Obstacles move", ["on", "off"]], ["faster", "Every round faster", ["on", "off"]], ["layers", "Obstacles", ["6", "8", "10"], "8"], ["steer", "Steering", ["normal", "quick"]], ["count", "Countdown", ["4", "6"]]];
const MODS = [["dark", "DARK", "the rings of light are off"], ["camera", "FROM BEHIND", "everybody sees himself"], ["mirror", "MIRROR", "left is right and right is left"], ["one", "ALL FOR ONE", "teams: a hit costs everybody in the team a life"]];
/*INCLUDE ../core.js*/
/*INCLUDE ../survive.js*/
Object.assign(game, { round: 0, layers: [], state: "" });
const LEVEL = { easy: [420, 0], normal: [520, 1], hard: [640, 3], insane: [780, 5] }, BODY = 15, TALL = 60, turnPoint = (x, y, a) => [x * Math.cos(a) + y * Math.sin(a), y * Math.cos(a) - x * Math.sin(a)];
/** is a body (circle of 15) at x, y in the way of the obstacle? x, y = seen from the obstacle */
const HITS = { bar: (x, y) => Math.abs(y) < 34 + BODY, cross: (x, y) => Math.abs(y) < 34 + BODY || Math.abs(x) < 34 + BODY, half: (x, y) => y > -BODY, hole: (x, y) => Math.hypot(x, y) > 150 - BODY, pillar: (x, y) => Math.hypot(x, y) < 200 + BODY, slot: (x, y) => Math.abs(y) > (MAP.r - 6) * Math.sin(20 * Math.PI / 180) - BODY };
/** where an obstacle is at a time: [x, y, angle] */
function placeOf(l, t) { const m = options.adv.move === "on" ? 1 : 0, a = l.a + l.w * t * m; if (l.kind === "hole") { const d = 130; return [Math.cos(a) * d, Math.sin(a) * d, 0]; } if (l.kind === "pillar") { const d = 175; return [Math.cos(a) * d, Math.sin(a) * d, 0]; } return [0, 0, a]; }
const blocks = (l, x, y, t) => { const [px, py, a] = placeOf(l, t); return HITS[l.kind](...turnPoint(x - px, y - py, a)); };
function build() {
    const n = +options.adv.layers, hard = LEVEL[options.play.speed][1] + (options.adv.faster === "on" ? game.round - 1 : 0), pool = game.force ? Array.from({ length: Math.min(n, MAP.kinds[game.force]) }, (_, i) => [game.force, i]) : mixed(Object.entries(MAP.kinds).flatMap(([k, c]) => Array.from({ length: c }, (_, i) => [k, i]))).slice(0, n), w = Math.min(1.5, .35 + .1 * hard);
    game.layers = pool.map(([kind, i], j) => ({ kind, name: `${kind}_${i}`, z: -(900 + (MAP.deep - 1500) * j / Math.max(1, pool.length - 1)), a: Math.random() * 6.283, w: (Math.random() < .5 ? -1 : 1) * w * (kind === "hole" || kind === "pillar" ? .9 : 1) * (.6 + .5 * Math.random()) }));
}
const speed = () => Math.min(1050, LEVEL[options.play.speed][0] + (options.adv.faster === "on" ? 35 * (game.round - 1) : 0));
const spot = (i, n) => { const k = i < 12 ? 0 : i < 22 ? 1 : 2, c = [Math.min(n, 12), Math.min(n - 12, 10), n - 22][k], j = i - [0, 12, 22][k], r = n < 2 ? 0 : [250, 160, 70][k]; return [r * Math.cos(6.283 * j / c), r * Math.sin(6.283 * j / c), 4]; };
function round() { game.round++; build(); game.began2 = undefined; game.state = "wait"; for (const l of game.layers) visible(l.name, true); active().forEach((p, i, l) => { p.down = p.flying = false; p.vx = p.vy = 0; if (game.round > 1) move(p, spot(i, l.length), 90); }); visible("trap", true); for (const p of active()) big(p, "ROUND " + game.round, "W A S D: steer", 1.4); later(1.7, () => { visible("trap", false); sound("open"); game.state = "fall"; game.began2 = now; for (const p of active()) p.flying = true; }); }
function endRound() { game.state = "over"; for (const p of active()) p.score = game.round; later(1.2, () => { for (const l of game.layers) visible(l.name, false); if (game.phase === "run") round(); }); }
function land(p) { p.down = true; p.flying = false; sound("land", p.at); result(p, true, "THROUGH", "", 1); const i = game.list.indexOf(p); move(p, MAP.watch[i % MAP.watch.length], 90); }
function runFall(dt) {
    const t = now - (game.began2 ?? now); if (game.state === "wait" || game.state === "fall") for (const l of game.layers) { const [x, y, a] = placeOf(l, t); glide(l.name, [x, y, l.z], false, [0, a * 180 / Math.PI, 0]); }
    if (game.phase !== "run" || game.state !== "fall") return; const v = speed(), side = options.adv.steer === "quick" ? 420 : 310, m = options.mods.has("mirror") ? -1 : 1;
    for (const p of active()) if (p.flying) {
        const key = k => p.pawn.IsInputPressed(CSInputs[k]) ? 1 : 0, yaw = p.pawn.GetEyeAngles().yaw * Math.PI / 180, f = key("FORWARD") - key("BACK"), r = (key("RIGHT") - key("LEFT")) * m, n = Math.hypot(f, r) || 1; let wx = (Math.cos(yaw) * f + Math.sin(yaw) * r) / n * side, wy = (Math.sin(yaw) * f - Math.cos(yaw) * r) / n * side; if (p.bot) [wx, wy] = steerBot(p, t, side, v);
        const k = 1 - Math.exp(-9 * dt); p.vx += (wx - p.vx) * k; p.vy += (wy - p.vy) * k; const d = Math.hypot(p.at[0], p.at[1]); if (d > MAP.r - 22 && p.vx * p.at[0] + p.vy * p.at[1] > 0) { const q = (p.vx * p.at[0] + p.vy * p.at[1]) / (d * d); p.vx -= q * p.at[0]; p.vy -= q * p.at[1]; }
        p.pawn.Move({ velocity: V(p.vx, p.vy, -Math.min(v, 120 + 900 * t)) }); const z = p.at[2], was = p.wasZ ?? z; p.wasZ = z; for (const l of game.layers) if (was + TALL > l.z - 10 && z < l.z + 10 && canHit(p) && blocks(l, p.at[0], p.at[1], t)) { struck(p, "watch out"); break; }
        if (!p.out && z < -MAP.deep + 60) { p.wasZ = undefined; land(p); } }
    if (!active().some(p => p.flying)) endRound();
}
/** bots of the test look for the nearest free place at the next obstacle */
function steerBot(p, t, side, v) { const l = game.layers.find(q => q.z < p.at[2] + 40); if (!l) return [0, 0]; const when = t + Math.max(0, p.at[2] - l.z) / v; let best, d0 = 1e9; for (let i = 0; i < 40; i++) { const r = MAP.r * .9 * Math.sqrt((i + .5) / 40), a = i * 2.4, x = r * Math.cos(a), y = r * Math.sin(a), d = Math.hypot(x - p.at[0], y - p.at[1]); if (d < d0 && !blocks(l, x * 1.0, y * 1.0, when) && !blocks(l, x + 14, y, when) && !blocks(l, x - 14, y, when)) { d0 = d; best = [x, y]; } } if (!best) return [0, 0]; const k = Math.min(1, d0 / 20) * side / (d0 || 1); return [(best[0] - p.at[0]) * k, (best[1] - p.at[1]) * k]; }
function runLook() { const on = !options.mods.has("dark"); for (let i = 0; i < 14; i++) { visible("light_" + i, on); if (on) { const k = game.state === "fall" ? .5 + .5 * Math.sin(now * 5 - i * .9) : .5 + .5 * Math.sin(now * .8 + i * .5); paint("light_" + i, blend([255, 190, 90], [120, 170, 255], Math.round(k * 8) / 8)); } } paint("goal", [255, 226, 150]); }
const rules = {
    name: "DROPPER", first: "the floor opens", go: "GO", about: () => "Fall and steer. Every round faster, the last one wins.", places: n => Array.from({ length: n }, (_, i) => spot(i, n)), begin: () => { Object.assign(game, { round: 0, layers: [], state: "" }); for (const p of game.list) p.wasZ = undefined; }, run: round, close: () => { for (const [k, n] of Object.entries(MAP.kinds)) for (let i = 0; i < n; i++) visible(`${k}_${i}`, false); visible("trap", true); Object.assign(game, { layers: [], state: "", force: undefined }); },
    report: () => `round ${game.round}`, won: p => `${p?.score ?? 0} rounds`, own: p => p.flying ? `${Math.max(0, Math.round((p.at[2] + MAP.deep) / 40))} m to go` : p.down ? "through, wait" : `${p.score} rounds done`, pace: () => String(game.round),
};
const game_ = survive({
    near: p => Math.abs(p.at[0]) < 1200 && Math.abs(p.at[1]) < 1300 && p.at[2] < 1200 && p.at[2] > -MAP.deep - 600,
    help: ["The floor opens and everybody falls.", "W A S D: steer. Look down to see what comes.", "Red, blue and violet things hurt: one life.", "Every round is new and a little faster.", "The last one wins.", "To play: walk into the waiting room. The golden desk starts it."],
    reset: () => { forgetSent(); rules.close(); runLook(); }, tick: { game: runGame, fall: runFall, look: runLook, borders: () => runBorders(p => !p.flying && !p.down && p.at[2] < -120, p => Math.hypot(p.at[0], p.at[1]) < MAP.r + 5 && p.at[2] < 60, () => [0, 0, 4]), screens: runScreens },
    tests: Object.fromEntries(Object.keys(MAP.kinds).map(k => [k, p => { game.force = k; hint(p, "From the next round: only " + k); }])),
});
run();
