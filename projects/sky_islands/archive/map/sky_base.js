// Our own map, step 2 and 3 of projects/sky_islands/PLAN.md. Places and names come from build_sky_base.py
import { Instance, Console, Entities, CSInputs, CSMoveType, CSDamageTypes, CSDamageFlags, CSGearSlot } from "cs_script/point_script";

const MAP = /*MAPDATA*/{};
const SETTINGS = {
    sv_airaccelerate: 300, sv_enablebunnyhopping: true, sv_falldamage_scale: 0, sv_jump_precision_enable: false, sv_gravity: 800,
    mp_freezetime: 0, mp_buytime: 0, mp_t_default_secondary: "", mp_give_player_c4: false, mp_roundtime: 60, mp_roundtime_defuse: 60, mp_ignore_round_win_conditions: true, mp_warmuptime: 0,
    mp_respawn_on_death_t: true, mp_respawn_on_death_ct: true, mp_solid_teammates: 0, bot_quota: 0, mp_autoteambalance: false, mp_limitteams: 0,
};
const SPEEDS = { calm: [170, 4], normal: [210, 2.5], fast: [235, 2.5] };        // speed of the head, seconds until a piece dies
const WEATHER = {       // fog: start, end, strongest, color. The names of the entities sky_*, look_* are the names here
    clear: { fog: [3000, 15000, .35, "190 215 255"] }, clouds: { fog: [60, 1300, .97, "225 235 245"], sky: true }, storm: { fog: [300, 6500, .8, "84 94 112"], sky: true, air: "rain" },
    moon: { fog: [2000, 14000, .3, "60 50 120"], sky: true, gravity: .4 }, wind: { fog: [3000, 15000, .35, "215 225 205"], wind: 1.5, air: "gust", push: 420 },
};
const GLIDE = { top: 430, up: 160, down: 95 }, WARDEN = 235, BLINK = 5, WAIT = 3, SHAKE = 1;

// ---------------------------------------------------------------- helpers
const V = (x, y, z) => ({ x, y, z }), arr = v => [v.x, v.y, v.z], add = (a, b) => a.map((x, i) => x + b[i]), sub = (a, b) => a.map((x, i) => x - b[i]), mul = (a, k) => a.map(x => x * k), dot = (a, b) => a.reduce((s, x, i) => s + x * b[i], 0), size = a => Math.hypot(...a), unit = a => mul(a, 1 / (size(a) || 1));
const mix = (a, b, t) => a.map((x, i) => x + (b[i] - x) * t), pick = list => list[Math.floor(Math.random() * list.length)], clamp = (x, a, b) => Math.max(a, Math.min(b, x));
const reported = new Set(), people = new Map(); let now = 0, last = 0, players = [], waiting = [], found = new Map(), news = [];
function safely(what, action) { try { return action(); } catch (error) { if (!reported.has(what)) Console.Log(`sky: ${what} problem: ${error}`); reported.add(what); } }
function say(text, time = 6) { Console.Log(`sky: ${text}`); news.push({ text, end: now + time }); if (news.length > 5) news.shift(); }
function named(name) { let list = found.get(name); if (!list?.length || list.some(e => !e?.IsValid())) found.set(name, list = Entities.FindByName(name).filter(e => e?.IsValid())); return list; }
function tell(name, input, value) { const order = { input }; if (value !== undefined) order.value = value; for (const e of named(name)) e.FireInput(order); }
const show = (name, on = true) => tell(name, on ? "Enable" : "Disable"), put = (name, at) => { for (const e of named(name)) e.Teleport({ position: V(...at) }); };
function sound(name, at) { if (at) put("snd_" + name, at); tell("snd_" + name, "StartSound"); }
function later(seconds, action, group = "") { waiting.push({ time: now + seconds, action, group }); }
function runWaiting() { for (;;) { let first; for (const w of waiting) if (w.time <= now + 1e-4 && (!first || w.time < first.time)) first = w; if (!first) return; waiting.splice(waiting.indexOf(first), 1); safely("later " + first.group, first.action); } }
const person = pawn => { const slot = pawn.GetPlayerController()?.GetPlayerSlot() ?? -1; let p = people.get(slot); if (!p) people.set(slot, p = { slot, free: 0, fell: 0 }); p.pawn = pawn; p.at = arr(pawn.GetAbsOrigin()); return p; };
function look(p) { const a = p.pawn.GetEyeAngles(), x = a.pitch * Math.PI / 180, y = a.yaw * Math.PI / 180; return { e: arr(p.pawn.GetEyePosition()), d: [Math.cos(x) * Math.cos(y), Math.cos(x) * Math.sin(y), -Math.sin(x)] }; }
function aims(p, at, radius, far) { const { e, d } = look(p), v = sub(at, e), l = dot(v, d); const off = size(sub(v, mul(d, l))) / radius; return l > 0 && l < far && off < 1 ? off : undefined; }      // smallest = aimed at best
function move(p, at, yaw = 0) { p.ride = undefined; p.pawn.Teleport({ position: V(...at), angles: { pitch: 0, yaw, roll: 0 }, velocity: V(0, 0, 0) }); }
const flat = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1]);

const pose = (name, at, angles = [0, 0, 0], jump = false) => { for (const e of named(name)) e[jump ? "Teleport" : "Move"]({ position: V(...at), angles: { pitch: angles[0], yaw: angles[1], roll: angles[2] } }); };
const paint = (name, r, g, b) => { for (const e of named(name)) e.SetColor({ r, g, b }); };

// ---------------------------------------------------------------- the shuffle: islands glide between a far place in the clouds and a dock
const DOCK = MAP.docks.map(d => d.slice(1)), islands = MAP.islands.map((name, i) => ({ name, i, dock: i, at: DOCK[i], state: "home" }));
let shuffling = false, coming = false;      // coming = the second half, on the way to the docks
function newOrder(old) { for (;;) { const o = [0, 1, 2, 3, 4, 5]; for (let i = 5; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [o[i], o[j]] = [o[j], o[i]]; } if (o.every((d, i) => d !== old[i])) return o; } }
const entityOf = s => named("island_" + s.name)[0];
function start(s, from, to, state) {
    Object.assign(s, { from, to, state, d: 0, v: 0, length: size(sub(to, from)), way: unit(sub(to, from)) });
    const name = "island_" + s.name; s.at = from; tell(name, "TeleportToPathNode", `way_${s.dock}_${state === "in" ? "far" : "dock"}`); tell(name, state === "in" ? "StartForward" : "StartBackward"); tell(name, "SetSpeedReal", 5);
}
function arrive(s) {
    if (s.state === "out") { s.state = "away"; return; }
    s.state = "home"; tell("island_" + s.name, "Stop"); tell("island_" + s.name, "TeleportToPathNode", `way_${s.dock}_dock`); s.at = s.to;
    safely("radar", () => put("radar_" + s.i, add(s.to, [0, 0, 100])));
}
function updateIslands(dt) {
    for (const s of islands) if (s.state === "in" || s.state === "out") {
        let left = s.length - s.d; s.v = Math.min(s.v + GLIDE.up * dt, GLIDE.top, Math.sqrt(2 * GLIDE.down * Math.max(0, left)) + 6);
        // func_tracktrain: the engine moves it and carries people, the script only sets the speed
        const e = entityOf(s); if (e) s.at = arr(e.GetAbsOrigin()); const real = dot(sub(s.at, s.from), s.way); s.still = real > s.d + .01 ? 0 : (s.still ?? 0) + dt; s.d = Math.max(s.d, real);
        if (Math.abs((s.told ?? 0) - s.v) > 4 || s.v < 12) tell("island_" + s.name, "SetSpeedReal", s.told = s.v);
        if (s.still > 3) { say(`island ${s.name} stopped on its way, put in place`); s.d = s.length; }
        if (s.length - s.d < 1.5) { s.still = 0; arrive(s); }
    }
    if (!shuffling) return;
    if (islands.every(s => s.state === "away")) return flyIn();
    if (coming && islands.every(s => s.state === "home")) { shuffling = coming = false; thaw(true); tablePlaces(); sound("horn", [800, 480, 500]); say("The islands are here: " + islands.map(s => `${MAP.docks[s.dock][0]} ${s.name}`).sort().join("   ")); }
}
const over = (s, at, up = 900) => Math.abs(at[0] - s.at[0]) < 800 && Math.abs(at[1] - s.at[1]) < 800 && at[2] > s.at[2] - 60 && at[2] < s.at[2] + up;
// While the islands move everybody stands still (João, 2026-12-26: correcting people who walk or jump on a moving island never felt right). Who stands on an island stays on exactly the same spot of it
let flying = false;     // from the moment the islands leave until all of them have landed. shuffling = the same with the 3 seconds of warning
const JUMP = 301.993377; function allowJump(on) { safely("jump strength", () => Console.SetConvar("sv_jump_impulse", on ? JUMP : 0)); }      // so nobody who is still in the air can hop on and on
function freeze(p) {
    if (p.frozen?.pawn === p.pawn) return; const s = islands.find(q => over(q, p.at)); if (p.ride || !s && !p.pawn.GetGroundEntity()) return;      // still in the air: let the player land first
    p.frozen = { pawn: p.pawn, s, off: s && add(sub(p.at, s.at), [0, 0, 3]) }; p.pawn.Teleport({ velocity: V(0, 0, 0) }); p.pawn.SetMoveType(CSMoveType.NONE);
}
function thaw(landed = false) { flying = false; allowJump(true); for (const p of people.values()) { const f = p.frozen; p.frozen = undefined; safely("thaw", () => { if (landed && f?.s && f.pawn.IsValid() && f.pawn.IsAlive()) f.pawn.Teleport({ position: V(...add(add(f.s.at, f.off), [0, 0, -2])), velocity: V(0, 0, 0) }); if (p.pawn?.IsValid() && p.pawn.IsAlive() && p.pawn.GetMoveType() === CSMoveType.NONE) p.pawn.SetMoveType(CSMoveType.WALK); }); } }
function holdFrozen() {     // after the game moved the islands in this tick
    for (const s of islands) if (s.state === "in" || s.state === "out") { const e = entityOf(s); if (e) s.at = arr(e.GetAbsOrigin()); }
    for (const p of players) { if (!p.pawn.IsValid() || !p.pawn.IsAlive()) continue; p.at = arr(p.pawn.GetAbsOrigin()); freeze(p); const f = p.frozen; if (!f?.s) continue; const to = add(f.s.at, f.off); p.pawn[size(sub(to, p.at)) > 200 ? "Teleport" : "Move"]({ position: V(...to), velocity: V(0, 0, 0) }); }
}
function flyIn() { flying = true; sendIn(); }      // the islands jump to another far place in the clouds, whoever is frozen on one goes with it
function sendIn() { const order = newOrder(islands.map(s => s.dock)); islands.forEach((s, i) => { s.dock = order[i]; start(s, MAP.far[s.dock], DOCK[s.dock], "in"); }); shuffling = coming = true; allowJump(false); }
function shuffle() {
    if (shuffling) return say("The islands are still moving"); shuffling = true; for (const r of roads) if (r.kind === "warden" && !r.fixed) closeRoad(r, true);
    say("The islands leave in 3 seconds. Nobody can move until they land"); sound("horn", [800, 480, 500]); later(3, () => { flying = true; allowJump(false); for (const s of islands) start(s, DOCK[s.dock], MAP.far[s.dock], "out"); }, "shuffle");
}
function tablePlaces() { for (const [i, d] of MAP.docks.entries()) { const s = islands.find(q => q.dock === i); tell("padtext_" + i, "SetMessage", shuffling ? d[0] : `${d[0]}: ${s.name}`); } }

// ---------------------------------------------------------------- living roads
const roads = MAP.roads.map(r => ({ ...r, state: "off", live: [] })); let speed = "normal";
const anims = new Map();       // what the visible pieces do: grow, shake, fall. The piece that carries you is invisible and never moves
function animate(r, i, kind) { anims.set("v_" + pieceName(r, i), { at: middle(r.pieces[i]), kind, t: now, k: i }); }
function pieceOn(r, i) { const n = "v_" + pieceName(r, i); show(pieceName(r, i)); paint(n, 255, 255, 255); show(n); animate(r, i, "grow"); }
function pieceWarn(r, i) { if (anims.get("v_" + pieceName(r, i))?.kind === "shake") return; animate(r, i, "shake"); paint("v_" + pieceName(r, i), 255, 150, 70); }
function pieceFall(r, i) { show(pieceName(r, i), false); animate(r, i, "fall"); }
function pieceOff(r, i) { const n = "v_" + pieceName(r, i); show(pieceName(r, i), false); show(n, false); anims.delete(n); pose(n, middle(r.pieces[i]), [0, 0, 0], true); }
function updateAnims() {
    for (const [name, a] of anims) {
        const t = now - a.t, side = a.k % 2 ? 1 : -1;
        if (a.kind === "grow") { const k = Math.min(1, t / .45), e = 1 + 2.7 * (k - 1) ** 3 + 1.7 * (k - 1) ** 2; pose(name, add(a.at, [0, 0, -80 * (1 - e)]), [0, 0, side * 50 * (1 - e)], t <= 0); if (k === 1) { pose(name, a.at); anims.delete(name); } }
        else if (a.kind === "shake") pose(name, add(a.at, [Math.sin(now * 47 + a.k) * 1.6, Math.cos(now * 53 + a.k * 2) * 1.6, Math.sin(now * 61 + a.k) * 1.2 - .8]), [0, 0, Math.sin(now * 43 + a.k) * 2.5]);
        else if (t < 1.3) pose(name, add(a.at, [0, 0, -420 * t * t]), [side * 70 * t, 0, side * 150 * t]); else { show(name, false); pose(name, a.at, [0, 0, 0], true); anims.delete(name); }
    }
}
const pieceName = (r, i) => `${r.name}_${i}`, middle = q => mix(q.a, q.b, .5), from = (r, q) => (r.back ? r.length - q.e : q.s);
function headAt(r, h) { const s = r.back ? r.length - h : h; let best = r.pieces[0]; for (const q of r.pieces) if (q.s <= s && (q.w > 60) && q.s >= best.s) best = q; return mix(best.a, best.b, clamp((s - best.s) / (best.e - best.s), 0, 1)); }
function grow(r, back = false) {
    clearRoad(r); Object.assign(r, { state: "grow", start: now, back, rate: r.kind === "warden" ? WARDEN : SPEEDS[speed][0], tail: r.kind === "warden" ? Infinity : SPEEDS[speed][1], count: 0, runners: new Map() });
    for (const p of players) if (flat(p.at, r.ends[back ? 1 : 0]) < 420) r.runners.set(p.slot, now); show("bud_" + r.name);
}
function clearRoad(r) { for (let i = 0; i < r.pieces.length; i++) if (r.live[i] !== undefined) pieceOff(r, i); r.live = []; r.state = "off"; show("bud_" + r.name, false); }
function closeRoad(r, soon) { if (r.state === "off" || r.state === "blink") return; r.state = "blink"; r.gone = now + (soon ? 2 : BLINK); show("bud_" + r.name, false); color(r, "200 90 60"); }
function toggleRoad(i) { const r = roads[i]; if (shuffling && !r.fixed) return say("Wait until the islands stand still"); if (r.state === "off") { grow(r); say(`The road ${r.label} grows`, 3); } else { closeRoad(r); say(`The road ${r.label} falls in ${BLINK} seconds`, 3); } }
function color(r, text) { const i = roads.indexOf(r); if (r.kind !== "warden") return; const [x, y, z] = text.split(" ").map(Number); for (const e of named("pad_" + i)) e.SetColor({ r: x, g: y, b: z }); }
function pause(r, dt) { for (const k of ["start", "go", "gone"]) if (r[k]) r[k] += dt; r.live = r.live.map(t => t ? t + dt : t); for (const [slot, t] of r.runners ?? []) r.runners.set(slot, t + dt); }
function updateRoad(r) {
    if (r.state === "wait") { const left = r.go - now; if (left <= 0) grow(r, r.back); else if (Math.ceil(left) !== r.shown) { r.shown = Math.ceil(left); sound("note" + (WAIT - r.shown), r.ends[r.back ? 1 : 0]); say(`${r.name.toUpperCase()}: ${r.shown}`, 1); } return; }
    if (r.state === "off" || r.state === "rest") return;
    if (r.state === "blink") {
        const left = r.gone - now; for (let i = 0; i < r.pieces.length; i++) if (r.live[i]) { const wave = 1.2 * (1 - from(r, r.pieces[i]) / r.length); if (left < -wave) { pieceFall(r, i); r.live[i] = undefined; } else if (left < 1.5 - wave) pieceWarn(r, i); else if (!anims.has("v_" + pieceName(r, i))) paint("v_" + pieceName(r, i), 255, Math.sin(now * 9) > 0 ? 255 : 190, Math.sin(now * 9) > 0 ? 255 : 130); }
        if (!r.live.some(Boolean)) { r.state = "off"; color(r, "120 120 120"); } return;
    }
    const h = (now - r.start) * r.rate; let left = 0, fresh;
    r.pieces.forEach((q, i) => {
        const s = from(r, q); if (h < s) { left++; return; }
        if (r.live[i] === undefined) { r.live[i] = now; pieceOn(r, i); fresh = q; }
        const age = now - r.live[i]; if (r.live[i] === 0 || r.tail === Infinity) return;
        left++; if (age > r.tail) { pieceFall(r, i); r.live[i] = 0; } else if (age > r.tail - SHAKE) pieceWarn(r, i);
    });
    if (fresh) sound("note" + [0, 2, 4, 5, 7, 5, 4, 2][r.count++ % 8], middle(fresh));
    if (h < r.length) put("bud_" + r.name, add(headAt(r, h), [0, 0, 34])); else if (r.state === "grow") { r.state = "done"; show("bud_" + r.name, false); if (r.kind === "warden") color(r, "110 230 90"); }
    for (const p of players) if (r.runners.has(p.slot) && flat(p.at, r.ends[r.back ? 0 : 1]) < 90 && Math.abs(p.at[2]) < 60) { say(`${r.name.toUpperCase()}: you made it! ${(now - r.runners.get(p.slot)).toFixed(1)} s, speed ${speed}`); r.runners.delete(p.slot); }
    if (r.kind === "wild" && !left) { r.state = "rest"; r.go = undefined; later(3, () => { r.state = "off"; r.live = []; }, "rest"); r.live = []; }
}
function seed(r, j) { if (r.state !== "off") return say("This road is not ready yet", 2); r.back = j === 1; r.state = "wait"; r.go = now + WAIT; r.shown = undefined; }

// ---------------------------------------------------------------- wind streams, mushroom, falling rocks
let weather = "clear";
const windPower = () => WEATHER[weather].wind ?? 1, onLine = (r, d) => { const n = r.line.length - 1, k = clamp(d / r.length * n, 0, n), i = Math.min(n - 1, Math.floor(k)); return mix(r.line[i], r.line[i + 1], k - i); };
function updateWind(p, dt) {
    if (p.ride) {
        const { r } = p.ride, v = r.speed * windPower(); p.ride.d += v * dt; const there = onLine(r, p.ride.d), off = size(sub(there, p.at));
        if (p.ride.d >= r.length || off > 220 || (p.pawn.IsDucked() && p.ride.d > 60)) { const way = unit(sub(onLine(r, r.length), onLine(r, r.length - 60))); if (p.ride.d >= r.length) p.pawn.Teleport({ velocity: V(way[0] * 260, way[1] * 260, 0) }); p.ride = undefined; p.free = now + 1; return; }
        const want = sub(onLine(r, p.ride.d + v * .06), p.at), power = Math.min(size(want) / .06, v * 1.6); p.pawn.Teleport({ velocity: V(...mul(unit(want), power)) }); return;
    }
    if (now < p.free) return;
    for (const r of MAP.rides) if (flat(p.at, r.pad) < 58 && p.at[2] > r.pad[2] - 12 && p.at[2] < r.pad[2] + 40) { p.ride = { r, d: 0 }; sound("wind", p.at); return; }
}
function updateLeaves() { for (const r of MAP.rides) for (let i = 0; i < MAP.leaves; i++) { const d = (now * r.speed * .6 * windPower() + i * r.length / MAP.leaves) % r.length; put(`leaf_${r.name}_${i}`, add(onLine(r, d), [Math.sin(now * 3 + i * 2) * 26, Math.cos(now * 2.3 + i * 3) * 26, 34])); } }
function updateMushroom(p) {
    const m = MAP.mushroom; if (now < (p.bounce ?? 0) || flat(p.at, m) > 62 || p.at[2] < m[2] - 26 || p.at[2] > m[2] + 8) return; const v = arr(p.pawn.GetAbsVelocity()); if (v[2] > 60) return;
    p.bounce = now + .4; p.pawn.Teleport({ velocity: V(v[0], v[1], 955 * Math.sqrt(WEATHER[weather].gravity ?? 1)) }); sound("boing", m);
}
const rocks = MAP.rocks.map((at, i) => ({ at, i, state: "up", time: 0 }));
function dropRock(k, wait = .6) { if (k.state !== "up") return; k.state = "shake"; k.time = now + wait; paint("rock_" + k.i, 255, 90, 60); sound("crack", k.at); }
function updateRocks() {
    for (const k of rocks) {
        const name = "rock_" + k.i, t = now - k.time;
        if (k.state === "up") { for (const p of players) if (Math.abs(p.at[0] - k.at[0]) < 64 && Math.abs(p.at[1] - k.at[1]) < 64 && Math.abs(p.at[2] - k.at[2]) < 6) dropRock(k); }
        else if (k.state === "shake") { if (t >= 0) k.state = "fall"; }
        else if (k.state === "fall") { put(name, add(k.at, [0, 0, -500 * t * t])); if (t > 1.6) { k.state = "gone"; show(name, false); } }
        else if (t > 8) { put(name, k.at); show(name); k.state = "up"; paint(name, 255, 255, 255); for (const e of named(name)) e.Unglow?.(); }
    }
}
function strike() { if (weather !== "storm") return; const k = pick(rocks.filter(q => q.state === "up")); later(7, strike, "storm"); if (!k) return; for (const e of named("rock_" + k.i)) e.Glow({ r: 255, g: 60, b: 40 }); later(2, () => { sound("thunder", k.at); show("look_storm", false); show("look_flash"); later(.15, () => { show("look_flash", false); show("look_storm"); }, "storm"); dropRock(k, 0); }, "storm"); }
function setWeather(name) {
    weather = name; const w = WEATHER[name], [a, b, most, color] = w.fog; waiting = waiting.filter(q => q.group !== "storm");
    for (const [input, value] of [["SetFogStartDistance", a], ["SetFogEndDistance", b], ["SetFogMaxOpacity", most], ["SetFogColor", color]]) safely(input, () => tell("sky_fog", input, value));
    for (const n of Object.keys(WEATHER)) { if (WEATHER[n].sky) show("sky_" + n, n === name); if (n !== name) show("look_" + n, false); } show("look_flash", false); show("look_" + name); for (const n of ["rain", "gust"]) show(n, w.air === n);
    if (name === "storm") { sound("thunder", [0, 0, 900]); later(3, strike, "storm"); } if (name === "wind") sound("wind", [0, 0, 200]);
}
const gustNow = () => Math.max(0, Math.sin(now * .9));      // the wind comes in gusts
function updateAir(dt) {        // streaks of rain and wind: one big part that repeats itself, so it can jump back without anybody seeing it
    const kind = WEATHER[weather].air; if (!kind) return; updateAir.d = ((updateAir.d ?? 0) + (kind === "rain" ? 1500 : 500 + 900 * gustNow()) * dt); const loop = kind === "rain" ? 1200 : 3200, back = updateAir.d >= loop; updateAir.d %= loop;
    pose(kind, kind === "rain" ? [0, 0, -updateAir.d] : [updateAir.d, 0, 0], [0, 0, 0], back);
}
function updateWeatherPush(p, dt) {     // low gravity and wind work on people in the air (sv_gravity from a script changed nothing in the game)
    const w = WEATHER[weather]; if (!w.gravity && !w.push || p.ride || p.frozen || p.pawn.GetGroundEntity() || p.pawn.GetMoveType() !== CSMoveType.WALK) return;
    const v = arr(p.pawn.GetAbsVelocity()); p.pawn.Teleport({ velocity: V(v[0] + (w.push && v[0] < 450 ? w.push * gustNow() * dt : 0), v[1], v[2] + (w.gravity ? 800 * (1 - w.gravity) * dt : 0)) });
}

// ---------------------------------------------------------------- the round: cells, doors, guns, portals
const CELLS_AFTER = 60, SAFE = 20, GUNS_FOR_T = 2;     // seconds until the cells open alone, seconds after that in which a fall only brings you back, guns that prisoners can take per round
const team = p => p.pawn.GetTeamNumber(), guard = p => team(p) === 3 || Instance.GetAllPlayerControllers().filter(Boolean).length < 2;      // alone on the server: everything is allowed, for tests
let cells = { open: false, at: 0 }, portals = MAP.portals.map(() => false), stolen = 0;
const slides = [...MAP.cells, ...MAP.doors].map(d => ({ ...d, k: 0, want: 0, until: 0 })), cellSlides = slides.slice(0, MAP.cells.length), doorSlides = slides.slice(MAP.cells.length);
function openCells(on = true) { cells.open = on; if (on) cells.at = Math.min(cells.at, now); for (const s of cellSlides) s.want = on ? 1 : 0; sound("horn", [-730, -300, 150]); say(on ? "The cells are open" : "The cells are closed"); if (!on) cells.at = Infinity; }
function updateRound(dt) {
    if (!cells.open && now >= cells.at) openCells();
    for (const s of doorSlides) { if (players.some(p => guard(p) && flat(p.at, s.at) < 110 && Math.abs(p.at[2] - s.at[2] + 56) < 90)) s.until = now + 1.5; s.want = now < s.until ? 1 : 0; }
    for (const s of slides) if (s.k !== s.want) { s.k = s.want ? Math.min(1, s.k + dt / .6) : Math.max(0, s.k - dt / .6); pose(s.name, mix(s.at, s.to, s.k)); }
    MAP.portals.forEach((q, i) => { if (portals[i]) for (const p of players) if (flat(p.at, q.pad) < 38 && Math.abs(p.at[2] - q.pad[2]) < 20) { move(p, q.to, p.pawn.GetEyeAngles().yaw); sound("boing", q.to); } });
}
function setPortal(i, on) { portals[i] = on; sound("click", MAP.portals[i].button); paint("portal_" + i, ...(on ? [60, 255, 90] : [90, 90, 90])); say(`Sky climb ${MAP.portals[i].name}: ${on ? "open" : "closed"}`, 3); }
function takeGun(p, g) {
    if (now < (p.nextGun ?? 0)) return; if (!guard(p)) { if (g.guards) return say("Only guards can take this", 3); if (stolen >= GUNS_FOR_T) return say("Prisoners can take only 2 guns per round", 3); stolen++; }
    p.nextGun = now + 1; const slot = /deagle|usp/.test(g.weapon) ? CSGearSlot.PISTOL : /healthshot|grenade/.test(g.weapon) ? undefined : CSGearSlot.RIFLE, old = slot !== undefined && p.pawn.FindWeaponBySlot(slot); if (old) p.pawn.DestroyWeapon(old); p.pawn.GiveNamedItem(g.weapon); sound("click", g.at);
}
function resetRound() {
    cells = { open: false, at: now + CELLS_AFTER }; stolen = 0; for (const s of slides) { Object.assign(s, { k: 0, want: 0, until: 0 }); pose(s.name, s.at, [0, 0, 0], true); }
    portals = portals.map(() => false); portals.forEach((_, i) => paint("portal_" + i, 90, 90, 90)); for (const p of people.values()) p.nextGun = 0;
}

// ---------------------------------------------------------------- E, chat
function use(p) {
    let best, far = 1e9; const offer = (at, radius, reach, act) => { const l = aims(p, at, radius, reach); if (l !== undefined && l < far) { far = l; best = act; } };
    for (const [id, at] of Object.entries(MAP.pads)) offer(at, 11, 130, () => { if (!guard(p)) return say("Only guards can use this", 3); sound("click", at); if (id.startsWith("cells")) openCells(!cells.open); else if (id === "shuffle") shuffle(); else if (id === "weather") nextWeather(); else if (id === "speed") nextSpeed(); else toggleRoad(Number(id)); });
    for (const r of roads) r.seeds?.forEach((at, j) => offer(add(at, [0, 0, 20]), 34, 130, () => seed(r, j)));
    for (const s of islands) if (s.state !== "away") offer(add(s.at, MAP.panel), 28, 130, () => { sound("click", p.at); say(`The button of island ${s.name} works${s.state === "home" ? "" : ", even while it moves"}`); });
    for (const g of MAP.guns) offer(g.at, 22, 110, () => takeGun(p, g));
    MAP.portals.forEach((q, i) => offer(q.button, 16, 120, () => guard(p) ? setPortal(i, !portals[i]) : say("Only guards can open a portal", 3)));
    best?.();
}
function nextWeather() { const all = Object.keys(WEATHER); setWeather(all[(all.indexOf(weather) + 1) % all.length]); say("Weather: " + weather); }
function nextSpeed() { const all = Object.keys(SPEEDS); speed = all[(all.indexOf(speed) + 1) % all.length]; say("Speed of the wild roads: " + speed); }
const top = MAP.portals.map(q => q.to);
const GO = { main: [[0, 0, 4], 180], table: [[800, 420, 324], 90], cell: [[-1105, -550, 4], 90], gallery: [[-700, -400, 146], 90], armory: [[1400, 560, 4], 0], lift: [[800, 120, 4], 90], east: [[1560, 0, 6], 0], west: [[-1560, 0, 6], 180], mushroom: [[520, -460, 4], 0], wind: [[-1300, 330, 4], 180], ledge: [[-600, -1200, -694], 270],
    hide: [[-4700, -1650, 4], 90], sniper: [[-4700, 1680, 132], 270], climb: [[3850, 560, 4], 180], easy: [top[0], 180], medium: [top[1], 180], hard: [top[2], 180], extreme: [top[3], 180] };
function go(p, where) {
    const s = islands.find(q => q.name.toLowerCase() === where); if (s) { if (s.state !== "home") return say("This island is moving"); return move(p, add(s.at, [0, -640, 6]), 90); }
    if (where === "rocks") { const n = islands.find(q => q.dock === 1); return move(p, add(n.at, [640, 0, 6]), 0); }
    if (GO[where]) return move(p, ...GO[where]); say("!go " + Object.keys(GO).join(" ") + " rocks " + MAP.islands.join(" "), 12);
}
const wanted = () => [...MAP.cells.map(c => c.name), ...MAP.doors.map(c => c.name), ...MAP.portals.map((_, i) => "portal_" + i), ...islands.flatMap(s => ["island_" + s.name, "panel_" + s.name]), ...roads.flatMap(r => [...r.pieces.flatMap((_, i) => [pieceName(r, i), "v_" + pieceName(r, i)]), "bud_" + r.name, ...(r.seeds ?? []).map((_, j) => `seed_${r.name}_${j}`)]), ...rocks.map(k => "rock_" + k.i), ...MAP.rides.flatMap(r => Array.from({ length: MAP.leaves }, (_, i) => `leaf_${r.name}_${i}`)),
    ...Object.keys(MAP.pads).flatMap(i => ["pad_" + i, "padtext_" + i]), ...MAP.docks.flatMap((_, i) => [`way_${i}_far`, `way_${i}_dock`, `radar_${i}`]), "sky_fog", "rain", "gust", "look_flash", ...Object.keys(WEATHER).flatMap(n => ["look_" + n, ...(WEATHER[n].sky ? ["sky_" + n] : [])]), ...["wind", "crack", "thunder", "horn", "click", "boing", "note0", "note7"].map(n => "snd_" + n)];
function check() {
    const missing = wanted().filter(n => !named(n).length); say(missing.length ? `MISSING ${missing.length}: ${missing.slice(0, 12).join(" ")}` : `All ${wanted().length} parts are there`, 15); if (missing.length) Console.Log("sky: missing " + missing.join(" "));
    for (const s of islands) { const e = entityOf(s), c = named("panel_" + s.name)[0]; if (!e || !c) continue; const at = arr(e.GetAbsOrigin()), off = size(sub(at, s.at)), child = size(sub(sub(arr(c.GetAbsOrigin()), at), MAP.panel)); say(`island ${s.name}: ${s.state}, wrong by ${off.toFixed(1)}, its button by ${child.toFixed(1)}`, 15); }
}
const ORDERS = {
    go: (p, v) => go(p, v), shuffle, check, weather: (p, v) => { if (!WEATHER[v]) return nextWeather(); setWeather(v); say("Weather: " + v); }, speed: (p, v) => { if (!SPEEDS[v]) return nextSpeed(); speed = v; say("Speed of the wild roads: " + v); },
    cells: () => openCells(!cells.open), portals: () => { const on = portals.some(x => !x); portals.forEach((_, i) => setPortal(i, on)); }, road: (p, v) => { const i = roads.findIndex(d => d.label?.toLowerCase() === v); if (i >= 0) toggleRoad(i); else say("!road n   nw ne s sw se w e"); }, all: () => { if (!shuffling) for (const r of roads) if (r.kind === "warden" && r.state === "off") grow(r); },
    ride: (p, v) => { const s = islands.find(q => q.name.toLowerCase() === (v ?? "colors")); if (!s || shuffling) return say("!ride colors arenas race wipeout slither hall, when the islands stand still"); go(p, s.name.toLowerCase()); shuffle(); },
    where: p => say(`${p.at.map(x => Math.round(x)).join(" ")}   look ${Math.round(p.pawn.GetEyeAngles().yaw)}`, 12), help: () => say("!go !cells !portals !shuffle !ride colors !road n !all !speed !weather !check !where", 12),
};
Instance.OnPlayerChat(({ player, text }) => safely("chat", () => { const [word, value] = text.trim().toLowerCase().split(/\s+/), pawn = player?.GetPlayerPawn(); if (!word.startsWith("!") || !pawn?.IsValid() || !pawn.IsAlive()) return; now = Instance.GetGameTime(); wake(); (ORDERS[word.slice(1)] ?? ORDERS.help)(person(pawn), value); }));

// ---------------------------------------------------------------- loop
function wake() { Instance.SetNextThink(Instance.GetGameTime()); }
Instance.SetThink(() => {
    now = Instance.GetGameTime(); Instance.SetNextThink(now); const dt = clamp(now - last, 0, .1); last = now;
    safely("players", () => { players = Instance.GetAllPlayerControllers().map(c => c?.GetPlayerPawn()).filter(p => p?.IsValid() && p.IsAlive() && !p.IsNoclipping()).map(person); });
    runWaiting(); safely("islands", () => updateIslands(dt)); for (const r of roads) safely("road", () => { if (flying && (r.fixed || r.kind === "wild")) pause(r, dt); else updateRoad(r); }); safely("round", () => updateRound(dt)); safely("rocks", () => { if (flying) for (const k of rocks) k.time += dt; else updateRocks(); }); safely("leaves", updateLeaves); safely("animation", updateAnims); safely("air", () => updateAir(dt));
    for (const p of players) {
        safely("weather push", () => updateWeatherPush(p, dt)); if (!p.frozen) { safely("wind", () => updateWind(p, dt)); safely("mushroom", () => updateMushroom(p)); } safely("use", () => { if (p.pawn.WasInputJustPressed(CSInputs.USE)) use(p); });
        if (p.at[2] < MAP.death) safely("fall", () => { if (now < cells.at + SAFE) return move(p, [-200, 0, 4], 180); p.fell++; p.ride = undefined; p.pawn.TakeDamage({ damage: 9999, damageTypes: CSDamageTypes.GENERIC, damageFlags: CSDamageFlags.IGNORE_ARMOR }); });
    }
    if (flying) Instance.QueueAfterThinks(() => { if (flying) safely("frozen", holdFrozen); });
    safely("text", () => {
        news = news.filter(n => n.end > now); const p = players[0]; if (!p) return; const v = arr(p.pawn.GetAbsVelocity()), lines = [`${cells.open ? "cells open" : cells.at < 1e9 ? `cells open in ${Math.ceil(cells.at - now)}` : "cells closed"}   weather ${weather}   road speed ${speed}   your speed ${Math.round(Math.hypot(v[0], v[1]))}`, ...news.map(n => n.text)];
        if (shuffling) lines.splice(1, 0, "THE ISLANDS ARE MOVING" + (flying ? "   nobody can move" : "")); Instance.DebugScreenText({ text: lines.join("\n"), x: 560, y: 110, duration: .05 });
    });
});
function reset() {
    now = last = Instance.GetGameTime(); wake(); waiting = []; news = []; found = new Map(); shuffling = coming = false; for (const p of people.values()) Object.assign(p, { ride: undefined, free: 0, bounce: 0 });
    for (const [name, value] of Object.entries(SETTINGS)) safely(name, () => Console.SetConvar(name, value));
    for (const r of roads) { r.live = r.pieces.map(() => 1); safely("clear", () => clearRoad(r));  safely("color", () => color(r, "120 120 120")); }
    for (const k of rocks) { k.state = "up"; safely("rock", () => { put("rock_" + k.i, k.at); show("rock_" + k.i); paint("rock_" + k.i, 255, 255, 255); }); }
    thaw(); safely("round", resetRound); safely("weather", () => setWeather("clear")); safely("fly in", () => { flyIn(); tablePlaces(); }); say("Look at the sky: the islands arrive.   !help shows all commands", 10);
}
Instance.OnActivate(reset);
Instance.OnRoundStart(reset);
Instance.OnPlayerReset(({ player }) => { wake(); Instance.QueueAfterThinks(() => safely("spawn", () => { if (!player?.IsValid()) return; const p = person(player); p.ride = p.frozen = undefined; if (!flying && player.IsAlive() && player.GetMoveType() === CSMoveType.NONE) player.SetMoveType(CSMoveType.WALK); })); });
Instance.OnScriptReload({ after: reset });
