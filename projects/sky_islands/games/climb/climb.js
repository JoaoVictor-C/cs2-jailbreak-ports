// Sky climb: THE NIGHT GLOBE. Climb 0 = THE TOWER, around the tower into the globe and out at its top. There climb 1 starts = THE MOON, harder, around the crystal spire. Each: 6 sections, between them terraces that save. Places come from build_climb.py and moon.py.
// The machines are pictures that the script moves, who touches one is thrown. Player models are never changed (servers have their own skins).
import { Instance, Console, Entities, CSInputs, CSDamageTypes, CSDamageFlags, CSMoveType, CustomCameraMode } from "cs_script/point_script";

const GAME = "climb", MAP = /*MAPDATA*/{};
const DEBUG = true;             // tab TEST, bots, dead players come back
const O = [0, 0, 0];            // middle of the plaza. The final map moves it (not the trains, they are entities of the map)
const FREE = "free climb", RACE = "race", STORM = "the storm";
const PLAY = [["mode", "Mode", [FREE, RACE, STORM]], ["way", "Open climbs", ["both", "tower only", "moon only", "none"]], ["fall", "Who falls goes to", ["the last terrace", "one terrace lower", "the ground"]], ["level", "Difficulty", ["normal", "hard", "insane", "impossible"]], ["limit", "Time", ["3 min", "5 min", "8 min", "12 min", "20 min"], "8 min"], ["safe", "Who is safe", ["first half", "all but one", "first 5", "first 3", "only the winner"]], ["damage", "Damage for the others", ["none", "25", "50", "deadly"]]];
const ADV = [["view", "View", ["own eyes", "from behind"]], ["swing", "Pendulums, hands", ["on", "off"]], ["feathers", "Feathers, plates", ["fall", "stay"]], ["stars", "Stars", ["take turns", "always there"]], ["force", "Throws", ["normal", "soft", "wild"]], ["storm", "The storm climbs", ["normal", "slow", "fast"]], ["notes", "Steps play notes", ["on", "off"]], ["music", "Music", ["on", "off"]]];
const MODS = [["moon", "MOON", "Everybody jumps high and lands late."], ["wind", "WIND", "Gusts push you in the air. You hear them coming."], ["glass", "THIN FEATHERS", "Feathers and plates fall at once."], ["one", "ONE CHANCE", "Who falls starts again on the ground."]];
const PACE = { normal: 1, hard: 1.2, insane: 1.4, impossible: 1.6 }, SWING = [3.4, 2.6], STAR = [3], BOTH = [.75, .65, .5, .4], SPEED = [105], WIDE = [46, 36], HAND = 30, LOOP = 248;        // seconds of a swing, how long a star shines, so long both stars (for each difficulty), speed of a planet. WIDE = degrees of a swing, HAND = degrees per second of the clock hands
/*INCLUDE ../core.js*/

const LEVELS = ["normal", "hard", "insane", "impossible"], SETS = ["long", "strafes"];        // every difficulty has its own steps and walls (lv in build_climb.py and moon.py), and everything that moves is faster (PACE)
const FALL = [1, 1.3, 2.2, 3], HOP = [1, 1.08, 1.17, 1.4], DRIFT = [[0, 0], [0, 0], [50, 1.3], [85, 1.6]], SWIRL = [40, 80, 125, 170], BREATH = [[1, 0], [1, 0], [2.8, .8], [2.2, 1.1]];        // for each difficulty: feathers and crystals fall so much sooner, hop plates (HOP: with FALL it was too hard for João), clouds drift so far and fast, the wind turns so fast, it blows and rests so many seconds
const game = { phase: "off", on: false, mode: FREE, list: [], done: [], out: [], began: 0, end: 0, need: 1, best: [], last: [] }, sent = {}, clocks = { swing: [0, 0], star: [0], spin: 0, hand: 0, wind: 0 }; let sea = -200, gust = { at: 0, until: 0, d: [0, 0] };
const rad = a => a * Math.PI / 180, real = f => f - Math.floor(f), pace = () => PACE[options.play.level], level = () => LEVELS.indexOf(options.play.level), there = s => !s.lv || s.lv.includes(level()), bestOf = r => game.best[r + 2 * level()], open = r => ["both", ["tower only", "moon only"][r]].includes(options.play.way), running = () => game.phase !== "off", playing = p => game.on && game.list.includes(p) && !p.place && !p.lost;
const glide = (name, at, angles, jump) => { const o = { position: V(...add(O, at)), angles: { pitch: 0, yaw: 0, roll: 0, ...angles } }; for (const e of named(name)) jump ? e.Teleport(o) : e.Move(o); };
const place = n => n + (n % 10 === 1 && n % 100 !== 11 ? "ST" : n % 10 === 2 && n % 100 !== 12 ? "ND" : n % 10 === 3 && n % 100 !== 13 ? "RD" : "TH"), clockText = t => `${Math.floor(Math.max(0, t) / 60)}:${String(Math.floor(Math.max(0, t) % 60)).padStart(2, "0")}`, left = n => { const k = Math.max(0, game.need - n); return `${k} ${k === 1 ? "place" : "places"} left`; };
const height = p => p.pawn.GetEyePosition().z - O[2] - p.at[2] + 8, turnTo = (a, b) => (((a - b + 540) % 360) + 360) % 360 - 180;
const TIPS = [["jump from column to column", "wait for the golden pendulum", "they hold 3 seconds, then they fall", "a cloud throws you to the next one. S = straight up", "they carry you, look for the next one", "stars take turns. Inside: crystals, quick! Outside: springs"], ["look up, turn sideways, hold W and D: fast! Let go to jump", "run up and jump at the very edge", "jump again at once, keep the beat of the pendulums", "jump over the golden hands, duck under the silver ones", "fly from stream to stream", "jump, then turn in the air around the glass"]];
const tip = (r, k) => level() > 1 && !r && k === 3 ? "they drift and only throw you up: steer yourself" : level() > 1 && r && k === 4 ? "the wind turns and rests: steer against it" : TIPS[r][k];
const partOf = (r, k) => MAP.routes[r ?? 0].names[k], topOf = r => MAP.routes[r].top, first = () => open(0) ? 0 : 1, last = () => open(1) ? 1 : 0;

// ---------------------------------------------------------------- where does he stand? On a step { r, k, j, s }, a terrace { r, rest }, the ground or the top
function lands(p) { const v = p.pawn.GetAbsVelocity().z, was = p.vz ?? 0; p.vz = v; return grounded(p) || was < -60 && v > 100 && now > (p.pushedAt ?? 0) + .2; }        // who holds jump is on the floor for less than a tick: falls in one, goes up in the next
function spot(p, m = 0) {
    const [x, y, z] = p.at; if (Math.hypot(x, y) < 332 && Math.abs(z - MAP.top) < 60 || Math.hypot(x, y) < 245 && Math.abs(z - topOf(1)[0]) < 60) return { top: true }; if (z < 8) return z > -60 ? { ground: true } : undefined; const a = Math.atan2(y, x) * 180 / Math.PI, d = Math.hypot(x, y);
    for (let r = 0; r < MAP.routes.length; r++) {
        const q = MAP.routes[r]; for (let k = r ? 0 : 1; k < 7; k++) { const t = q.rests[k]; if (Math.abs(z - t.z) < 7 + m && d > 300 && d < 500 && Math.abs(turnTo(a, t.a)) < MAP.half + 3) return { r, rest: k }; }
        for (let k = 0; k < 6; k++) { if (z < q.rests[k].z - 30 || z > q.rests[k + 1].z + 60) continue; const l = q.parts[k].steps; let best; for (let j = 0; j < l.length; j++) { const s = l[j], [sx, sy, sz] = s.train === undefined ? [s.x, s.y, s.z] : trains[s.train].at; if (!s.cloud && !s.wind && !s.ladder && there(s) && Math.abs(z - sz) < (s.tol ?? 9) + m && onStep(s, x, y, sx, sy, a, d)) { if (s.arc) return { r, k, j, s }; const c = s.box ? rad(s.box[0]) : 0, side = s.box ? Math.abs((y - sy) * Math.cos(c) - (x - sx) * Math.sin(c)) : Math.hypot(x - sx, y - sy) - s.r; if (!best || side < best.side) best = { r, k, j, s, side }; } } if (best) return best; }        // feathers are close together at the tower, and so are the lanes of the stars: the nearest one counts
       
    }
}
function onStep(s, x, y, sx, sy, a, d) {        // a piece of a ring, a feather (box) or something round
    if (s.arc) { const t = ((a - s.arc[0]) % 360 + 360) % 360; return d > s.arc[2] - 20 && d < s.arc[3] + 20 && (t < s.arc[1] + 3 || t > 357); } const dx = x - sx, dy = y - sy; if (!s.box) return Math.hypot(dx, dy) < s.r + 24;
    const c = Math.cos(rad(s.box[0])), q = Math.sin(rad(s.box[0])); const u = dx * c + dy * q; return u > -s.box[2] && u < s.box[3] && Math.abs(dy * c - dx * q) < s.box[1];
}
const roof = p => { p.route = undefined; p.cp = 0; p.began = undefined; p.lift = undefined; const s = pick(MAP.seats2); move(p, s.slice(0, 3), s[3]); };        // the terrace over the globe
const home = p => { p.route = undefined; p.cp = 0; p.began = undefined; p.lift = undefined; const s = pick(MAP.seats); move(p, s.slice(0, 3), s[3]); };
function back(p, lower) {        // to his terrace
    p.lift = undefined; p.step = undefined; p.pushedAt = now; free(p); if (lower && (options.mods.has("one") || options.play.fall === "the ground")) p.cp = 0; else if (lower && options.play.fall === "one terrace lower") p.cp = Math.max(0, p.cp - 1);
    if (!p.cp && p.route !== 1 || p.route === undefined) { if (playing(p)) { p.cp = 0; p.route = undefined; const s = game.spots.get(p.slot) ?? pick(MAP.seats); move(p, s.slice(0, 3), s[3]); } else home(p); return; }
    const t = MAP.routes[p.route].rests[p.cp], a = rad(t.a + random(-8, 4)), d = MAP.rad + random(-40, 40); move(p, [d * Math.cos(a), d * Math.sin(a), t.z + 3], t.yaw);
}
function fell(p) { p.falls = (p.falls ?? 0) + 1; sound("fall", p.at); if (!p.bot) message(p, "flash", .12); back(p, true); }
function note(p, n) { if (options.adv.notes === "on") sound("n" + clamp(n, 0, MAP.notes - 1), p.at); }

// ---------------------------------------------------------------- everybody, every tick
function runClimb() {
    for (const p of players) {
        if (!p.alive) continue; if (running() && game.phase === "count") { if (game.list.includes(p)) { const s = game.spots.get(p.slot); if (Math.hypot(p.at[0] - s[0], p.at[1] - s[1]) > 14) move(p, s.slice(0, 3)); } continue; }
        if (p.at[2] < -250 || p.at[2] > topOf(1)[0] + 900 || Math.hypot(p.at[0], p.at[1]) > MAP.out + 900) { home(p); continue; } if (p.lift) { lift(p); continue; }
        const landed = lands(p), cp = p.cp ?? 0, q = landed ? spot(p, grounded(p) ? 0 : 6) : undefined; if (p.route !== undefined && (cp || p.route) && p.at[2] < MAP.routes[p.route].rests[cp].z - 105) { fell(p); continue; }
        if (landed && q && p.push) free(p); if (!q) continue; p.globe = !!q.top && p.at[2] < MAP.top + 60; if (q.ground) { if (p.route !== undefined && !cp) { p.route = undefined; p.step = undefined; } continue; } if (q.top) continue;
        // shortcuts are welcome (João, 2026-12-27): on his climb everything counts, a terrace saves also when he left some out
        if (q.rest === 0) { if (p.route === undefined) { if (!open(1)) hint(p, "The climb to the moon is closed"); else begin(p, 1); } else if (!cp) p.step = undefined; continue; }
        if (q.rest !== undefined) { if (q.r !== p.route) { wrong(p); continue; } p.step = undefined; if (q.rest > cp) { const skipped = q.rest - cp - 1; p.cp = q.rest; sound("saved", p.at); if (q.rest < 6) big(p, partOf(q.r, q.rest), skipped ? `SKIP! ${skipped} left out` : tip(q.r, q.rest), 1.6); else big(p, "THE LIGHT", "step into the beam", 1.6); } if (q.rest === 6) beam(p); continue; }
        if (p.route === undefined && !q.k && !q.r) { if (!open(0)) { hint(p, "This way is closed"); wrong(p); continue; } begin(p, 0); } else if (q.r !== p.route) { wrong(p); continue; }
        const id = q.k * 100 + q.j; if (p.step !== id) { p.step = id; note(p, (q.s.n ?? q.j) + (q.k % 2) * 3); if (q.s.fea) press(q.s.e); }
    }
}
function begin(p, r) { p.route = r; p.cp = 0; p.step = undefined; p.began = playing(p) ? game.began : now; big(p, MAP.routes[r].name, tip(r, 0), 1.4); }
function wrong(p) { if (p.route !== undefined && p.cp) { hint(p, "That is not your way"); back(p); } else if (p.route === 1 || p.at[2] > MAP.top) { hint(p, "Start on the terrace over the globe"); if (p.route === 1) back(p); else roof(p); } else home(p); }        // on the other climb, or in the middle without a start
function beam(p) { const t = MAP.routes[p.route].rests[6]; if (Math.hypot(p.at[0] - t.x, p.at[1] - t.y) > 40) return; p.lift = { r: p.route, at: now }; sound("beam", p.at); if (playing(p)) { if (p.route === last()) arrive(p); else { record(p, p.route, now - game.began); big(p, "THE MOON", "the second climb", 2); } } else if (!running() || !game.list.includes(p)) freeTop(p); }
function lift(p) {        // up through the globe, then to the middle
    const r = p.lift.r, T = topOf(r), done = () => { p.lift = undefined; p.route = playing(p) && r < last() ? 1 : undefined; p.cp = 0; p.step = undefined; }, t = MAP.routes[r].rests[6], [x, y, z] = p.at, d = Math.hypot(x, y); if (now - p.lift.at > 8) { move(p, [0, -180, topOf(r)[0] + 4], 90); return done(); }
    if (z < T[0] + 36 && !p.lift.over) return p.pawn.Teleport({ velocity: V((t.x - x) * 4, (t.y - y) * 4, clamp((now - p.lift.at) * 900, 200, 640)) }); if (!p.lift.over) { p.lift.over = now; if (!p.bot) message(p, "flash", .35); } if (d > T[1] - 80) return p.pawn.Teleport({ velocity: V(-x / d * 260, -y / d * 260, 60) }); done();
}
function record(p, r, time) { const b = game.best[r + 2 * level()] ??= [], old = b.find(q => q.name === p.name); if (old) { if (time < old.time) old.time = time; } else b.push({ name: p.name, time }); b.sort((a, c) => a.time - c.time); b.length = Math.min(b.length, 5); return b[0].name === p.name && b[0].time === time; }
function freeTop(p) { const r = p.route, time = now - (p.began ?? now), best = record(p, r, time), text = clockText(time); p.began = undefined; later(1.6, () => { if (alive(p)) { result(p, true, best ? "NEW RECORD" : "YOU MADE IT", `${MAP.routes[r].name}: ${text}${!r && open(1) ? ". The moon is waiting" : ""}`, 4); effect("confetti", 6, add(p.at, [0, 0, 90]), 4); sound("win", p.at); } }, "effect"); }

// ---------------------------------------------------------------- thrown: until he lands S and strafing do not change where he flies (as in Wipeout, measured in CS2)
const force = () => ({ normal: 1, soft: .7, wild: 1.4 })[options.adv.force];
function free(p) { p.push = undefined; if (p.pawn?.IsValid() && p.pawn.GetMoveType() === CSMoveType.FLYGRAVITY) p.pawn.SetMoveType(CSMoveType.WALK); }
function runPush() { for (const p of players) { const q = p.push; if (!q) continue; const v = p.pawn.GetAbsVelocity(), age = now - q.at, l = Math.hypot(q.x, q.y) || 1, along = (v.x * q.x + v.y * q.y) / l; if (!p.alive || p.pawn.GetMoveType() !== CSMoveType.FLYGRAVITY || age > 1 || age > .1 && (grounded(p) || along < l - 90)) free(p); else if (age > 0) p.pawn.Move({ velocity: V(q.x, q.y, v.z) }); } }
function thrown(p, v) { if (now < (p.thrownAt ?? 0)) return; p.thrownAt = now + .7; p.pushedAt = now; p.fly = undefined; const k = force(); p.push = { x: v[0] * k, y: v[1] * k, at: now }; p.pawn.SetMoveType(CSMoveType.FLYGRAVITY); p.pawn.Teleport({ velocity: V(v[0] * k, v[1] * k, v[2]) }); sound("hit", p.at); effect("spark", 6, add(p.at, [0, 0, 40]), .6); }
function keys(p) { const k = n => p.pawn.IsInputPressed(CSInputs[n]) ? 1 : 0, f = k("FORWARD") - k("BACK"), s = k("LEFT") - k("RIGHT"), l = Math.hypot(f, s); if (!l) return [0, 0]; const a = rad(p.pawn.GetEyeAngles().yaw); return [(f * Math.cos(a) - s * Math.sin(a)) / l, (f * Math.sin(a) + s * Math.cos(a)) / l]; }

// ---------------------------------------------------------------- the machines
const ALL = MAP.routes.flatMap((q, r) => q.parts.flatMap((part, k) => part.steps.map((s, j) => ({ ...s, wi: r, k, j, dip: 0, t: undefined })))), CLOUDS = ALL.filter(s => s.cloud).map(c => ({ ...c, last: !c.pad && c.j === MAP.routes[c.wi].parts[c.k].steps.length - 1 })), FEAS = ALL.filter(s => s.fea), STARS = ALL.filter(s => s.star !== undefined);
const swingAt = (i, t = 0) => { const c = MAP.pends[i][0]; return WIDE[c] * Math.sin(2 * Math.PI * (clocks.swing[c] + t * (c ? 1 : pace()) / SWING[c] + MAP.pends[i][6])); };        // t = so many seconds from now
function runPends(dt) {
    clocks.swing[0] += dt * pace() / SWING[0]; clocks.swing[1] += dt / SWING[1];        // 1 = over the hop plates: always the same beat
    MAP.pends.forEach(([, x, y, z, a, long], i) => {
        const on = options.adv.swing === "on" && MAP.pends[i][7].includes(level()), s = on ? swingAt(i) : 0, name = "pend_" + i; if (sent[name] !== on) { sent[name] = on; show(name, on); } if (!on) return; glide(name, [x, y, z], { yaw: a, pitch: s }); const f = MAP.pends[i], low = Math.sign(s); if (f.was && low !== f.was) sound("tick", [x, y, z - long]); f.was = low;
        const out = -long * Math.sin(rad(s)), c = [x + out * Math.cos(rad(a)), y + out * Math.sin(rad(a)), z - long * Math.cos(rad(s))], way = Math.cos(2 * Math.PI * (clocks.swing[f[0]] + f[6])) > 0 ? -1 : 1;
        for (const p of players) if (p.alive && !p.lift) { const h = clamp(c[2], p.at[2] + 14, p.at[2] + Math.max(20, height(p) - 14)); if (Math.hypot(p.at[0] - c[0], p.at[1] - c[1], h - c[2]) < (f[0] ? 29 : 36)) thrown(p, [way * 330 * Math.cos(rad(a)), way * 330 * Math.sin(rad(a)), 190]); }
    });
}
function press(e) { const f = FEAS.find(q => q.e === e); if (f && f.t === undefined && options.adv.feathers === "fall") f.t = 0; }
// only the picture shakes. The solid part stays still until it falls: on a shaking floor jumps get lost (João: feathers are impossible, 2026-12-27)
function runLevels() {        // the guard changes the difficulty: other plates, other walls
    const lv = level(); if (sent.level === lv) return; sent.level = lv; for (const k of SETS) for (let i = 0; i < 4; i++) show(`${k}_${i}`, i === lv); for (const [e, lvs] of MAP.only) show(e, lvs.includes(lv)); for (const f of FEAS) if (f.lv) { f.t = undefined; glide(f.e, [f.x, f.y, f.z], {}, true); show(f.e, there(f)); show("solid_" + f.e, there(f)); }
}
function runFeathers(dt) {
    for (const f of FEAS) {
        if (f.t === undefined || !there(f)) continue; const hold = options.mods.has("glass") ? .45 : f.hold / (f.wi ? HOP : FALL)[level()], was = f.t; f.t += dt; const t = f.t - hold, at = [f.x, f.y, f.z];
        if (t < 0) glide(f.e, [f.x, f.y, f.z + 1.4 * Math.sin(f.t * 50) * Math.min(1, f.t / hold + .2)]); else if (t < .9) { if (was < hold) { sound("drop", at); show("solid_" + f.e, false); } glide(f.e, [f.x, f.y, f.z - 330 * t * t], { yaw: 26 * Math.sin(t * 5) }); } else if (was - hold < .9) show(f.e, false); else if (t > (f.hold < 1 ? 1.8 : 3.2)) { f.t = undefined; glide(f.e, at, {}, true); show(f.e); show("solid_" + f.e); }
    }
}
// Clouds: normal and hard throw to the next one. Insane: they drift and throw on in the direction he flies. Impossible: only up, he keeps his own speed. The last one always shoots through the hole of the globe. Springs (pad): only up
const cloudAt = (c, t = 0) => { const [far, fast] = c.pad || c.last ? [0, 0] : DRIFT[level()], k = 1 + far * Math.sin((now + t) * fast + c.j * 2) / Math.hypot(c.x, c.y); return [c.x * k, c.y * k]; };
function runClouds(dt) {
    for (const c of CLOUDS) {
        c.dip = Math.max(0, c.dip - dt * 2.2); const [cx, cy] = cloudAt(c), z = c.z + (c.pad ? 0 : 3 * Math.sin(now * 1.4 + c.j * 2)) - 20 * Math.sin(Math.PI * c.dip); glide(c.e, [cx, cy, z], { yaw: (now * (c.pad ? 40 : 7) + c.j * 50) % 360 });
        for (const p of players) {
            if (!p.alive || p.lift || Math.hypot(p.at[0] - cx, p.at[1] - cy) > c.r + 14 || p.at[2] > c.z + 6 || p.at[2] < c.z - 40 || p.pawn.GetAbsVelocity().z > 40 || now < (p.pushedAt ?? 0) + .15) continue; if (p.route === undefined && !c.k && open(0)) begin(p, 0); if (p.route !== c.wi) { wrong(p); continue; }
            const v0 = p.pawn.GetAbsVelocity(), own = Math.hypot(v0.x, v0.y), up = p.pawn.IsInputPressed(CSInputs.BACK) && !p.pawn.IsInputPressed(CSInputs.FORWARD); let v; if (up) v = [0, 0]; else if (c.pad || level() > 2 && !c.last) { const k = Math.min(1, 340 / (own || 1)); v = [v0.x * k, v0.y * k]; } else if (level() > 1 && !c.last) { const k = Math.min(340, Math.max(own, 290)), a = own > 80 ? Math.atan2(v0.y, v0.x) : rad(p.pawn.GetEyeAngles().yaw); v = [Math.cos(a) * k, Math.sin(a) * k]; }        // where he flies, not the key he holds: who strafes holds A or D and was thrown sideways
            else { const T = (c.vz + Math.sqrt(c.vz ** 2 - 1600 * (c.to[2] - c.z - 6))) / 800; v = [(c.to[0] - p.at[0]) / T, (c.to[1] - p.at[1]) / T]; }
            free(p); p.pushedAt = now; p.step = c.k * 100 + c.j; p.pawn.Teleport({ position: V(O[0] + p.at[0], O[1] + p.at[1], O[2] + c.z + 6), velocity: V(v[0], v[1], c.vz) }); c.dip = 1; sound("cloud", p.at); note(p, c.pad ? c.n : 4 + c.j * 2);
        }
    }
}
// golden stars (0) and blue stars (1) take turns, for a moment both are there
function starNow(r, t = 0) { const T = STAR[r] / pace(), s = real(clocks.star[r] / 2 + t * pace() / STAR[r] / 2) * 2, k = Math.floor(s), l = (s - Math.floor(s)) * T; return { k, left: T - l, both: T - l < BOTH[level()] }; }        // k shines, the other one comes when both
const shines = (r, k, t = 0) => { if (options.adv.stars !== "take turns") return true; const q = starNow(r, t); return q.k === k || q.both; };
function runStars(dt) {
    for (const r of [0]) clocks.star[r] += dt * pace() / STAR[r];
    for (const s of STARS) { const on = there(s) && shines(s.wi, s.star), q = starNow(s.wi), warn = options.adv.stars === "take turns" && q.k === s.star && q.both && Math.floor(q.left * 9) % 2 === 0; if (sent[s.e] !== on) { sent[s.e] = on; show(s.e, on); } const c = warn ? 2 : s.star; if (sent["c" + s.e] !== c) { sent["c" + s.e] = c; tint(s.e, [[255, 214, 110], [130, 190, 255], [255, 255, 255]][c]); } }
}
// the engine moves the planets and carries people, the script turns them around
const trains = MAP.trains.map(t => ({ ...t, at: [...t.a], to: 1, wait: 1, still: 0, long: Math.hypot(...t.a.map((v, i) => v - t.b[i])) }));
function runTrains(dt) {
    for (const s of trains) {
        const e = named(s.e)[0]; if (!e) continue; const q = e.GetAbsOrigin(), at = [q.x - O[0], q.y - O[1], q.z - O[2]], near_ = v => Math.hypot(...at.map((x, i) => x - v[i])); s.still = Math.hypot(...at.map((x, i) => x - s.at[i])) < .01 ? s.still + dt : 0; s.at = at;
        if (s.wait) { if (now < s.wait) continue; s.wait = 0; s.still = 0; tell(s.e, s.to ? "StartForward" : "StartBackward"); tell(s.e, "SetSpeedReal", SPEED[s.way] * pace()); continue; }
        if (near_(s.to ? s.b : s.a) < 3 || s.still > .5) { tell(s.e, "Stop"); s.wait = now + .9; s.to = near_(s.a) < near_(s.b) ? 1 : 0; }
    }
}
// streams of wind: they lift, inside one you fly where you steer
// It turns around its middle (SWIRL). Insane and impossible: it blows for a while, then it rests and he sinks (BREATH), every stream at another moment
const blows = (j, t = 0) => { const [on, off] = BREATH[level()]; return !off || (clocks.wind + t + j * 1.3) % (on + off) < on; };
function runWind(dt) {
    clocks.wind += dt;
    MAP.streams.forEach(([x, y, z0, z1, r], j) => {
        const on = blows(j), soon = on && !blows(j, .5); for (let i = 0; i < 3; i++) { const e = `gust_${j}_${i}`, seen = on && !(soon && Math.floor(now * 10) % 2); if (sent[e] !== seen) { sent[e] = seen; show(e, seen); } glide(e, [x, y, z0 + (z1 - z0) * real(now * 160 / (z1 - z0) + i / 3)], { yaw: now * 60 % 360 }); }
        for (const p of players) {
            const dx = p.at[0] - x, dy = p.at[1] - y, l = Math.hypot(dx, dy); if (!p.alive || p.lift || l > r || p.at[2] < z0 - 10 || p.at[2] > z1 + 10) continue; if (p.route !== 1) { wrong(p); continue; } const id = 400 + j; if (p.step !== id) { p.step = id; note(p, 3 * j + 2); sound("cloud", p.at); }
            const v = p.pawn.GetAbsVelocity(), d = keys(p), s = SWIRL[level()] * Math.min(1, l / 30) / (l || 1), to = (a, b, m) => a + clamp(b - a, -m, m); p.pawn.Teleport({ velocity: V(to(v.x, d[0] * 240 - dy * s, 900 * dt), to(v.y, d[1] * 240 + dx * s, 900 * dt), to(v.z, on ? clamp((z1 - p.at[2]) * 4, -80, 330) : -120, 2600 * dt)) });
        }
    });
}
// ladders without a floor: the one you hold shines and plays its note. Everybody may begin where he likes and leave some out (João found a shortcut, 2026-12-27)
const LADDERS = MAP.routes[1].parts[0].steps, rungs = LADDERS.map(() => 0), falls = LADDERS.map(() => undefined), firsts = [];
// a violet one gives everybody who takes it the full time, so nobody falls because of the one in front (at most 3 seconds more)
function runLadders(dt) {
    for (const p of players) {
        if (!p.alive || p.lift || p.at[2] < LADDERS[0].ladder[0] - 80) continue;
        const j = LADDERS.findIndex(({ x, y, z, ladder: [foot, nx, ny, half] }) => { const dx = p.at[0] - x, dy = p.at[1] - y; return p.at[2] < z + 6 && p.at[2] > foot - 74 && Math.abs(dx * nx + dy * ny) < 36 && Math.abs(dy * nx - dx * ny) < half + 18; }); if (j < 0 || falls[j] > LADDERS[j].hold / pace()) continue;
        if (p.route === undefined && p.globe && open(1)) begin(p, 1); if (p.route !== 1) { if (!grounded(p)) wrong(p); continue; } rungs[j] = now + .5; if (p.step === j) continue; p.step = j; note(p, j); if (LADDERS[j].hold && options.adv.feathers === "fall") { if (falls[j] === undefined) firsts[j] = now; if (falls[j] === undefined || now - firsts[j] < 3) falls[j] = 0; } if (!LADDERS[j].hold && LADDERS[j + 1].hold) hint(p, "Violet ladders fall. Be fast!"); if (j === LADDERS.length - 1) hint(p, "Jump to the terrace");
    }
    LADDERS.forEach(({ x, y, z, hold }, j) => {        // the violet ones hold for a moment, fall and come back
        if (falls[j] === undefined) return; const h = hold / pace(), was = falls[j], t = (falls[j] += dt) - h, e = "lad_" + j; if (t < 0) return; if (was < h) { show("ladder_" + j, false); sound("drop", [x, y, z]); }
        if (t < .8) glide(e, [x, y, z - 420 * t * t]); else if (was - h < .8) show(e, false); else if (t > 1.2) { falls[j] = undefined; glide(e, [x, y, z], {}, true); show(e); show("ladder_" + j); }
    });
    rungs.forEach((t, j) => { const f = falls[j], h = LADDERS[j].hold / pace(), on = now < t && !(f > h) && !(f > h * .45 && Math.floor(f * 12) % 2), k = "lit_" + j; if (sent[k] !== on) { sent[k] = on; show(k, on); } });
}
// the hands of the big clock come towards the player: golden = jump, silver = duck
const DIAL = MAP.routes[1].parts[3].steps[0], handAt = i => ((clocks.hand + MAP.hands[i][1]) % LOOP + LOOP) % LOOP, handOn = i => options.adv.swing === "on" && handAt(i) < DIAL.arc[1] - 4;
function runHands(dt) {
    clocks.hand += dt * HAND * pace(); MAP.hands.forEach(([kind], i) => {
        const on = handOn(i), name = "hand_" + i; if (sent[name] !== on) { sent[name] = on; show(name, on); if (on) sound("tick", [DIAL.x, DIAL.y, DIAL.z]); } if (!on) return; const a = DIAL.arc[0] + DIAL.arc[1] - 2 - handAt(i); glide(name, [0, 0, DIAL.z], { yaw: a % 360 });
        for (const p of players) {
            if (!p.alive || p.lift || Math.abs(p.at[2] - DIAL.z) > 90) continue; const d = Math.hypot(p.at[0], p.at[1]); if (d < 290 || d > 512) continue; const side = Math.abs(turnTo(Math.atan2(p.at[1], p.at[0]) * 180 / Math.PI, a)) * Math.PI / 180 * d, low = p.at[2] - DIAL.z; if (side > 20 || (kind === "low" ? low > 24 : low > 73 || low + height(p) < 60)) continue;
            thrown(p, [p.at[0] / d * 340, p.at[1] / d * 340, 210]);
        }
    });
}
function runDoors(dt) { for (const r of [0]) { const want = open(r) ? 0 : -140, k = "door" + r, z = sent[k] = clamp(want, (sent[k] ?? want) - 90 * dt, (sent[k] ?? want) + 90 * dt); if (sent[k + 0] !== z) { sent[k + 0] = z; for (const s of MAP.routes[r].parts[0].steps) if (s.e && !s.pad) glide(s.e, [s.x, s.y, z]); } } for (const r of [0, 1]) { const t = open(r) ? "" : "CLOSED", k = "sign" + r; if (sent[k] !== t) { sent[k] = t; tell("door_" + r, "SetMessage", t); } } }        // the first two columns of a closed way are in the floor

// ---------------------------------------------------------------- only to look at: gears, clocks, the rings of the globe, the sun and its planets, falling stars
const COGSET = new Map(MAP.only);
const comets = [0, 1, 2, 3].map(i => ({ at: 2 + 3 * i, t: undefined }));
function runSky(dt) {
    clocks.spin += dt * pace(); const t = clocks.spin; for (const [name, x, y, z, v] of MAP.cogs) if (COGSET.get(name).includes(level())) glide(name, [x, y, z], { yaw: t * v % 360 }); MAP.wheels.forEach(([x, y, z, a, v], i) => glide("wheel_" + i, [x, y, z], { pitch: 90, yaw: a, roll: t * v % 360 }));
    const show_ = game.on ? now - game.began : now % 3600, k = Math.floor(now * 4); if (sent.hands !== k) { sent.hands = k; MAP.clocks.forEach(([name, x, y, z, a], i) => glide(`${name}_${Math.floor(i / 2)}`, [x, y, z], { yaw: a, roll: -(name === "hour" ? show_ / 10 : show_ * 6) % 360 })); }
    const [, C] = MAP.ball; [[7, 3], [-5, 8], [4, -9]].forEach(([a, b], i) => glide("ring_" + i, [0, 0, C], { yaw: now * a % 360, pitch: now * b % 360 })); glide("sun", MAP.sun, { yaw: now * 9 % 360 }); glide("corona", MAP.sun, { yaw: now * 21 % 360, pitch: now * 13 % 360 });
    MAP.orbits.forEach(([r, , v, , tilt], i) => { const a = rad(now * v + 80 * i), c = [r * Math.cos(a), r * Math.sin(a) * Math.cos(rad(tilt)), r * Math.sin(a) * Math.sin(rad(tilt))]; glide("orb_" + i, add(MAP.sun, c), { yaw: now * 40 % 360 }); if (!sent["path" + i]) { sent["path" + i] = true; glide("path_" + i, MAP.sun, { roll: tilt }, true); } });
    glide("halo", [0, 0, MAP.top + 330 + 14 * Math.sin(now * .8)], { yaw: now * 10 % 360, pitch: 5 * Math.sin(now * .6), roll: 5 * Math.cos(now * .6) });
    comets.forEach((c, i) => { const name = "comet_" + i; if (c.t === undefined) { if (now < c.at) return; const a = 360 * Math.random(); c.t = 0; c.a = a; c.z = C + 100 + 260 * Math.random(); c.d = 560; show(name); } const first = !c.t; c.t += dt; const s = c.t * 620 - 420, x = c.d * Math.cos(rad(c.a)) * .72 - s * Math.sin(rad(c.a)), y = c.d * Math.sin(rad(c.a)) * .72 + s * Math.cos(rad(c.a)); if (c.t > 1.35) { c.t = undefined; c.at = now + 1.5 + 4 * Math.random(); return show(name, false); } glide(name, [x, y, c.z - 130 * c.t], { yaw: c.a + 90, pitch: 12 }, first); });
}
function runStorm(dt) {
    const on = game.on && game.mode === STORM, v = { slow: 8, normal: 11, fast: 15 }[options.adv.storm]; if (on) sea += v * dt * (now - game.began < 8 ? .3 : 1);  else sea = Math.max(-200, sea - 1400 * dt); const seen = on || sea > -190; if (sent.storm !== seen) { sent.storm = seen; for (const k of ["a", "b"]) show("storm_" + k, seen); }
    if (!seen) return; glide("storm_a", [0, 0, sea], { yaw: now * 6 % 360 }); glide("storm_b", [0, 0, sea], { yaw: -now * 9 % 360 }); if (!on) return; if (now > (sent.boltAt ?? 0)) { sent.boltAt = now + random(6, 13); const a = rad(random(0, 359)); sound("thunder", [500 * Math.cos(a), 500 * Math.sin(a), sea]); lights([190, 200, 255], 3); later(.12, () => lights([255, 244, 220], 1), "effect"); }
    for (const p of [...game.list]) if (playing(p) && !p.lift && p.at[2] < sea - 12) { p.lost = true; game.out.push(p); result(p, false, "THE STORM GOT YOU", `you were ${place(game.list.length - game.out.length + 1)}`, 3); if (d_()) hurt(p, 10); home(p); css(p, "run", "Off"); css(p, "tall", "Off"); }
}
const d_ = () => DAMAGES[options.play.damage];
function runMods(dt) {
    const m = options.mods, up = players.filter(p => p.alive && p.route !== undefined && !p.lift && !p.push); if (m.has("moon")) for (const p of up) moon(p, dt); if (!m.has("wind")) return;
    if (now > gust.at) { const a = rad(random(0, 359)); gust = { at: now + random(7, 11), from: now + 1, until: now + 2.6, d: [Math.cos(a), Math.sin(a)] }; for (const p of up) { sound("drop", p.at); hint(p, "Wind!", 1.4); } } if (now > gust.from && now < gust.until) for (const p of up) if (!grounded(p)) { const v = p.pawn.GetAbsVelocity(); p.pawn.Teleport({ velocity: V(v.x + gust.d[0] * 330 * dt, v.y + gust.d[1] * 330 * dt, v.z) }); }
}
// The song is a soundscape: CS2 decides for every player alone what he hears. Every place on the server (slot) has its own trigger, only the player with its name (ear0, ear1 ...) counts in it. There are two: hear_0 = the song, hush_0 = a sound without volume. Only leaving the song does not stop it, another sound must begin (measured, 2026-12-27). Hold Walk + E for 2 seconds: off, again: on (it starts anew). The song is an mp3 (3 instead of 23 MB) and can not loop by itself: at its end comes a moment of silence, then it starts again
function music() {
    if (!MAP.music) return;
    for (const p of players) {
        if (p.bot || p.slot >= MAP.ears) continue; const f = p.pawn.IsInputPressed(CSInputs.WALK) && p.pawn.IsInputPressed(CSInputs.USE); if (!f) p.keyAt = undefined; else if (p.keyAt === undefined) p.keyAt = now; else if (p.keyAt && now - p.keyAt >= 2) { p.keyAt = 0; p.quiet = !p.quiet; card(p, false); hint(p, p.quiet ? "Music off. Hold Walk + E again to turn it on" : "Music on", 3); }
        if (p.earOf !== p.pawn) { p.earOf = p.pawn; p.ear = undefined; p.earAt = now + .2; p.pawn.SetEntityName("ear" + p.slot); } const over = p.ear && now >= p.songEnd, on = !p.quiet && options.adv.music === "on" && !over; if (p.ear === on || now < p.earAt) continue; p.ear = on; if (on) p.songEnd = now + MAP.music + .2; else if (over) p.earAt = now + .4; const [a, b] = on ? ["hear_", "hush_"] : ["hush_", "hear_"]; show(a + p.slot); later(.15, () => show(b + p.slot, false), "refresh");        // first the name, then the trigger: it asks for the name only when somebody enters
    }
}

// ---------------------------------------------------------------- the race and the storm
const far = p => p.place ? 1e5 - p.place : p.route === undefined ? 0 : p.route * 1e4 + (p.cp ?? 0) * 1000 + clamp(p.at[2] - MAP.routes[p.route].rests[p.cp ?? 0].z, 0, 900), order = () => [...game.done, ...game.list.filter(p => !p.place && !p.lost).sort((a, b) => far(b) - far(a)), ...[...game.out].reverse()];
const safeCount = n => n < 2 ? 1 : clamp({ "first half": Math.ceil(n / 2), "all but one": n - 1, "first 5": 5, "first 3": 3, "only the winner": 1 }[options.play.safe], 1, n - 1);
const candidates = () => { const list = players.filter(p => p.alive && near(p)), t = list.filter(p => p.team === 2); return t.length ? t : DEBUG ? list : []; };       // guards do not play. Only when João tests alone
const view = p => { if (!p.bot && (p.camera ?? 0) < 2) camera(p, options.adv.view === "from behind" ? 1 : 0); };
function start(by) {
    if (running()) return; if (options.play.mode === FREE) { refreshMenus(); return by && hint(by, "Free climb: just go. For a start choose race or storm", 4); } if (options.play.way === "none") return by && hint(by, "Open a way first"); const list = candidates(); if (!list.length) return by && hint(by, "Nobody is here"); if (game.party) endParty();
    Object.assign(game, { phase: "count", mode: options.play.mode, list: mixed(list), done: [], out: [], need: safeCount(list.length), spots: new Map() }); sea = first() ? MAP.top - 260 : -200; const seats = mixed(first() ? MAP.seats2 : MAP.seats); sound("horn");
    game.list.forEach((p, i) => { p.route = first() || undefined; p.cp = 0; p.place = 0; p.lost = false; p.falls = 0; p.lift = undefined; free(p); const s = seats[i % seats.length]; game.spots.set(p.slot, s); move(p, s.slice(0, 3), s[3]); hint(p, game.mode === RACE ? `${game.need} of ${list.length} will be safe` : "Climb! The storm comes after you", 3); });
    for (const [i, n] of [3, 2, 1].entries()) later(1 + i, () => { big(game.list, String(n), "", .8); sound("beep"); }); later(4, () => { Object.assign(game, { phase: "play", on: true, began: now, end: now + parseInt(options.play.limit) * 60 }); sound("go"); big(game.list, "GO!", "", .9); for (const p of game.list) css(p, "top", "Off", false); }); refreshMenus();
}
function runGame() {
    if (!game.on) return; for (const p of [...game.list]) if (!alive(p)) drops(p); if (!game.on) return; const inGame = game.list.filter(playing).length, done = game.done.length;
    if (game.mode === RACE ? now > game.end || done >= game.need || !inGame : now > game.end || !inGame || game.list.length > 1 && done >= game.need) finish();
}
function arrive(p) { game.done.push(p); p.place = game.done.length; p.time = now - game.began; record(p, p.route, p.time); sound("win", p.at); const n = p.place; later(1.6, () => { if (alive(p)) { result(p, true, place(n), n <= game.need ? "you are safe" : "", 3); effect("confetti", 6, add(p.at, [0, 0, 90]), 4); } }, "effect"); big(game.list.filter(q => q !== p), `${p.name} IS ${place(n)}`, left(n), 1.2); }
function drops(p) { game.list = game.list.filter(q => q !== p); game.done = game.done.filter(q => q !== p); game.out = game.out.filter(q => q !== p); camera(p, 0); for (const k of ["run", "top", "tall"]) css(p, k, "Off"); if (running() && !game.list.length) close(); }
function close() { forget("game"); for (const p of people.values()) { css(p, "run", "Off"); css(p, "top", "Off"); css(p, "danger", "H0"); p.place = 0; p.lost = false; } Object.assign(game, { phase: "off", on: false, list: [], done: [], out: [] }); lights([255, 244, 220], 1); refreshMenus(); }
function finish() {
    const list = order().filter(alive), n = game.done.length, mode = game.mode, d = d_(), some = n > 0 || mode === STORM && list.length > 1, safe = mode === RACE ? Math.min(game.need, n) : some ? Math.max(n, 1) : 0, winner = list[0], lost = list.filter((p, i) => i >= safe), race = [...game.done]; close(); game.last = list.map(p => p.name); if (!list.length) return; game.party = true;
    later(n ? 3 : .1, () => { if (some && alive(winner)) { list.slice(0, 3).forEach((p, i) => { if (alive(p) && i < safe) { p.lift = undefined; p.route = undefined; p.cp = 0; move(p, MAP.podium[i], 270); } }); celebrate(winner, n ? `wins in ${clockText(winner.time)}` : "climbed highest"); } else { big(undefined, "NOBODY MADE IT", "", 3); sound("horn"); } lost.forEach(p => result(p, false, place(list.indexOf(p) + 1), d ? "not safe" : "", 4)); if (d) later(4.5, () => { for (const p of lost) if (alive(p)) hurt(p, d); }, "party"); }, "party"); later(9, endParty, "party");
}
function endParty() { forget("party"); game.party = false; for (const p of people.values()) if (p.camera === 2) camera(p, 0); lights([255, 244, 220], 1); }
function stop() { if (running()) { close(); big(undefined, "STOPPED", "", 1.2); } }

function runScreens() {
    if (now < (sent.screenAt ?? 0)) return; sent.screenAt = now + .2; const o = order(), level_ = (z, r = 0) => clamp(Math.round(r ? (z - MAP.top) / (topOf(1)[0] - MAP.top) * 39 : z / 47), 0, 39);
    for (const p of players) {
        if (p.bot || !p.alive) continue; view(p); const mine = p.route !== undefined, race = game.on && game.list.includes(p) && !p.lost, on = mine || race; css(p, "run", "Off", !on); css(p, "tall", "Off", !on); if (!on) continue; const h = p.lift ? 39 : level_(p.at[2], p.route); if (p.tall !== h) { css(p, "me", "H" + (p.tall ?? 0), false); css(p, "me", "H" + h); p.tall = h; } const s = game.on && game.mode === STORM ? clamp(level_(sea, p.route), 1, 39) : 0; if (p.stormAt !== s) { css(p, "danger", "H" + (p.stormAt ?? 0), false); css(p, "danger", "H" + s); p.stormAt = s; }
        const cp = p.cp ?? 0; say(p, "part", p.place ? "FINISHED" : cp > 5 ? "THE LIGHT" : partOf(p.route, cp)); for (let i = 0; i < 6; i++) { css(p, "dot" + i, "On", cp > i || !!p.place); css(p, "dot" + i, "Now", cp === i && mine && !p.place); }
        if (race) { say(p, "place", place(o.indexOf(p) + 1)); say(p, "of", `of ${game.list.length}`); say(p, "clock", clockText(game.end - now)); say(p, "clocksmall", left(game.done.length)); for (let i = 0; i < 5; i++) { const q = o[i]; say(p, "top" + i, q ? `${i + 1}  ${q.name.slice(0, 14)}` : ""); } }
        else { say(p, "place", `${Math.round(p.at[2] / 40)} m`); say(p, "of", "height"); say(p, "clock", clockText(now - (p.began ?? now))); const b = bestOf(p.route)?.[0]; say(p, "clocksmall", b ? `best ${clockText(b.time)}` : "your time"); }
    }
    const best = r => (bestOf(r) ?? []).slice(0, 3).map((b, i) => `${i + 1}  ${b.name.slice(0, 14)}  ${clockText(b.time)}`), l = game.on ? [`${game.mode.toUpperCase()}  ${clockText(game.end - now)}`, ...o.slice(0, MAP.lines - 1).map((p, i) => `${i + 1}  ${p.name.slice(0, 14)}  ${p.place ? clockText(p.time) : p.lost ? "OUT" : (p.lift || p.cp > 5 ? "THE LIGHT" : partOf(p.route, p.cp ?? 0))}`)] : [`SKY CLIMB  ${options.play.level.toUpperCase()}`, "THE TOWER", ...[0, 1, 2].map(i => best(0)[i] ?? "-"), "THE MOON", ...[0, 1, 2].map(i => best(1)[i] ?? "-")];
    for (let i = 0; i < MAP.lines; i++) { const t = l[i] ?? "", k = "line" + i; if (sent[k] !== t) { sent[k] = t; tell("board_" + i, "SetMessage", t); } }
}
const game_ = {
    follow: [-150, 40], near: p => Math.hypot(p.at[0], p.at[1]) < MAP.out + 900 && p.at[2] > -400 && p.at[2] < 5200,
    help: ["Climb around the tower into the night, up to the light. On top of the globe the second climb starts: harder, up to the moon.", "A terrace saves your way. Who falls comes back to it. Shortcuts are allowed: golden springs outside are the fast lane.", "Clouds throw you to the next one, S = straight up. Feathers fall when you stand on them too long.", "Clock hands: jump over gold, duck under silver. In the wind you fly where you steer. Insane and impossible: clouds only throw you up, steer yourself.", "At the top: step into the beam of light. Then jump down if you like.", "Hold Walk + E for 2 seconds: music off or on. Guards: E at the golden desk."],
    about: () => ({ [FREE]: "Everybody climbs when he likes. Best times are on the board.", [RACE]: "Everybody starts together. The first ones at the top are safe.", [STORM]: "A dark cloud climbs behind you. Who is caught is out." })[options.play.mode], locked: key => running() && ["mode", "safe", "way", "limit", "level"].includes(key), changed: () => {}, start, stop,
    abort: () => { for (const p of people.values()) { free(p); p.lift = undefined; p.route = undefined; p.cp = 0; } game.party = false; close(); for (const s of trains) { s.wait = now + 1; s.still = 0; } },
    tick: { levels: runLevels, push: runPush, climb: runClimb, pends: runPends, feathers: runFeathers, clouds: runClouds, stars: runStars, trains: runTrains, doors: runDoors, wind: runWind, hands: runLadders, runHands, sky: runSky, storm: runStorm, mods: runMods, game: runGame, music, screens: runScreens },
    reset: () => { for (const k of Object.keys(sent)) delete sent[k]; for (const p of people.values()) p.ear = undefined; for (const f of FEAS) if (f.t === undefined) { show(f.e); show("solid_" + f.e); glide(f.e, [f.x, f.y, f.z], {}, true); } for (let i = 0; i < 4; i++) if (comets[i].t === undefined) show("comet_" + i, false); }, spawned: p => { free(p); p.lift = undefined; p.route = undefined; p.cp = 0; if (running() && game.list.includes(p)) drops(p); }, left: p => { p.gone = true; p.quiet = false; p.earOf = undefined; if (MAP.music && p.slot >= 0 && p.slot < MAP.ears) for (const k of ["hear_", "hush_"]) show(k + p.slot, false); if (game.list.includes(p)) drops(p); },
    tests: { next: p => { if (p.route === undefined && p.at[2] > MAP.top - 50) p.route = 1; p.route ??= first(); p.began ??= now; p.cp = Math.min(6, (p.cp ?? 0) + 1); back(p); }, win: p => { p.route ??= p.at[2] > MAP.top - 50 ? 1 : 0; p.began ??= now; p.cp = 6; back(p); }, feather: () => { for (const f of FEAS) f.t ??= 0; }, storm: () => { sea += 250; } },
};
run();
