// Wipeout. RACE: six parts around the pool, who falls goes back to the start of the part. LAST ONE STANDING: the round floor in the middle. Places come from build_wipeout.py.
// The machines are pictures that the script moves, who touches one is thrown. Player models are never changed (servers have their own skins), only the camera goes behind the player.
import { Instance, Console, Entities, CSInputs, CSDamageTypes, CSDamageFlags, CSHitGroup, CSMoveType, CustomCameraMode } from "cs_script/point_script";

const GAME = "wipeout", MAP = /*MAPDATA*/{};
const DEBUG = true;             // tab TEST, bots, dead players come back
const O = [0, 0, 0];            // middle of the pool. The final map moves it
const LEVELS = ["easy", "normal", "hard", "extreme"], RACE = "race", LAST = "last one standing";
const PLAY = [["mode", "Mode", [RACE, LAST]], ["level", "Level", LEVELS, "normal"], ["limit", "Time for the race", ["2 min", "3 min", "4 min", "6 min"], "4 min"], ["safe", "Who is safe", ["first half", "all but one", "first 5", "first 3", "only the winner"]], ["damage", "Damage for the others", ["none", "25", "50", "deadly"]], ["cannon", "Cannons of the guards", ["on", "off"]]];
const ADV = [["view", "View", ["own eyes", "from behind"]], ["pace", "Machines", ["auto", "slow", "fast"]], ["force", "Throws", ["normal", "soft", "wild"]], ["river", "River", ["auto", "slow", "fast"]], ["waves", "Balls on the hill", ["auto", "one", "two"]], ["arms", "Arms (last one standing)", ["auto", "one", "two", "three"]], ["flood", "The water rises", ["on", "off"]], ["film", "Flight at the start", ["on", "off"]]];
const MODS = [["moon", "MOON", "Everybody jumps high and lands late."], ["ice", "SOAP", "The floors are wet and slippery."], ["bump", "BUMPER PEOPLE", "Who runs into somebody bounces off him."], ["rain", "WILD CANNONS", "The cannons shoot by themselves."], ["crazy", "CRAZY MACHINES", "Arms and mills change direction."], ["one", "ONE CHANCE", "Who falls starts again at part 1."]];
// one number per level. Degrees or units per second, seconds
const SWEEP = [48, 70, 95, 120], MILL = [29, 44, 56, 70], FIST = [2.6, 2, 1.8, 1.6], RIVER = [70, 95, 120, 150], DIVE = [8, 6.5, 5.5, 4.5], WAVE = [3.4, 2.9, 2.5, 2.1], ROLL = [200, 240, 285, 330], GOOD = [3, 2, 1, 1], SWING = [0, 0, 22, 36], ARM = [42, 52, 62, 72], DROP = [7, 5.6, 4.6, 3.8];
const COLOR = [[232, 226, 214], [214, 168, 84], [206, 214, 230], [232, 226, 214], [132, 152, 200], [214, 168, 84]], RED = [255, 40, 40], WHITE = [250, 250, 255];
/*INCLUDE ../core.js*/

const game = { on: false, phase: "off", mode: RACE, list: [], done: [], out: [], began: 0, end: 0, need: 1, best: {}, last: [] }, sent = {}, clocks = { sweep: 0, mill: 0, fist: 0, dive: 0, arm: 0, high: 0 }; let sea = MAP.water, seaTo = MAP.water, way = 1, wayAt = 0;
const level = () => LEVELS.indexOf(options.play.level), pace = () => ({ auto: 1, slow: .7, fast: 1.35 })[options.adv.pace], force = () => ({ normal: 1, soft: .75, wild: 1.35 })[options.adv.force], running = () => game.phase !== "off", racing = p => game.on && game.mode === RACE && game.list.includes(p) && !p.place && !p.lost, fighting = p => game.on && game.mode === LAST && game.list.includes(p) && !p.lost, playing = p => racing(p) || fighting(p);
const rad = a => a * Math.PI / 180, wrap = (a, n) => ((a % n) + n) % n, real = f => f - Math.floor(f);
const glide = (name, at, angles, jump) => { const o = { position: V(...add(O, at)), angles: { pitch: 0, yaw: 0, roll: 0, ...angles } }; for (const e of named(name)) jump ? e.Teleport(o) : e.Move(o); };
const left = n => { const k = Math.max(0, game.need - n); return `${k} ${k === 1 ? "place" : "places"} left`; };
const height = p => p.pawn.GetEyePosition().z - O[2] - p.at[2] + 8;         // 72 standing, about 54 ducked
const place = n => n + (n % 10 === 1 && n % 100 !== 11 ? "ST" : n % 10 === 2 && n % 100 !== 12 ? "ND" : n % 10 === 3 && n % 100 !== 13 ? "RD" : "TH"), clockText = t => `${Math.floor(Math.max(0, t) / 60)}:${String(Math.floor(Math.max(0, t) % 60)).padStart(2, "0")}`;
const inside = (p, [x0, y0, x1, y1], m = 0) => p.at[0] > x0 - m && p.at[0] < x1 + m && p.at[1] > y0 - m && p.at[1] < y1 + m, round = p => Math.hypot(p.at[0], p.at[1]);
// how far from a ball (or any point) to the body of the player: feet + 16 up to the head - 16
function reach(p, c) { const z = clamp(c[2], p.at[2] + 16, p.at[2] + Math.max(20, height(p) - 16)); return Math.hypot(p.at[0] - c[0], p.at[1] - c[1], z - c[2]); }
// a hit counts: until he lands (1.2 s at most) S and strafing do not change where he flies (Joao, 2026-12-27: one could just cancel it). Only the top of a big ball lets him steer
// Measured in CS2 (2026-12-27): normal movement with S loses a push of 400 in ONE tick. With FLYGRAVITY it loses about 20 per tick, and the script gives that back. The engine does not always see the landing in that mode, so we look at the height too
function free(p) { p.push = undefined; if (p.pawn?.IsValid() && p.pawn.GetMoveType() === CSMoveType.FLYGRAVITY) p.pawn.SetMoveType(CSMoveType.WALK); }
function runPush() {
    for (const p of players) {
        const q = p.push; if (!q) continue; const v = p.pawn.GetAbsVelocity(), age = now - q.at, l = Math.hypot(q.x, q.y) || 1, along = (v.x * q.x + v.y * q.y) / l, z = p.at[2], lies = v.z < -40 && Math.abs(z - q.z) < .3; q.z = z;
        if (!p.alive || p.pawn.GetMoveType() !== CSMoveType.FLYGRAVITY || age > 1.2 || age > .1 && (grounded(p) || lies || along < l - 90)) free(p); else if (age > 0) p.pawn.Move({ velocity: V(q.x, q.y, v.z) });        // much slower at once = he flew against a wall
    }
}
function thrown(p, v, name = "punch", wait = .6, steer = false) { if (now < (p.thrownAt ?? 0)) return false; p.thrownAt = now + wait; p.fly = p.old = undefined; const k = force(); if (steer) free(p); else { p.push = { x: v[0] * k, y: v[1] * k, at: now }; p.pawn.SetMoveType(CSMoveType.FLYGRAVITY); } p.pawn.Teleport({ velocity: V(v[0] * k, v[1] * k, v[2] * Math.sqrt(k)) }); sound(name, p.at); effect("spark", 8, add(p.at, [0, 0, 40]), .6); return true; }

// where he steers: the keys, turned with his view. Nothing pressed = where he flies to. Back = straight up, so nobody is thrown back when he brakes
function wish(p) { const k = n => p.pawn.IsInputPressed(CSInputs[n]) ? 1 : 0; if (k("BACK") && !k("FORWARD")) return [0, 0]; const f = k("FORWARD"), s = k("LEFT") - k("RIGHT"), v = p.pawn.GetAbsVelocity(), l = Math.hypot(f, s); if (!l) { const q = Math.hypot(v.x, v.y); return q > 60 ? [v.x / q, v.y / q] : [0, 0]; } const a = rad(p.pawn.GetEyeAngles().yaw); return [(f * Math.cos(a) - s * Math.sin(a)) / l, (f * Math.sin(a) + s * Math.cos(a)) / l]; }

// ---------------------------------------------------------------- part 1: big balls. Always the same throw: up, and to where you steer. On hard and extreme the balls swing from side to side
const balls = MAP.balls.map(() => ({ dip: 0, turn: 0 }));
function runBalls(dt) {
    MAP.balls.forEach(([x, y, z, r], i) => {
        const b = balls[i]; b.dip = Math.max(0, b.dip - dt * 2.4); b.turn += dt * (14 + 90 * b.dip) * (i % 2 ? 1 : -1); const sy = y + SWING[level()] * Math.sin(now * 1.25 + i * 1.6), c = [x, sy, z - 26 * Math.sin(b.dip * Math.PI) + 4 * Math.sin(now * 1.6 + i * 2)]; glide(`ball_${i}`, c, { yaw: b.turn, roll: 8 * Math.sin(now + i) });
        for (const p of players) if (p.alive && reach(p, c) < r + 13) {
            const d = wish(p), dx = p.at[0] - x, dy = p.at[1] - sy, l = Math.hypot(dx, dy) || 1, top = p.at[2] > z + r * .55, go = top ? 235 : 0, side = top ? 0 : 260;
            if (thrown(p, [d[0] * go + dx / l * side, d[1] * go + dy / l * side, top ? 420 : 220], "boing", .3, top)) b.dip = 1;
        }
    });
}
// ---------------------------------------------------------------- part 2: fists. A fixed beat: red (1, 3), blue (2, 4), red ... First they shake, then they come. You wait between two of them
const OUT = 146; function fistAt(i) { const T = FIST[level()], s = real(clocks.fist + i % 2 * .5) * T; if (s < .4) return [4 * Math.sin(s * 60), 0]; if (s < .52) return [OUT * (s - .4) / .12, 1]; if (s < .72) return [OUT, 1]; return [Math.max(0, OUT * (1 - (s - .72) / .4)), 0]; }
function runFists(dt) {
    clocks.fist += dt * pace() / FIST[level()]; MAP.fists.forEach(([y, z], i) => { const [d, hits] = fistAt(i), f = MAP.fists[i]; glide(`fist_${i}`, [800 - d, y, z]); if (hits && !f.was) sound("whoosh", [760, y, z]); f.was = hits; if (!hits) return; for (const p of players) if (p.alive && Math.abs(p.at[1] - y) < 38 && p.at[0] + 16 > 800 - d && p.at[0] < 800 && p.at[2] < z + 28 && p.at[2] + height(p) > z - 28) thrown(p, [-430, (p.at[1] - y) * 3, 270]); });
}
// ---------------------------------------------------------------- part 3: doors. Some open, the others hit back
let doors = [];
function mixDoors() { doors = MAP.rows.map((_, r) => { const good = new Set(mixed(MAP.doorx.map((_, k) => k)).slice(0, r === 0 ? Math.min(3, GOOD[level()] + 1) : GOOD[level()])); return MAP.doorx.map((_, k) => ({ good: good.has(k), open: 0, want: 0, until: 0, z: undefined })); }); }
function runDoors(dt) {
    doors.forEach((row, r) => row.forEach((d, k) => {
        const x = MAP.doorx[k], y = MAP.rows[r]; for (const p of players) if (p.alive && !d.want && p.at[1] < y && y - p.at[1] < 30 && Math.abs(p.at[0] - x) < 30 && p.at[2] < 90 && p.at[2] > -20) { if (d.good) { d.want = 1; d.until = now + (level() > 2 ? 4 : 1e9); sound("pop", [x, y, 60]); } else if (thrown(p, [0, -250, 210])) d.shake = now; }
        if (d.want && now > d.until && !players.some(p => p.alive && Math.abs(p.at[1] - y) < 34 && Math.abs(p.at[0] - x) < 44)) d.want = 0; d.open = clamp(d.open + (d.want ? dt / .16 : -dt / .4), 0, 1); const z = 1 - 124 * d.open, s = now - (d.shake ?? -9) < .4 ? 5 * Math.sin(now * 50) : 0; if (d.z !== z || d.s !== s) { d.z = z; d.s = s; glide(`door_${r}_${k}`, [x + s, y, z]); }
    }));
}
// ---------------------------------------------------------------- part 4: the river. The engine moves crocodiles and rafts and carries people, the script turns them around. Turtles dive
const logs = MAP.trains.map(([x, k], i) => ({ x, name: "log_" + i, to: 1 - k, wait: 1, still: 0, y: MAP.ends[k] }));
function runRiver(dt) {
    const speed = RIVER[level()] * ({ auto: 1, slow: .7, fast: 1.35 })[options.adv.river]; clocks.dive += dt * pace() / DIVE[level()];
    for (const s of logs) { const e = named(s.name)[0]; if (!e) continue; const y = e.GetAbsOrigin().y - O[1]; s.still = Math.abs(y - s.y) < .01 ? s.still + dt : 0; s.y = y; if (s.wait) { if (now < s.wait) continue; s.wait = 0; s.still = 0; tell(s.name, s.to ? "StartForward" : "StartBackward"); tell(s.name, "SetSpeedReal", speed); continue; } if (Math.abs(y - MAP.ends[s.to]) < 3 || s.still > .5) { tell(s.name, "Stop"); s.wait = now + .5; s.to = Math.abs(y - MAP.ends[0]) < Math.abs(y - MAP.ends[1]) ? 1 : 0; } }
    MAP.turtles.forEach(([x, y, lane, k], i) => { const z = turtleAt(lane, k), t = MAP.turtles[i]; if (z < -30 && !(t.z < -30)) effect("splash", 8, [x, y, sea], 1.5); t.z = z; glide(`turtle_${i}`, [x, y, z + (sea - MAP.water) * .1], { yaw: 4 * Math.sin(now * 1.3 + i), roll: z < 0 && z > -8 ? 5 * Math.sin(now * 22) : 0 }); });
}
function turtleAt(lane, k) { const T = DIVE[level()], s = real(clocks.dive + k / 3 + lane * .5) * T; if (s < 1) return -3 - 3 * Math.sin(s * 3); if (s < 1.35) return -6 - 74 * (s - 1) / .35; if (s < 2.3) return -80; if (s < 2.8) return -80 * (1 - (s - 2.3) / .5); return 0; }       // it shakes for one second before it dives
// ---------------------------------------------------------------- part 5: windmills
function runMills(dt) {
    if (options.mods.has("crazy")) { if (now > wayAt) { way = -way; wayAt = now + 3 + 5 * Math.random(); } } else way = 1; clocks.sweep += dt * SWEEP[level()] * pace() * way; clocks.mill += dt * MILL[level()] * pace() * way;
    MAP.discs.forEach(([x, y, r], i) => { const s = i ? -1 : 1, a = s * clocks.sweep + 70 * i; glide(`sweep_${i}`, [x, y, 0], { yaw: a % 360 }); for (const p of players) if (p.alive) { const h = barHit(p, x, y, a, r - 4, 24, 10); if (h) thrown(p, spin(p, x, y, s * way, 330, 120, 270)); } });
    const [x, y, z, r] = MAP.mill, a = clocks.mill; glide("mill", [x, y, z], { pitch: a % 360 }); for (const p of players) if (p.alive && Math.abs(p.at[1] - y) < 20 && millHit(p, a)) thrown(p, [(p.at[0] < x ? -1 : 1) * 300, (p.at[1] > y ? 1 : -1) * 230, 230]);
}
// does a turning bar touch the player: around (x, y), angle a, long r, middle at height z, half as thick as t
function barHit(p, x, y, a, r, z, t) { const dx = p.at[0] - x, dy = p.at[1] - y, c = Math.cos(rad(a)), s = Math.sin(rad(a)); return Math.abs(dx * c + dy * s) < r + 12 && Math.abs(-dx * s + dy * c) < t + 15 && p.at[2] < z + t - 2 && p.at[2] + height(p) > z - t + 2; }
function spin(p, x, y, s, along, out, up) { const dx = p.at[0] - x, dy = p.at[1] - y, l = Math.hypot(dx, dy) || 1; return [-dy / l * s * along + dx / l * out, dx / l * s * along + dy / l * out, up]; }
// a bit smaller than the picture: who is only brushed at the edge gets through (Joao: it was hard to pass)
function millHit(p, a) { const [x, , z] = MAP.mill, h = height(p); for (let k = 0; k < 3; k++) { const b = rad(90 + 120 * k - a); for (let q = 20; q <= 90; q += 7) { const px = x + q * Math.cos(b), pz = z + q * Math.sin(b), dx = Math.max(0, Math.abs(px - p.at[0]) - 9), dz = Math.max(0, p.at[2] + 4 - pz, pz - p.at[2] - h + 6); if (Math.hypot(dx, dz) < 8) return true; } } return false; }
// ---------------------------------------------------------------- part 6: balls fall out of the halo, roll down the hill and jump into the pool
const [HX, HY0, , HY1] = MAP.hill, hillAt = y => 256 * (HY1 - y) / (HY1 - HY0), rolls = Array.from({ length: 6 }, () => ({ on: false })); let waveAt = 0;
function runHill(dt) {
    if (now > waveAt) { waveAt = now + WAVE[level()] / pace(); const n = { auto: level() > 1 ? 2 : 1, one: 1, two: 2 }[options.adv.waves], free = rolls.filter(b => !b.on); mixed(MAP.roll).slice(0, n).forEach((x, i) => { if (free[i]) Object.assign(free[i], { on: true, x, t: 0, turn: 0, side: Math.sign(x + MAP.c) || pick([-1, 1]) }); }); }
    rolls.forEach((b, i) => {
        if (!b.on) return; const first = !b.t, FALL = .8, v = ROLL[level()] * pace(), y0 = HY0 + 24, T = (HY1 - y0) / v; b.t += dt; const t = b.t; let c, hits = false; if (first) show("roll_" + i);
        if (t < FALL) { const k = t / FALL; c = [-MAP.c + (b.x + MAP.c) * k, -MAP.c + (y0 + MAP.c) * k, 520 + (hillAt(y0) + 50 - 520) * k * k]; }
        else if (t < FALL + T) { const y = y0 + v * (t - FALL); c = [b.x, y, hillAt(y) + 50]; b.turn -= v * dt / MAP.br * 57.3; hits = true; }
        else { const s = t - FALL - T; c = [b.x + b.side * 330 * s, HY1 + 40 * s, 50 + 330 * s - 400 * s * s]; b.turn -= 200 * dt; if (c[2] < sea - 20) { b.on = false; show("roll_" + i, false); effect("splash", 8, [c[0], c[1], sea], 1.5); sound("splash", c); return; } }
        glide("roll_" + i, c, { roll: b.turn % 360 }, first); if (hits) for (const p of players) if (p.alive && reach(p, c) < MAP.br + 12) thrown(p, [(Math.sign(p.at[0] - c[0]) || b.side) * 270, 340, 250]);
    });
}
// ---------------------------------------------------------------- the cannons: a guard stands at one, looks and holds E
const shots = Array.from({ length: MAP.shots }, () => ({ on: false })), loaded = MAP.cannons.map(() => 0), G = 600;
function shoot(k, v) { const i = shots.findIndex(s => !s.on), [x, y, z] = MAP.cannons[k]; if (i < 0 || now < loaded[k]) return false; loaded[k] = now + .9; const l = Math.hypot(...v), at = [x + v[0] / l * 60, y + 84, z + 78]; Object.assign(shots[i], { on: true, at, v: [...v], t: 0, turn: 0 }); glide("shot_" + i, at, {}, true); show("shot_" + i); sound("shoot", at); return true; }
function runCannons(dt) {
    if (options.play.cannon === "on") for (const p of players) if (p.alive && p.team === 3 && !p.menu && holdKey(p)) { const k = MAP.cannons.findIndex(c => Math.hypot(p.at[0] - c[0], p.at[1] - c[1]) < 95 && Math.abs(p.at[2] - c[2]) < 60); if (k >= 0) { const a = p.pawn.GetEyeAngles(), c = Math.cos(rad(a.pitch)); if (Math.sin(rad(a.yaw)) > .1) shoot(k, [1150 * c * Math.cos(rad(a.yaw)), 1150 * c * Math.sin(rad(a.yaw)), -1150 * Math.sin(rad(a.pitch)) + 60]); } }
    if (options.mods.has("rain") && game.on && now > (game.rainAt ?? 0)) { game.rainAt = now + 1.1; const l = game.list.filter(playing); if (l.length) { const p = pick(l), k = p.at[0] < 0 ? 0 : 1, m = add(MAP.cannons[k], [0, 84, 78]), d = p.at.map((x, i) => x + (i < 2 ? random(-40, 40) : 30) - m[i]), t = Math.max(.5, Math.hypot(d[0], d[1]) / 1000); shoot(k, [d[0] / t, d[1] / t, d[2] / t + G * t / 2]); } }
    shots.forEach((s, i) => {
        if (!s.on) return; s.t += dt; s.turn += 400 * dt; s.v[2] -= G * dt; s.at = s.at.map((x, k) => x + s.v[k] * dt); const [x, y, z] = s.at, f = floorAt(x, y); if (f !== undefined && z < f + 30 && z > f - 30 && s.v[2] < 0) { s.at[2] = f + 30; s.v = [s.v[0] * .8, s.v[1] * .8, -s.v[2] * .62]; if (s.v[2] > 60) sound("boing", s.at); }
        if (s.at[2] < sea - 25 || s.t > 6) { s.on = false; show("shot_" + i, false); if (s.t <= 6) { effect("splash", 8, [x, y, sea], 1.5); sound("splash", s.at); } return; } glide("shot_" + i, s.at, { pitch: s.turn % 360, yaw: 57.3 * Math.atan2(s.v[1], s.v[0]) });
        for (const p of players) if (p.alive && p.team === 2 && reach(p, s.at) < 44) { const l = Math.hypot(s.v[0], s.v[1]) || 1; if (thrown(p, [s.v[0] / l * 400, s.v[1] / l * 400, 280])) s.v = [-s.v[0] * .3, -s.v[1] * .3, 260]; }
    });
}
function floorAt(x, y) { const r = Math.hypot(x, y); if (r < 380) { const t = tileAt(x, y); return r < MAP.hub ? 4 : t && t.state < 2 ? 0 : undefined; } for (const [x0, y0, x1, y1, a, b] of MAP.floors) if (x >= x0 && x <= x1 && y >= y0 && y <= y1) return a + (b - a) * (y - y0) / (y1 - y0); }

// ---------------------------------------------------------------- the round floor
const tiles = MAP.tiles.flatMap((ring, r) => ring.map((at, k) => ({ r, k, at, state: 0, t: 0, name: `tile_${r}_${k}` }))), arms = { low: 1, low2: 0, high: 0 };
function tileAt(x, y) { const d = Math.hypot(x, y), r = MAP.rings.findIndex(([a, b]) => d >= a - 2 && d <= b + 2); return r < 0 ? undefined : tiles[r * 12 + Math.floor(wrap(Math.atan2(y, x) * 180 / Math.PI, 360) / 30) % 12]; }
function paint(t, c) { const k = c.map(x => Math.round(x / 8) * 8).join(); if (sent[t.name] !== k) { sent[t.name] = k; tint(t.name, c); } }
const open = () => game.mode === LAST && (running() || !!game.party); function wall() { const o = open(); if (sent.wall !== o) { sent.wall = o; show("arena_wall", !o); } }        // the round floor is only for last one standing. Else an invisible wall stands around it
function resetTiles() { for (const t of tiles) { t.state = 0; t.t = 0; delete sent[t.name]; show(t.name); glide(t.name, [...t.at, 0], {}, true); } }
function drop(n) { const up = tiles.filter(t => !t.state); for (let i = 0; i < n && up.length; i++) { const w = up.map(t => (t.r + 1) * Math.random()), t = up.splice(w.indexOf(Math.max(...w)), 1)[0]; t.state = 1; t.t = 0; sound("crack", [...t.at, 10]); } }
function runTiles(dt) {
    const show_ = now > (sent.rainbowAt ?? 0); if (show_) sent.rainbowAt = now + .15;
    for (const t of tiles) {
        if (t.state === 1) { t.t += dt; glide(t.name, [t.at[0] + 1.5 * Math.sin(t.t * 55), t.at[1], 0]); paint(t, Math.floor(t.t * 7) % 2 ? RED : WHITE); if (t.t > 1.8 - .25 * level()) { t.state = 2; t.t = 0; sound("whoosh", [...t.at, 0]); } }
        else if (t.state === 2) { const b = t.t; t.t += dt; const z = -260 * t.t * t.t; if (b < .5 && t.t >= .5) { effect("splash", 8, [...t.at, sea], 1.5); sound("splash", [...t.at, sea]); } if (z > -230) glide(t.name, [...t.at, z], { roll: 30 * t.t }); else if (b < 9) { t.t = 9; show(t.name, false); } }
        else if (show_) { const c = COLOR[wrap(t.k + t.r * 2 + (running() && game.mode === LAST ? 0 : Math.floor(now * 2)), 6)]; paint(t, (t.k + t.r) % 2 ? blend(c, WHITE, .55) : c); }
    }
}
const armSpeed = () => { if (!(game.on && game.mode === LAST)) return 30; const t = now - game.began, v = ARM[level()] * pace() * (1 + t / 55); return Math.min(v, arms.low2 ? 74 : 145); };
function runArms(dt) {
    const last = game.on && game.mode === LAST, t = now - game.began, n = { auto: 0, one: 1, two: 2, three: 3 }[options.adv.arms], want = { low: 1, high: last && (n ? n > 1 : t > 14 - 2 * level()) ? 1 : 0, low2: last && (n ? n > 2 : level() > 1 && t > 40) ? 1 : 0 };
    for (const k of ["high", "low2"]) if (arms[k] !== want[k]) { arms[k] = want[k]; show("arm_" + k, !!want[k]); arms[k + "At"] = now + 1.6; if (want[k]) { big(game.list.filter(fighting), k === "high" ? "DUCK!" : "ONE MORE ARM", k === "high" ? "the yellow arm is high" : "", 1.4); sound("horn"); } }
    const v = armSpeed() * (last && options.mods.has("crazy") ? way : 1); clocks.arm += v * dt; clocks.high -= v * .62 * dt; glide("arm_low", [0, 0, 0], { yaw: clocks.arm % 360 }); if (arms.low2) glide("arm_low2", [0, 0, 0], { yaw: (clocks.arm + 90) % 360 }); if (arms.high) glide("arm_high", [0, 0, 0], { yaw: clocks.high % 360 });
    if (game.phase === "count" || last && t < 1.5) return; const s = Math.sign(v) || 1;
    for (const p of players) if (p.alive && round(p) < MAP.arm + 20 && p.at[2] > -30) { if (barHit(p, 0, 0, clocks.arm, MAP.arm, 24, 10) || arms.low2 && now > arms.low2At && barHit(p, 0, 0, clocks.arm + 90, MAP.arm, 24, 10)) thrown(p, spin(p, 0, 0, s, 360, 260, 300)); else if (arms.high && now > arms.highAt && barHit(p, 0, 0, clocks.high, MAP.arm, 68, 10)) thrown(p, spin(p, 0, 0, -s, 300, 260, 260)); }
}

// ---------------------------------------------------------------- water, ducks, halos, letters, balloons
function runWater(dt) {
    sea += clamp(seaTo - sea, -40 * dt, 5 * dt); glide("water_a", [0, 0, sea + 1.2 * Math.sin(now * 1.1)]); glide("water_b", [22 * Math.sin(now * .31), 22 * Math.cos(now * .23), sea + 1.6 + 1.2 * Math.sin(now * 1.1)]);
    for (let i = 0; i < 3; i++) { const a = now * 9 + 120 * i, r = 462 + 14 * Math.sin(now * .7 + i); glide(`duck_${i}`, [r * Math.cos(rad(a)), r * Math.sin(rad(a)), sea + 3 * Math.sin(now * 2 + i)], { yaw: (a + 90) % 360, roll: 5 * Math.sin(now * 2.3 + i) }); }
    glide("halo", [-MAP.c, -MAP.c, 520 + 8 * Math.sin(now)], { pitch: 6 * Math.sin(now * .8), roll: 6 * Math.cos(now * .8) }); glide("halo2", [0, 0, 168 + 5 * Math.sin(now * 1.7)], { pitch: 9 * Math.sin(now * 1.3), roll: 9 * Math.cos(now * 1.3) });
    const party = game.party ? 2.2 : 1; MAP.letters.forEach(([x, y, z], i) => glide(`letter_${i}`, [x, y, z + party * 13 * Math.max(0, Math.sin(now * 2.6 * party - i * .7))], { pitch: 3 * Math.sin(now * 1.8 + i) })); MAP.balloons.forEach(([x, y, z], i) => glide(`balloon_${i}`, [x + 60 * Math.sin(now * .07 + i), y + 60 * Math.cos(now * .06 + i), z + 26 * Math.sin(now * .3 + i * 2)], { yaw: now * 2 % 360 }));
}
// ---------------------------------------------------------------- music: the next copy starts when the last one ends
let song, songEnds = 0; function music() { const want = game.on ? (game.hurry ? "music_fast" : "music") : undefined; if (want !== song || want && now >= songEnds) { if (song) tell("snd_" + song, "StopSound"); song = want; if (want) { songEnds = now + MAP.music[want === "music" ? 0 : 1]; sound(want, [0, 0, 200]); } } }

// ---------------------------------------------------------------- the race and the last one standing
const cpOf = p => MAP.cps.findIndex((c, k) => inside(p, c, 8) && Math.abs(p.at[2] - c[4]) < 26);
function far(p) { const k = p.cp ?? 0, [x, y] = p.at, f = [(x + 330) / 880, (y + 550) / 490, (y - 60) / 490, (550 - x) / 1100, (550 - y) / 490, (-60 - y) / 490][k] ?? 0; return p.place ? 100 - p.place : k + clamp(f, 0, .99); }
const order = () => game.mode === RACE ? [...game.done, ...game.list.filter(p => !p.place).sort((a, b) => far(b) - far(a))] : [...game.list.filter(p => !p.lost), ...[...game.out].reverse()];
const safeCount = n => n < 2 ? 1 : clamp({ "first half": Math.ceil(n / 2), "all but one": n - 1, "first 5": 5, "first 3": 3, "only the winner": 1 }[options.play.safe], 1, n - 1);
const candidates = () => { const list = players.filter(p => p.alive && near(p)), t = list.filter(p => p.team === 2); return t.length ? t : DEBUG ? list : []; };       // guards do not play. Only when João tests alone
const view = p => camera(p, options.adv.view === "from behind" ? 1 : 0);
function back(p) { const k = p.cp ?? 0, [x0, y0, x1, y1, z, yaw] = MAP.cps[k]; p.old = undefined; free(p); p.thrownAt = now + .5; move(p, k ? [(x0 + x1) / 2 + random(-60, 60), (y0 + y1) / 2 + random(-30, 30), z + 3] : [random(-530, -400), random(-780, -580), 3], yaw); }
function filming(p) { const f = (now - game.film) / 5, a = rad(254 + 70 * f), r = 1650 - 500 * f, at = [r * Math.cos(a), r * Math.sin(a), 800 - 440 * f], c = p.pawn.GetCustomCamera(), o = { position: V(...add(O, at)), angles: { pitch: Math.atan2(at[2] - 60, r) * 57.3, yaw: a * 57.3 + 180, roll: 0 } }; if (p.camera !== 3) { p.camera = 3; c.Teleport(o); c.SetMode(CustomCameraMode.CONTROLLED); } else c.Move(o); }
function start(by) {
    if (running()) return; const list = candidates(); if (!list.length) { if (by) hint(by, "Nobody is here"); return; } if (game.party) endParty(); const mode = game.mode = options.play.mode, film = options.adv.film === "on" ? 5 : 0;
    game.phase = "count"; game.list = mixed(list); game.done = []; game.out = []; game.hurry = false; game.need = safeCount(list.length); seaTo = MAP.water; mixDoors(); resetTiles(); show("gate"); game.film = now;
    game.list.forEach((p, i) => { p.cp = 0; p.place = 0; p.lost = false; p.falls = 0; free(p); if (mode === RACE) back(p); else { const a = 360 * i / list.length + 8, r = i % 2 && list.length > 8 ? 226 : 330; p.home = [r * Math.cos(rad(a)), r * Math.sin(rad(a)), 3]; move(p, p.home, a + 180); } say(p, "introtext", mode === RACE ? `${game.need} of ${list.length} will be safe. Fall into the water: back to the start of the part` : `Red and white: JUMP.  Yellow: DUCK.  The last ${game.need > 1 ? game.need + " are" : "one is"} safe`); css(p, "intro", "Off", !film); css(p, "introline", "Off", false); });
    sound("horn"); later(film || 1.5, () => { for (const p of game.list) { css(p, "intro", "Off"); view(p); } }); for (const [i, n] of [3, 2, 1].entries()) later(film + .6 + i, () => { big(game.list, String(n), "", .8); sound("beep"); });
    later(film + 3.6, () => { game.phase = "play"; game.on = true; game.began = now; game.end = now + parseInt(options.play.limit) * 60; game.dropAt = now + 11; show("gate", false); sound("go"); big(game.list, "GO!", options.play.level, .9); for (const p of game.list) { css(p, "introline", "Off"); css(p, "run", "Off", false); css(p, "top", "Off", false); } }); refreshMenus();
}
const FLOOD = 30;
function runGame(dt) {
    if (game.phase === "count") { if (options.adv.film === "on" && now - game.film < 5) for (const p of game.list) if (alive(p) && !p.bot) filming(p); if (game.mode === LAST) for (const p of game.list) if (alive(p) && Math.hypot(p.at[0] - p.home[0], p.at[1] - p.home[1]) > 14) move(p, p.home); }
    wall(); for (const p of players) if (p.alive) {        // the pool, for everybody
        if (!open() && round(p) < 392 && p.at[2] > sea && p.at[2] < 200) { back(p); continue; }
        const k = grounded(p) ? cpOf(p) : -1; if (!playing(p)) { if (game.on && game.mode === LAST && round(p) < 400 && p.at[2] < 60) back(p); if (k >= 0 && !running()) p.cp = k > 5 ? 5 : k; if (p.at[2] < sea - 16) { wet(p); back(p); } continue; }
        if (racing(p)) { if (k === p.cp + 1) { p.cp = k; if (k === 6) arrive(p); else { sound("check", p.at); big(p, MAP.parts[k], ["", "red rams, blue rams: wait between them", "some doors open, some hit back", "round stones shake before they sink", "jump over the arms", "up to the golden halo"][k], 1.3); } } else if (k > p.cp + 1) back(p); }
        if (p.at[2] < sea - 16) { wet(p); p.falls++; if (fighting(p)) { p.lost = true; p.fellAt = p.at[2]; } else if (game.flood) { p.lost = true; game.out.push(p); camera(p, 0); css(p, "run", "Off"); back(p); result(p, false, "WASHED AWAY", "the water was high", 2.5); } else if (racing(p)) { if (options.mods.has("one")) p.cp = 0; back(p); } }
    }
    if (!game.on) return; const mode = game.mode; for (const p of [...game.list]) if (!alive(p)) drops(p);
    if (mode === LAST) {
        const fell = game.list.filter(p => p.lost && !game.out.includes(p)).sort((a, b) => a.fellAt - b.fellAt); for (const p of fell) { if (game.list.length > 1 && game.list.length - game.out.length <= game.need) { p.lost = false; move(p, [0, 0, 340]); continue; } game.out.push(p); camera(p, 0); css(p, "run", "Off"); p.cp = random(1, 4); back(p); result(p, false, place(game.list.length - game.out.length + 1), "you can watch from here", 2.5); }
        const t = now - game.began; if (options.adv.flood === "on") seaTo = Math.min(-18, MAP.water + t * .4); game.hurry = t > 45; if (now > game.dropAt) { game.dropAt = now + Math.max(1.4, DROP[level()] * (1 - t / 130)); drop(t > 35 ? 3 : 2); } if (game.list.length - game.out.length <= Math.min(game.need, Math.max(1, game.list.length - 1)) && (game.list.length > 1 || game.out.length)) finish();
    } else { const left = game.end - now; if (left < FLOOD && !game.flood && options.adv.flood === "on") { game.flood = true; game.hurry = true; seaTo = -14; sound("horn"); big(game.list.filter(racing), "THE WATER RISES", "who falls now is out", 2); lights([120, 220, 255], 1.6); } if (left < FLOOD) game.hurry = true; if (left <= 0 || game.done.length >= game.need || !game.list.some(racing)) finish(); }
}
function wet(p) { sound("splash", p.at); effect("splash", 8, [p.at[0], p.at[1], sea], 1.5); if (!p.bot) message(p, "water", .35); }
function drops(p) { game.list = game.list.filter(q => q !== p); game.done = game.done.filter(q => q !== p); game.out = game.out.filter(q => q !== p); camera(p, 0); for (const k of ["run", "top", "intro", "introline"]) css(p, k, "Off"); if (!game.list.length) close(); }
function arrive(p) { game.done.push(p); p.place = game.done.length; p.time = now - game.began; const k = options.play.level, b = game.best[k]; if (!b || p.time < b.time) game.best[k] = { time: p.time, name: p.name }; sound("win", p.at); sound("party", p.at); effect("confetti", 6, add(p.at, [0, 0, 90]), 4); result(p, true, place(p.place), p.place <= game.need ? "you are safe" : "", 3); big(game.list.filter(q => q !== p), `${p.name} IS ${place(p.place)}`, `${left(p.place)}`, 1.2); }
function close() { forget("game"); for (const p of people.values()) { for (const k of ["run", "top", "intro", "introline"]) css(p, k, "Off"); if (p.pawn?.IsValid()) camera(p, 0); p.lost = false; p.place = 0; p.cp = undefined; } show("gate", false); game.phase = "off"; game.on = false; game.list = []; game.done = []; game.out = []; game.hurry = game.flood = false; seaTo = MAP.water; resetTiles(); mixDoors(); lights([255, 244, 220], 1); refreshMenus(); }
function finish() {
    const list = order().filter(alive), mode = game.mode, safe = mode === RACE ? Math.min(game.need, Math.max(1, game.done.length)) : game.need, done = game.done.length, d = DAMAGES[options.play.damage], winner = list[0], some = mode === LAST || done > 0; close(); game.last = list.map(p => p.name); if (!list.length) return; game.party = true;
    if (some) { celebrate(winner, mode === RACE ? `wins the race in ${clockText(winner.time)}` : "is the last one standing"); if (mode === LAST && list.length > 1) winner.pawn.Teleport({ velocity: V(0, 0, 420) }); } else { big(undefined, "NOBODY MADE IT", "time is up", 3); sound("horn"); }
    list.forEach((p, i) => { if (i || !some) { const ok = some && i < safe; result(p, ok, place(i + 1), ok ? "safe" : d ? "not safe" : "", 4); } }); if (d) later(4.6, () => { for (const p of list.slice(some ? safe : 0)) if (alive(p)) hurt(p, d); }, "party"); later(5, endParty, "party");
}
function endParty() { forget("party"); game.party = false; for (const p of people.values()) if (p.camera === 2) camera(p, 0); lights([255, 244, 220], 1); }
function stop() { if (running()) { close(); big(undefined, "STOPPED", "", 1.2); } }

function runPlayers(dt) {
    const m = options.mods, act = game.list.filter(p => alive(p) && playing(p)); for (const p of act) { if (m.has("moon") && !p.push) moon(p, dt); if (m.has("ice")) { const v = p.pawn.GetAbsVelocity(); if (grounded(p) && p.old && now > (p.thrownAt ?? 0)) { const k = 1 - Math.exp(-2.6 * dt), x = p.old.x + (v.x - p.old.x) * k, y = p.old.y + (v.y - p.old.y) * k; p.pawn.Move({ velocity: V(x, y, v.z) }); p.old = { x, y }; } else p.old = { x: v.x, y: v.y }; } }
    if (m.has("bump")) for (let i = 0; i < act.length; i++) for (let j = 0; j < i; j++) { const a = act[i], b = act[j], dx = a.at[0] - b.at[0], dy = a.at[1] - b.at[1], l = Math.hypot(dx, dy); if (l < 34 && l > .5 && Math.abs(a.at[2] - b.at[2]) < 60 && now > (a.thrownAt ?? 0) && now > (b.thrownAt ?? 0)) { thrown(a, [dx / l * 260, dy / l * 260, 170], "boing", .5); thrown(b, [-dx / l * 260, -dy / l * 260, 170], "boing", .5); } }
    for (const p of players) if (p.alive && !p.bot && p.team === 3 && options.play.cannon === "on" && !p.cannonTold && MAP.cannons.some(c => Math.hypot(p.at[0] - c[0], p.at[1] - c[1]) < 95 && Math.abs(p.at[2] - c[2]) < 60)) { p.cannonTold = true; hint(p, "Hold E: the cannon shoots where you look", 4); }
}
function runScreens() {
    if (now < (sent.screenAt ?? 0)) return; sent.screenAt = now + .2; const o = order(), race = game.mode === RACE, inGame = game.list.length - game.out.length;
    if (game.on) game.list.forEach(p => { if (p.bot) return; const n = o.indexOf(p) + 1; say(p, "place", race ? place(n) : String(inGame)); say(p, "of", race ? `of ${game.list.length}` : "still in"); say(p, "clock", race ? clockText(game.end - now) : clockText(now - game.began)); say(p, "clocksmall", race ? `${left(game.done.length)}` : `${game.need} safe`); say(p, "part", race ? p.place ? "FINISHED" : MAP.parts[p.cp] ?? "" : "LAST ONE STANDING"); css(p, "dots", "Off", !race); for (let i = 0; i < 6; i++) { css(p, "dot" + i, "On", p.cp > i || !!p.place); css(p, "dot" + i, "Now", p.cp === i && !p.place); } for (let i = 0; i < 5; i++) { const q = o[i]; say(p, "top" + i, q ? `${i + 1}  ${q.name.slice(0, 14)}` : ""); } });
    const b = game.best[options.play.level], l = game.on ? [race ? `RACE  ${clockText(game.end - now)}  ${game.done.length}/${game.need} SAFE` : `LAST ONE STANDING  ${inGame} IN`, ...o.slice(0, MAP.lines - 1).map((p, i) => `${i + 1}  ${p.name.slice(0, 14)}  ${race ? p.place ? clockText(p.time) : MAP.parts[p.cp] ?? "" : p.lost ? "OUT" : ""}`)] : game.last.length ? [`LAST GAME`, ...game.last.slice(0, MAP.lines - 2).map((n, i) => `${i + 1}  ${n.slice(0, 18)}`)] : ["WIPEOUT", "six parts, one pool", "try it: the course is open", "", "the round floor in the middle:", "second game, LAST ONE STANDING", "a guard starts it at the desk"]; if (!game.on && b) l[MAP.lines - 1] = `BEST ${options.play.level}  ${clockText(b.time)}  ${b.name.slice(0, 12)}`;
    for (let i = 0; i < MAP.lines; i++) { const t = l[i] ?? "", k = "line" + i; if (sent[k] !== t) { sent[k] = t; tell("board_" + i, "SetMessage", t); } }
}
const game_ = {
    follow: [-185, 50],
    near: p => Math.abs(p.at[0]) < 1100 && Math.abs(p.at[1]) < 1150 && Math.abs(p.at[2]) < 900,
    help: ["RACE: six parts around the pool. Water: back to the start of the part.", "LAST ONE STANDING: jump over red and blue, duck under yellow. Floors fall.", "Big balls throw you up: steer in the air. Red and blue rams take turns.", "Some doors open, some hit back. Look which one the others took.", "The last 30 seconds the water rises: who falls then is out.", "Guards: E at the golden desk. Hold E at a cannon to shoot."],
    about: () => options.play.mode === RACE ? `Everybody runs at the same time. At most ${options.play.limit}.` : "All on the round floor. About one or two minutes.", locked: key => running() && ["mode", "safe", "level"].includes(key), changed: key => { if (running() && key === "view") for (const p of game.list) if (playing(p)) view(p); }, start, stop,
    abort: () => { for (const p of people.values()) free(p); game.party = false; song = song && (tell("snd_" + song, "StopSound"), undefined); close(); shots.forEach((s, i) => { s.on = false; show("shot_" + i, false); }); rolls.forEach((b, i) => { b.on = false; show("roll_" + i, false); }); for (const s of logs) { s.wait = now + 1; s.still = 0; } },
    tick: { push: runPush, game: runGame, balls: runBalls, fists: runFists, doors: runDoors, river: runRiver, mills: runMills, hill: runHill, cannons: runCannons, tiles: runTiles, arms: runArms, water: runWater, players: runPlayers, music, screens: runScreens },
    reset: () => { for (const k of Object.keys(sent)) delete sent[k]; for (const r of doors) for (const d of r) d.z = undefined; for (const k of ["high", "low2"]) show("arm_" + k, !!arms[k]); show("gate", game.phase === "count"); }, spawned: p => { free(p); if (game.list.includes(p)) drops(p); p.cp = undefined; }, left: p => { p.gone = true; if (game.list.includes(p)) drops(p); },
    tests: { next: p => { if (racing(p) && p.cp < 5) { p.cp++; back(p); } else if (!running()) { p.cp = ((p.cp ?? 0) + 1) % 6; back(p); } }, win: p => { if (racing(p)) { p.cp = 5; const c = MAP.cps[6]; move(p, [(c[0] + c[2]) / 2, (c[1] + c[3]) / 2, c[4] + 3]); } else hint(p, "Only in a race"); }, flood: () => { if (game.on && game.mode === RACE) game.end = now + FLOOD; else seaTo = seaTo > MAP.water ? MAP.water : -18; }, tile: () => { drop(4); if (!running()) later(5, resetTiles, "effect"); }, throw: p => thrown(p, [random(-300, 300), random(-300, 300), 400]) },
};
mixDoors(); run();
