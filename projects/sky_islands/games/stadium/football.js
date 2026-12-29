// ---------------------------------------------------------------- football.js: a ball with the physics of the game, kicks by the script. Numbers and feeling: Electric Revamp (João played it).
// Run into the ball: dribble      Crouch and touch: stop it      E: up      Left click: shot      Right click: long ball      Jump into a high ball: header      A or D while shooting: curve
const KICK = { reach: 90, dribble: 1.2, least: 140, up: 400, shot: 950, far: 560, high: 520, head: 700, volley: 1.25, curve: 650, bend: 1.1, wait: .35, waitUp: .28, throw: 780 }, BALL = 11.1, HOME = [0, 0, BALL + .2], POWER = { weak: .75, normal: 1, strong: 1.25 };
const balls = [0, 1].map(i => ({ i, on: false })), engine = b => named("ball_" + b.i)[0], used = () => balls.filter(b => b.on), power = () => POWER[options.adv.power];
const seraphs = [0, 1].map(s => ({ s, y: 0, seen: [] })), withSeraph = s => { const k = options.adv.keeper; return k === "seraph" || k === "auto" && sideOf(s).length <= 3; };
const SKILL = { easy: [60, .36], normal: [80, .28], hard: [115, .22] };       // how fast the seraph flies, and how late it sees the ball. Measured with the real ball (ball_test.py seraph)
function putBall(b, at, on = true) { b.on = on; b.spin = b.held = undefined; b.glide = false; b.at = [...at]; b.v = [0, 0, 0]; const e = engine(b); e?.Teleport({ position: V(...add(O, at)), angles: { pitch: 0, yaw: 90, roll: 0 }, velocity: V(0, 0, 0), angularVelocity: V(0, 0, 0) }); tell("ball_" + b.i, on ? "EnableMotion" : "DisableMotion"); if (on) tell("ball_" + b.i, "Wake"); }
const parked = b => [300 * b.i - 150, 0, -400];        // under the ground, standing still
function hit(b, p, v, name = "kick") { b.glide = name === "kick"; b.last = p; b.lastAt = now; b.v = v; engine(b)?.Teleport({ velocity: V(...v) }); if (name) sound(name, b.at); }
function aim(p) { const { pitch, yaw } = p.pawn.GetEyeAngles(), y = yaw * Math.PI / 180; return { x: Math.cos(y), y: Math.sin(y), up: Math.max(0, -Math.sin(pitch * Math.PI / 180)) }; }
/** the ball he can kick: near enough and roughly in front of him */
function reachable(p, reach = KICK.reach) {
    let best, d0 = reach; const look = aim(p); for (const b of used()) { if (b.held) continue; const dx = b.at[0] - p.at[0], dy = b.at[1] - p.at[1], d = Math.hypot(dx, dy); if (d > d0 || b.at[2] < p.at[2] - 20 || b.at[2] > p.at[2] + 110 || d > 40 && (dx * look.x + dy * look.y) / d < .2) continue; best = b; d0 = d; } return best;
}
const ready = (p, wait = KICK.wait) => { if (now < (p.kickAt ?? 0)) return false; p.kickAt = now + wait; p.dribbleAt = now + .25; return true; };
/** speed and curve of a shot. Also for the aim line */
function shotOf(p, b, far) {
    const look = aim(p), k = power() * (b.at[2] > 40 ? KICK.volley : 1), forward = (far ? KICK.far : KICK.shot) * k, up = far ? KICK.high : KICK.shot * power() * (.12 + .7 * look.up), side = options.adv.curve === "on" ? (p.pawn.IsInputPressed(CSInputs.LEFT) ? 1 : 0) - (p.pawn.IsInputPressed(CSInputs.RIGHT) ? 1 : 0) : 0;
    const begin = -side * .22, x = look.x - look.y * begin, y = look.y + look.x * begin, n = Math.hypot(x, y); return { v: [x / n * forward, y / n * forward, up], spin: side ? { x: -look.y * side * KICK.curve, y: look.x * side * KICK.curve, until: now + KICK.bend } : undefined };        /* begins a little to the other side, then bends back */
}
const thrown = p => { const l = aim(p); return [l.x * KICK.throw, l.y * KICK.throw, 120 + 500 * l.up]; };
/** the way of a shot by simple rules: gravity 800, bounces, rolls. The real ball flies with the physics of CS2, so far away it is only nearly right */
function ballWay(at, v, spin) {
    let t = 0, walls = 0; return fly({ at: [...at], v: [...v] }, (o, dt) => {
        t += dt; if (spin && t < KICK.bend && !walls) { o.v[0] += spin.x * dt; o.v[1] += spin.y * dt; } o.v[2] -= 800 * dt; o.v = o.v.map(q => q * (1 - .15 * dt)); o.at = o.at.map((q, i) => q + o.v[i] * dt);
        if (o.at[2] < BALL) { o.at[2] = BALL; if (o.v[2] < -110) { o.v = [o.v[0] * .94, o.v[1] * .94, -o.v[2] * SPRING.floor]; } else { const n = Math.hypot(o.v[0], o.v[1]), k = Math.max(0, n - (n * GLIDE.slow + GLIDE.stop) * dt) / (n || 1); o.v = [o.v[0] * k, o.v[1] * k, 0]; if (n < 90) return true; } }
        const [x, y, z] = o.at, mouth = Math.abs(y) < MAP.mouth - BALL && z < MAP.bar - BALL; if (Math.abs(x) > MAP.x - BALL) { if (mouth) return Math.abs(x) > MAP.x + BALL; if (Math.abs(x) > MAP.x + BALL) return true; o.at[0] = Math.sign(x) * (MAP.x - BALL); o.v[0] *= -SPRING.wall; walls++; } if (Math.abs(y) > MAP.y - BALL) { o.at[1] = Math.sign(y) * (MAP.y - BALL); o.v[1] *= -SPRING.wall; walls++; }
        const c = Math.abs(x) + Math.abs(y) - (MAP.x + MAP.y - MAP.cut - BALL * 1.42); if (c > 0 && !mouth) walls = 9; return walls > (ringOnly() ? 0 : 1); });
}
function footballAim() {
    if (penalties()) return []; const men = (running() ? active() : players.filter(p => p.alive && near(p) && onField(p))).filter(mayAim);
    return used().map(b => { if (b.held) { const p = b.held; return mayAim(p) ? { color: aimColor(p), r: BALL - 1, way: ballWay([p.at[0], p.at[1], p.at[2] + 88], thrown(p)) } : undefined; } const p = men.filter(q => now >= (q.kickAt ?? 0) && reachable(q) === b).sort((q, w) => Math.hypot(q.at[0] - b.at[0], q.at[1] - b.at[1]) - Math.hypot(w.at[0] - b.at[0], w.at[1] - b.at[1]))[0]; if (!p) return; const q = shotOf(p, b); return { color: aimColor(p), r: BALL - 1, way: ballWay(b.at, q.v, q.spin) }; });
}
function shoot(p, far) {
    const mine = balls.find(b => b.held === p); if (mine) { const l = aim(p); letGo(mine); p.kickAt = now + KICK.wait; return hit(mine, p, far ? [l.x * 700, l.y * 700, 420] : thrown(p)); }
    const b = reachable(p); if (!b || !ready(p)) return; const q = shotOf(p, b, far); hit(b, p, q.v); b.spin = q.spin;
}
const inArea = p => { const s = p.side ? 1 : -1; return s * p.at[0] > MAP.x - MAP.area[0] && Math.abs(p.at[1]) < MAP.area[1]; };
const mayCatch = p => !running() ? false : penalties() ? game.pen?.keeper === p : inArea(p) && options.adv.keeper !== "none" && !withSeraph(p.side);
function pop(p) {
    if (balls.some(b => b.held === p)) return; const b = reachable(p, penalties() ? 75 : KICK.reach); if (!b || !ready(p, KICK.waitUp)) return; if (mayCatch(p)) return grab(b, p); if (penalties()) return;
    const v = p.pawn.GetAbsVelocity(), look = aim(p); b.spin = undefined; hit(b, p, [v.x * .9 + look.x * 60, v.y * .9 + look.y * 60, KICK.up]);
}
/** a goalkeeper holds the ball over his head for 5 seconds at most, and only in his own area */
function grab(b, p) { const fast = Math.hypot(...b.v) > 300 && b.last?.side !== p.side; b.held = p; b.heldUntil = now + 5; b.spin = undefined; b.last = p; b.lastAt = now; sound("catch", p.at); if (fast) saved(p); hint(p, "LEFT CLICK: throw   RIGHT CLICK: long ball", 3); }
function letGo(b) { const p = b.held; b.held = undefined; if (p) { const l = aim(p); b.at = [p.at[0] + l.x * 10, p.at[1] + l.y * 10, p.at[2] + 88]; engine(b)?.Teleport({ position: V(...add(O, b.at)), velocity: V(0, 0, 0) }); p.dribbleAt = now + .5; } }
function saved(p) { if (p) p.saves++; sound("save", p?.at ?? [0, 0, 80]); if (now > (game.saveAt ?? 0)) { game.saveAt = now + 2; big(undefined, "SAVED", p ? scorer(p) : "by the seraph", 1); } }
function touch(b, p) {
    if (b.held) return false; const dx = b.at[0] - p.at[0], dy = b.at[1] - p.at[1], d = Math.hypot(dx, dy); if (d > 40 || b.at[2] < p.at[2] - 16 || b.at[2] > p.at[2] + 95) return false;
    if (!grounded(p) && b.at[2] > p.at[2] + 45) { if (options.adv.header !== "on" || !ready(p)) return false; const l = aim(p), h = KICK.head * power(); b.spin = undefined; hit(b, p, [l.x * h, l.y * h, h * (.1 + .6 * l.up)]); return true; }
    if (p.pawn.IsDucking?.() || p.pawn.IsDucked()) { if (Math.hypot(b.v[0], b.v[1]) > 30 && b.at[2] < p.at[2] + 50) { b.spin = undefined; hit(b, p, [b.v[0] * .1, b.v[1] * .1, Math.min(b.v[2], 0)], ""); } return true; }
    if (now < (p.dribbleAt ?? 0)) return false; const v = p.pawn.GetAbsVelocity(), speed = Math.hypot(v.x, v.y); if (speed < 20 || v.x * dx + v.y * dy <= 0 || b.at[2] > p.at[2] + 40) return false;
    const q = Math.max(d, 1), x = .75 * v.x / speed + .25 * dx / q, y = .75 * v.y / speed + .25 * dy / q, n = Math.hypot(x, y) || 1, k = Math.max(KICK.least, speed * KICK.dribble); b.spin = undefined; hit(b, p, [x / n * k, y / n * k, 15], now > (b.softAt ?? 0) ? "touch" : ""); if (now > (b.softAt ?? 0)) b.softAt = now + .3; p.dribbleAt = now + .1; return true;
}
/** in which goal is the ball: 0 = the goal of red, 1 = of blue */
const inGoal = b => Math.abs(b.at[0]) > MAP.x + BALL && Math.abs(b.at[1]) < MAP.mouth && b.at[2] < MAP.bar ? b.at[0] < 0 ? 0 : 1 : -1;
/** the glass ends at 240. Over it, and when the engine lost the ball, the script is the wall */
function keepIn(b) {
    const [x, y, z] = b.at, v = [...b.v], pocket = Math.abs(y) < MAP.mouth + 12 && z < MAP.bar + 12 && Math.abs(x) < MAP.x + MAP.deep + 20;
    if (z < -30 || !pocket && Math.abs(x) > MAP.x + 34 || Math.abs(y) > MAP.y + 34 || Math.abs(x) > MAP.x + 160) { const at = [clamp(x, -MAP.x + 60, MAP.x - 60), clamp(y, -MAP.y + 60, MAP.y - 60), Math.max(BALL + 1, z)]; engine(b)?.Teleport({ position: V(...add(O, at)), velocity: V(-v[0] * .3, -v[1] * .3, 0) }); b.at = at; b.v = [-v[0] * .3, -v[1] * .3, 0]; b.spin = undefined; return; }
    if (z < MAP.glass - 14) return; let turned = false; for (const [k, edge] of [[0, MAP.x], [1, MAP.y]]) if (Math.abs(b.at[k]) > edge - BALL - 2 && b.at[k] * v[k] > 0) { v[k] *= -.6; turned = true; } const c = Math.abs(x) + Math.abs(y) - (MAP.x + MAP.y - MAP.cut - 16);
    if (!turned && c > 0) { const sx = Math.sign(x), sy = Math.sign(y), out = (v[0] * sx + v[1] * sy) / 2; if (out > 0) { v[0] -= sx * out * 1.6; v[1] -= sy * out * 1.6; turned = true; } } if (turned) { b.spin = undefined; b.v = v; engine(b)?.Teleport({ velocity: V(...v) }); sound("bounce", b.at); }
}
function runSeraphs(dt) {
    for (const k of seraphs) {
        const s = k.s ? 1 : -1, on = running() && (penalties() ? k.s === 1 && !!game.pen && !game.pen.keeper && options.adv.keeper !== "none" : sport.seraph?.(k.s)); if (sport === sports.volleyball) continue; visible("seraph_" + k.s, on); if (!on) { k.y = 0; k.seen = []; continue; }
        const [fast, late] = SKILL[options.adv.skill], x = s * (MAP.x - 30), free = (sport.loose?.() ?? []).sort((a, b) => Math.abs(a.at[0] - x) - Math.abs(b.at[0] - x)), b = free[0]; if (b) k.seen.push({ t: now, at: [...b.at], v: [...b.v] }); while (k.seen.length > 1 && k.seen[1].t <= now - late) k.seen.shift();
        const q = k.seen[0]; let want = 0; if (q) { const t = q.v[0] * s > 80 ? (x - q.at[0]) / q.v[0] : 9; want = t > 0 && t < 2.5 ? q.at[1] + q.v[1] * t : q.at[1] * .3; } want = clamp(want, -MAP.mouth + 40, MAP.mouth - 40); k.y += clamp(want - k.y, -fast * dt, fast * dt);
        const at = [x, k.y, 2 + 4 * Math.sin(now * 2 + k.s)]; for (const e of named("seraph_" + k.s)) e.Move({ position: V(...add(O, at)) });
        for (const c of free) { const near = s * c.at[0]; if (near > MAP.x - 60 && near < MAP.x + 4 && c.v[0] * s > 0 && Math.abs(c.at[1] - k.y) < 50 && c.at[2] < 112 && now > (c.blockAt ?? 0)) { const hard = Math.hypot(...c.v) > 300; c.blockAt = now + .25; sport.push(c, [-c.v[0] * .45 - s * 60, c.v[1] * .5 + (c.at[1] - k.y) * 6, c.at[2] < 6 ? 0 : Math.abs(c.v[2]) * .4 + 80]); sound("bounce", c.at); if (hard) { saved(); if (game.pen) game.pen.saved = true; } } }
    }
}
/** CS2 has no surface that bounces: a ball from 200 high stays on the ground, a shot stops at the glass (measured, ball_test.py). So the script gives the speed back when something changed it. was = the speed one tick ago */
const GLIDE = { slow: .35, stop: 25 }, SPRING = { floor: .55, wall: .6, bouncy: 1.02 };       // and a kicked ball rolls on instead of stopping after 500 units
function bounce(b, was) {
    const [x, y, zz] = b.at, d = [0, 1, 2].map(k => b.v[k] - was[k]), size = Math.hypot(...d), c = Math.SQRT1_2, sx = Math.sign(x), sy = Math.sign(y), close = BALL + 10; if (size < 110) return false;
    const mouth = Math.abs(y) < MAP.mouth + 24 && zz < MAP.bar + 24, tries = [];        // where is something to bounce from? Not from the change of speed alone: on grass that is mostly friction, and looks like a slope
    if (zz < BALL + 8) tries.push([0, 0, 1]); if (Math.abs(y) > MAP.y - close) tries.push([0, -sy, 0]); if (Math.abs(x) > MAP.x - close && !mouth) tries.push([-sx, 0, 0]); if (Math.abs(x) + Math.abs(y) > MAP.x + MAP.y - MAP.cut - close * 1.5) tries.push([-sx * c, -sy * c, 0]);
    if (Math.abs(x) > MAP.x - close - 8 && mouth && (Math.abs(y) > MAP.mouth - close || zz > MAP.bar - close)) tries.push(d.map(q => q / size));        // post and bar are round enough: here the change of speed is the direction
    let n, into = 110; for (const t of tries) { const k = -(was[0] * t[0] + was[1] * t[1] + was[2] * t[2]); if (k > into && d[0] * t[0] + d[1] * t[1] + d[2] * t[2] > k * .5) { n = t; into = k; } } if (!n) return false;
    const e = n[2] > .9 ? SPRING.floor : options.mods.has("bouncy") ? SPRING.bouncy : SPRING.wall, keep = n[2] > .9 ? .94 : 1; b.v = was.map((q, i) => (q + (1 + e) * into * n[i]) * (i < 2 ? keep : 1)); if (now > (b.loudAt ?? 0)) { b.loudAt = now + .12; sound("bounce", b.at); } return true;
}
function runBalls(dt) {
    const free = ["play", "goal"].includes(game.phase) || game.phase === "pens" && !!game.pen;
    for (const b of balls) {
        const e = engine(b); if (!e) continue; if (!b.on) { visible("spot_" + b.i, false); continue; } const p = e.GetAbsOrigin(), v = e.GetAbsVelocity(), was = b.v ?? [0, 0, 0]; b.at = [p.x - O[0], p.y - O[1], p.z - O[2]]; b.v = [v.x, v.y, v.z];
        if (b.held) { const q = b.held; if (!still(q) || !playing(q) || now > b.heldUntil || !penalties() && !inArea(q)) { letGo(b); } else { const w = q.pawn.GetAbsVelocity(); b.at = [q.at[0] + w.x * dt, q.at[1] + w.y * dt, q.at[2] + 88]; b.v = [0, 0, 0]; e.Move({ position: V(...add(O, b.at)), velocity: V(w.x, w.y, w.z) }); } }
        else {
            const flip = Math.abs(b.at[0]) < MAP.x + BALL && bounce(b, was), n = Math.hypot(b.v[0], b.v[1]), s = Math.hypot(was[0], was[1]); let set = flip;
            if (b.glide && !flip && b.at[2] < BALL + 4) { const want = s - (s * GLIDE.slow + GLIDE.stop) * dt; if (n < 60 || s < 130 || Math.abs(b.at[0]) > MAP.x) b.glide = false; else if (n < want && n > s * .3) { b.v[0] *= want / n; b.v[1] *= want / n; set = true; } }
            if (b.spin) { if (now >= b.spin.until || flip) b.spin = undefined; else { b.v = [b.v[0] + b.spin.x * dt, b.v[1] + b.spin.y * dt, b.v[2]]; set = true; } }
            if (set) e.Move({ velocity: V(...b.v) }); keepIn(b);
        }
        const high = b.at[2] > 50 && b.at[2] < 900 && !b.held; visible("spot_" + b.i, high); if (high) for (const q of named("spot_" + b.i)) q.Move({ position: V(...add(O, [b.at[0], b.at[1], 0])) });
    }
    if (!running()) { for (const b of used()) if (inGoal(b) >= 0 && !b.back) { b.back = true; sound("goal", b.at); later(2, () => { b.back = false; if (!running()) putBall(b, HOME); }); } } else if (!free) return;
    const men = running() ? active() : players.filter(p => p.alive && near(p) && onField(p));        // no game: everybody may kick the ball around
    for (const p of men) if (!p.bot) { if (p.menu) continue; if (useKey(p)) pop(p); if (mayKick(p)) { if (p.pawn.WasInputJustPressed(CSInputs.ATTACK)) shoot(p, false); else if (p.pawn.WasInputJustPressed(CSInputs.ATTACK2)) shoot(p, true); } }
    if (game.phase === "play") for (const b of used()) { const g = inGoal(b); if (g >= 0) { scored(1 - g, b.last); break; } }
    if (!running() || !penalties()) for (const b of used()) { const l = men.filter(p => Math.hypot(b.at[0] - p.at[0], b.at[1] - p.at[1]) <= 40).sort((p, q) => Math.hypot(b.at[0] - p.at[0], b.at[1] - p.at[1]) - Math.hypot(b.at[0] - q.at[0], b.at[1] - q.at[1])); for (const p of l) if (touch(b, p)) break; }
    if (game.phase === "pens") runPens();
}

// ---------------------------------------------------------------- penalties: all on the east goal, red and blue in turns. Five each, then one each until somebody leads
const mayKick = p => !running() || !penalties() || game.pen && (game.pen.shooter === p && !game.pen.kicked && game.phase === "pens" || balls.some(b => b.held === p));
const benches = () => { const l = active(); l.forEach((p, i) => { p.bench = [150 - 60 * Math.floor(i / 12), (i % 12 - 5.5) * 70, 4]; }); };
function nextPen() {
    const t = game.shots.length, a = game.shots.filter(x => x.side === 0), b = game.shots.filter(x => x.side === 1), n = [a.length, b.length], left = n.map(x => Math.max(0, 5 - x)), [x, y] = game.score;
    if (game.alone ? t >= 5 : n[0] >= 5 && n[0] === n[1] ? x !== y || n[0] >= 12 : n[0] <= 5 && n[1] <= 5 && (x > y + left[1] || y > x + left[0])) return later(.6, finish);
    const side = game.alone ? 0 : (t + game.kick) % 2, mine = sideOf(side), other = sideOf(1 - side); if (!mine.length) return; const round = n[side], shooter = mine[round % mine.length], human = options.adv.keeper === "players" || options.adv.keeper === "auto", keeper = human && other.length ? other[(round + 1) % other.length] : undefined;
    benches(); for (const p of active()) if (p !== shooter && p !== keeper) move(p, p.bench, 0); shooter.start = [MAP.x - MAP.spot - 70, 0, 4]; move(shooter, shooter.start, 0); if (keeper) { keeper.start = [MAP.x - 22, 0, 4]; move(keeper, keeper.start, 180); }
    seraphs[1].y = 0; seraphs[1].seen = []; putBall(balls[0], [MAP.x - MAP.spot, 0, BALL + .2]); balls[0].last = undefined; game.pen = { side, shooter, keeper, until: now + 10, kicked: 0, done: false }; big(shooter, "YOUR SHOT", "left click", 1.6); if (keeper) big(keeper, "YOU ARE THE KEEPER", "E: catch the ball", 1.6); for (const p of who()) if (p !== shooter && p !== keeper) big(p, SIDES[side], scorer(shooter), 1.2); sound("whistle");
}
function endPen(goal, text) {
    const q = game.pen; if (q.done) return; q.done = true; game.shots.push({ side: q.side, goal }); if (goal) { game.score[q.side]++; if (q.shooter) q.shooter.goals++; light(TEAM[q.side], 2.2); sound("goal", [MAP.x, 0, 100]); effect("confetti", 6, [MAP.x - 60, 0, 170], 3); big(undefined, "GOAL!", scorer(q.shooter), 1.6); } else { big(undefined, text, "", 1.4); sound("save", [MAP.x, 0, 100]); }
    later(2, () => { light(WHITE, 1); for (const b of balls) if (b.held) letGo(b); nextPen(); });
}
function runPens() {
    const q = game.pen, b = balls[0]; if (!q || q.done) return; if (!still(q.shooter) && !q.kicked) return endPen(false, "NO SHOT"); if (!q.kicked && b.last === q.shooter) { q.kicked = now; }
    for (const p of active()) if (p !== q.shooter && p !== q.keeper) { if (p.bench && Math.hypot(p.at[0] - p.bench[0], p.at[1] - p.bench[1]) > 60) move(p, p.bench); } else if (p === q.shooter ? Math.abs(p.at[0] - q.shooter.start[0]) > 200 || Math.abs(p.at[1]) > 200 : p.at[0] < MAP.x - (q.kicked ? 140 : 44) || Math.abs(p.at[1]) > MAP.mouth + 20) move(p, p.start, p === q.shooter ? 0 : 180);
    if (inGoal(b) === 1) return endPen(true); if (b.held) return endPen(false, "SAVED"); if (!q.kicked) { if (now > q.until) endPen(false, "TOO LATE"); return; } const t = now - q.kicked; if (t > 3.5 || t > .5 && (Math.hypot(...b.v) < 25 || b.at[0] < MAP.x - MAP.spot - 60 || b.v[0] < -40)) endPen(false, q.saved ? "SAVED" : "MISSED");
}
const marks = p => { for (const s of [0, 1]) { const l = game.shots.filter(x => x.side === s); say(p, "pens" + s, l.slice(-7).map(x => x.goal ? "O" : "X").join(" ") || "-"); } };

sports.football = {
    aims: footballAim,
    name: "FOOTBALL", seraph: withSeraph, loose: () => used().filter(b => !b.held), push: (b, v) => { b.v = v; b.spin = undefined; b.glide = false; engine(b)?.Teleport({ velocity: V(...v) }); }, run: runBalls, toMe: (p, l) => putBall(balls[0], [p.at[0] + l.x * 60, p.at[1] + l.y * 60, BALL + 1]), left: p => { for (const b of balls) if (b.held === p) letGo(b); }, off: () => balls.forEach(b => { putBall(b, parked(b), false); visible("spot_" + b.i, false); }),
    help: ["Run into the ball to take it with you. Crouch: stop it.", "LEFT CLICK: shot, look up for a high one. RIGHT CLICK: long ball.", "E: the ball goes up. Jump into a high ball: header.", "Hold A or D while you shoot: the ball flies a curve.", "Goalkeeper: in your own area E catches the ball.", "To play: walk into the waiting room. The golden desk starts it."],
    begin: () => { game.shots = []; game.extra = false; for (const b of balls) { b.last = undefined; putBall(b, parked(b), false); } if (penalties()) { benches(); for (const p of active()) { p.start = p.bench; move(p, p.bench, 0); } } }, pens: () => { game.phase = "pens"; nextPen(); }, marks,
    place: () => { const two = options.mods.has("two") && !penalties(); balls.forEach((b, i) => { b.last = undefined; i && !two ? putBall(b, parked(b), false) : putBall(b, two ? [0, i ? 220 : -220, HOME[2]] : HOME); }); }, drop: () => balls.forEach(b => { b.last = undefined; putBall(b, b.i ? parked(b) : HOME, !b.i); }), text: () => "",
};
