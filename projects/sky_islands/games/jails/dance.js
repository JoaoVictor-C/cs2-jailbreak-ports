// The dance of the jails, only numbers, no engine (tested alone by dance.sim.mjs). Every round has new random places in the sky. When the guards open: all gather to a ring around the plaza, the ring turns,
// waves up and down and every jail spins once, and when a jail comes over its own dock it leaves the ring and lands there. An island = { dock: [x, y], face: angle of its door on the dock, box: [[lo x y z], [hi x y z]] }.
const DANCE = { R: 2800, Z: 2100, GATHER: 3.5, LAND: 6.5, DIVE: 3.2, SPEED: 20 }, RAD = Math.PI / 180, near180 = a => ((a + 180) % 360 + 360) % 360 - 180, ease = t => (t = Math.max(0, Math.min(1, t)), t * t * t * (t * (6 * t - 15) + 10));
/** one random round, or undefined if this order does not work (ask again, some ms each). Every island gets a place on the ring, a wild place for the start and the second in which it leaves the ring.
 * still = something that stands in the way (the plaza). One island after the other: if it touches one that is already in, only its own numbers are thrown again */
function dancePlan(list, rnd = Math.random, still, tries = 30, gap = 30) {
    const n = list.length, order = list.map((_, i) => i); for (let i = n - 1; i > 0; i--) { const k = Math.floor(rnd() * (i + 1)); [order[i], order[k]] = [order[k], order[i]]; }
    const wide = i => { const b = list[i].box; return Math.max(-b[0][1], b[1][1]) * 2 + 70; }, all = order.reduce((s, i) => s + wide(i), 0), dir = rnd() < .5 ? -1 : 1, waves = rnd() < .5 ? 2 : 3, out = [], ways = []; let a = rnd() * 360;
    for (const i of order) {
        const w = 360 * wide(i) / all, t = list[i], y = t.dock[1], home = Math.atan2(y, Math.sign(t.dock[0]) * Math.sqrt(Math.max(1, DANCE.R ** 2 - y * y))) / RAD, slot = a + w / 2; a += w; let ok = false;
        for (let k = 0; k < tries && !ok; k++) {
            const land = DANCE.LAND + rnd() * 1.5, dive = DANCE.DIVE + (rnd() - .5) * 1.6; let wait = ((home - slot) * dir % 360 + 360) % 360; if (wait < DANCE.SPEED * (dive + DANCE.GATHER * .6)) wait += 360;          // so many degrees until it is behind its dock, in its own lane: from there it only slides forward, nobody else is there. It dives before and goes on turning
            const p = { slot, dir, wave: waves, land, dive, leave: DANCE.GATHER * .7 + wait / DANCE.SPEED - dive, r: DANCE.R + 150 + 1000 * rnd(), z: DANCE.Z - 700 + 1700 * rnd(), a: slot + (rnd() - .5) * 30, turn: near180(rnd() * 360), spin: k > 9 ? 0 : rnd() < .5 ? -360 : 360 }, way = []; ok = true;
            for (let s = 0; ok && (s === 0 || !way.at(-1).done); s++) { const q = danceAt(t, p, s * .16); way.push(q); if (still && q.at[2] < 1200 && danceTouch(t, q, still, { at: [0, 0, 0], face: 0 }, -12)) ok = false; for (let m = 0; ok && m < ways.length; m++) { const [j, l] = ways[m], o = l[Math.min(s, l.length - 1)]; if (!(q.done && o.done) && danceTouch(t, q, list[j], o, gap)) ok = false; } }
            for (let s = way.length; ok && s < Math.max(0, ...ways.map(q => q[1].length)); s++) for (const [j, l] of ways) if (s < l.length && !l[s].done && danceTouch(t, way.at(-1), list[j], l[s], gap)) { ok = false; break; }          // it is down already, others still fly
            if (ok) { out[i] = p; ways.push([i, way]); }
        }
        if (!ok) return;
    }
    return out;
}
/** where is the island t seconds after OPEN: { at: [x, y, z], face (degrees), done } */
function danceAt(o, p, t) {
    const G = DANCE.GATHER, g = ease(t / G), out = Math.max(0, t - p.leave), slow = out < 2 * p.dive ? out * out / (4 * p.dive) : out - p.dive, run = Math.max(0, t - slow - G * .4), turn = DANCE.SPEED * (run < G * .6 ? run * run / (1.2 * G) : run - G * .3), a = (p.a + (p.slot - p.a) * g + p.dir * turn) * RAD, r = p.r + (DANCE.R - p.r) * g;          // the ring starts slowly to turn while they still gather. Who leaves it (slow) comes to rest exactly behind its dock
    const wave = g * 190 * Math.sin(p.wave * a + t * .9), z = p.z + (DANCE.Z - p.z) * g + wave, inside = a / RAD + 180, half = G + (p.leave - G) * .5, spin = p.spin * ease((t - half + 1.6) / 3.2);
    let face = p.a + 180 + p.turn + near180(-p.turn) * g + (inside - p.a - 180) * 1 + (p.leave - G > 3.4 ? spin : 0), at = [r * Math.cos(a), r * Math.sin(a), z];
    const u = (t - p.leave) / p.land; if (u > 0) {          // down under the ring, into its own lane and turned to the dock, then only forward
const K = [ease((u - .3) / .7), ease((u - .06) / .5), ease(u * 1.25)]; at = at.map((v, i) => v + ([...o.dock, 0][i] - v) * K[i]); face += near180(o.face - face) * ease(u * 1.9);
    }
    return u >= 1 ? { at: [o.dock[0], o.dock[1], 0], face: o.face, done: true } : { at, face, done: false };
}
/** do two islands touch? Boxes that are turned around z, seen from above, and their heights */
function danceTouch(A, a, B, b, gap = 0) {
    if (a.at[2] + A.box[1][2] + gap < b.at[2] + B.box[0][2] || b.at[2] + B.box[1][2] + gap < a.at[2] + A.box[0][2]) return false;
    const far = (A.far ??= Math.max(...[0, 1].flatMap(i => [0, 1].map(k => Math.hypot(A.box[i][0], A.box[k][1]))))) + (B.far ??= Math.max(...[0, 1].flatMap(i => [0, 1].map(k => Math.hypot(B.box[i][0], B.box[k][1]))))); if (Math.hypot(a.at[0] - b.at[0], a.at[1] - b.at[1]) > far + gap) return false;
    const form = (o, p) => { const c = Math.cos(p.face * RAD), s = Math.sin(p.face * RAD), [l, h] = o.box; return { ax: [[c, s], [-s, c]], q: [[l[0], l[1]], [h[0], l[1]], [h[0], h[1]], [l[0], h[1]]].map(([x, y]) => [p.at[0] + c * x - s * y, p.at[1] + s * x + c * y]) }; }, f = form(A, a), g = form(B, b);
    return [...f.ax, ...g.ax].every(([x, y]) => { const m = f.q.map(q => q[0] * x + q[1] * y), n = g.q.map(q => q[0] * x + q[1] * y); return Math.max(...m) + gap > Math.min(...n) && Math.max(...n) + gap > Math.min(...m); });
}
/** the first moment in which two islands touch, or -1 */
function danceClear(list, plan, gap = 30, step = .25) {
    const end = Math.max(...plan.map(p => p.leave)) + DANCE.LAND + 1.5;
    for (let t = 0; t < end; t += step) { const P = list.map((o, i) => danceAt(o, plan[i], t)); for (let i = 1; i < list.length; i++) for (let k = 0; k < i; k++) if (!(P[i].done && P[k].done) && danceTouch(list[i], P[i], list[k], P[k], gap)) return t; }
    return -1;
}
/** the shortest of some good rounds that also stays clear when it is looked at in fine steps (the planner itself looks only every .16 s, a short touch can slip through). After 60 bad orders in a row undefined: then the caller keeps the old one */
function danceRound(list, rnd = Math.random, still, good = 3) {
    const plans = []; let best;
    for (let n = 0; n < 60 && !best; n++) {
        const p = dancePlan(list, rnd, still); if (p) { p.long = Math.max(...p.map(q => q.leave + q.land)); plans.push(p); }
        if (plans.length >= good || n === 59) { plans.sort((a, b) => a.long - b.long); while (plans.length && !best) { const q = plans.shift(); if (danceClear(list, q, 24, .04) < 0) best = q; } }
    }
    return best;
}
