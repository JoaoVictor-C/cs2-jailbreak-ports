// Hide and run: prisoners run from cover to cover to the angel, snipers stand on the balcony over it. The lane has five zones with moving cover, a new order every round, and they fall into the clouds one after the other. Places come from build_hiderun.py.
import { Instance, Console, Entities, CSInputs, CSDamageTypes, CSDamageFlags, CSHitGroup, CSGearSlot, CustomCameraMode, CSMoveType } from "cs_script/point_script";

const GAME = "hiderun", MAP = /*MAPDATA*/{};
const DEBUG = true;             // tab TEST, bots, dead players come back
const O = [0, 0, 0];            // middle of the lane. The final map moves it
const PLAY = [["mode", "Mode", ["classic", "there and back", "red light"]], ["snipers", "Snipers", ["1", "2", "3", "4", "all guards", "who starts", "the angel"], "2"], ["bullets", "Bullets", ["1 per runner", "2 per runner", "3 per runner", "unlimited"], "2 per runner"], ["damage", "A hit takes", ["25", "50", "deadly"], "50"], ["time", "Seconds", ["45", "60", "90", "120"], "60"], ["safe", "How many can be safe", ["everybody", "half", "5", "3", "1"]]];
const ADV = [["gun", "Gun", ["AWP", "SCOUT", "new every round"]], ["beam", "Light beam", ["on", "off"]], ["collapse", "Floor falls", ["on", "off"]], ["bank", "Cloud bank", ["sometimes", "often", "never"]], ["late", "Not safe: damage", ["none", "25", "50", "deadly"]], ["count", "Countdown", ["4", "6"], "4"]];
const MODS = [["moon", "MOON", "low gravity"], ["heads", "HEADS", "only heads count"], ["camera", "FROM BEHIND", "runners see themselves"], ["fog", "FOG", "the cloud bank never leaves"]];
/*INCLUDE ../core.js*/
const GUNS = { AWP: "awp", SCOUT: "ssg08" }, RISE = .7, LOCK = 1.35, SPEED = 245;      // seconds the gate needs, how long the angel aims, speed of a bot
const game = { phase: "off", list: [], snipers: [], safe: [], log: [], marks: [0, 1, 2, 3].map(() => ({ ready: 0 })) }, sent = {};
const running = () => game.phase !== "off", playing = p => game.list.includes(p), still = p => p.pawn.IsValid() && alive(p) && !p.gone, active = () => game.list.filter(p => still(p) && !p.safe), both = () => options.play.mode === "there and back", light = () => options.play.mode === "red light";
const seconds = () => +options.play.time * (both() ? 2 : 1), gunOf = w => { try { return String(w?.GetData()?.GetName() ?? w?.GetClassName() ?? ""); } catch { return ""; } };
const glide = (name, at, jump, angles) => { const k = [...at, ...(angles ? [angles.pitch, angles.yaw, angles.roll] : [])].map(x => x.toFixed(2)).join(); if (sent[name] === k) return; sent[name] = k; const o = { position: V(...add(O, at)) }; if (angles) o.angles = angles; for (const e of named(name)) jump ? e.Teleport(o) : e.Move(o); };
const visible = (name, on) => { if (sent["v" + name] !== on) { sent["v" + name] = on; show(name, on); } }, paint = (name, c) => { const k = c.map(Math.round).join(); if (sent["c" + name] !== k) { sent["c" + name] = k; tint(name, c); } };

// ---------------------------------------------------------------- who sees whom. Boxes instead of the engine: the same answer in the simulator
function cuts(b, a, c) { let lo = 0, hi = 1; for (const [m, n, k] of [[b[0], b[2], 0], [b[1], b[3], 1], [0, b[4], 2]]) { const d = c[k] - a[k]; if (Math.abs(d) < 1e-9) { if (a[k] < m || a[k] > n) return false; continue; } const u = (m - a[k]) / d, v = (n - a[k]) / d; lo = Math.max(lo, Math.min(u, v)); hi = Math.min(hi, Math.max(u, v)); } return lo < hi; }
function blocked(a, c, hard) { return COVER.some(p => p.on && cuts(p.box, a, c)) || !hard && !!game.bank && cuts([game.bank.x - MAP.bank[0], game.bank.y - MAP.bank[1], game.bank.x + MAP.bank[0], game.bank.y + MAP.bank[1], MAP.bank[2]], a, c); }
const bodyOf = (at, low) => [6, 32, low ? 52 : 70].flatMap(z => [-14, 14].map(x => [at[0] + x, at[1], at[2] + z]));
const sees = (eye, at, low, hard) => bodyOf(at, low).filter(q => !blocked(eye, q, hard)).length >= 2, within = (b, x, y, extra) => x > b[0] - extra && x < b[2] + extra && y > b[1] - extra && y < b[3] + extra;

// ---------------------------------------------------------------- the lane: five of the seven kinds of zones, a new order every round. Everything moves, all solid boxes stay straight
const COVER = [], KINDS = ["wings", "clock", "cols", "river", "halos", "organ", "storm"], PERIOD = 5.2, FLAP = .6, TURN = .58, FALL = .65, SHAKE = 1.4, GONE = -3000;       // seconds for closed and open, seconds of one flap, radians per second of a gear
const cover = (zone, kind, extra) => { const c = { zone, kind, on: false, box: [0, 0, 0, 0, 0], v: [0, 0], ...extra }; COVER.push(c); return c; };
const ZONES = KINDS.map(kind => { const i = 0, z = { kind, i, y: 0 };
    if (kind === "wings") z.posts = MAP.posts.map((at, j) => ({ at, j, a: 0, post: cover(z, "post"), wing: cover(z, "wing", { hide: true }) }));
    if (kind === "clock") z.gears = MAP.gears.map((at, j) => ({ at, j, dir: j ? -1 : 1, t: j * .5, hands: Array.from({ length: MAP.hands }, (_, k) => ({ n: j * MAP.hands + k, c: cover(z, "hand", { hide: true }) })) }));
    if (kind === "cols") z.cols = MAP.cols.map(([x, y, side], j) => ({ at: [x, y], side, j, n: `col_${i}_${j}`, state: "rise", t: 0, up: 0, c: cover(z, "col", { hide: true }), lie: cover(z, "lie", { hide: true, low: true }) }));
    if (kind === "river") z.rows = MAP.rivers.map((y, r) => ({ y, r, t: r * 1.7, list: [0, 1].map(k => ({ k, n: `boat_${r}_${k}`, c: cover(z, "boat", { hide: true }) })) }));
    if (kind === "halos") z.rows = MAP.rings.map((y, r) => ({ y, r, t: r * 1.6, list: [{ n: `ring_${r}`, c: cover(z, "ring", { hide: true }) }] }));
    if (kind === "organ") z.rows = MAP.organ.map((y, r) => ({ y, r, odd: r % 2, sink: 0, list: MAP.pipes.map((x, k) => ({ x, y, n: `pipe_${r}_${k}`, a: 0, want: 0, c: cover(z, "pipe", { hide: true }) })) }));
    if (kind === "storm") { z.next = 0; z.rods = MAP.rods.map(([x, y], k) => ({ x, y, n: `rod_${k}`, a: 1, want: 1, back: 0, c: cover(z, "rod", { hide: true }) })); }
    return z; });
const setBox = (c, on, x, y, b, vx = 0, vy = 0) => { c.on = on; c.box = [x + b[0], y + b[1], x + b[2], y + b[3], b[4]]; c.v = [vx, vy]; }, spotOf = c => [(c.box[0] + c.box[2]) / 2, c.box[3] + 20];
const solid = (name, at) => { const off = !at, was = sent["off" + name]; sent["off" + name] = off; glide("solid_" + name, at ?? [0, 0, GONE], off || was !== false); };        // away = far below, so nothing has to be switched
const bodies = () => players.filter(p => p.alive && p.at[2] < 150 && p.at[2] > -60 && !p.pawn.IsNoclipping());
/** the names of everything you see in a zone, and of what is solid */
const NAMES = Object.fromEntries(ZONES.map(({ kind, i, rows, rods, cols }) => { const list = rows?.flatMap(m => m.list.map(q => q.n)) ?? rods?.map(q => q.n) ?? cols?.map(q => q.n) ?? [], hands = Array.from({ length: 2 * MAP.hands }, (_, k) => `hand_${i}_${k}`);
    return [kind, kind === "wings" ? [MAP.posts.flatMap((_, j) => [`post_${i}_${j}`, `nimbus_${i}_${j}`, `wing_${i}_${j}_0`, `wing_${i}_${j}_1`]), MAP.posts.flatMap((_, j) => [`post_${i}_${j}`, `wing_${i}_${j}`])] : kind === "clock" ? [[...MAP.gears.map((_, j) => `gear_${i}_${j}`), ...hands], hands] : kind === "cols" ? [list, list.flatMap(n => [n, "lie_" + n])] : kind === "river" ? [[...list, ...rows.map(m => `river_${m.r}`)], list] : kind === "storm" ? [[...list, "storm_0", "storm_1", "storm_2"], list] : [list, list]]; }));
const namesOf = z => NAMES[z.kind][0], solidsOf = z => NAMES[z.kind][1];
function putAway(z) { for (const c of COVER) if (c.zone === z) c.on = false; for (const n of namesOf(z)) visible(n, false); for (const n of solidsOf(z)) solid(n); if (z.cols) for (const c of z.cols) visible("shade_" + c.n, false); if (z.rods) { visible("bolt", false); visible("strike", false); z.hit = undefined; } }
function newLane() {
    const l = game.force ? game.force.map(k => ZONES.find(z => z.kind === k)) : mixed([...ZONES.filter(z => z.k < 0), ...mixed(ZONES.filter(z => !(z.k < 0)))].slice(0, 5));       // who was away last time comes now
    game.lane = l; game.jump = true;
    for (const z of ZONES) { const k = l.indexOf(z); z.k = k; z.y = MAP.l - MAP.zone * (k + .5); z.sinkAt = undefined; z.down = 0; z.told = z.fell = false; if (k < 0) { putAway(z); continue; } for (const n of namesOf(z)) visible(n, true); if (z.cols) z.cols.forEach(c => { c.state = "stand"; c.up = 1; c.t = now + 2 + Math.random() * 14; }); if (z.posts) for (const w of z.posts) w.a = 0; if (z.rods) { z.hit = undefined; z.next = now + 2; for (const q of z.rods) q.a = q.want = 1; } if (z.kind === "organ") z.at = Math.max(z.at ?? 0, now + (running() ? 2 : 0)), z.bar = running() ? 0 : z.bar ?? 0, z.notes = running() ? [] : z.notes ?? []; if (z.kind === "organ") for (const m of z.rows) { m.sink = 0; m.list.forEach((q, i) => q.a = q.want = +(i % 2 === m.odd)); } }
    for (let k = 0; k < 5; k++) for (let j = 0; j < 4; j++) { visible(`floor_${k}_${j}`, true); slab(k, j, 0, true); paint(`floor_${k}_${j}`, [255, 255, 255]); }
}
const slab = (k, j, t, jump) => { const z = -430 * t * t, s = j % 2 ? 1 : -1; glide(`floor_${k}_${j}`, [s * MAP.w / 2, MAP.l - MAP.zone * (k + .25 + .5 * (j >> 1)), z], jump, { pitch: 14 * t * (j > 1 ? 1 : -1), yaw: 0, roll: 17 * t * s }); };
function runWings(z, dt, drop) {
    for (const w of z.posts) {
        const [x, y] = [w.at[0], z.y + w.at[1]], closed = ((now / PERIOD + (w.at[1] > 0 ? 0 : .5)) % 1) < .5, id = `${z.i}_${w.j}`; let want = closed ? 1 : 0; if (want && w.a < 1 && bodies().some(p => within([x + MAP.wing[0], y + MAP.wing[1], x + MAP.wing[2], y + MAP.wing[3]], p.at[0], p.at[1], 18))) want = w.a > .15 ? 0 : w.a;       // it never closes on somebody
        const was = w.a; w.a = clamp(w.a + clamp(want - w.a, -dt / FLAP, dt / FLAP), 0, 1); if (was === 0 && w.a > 0 || was === 1 && w.a < 1) sound("flap", [x, y, 120]); const e = w.a * w.a * (3 - 2 * w.a), turn = 118 * (1 - e) + (w.a === 0 ? 4 * Math.sin(now * 2.2 + w.j) : 0);
        glide("post_" + id, [x, y, drop], game.jump); glide("nimbus_" + id, [x, y, 196 + 3 * Math.sin(now * 1.7 + w.j) + drop], game.jump, { pitch: 0, yaw: now * 40 % 360, roll: 0 }); for (const k of [0, 1]) glide(`wing_${id}_${k}`, [x, y, MAP.root + drop], game.jump, { pitch: k ? -turn : turn, yaw: 0, roll: 0 });
        setBox(w.post, !drop, x, y, [-15, -15, 15, 15, 176]); setBox(w.wing, !drop && w.a === 1, x, y, MAP.wing); solid("post_" + id, drop ? undefined : [x, y, 0]); solid("wing_" + id, w.wing.on ? [x, y, 0] : undefined);
    }
}
/** two gears turn against each other. A player is 16 wide to each side: a gear stops before a wall is in him. The walls on them always look to the angel, whoever hides walks along */
function runClock(z, dt, drop) {
    for (const g of z.gears) {
        const cx = g.at[0], cy = z.y + g.at[1], place_ = t => g.hands.map((h, k) => { const a = t + k * 2 * Math.PI / MAP.hands; return [cx + MAP.orbit * Math.cos(a), cy + MAP.orbit * Math.sin(a), a]; }), box = q => [q[0] + MAP.hand[0], q[1] + MAP.hand[1], q[0] + MAP.hand[2], q[1] + MAP.hand[3]]; const next = g.t + g.dir * TURN * dt, spots = place_(next), all = bodies().filter(p => Math.hypot(p.at[0] - cx, p.at[1] - cy) < 330);
        const before = place_(g.t), deep = (b, p) => Math.min(p.at[0] - b[0], b[2] - p.at[0], p.at[1] - b[1], b[3] - p.at[1]); g.stop = drop || all.some(p => spots.some((q, k) => { const d = deep(box(q), p); return d > -16.5 && d > deep(box(before[k]), p); })); if (!g.stop) { g.t = next; if (Math.floor(g.t / 1.05) !== g.tick) { g.tick = Math.floor(g.t / 1.05); sound("gear", [cx, cy, 20]); } }
        const s = place_(g.t); glide(`gear_${z.i}_${g.j}`, [cx, cy, drop], game.jump, { pitch: 0, yaw: g.t * 180 / Math.PI % 360, roll: 0 });
        g.hands.forEach((h, k) => { const [x, y, a] = s[k], v = MAP.orbit * TURN * g.dir, vx = -Math.sin(a) * v, vy = Math.cos(a) * v, n = `hand_${z.i}_${h.n}`; setBox(h.c, !drop, x, y, MAP.hand, g.stop ? 0 : vx, g.stop ? 0 : vy); glide(n, [x, y, drop], game.jump); solid(n, drop ? undefined : [x, y, 0]); if (!drop) for (const p of all) shove(p, h.c.box, vx, vy); });
    }
}
/** who stands where a wall goes is taken along, so that it never runs into him */
function shove(p, b, vx, vy) { if (!within(b, p.at[0], p.at[1], 25)) return; const dx = Math.max(b[0] - p.at[0], p.at[0] - b[2]), dy = Math.max(b[1] - p.at[1], p.at[1] - b[3]), side = dy >= dx, s = side ? Math.sign(p.at[1] - (b[1] + b[3]) / 2) : Math.sign(p.at[0] - (b[0] + b[2]) / 2), push = (side ? vy : vx) * s; if (push <= 0) return; const v = p.pawn.GetAbsVelocity(), have = (side ? v.y : v.x) * s, want = push + 30; if (have < want) p.pawn.Teleport({ velocity: side ? V(v.x, want * s, v.z) : V(want * s, v.y, v.z) }); }
/** columns stand, shake, fall over, lie there as low cover, sink, and a new one comes up */
function runCols(z, dt, drop) {
    for (const c of z.cols) {
        const x = c.at[0], y = z.y + c.at[1], r = MAP.thick, foot = [x - r, y - r, x + r, y + r], land = c.side > 0 ? [x + r, y - r, x + MAP.high, y + r] : [x - MAP.high, y - r, x - r, y + r]; let pitch = 0, h = 0;
        if (!drop) {
            if (c.state === "stand" && c.side && now >= c.t) { c.state = "shake"; c.t = now + SHAKE; sound("crack", [x, y, 60]); }
            else if (c.state === "shake" && now >= c.t) { c.state = "fall"; c.t = now; }
            else if (c.state === "fall" && now - c.t >= FALL) { c.state = "lie"; c.t = now + 6 + Math.random() * 4; sound("boom", [x + c.side * 120, y, 20]); for (const d of [70, 190]) effect("spark", 6, [x + c.side * d, y, 12], .8); for (const p of bodies()) if (within([Math.min(land[0], foot[0]), foot[1], Math.max(land[2], foot[2]), foot[3]], p.at[0], p.at[1], 15)) { move(p, [p.at[0], y + (p.at[1] >= y ? 1 : -1) * (r + 20), Math.max(4, p.at[2])]); if (game.phase === "run" && playing(p) && !p.safe) { result(p, false, "CRUSHED", "columns shake before they fall", 1.4); hurt(p, 25); } } }
            else if (c.state === "lie" && now >= c.t) { c.state = "sink"; c.t = now; } else if (c.state === "sink" && now - c.t >= 1) { c.state = "rise"; c.up = 0; }
            else if (c.state === "rise") { if (!bodies().some(p => within(foot, p.at[0], p.at[1], 22))) c.up = Math.min(1, c.up + dt / .9); if (c.up === 1) { c.state = "stand"; c.t = now + 7 + Math.random() * 9; } }
        }
        if (c.state === "shake") pitch = 1.3 * Math.sin(now * 38); if (c.state === "fall") pitch = c.side * 90 * clamp((now - c.t) / FALL, 0, 1) ** 2; if (c.state === "lie" || c.state === "sink") pitch = c.side * 90; h = r * Math.abs(Math.sin(pitch * Math.PI / 180)); if (c.state === "sink") h -= 130 * (now - c.t); if (c.state === "rise") h = -(MAP.high + 70) * (1 - c.up) ** 2;
        glide(c.n, [x, y, h + drop], game.jump || c.state === "rise" && c.up === 0, { pitch, yaw: 0, roll: 0 }); const stands = !drop && (c.state === "stand" || c.state === "shake" || c.state === "rise" && c.up === 1), lies = !drop && c.state === "lie"; visible("shade_" + c.n, !drop && (c.state === "shake" || c.state === "fall")); if (c.state === "shake") { glide("shade_" + c.n, [x, y, 0], true, { pitch: 0, yaw: c.side > 0 ? 0 : 180, roll: 0 }); paint("shade_" + c.n, [255, 60, 40]); }
        setBox(c.c, stands, x, y, [-r, -r, r, r, MAP.high]); setBox(c.lie, lies, x, y, [c.side > 0 ? -r : -MAP.high, -r, c.side > 0 ? MAP.high : r, r, 2 * r + 2]); solid(c.n, stands ? [x, y, 0] : undefined); solid("lie_" + c.n, lies ? [c.side > 0 ? x : x - MAP.high, y, 0] : undefined);
    }
}
/** things that go to and fro in rows (boats, rolling halos). at(row, t) = the x of everything in the row. Like the gears: they take people along and stop before they are in somebody */
function runRows(z, dt, drop, box, at, draw) {
    for (const m of z.rows) {
        const y = z.y + m.y, all = bodies().filter(p => Math.abs(p.at[1] - y) < 70), bx = x => [x + box[0], y + box[1], x + box[2], y + box[3]], deep = (b, p) => Math.min(p.at[0] - b[0], b[2] - p.at[0], p.at[1] - b[1], b[3] - p.at[1]), a = at(m, m.t), b = at(m, m.t + dt);
        m.stop = !!drop || all.some(p => b.some((x, k) => { const d = deep(bx(x), p); return d > -16.5 && d > deep(bx(a[k]), p); })); if (!m.stop) m.t += dt;
        at(m, m.t).forEach((x, k) => { const q = m.list[k], vx = m.stop || !dt ? 0 : (b[k] - a[k]) / dt; setBox(q.c, !drop, x, y, box, vx, 0); solid(q.n, drop ? undefined : [x, y, 0]); draw(q, m, x, y, vx); if (!drop) for (const p of all) shove(p, q.c.box, (b[k] - a[k]) / (dt || 1), 0); });
    }
}
const BOATS = (m, t) => [-1, 1].map(s => s * 262 + 185 * Math.sin(t * .56 + m.r * 2.1)), ROLLS = (m, t) => [480 * Math.sin((m.r % 2 ? -1 : 1) * t * .34 + m.r * 1.3)];
function runRiver(z, dt, drop) {
    for (const m of z.rows) { const x = (now * (m.r % 2 ? -46 : 46) % 512 + 512) % 512 - 256; glide(`river_${m.r}`, [x, z.y + m.y, drop], game.jump || Math.abs(x - (m.x ?? x)) > 200); m.x = x; }
    runRows(z, dt, drop, MAP.boat, BOATS, (q, m, x, y, vx) => glide(q.n, [x, y, 2.5 * Math.sin(now * 1.9 + q.k * 2 + m.r) - 1 + drop], game.jump, { pitch: vx * .025, yaw: 0, roll: 1.5 * Math.sin(now * 1.3 + m.r + q.k) }));
}
const runHalos = (z, dt, drop) => runRows(z, dt, drop, MAP.ring, ROLLS, (q, m, x, y) => glide(q.n, [x, y, MAP.roll + 1 + drop], game.jump, { pitch: x / MAP.roll * 180 / Math.PI, yaw: 0, roll: 0 }));
/** something that comes out of the floor and goes down again: q.want 1 or 0, q.a = how far. It never comes up under somebody. Cover only when it is all the way up */
function rise(z, q, dt, drop, box, up, down, deepest) {
    const x = q.x, y = z.y + q.y; if (!drop) { if (q.want && q.a < 1) { if (!bodies().some(p => within([x + box[0], y + box[1], x + box[2], y + box[3]], p.at[0], p.at[1], 20))) q.a = Math.min(1, q.a + dt / up); else q.a = Math.max(0, q.a - dt / down); } else if (!q.want) q.a = Math.max(0, q.a - dt / down); }
    const on = !drop && q.a === 1 && !!q.want; glide(q.n, [x, y, -deepest * (1 - q.a) ** 2 + 12 * Math.sin(Math.PI * (q.hop ?? 0)) + drop], game.jump); setBox(q.c, on, x, y, box); solid(q.n, on ? [x, y, 0] : undefined);
}
/** Ode to Joy (Beethoven, 1824, free for everybody). One string = one bar: note and length in beats. The notes g c d e f G belong to the six groups of a row, from the west to the east */
const JOY = (() => { const a = "e1 e1 f1 G1|G1 f1 e1 d1|c1 c1 d1 e1", b = "d1 d1 e1 c1|d1 e.5 f.5 e1 c1|d1 e.5 f.5 e1 d1|c1 d1 g2", end = "d1.5 c.5 c2"; return [a, "e1.5 d.5 d2", a, end, b, a, end].join("|").split("|").map(l => { let t = 0; return l.split(" ").map(n => { const q = ["gcdefG".indexOf(n[0]), t]; t += +n.slice(1); return q; }); }); })(), BEAT = .45;
/** every second group of pipes is up. The rows play the song in turns, one bar each: with the first note the other groups of that row come up, .9 seconds later the old ones (they blink) go down. Walk one to the side */
function runOrgan(z, dt, drop) {
    if (!drop && now >= z.at) { const m = z.rows[z.bar % 3], bar = JOY[z.bar % JOY.length]; z.bar++; z.at = now + 4 * BEAT; m.odd = 1 - m.odd; m.sink = now + .9; z.notes = bar.map(([k, t]) => ({ m, k, at: now + t * BEAT })); }
    while (!drop && z.notes?.length && now >= z.notes[0].at) { const { m, k } = z.notes.shift(); m.list[k].hop = 1; if (running() || players.some(p => Math.abs(p.at[1] - z.y) < 900)) sound(`note${k}`, [MAP.pipes[k], z.y + m.y, 100]); }
    for (const m of z.rows) m.list.forEach((q, k) => { const mine = k % 2 === m.odd; q.hop = Math.max(0, (q.hop ?? 0) - dt / .3); q.want = mine || now < m.sink ? (mine ? 1 : q.want) : 0; paint(q.n, !mine && q.want && now < m.sink ? [255, 225 + 25 * Math.sin(now * 20), 150 + 60 * Math.sin(now * 20)] : [255, 255, 255]); rise(z, q, dt, drop, MAP.pipe, .5, .4, 215); });
}
/** lightning strikes one stone after the other. A circle warns 1.6 seconds before, the stone goes down for a while */
function runStorm(z, dt, drop) {
    for (let k = 0; k < 3; k++) glide(`storm_${k}`, [-380 + 380 * k + 60 * Math.sin(now * .3 + k * 2), z.y + 90 * Math.sin(now * .23 + k), 575 + drop], game.jump);
    if (drop) { visible("bolt", false); visible("strike", false); } else {
        const h = z.hit; if (!h && now >= z.next) { const l = z.rods.filter(q => q.a === 1 && q.want), near_ = l.filter(q => bodies().some(p => Math.hypot(p.at[0] - q.x, p.at[1] - z.y - q.y) < 90)); if (l.length > 7) { const q = near_.length && Math.random() < .5 ? pick(near_) : pick(l); z.hit = { q, at: now + 1.6 }; glide("strike", [q.x, z.y + q.y, 1], true); sound("charge", [q.x, z.y + q.y, 90]); } }
        if (h && !h.done && now >= h.at) {
            h.done = true; const q = h.q, at = [q.x, z.y + q.y, 0]; glide("bolt", [at[0], at[1], 196], true); sound("thunder", at); effect("spark", 6, [at[0], at[1], 130], 1); q.want = 0; q.back = now + 5 + Math.random() * 3;
            if (game.phase === "run") for (const p of active()) if (Math.hypot(p.at[0] - at[0], p.at[1] - at[1]) < 92 && p.at[2] > -40) { result(p, false, "LIGHTNING", "leave the circle", 1.4); hurt(p, 25); }
        }
        visible("strike", !!h && !h.done); if (h && !h.done) paint("strike", Math.sin(now * 22) > 0 ? [255, 70, 50] : [255, 220, 120]); visible("bolt", !!h?.done && now < h.at + .28 && Math.floor((now - h.at) * 24) % 3 !== 1); if (h?.done && now > h.at + .4) { z.hit = undefined; z.next = now + .7 + Math.random() * 1.4; }
    }
    for (const q of z.rods) { if (!q.want && now >= q.back) q.want = 1; rise(z, q, dt, drop, MAP.rod, .8, .3, 230); }
}
// the angel closes two wings right before the finish: 2.2 seconds shut, 4.2 open
const SWEEP = { kind: "gate", fell: false }, ARMS = [0, 1].map(k => ({ k, c: cover(SWEEP, "gate") })), shut = { a: 0, want: 0 };
function runSweep(dt) {
    const last = game.lane?.[4], y = MAP.sweep[0], open = !last || last.fell || last.sinkAt - now < 3 || now % 6.4 > 2.2, foot = [-MAP.w, y + MAP.sweep[1], MAP.w, y + MAP.sweep[2]]; let want = open ? 0 : 1; if (want && shut.a < 1 && bodies().some(p => within(foot, p.at[0], p.at[1], 20))) want = shut.a > .2 ? 0 : shut.a;
    const was = shut.a; shut.want = want; shut.a = clamp(was + clamp(want - was, -dt / .8, dt / .8), 0, 1); if (was === 0 && shut.a > 0 || was === 1 && shut.a < 1) sound("sweep", [0, y, 120]); const e = shut.a * shut.a * (3 - 2 * shut.a), on = shut.a === 1;
    for (const { k, c } of ARMS) { const s = k ? 1 : -1, turn = 76 * (1 - e) + 2 * (1 - e) * Math.sin(now * 1.6); glide(`sweep_${k}`, [s * MAP.w, y, MAP.arm], false, { pitch: s * turn, yaw: 0, roll: 0 }); setBox(c, on, 0, y, k ? [0, MAP.sweep[1], MAP.w, MAP.sweep[2], MAP.sweep[3]] : [-MAP.w, MAP.sweep[1], 0, MAP.sweep[2], MAP.sweep[3]]); solid(`sweep_${k}`, on ? [s * MAP.w, y, 0] : undefined); }
}
const RUN = { wings: runWings, clock: runClock, cols: runCols, river: runRiver, halos: runHalos, organ: runOrgan, storm: runStorm };
function runLane(dt) {
    if (!game.lane) return; const run = game.phase === "run";
    for (const z of game.lane) {
        if (run && z.sinkAt !== undefined && !z.fell) { const left = z.sinkAt - now; if (left < 3 && !z.told) { z.told = true; sound("crack", [0, z.y, 40]); hint(active().filter(p => Math.abs(p.at[1] - z.y) < MAP.zone / 2 + 20), "The floor under you falls, run!", 2.4); } if (left < 3) for (let j = 0; j < 4; j++) paint(`floor_${z.k}_${j}`, [255, 130 + 90 * Math.sin(now * 14), 90 + 60 * Math.sin(now * 14)]); if (left <= 0) { z.fell = now; sound("collapse", [0, z.y, 0]); for (const c of COVER) if (c.zone === z) c.on = false; } }
        let drop = 0; if (z.fell) { const t = now - z.fell; if (t > 4) { if (!z.down) { z.down = 1; putAway(z); for (let j = 0; j < 4; j++) visible(`floor_${z.k}_${j}`, false); } continue; } for (let j = 0; j < 4; j++) slab(z.k, j, Math.max(0, t - .22 * [0, 1, 2, 3][j])); drop = Math.min(-.01, -430 * Math.max(0, t - .2) ** 2); }
        RUN[z.kind](z, dt, drop);
    }
    runSweep(dt); game.jump = false; game.gateUp = clamp((game.gateUp ?? 0) + (game.phase === "count" ? 1 : -1) * dt / RISE, 0, 1); glide("gate", [0, 0, -MAP.gate * (1 - game.gateUp) ** 2]);
}
/** nobody can wait for ever: zone after zone falls into the clouds, the first one first. There and back needs its way back */
function planFall() { if (options.adv.collapse === "on" && !both()) game.lane.forEach((z, k) => z.sinkAt = now + seconds() * (.22 + .73 * (k + 1) / 5)); }
// ---------------------------------------------------------------- the light of the angel looks for runners. Whom it touches shines for two seconds, also through cover
function dark(p) { if (p.lit === undefined) return; p.lit = undefined; if (p.pawn?.IsValid()) safely("glow", () => p.pawn.Unglow()); }
function runBeam(dt) {
    const on = game.phase === "run" && options.adv.beam === "on"; visible("beam", on); visible("spot", on); for (const p of people.values()) if (p.lit !== undefined && (!on || now >= p.lit || p.safe || !still(p))) dark(p); if (!on) { game.beam = undefined; return; }
    const fresh = !game.beam, b = game.beam ??= { x: 0, y: -1200, to: [0, 0], until: 0 }, d = Math.hypot(b.to[0] - b.x, b.to[1] - b.y); if (d < 20 || now > b.until) { const l = active().filter(p => p.at[1] < MAP.l), t = l.length && Math.random() < .55 ? pick(l) : undefined; b.to = t ? [clamp(t.at[0] + random(-200, 200), -500, 500), clamp(t.at[1] + random(-250, 250), -1400, 1400)] : [random(-480, 480), random(-1350, 1350)]; b.until = now + 5; }
    else { const s = Math.min(d, 225 * dt); b.x += (b.to[0] - b.x) / d * s; b.y += (b.to[1] - b.y) / d * s; }
    const [hx, hy, hz] = MAP.halo, x = b.x - hx, y = b.y - hy; glide("spot", [b.x, b.y, 2], fresh); glide("beam", MAP.halo, fresh, { pitch: Math.atan2(hz, Math.hypot(x, y)) * 180 / Math.PI, yaw: Math.atan2(y, x) * 180 / Math.PI, roll: 0 });
    for (const p of active()) if (Math.hypot(p.at[0] - b.x, p.at[1] - b.y) < 125 && p.at[2] > -40) { if (p.lit === undefined) { result(p, false, "THE LIGHT FOUND YOU", "everybody sees you", 1.2); sound("seen", p.at); safely("glow", () => p.pawn.Glow({ r: 255, g: 190, b: 40 })); } p.lit = now + 2; }
}
// the cloud bank drifts over the lane, from one side to the other
function runBank(dt) {
    const fog = options.mods.has("fog"), on = game.phase === "run"; if (!on) { if (game.bank) { game.bank = undefined; } visible("bank", false); return; }
    if (!game.bank && now >= (game.bankAt ?? 0)) { const s = pick([-1, 1]); game.bank = { x: -s * 1300, y: random(-800, 900), s }; glide("bank", [game.bank.x, game.bank.y, 0], true); }
    const b = game.bank; visible("bank", !!b); if (!b) return; b.x += b.s * dt * (fog ? 90 : 170); if (Math.abs(b.x) > 1310) { game.bank = undefined; game.bankAt = fog ? now : options.adv.bank === "never" ? Infinity : now + (options.adv.bank === "often" ? random(3, 7) : random(12, 22)); return; } glide("bank", [b.x, b.y, 0]);
}

// ---------------------------------------------------------------- start, running, end
const guns = p => [CSGearSlot.RIFLE].map(s => p.pawn.FindWeaponBySlot(s)).filter(Boolean);
function arm(p) { p.old = guns(p).map(w => { const n = gunOf(w); p.pawn.DestroyWeapon(w); return n.startsWith("weapon_") ? n : "weapon_" + n; }).filter(n => n.length > 7); p.pawn.GiveNamedItem("weapon_" + game.gun, true); p.shots = 0; }
function disarm(p) { if (!p.armed) return; p.armed = false; if (!still(p)) return; for (const w of guns(p)) p.pawn.DestroyWeapon(w); for (const n of p.old ?? []) p.pawn.GiveNamedItem(n, true); p.old = undefined; }       // he gets back what he had
const isGuard = p => (p.real ?? p.team) === 3;        // in the hub everybody counts as a prisoner, p.real is his true team (João, 2026-12-28: no guard could ever shoot there)
let fireAt = 0; function friendlyFire(on) { if (on && now < fireAt) return; fireAt = now + 1; for (const [k, v] of Object.entries({ mp_friendlyfire: on, ff_damage_reduction_bullets: on ? 1 : .1, ff_damage_reduction_other: on ? 1 : .25 })) safely("rule " + k, () => Console.SetConvar(k, v)); }        // sniper and runner of the same team. Again every second: Arenas next door switches it off when a game ends there
const seat = i => MAP.seats[i % MAP.seats.length], place = (list, i) => [...list[i % list.length], 4];
function start(p) {
    if (running()) return hint(p, "Stop the game first"); const all = players.filter(q => q.alive && near(q)), one = single() && !all.some(q => !isGuard(q)), want = options.play.snipers, me = want === "who starts" && all.length > 1 && all.includes(p); let guards = one ? [] : me ? [p] : all.filter(isGuard), list = one ? all.filter(q => !q.bot) : all.filter(q => !guards.includes(q)); if (!one && !list.length && guards.length > 1) { list = guards.filter(q => q !== p); guards = [p]; } if (!list.length) return hint(p, "It needs a prisoner");        // only guards here: who starts shoots, the others run
    const n = want === "the angel" ? 0 : want === "all guards" ? 99 : me ? 1 : +want; game.snipers = [...guards.filter(q => q === p), ...mixed(guards.filter(q => q !== p))].filter(q => !q.bot).slice(0, Math.min(n, MAP.stands.length)); game.angel = !game.snipers.length; if (p.real !== undefined && !one) list = all.filter(q => !game.snipers.includes(q));        // the hub: every guard who does not shoot runs too
    forget("party"); game.list = mixed(list); game.runners = game.list.length; game.safe = []; game.dead = 0; game.shots = game.hits = 0; game.gun = GUNS[options.adv.gun] ?? pick(Object.values(GUNS)); game.phase = "count"; game.at = now + +options.adv.count; game.said = undefined; game.red = !light(); game.bank = undefined; game.bankAt = options.mods.has("fog") ? 0 : options.adv.bank === "never" ? Infinity : now + +options.adv.count + random(4, 12);
    const per = parseInt(options.play.bullets) || 0; game.bullets = per ? Math.max(3, Math.ceil(per * list.length / Math.max(1, game.snipers.length))) : Infinity; const lim = options.play.safe; game.limit = lim === "everybody" ? 999 : lim === "half" ? Math.ceil(list.length / 2) : +lim;
    for (const q of game.marks) { q.t = undefined; q.ready = 0; } newLane();
    game.list.forEach((q, i) => { q.safe = q.touched = q.gone = q.out = q.fallen = false; q.ai = undefined; q.start = place(MAP.starts, i); move(q, q.start, 270); q.pawn.DestroyWeapons(); q.pawn.GiveNamedItem("weapon_knife", true); q.pawn.SetMaxHealth(100); q.pawn.SetHealth(100); camera(q, options.mods.has("camera") && !q.bot ? 1 : 0); big(q, "HIDE AND RUN", both() ? "touch the angel and come back" : light() ? "stand behind cover when the light is red" : "run to the angel, stay behind the cover", 3); });
    game.snipers.forEach((q, i) => { q.armed = true; q.start = place(MAP.stands, i); q.start[2] += MAP.balcony; move(q, q.start, 90); q.shots = 0; big(q, "SNIPER", game.bullets === Infinity ? "stop the runners" : `${game.bullets} bullets, stop the runners`, 3); });
    all.forEach((q, i) => { if (!playing(q) && !game.snipers.includes(q) && q.at[2] < 100) move(q, seat(i).slice(0, 3), seat(i)[3]); }); sound("round");
}
/** asks CS2 itself: does an AWP get through the cover? One line in the console at every start, shots along the lane that would end at the balcony */
function askBullets() {
    const p = players[0]; if (!DEBUG || !p) return; const bad = {}, n = {}; for (const c of COVER) if (c.on) { const x = (c.box[0] + c.box[2]) / 2 + 22, y = c.box[1] - 60, l = Instance.TraceBullet({ start: V(...add(O, [x, y, 40])), end: V(...add(O, [x, 1700, 40])), shooter: p.pawn, damage: 115, rangeModifier: .99, penetration: 2.5 }) ?? []; n[c.kind] = (n[c.kind] ?? 0) + 1; if (!l.length || l.some(h => h.position.y - O[1] > c.box[3] + 6)) bad[c.kind] = (bad[c.kind] ?? 0) + 1; }
    Console.Log(`HIDERUN AWP through cover: ${Object.keys(n).map(k => `${k} ${bad[k] ?? 0}/${n[k]}`).join(", ")}`);
}
function begin() { later(.5, askBullets, "game"); game.phase = "run"; game.began = now; game.ends = now + seconds(); planFall(); for (const p of game.snipers) if (still(p)) arm(p); big(undefined, "RUN", "", .8); sound("go"); if (light()) { game.red = false; game.turn = now + random(25, 40) / 10; } }
function runGame() {
    const mixedTeams = running() && game.snipers.some(q => game.list.some(r => (r.real ?? r.team) === (q.real ?? q.team))); if (mixedTeams) { game.fire = true; friendlyFire(true); } else if (game.fire) { game.fire = false; friendlyFire(false); }
    if (game.phase === "count") {
        const left = Math.ceil(game.at - now); for (const p of game.list) if (still(p) && Math.hypot(p.at[0] - p.start[0], p.at[1] - p.start[1]) > 3) p.pawn.Teleport({ position: V(...add(O, p.start)), velocity: V(0, 0, 0) });
        if (left !== game.said) { game.said = left; if (left > 0 && left < 4) { big(undefined, String(left), "", .7); sound("beep"); } } if (now >= game.at) begin();
    } else if (game.phase === "run") {
        for (const p of game.list) if (!still(p) && !p.safe && !p.out) { p.out = true; game.dead++; }
        for (const p of active()) {
            if (p.at[1] < -MAP.l && Math.abs(p.at[0]) < MAP.w && p.at[2] < 100) { if (!both()) arrived(p); else if (!p.touched) { p.touched = true; result(p, true, "NOW BACK", "to the start line"); sound("safe", p.at); } }
            else if (both() && p.touched && p.at[1] > MAP.l + 34) arrived(p); if (game.phase !== "run") return;
        }
        for (const p of game.safe) if (still(p)) { const q = both() ? p.at[1] < MAP.l + 20 : p.at[1] > -MAP.l - 4; if (q) move(p, both() ? [p.at[0], MAP.l + 60, 4] : [p.at[0], -MAP.l - 40, 4]); }       // who is safe stays there, or he would stand in the way
        if (light() && now >= game.turn) turnLight(); if (!active().length) finish("nobody is left on the lane"); else if (now >= game.ends) finish("time over");
    }
}
/** green, yellow for .8 seconds, red. The snipers can hurt only when it is red */
function turnLight() { if (game.red) { game.red = false; game.yellow = false; game.turn = now + random(25, 45) / 10; sound("green"); } else if (!game.yellow) { game.yellow = true; game.turn = now + .8; sound("beep"); } else { game.yellow = false; game.red = true; game.turn = now + random(20, 38) / 10; sound("red"); } }
function arrived(p) { p.safe = true; game.safe.push(p); p.pawn.SetHealth(100); result(p, true, "SAFE", `place ${game.safe.length}`, 3); sound("safe", p.at); effect("spark", 6, add(p.at, [0, 0, 60]), 1); camera(p, 0); if (game.safe.length >= game.limit) finish(game.limit === 1 ? "only one can be safe" : `${game.limit} are safe, that was all`); }
function finish(why) {
    if (game.phase !== "run") return; const safe = game.safe.filter(still), late = active(), d = DAMAGES[options.adv.late], time = Math.round(now - game.began), n = game.runners;
    const line = `${options.play.mode}: ${game.safe.length} of ${n} safe, ${game.shots} shots, ${game.hits} hits, ${time} s`; game.log.unshift(line); game.log.length = Math.min(game.log.length, MAP.lines - 1); Console.Log(`HIDERUN ${line}, ${game.angel ? "angel" : game.snipers.length + " snipers"}, ${options.play.damage}, ${game.lane.map(z => z.kind).join(" ")}`);
    game.phase = "over"; for (const p of game.snipers) disarm(p); if (safe.length) celebrate(safe[0], `${game.safe.length} of ${n} are safe, ${why}`); else { big(undefined, "THE ANGEL WINS", why, 4); sound("win"); }
    for (const p of late) result(p, false, "NOT SAFE", why, 4); const winners = new Set(game.safe); later(5, () => { for (const p of late) if (still(p)) { if (d) hurt(p, d); } close(winners); });
}
/** both groups end in two different places: the safe ones where they are, the others at the other end */
function close(winners) {
    forget("game"); const list = game.list, snipers = game.snipers; game.phase = "off"; game.list = []; game.snipers = []; game.bank = undefined; game.showAt = now + 25; let i = 0;
    for (const p of list) if (p.pawn.IsValid()) { if (still(p)) { camera(p, 0); if (!winners?.has(p)) move(p, place(both() && winners ? MAP.ends : MAP.starts, i++), both() && winners ? 90 : 270); } p.safe = p.touched = p.out = false; p.ai = undefined; } for (const p of snipers) disarm(p); for (const p of players) if (!list.includes(p) && p.alive && Math.abs(p.at[0]) > MAP.w && Math.abs(p.at[1]) < MAP.l + 300) move(p, place(MAP.starts, i++), 270); newLane(); game.red = true; game.yellow = false; for (const p of people.values()) { dark(p); css(p, "run", "Off"); } lights([255, 236, 200], 1);
}
function stop() { if (running()) { close(); big(undefined, "STOPPED", "", 1.2); } }

// ---------------------------------------------------------------- shots. Only the snipers of this game, only on runners, never through cover
const damage = () => ({ 25: 25, 50: 50, deadly: 1000 })[options.play.damage], slotOf = x => { try { return x?.GetPlayerController?.()?.GetPlayerSlot?.(); } catch { return undefined; } };
Instance.OnGunFire(({ weapon }) => { const p = people.get(slotOf(weapon.GetOwner())); if (!p) return; if (game.phase !== "run" || !game.snipers.includes(p) || !gunOf(weapon).includes(game.gun)) return; game.shots++; p.shots++; if (p.shots >= game.bullets) later(.15, () => { if (still(p) && p.armed) { for (const w of guns(p)) p.pawn.DestroyWeapon(w); hint(p, "No bullets left", 4); } }); });
Instance.OnBulletImpact(({ weapon, position }) => {       // CS2 calls this for every hit of a bullet before the damage: did it go through cover first? An AWP shoots through marble
    if (game.phase !== "run") return; const p = people.get(slotOf(weapon.GetOwner())); if (!p) return; const x = position.x - O[0], y = position.y - O[1], z = position.z - O[2];
    if (COVER.some(q => q.on && within(q.box, x, y, 4) && z < q.box[4] + 4)) { const far = Math.hypot(x - p.at[0], y - p.at[1]), t = Instance.GetGameTime(); if (p.thru?.t !== t) p.thru = { t, far }; else p.thru.far = Math.min(p.thru.far, far); }       // kept by time: CS2 may tell about the shot itself before or after this
});
/** was there cover between them? Three looks: a hit on cover before him, the line where the shooter aims, and his whole body as the shooter sees it */
function behind(a, v) {
    const dist = Math.hypot(v.at[0] - a.at[0], v.at[1] - a.at[1]); if (a.thru?.t === Instance.GetGameTime() && a.thru.far < dist + 8) return true;
    const e = a.pawn.GetEyePosition(), q = a.pawn.GetEyeAngles(), eye = [e.x - O[0], e.y - O[1], e.z - O[2]], P = q.pitch * Math.PI / 180, Y = q.yaw * Math.PI / 180, far = Math.max(1, dist - 10) / Math.max(.05, Math.cos(P)); return blocked(eye, [eye[0] + Math.cos(P) * Math.cos(Y) * far, eye[1] + Math.cos(P) * Math.sin(Y) * far, eye[2] - Math.sin(P) * far], true) || bodyOf(v.at, v.pawn.IsDucked()).every(b => blocked(eye, b, true));
}
Instance.OnModifyPlayerDamage(e => {
    const v = people.get(slotOf(e.player)), a = people.get(slotOf(e.attacker)); if (!running()) return v && a && v !== a && (v.real ?? v.team) === (a.real ?? a.team) ? { abort: true } : undefined; if (!v || !a || v === a || !playing(v) && !playing(a)) return;
    if (playing(a) || game.phase !== "run" || v.safe || !game.snipers.includes(a) || e.weapon && !gunOf(e.weapon).includes(game.gun) || light() && !game.red || options.mods.has("heads") && e.hitGroup !== CSHitGroup.HEAD) return { abort: true };
    if (behind(a, v)) return { abort: true };
    game.hits++; result(a, true, "HIT", v.name, 1); return { damage: damage(), damageFlags: e.damageFlags | CSDamageFlags.IGNORE_ARMOR | CSDamageFlags.SUPPRESS_DAMAGE_MODIFICATION };
});
Instance.OnWeaponDrop(({ weapon, dropper }) => { const p = people.get(slotOf(dropper)); if (p?.armed && gunOf(weapon).includes(game.gun)) later(.1, () => { if (weapon.IsValid() && !weapon.GetOwner()) weapon.Remove(); }, "effect"); });
/** no guard: the angel shoots. It aims at one it can see for 1.2 seconds, a ring shows who. Behind cover or in a cloud it loses him */
function runAngel() {
    const on = game.phase === "run" && game.angel, act = on ? active() : [], n = on ? Math.min(4, 1 + Math.floor(act.length / 8)) : 0, may = !light() || game.red, look = p => p.at[1] < MAP.l && p.at[1] > -MAP.l && sees(MAP.angel, p.at, p.pawn.IsDucked());
    game.marks.forEach((m, i) => {
        if (i >= n || m.t && (!still(m.t) || m.t.safe || !look(m.t) || !may)) { if (m.t) m.ready = now + .4; m.t = undefined; }
        else if (m.t && now - m.since >= (m.t.lit ? LOCK * .6 : LOCK)) { const p = m.t; m.t = undefined; m.ready = now + 1.8; game.shots++; game.hits++; effect("spark", 6, add(p.at, [0, 0, 50]), 1); sound("hit", p.at); result(p, false, "THE ANGEL SAW YOU", "", 1.2); hurt(p, damage()); }
        else if (!m.t && now >= m.ready && may && game.shots < game.bullets && now > game.began + 1) { const list = act.filter(p => !game.marks.some(q => q.t === p) && look(p)); if (list.length) { m.t = pick(list); m.since = now; sound("aim", m.t.at); } }
        visible("mark_" + i, !!m.t); if (m.t) { glide("mark_" + i, [m.t.at[0], m.t.at[1], m.t.at[2] + 5]); paint("mark_" + i, [255, 200 * (1 - (now - m.since) / LOCK), 40]); }
    });
}

// ---------------------------------------------------------------- bots run from cover to cover, so that one person alone can try both sides
/** the next point on the way to `to`, around the first solid box in between */
function around(at, to) {
    const a = [at[0], at[1], 10], fat = (b, e) => [b[0] - e, b[1] - e, b[2] + e, b[3] + e, 99], c = COVER.filter(q => q.on && q.kind !== "gate" && cuts(fat(q.box, 17), a, [...to, 10])).sort((p, q) => Math.hypot(p.box[0] + p.box[2] - 2 * at[0], p.box[1] + p.box[3] - 2 * at[1]) - Math.hypot(q.box[0] + q.box[2] - 2 * at[0], q.box[1] + q.box[3] - 2 * at[1]))[0]; if (!c) return to;
    const b = fat(c.box, 24), way = [[b[0], b[1]], [b[0], b[3]], [b[2], b[1]], [b[2], b[3]]].filter(q => Math.abs(q[0]) < MAP.w - 17 && Math.hypot(q[0] - at[0], q[1] - at[1]) > 8), free = way.filter(q => !cuts(fat(c.box, 17), a, [...q, 10])), far = q => Math.hypot(q[0] - at[0], q[1] - at[1]) + Math.hypot(q[0] - to[0], q[1] - to[1]) + (cuts(fat(c.box, 17), [...q, 10], [...to, 10]) ? 400 : 0); return (free.length ? free : way).sort((p, q) => far(p) - far(q))[0] ?? to;
}
function runBots() {
    if (game.phase !== "run") return;
    for (const p of active()) if (p.bot && p.at[2] > -60) {
        const a = p.ai ??= { until: now + Math.random() * 2 }, s = p.touched ? -1 : 1, falls = c => c.zone.fell || c.zone.sinkAt - now < 4; if (p.touched && !a.back) { a.back = true; a.c = undefined; a.end = false; a.until = now; }
        if (!(light() && game.red && a.c?.on) && (a.c ? !a.c.on || falls(a.c) || now >= a.until : !a.end && now >= a.until)) {
            const l = COVER.filter(c => c.on && c.hide && !c.low && c !== a.c && !falls(c) && (p.at[1] - spotOf(c)[1]) * s > 70).map(c => [c, Math.hypot(p.at[0] - spotOf(c)[0], p.at[1] - spotOf(c)[1]) * (.8 + .4 * Math.random())]).sort((x, y) => x[1] - y[1]), last = s > 0 ? p.at[1] + MAP.l : MAP.l - p.at[1]; a.c = l[0] && l[0][1] < last + 60 ? l[0][0] : undefined; a.end = !a.c; a.until = Infinity; a.dx = random(-40, 40);
        }
        const v = p.pawn.GetAbsVelocity(); if (!a.c && !a.end) { p.pawn.Teleport({ velocity: V(0, 0, v.z) }); continue; } const w = a.c ? (a.c.box[2] - a.c.box[0]) / 2 - 20 : 0, goal = a.c ? [spotOf(a.c)[0] + clamp(a.dx, -w, w), spotOf(a.c)[1]] : [clamp(p.at[0], -540, 540), s > 0 ? -MAP.l - 60 : MAP.l + 70];
        const gate = MAP.sweep[0], wait = shut.a > 0 || shut.want, side = p.at[1] > gate ? 1 : -1; if (wait && Math.abs(p.at[1] - gate) > 24 && (goal[1] - gate) * side < 32) goal[1] = gate + 34 * side; const to = around(p.at, goal); if (wait && Math.abs(p.at[1] - gate) > 24 && (to[1] - gate) * side < 32) to[1] = gate + 34 * side; const x = to[0] - p.at[0], y = to[1] - p.at[1], d = Math.hypot(x, y); if (a.c && Math.hypot(goal[0] - p.at[0], goal[1] - p.at[1]) < 14) { if (a.until === Infinity) a.until = now + .4 + Math.random() * 1.8; p.pawn.Teleport({ velocity: V(a.c.v[0] + x * 6, a.c.v[1] + y * 6, v.z) }); continue; } const q = to === goal ? Math.min(SPEED, 40 + d * 12) : SPEED; p.pawn.Teleport({ velocity: V(x / (d || 1) * q, y / (d || 1) * q, v.z) });
    }
}

// ---------------------------------------------------------------- screens, light, people who are not in the game
function runLook() { const c = !running() || !light() ? running() ? [255, 90, 60] : [255, 214, 120] : game.red ? [255, 30, 40] : game.yellow ? [255, 190, 30] : [60, 255, 110]; paint("halo", c); paint("strip", c); const k = running() && light() ? c.join() : "no"; if (sent.live !== k) { sent.live = k; if (game.phase !== "over") lights(k === "no" ? [255, 236, 200] : blend(c, [255, 236, 200], .45), k === "no" ? 1 : 1.4); } }
function runScreens() {
    if (now < (game.screenAt ?? 0)) return; game.screenAt = now + .2; const run = game.phase === "run", left = Math.max(0, Math.ceil(run ? game.ends - now : game.phase === "count" ? seconds() : 0)), act = active().length;
    for (const p of players) if (near(p)) {
        css(p, "run", "Off", !running()); if (!running()) continue; const mine = playing(p), sniper = game.snipers.includes(p); say(p, "clock", String(left)); say(p, "left", `${act} running, ${game.safe.length} safe`);
        say(p, "own", sniper ? game.bullets === Infinity ? "unlimited bullets" : `${Math.max(0, game.bullets - p.shots)} bullets left` : !mine ? "you watch" : p.safe ? "you are safe" : p.touched ? "back to the start line" : "run to the angel");
        const l = !light() ? "" : game.red ? "Red" : game.yellow ? "Yellow" : "Green"; for (const n of ["Red", "Yellow", "Green"]) css(p, "lamp", n, n === l); say(p, "lamptext", l === "Red" ? "HIDE" : l === "Yellow" ? "CAREFUL" : l === "Green" ? "RUN" : game.angel ? "ANGEL" : game.gun === "awp" ? "AWP" : "SCOUT");
        css(p, "way", "Off", !mine); const w = p.safe ? 1 : clamp((MAP.l - p.at[1]) / (2 * MAP.l), 0, 1), q = p.touched && !p.safe ? 1 - w : w; for (let i = 0; i < MAP.bars; i++) css(p, "w" + i, "On", mine && q >= (i + 1) / MAP.bars - 1e-6);
    }
    const lines = running() ? [`${options.play.mode.toUpperCase()}   ${left}`, `${act} running`, `${game.safe.length} safe`, `${game.shots} shots, ${game.hits} hits`] : game.log.length ? ["LAST GAMES", ...game.log] : ["HIDE AND RUN", "run from cover to cover", "touch the angel and you are safe", "the floor falls behind you, do not wait", "guards: press E at the golden desk"];
    for (let i = 0; i < MAP.lines; i++) { const t = lines[i] ?? "", k = "line" + i; if (sent[k] !== t) { sent[k] = t; tell(`board_0_${i}`, "SetMessage", t); if (!i) tell("board_1_0", "SetMessage", t); } }
}
function runPlayers(dt) {
    if (game.phase === "run" && options.mods.has("moon")) for (const p of active()) moon(p, dt);
    for (const p of players) if (p.alive && near(p)) {
        if (p.at[2] < MAP.low && game.phase === "run" && playing(p) && !p.safe) { if (p.at[2] < -500 && !p.fallen) { p.fallen = true; result(p, false, "INTO THE CLOUDS", "the floor falls, zone after zone", 2); hurt(p, 1000); } continue; }        // he falls, and that was it
        if (p.at[2] < MAP.low) { move(p, isGuard(p) ? [0, -1870, MAP.balcony + 4] : place(MAP.starts, p.slot), isGuard(p) ? 90 : 270); continue; }
        if ((game.phase === "count" || game.phase === "run") && !playing(p) && !p.pawn.IsNoclipping() && Math.abs(p.at[0]) < MAP.w && Math.abs(p.at[1]) < MAP.l + 34 && p.at[2] < 150) { const s = seat(p.slot); move(p, s.slice(0, 3), s[3]); hint(p, "A game is running, you can watch from here"); }
    }
    if (!running() && now >= (game.showAt ?? 0)) { game.showAt = now + 25; if (!players.some(p => p.alive && Math.abs(p.at[0]) < MAP.w && Math.abs(p.at[1]) < MAP.l + 20)) newLane(); }       // nobody plays, nobody is there: a little show
}
const game_ = {
    near: p => Math.abs(p.at[0]) < 1000 && Math.abs(p.at[1]) < 2200 && Math.abs(p.at[2]) < 1000,
    help: ["Run from cover to cover to the angel. There you are safe.", "The snipers stand on the balcony. No bullet goes through marble.", "The light of the angel makes you shine. The floor falls behind you.", "Cover moves: walk with it. Columns shake before they fall, lightning shows a circle.", "Red light: they can only hurt you while the light is red.", "Guards shoot, prisoners run. Or let the one who presses START shoot. You get your own gun back after it."],
    about: () => `${options.play.mode === "classic" ? "One run to the angel." : both() ? "Touch the angel, then back to the start. The floor stays." : "Snipers can hurt only while the light is red."} ${options.play.snipers === "the angel" ? "The angel shoots by itself." : options.play.snipers === "who starts" ? "Who presses START shoots." : "No guard there: the angel shoots by itself."}`,
    locked: key => running() && ["mode", "snipers", "bullets", "safe", "time", "gun", "collapse"].includes(key), changed: key => { if (key === "fog" && game.phase === "run") game.bankAt = 0; }, start, stop,
    abort: () => { for (const p of people.values()) { p.armed = p.safe = p.touched = p.out = false; p.ai = p.old = undefined; } game.phase = "off"; game.list = []; game.snipers = []; game.bank = undefined; game.red = true; game.yellow = false; for (const p of people.values()) dark(p); game.gateUp = 0; game.showAt = now + 25; },
    tick: { game: runGame, bots: runBots, lane: runLane, bank: runBank, beam: runBeam, angel: runAngel, players: runPlayers, look: runLook, screens: runScreens }, reset: () => { for (const k of Object.keys(sent)) delete sent[k]; game.lane && game.phase !== "off" ? game.jump = true : newLane(); },
    spawned: p => { if (playing(p) && game.phase === "run" && !p.safe && !p.out) { p.out = true; game.dead++; } p.armed = p.safe = p.touched = false; p.ai = undefined; game.list = game.list.filter(q => q !== p); game.snipers = game.snipers.filter(q => q !== p); }, left: p => { p.gone = true; game.list = game.list.filter(q => q !== p); game.snipers = game.snipers.filter(q => q !== p); },
    tests: { cover: p => running() ? hint(p, "Only when no game runs") : newLane(), cloud: p => { if (game.phase === "run") { game.bank = undefined; game.bankAt = 0; } else hint(p, "Only in a game"); }, side: p => { const up = p.at[1] < -1500; move(p, up ? place(MAP.starts, 14) : [0, -1870, MAP.balcony + 4], up ? 270 : 90); }, safe: p => { if (game.phase === "run" && playing(p) && !p.safe) { if (both()) p.touched = true; move(p, both() ? place(MAP.starts, 5) : place(MAP.ends, 5)); } else hint(p, "Only as a runner"); } },
};
run();
