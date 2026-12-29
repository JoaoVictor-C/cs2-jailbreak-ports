// Jump rope: everybody stands on a narrow bridge, one giant rope turns around it. It gets faster and does tricks: back, stop, two ropes, high (duck), and the bridge falls apart. Places come from build_rope.py.
import { Instance, Console, Entities, CSInputs, CSDamageTypes, CSDamageFlags, CustomCameraMode, CSMoveType } from "cs_script/point_script";

const GAME = "rope", MAP = /*MAPDATA*/{};
const DEBUG = true;             // tab TEST, bots, dead players come back
const O = [0, 0, 0];            // middle of the bridge. The final map moves it
const PLAY = [["mode", "Mode", ["last one", "colors", "teams"]], ["speed", "Speed", ["easy", "normal", "hard", "insane"], "normal"], ["lives", "Lives", ["1", "2", "3", "5"], "3"], ["tricks", "Tricks", ["none", "some", "many"], "some"], ["safe", "How many can be safe", ["1", "3", "5", "half"]], ["damage", "Losers: damage", ["none", "25", "50", "deadly"]]];
const ADV = [["faster", "Gets faster", ["on", "off"]], ["back", "Turns back", ["on", "off"]], ["stop", "Stops on top", ["on", "off"]], ["double", "Two ropes", ["on", "off"]], ["high", "High rope (duck)", ["on", "off"]], ["floor", "Bridge falls", ["on", "off"]], ["count", "Countdown", ["4", "6"]], ["push", "A hit pushes", ["off", "on"]]];
const MODS = [["ghost", "GHOST ROPE", "you see it only when it comes down"], ["camera", "FROM BEHIND", "everybody sees himself"], ["mirror", "SURPRISE", "it can turn back at any time"], ["one", "ALL FOR ONE", "teams: a hit costs everybody in the team a life"]];
const SETTINGS_EXTRA = { sv_staminajumpcost: 0, sv_staminalandcost: 0 };
/*INCLUDE ../core.js*/
/*INCLUDE ../survive.js*/
Object.assign(SETTINGS, SETTINGS_EXTRA);
// seconds for one turn: at the start, and the fastest it can get. A jump lasts .75 s, so nothing may pass faster than AIR
const SPEEDS = { easy: [2.4, 1.35], normal: [2, 1.1], hard: [1.65, .98], insane: [1.3, .9] }, AIR = .88, NAMES = ["RED", "BLUE", "GREEN", "GOLD"], TINTS = [[255, 60, 70], [60, 130, 255], [60, 220, 100], [255, 205, 60]];
const DUCK = [190, 90, 255], TWO = [90, 220, 255], BACK = [255, 140, 40];
Object.assign(game, { ropes: 1, turn: .5, dir: 1, behind: 0, lift: 0, goal: 0, period: 2, passes: 0, tricks: 0, slabs: [], paint: [] }); const colors = () => options.play.mode === "colors";

// ---------------------------------------------------------------- the rope. turn = full turns, .0 = at the floor, .5 = on top. y = to the side, z = up. lift = the whole rope is higher
const place = (turn, lift) => { const a = turn * 2 * Math.PI; return [MAP.radius * Math.sin(a), MAP.axis + lift - MAP.radius * Math.cos(a)]; };
const upper = turn => { const f = turn - Math.floor(turn); return f > .3 && f < .7; };
/** does the rope touch him on its way from a to b? Small steps, a slim body and 4 units off the feet: when it looks like a jump over it, it is one */
function touched(p, a, b, lift) {
    if (Math.abs(p.at[0]) > MAP.long + 20) return false; const steps = Math.max(1, Math.ceil(Math.abs(b - a) * 180)), high = p.pawn.IsDucked() ? 50 : 68;
    for (let i = 1; i <= steps; i++) { const [y, z] = place(a + (b - a) * i / steps, lift); if (Math.abs(p.at[1] - y) < 12 + MAP.thick && z + MAP.thick > p.at[2] + 4 && z - MAP.thick < p.at[2] + high) return true; } return false;
}
/** the second rope waits on top until the first one is half a turn ahead. behind = how far it is behind */
const turnOf = (r, turn = game.turn, behind = game.behind) => r ? turn - game.dir * behind : turn;
function drawRope(jump) {
    for (let k = 0; k < 2; k++) {
        const on = k < game.ropes, t = turnOf(k), name = "rope_" + k, f = t - Math.floor(t), hidden = options.mods.has("ghost") && game.phase === "run" && (game.dir > 0 ? f < .72 && f > .06 : f > .28 && f < .94); visible(name, on && !hidden); if (!on) continue;
        const o = { position: V(...add(O, [0, 0, MAP.axis + game.lift])), angles: { pitch: 0, yaw: 0, roll: t * 360 % 360 } }; for (const e of named(name)) jump ? e.Teleport(o) : e.Move(o); paint(name, game.color ?? WHITE);
    }
    const o = { position: V(...add(O, [0, 0, MAP.axis + game.lift])) }; if (sent.hubs !== game.lift) { sent.hubs = game.lift; for (const e of named("hubs")) jump ? e.Teleport(o) : e.Move(o); }
}
/** where a trick may begin: the first rope is on top */
const onTop = (a, b) => Math.floor(a - .5) !== Math.floor(b - .5);
const allowedTricks = () => ["back", "stop", "double", "high"].filter(k => options.adv[k] === "on");
function trick(kind) {
    const slow = game.period; game.trick = kind; game.tricks++; const done = (after, last = 0) => later(after, () => { if (game.trick === kind) { game.leave = true; game.leaveAt = now + last; } });
    if (kind === "back") { hold(.75, BACK, "BACK"); game.dir *= -1; game.leave = true; }
    if (kind === "stop") { hold(random(7, 18) / 10, WHITE, "WAIT ..."); game.leave = true; }
    if (kind === "double") { hold(1.1, TWO, "TWO ROPES"); game.ropes = 2; game.behind = 0; game.leave = false; done(Math.max(6, slow * 5)); }
    if (kind === "high") { hold(1.5, DUCK, "DUCK!"); game.goal = MAP.high; game.leave = false; done(Math.max(3.4, slow * random(2, 3))); }
}
function hold(seconds, color, text) { game.holdUntil = now + seconds; game.color = color; sound("trick"); big(undefined, text, "", Math.min(1.1, seconds)); }
function endTrick() {        // only while it is on top, so nobody is under it
    const kind = game.trick; game.trick = undefined; game.leave = false; game.color = undefined; if (kind === "high") { game.goal = 0; hold(1.1, WHITE, "JUMP!"); } if (kind === "double") { game.ropes = 1; hold(.7, WHITE, "ONE ROPE"); game.color = undefined; } if (kind === "high") game.color = undefined;
    game.next = game.passes + (options.play.tricks === "many" ? random(1, 3) : random(4, 7));
}
/** seconds for one turn right now. Two ropes pass twice in one turn */
const wanted = () => { const [slow, fast] = SPEEDS[options.play.speed], t = options.adv.faster === "on" ? slow + (fast - slow) * Math.min(1, game.passes / 45) : slow; return game.ropes === 2 ? Math.max(2 * AIR, t * 1.7) : game.goal ? Math.max(t, 1.25) : t; };
function runRope(dt) {
    if (game.phase !== "run") { if (game.phase === "off") { game.turn += dt * .12; game.lift = Math.max(0, game.lift - 60 * dt); } else { game.turn = .5; } drawRope(); return; }        // nobody plays: it turns slowly and never hurts
    if (game.goal !== game.lift) game.lift += clamp(game.goal - game.lift, -90 * dt, 90 * dt); if (now < game.holdUntil) { drawRope(); return; }
    game.period = wanted(); const was = game.turn, next = was + game.dir * dt / game.period; game.turn = next; const old = game.behind; if (game.ropes === 2) game.behind = Math.min(.5, old + Math.abs(next - was)); const from = r => turnOf(r, was, old), to = r => turnOf(r), passed = r => Math.floor(from(r)) !== Math.floor(to(r));
    if (options.mods.has("mirror") && !game.trick && !game.turned && upper(next) && Math.random() < dt * .12) { game.turned = true; hold(.6, BACK, "BACK"); game.dir *= -1; later(.6, () => game.color = undefined); }
    for (const p of active()) if (canHit(p)) for (let r = 0; r < game.ropes; r++) if (touched(p, from(r), to(r), game.lift)) { struck(p, "the rope got you"); if (options.adv.push === "on" && still(p) && !p.out) p.pawn.Teleport({ velocity: V(0, game.dir * 150, 220) }); break; }
    for (let r = 0; r < game.ropes; r++) if (passed(r)) { game.passes++; game.turned = false; sound("whip", [0, 0, 20]); for (const p of active()) if (canHit(p)) p.score++; }
    if (onTop(was, next)) {
        if (game.trick) { if (game.leave && now >= (game.leaveAt ?? 0)) { game.turn = Math.round(next - .5) + .5; endTrick(); } }
        else if (options.play.tricks !== "none" && game.passes >= game.next) { const l = allowedTricks().filter(k => k !== game.last); const k = pick(l.length ? l : allowedTricks()); if (k) { game.last = k; game.turn = Math.round(next - .5) + .5; trick(k); } }
    }
    drawRope();
}

// ---------------------------------------------------------------- the bridge: slabs fall in the order from the ends to the middle. Colors: everybody has to stand on the color that is called
const backOnBridge = () => [MAP.slabs[pick(MAP.slabs.map((x, i) => i).filter(i => !game.slabs[i]?.gone && !game.slabs[i]?.warn))] + random(-20, 20), 0, 4];
const alive_ = () => MAP.slabs.map((x, i) => i).filter(i => !game.slabs[i]?.gone);
const slabAt = p => { const i = Math.floor((p.at[0] + MAP.long) / MAP.slab); return i >= 0 && i < MAP.slabs.length ? i : -1; };
function runFloor(dt) {
    if (game.phase === "run" && options.adv.floor === "on" && !colors() && now > game.fallAt) {
        const l = alive_().filter(i => !game.slabs[i]?.warn), room = Math.max(2, Math.ceil(active().length / 5)); if (l.length > room) { const i = game.fallLeft ? l[0] : l[l.length - 1]; game.fallLeft = !game.fallLeft; game.slabs[i] = { warn: now + 3 }; sound("crack", [MAP.slabs[i], 0, 0]); } game.fallAt = now + Math.max(7, 15 - game.passes / 6);
    }
    for (let i = 0; i < MAP.slabs.length; i++) {
        const s = game.slabs[i]; let z = 0; if (s?.warn && !s.gone) { z = Math.sin(now * 40) * 1.2 - 1.2; if (now > s.warn) { s.gone = now; sound("fall", [MAP.slabs[i], 0, 0]); } } if (s?.gone) z = -Math.min(900, 420 * (now - s.gone) ** 2);
        once("z" + i, z, () => { for (const e of named("slab_" + i)) e.Move({ position: V(...add(O, [MAP.slabs[i], 0, z])) }); }); visible("slab_" + i, z > -890); visible("glow_" + i, z > -890);
        paint("glow_" + i, s?.warn ? Math.sin(now * 12) > 0 ? [255, 60, 40] : [90, 20, 20] : colors() && running() ? TINTS[game.paint[i]] : [255, 235, 190]); once("g" + i, z, () => { for (const e of named("glow_" + i)) e.Move({ position: V(...add(O, [MAP.slabs[i], 0, z])) }); });
    }
}
function runColors() {
    if (!colors() || game.phase !== "run" || now < game.callAt) return;
    if (game.call === undefined) { game.call = pick([0, 1, 2, 3].filter(c => c !== game.lastCall)); game.lastCall = game.call; const t = { easy: 6, normal: 5, hard: 4.2, insane: 3.5 }[options.play.speed]; game.callAt = now + Math.max(3.2, t - game.passes / 40); game.callEnd = game.callAt; big(undefined, NAMES[game.call], "go to this color", 1.2); lights(TINTS[game.call], 1.6); sound("call"); return; }
    for (const p of active()) if (canHit(p) && game.paint[slabAt(p)] !== game.call) struck(p, `not on ${NAMES[game.call].toLowerCase()}`); sound("check"); lights(WHITE, 1); game.call = undefined; game.callAt = now + 2.5; if (++game.calls % 3 === 0) { game.paint = newPaint(); }
}
const newPaint = () => { const out = []; for (let i = 0; i < MAP.slabs.length; i += 4) out.push(...mixed([0, 1, 2, 3])); return out.slice(0, MAP.slabs.length); };

// ---------------------------------------------------------------- game
const rules = {
    name: "JUMP ROPE", first: "jump over the rope", go: "JUMP", about: () => colors() ? "Jump, and stand on the right color in time." : "The last one on the bridge wins.",
    places: n => game.list.map((q, i) => [n === 1 ? 0 : -MAP.long + 50 + (2 * MAP.long - 100) * i / (n - 1), 0, 4]),
    begin: () => Object.assign(game, { turn: .5, dir: Math.random() < .5 ? 1 : -1, ropes: 1, behind: 0, lift: 0, goal: 0, passes: 0, tricks: 0, trick: undefined, last: undefined, leave: false, leaveAt: 0, color: undefined, next: random(4, 6), holdUntil: 0, slabs: [], paint: newPaint(), call: undefined, lastCall: undefined, callAt: 0, calls: 0, fallLeft: true }),
    run: () => { game.fallAt = now + 16; game.callAt = now + 4; }, close: () => { game.slabs = []; game.ropes = 1; game.goal = 0; game.trick = game.color = game.call = undefined; }, report: () => `${game.passes} jumps`, won: p => `${p?.score ?? 0} jumps`, own: p => `${p.score} jumps`, pace: () => (60 / (game.period ?? 2) * game.ropes).toFixed(0),
    screen: p => { css(p, "call", "Off", game.call === undefined); if (game.call !== undefined) { say(p, "calltext", `${NAMES[game.call]}  ${Math.max(0, game.callEnd - now).toFixed(1)}`); NAMES.forEach((n, i) => css(p, "call", n, i === game.call)); } },
};
/** bots of the test: they jump a little before the rope comes, and make mistakes */
function runBots() {
    if (game.phase !== "run") return; for (const p of active()) if (p.bot) {
        if (game.goal) continue; const speed = game.dir / game.period; for (let r = 0; r < game.ropes; r++) { const t = turnOf(r), f = t - Math.floor(t), left = (game.dir > 0 ? 1 - f : f) / Math.abs(speed); if (now >= game.holdUntil && left < .36 && left > .3 && grounded(p) && now > (p.botAt ?? 0)) { p.botAt = now + .5; if (Math.random() > .06) p.pawn.Teleport({ velocity: V(0, 0, 301) }); } }
    }
}

const game_ = survive({
    near: p => Math.abs(p.at[0]) < 1100 && Math.abs(p.at[1]) < 1100 && Math.abs(p.at[2]) < 1200,
    help: ["Jump over the rope. Who has no lives left is out.", "WHITE rope: jump. VIOLET rope: it comes high, duck.", "On top it can stop, turn back or become two ropes.", "Red slabs of the bridge fall. Walk to the middle.", "Colors: jump, and stand on the color that is called.", "To play: walk into the waiting room. The golden desk starts it."],
    reset: () => { forgetSent(); drawRope(true); },
    tick: { game: runGame, bots: runBots, rope: runRope, floor: runFloor, colors: runColors, players: () => runBorders(p => p.at[2] < MAP.low || Math.abs(p.at[1]) > MAP.edge, p => Math.abs(p.at[1]) < MAP.wide + 60 && Math.abs(p.at[0]) < MAP.long + 60 && p.at[2] > -60, backOnBridge), screens: runScreens },
    tests: Object.fromEntries([...["back", "stop", "double", "high"].map(k => [k, p => { if (game.phase === "run") { game.next = 0; game.passes = Math.max(game.passes, 1); options.play.tricks = "many"; for (const q of ["back", "stop", "double", "high"]) options.adv[q] = q === k ? "on" : "off"; } else hint(p, "Only in a game"); }]), ["fall", p => { if (game.phase === "run") game.fallAt = 0; else hint(p, "Only in a game"); }]]),
});
run();
