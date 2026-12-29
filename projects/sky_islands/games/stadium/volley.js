// ---------------------------------------------------------------- volley.js: volleyball. The script moves the ball itself, so the place where it lands is known at once
const slideTo = (name, at, jump) => { for (const e of named(name)) jump ? e.Teleport({ position: V(...add(O, at)) }) : e.Move({ position: V(...add(O, at)) }); }, keys = p => ({ use: useKey(p), left: p.pawn.WasInputJustPressed(CSInputs.ATTACK), right: p.pawn.WasInputJustPressed(CSInputs.ATTACK2) }), flat = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1]), sgn = side => side ? 1 : -1;
/* reach, high = how far and how high over the feet somebody plays the ball. early = the key may come a moment too early. jump = speed of a jump: 400 lifts the feet 100, almost to the top of the net (112). A jump of CS2 is 57 */
const VB = { g: 420, r: 15, x: MAP.court[0], y: MAP.court[1], net: MAP.court[2], reach: 84, high: 138, early: .3, over: 250, serve: 8, jump: 400, smashFrom: 115, dive: 250, rest: 2.5 }, vb = { state: "off", at: [0, 0, 40], v: [0, 0, 0], spin: 0, rally: 0, word: "POINT" };
/* the seraph: speed, how often it misses the lines, how often it sets and smashes, how hard, how often it lets a ball fall */
const TRAINER = { easy: [150, 60, 0, 0, .14], normal: [200, 25, .5, 700, .06], hard: [260, 0, .8, 900, .02] };
const fallTo = (z, vz, h) => { const q = vz * vz + 2 * VB.g * (z - h); return q < 0 ? undefined : (vz + Math.sqrt(q)) / VB.g; }, landing = () => { const t = fallTo(Math.max(vb.at[2], VB.r), vb.v[2], VB.r); return [vb.at[0] + vb.v[0] * t, vb.at[1] + vb.v[1] * t]; };
const clears = v => { const [x, , z] = vb.at, c = x * v[0] < 0 ? -x / v[0] : -1; return c < 0 || z + v[2] * c - VB.g * c * c / 2 > VB.net + VB.r + 4; };
/** a high ball to a place on the floor. `apex` = its highest point, never more */
function loft(to, apex) { const [x, y, z] = vb.at, vz = Math.sqrt(2 * VB.g * Math.max(20, apex - z)), t = fallTo(z, vz, VB.r); return [(to[0] - x) / t, (to[1] - y) / t, vz]; }
/** places in the other half in the direction [dx, dy], by their distance to the net */
const ray = (side, dx, dy) => { const s = sgn(side), k = dy / Math.max(.25, Math.abs(dx)); return d => [-s * d, vb.at[1] + k * (Math.abs(vb.at[0]) + d)]; };
/** over the net to the distance `want`. If that would touch the net, the nearest distance that works. The ball never goes higher because of the net (bug until 2026-12-28: aiming low near the net shot it into the sky) */
function lob(place, want, apex) {
    const s = Math.sign(vb.at[0]) || Math.sign(-place(100)[0]); if (Math.abs(vb.at[0]) < 24) vb.at[0] = s * 24;
    for (let a = apex; a <= apex + 60; a += 20) for (let k = 0; k < 60; k++) for (const d of [want + 15 * k, want - 15 * k]) if (d >= 45 && d <= 900) { const v = loft(place(d), a); if (clears(v)) return v; } return loft(place(want), apex + 60);
}
/** hard and almost straight, softer from far away. undefined = from here nothing gets over the net without going up */
function drive(place, want, speed) { const z = vb.at[2]; for (const soft of [1, .85, .7]) for (let d = want; d <= Math.max(want, 540); d += 15) { const to = place(d), t = flat(to, vb.at) / speed / soft, v = [(to[0] - vb.at[0]) / t, (to[1] - vb.at[1]) / t, (VB.r - z + VB.g * t * t / 2) / t]; if (v[2] < 145 && clears(v)) return v; } }
/** side = who plays the ball, kind = how: touch, over, smash, serve, block */
function played(side, p, v, name, kind = "touch") {
    if (vb.side === side) { if (++vb.touches > 3) { point(1 - side, "four touches"); return; } } else { vb.side = side; vb.touches = 1; } vb.by = p; vb.byAt = now; vb.state = "fly"; vb.v = v; vb.kind = kind; vb.land = landing(); sound(name, vb.at); if (p) { p.kickAt = now + .35; p.dive = undefined; }
    if (++vb.rally % 10 === 0) { sound("save", [0, 0, 200]); for (const q of men()) hint(q, `RALLY ${vb.rally}`, 1.2); }
}
const mayPlay = p => !(vb.by === p && vb.side === p.side && vb.touches > 0 && sideOf(p.side).length > 1), third = p => vb.side === p.side && vb.touches >= 2, inReach = p => flat(p.at, vb.at) <= VB.reach + VB.r - 15 && vb.at[2] <= p.at[2] + VB.high + VB.r - 15 && vb.at[0] * sgn(p.side) >= 0, high = p => (!grounded(p) || now < (p.airAt ?? -9) + .2) && vb.at[2] >= VB.smashFrom;        /* in the air, or landed a moment ago */
/** right under the ball: E sends it straight up. A click does too when he looks up at it. Not with the third touch, that one has to go over */
const under = p => flat(p.at, vb.at) < 36 && vb.at[2] > p.at[2] + 60 && !third(p), upward = (p, kind) => under(p) && (kind === "use" || !high(p) && p.pawn.GetEyeAngles().pitch < -55);
const straightUp = p => loft([sgn(p.side) * Math.max(40, Math.abs(vb.at[0])), vb.at[1]], Math.max(vb.at[2] + 40, clamp(270 - p.pawn.GetEyeAngles().pitch * 3, 240, 380)));
/** a smash right after his own touch is weak: 55 % at once, 100 % after a second. wait = seconds until he hits it, for the aim line */
const fresh = (p, wait = 0) => vb.by === p && vb.side === p.side ? clamp(.55 + .45 * (now + wait - vb.byAt), .55, 1) : 1;
/** where does he look? At the floor of his own half: { set: place }, a ball for a friend (or himself). At the other half: { place, depth }, an attack to that spot. Over the horizon: deep, and far up out of the court */
function target(p) {
    const s = sgn(p.side), l = aim(p), { pitch } = p.pawn.GetEyeAngles(), ahead = l.x * s < -.2, far = pitch > 1 ? (p.at[2] + 64) / Math.tan(pitch * Math.PI / 180) : 1e6, x = (p.at[0] + l.x * far) * s, air = high(p), own = !ahead || !air && x > 20;        /* a click in the air is a smash, wherever on the floor he looks. Only with his back to the net it is a set */
    if (own && !third(p)) { const d = pitch > 1 ? far : 250; return { set: [s * clamp(s * (p.at[0] + l.x * d), 60, VB.x - 25), clamp(p.at[1] + l.y * d, -VB.y + 25, VB.y - 25)] }; }
    if (!ahead) return { place: ray(p.side, 1, 0), depth: 330 }; const depth = pitch > 1 ? clamp(-x, 60, 560) : air ? 480 : 560 + clamp((-pitch - 10) * 8, 0, 200), d = (Math.abs(p.at[0]) + depth) / Math.abs(l.x); return { depth, place: ray(p.side, p.at[0] + l.x * d - vb.at[0], p.at[1] + l.y * d - vb.at[1]) };
}
/** what a left click does with the ball where it is now. Also for the aim line */
function attack(p, wait = 0) {
    if (upward(p, "left")) return { v: straightUp(p), kind: "touch" }; const t = target(p); if (t.set) return { v: loft(t.set, Math.max(320, vb.at[2] + 40)), kind: "touch", set: true };
    if (high(p)) { const v = drive(t.place, t.depth, (vb.at[2] > 200 ? 1200 : 1000) * power() * fresh(p, wait)) ?? drive(t.place, t.depth, 850); if (v) return { v, kind: "smash" }; } return { v: lob(t.place, t.depth, Math.max(VB.over, vb.at[2] + 30)), kind: "over" };
}
function strike(p, kind) {
    if (p.dive) { p.saves = (p.saves ?? 0) + 1; hint(p, "SAVED", 1); } const s = sgn(p.side), l = aim(p), { pitch } = p.pawn.GetEyeAngles();
    if (kind === "use") { if (upward(p, kind)) return played(p.side, p, straightUp(p), "touch"); const t = target(p); if (third(p)) return played(p.side, p, lob(t.place, 330, Math.max(VB.over, vb.at[2] + 30)), "kick", "over");
        const to = t.set ?? [s * clamp(s * (p.at[0] + l.x * 200), 70, VB.x - 40), clamp(p.at[1] + l.y * 200, -VB.y + 40, VB.y - 40)]; return played(p.side, p, loft(to, Math.max(vb.at[2] + 40, t.set ? 300 : clamp(270 - pitch * 3, 190, 380))), "touch"); }
    const a = attack(p); if (a.kind === "smash") effect("spark", 6, vb.at, .4); played(p.side, p, a.v, { smash: "smash", over: "kick", touch: "touch" }[a.kind], a.kind);
}
/** the ball falls on a head: it pops up and counts as a touch. The third touch goes over the net. In a team not twice in a row, then it falls through (João, 2026-12-28) */
function heads() {
    if (vb.v[2] > 0) return; for (const p of active()) { const dx = vb.at[0] - p.at[0], dy = vb.at[1] - p.at[1], over = vb.at[2] - VB.r - p.at[2]; if (over > 74 || over < 44 - Math.max(0, VB.r - 15) || Math.hypot(dx, dy) > 14 + VB.r * .6 || vb.at[0] * sgn(p.side) < 0 || now < (p.kickAt ?? 0) || !mayPlay(p) || vb.side === p.side && vb.touches > 2) continue;
        const v = p.pawn.GetAbsVelocity(), last = third(p) && target(p); vb.at[2] = p.at[2] + 74 + VB.r; played(p.side, p, last ? lob(last.place, last.depth, Math.max(VB.over, vb.at[2] + 30)) : [vb.v[0] * .15 + v.x * .5 + dx * 1.5, vb.v[1] * .15 + v.y * .5 + dy * 1.5, 370], "touch", last ? "over" : "touch"); p.kickAt = now + .15; return; }
}
const WORDS = { serve: "ACE", smash: "SMASH", block: "BLOCK" };
function point(side, why) { if (game.phase !== "play") return; vb.state = "dead"; vb.v = [0, 0, 0]; const by = vb.by?.side === side ? vb.by : undefined; vb.word = why === "on the floor" && vb.side === side && WORDS[vb.kind] || "POINT"; scored(side, by, by ? "" : why); }
const servers = [0, 0], server = () => { const l = sideOf(game.kick); return l[servers[game.kick] % Math.max(1, l.length)]; };
function moveBall(jump) { const n = Math.hypot(...vb.v); if (n > 1) { vb.spin = (vb.spin + n * .02) % 360; if (flat(vb.v, [0, 0]) > 5) vb.yaw = Math.atan2(vb.v[1], vb.v[0]) * 180 / Math.PI; } const o = { position: V(...add(O, vb.at)), angles: { pitch: vb.spin, yaw: vb.yaw ?? 0, roll: 0 } }; for (const e of named("volley")) jump ? e.Teleport(o) : e.Move(o); }
/** everybody jumps to the height of the net */
function runJumps() { for (const p of active()) { const g = grounded(p); if (!g) p.airAt = now; if (p.stood && !g && !p.dive && !options.mods.has("moon")) { const v = p.pawn.GetAbsVelocity(); if (v.z > 150 && v.z < VB.jump) p.pawn.Teleport({ velocity: V(v.x, v.y, VB.jump) }); } p.stood = g; if (p.dive && now > p.dive) p.dive = undefined; } }
/** the serve: in the air it is a hard one. ok = he looks over the net */
function serveShot(p, auto) {
    const s = sgn(game.kick), l = p && aim(p), ok = l && l.x * s < -.2 && !auto, pitch = ok ? p.pawn.GetEyeAngles().pitch : 0, place = ok ? ray(game.kick, l.x, l.y) : ray(game.kick, 1, (Math.random() - .5) * .3); if (p) vb.at = [p.at[0] + l.x * 20, p.at[1] + l.y * 20, p.at[2] + 100];
    const jump = ok && !grounded(p) && p.at[2] > 30 && drive(place, clamp(430 - pitch * 11, 200, 760), 900 * power()); return { ok, jump, v: jump || lob(place, clamp(350 - pitch * 11, 120, 760), VB.over + 15) };
}
/** the aim line: for the server, then for who is nearest to the place where the ball comes down, from the moment it flies to his side (João: it came almost too late). Alone also while the ball is away: only the end, where he looks. The ball itself is not changed */
function volleyAim() {
    if (!running()) return []; const at = [...vb.at]; let p, a, wait = 0, away = false; try {
        if (vb.state === "serve") { p = server(); if (p && mayAim(p)) { a = serveShot(p); if (!a.ok) return []; } }
        if (!a && vb.state === "fly") { let best = 450; for (const q of active()) if (mayAim(q) && mayPlay(q)) { const t = inReach(q) ? 0 : fallTo(at[2], vb.v[2], q.at[2] + 95), c = t === undefined ? undefined : t ? [at[0] + vb.v[0] * t, at[1] + vb.v[1] * t, q.at[2] + 95] : at, d = c && c[0] * sgn(q.side) >= 0 ? flat(q.at, c) : 1e9; if (d <= best) { best = d; p = q; wait = t; vb.at = [...c]; } } if (p) a = attack(p, wait); }
        if (!a) { p = game.alone ? active()[0] : undefined; if (!p || !mayAim(p) || p.at[0] * sgn(p.side) < 0) return []; away = true; const t = target(p); vb.at = [p.at[0], p.at[1], p.at[2] + 95]; a = t.set ? { v: loft(t.set, 320), kind: "touch" } : { v: lob(t.place, t.depth, VB.over), kind: "over" }; }
        const way = fly({ at: [...vb.at], v: [...a.v] }, (o, dt) => { o.v[2] -= VB.g * dt / 2; o.at = o.at.map((q, i) => q + o.v[i] * dt); o.v[2] -= VB.g * dt / 2; return o.at[2] <= VB.r; }); return [{ color: a.kind === "touch" ? GOLDEN : aimColor(p), r: VB.r - 1, way, away }];
    } finally { vb.at = at; }
}
/** the size of the ball for the eye and for the rules */
const SIZES = { normal: 1, big: 1.5, huge: 2.2, giant: 3 };
function ballSize() { const k = SIZES[options.adv.size]; VB.r = 15 * k; once("volleysize", k, () => { for (const e of named("volley")) safely("size", () => e.SetModelScale(1.35 * k)); }); }
function serving() {
    const p = server(), s = sgn(game.kick), auto = now > vb.until, l = p && aim(p); vb.v = [0, 0, 0]; if (p && game.phase === "play") { const wide = Math.abs(p.at[1]) > VB.y - 16, front = grounded(p) && p.at[0] * s < VB.x - 90; if (wide || front) { p.pawn.Teleport({ position: V(...add(O, [front ? s * (VB.x - 85) : p.at[0], clamp(p.at[1], -VB.y + 20, VB.y - 20), p.at[2] + (grounded(p) ? 1 : 0)])) }); hint(p, "Serve from the back line, between the side lines", 1.5); } }
    vb.at = p ? [p.at[0] + l.x * (32 + VB.r * 2) - l.y * VB.r * 2, p.at[1] + l.y * (32 + VB.r * 2) + l.x * VB.r * 2, p.at[2] + Math.max(48, VB.r + 4)] : [s * (VB.x - 40), vb.ty ?? 0, 130]; moveBall(); if (game.phase !== "play") return; vb.until ??= now + (p && !p.bot ? VB.serve : 1.5); const k = p && !p.bot && !p.menu && keys(p); if (!(k && (k.left || k.use) || now > vb.until)) return;
    vb.touches = vb.rally = 0; vb.side = undefined; const a = serveShot(p, auto); if (a.jump) effect("spark", 6, vb.at, .4); played(game.kick, p, a.v, a.jump ? "smash" : "kick", "serve"); vb.touches = 3; servers[game.kick]++;
}
/** who jumps at the net in front of a hard ball blocks it: in the middle it goes straight back down, with the fingertips it flies up on his own side */
function blocked() {
    if (Math.hypot(...vb.v) < 550) return; const side = vb.v[0] > 0 ? 1 : 0, s = sgn(side), p = sideOf(side).filter(q => !grounded(q) && q.at[2] > 25 && Math.abs(q.at[0]) < 95 && Math.abs(q.at[1] - vb.at[1]) < 54 && vb.at[2] > q.at[2] + 35 && vb.at[2] < q.at[2] + 150).sort((a, b) => Math.abs(a.at[1] - vb.at[1]) - Math.abs(b.at[1] - vb.at[1]))[0]; if (!p) return;
    const full = Math.abs(p.at[1] - vb.at[1]) < 30; vb.at[0] = (full ? -s : s) * (VB.r + 3); vb.v = full ? [-s * 330, vb.v[1] * .3, -140] : [s * 110, vb.v[1] * .25, 330]; vb.side = side; vb.touches = 0; vb.by = p; vb.byAt = now; vb.kind = "block"; vb.rally++; vb.land = landing(); p.kickAt = now + .35; p.blocks = (p.blocks ?? 0) + 1; sound("smash", vb.at); effect("spark", 6, vb.at, .4); hint(p, full ? "BLOCK" : "Touched, play it", 1); return true;
}
/** a dive to the falling ball would save it: E then goes to the place where it lands */
const rested = p => now >= (p.dove ?? -99) + VB.rest;
function canDive(p) { if (!grounded(p) || !rested(p) || vb.state !== "fly" || vb.land[0] * sgn(p.side) < 0 || vb.v[2] > 0 || !mayPlay(p)) return false; const d = flat(p.at, vb.land), t = fallTo(vb.at[2], vb.v[2], VB.r); return d > VB.reach * .8 && d < VB.dive && t < .7 && t > .05; }
/** the ball comes into reach in a moment: E is a pass that was pressed a little early, not a dive */
const soon = p => { if (vb.state !== "fly" || !mayPlay(p)) return false; for (let t = 0; t <= VB.early; t += .05) { const q = [vb.at[0] + vb.v[0] * t, vb.at[1] + vb.v[1] * t, vb.at[2] + vb.v[2] * t - VB.g * t * t / 2]; if (q[0] * sgn(p.side) >= 0 && flat(p.at, q) <= VB.reach && q[2] <= p.at[2] + VB.high) return true; } return false; };
/** at any moment, then VB.rest seconds of waiting. To the ball if that saves it, else where he runs, else where he looks */
function dive(p) {
    let x, y, n = 520; if (canDive(p)) { const d = flat(p.at, vb.land), t = fallTo(vb.at[2], vb.v[2], VB.r); x = (vb.land[0] - p.at[0]) / d; y = (vb.land[1] - p.at[1]) / d; n = clamp((d - 30) / Math.max(t - .06, .05), 320, 640); } else { const v = p.pawn.GetAbsVelocity(), m = Math.hypot(v.x, v.y), l = aim(p); [x, y] = m > 40 ? [v.x / m, v.y / m] : [l.x, l.y]; }
    p.dove = now; p.dive = now + .7; p.want = { kind: "use", until: now + .7 }; p.pawn.Teleport({ velocity: V(x * n, y * n, 160) }); sound("catch", p.at);
}
function runDives() { if (!["play", "goal"].includes(game.phase)) return; for (const p of active()) if (!p.bot && !p.menu && useKey(p) && grounded(p) && rested(p) && !(vb.state === "serve" && server() === p) && !(vb.state === "fly" && inReach(p)) && !soon(p)) dive(p); }
/** the word under the crosshair: what can I do now? */
function advice(p) {
    if (vb.state === "serve") return server() === p && game.phase === "play" ? "CLICK: SERVE" : ""; if (vb.state !== "fly" || game.phase !== "play" || !mayPlay(p)) return ""; if (inReach(p) && now > (p.kickAt ?? 0)) { const set = upward(p, "left") || target(p).set, click = set ? "CLICK: SET" : high(p) ? "CLICK: SMASH" : "CLICK: OVER"; return high(p) && !set || third(p) ? click : `${under(p) ? "E: STRAIGHT UP" : "E: PASS"}   ${click}`; } if (canDive(p)) return "E: DIVE";
    if (grounded(p) && vb.side === p.side && vb.touches && vb.v[2] < 120 && vb.at[2] > 215) { const t = fallTo(vb.at[2], vb.v[2], 205); if (t > .2 && t < .55 && flat(p.at, [vb.at[0] + vb.v[0] * t, vb.at[1] + vb.v[1] * t]) < VB.reach) return "JUMP"; } return "";
}
const advise = on => { for (const p of players) if (!p.bot && (on || p.advice)) { const t = on && playing(p) && still(p) && !p.menu ? advice(p) || (rested(p) ? "" : `dive in ${Math.ceil(p.dove + VB.rest - now)}`) : ""; if (t !== p.advice) { p.advice = t; if (t) say(p, "hittext", t); css(p, "hitbox", "Off", !t); } } };
function runVolley(dt) {
    ballSize(); const on = running(); visible("ring", vb.state === "fly" && on); advise(on); if (!on) return; runJumps(); runDives(); if (game.alone) runTrainer(dt); if (vb.state === "serve") return serving();
    if (vb.state !== "fly" || game.phase !== "play") return; const x0 = vb.at[0]; vb.v[2] -= VB.g * dt / 2; vb.at = vb.at.map((q, i) => q + vb.v[i] * dt); vb.v[2] -= VB.g * dt / 2;
    if (Math.hypot(...vb.v) > 800 && now > (vb.trail ?? 0)) { vb.trail = now + .06; effect("spark", 6, vb.at, .3); }
    if (x0 * vb.at[0] <= 0 && x0 !== 0 && !blocked() && vb.at[2] < VB.net + VB.r && Math.abs(vb.at[1]) < VB.y + 20) { vb.at[0] = Math.sign(x0) * (VB.r + 2); vb.v = [vb.v[0] * -.12, vb.v[1] * .3, Math.min(vb.v[2], 0)]; vb.land = landing(); sound("catch", vb.at); }
    for (const [i, edge] of [[0, MAP.x], [1, MAP.y]]) if (Math.abs(vb.at[i]) > edge - VB.r) { vb.at[i] = Math.sign(vb.at[i]) * (edge - VB.r); vb.v[i] *= -.5; vb.land = landing(); }
    moveBall(); const ok = Math.abs(vb.land[0]) < VB.x + VB.r && Math.abs(vb.land[1]) < VB.y + VB.r; slideTo("ring", [vb.land[0], vb.land[1], 1.2]); paint("ring", ok ? TEAM[vb.land[0] < 0 ? 0 : 1] : [255, 255, 255]);
    for (const p of active()) if (!p.bot && !p.menu) {
        const k = keys(p); if ((k.use || k.left) && !(k.use && p.dove === now)) p.want = { kind: k.use ? "use" : "left", until: now + VB.early }; const w = p.want; if (!w || now > w.until || now < (p.kickAt ?? 0) || !inReach(p)) continue; if (!mayPlay(p)) { if (now > vb.byAt + .6) hint(p, "Not twice in a row, let somebody else play it", 1.5); continue; }
        if (vb.by && vb.by.side === p.side && now < vb.byAt + .2) continue; p.want = undefined; strike(p, w.kind); if (vb.state !== "fly") return;
    }
    heads(); if (vb.at[2] <= VB.r + .5) { sound("bounce", vb.at); const s = vb.at[0] < 0 ? 0 : 1, inside = Math.abs(vb.at[0]) < VB.x + VB.r && Math.abs(vb.at[1]) < VB.y + VB.r; inside ? point(1 - s, "on the floor") : point(1 - (vb.side ?? s), "out"); }
}
/** alone: the seraph plays the other side. It flies to the ball, not faster than its skill. From "normal" on it also sets the ball to itself, rises and smashes */
function runTrainer(dt) {
    const [speed, miss, often, hard, sleepy] = TRAINER[options.adv.skill], t = vb.trainer ??= [320, 0, 0], mine = vb.state === "fly" && vb.land[0] > 0, out = mine && (Math.abs(vb.land[0]) > VB.x + VB.r || Math.abs(vb.land[1]) > VB.y + VB.r), attack = mine && vb.side === 1 && vb.touches === 1 && vb.kind === "touch", level = attack ? 205 : 100, when = mine ? fallTo(vb.at[2], vb.v[2], level) : undefined, to = !mine || out ? [320, 0] : when === undefined ? vb.land : [vb.at[0] + vb.v[0] * when, vb.at[1] + vb.v[1] * when];
    const d = flat(to, t), k = Math.min(1, speed * dt / Math.max(d, .01)); t[0] = Math.max(60, t[0] + (to[0] - t[0]) * k); t[1] += (to[1] - t[1]) * k; t[2] += clamp((attack && when < .6 ? 95 : 0) - t[2], -260 * dt, 260 * dt); vb.ty = t[1]; visible("seraph_1", true); slideTo("seraph_1", [t[0], t[1], 2 + t[2] + 4 * Math.sin(now * 2)]);
    if (!(mine && !out && vb.at[0] > 0 && vb.v[2] < 0 && vb.at[2] < level && flat(vb.at, t) < 62 && game.phase === "play") || t.missed === vb.byAt) return; const w = VB.x + miss, man = active()[0]; if (Math.random() < sleepy) { t.missed = vb.byAt; return; }
    if (!attack && Math.random() < often) { vb.side = undefined; return played(1, undefined, loft([120 + Math.random() * 60, clamp(t[1] * .6, -200, 200)], 345), "touch"); }
    if (attack) { const y = (man && man.at[1] > 0 ? -1 : 1) * (40 + Math.random() * (VB.y - 90 + miss)), x = 230 + Math.random() * 300, v = drive(ray(1, -(vb.at[0] + x), y - vb.at[1]), x, hard); if (v) { effect("spark", 6, vb.at, .4); return played(1, undefined, v, "smash", "smash"); } }
    vb.side = undefined; played(1, undefined, lob(q => [-q, (Math.random() * 2 - 1) * (VB.y - 40 + miss)], 90 + Math.random() * (w - 130), 270), "touch", "over");
}
sports.volleyball = {
    name: "VOLLEYBALL", aims: volleyAim, get goal() { return vb.word; }, pause: 1.7, keeps: true, run: runVolley, begin: () => { servers[0] = servers[1] = 0; vb.trainer = undefined; for (const p of active()) p.stood = false; }, text: () => vb.state === "serve" ? `serve: ${game.alone && game.kick ? "seraph" : scorer(server())}` : vb.state === "fly" && vb.side !== undefined && vb.touches < 4 ? `${SIDES[vb.side]}: ${vb.kind === "serve" ? "serve" : vb.touches ? `touch ${vb.touches} of 3` : "block"}${vb.rally > 3 ? `   rally ${vb.rally}` : ""}` : "",
    spots: (side, n) => { const s = sgn(side), out = [], cols = Math.max(2, Math.ceil(n / 5)); for (let i = 0; i < n; i++) { const c = i % cols, row = Math.floor(i / cols), rows = Math.ceil(n / cols), inRow = Math.min(cols, n - row * cols); out.push([s * (n < 3 ? 330 : 130 + 400 * c / Math.max(1, cols - 1) * (inRow > 1 ? 1 : .5)), (row - (rows - 1) / 2) * Math.min(150, 520 / rows), 4]); } return out; },
    place: () => { vb.state = "serve"; vb.until = undefined; vb.by = vb.side = undefined; vb.touches = vb.rally = 0; vb.land = [0, 0]; const p = server(); if (p) { p.start = [sgn(game.kick) * (VB.x - 30), 0, 4]; move(p, p.start, game.kick ? 180 : 0); if (!p.bot) hint(p, "You serve: LEFT CLICK. Jump first for a hard serve", 4); } for (const q of active()) q.want = q.dive = undefined; },
    drop: () => { vb.state = "off"; vb.v = [0, 0, 0]; vb.at = [-200, 0, VB.r]; visible("volley", true); visible("ring", false); moveBall(true); visible("seraph_1", false); }, off: () => { visible("volley", false); visible("ring", false); }, toMe: p => { if (vb.state === "fly") { vb.at = [p.at[0], p.at[1], 200]; vb.v = [0, 0, 0]; vb.land = landing(); vb.side = undefined; vb.touches = 0; vb.by = undefined; } },
    help: ["Stand on the ring: the ball lands there. Three touches, nobody twice in a row.", "E: pass, right under the ball straight up. Look up = higher. E also dives, at any moment. The head plays the ball too.", "LEFT CLICK: look at the floor of the others = attack there, at your own floor = set it there.", "Jump, then LEFT CLICK at the high ball: smash. Right after your own touch it is weak.", "Jump at the net in front of a smash: block. Jump before a serve: hard serve.", "To play: walk into the waiting room. The golden desk starts it."],
};
