// Slither. Everybody is a snake, seen from above. The snake goes where the player aims (or W A S D), SPACE or the left button is fast and costs length. The head must not touch another snake, its own body does not count. Places come from build_slither.py.
// The body of a snake lies where its head was: its parts never move. Only the head glides, and the last part jumps to the front. That keeps 30 long snakes cheap.
import { Instance, Console, Entities, CSInputs, CSDamageTypes, CSDamageFlags, CSMoveType, CustomCameraMode } from "cs_script/point_script";

const GAME = "slither", MAP = /*MAPDATA*/{};
const DEBUG = true;             // tab TEST, bots, dead players come back
const O = [0, 0, 0];            // middle of the field. The final map moves it
const LAST = "last snake alive", LONG = "longest snake", TEAMS = "two teams";
const PLAY = [["mode", "Mode", [LAST, LONG, TEAMS]], ["pcs", "Computer snakes", ["fill up to 8", "none", "5", "10", "20"]], ["time", "Time", ["1 min", "2 min", "3 min", "5 min"], "2 min"], ["safe", "Who is safe", ["first half", "all but one", "first 5", "first 3", "only the winner"]], ["damage", "Damage for the others", ["none", "25", "50", "deadly"]]];
const ADV = [["speed", "Speed", ["normal", "slow", "fast"]], ["turn", "Turning", ["normal", "slow", "fast"]], ["field", "Field", ["auto", "small", "middle", "big"]], ["food", "Food", ["normal", "little", "much"]], ["brain", "Computer snakes", ["normal", "easy", "hard"]], ["edge", "The edge", ["deadly", "turns you back"]], ["shrink", "Last alive: field shrinks", ["on", "off"]], ["high", "Camera height", ["normal", "close", "far"]], ["view", "Camera", ["follow", "look around", "behind", "straight down"]]];
const MODS = [["turbo", "TURBO", "Being fast costs no length."], ["long", "GIANTS", "Everybody starts very long."], ["rain", "GOLDEN RAIN", "Big golden dots fall all the time."], ["hungry", "HUNGRY", "You get shorter all the time. Eat!"], ["magnet", "MAGNET", "You eat dots from far away."], ["mirror", "MIRROR", "Left is right and right is left."]];
/*INCLUDE ../core.js*/

const K = MAP.k;             // the snakes have their own units: 1 of them = K units of the map. at, size and view do that
const RAD = Math.PI / 180, START = 170, SHORT = 110, LONGEST = 2800, COLORS = MAP.colors, FOOD = [[255, 92, 110], [255, 176, 64], [255, 240, 110], [110, 255, 150], [100, 220, 255], [170, 140, 255], [255, 130, 230]], GOLDEN = [255, 205, 60];
const game = { on: false, phase: "off", mode: LAST, snakes: [], out: [], need: 1, began: 0, end: 0, edge: MAP.r, full: MAP.r, party: false, last: [], best: undefined }, sent = {};
const running = () => game.phase !== "off", living = () => game.snakes.filter(s => s.alive), mine = p => game.snakes.find(s => s.p === p), playing = p => running() && !!mine(p), wrap = a => Math.atan2(Math.sin(a), Math.cos(a));
const place = n => n + (n % 10 === 1 && n % 100 !== 11 ? "ST" : n % 10 === 2 && n % 100 !== 12 ? "ND" : n % 10 === 3 && n % 100 !== 13 ? "RD" : "TH"), clockText = t => `${Math.floor(Math.max(0, t) / 60)}:${String(Math.floor(Math.max(0, t) % 60)).padStart(2, "0")}`;
const thick = len => 12 + 13 * (1 - Math.exp(-Math.max(0, len - START) / 1500)), meters = s => Math.round(s.len / 10);        // half the width of a snake
const SPEED = () => ({ slow: 130, normal: 165, fast: 215 })[options.adv.speed], TURN = () => ({ slow: 2.6, normal: 3.6, fast: 4.8 })[options.adv.turn];

// ---------------------------------------------------------------- things on the field. A thing out of use lies under the floor and is switched off
const at = (name, x, y, z, yaw = 0, jump = true) => { const o = { position: V(O[0] + x * K, O[1] + y * K, O[2] + z * K), angles: { pitch: 0, yaw, roll: 0 } }; for (const e of named(name)) jump ? e.Teleport(o) : e.Move(o); };
const size = (name, k) => { for (const e of named(name)) e.SetModelScale(k * K); };
let freeParts = [], freeFood = [], food = [], sweep = []; const lit = new Set();        // lit = the parts and the food that are on. sweep = what still has to go off: only 60 in one tick, 1400 at once was a lag spike for the whole server
const light = (name, on) => { if (on) lit.add(name); else lit.delete(name); show(name, on); };
function sweepAll() { sweep = []; for (let i = 0; i < MAP.parts; i++) sweep.push("part_" + i); for (let i = 0; i < MAP.food; i++) sweep.push("food_" + i); }        // after a new round nobody knows what is on
function runSweep() { for (let i = 0; i < 60 && sweep.length; i++) { const n = sweep.pop(); if (!lit.has(n)) show(n, false); } }
function clearField() {
    sweep.push(...lit); lit.clear(); for (let i = 0; i < MAP.snakes; i++) hideHead(i); show("crown", false);
    freeParts = Array.from({ length: MAP.parts }, (_, i) => MAP.parts - 1 - i); freeFood = Array.from({ length: MAP.food }, (_, i) => MAP.food - 1 - i); food = []; game.crown = undefined;
}
function hideHead(i) { show("head_" + i, false); show("eyes_" + i, false); tell("name_" + i, "SetMessage", ""); }
function addFood(x, y, value, color = pick(FOOD)) { if (!freeFood.length) return; const i = freeFood.pop(), f = { x, y, v: value, i }; food.push(f); at("food_" + i, x, y, 0); size("food_" + i, clamp(.55 + value / 34, .6, 1.7)); tint("food_" + i, color); light("food_" + i, true); return f; }
function eatFood(f) { food.splice(food.indexOf(f), 1); freeFood.push(f.i); light("food_" + f.i, false); }
function somewhere(room = 40) { const a = Math.random() * Math.PI * 2, r = Math.sqrt(Math.random()) * Math.max(60, game.edge - room); return [r * Math.cos(a), r * Math.sin(a)]; }
const wanted = () => Math.min(MAP.food - 140, Math.round(({ little: 60, normal: 120, much: 200 })[options.adv.food] * Math.max(.4, (game.edge / 1067) ** 2)));
let edgeSent = 0; function showEdge(force) { if (!force && Math.abs(game.edge - edgeSent) < 1) return; edgeSent = game.edge; for (let i = 0; i < MAP.edge; i++) { const a = 360 * i / MAP.edge; at("edge_" + i, game.edge * Math.cos(a * RAD), game.edge * Math.sin(a * RAD), 0, a, !!force); } }

// ---------------------------------------------------------------- snakes
function snakeColor(i, team) { return team === undefined ? COLORS[i % COLORS.length] : team ? [70, 140 + 12 * (i % 5), 255] : [255, 70 + 14 * (i % 5), 70]; }
function born(s, x, y, a) {
    Object.assign(s, { alive: true, x, y, a, want: a, len: options.mods.has("long") ? 1100 : START, parts: [], way: 0, fast: false, safeUntil: now + 2, thinkAt: 0, still: undefined, dropAt: 0, deadAt: undefined, by: "" }); const n = s.i;
    at("head_" + n, x, y, 0, a / RAD); at("eyes_" + n, x, y, 0, a / RAD); tint("head_" + n, s.color); s.sized = 0; show("head_" + n); show("eyes_" + n); at("name_" + n, x, y + thick(s.len) + 20, 34); tell("name_" + n, "SetMessage", s.name.slice(0, 14));
    const r = thick(s.len), gap = r * 1.02; for (let d = Math.floor(START / gap) * gap; d > 0; d -= gap) dropPart(s, x - d * Math.cos(a), y - d * Math.sin(a), r);        // the body lies behind it from the start. Giants grow the rest
}
function dropPart(s, x, y, r) {
    let i, fresh = true; if (freeParts.length) i = freeParts.pop(); else if (s.parts.length > 4) { i = s.parts.shift().i; fresh = false; } else return;        // nothing left: the snake uses its own end again and does not get longer
    s.parts.push({ x, y, r, i }); const n = "part_" + i; at(n, x, y, 0); size(n, r / 10); if (fresh) { tint(n, s.color); light(n, true); }
}
function freePart(q) { freeParts.push(q.i); light("part_" + q.i, false); }
// The mouse. In the camera mode CONTROLLED the script never sees it: the angles belong to the camera. In CONTROLLED_POSITION the player looks around freely, so the snake goes to the point of the field in the middle of his screen
// "follow": the camera hangs on the own snake (locked), the mouse turns the view and the snake goes up the screen. Mouse up and down: the angle, from FLAT to straight from above. Straight from above made Joao dizzy, PITCH is the start. "look around" and "behind": the snake goes to the point in the middle of the screen, the player can look away from it. "straight down": a still picture, only for the keys
const PITCH = 52, FLAT = 45, EDGE_CAM = 790, locked = () => options.adv.view === "follow", BACK = { "follow": 1 / Math.tan(PITCH * RAD), "look around": .35, behind: .78, "straight down": 0 }, back = s => s.high * BACK[options.adv.view], lookDown = () => Math.atan2(1, BACK[options.adv.view]) / RAD, fixed = () => options.adv.view === "straight down", camMode = () => fixed() ? CustomCameraMode.CONTROLLED : CustomCameraMode.CONTROLLED_POSITION;
const lookTo = (p, pitch, yaw) => p.pawn.SetEyeAngles({ pitch, yaw, roll: 0 });        // only the eyes. Teleport with a pitch tilts the whole player
function aimed(s) {        // from the head to that point
    const e = s.p.pawn.GetEyeAngles(), x = e.pitch * RAD, y = e.yaw * RAD, down = Math.max(.12, Math.sin(x)), t = s.high / down; return [s.cx + Math.cos(x) * Math.cos(y) * t - s.x, s.cy - back(s) + Math.cos(x) * Math.sin(y) * t - s.y, e];
}
function steerLocked(s, k, flip) {
    const e = s.p.pawn.GetEyeAngles(), yaw = e.yaw * RAD, x = k("RIGHT") - k("LEFT"), y = k("FORWARD") - k("BACK"); if (x || y) { s.want = yaw + Math.atan2(-x * flip, y); s.still = e; } if (s.still && Math.abs(wrap((e.yaw - s.still.yaw) * RAD)) > 2 * RAD) s.still = undefined; if (!s.still) s.want = Math.atan2(Math.sin(yaw), Math.cos(yaw) * flip);
}
function lookAlong(s) { if (!locked()) { s.still = s.p.pawn.GetEyeAngles(); return; } s.still = { pitch: PITCH, yaw: s.a / RAD }; lookTo(s.p, PITCH, s.a / RAD); }        // a new direction that the player did not choose: a new life, the edge
function keepDown(s) { const e = s.p.pawn.GetEyeAngles(); if (e.pitch > 32) { s.lost = undefined; return; } s.lost ??= now; if (now < s.lost + .25) return; s.lost = now + .4; lookTo(s.p, PITCH, e.yaw); }        // looked at the sky: back to the snake
function steer(s, dt) {
    if (!s.p) return think(s); const p = s.p; if (!alive(p)) return; const k = n => p.pawn.IsInputPressed(CSInputs[n]) ? 1 : 0, flip = options.mods.has("mirror") ? -1 : 1; s.fast = !!(k("JUMP") || k("ATTACK")); if (locked()) return steerLocked(s, k, flip); const [ax, ay, e] = aimed(s);
    const x = (k("RIGHT") - k("LEFT")) * flip, y = k("FORWARD") - k("BACK"); if (x || y) { s.want = Math.atan2(y, x); s.still = e; }        // keys: up on the screen is up
    if (s.still && Math.hypot(wrap((e.yaw - s.still.yaw) * RAD) / RAD, e.pitch - s.still.pitch) > 2) s.still = undefined;        // after a key, a new life or the edge the mouse steers again as soon as it moves
    if (!s.still && !fixed() && Math.hypot(ax, ay) > s.r * 1.2) s.want = Math.atan2(ay, ax * flip);
}
function keepInSight(s) {        // looked so far away that the own snake is hardly on the screen: turn the view back to it
    const e = s.p.pawn.GetEyeAngles(), x = e.pitch * RAD, y = e.yaw * RAD, d = [s.x - s.cx, s.y - s.cy + back(s), -s.high], off = Math.acos(clamp((d[0] * Math.cos(x) * Math.cos(y) + d[1] * Math.cos(x) * Math.sin(y) - d[2] * Math.sin(x)) / Math.hypot(...d), -1, 1)) / RAD;
    if (off < 40) { s.lost = undefined; return; } s.lost ??= now; if (now < s.lost + .35) return; s.lost = now + .4; const tx = d[0] + 130 * Math.cos(s.want), ty = d[1] + 130 * Math.sin(s.want); lookTo(s.p, Math.atan2(s.high, Math.hypot(tx, ty)) / RAD, Math.atan2(ty, tx) / RAD);
}
// computer: goes to the best dot near it, and looks some way ahead for bodies and the edge
const BRAIN = { easy: { every: .22, far: 120, slip: .16 }, normal: { every: .12, far: 180, slip: .04 }, hard: { every: .08, far: 260, slip: 0 } }, LOOK = [0, .45, -.45, .9, -.9, 1.5, -1.5, 2.3, -2.3];
function think(s) {
    if (now < s.thinkAt) return; const b = BRAIN[options.adv.brain], r = thick(s.len); s.thinkAt = now + b.every * (.8 + .4 * Math.random()); if (Math.random() < b.slip) return;
    const round = SPEED() / turnOf(r), orbit = f => [1, -1].some(k => Math.hypot(f.x - s.x + k * round * Math.sin(s.a), f.y - s.y - k * round * Math.cos(s.a)) < round - r - 10);        // a dot inside its own turning circle: it would drive around it for ever
    let best, value = 0; for (const f of food) { const dx = f.x - s.x, dy = f.y - s.y, d = Math.hypot(dx, dy); if (d > 520 || Math.hypot(f.x, f.y) > game.edge - 50 || orbit(f)) continue; const w = f.v / (d + 40 + 60 * Math.abs(wrap(Math.atan2(dy, dx) - s.a))); if (w > value) { value = w; best = f; } }
    const go = best ? Math.atan2(best.y - s.y, best.x - s.x) : Math.atan2(-s.y, -s.x), close = []; for (const o of game.snakes) if (o !== s && o.alive && !friends(s, o)) { if (Math.hypot(o.x - s.x, o.y - s.y) < b.far + 120) for (const d of [0, 30, 60, 95, 130]) close.push([o.x + d * Math.cos(o.a), o.y + d * Math.sin(o.a), 15 + d * .12]); for (const q of o.parts) if (Math.abs(q.x - s.x) < b.far + 60 && Math.abs(q.y - s.y) < b.far + 60) close.push([q.x, q.y, q.r]); }
    const bend = 16 * turnOf(r) / (SPEED() * (s.isFast ? 1.75 : 1)); let way = go, score = -1e9; for (const o of LOOK) for (const base of o ? [go, s.a] : [go]) { const a = base + o; let room = b.far, c = s.a, x = s.x, y = s.y; for (let d = 16; d <= b.far && room === b.far; d += 16) { c += clamp(wrap(a - c), -bend, bend); x += 16 * Math.cos(c); y += 16 * Math.sin(c); if (Math.hypot(x, y) > game.edge - r - 14 || close.some(q => Math.hypot(q[0] - x, q[1] - y) < q[2] + r + 5)) room = d; } const v = room * 3 - Math.abs(wrap(a - go)) * 40 - Math.abs(wrap(a - s.a)) * 12; if (v > score) { score = v; way = a; } }
    s.want = way; s.fast = s.len > 330 && !!best && best.v > 24 && score > b.far * 2.6;
}
const turnOf = r => TURN() * (1 - .4 * (r - 12) / 13);
const friends = (a, b) => game.mode === TEAMS && a.team === b.team;
function glideSnake(s, dt) {
    const r = thick(s.len), gap = r * 1.02, max = turnOf(r), d = clamp(wrap(s.want - s.a), -max * dt, max * dt); s.a = wrap(s.a + d); s.r = r;
    const fast = s.fast && (s.len > SHORT + 20 || options.mods.has("turbo")), v = SPEED() * (fast ? 1.75 : 1); s.isFast = fast; s.x += v * dt * Math.cos(s.a); s.y += v * dt * Math.sin(s.a);
    if (fast && !options.mods.has("turbo")) { s.len -= 55 * dt; if (now > s.dropAt) { s.dropAt = now + .3; const q = s.parts[0]; if (q) addFood(q.x, q.y, 9, s.color); } } if (options.mods.has("hungry")) s.len = Math.max(SHORT, s.len - (6 + s.len * .012) * dt);
    s.way += v * dt; while (s.way >= gap) { s.way -= gap; dropPart(s, s.x - s.way * Math.cos(s.a), s.y - s.way * Math.sin(s.a), r); }
    while (s.parts.length > 3 && s.parts.length * gap > s.len) freePart(s.parts.shift());
    at("head_" + s.i, s.x, s.y, 1.5, s.a / RAD, false); at("eyes_" + s.i, s.x, s.y, 1.5, s.a / RAD, false); at("name_" + s.i, s.x, s.y + r + 20, 34, 0, false); if (Math.abs(r - s.sized) > .4) { s.sized = r; size("head_" + s.i, r * 1.12 / 10); size("eyes_" + s.i, r * 1.12 / 10); }
    const reach = r + (options.mods.has("magnet") ? 75 : 14); for (let i = food.length - 1; i >= 0; i--) { const f = food[i]; if (Math.abs(f.x - s.x) < reach && Math.abs(f.y - s.y) < reach && Math.hypot(f.x - s.x, f.y - s.y) < reach) { s.len = Math.min(LONGEST, s.len + f.v); eatFood(f); } }
}
function crash(s) {        // who is in the way of this head? A name, "the edge", or nothing
    const far = Math.hypot(s.x, s.y); if (far > game.edge - s.r * .5) { if (options.adv.edge === "deadly") return { name: "the edge" }; const home = Math.atan2(-s.y, -s.x), back = s.a + Math.PI; s.a = s.want = home + (wrap(home - back) < 0 ? -1 : 1) * (.3 + Math.random() * .2); if (s.p) lookAlong(s); s.x *= (game.edge - s.r) / far; s.y *= (game.edge - s.r) / far; }
    if (now < s.safeUntil) return; const hits = q => { const m = q.r * .85 + s.r * .42; return Math.abs(q.x - s.x) < m && Math.abs(q.y - s.y) < m && Math.hypot(q.x - s.x, q.y - s.y) < m; };        // .42: the head you see is 1.12, only its middle counts
    for (const o of game.snakes) {
        if (o === s || !o.alive || now < o.safeUntil || friends(s, o)) continue; if (Math.hypot(o.x - s.x, o.y - s.y) < (o.r + s.r) * .7 && Math.cos(Math.atan2(o.y - s.y, o.x - s.x) - s.a) > .3) return o;        // head against head: both see the other in front, both die. Who only gets hit from the side lives
        for (const q of o.parts) if (hits(q)) return o;
    }
}
function die(s, by) {
    s.alive = false; s.deadAt = now; s.by = by.name; const l = s.parts, n = Math.min(Math.ceil(l.length / 2), 26), v = clamp(s.len * .6 / Math.max(1, n), 8, 60); for (let k = 0; k < n; k++) { const q = l[Math.floor(k * l.length / n)]; if (Math.hypot(q.x, q.y) < game.edge) addFood(q.x + random(-8, 8), q.y + random(-8, 8), v, s.color); }
    for (const q of l) freePart(q); s.parts = []; s.was = s.len; s.len = 0; hideHead(s.i); effect("spark", 6, [s.x * K, s.y * K, 20], .6); sound("die", [s.x * K, s.y * K, 120]); if (by.i !== undefined) { by.kills++; if (by.p) hint(by.p, `You got ${s.name}`, 2); }
    if (game.mode === LAST) { game.out.push(s); if (s.p) { const w = s.p; result(w, false, place(living().filter(q => q.p).length + 1), by.name === "the edge" ? "you touched the edge" : `you touched ${by.name}`, 2.6); later(1.4, () => { if (!s.alive) release(w); }); } } else if (s.p) result(s.p, false, "OUCH", `back in 3 seconds`, 1.6);
}

// ---------------------------------------------------------------- players: they stand on the ring and see the field from above
const candidates = () => { const list = players.filter(p => p.alive && near(p)), t = list.filter(p => p.team === 2); return t.length ? t : DEBUG ? list : []; };       // guards do not play. Only when João tests alone
const view = s => { if (locked()) { const e = s.p.pawn.GetEyeAngles(), x = clamp(e.pitch, FLAT, 89) * RAD, y = e.yaw * RAD, [u, v, w] = [Math.cos(x) * Math.cos(y), Math.cos(x) * Math.sin(y), Math.sin(x)], R = EDGE_CAM / K, b = s.cx * u + s.cy * v, a = u * u + v * v, far = Math.min(s.high, (b + Math.sqrt(Math.max(0, b * b + a * (R * R - s.cx * s.cx - s.cy * s.cy)))) / a);        // never as far out as the columns: then it comes closer
    return { position: V(O[0] + (s.cx - far * u) * K, O[1] + (s.cy - far * v) * K, O[2] + far * w * K), angles: { pitch: e.pitch, yaw: e.yaw, roll: 0 } }; } return freeView(s); };        // locked: from the head backwards along the look, so the head is always in the middle
const freeView = s => ({ position: V(O[0] + s.cx * K, O[1] + (s.cy - back(s)) * K, O[2] + s.high * K), angles: { pitch: lookDown(), yaw: 90, roll: 0 } });        // above and behind the head. Up on the screen is +y, right is +x
function hold(s, k) { const p = s.p, q = MAP.seats[Math.floor(k * MAP.seats.length / game.snakes.filter(o => o.p).length) % MAP.seats.length]; s.seat = [q[0], q[1], q[2]]; p.home = { at: [...p.at], yaw: p.pawn.GetEyeAngles().yaw }; move(p, s.seat, q[3]); p.held = true; p.pawn.SetMoveType(CSMoveType.NONE); s.cx = s.x; s.cy = s.y; s.high = 800; if (locked()) lookAlong(s); else { s.still = { pitch: lookDown(), yaw: 90 }; lookTo(p, lookDown(), 90); } if (p.bot) return; p.camera = 3; const c = p.pawn.GetCustomCamera(); c.Teleport(view(s)); c.SetMode(camMode()); }
function release(p) { for (const k of ["run", "top", "ptr"]) css(p, k, "Off"); if (p.held) { p.held = false; if (p.pawn?.IsValid() && p.pawn.GetMoveType() === CSMoveType.NONE) p.pawn.SetMoveType(CSMoveType.WALK); if (p.home && alive(p)) move(p, p.home.at, p.home.yaw); } p.home = undefined; if (p.camera === 3) camera(p, 0); }
function runCameras(dt) {
    if (!running()) return; const zoom = ({ close: .78, normal: 1, far: 1.3 })[options.adv.high];
    for (const s of game.snakes) { const p = s.p; if (!p?.held || !alive(p)) continue; if (p.pawn.GetMoveType() !== CSMoveType.NONE) p.pawn.SetMoveType(CSMoveType.NONE); if (Math.hypot(p.at[0] - s.seat[0], p.at[1] - s.seat[1]) > 30) move(p, s.seat); if (p.bot) continue;
        const k = 1 - Math.exp(-dt * (s.follow ? 60 : 3)), high = (530 + 15 * (thick(s.len) - 12)) * zoom; if (s.alive) { s.cx += (s.x - s.cx) * k; s.cy += (s.y - s.cy) * k; if (Math.hypot(s.x - s.cx, s.y - s.cy) < 6) s.follow = true; } s.high += (high - s.high) * (1 - Math.exp(-dt * 2.2)); const c = p.pawn.GetCustomCamera(); if (c.GetMode() !== camMode()) c.SetMode(camMode()); c.Move(view(s)); if (s.alive && !fixed()) locked() ? keepDown(s) : keepInSight(s); }
}

// ---------------------------------------------------------------- the game
const order = () => game.mode === LAST ? [...living().sort((a, b) => b.len - a.len), ...[...game.out].reverse()] : [...game.snakes].sort((a, b) => b.len - a.len), sum = t => game.snakes.filter(s => s.team === t).reduce((a, s) => a + s.len, 0);
const safeCount = n => n < 2 ? 1 : clamp({ "first half": Math.ceil(n / 2), "all but one": n - 1, "first 5": 5, "first 3": 3, "only the winner": 1 }[options.play.safe], 1, n - 1);
const NAMES = ["Naja", "Boa", "Cobra", "Python", "Mamba", "Viper", "Adder", "Anaconda", "Sucuri", "Jiboia", "Coral", "Jararaca", "Cascavel", "Krait", "Taipan", "Garter", "Racer", "Kingsnake", "Milky", "Ringo"];
function start(by) {
    if (running()) return; const list = mixed(candidates()).slice(0, MAP.snakes); if (!list.length) { if (by) hint(by, "Nobody is here"); return; } if (game.party) endParty(); clearField(); const mode = game.mode = options.play.mode, extra = options.play.pcs === "none" ? 0 : options.play.pcs.startsWith("fill") ? Math.max(0, 8 - list.length) : +options.play.pcs, all = Math.min(MAP.snakes, list.length + extra);
    game.full = game.edge = Math.min(MAP.r, { auto: Math.round(400 + 187 * Math.sqrt(all)), small: 650, middle: 1000, big: MAP.r }[options.adv.field]); showEdge(true); game.phase = "count"; game.out = []; game.need = safeCount(list.length); const names = mixed(NAMES), first = random(0, 1);
    game.snakes = Array.from({ length: all }, (_, i) => { const p = list[i], team = mode === TEAMS ? (i + first) % 2 : undefined; return { i, p, name: p ? p.name : names[(i - list.length) % names.length], team, color: snakeColor(i, team), kills: 0, len: START, r: 12, alive: false, parts: [] }; });
    const spots = mixed(game.snakes.map((_, i) => i)); game.snakes.forEach((s, i) => { const a = 2 * Math.PI * spots[i] / all, r = game.edge * (all > 10 && spots[i] % 2 ? .46 : .78); born(s, r * Math.cos(a), r * Math.sin(a), a + Math.PI * .62); }); game.snakes.filter(s => s.p).forEach(hold); for (let i = wanted(); i > 0; i--) addFood(...somewhere(), random(10, 18));
    const people_ = list.filter(p => !p.bot); for (const p of people_) { const s = mine(p); big(p, "SLITHER", mode === TEAMS ? `You are ${s.team ? "BLUE" : "RED"}` : mode === LAST ? `${game.need} of ${list.length} will be safe` : `The longest after ${options.play.time}`, 1.8); hint(p, `${locked() ? "Turn with the mouse, your snake follows." : fixed() ? "Steer with W A S D." : "Your snake goes where you aim."}  SPACE or left button: fast, but you get shorter`, 5); }
    for (const [i, n] of [3, 2, 1].entries()) later(2 + i, () => { big(list, String(n), "", .8); sound("beep"); }); later(5, () => { game.phase = "play"; game.on = true; game.began = now; game.end = now + parseInt(options.play.time) * 60; for (const s of game.snakes) s.safeUntil = now + 2; sound("go"); big(list, "GO!", "", .7); for (const p of list) for (const k of locked() || fixed() ? ["run", "top"] : ["run", "top", "ptr"]) css(p, k, "Off", false); }); refreshMenus();
}
function runGame(dt) {
    if (!running()) return; for (const s of [...game.snakes]) if (s.p && !alive(s.p)) drops(s.p); if (!game.on) return;
    const t = now - game.began; if (game.mode === LAST && options.adv.shrink === "on") { const limit = parseInt(options.play.time) * 60, k = clamp((t - limit * .35) / (limit * .65), 0, 1); game.edge = game.full + (170 - game.full) * k; if (now > (game.edgeAt ?? 0)) { game.edgeAt = now + .1; showEdge(); for (const f of [...food]) if (Math.hypot(f.x, f.y) > game.edge) eatFood(f); } if (k > 0 && !game.told) { game.told = true; sound("horn"); big(game.snakes.filter(s => s.p).map(s => s.p), "THE FIELD SHRINKS", "stay away from the edge", 1.8); } }
    for (const s of living()) { steer(s, dt); glideSnake(s, dt); } const hits = living().map(s => [s, crash(s)]).filter(h => h[1]); for (const [s, by] of hits.sort((a, b) => a[0].len - b[0].len)) die(s, by);
    for (let n = 3; n > 0 && food.length < wanted(); n--) addFood(...somewhere(), random(10, 18)); if (options.mods.has("rain") && now > (game.rainAt ?? 0)) { game.rainAt = now + .7; addFood(...somewhere(), 44, GOLDEN); }
    if (game.mode !== LAST) for (const s of game.snakes) if (!s.alive && now > s.deadAt + 3) { let x, y, best = -1; for (let i = 0; i < 12; i++) { const q = somewhere(160), d = Math.min(400, ...living().flatMap(o => [Math.hypot(o.x - q[0], o.y - q[1]), ...o.parts.filter((_, k) => k % 3 === 0).map(r => Math.hypot(r.x - q[0], r.y - q[1]))])); if (d > best) { best = d; [x, y] = q; } } born(s, x, y, Math.atan2(-y, -x)); if (s.p) lookAlong(s); s.follow = false; }
    const lead = order()[0]; if (lead?.alive) { if (game.crown !== lead) { game.crown = lead; show("crown"); } at("crown", lead.x, lead.y, 6, lead.a / RAD, false); size("crown", lead.r / 10); } else if (game.crown) { game.crown = undefined; show("crown", false); }
    const persons = game.snakes.filter(s => s.p), left = persons.filter(s => s.alive).length; if (game.mode === LAST) { if (!left || persons.length > 1 && left <= game.need || living().length < 2 && game.snakes.length > 1 || t > parseInt(options.play.time) * 60 + 25) finish(); } else if (now > game.end) finish();
}
function drops(p) { const s = mine(p); release(p); if (!s) return; if (s.alive) { for (const q of s.parts) freePart(q); s.parts = []; hideHead(s.i); } game.snakes = game.snakes.filter(q => q !== s); game.out = game.out.filter(q => q !== s); if (game.crown === s) { game.crown = undefined; show("crown", false); } if (!game.snakes.some(q => q.p)) close(); }
function close() { forget("game"); for (const p of people.values()) release(p); game.phase = "off"; game.on = game.told = false; game.snakes = []; game.out = []; clearField(); game.edge = game.full = MAP.r; showEdge(true); refreshMenus(); }
function finish() {
    const mode = game.mode, all = order(), list = all.filter(s => s.p && alive(s.p)), d = DAMAGES[options.play.damage], need = game.need, red = sum(0), blue = sum(1), won = red === blue ? -1 : blue > red ? 1 : 0, top = all[0], row = all.map(s => ({ name: s.name, m: Math.round((s.len || s.was || 0) / 10) }));
    const best = all.find(s => s.p); if (mode !== TEAMS && best && (!game.best || meters(best) > game.best.m)) game.best = { m: meters(best), name: best.name }; const beaten = !!top && !top.p && (mode === LONG || mode === LAST && !list[0]?.alive); close(); game.last = row; if (!list.length) return; game.party = true;
    const safe = (s, i) => mode === TEAMS ? won < 0 || s.team === won : i < need; if (mode === TEAMS) { big(undefined, won < 0 ? "DRAW" : won ? "BLUE WINS" : "RED WINS", `red ${Math.round(red / 10)} m,  blue ${Math.round(blue / 10)} m`, 4); sound("win"); sound("party"); lights(won < 0 ? [255, 255, 255] : won ? [70, 140, 255] : [255, 80, 80], 2); } else if (beaten) { big(undefined, mode === LONG ? `${top.name} WINS` : "THE COMPUTER WINS", "a computer snake", 4); sound("horn"); } else celebrate(list[0].p, mode === LAST ? list[0].alive ? "is the last snake alive" : "was the last one" : `${Math.round((list[0].len || list[0].was) / 10)} meters long`);
    list.forEach((s, i) => { const ok = safe(s, i); if (mode === TEAMS || i || beaten) result(s.p, ok, mode === TEAMS ? s.team ? "YOU ARE BLUE" : "YOU ARE RED" : place(i + 1), ok ? "safe" : d ? "not safe" : "", 4); }); if (d) later(4.6, () => { list.forEach((s, i) => { if (!safe(s, i) && alive(s.p)) hurt(s.p, d); }); }, "party"); later(5, endParty, "party");
}
function endParty() { forget("party"); game.party = false; for (const p of people.values()) if (p.camera === 2) camera(p, 0); lights([255, 244, 220], 1); }
function stop() { if (running()) { close(); big(undefined, "STOPPED", "", 1.2); } }

function runScreens() {
    if (now < (sent.screenAt ?? 0)) return; sent.screenAt = now + .25; const all = order(), left = living().length, mode = game.mode;
    if (game.on) for (const s of game.snakes) { const p = s.p; if (!p || p.bot) continue; const n = all.indexOf(s) + 1; say(p, "place", mode === LAST ? String(left) : place(n)); say(p, "of", mode === LAST ? "still alive" : `of ${game.snakes.length}`); say(p, "clock", mode === LAST ? clockText(now - game.began) : clockText(game.end - now)); say(p, "clocksmall", mode === LAST ? `${game.need} safe` : "left"); say(p, "long", `${meters(s)} m`); say(p, "part", mode === TEAMS ? `RED ${Math.round(sum(0) / 10)}   BLUE ${Math.round(sum(1) / 10)}` : s.kills ? `${s.kills} caught` : "your length"); for (let i = 0; i < 5; i++) { const q = all[i]; say(p, "top" + i, q ? `${i + 1}  ${q.name.slice(0, 13)}  ${q.alive ? meters(q) + " m" : "out"}` : " "); css(p, "top" + i, "Me", q === s); } }
    const l = game.on ? [mode === LAST ? `LAST SNAKE ALIVE  ${left} LEFT` : `${mode.toUpperCase()}  ${clockText(game.end - now)}`, ...all.slice(0, MAP.lines - 1).map((s, i) => `${i + 1}  ${s.name.slice(0, 14)}  ${s.alive ? meters(s) + " m" : "OUT"}`)] : game.last.length ? ["LAST GAME", ...game.last.slice(0, MAP.lines - 2).map((q, i) => `${i + 1}  ${q.name.slice(0, 16)}  ${q.m} m`)] : ["SLITHER", "eat the dots and grow", "do not touch another snake", "", "a guard starts it", "at the golden desk"]; if (!game.on && game.best) l[MAP.lines - 1] = `LONGEST  ${game.best.name.slice(0, 14)}  ${game.best.m} m`;
    for (let i = 0; i < MAP.lines; i++) { const t = l[i] ?? "", k = "line" + i; if (sent[k] !== t) { sent[k] = t; tell("board_" + i, "SetMessage", t); } }
}
const game_ = {
    follow: [-150, 40], near: p => Math.hypot(p.at[0], p.at[1]) < MAP.out + 60 && Math.abs(p.at[2]) < 900,
    help: ["You are a snake and see the field from above.", "Turn with the mouse, your snake follows. W A S D works too.", "SPACE or left button: fast, but you get shorter.", "Your head must not touch another snake or the edge. Your own body is fine. Head against head: both die.", "Cut the others off: a dead snake becomes food.", "Guards: E at the golden desk."],
    about: () => ({ [LAST]: "One life. The field gets smaller until few are left.", [LONG]: "Who is dead comes back after 3 seconds, short again. The longest at the end wins.", [TEAMS]: "Red against blue. All lengths of a team count together. Friends can not crash." })[options.play.mode], locked: key => running() && ["mode", "safe", "pcs", "field", "view"].includes(key), changed: () => {}, start, stop,
    abort: () => { game.party = false; close(); },
    tick: { sweep: runSweep, game: runGame, cameras: runCameras, guard: () => { for (const p of players) if (p.alive && !p.held && p.pawn.GetMoveType() === CSMoveType.NONE) { p.pawn.SetMoveType(CSMoveType.WALK); move(p, p.at, p.pawn.GetEyeAngles().yaw); if (!p.bot) p.pawn.GetCustomCamera().SetMode(CustomCameraMode.DISABLED); }        // frozen by a script that was loaded anew in the middle of a game: it does not remember him
        for (const p of players) if (p.alive && !p.held && near(p) && Math.hypot(p.at[0], p.at[1]) < MAP.wall - 20) { const a = Math.atan2(p.at[1], p.at[0]) || 0, r = MAP.wall + 90; move(p, [r * Math.cos(a), r * Math.sin(a), MAP.top + 3]); } }, screens: runScreens },
    reset: () => { for (const k of Object.keys(sent)) delete sent[k]; sweepAll(); if (!running()) { clearField(); showEdge(true); } }, spawned: p => { p.home = undefined; if (mine(p)) drops(p); else release(p); }, left: p => { p.gone = true; if (mine(p)) drops(p); },
    tests: { full: p => { if (running()) return hint(p, "Stop the game first"); const old = { ...options.play }; options.play.pcs = "30"; options.play.mode = LONG; options.play.time = "5 min"; options.mods.add("long"); start(p); later(20, () => hint(p, `${MAP.parts - freeParts.length} body pieces, ${food.length} dots. How many frames per second?`, 8)); options.mods.delete("long"); options.play.pcs = old.pcs; }, grow: p => { const s = mine(p); if (s?.alive) s.len = Math.min(LONGEST, s.len + 500); else hint(p, "Only in a game"); }, shrink: () => { if (game.on) game.began -= 40; }, win: () => { if (game.on) for (const s of living()) if (!s.p) die(s, { name: "the test" }); } },
};
run();
