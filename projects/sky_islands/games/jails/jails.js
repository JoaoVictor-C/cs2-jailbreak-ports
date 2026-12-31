// The twelve jails. Start of a round: they hang at random places in the sky, every jail plays its fast game (GAMES). Then OPEN: they dance around the plaza (dance.js) with everybody in them, every one leaves the ring at its own dock, and the doors open. Places come from build_jails.py.
import { Instance, Console, Entities, CSInputs, CSDamageTypes, CSDamageFlags, CustomCameraMode, CSMoveType } from "cs_script/point_script";

const GAME = "jails", MAP = /*MAPDATA*/{};
const DEBUG = true, O = [0, 0, 0];
const PLAY = [["wake", "Weapons and powers after landing (s)", ["10", "30", "60"], "10"], ["open", "Guards can open after (s)", ["25", "40"], "25"], ["alone", "No guard: opens after (s)", ["30", "60", "never"], "30"], ["fly", "The dance (s)", ["16", "22", "28"], "22"]];
const ADV = [["need", "Dragon alone: coins to win", ["10", "15", "20"], "15"], ["loses", "Dragon: who moves loses", ["all", "half"]]], MODS = [];
/*INCLUDE ../core.js*/
/*INCLUDE dance.js*/
const smooth = t => t * t * (3 - 2 * t), WARM = [255, 214, 160], PURPLE = [200, 150, 255], RED = [255, 30, 15], wrap = a => (a % 360 + 360) % 360;
const JAILS = MAP.jails.map((d, i) => { const path = MAP.path.map(p => [d.dock[0] + d.s * p[0], d.dock[1] + d.s * p[1], d.dock[2] + p[2]]); return { i, d, name: d.name, path, at: [...path[0]], face: d.s > 0 ? 0 : 180, phase: "up", doors: 0, goal: 0, since: 0, over: {}, g: { phase: "off" }, sign: [0, 0, 0], tags: new Set(d.pieces.map(p => p[0])), alive: d.pieces.filter(p => p[6]) }; }), byName = n => JAILS.find(j => j.name === n);
for (const j of JAILS) MAP.desks.push(j.sign);
/** a jail can stand turned: face = where its door looks (degrees). W = place in the jail -> world, L = back */
const turned = j => { if (j.last !== j.face) { j.last = j.face; const a = j.face * Math.PI / 180; j.c = j.face % 180 ? Math.cos(a) : Math.round(Math.cos(a)); j.n = j.face % 180 ? Math.sin(a) : 0; } return j; };
const W = (j, l) => { const { c, n } = turned(j); return [j.at[0] + c * l[0] - n * l[1], j.at[1] + n * l[0] + c * l[1], j.at[2] + l[2]]; }, L = (j, w) => { const { c, n } = turned(j), x = w[0] - j.at[0], y = w[1] - j.at[1]; return [c * x + n * y, c * y - n * x, w[2] - j.at[2]]; };
// the round: where every jail hangs and how it dances. New numbers for every round. born = the place in the map file, there the players come into the round
const ISLES = JAILS.map(j => ({ dock: j.d.dock, face: j.face, box: j.d.box })), PLAZA = { box: [[-440, -MAP.end, -40], [440, MAP.end, 280]] }, born = JAILS.map(j => ({ d: j.d, at: [...j.path[0]], face: j.face })); let round;
const newPlan = () => { round = danceRound(ISLES, Math.random, PLAZA) ?? round; }, hang = j => { if (!round) newPlan(); const q = danceAt(ISLES[j.i], round[j.i], 0); j.at = q.at; j.face = wrap(q.face); };
const isIn = (j, p) => { const [x, y, z] = L(j, p.at); return z > -20 && z < 220 && (j.d.round ? Math.hypot(x, y) < j.d.round : Math.abs(x) < j.d.cell[0] + 14 && Math.abs(y) < j.d.cell[1] + 14); }, jailOf = p => JAILS.find(j => isIn(j, p));
const onIt = (j, p) => { const [x, y, z] = L(j, p.at); return x > -620 && x < j.d.front + 40 && y > j.d.side[0] - 20 && y < j.d.side[1] + 20 && z > -40 && z < 640; };
const lamp = (j, c = j.d.purple ? PURPLE : WARM, bright = 1) => { for (let i = 0; i < j.d.lamps; i++) { tell(`${j.name}_lamp_${i}`, "SetColor", c.map(Math.round).join(" ")); tell(`${j.name}_lamp_${i}`, "SetBrightnessScale", bright); } };
const vis = (j, tag, on) => { if (j.shown?.[tag] === on) return; (j.shown ??= {})[tag] = on; show(`${j.name}_${tag}`, on); }, noise = (j, name, l = [0, 0, 80]) => sound(name, W(j, l));

// ---------------------------------------------------------------- the jail: every part is moved by itself
/** what the monsters and rings do all the time. Small: their chains end on the building. Returns [more height, pitch, yaw, roll] */
function motion(j, move) {
    const t = now + j.i * 1.7, s = Math.sin, [kind, n] = move.split(" "), wild = j.wild ?? 1;
    if (kind === "spin") return [0, 0, wrap(t * +n), 0]; if (kind === "float") return [4 * s(t * .8), .5 * s(t * .6), .4 * s(t * .37), .6 * s(t * .5)]; if (kind === "look") return [1.5 * s(t * .9), 2 * s(t * .43), 3.5 * s(t * .6) * s(t * .23), 0]; if (kind === "shiver") return [s(t * 1.3), .5 * wild * s(t * 31), .5 * wild * s(t * 23) * Math.abs(s(t * 1.1)), 0];
    if (kind === "breathe") return [1.5 * s(t * 1.1), .5 * s(t * 1.1), .5 * s(t * .4), 0]; if (kind === "pull") return [0, .5 * s(t * 1.3), 1.5 * s(t * 2.1) * Math.abs(s(t * .4)), 0]; if (kind === "twitch") return [0, 0, s(t * .9) > .8 ? .7 * s(t * 21) : 0, s(t * .7) > .85 ? .6 * s(t * 17) : 0]; if (kind === "ram") return [0, 1.8 * s(t * 1.2), .6 * s(t * .7), 0]; if (kind === "grip") return [0, .2 * s(t * .7), .2 * s(t * .5), 0]; if (kind === "beat") return [2.5 * Math.abs(s(t * 3)) ** 3, 0, 8 * s(t * .5), 0]; return [0, .7 * s(t * .7), .5 * s(t * .45), 0];
}
function pose(j, piece, jump) {
    const [tag, x, y, z, yaw, roll, move, tilt] = piece, o = j.over[tag], m = move ? motion(j, move) : [0, 0, 0, 0], door = tag === "door_0" ? 100 * j.doors : tag === "door_1" ? -100 * j.doors : 0, a = o?.at ?? [x, y, z];
    const to = { position: V(...W(j, [a[0], a[1], a[2] + m[0]])), angles: { pitch: (tilt ?? 0) + m[1] + (o?.pitch ?? 0), yaw: (o?.yaw ?? yaw) + door + m[2] + j.face, roll: roll + m[3] + (o?.roll ?? 0) } }; for (const e of named(`${j.name}_${tag}`)) jump ? e.Teleport(to) : e.Move(to);
}
function place(j, jump) { for (const p of j.d.pieces) pose(j, p, jump); W(j, j.d.sign).forEach((v, i) => j.sign[i] = v); }
/** the script moves one part inside the jail: o = { at, yaw, pitch, roll }, all in the measures of the jail. Without o it goes back */
function part(j, tag, o, jump) { o ? j.over[tag] = o : delete j.over[tag]; pose(j, j.d.pieces.find(p => p[0] === tag), jump); }
function freeze(j, p) { if (p.frozen?.pawn === p.pawn || !p.alive || !onIt(j, p) || p.pawn.IsNoclipping()) return; endToys(p); p.frozen = { j, pawn: p.pawn, off: add(L(j, p.at), [0, 0, 2]) }; p.pawn.Teleport({ velocity: V(0, 0, 0) }); p.pawn.SetMoveType(CSMoveType.NONE); }
function thaw(j) { for (const p of people.values()) { const f = p.frozen; if (!f || j && f.j !== j) continue; p.frozen = undefined; if (!f.pawn.IsValid() || !f.pawn.IsAlive()) continue; safely("thaw", () => { f.pawn.Teleport({ position: V(...W(f.j, f.off)), velocity: V(0, 0, 0) }); f.pawn.SetMoveType(CSMoveType.WALK); }); } }
const guards = () => players.some(p => p.team === 3 && !p.bot), waitFor = j => j.since + +options.play.open - now;
/** t0 = start of the dance. alone = it was brought up again for a test and only sinks to its dock */
function open(j) { if (j.phase !== "up") return; if (j.g.phase !== "off") finish(j, []); j.phase = "fly"; j.t0 = now; big(players.filter(p => isIn(j, p)), j.alone ? "DOWN WE GO" : "HOLD ON", j.alone ? "" : "the jails dance", 1.8); noise(j, "horn", [0, 0, 300]); later(.6, () => noise(j, "wind")); }
function openAll(p) {
    const up = JAILS.filter(j => j.phase === "up"), ready = up.filter(j => waitFor(j) <= 0); if (!up.length) return p && hint(p, "All jails are open"); if (!ready.length) return p && hint(p, `The jails open in ${Math.ceil(Math.min(...up.map(waitFor)))} s`);
    big(players.filter(q => q.at[2] < 900), "THE JAILS DANCE", "", 2.5); ready.forEach(open);
}
function runJails(dt) {
    const watched = players.filter(p => !p.bot);
    for (const j of JAILS) {
        if (j.phase === "up" && !guards() && options.play.alone !== "never" && now - j.since > +options.play.alone) open(j);
        if (j.phase === "fly") {
            for (const p of players) freeze(j, p); let done;
            if (j.alone) { const t = clamp((now - j.t0) / 7, 0, 1); j.at = [...j.path[3]]; j.at[2] = j.path[0][2] * (1 - smooth(t)); done = t >= 1; } else { const q = danceAt(ISLES[j.i], round[j.i], (now - j.t0) * round.long / +options.play.fly); j.at = q.at; j.face = q.done ? q.face : wrap(q.face); done = q.done; }
            place(j);
            for (const p of players) { const f = p.frozen; if (f?.j === j && f.pawn === p.pawn && p.alive) { const to = W(j, f.off); p.pawn[Math.hypot(...to.map((x, i) => x - p.at[i])) > 200 ? "Teleport" : "Move"]({ position: V(...to), velocity: V(0, 0, 0) }); } }
            if (done) { j.phase = "down"; j.at = [...j.path[3]]; j.face = born[j.i].face; place(j, true); thaw(j); noise(j, "land"); later(.5, () => { j.goal = 1; noise(j, "gate", [j.d.front, 0, 60]); }); landed(j); }
        } else if (j.doors !== j.goal) { j.doors = clamp(j.doors + dt / 1.2, 0, j.goal); place(j); }
        else if (watched.some(p => Math.hypot(...p.at.map((x, i) => x - j.at[i])) < 2600)) for (const p of j.alive) pose(j, p);        // nobody near: nothing moves, that costs nothing
    }
}
function check() {        // are the jails really solid where they should be? One line in the console
    const bad = JAILS.flatMap(j => j.phase === "fly" ? [] : j.d.check.map(([n, x, y, from, lo, hi]) => { const a = W(j, [x, y, from]), z = Instance.TraceLine({ start: V(...a), end: V(a[0], a[1], j.at[2] - 60), ignorePlayers: true }).end.z - j.at[2]; return [j.name + " " + n, z, z >= lo && z <= hi]; }).filter(q => !q[2]));
    Instance.Msg(`jails: ${bad.length} problems (${JAILS.filter(j => j.phase === "up").length} up, ${JAILS.filter(j => j.phase === "down").length} down) ${bad.map(q => `${q[0]} ${q[1].toFixed(1)}`).join(", ")}\n`);
}

// ---------------------------------------------------------------- a game: 3 s after the round starts, 2 s to read, then at most 20 s. Alone = against the monster
const still = j => j.g.list.filter(p => alive(p) && p.alive);
function start(j, p) {
    const G = GAMES[j.name], g = j.g; if (!G.title) return p && hint(p, G.toy); if (j.phase !== "up") return p && hint(p, "Only while the jail is up"); if (g.phase !== "off") return; const list = players.filter(q => q.alive && q.team === 2 && isIn(j, q)); if (!list.length) return p && hint(p, "Nobody is in the jail");
    j.g = { phase: "count", list, solo: list.length === 1, end: now + 2 }; big(list, G.title, G.line, 2); noise(j, "beep");
}
function runGames(dt) {
    for (const j of JAILS) {
        const g = j.g, G = GAMES[j.name];
        if (g.phase === "off") { if (j.phase === "up" && !j.done && now - j.since > 3) { j.done = true; G.title ? start(j) : players.filter(p => p.alive && isIn(j, p)).forEach(p => hint(p, G.toy, 5)); } continue; }
        if (g.phase === "count") { if (now < g.end) continue; g.phase = "play"; g.from = now; g.end = now + G.long; noise(j, "go"); safely("begin " + j.name, () => G.begin(j, g)); continue; }
        if (!still(j).length) finish(j, []); else if (now >= g.end) finish(j, G.over?.(j, g) ?? []); else safely("run " + j.name, () => G.run(j, g, dt));
    }
}
function finish(j, winners, why = "") {
    const g = j.g, G = GAMES[j.name], played = g.phase === "play"; g.phase = "off"; safely("clean " + j.name, () => G.clean?.(j, g)); lamp(j); if (!played) return; winners = winners.filter(p => alive(p));
    if (!winners.length) { big(g.list, "NOBODY WINS", why || g.why || "", 2.5); noise(j, "caught"); return; }
    big(g.list, winners.length > 1 ? "ALL WIN" : winners[0].name.slice(0, 16), why || G.prize, 3); noise(j, "win"); winners.forEach(p => prize(j, p));
}
const aims = (j, p, l, far = 130, wide = 34) => aimOff(p, W(j, l), far) < wide, best = (j, p, list, far, wide) => { let k = -1, d = wide; list.forEach((l, i) => { const o = aimOff(p, W(j, l), far); if (o < d) { d = o; k = i; } }); return k; };

const GAMES = {
    // ---- the Dragon (4): take coins while it sleeps, stand still while it looks
    dragon: {
        title: "STEAL THE GOLD", line: "take coins. It looks: don't move", long: 18, prize: "wins full armor and fire breath",
        at: (j, i) => W(j, j.d.spots[j.g.coins[i].spot]),
        coin(j, i) { const g = j.g, used = g.coins.map(c => c.spot), all = j.d.spots.map((_, k) => k).filter(k => !used.includes(k)), l = all.filter(k => g.list.every(p => { const w = W(j, j.d.spots[k]); return Math.hypot(w[0] - p.at[0], w[1] - p.at[1]) > 80; })); g.coins[i] = { spot: pick(l.length ? l : all), at: now + .7 }; vis(j, "coin_" + i, false); },
        eyes(j, state, seconds) { const g = j.g; g.state = state; g.until = now + seconds; g.seen = now; lamp(j, { sleep: WARM, stir: [255, 170, 40], look: RED }[state], state === "look" ? 2.4 : 1); if (state === "stir") noise(j, "growl", [0, 0, 250]); if (state === "look") noise(j, "beep"); },
        begin(j, g) { for (const p of g.list) Object.assign(p, { gold: 0, last: 0, seen: false }); g.coins = []; for (let i = 0; i < 10; i++) this.coin(j, i); this.eyes(j, "sleep", 2.5 + Math.random()); },
        run(j, g) {
            if (now >= g.until) g.state === "sleep" ? this.eyes(j, "stir", .7 + Math.random() * .5) : g.state === "stir" ? this.eyes(j, "look", 1.4) : this.eyes(j, "sleep", 1.8 + Math.random() * 1.8);
            for (let i = 0; i < 10; i++) { const c = g.coins[i]; c.on = now >= c.at && g.state !== "look"; vis(j, "coin_" + i, c.on); const s = j.d.spots[c.spot]; if (c.on) part(j, "coin_" + i, { at: [s[0], s[1], s[2] + 3 * Math.sin(now * 3 + i)], yaw: now * 140 % 360 }); }
            for (const p of still(j)) {
                if (g.state === "look") { const v = p.pawn.GetAbsVelocity(); if (now - g.seen > .3 && !p.seen && Math.hypot(v.x, v.y, v.z) > 25) { p.seen = true; const lost = options.adv.loses === "all" ? p.gold : Math.ceil(p.gold / 2); p.gold -= lost; result(p, false, "IT SAW YOU", lost ? `${lost} coins are gone` : "", 1.2); sound("caught", p.at); } continue; }
                p.seen = false; for (let i = 0; i < 10; i++) if (g.coins[i].on) { const d = this.at(j, i).map((x, k) => x - p.at[k]); if (Math.hypot(d[0], d[1]) < 38 && Math.abs(d[2] - 20) < 60) { p.gold++; p.last = now; sound("coin", p.at); this.coin(j, i); } }
            }
        },
        over(j, g) { const w = still(j).filter(p => p.gold > 0).sort((a, b) => b.gold - a.gold || a.last - b.last)[0], need = g.solo ? +options.adv.need : 1; if (w && w.gold >= need) return [w]; g.why = g.solo ? `you need ${need} coins` : ""; return []; },
        clean(j) { for (let i = 0; i < 10; i++) vis(j, "coin_" + i, false); },
        text: (j, g, p) => [{ sleep: "IT SLEEPS: TAKE THE GOLD", stir: "IT WAKES UP ...", look: "DON'T MOVE" }[g.state], `YOU ${p.gold}`, `BEST ${Math.max(...g.list.map(q => q.gold))}`, { sleep: "", stir: "Stir", look: "Look" }[g.state]],
    },
    // ---- the Wolf (2): the crystal swings, press E when it is in the ring. The ball goes to the side that hits more
    wolf: {
        title: "TUG OF WAR", line: "press E when the crystal is in the ring", long: 18, prize: "wins the taser", side: (g, p) => g.list.indexOf(p) % 2 ? -1 : 1,
        begin(j, g) { Object.assign(g, { ball: 0, shown: 0, gap: 1.3, beat: now + 1.6, used: new Set() }); },
        pull(j, g, n) { g.ball = clamp(g.ball + n, -4, 4); noise(j, "chain", [-58, 0, 60]); },
        run(j, g, dt) {
            const away = Math.min(1, Math.abs(now - g.beat) / (g.gap / 2)); part(j, "beat", { at: [-58, 0, 128 + 40 * away], yaw: now * 90 % 360 }); if (now >= g.beat && !g.rung) { g.rung = true; noise(j, "beep", [-58, 0, 128]); lamp(j, [255, 225, 120], 1.8); later(.15, () => lamp(j)); if (g.solo && Math.random() < .6) this.pull(j, g, -1); }
            if (now > g.beat + .25) { g.gap = Math.max(.75, g.gap * .95); g.beat += g.gap; g.rung = false; g.used.clear(); } g.shown += clamp(g.ball - g.shown, -4 * dt, 4 * dt); part(j, "ball", { at: [-58, 112 * g.shown / 4, 38 + 9 * (g.shown / 4) ** 2], roll: g.shown * 90 }); if (Math.abs(g.ball) >= 4) finish(j, this.team(j, g, Math.sign(g.ball)));
        },
        use(j, p) { const g = j.g; if (g.phase !== "play" || !g.list.includes(p)) return; const s = this.side(g, p), key = p.slot; if (g.used.has(key)) return; g.used.add(key); if (Math.abs(now - g.beat) < .19) { this.pull(j, g, s); result(p, true, "PULL", "", .5); } else { this.pull(j, g, -s * .5); result(p, false, now < g.beat ? "TOO EARLY" : "TOO LATE", "", .5); } },
        team(j, g, s) { return still(j).filter(p => this.side(g, p) === s); }, over(j, g) { return Math.abs(g.ball) < .9 ? [] : this.team(j, g, Math.sign(g.ball)); }, clean(j) { part(j, "ball"); part(j, "beat"); },
        text(j, g, p) { const s = this.side(g, p), n = g.ball * s; return [now > g.beat - .19 && now < g.beat + .19 ? "NOW" : "WAIT FOR THE RING", s > 0 ? "YOU: GREEN" : "YOU: RED", n > 0 ? `${n} FOR YOU` : n < 0 ? `${-n} AGAINST YOU` : "EVEN", n < -2 ? "Look" : n < 0 ? "Stir" : ""]; },
    },
    // ---- the Spider (2): a leg sweeps over the floor, faster and faster. Jump over it
    spider: {
        title: "JUMP THE LEG", line: "it gets faster. Who is hit is out", long: 19, prize: "wins smoke and bang", speed: g => 90 + 19 * (now - g.from),
        begin(j, g) { const a = still(j).map(p => { const l = L(j, p.at); return wrap(Math.atan2(l[1], l[0]) * 57.2958); }); g.out = new Set(); g.a = wrap((a[0] ?? 0) + 190); g.dir = 1; g.rest = now + .5; g.turns = [now + 7, now + 12.5]; },
        run(j, g, dt) {
            if (g.turns[0] < now) { g.turns.shift(); g.dir = -g.dir; g.rest = now + .7; noise(j, "growl"); lamp(j, RED, 1.6); later(.6, () => lamp(j)); }
            const step = now < g.rest ? 0 : this.speed(g) * dt; if (step) for (const p of still(j)) { if (g.out.has(p.slot)) continue; const [x, y, z] = L(j, p.at), gap = wrap((Math.atan2(y, x) * 57.2958 - g.a) * g.dir); if (gap <= step && z < 13) { g.out.add(p.slot); g.last = p; result(p, false, "THE LEG GOT YOU", "", 1.4); sound("caught", p.at); } }
            g.a = wrap(g.a + g.dir * step); part(j, "leg", { at: [0, 0, 14], yaw: g.a }); const l = still(j).filter(p => !g.out.has(p.slot)); if (!l.length || !g.solo && l.length === 1) finish(j, g.solo ? [] : l); else if (g.solo && now - g.from > 14) finish(j, l);
        },
        clean(j) { part(j, "leg"); }, text: (j, g, p) => [g.out.has(p.slot) ? "YOU ARE OUT" : now < g.rest ? "IT TURNS AROUND" : "JUMP", g.solo ? "HOLD OUT 14 s" : `${still(j).length - g.out.size} LEFT`, `SPEED ${Math.round((now - g.from) * 19 + 90)}`, g.out.has(p.slot) ? "Look" : now < g.rest ? "Stir" : ""],
    },
    // ---- the Serpent (2): the egg shakes. Who holds it when it hatches loses
    serpent: {
        title: "HOT EGG", line: "close to the other one: E gives it away", long: 19, prize: "wins a grenade",
        begin(j, g) { const l = still(j); g.p = pick(l); g.got = now; g.hatch = now + 9 + Math.random() * 6; if (g.solo) { g.wet = 0; hint(g.p, "Alone: throw it into the pool with E, it comes back", 4); } },
        give(j, g, p) { g.p = p; g.got = now; sound("chime", p.at); result(p, false, "YOU HAVE THE EGG", "", .8); },
        run(j, g) {
            const heat = clamp((now - g.from) / (g.hatch - g.from), 0, 1); if (!still(j).includes(g.p)) g.p = pick(still(j)); if (now > (g.tick ?? 0)) { g.tick = now + 1 - .8 * heat; noise(j, "beep"); }
            if (now >= g.hatch) { noise(j, "crack"); noise(j, "growl"); if (g.solo) return finish(j, g.wet > now ? [g.p] : [], g.wet > now ? "" : "it hatched in your hands"); result(g.p, false, "IT HATCHED", "", 1.6); return finish(j, still(j).filter(p => p !== g.p)); }
            if (g.solo && g.wet && now >= g.wet) { g.wet = 0; this.give(j, g, g.p); } const s = (2 + 9 * heat) * Math.sin(now * 40), l = L(j, g.p.at); part(j, "egg", g.solo && g.wet ? { at: [0, 0, 30 + 2 * Math.sin(now * 5)], roll: s } : { at: [l[0], l[1], l[2] + 88], roll: s, pitch: s * .6 }); if (heat > .6) lamp(j, blend(WARM, RED, .5 + .5 * Math.sin(now * 14)), 1.5);
        },
        use(j, p) { const g = j.g; if (g.phase !== "play" || p !== g.p || now - g.got < .6) return; if (g.solo) { const l = L(j, p.at); if (g.wet) return; if (Math.hypot(l[0], l[1]) > 110) return hint(p, "Go to the pool", 1.2); g.wet = now + .9 + Math.random() * 1.7; noise(j, "chime", [0, 0, 20]); return; } const o = still(j).filter(q => q !== p).sort((a, b) => dist(a, p) - dist(b, p))[0]; if (o && dist(o, p) < 105) this.give(j, g, o); else hint(p, "Get closer", 1); },
        clean(j) { part(j, "egg"); }, text: (j, g, p) => { const h = p === g.p && !g.wet; return [h ? "YOU HAVE THE EGG" : g.wet ? "IT IS IN THE POOL" : "RUN AWAY FROM IT", h ? "E: AWAY" : "", "", h ? "Look" : ""]; },
    },
    // ---- the Ram (2): wait for its red eyes, then hit the gong first. Too early: the point is lost
    ram: {
        title: "GONG DUEL", line: "red eyes: E on the gong. Too early loses", long: 22, prize: "wins the charge",
        begin(j, g) { g.score = new Map(g.list.map(p => [p.slot, 0])); g.ram = 0; this.wait(j, g); }, wait(j, g) { g.go = now + 1.4 + Math.random() * 2.3; g.on = false; g.hit = false; vis(j, "signal", false); lamp(j); },
        point(j, g, p, why) { g.hit = true; if (p) g.score.set(p.slot, g.score.get(p.slot) + 1); else g.ram++; noise(j, "gong", [-98, 0, 62]); g.ring = now; big(g.list, p ? p.name.slice(0, 14) : "THE RAM", why, 1); if (p && g.score.get(p.slot) >= 2) return finish(j, [p]); if (g.ram >= 2) return finish(j, [], "the Ram was faster"); g.next = now + 1.2; },
        run(j, g) {
            const t = now - (g.ring ?? -9); part(j, "gong", { at: [-104, 0, 66], pitch: t < 2 ? 14 * Math.exp(-2 * t) * Math.sin(t * 16) : 0 }); if (g.hit) { if (now >= g.next) this.wait(j, g); return; }
            if (!g.on && now >= g.go) { g.on = true; vis(j, "signal", true); lamp(j, RED, 2.2); noise(j, "growl"); } if (g.on && g.solo && now - g.go > .5) this.point(j, g, undefined, "it was faster"); else if (g.on && now - g.go > 3) this.wait(j, g);
        },
        use(j, p) { const g = j.g; if (g.phase !== "play" || g.hit || !g.list.includes(p) || !aims(j, p, j.d.use.gong)) return; if (g.on) return this.point(j, g, p, `${(now - g.go).toFixed(2)} s`); result(p, false, "TOO EARLY", "", 1); this.point(j, g, still(j).find(q => q !== p), "gets the point"); },
        over(j, g) { const l = still(j).sort((a, b) => g.score.get(b.slot) - g.score.get(a.slot)), n = p => p ? g.score.get(p.slot) : g.ram; return n(l[0]) > n(l[1]) ? [l[0]] : []; }, clean(j) { part(j, "gong"); vis(j, "signal", false); },
        text: (j, g, p) => { const o = g.solo ? g.ram : Math.max(...[...g.score].filter(q => q[0] !== p.slot).map(q => q[1])); return [g.on ? "HIT THE GONG" : "WAIT ...", `YOU ${g.score.get(p.slot)}`, `${g.solo ? "RAM" : "OTHER"} ${o}`, g.on ? "Look" : "Stir"]; },
    },
    // ---- the Kraken (4): the fields that shine are hit by an arm. The middle is never safe
    kraken: {
        title: "LEAVE THE FIELD", line: "arms hit every burning field. The middle (red X) is never safe", long: 20, prize: "wins a Deagle with 3 bullets", WARN: [1.6, 1.5, 1.4, 1.2, 1.1, 1, .9, .8, .7, .6], MANY: [1, 2, 3, 4, 4, 5, 5, 5, 5, 5],
        begin(j, g) { g.out = new Set(); g.i = -1; g.next = now + .3; vis(j, "middle", true); }, field: (j, p) => { const [x, y] = L(j, p.at); return Math.hypot(x, y) < 110 ? -1 : Math.round(wrap(Math.atan2(y, x) * 57.2958) / 60) % 6; },
        run(j, g) {
            if (g.hitAt && now >= g.hitAt && !g.hit) { g.hit = true; noise(j, "crack"); lamp(j, RED, 2.4); for (const p of still(j)) if (!g.out.has(p.slot)) { const f = this.field(j, p); if (f < 0 || g.marks.includes(f)) { g.out.add(p.slot); result(p, false, "THE ARM GOT YOU", f < 0 ? "the middle is never safe" : "", 1.4); sound("caught", p.at); } } const l = still(j).filter(p => !g.out.has(p.slot)); if (!l.length || !g.solo && l.length === 1) return finish(j, l); }
            g.marks?.forEach((f, i) => { const t = now - g.hitAt; vis(j, "arm_" + i, t > -.12); if (t > -.12) part(j, "arm_" + i, { at: [0, 0, -150 * (t < 0 ? -t / .12 : t < .25 ? 0 : Math.min(1, (t - .25) / .25))], yaw: 60 * f }, t < -.09); });
            if (now < g.next) return; if (++g.i >= (g.solo ? 7 : this.WARN.length)) return finish(j, g.solo ? still(j) : []); const free = pick([0, 1, 2, 3, 4, 5].filter(f => !g.marks || g.marks.includes(f))); g.marks = mixed([0, 1, 2, 3, 4, 5].filter(f => f !== free)).slice(0, this.MANY[g.i]); for (let f = 0; f < 6; f++) vis(j, "field_" + f, g.marks.includes(f)); g.hit = false; g.hitAt = now + this.WARN[g.i]; g.next = g.hitAt + .55; lamp(j); noise(j, "beep");
        },
        clean(j) { vis(j, "middle", false); for (let f = 0; f < 6; f++) vis(j, "field_" + f, false); for (let i = 0; i < 5; i++) vis(j, "arm_" + i, false); }, use(j, p) { if (j.g.phase !== "off" || !aims(j, p, j.d.use.wheel)) return; j.wheel = now; noise(j, "chain", j.d.use.wheel); later(.8, () => noise(j, "growl", [0, 0, -200])); },
        idle(j) { if (j.wheel) { const t = now - j.wheel; part(j, "wheel", { at: [-160, 0, 72], roll: 720 * smooth(clamp(t / 3, 0, 1)) }); if (t > 3) j.wheel = 0; } },
        text(j, g, p) { const mid = this.field(j, p) < 0, bad = mid || g.marks?.includes(this.field(j, p)); return [g.out.has(p.slot) ? "YOU ARE OUT" : mid ? "LEAVE THE MIDDLE" : bad ? "GO AWAY" : "SAFE", `${still(j).length - g.out.size} LEFT`, `HIT ${g.i + 1} OF ${g.solo ? 7 : 10}`, g.out.has(p.slot) || bad ? "Look" : ""]; },
    },
    // ---- the Whale (4): the heart plays tones, all together repeat them
    whale: {
        title: "THE SONG", line: "all together: repeat the tones with E", long: 20, prize: "full armor for all", COLORS: [[255, 70, 30], [255, 180, 60], [120, 220, 255], [190, 90, 255]],
        begin(j, g) { g.song = []; g.round = -1; this.next(j, g); }, next(j, g) { const n = [3, 4, 5][++g.round]; if (!n || g.solo && n === 5) return finish(j, still(j)); while (g.song.length < n) g.song.push(pick([0, 1, 2, 3].filter(k => k !== g.song.at(-1)))); g.mode = "show"; g.k = 0; g.t = now + .5; },
        key(j, i, s = .3) { const k = j.d.keys[i]; part(j, "key_" + i, { at: [k[0], k[1], 52], yaw: 45 }); lamp(j, this.COLORS[i], 1.8); noise(j, "tone_" + i, k); j["k" + i] = now + s; },
        idle(j) {
            for (let i = 0; i < 4; i++) if (j["k" + i] && now > j["k" + i]) { j["k" + i] = 0; part(j, "key_" + i); lamp(j); }
            for (const k in j.down) if (now > j.down[k]) { delete j.down[k]; part(j, j.d.piano.keys[k][0]); }
            const t = j.tune; if (t && now >= t.at) { const n = this.TUNE[t.i++]; if (!n || j.g.phase === "play" || j.phase === "fly") j.tune = undefined; else { this.piano(j, n[0]); t.at = now + .3 * n[1]; } }
        },
        // the piano: 13 keys, C to C. E on the notes: it plays by itself, the Ode to Joy (Beethoven, 1824)
        TUNE: [[4, 1], [4, 1], [5, 1], [7, 1], [7, 1], [5, 1], [4, 1], [2, 1], [0, 1], [0, 1], [2, 1], [4, 1], [4, 1.5], [2, .5], [2, 2], [4, 1], [4, 1], [5, 1], [7, 1], [7, 1], [5, 1], [4, 1], [2, 1], [0, 1], [0, 1], [2, 1], [4, 1], [2, 1.5], [0, .5], [0, 2]],
        piano(j, k) { const [tag, ...at] = j.d.piano.keys[k], q = j.d.pieces.find(p => p[0] === tag); part(j, tag, { at: [q[1], q[2], q[3] - 1.3] }); (j.down ??= {})[k] = now + .22; noise(j, "piano_" + k, at); },
        run(j, g) { if (g.mode !== "show" || now < g.t) return; if (g.k < g.song.length) { this.key(j, g.song[g.k++]); g.t = now + .43; } else { g.mode = "play"; g.k = 0; } },
        use(j, p) {
            const g = j.g, P = j.d.piano, n = best(j, p, P.keys.map(q => q.slice(1)), 90, 7), k = best(j, p, j.d.keys, 120, 26);
            if (n >= 0 || aims(j, p, P.notes, 100, 12)) { if (g.phase !== "play") { if (j.phase === "fly") return; if (n >= 0) { j.tune = undefined; this.piano(j, n); } else j.tune = j.tune ? undefined : { i: 0, at: now }; return; } if (k < 0) return hint(p, "Not now: listen to the heart", 1); }
            if (k < 0) return;
            if (g.phase === "off") return this.key(j, k); if (g.phase !== "play" || g.mode !== "play") return; this.key(j, k); if (k !== g.song[g.k]) return finish(j, [], `${p.name.slice(0, 14)} played a wrong tone`); if (++g.k === g.song.length) { sound("coin", p.at); this.next(j, g); } },
        text: (j, g) => [g.mode === "show" ? "LISTEN" : "REPEAT IT", `TONE ${g.mode === "show" ? g.k : g.k + 1} OF ${g.song.length}`, `SONG ${g.round + 1} OF ${g.solo ? 2 : 3}`, g.mode === "show" ? "Stir" : ""],
    },
    // ---- the Mask (1): one of the small masks is different
    mask: {
        title: "THE WRONG MASK", line: "one is a little different: press E on it. One try", long: 14, prize: "wins a bang",
        begin(j, g) { this.clean(j); const k = g.k = random(0, 11); g.odd = `odd${random(0, j.d.odd - 1)}_0`; g.roll = j.d.masks.map(() => Math.random() * 24 - 12); j.d.masks.forEach((m, i) => part(j, i === k ? g.odd : "small_" + i, { at: m.slice(0, 3), yaw: m[3], roll: g.roll[i] }, true)); vis(j, "small_" + k, false); vis(j, g.odd, true); }, run() {},
        use(j, p) { const g = j.g; if (g.phase !== "play") return; const k = best(j, p, j.d.masks, 260, 20); if (k < 0) return; if (k === g.k) return finish(j, [p]); result(p, false, "THAT ONE IS NORMAL", "", 1.4); finish(j, [], "it laughs"); }, over(j, g) { g.why = "too slow"; return []; },
        idle(j) { const o = j.g.odd; if (o && j.g.phase === "off" && j.shown?.[o]) { const m = j.d.masks[j.g.k]; part(j, o, { at: m.slice(0, 3), yaw: m[3], roll: 14 * Math.sin(now * 9) }); } }, clean(j, g) { if (!g) { for (let i = 0; i < 12; i++) { part(j, "small_" + i); vis(j, "small_" + i, true); } for (let i = 0; i < j.d.odd; i++) vis(j, `odd${i}_0`, false); } },
        text: () => ["WHICH ONE IS DIFFERENT?", "", "", "Stir"],
    },
    // ---- only toys
    crown: { toy: "The bet: E on the throne. Half the time 200 health, half the time 30. Or don't", use(j, p) { if (j.phase !== "up" || !aims(j, p, j.d.use.throne)) return; if (p.bet) return hint(p, "Only one bet per round"); p.bet = true; const good = Math.random() < .5; noise(j, "chain", [0, 0, 300]); later(.9, () => { if (!alive(p)) return; p.pawn.SetMaxHealth(good ? 200 : 100); p.pawn.SetHealth(good ? 200 : 30); result(p, good, good ? "200 HEALTH" : "30 HEALTH", good ? "the empty king likes you" : "the empty king takes it", 2.5); noise(j, good ? "win" : "caught"); lamp(j, good ? [255, 215, 90] : RED, 2); later(1.5, () => lamp(j)); }); } },
    eye: { toy: "The telescope: E, then fly and look at everybody (WASD, jump, duck). E again comes back", use(j, p) { if (p.scope) return endToys(p); if (j.phase === "fly" || !aims(j, p, j.d.use.telescope)) return; const c = p.pawn.GetCustomCamera(); p.scope = { c, at: [0, clamp(j.path[3][1] * .5, -900, 900), 560] }; p.pawn.Teleport({ velocity: V(0, 0, 0) }); p.pawn.SetMoveType(CSMoveType.NONE); c.Teleport({ position: V(...p.scope.at), angles: { pitch: 50, yaw: 90, roll: 0 } }); c.SetMode(CustomCameraMode.CONTROLLED_POSITION); hint(p, "Fly: W A S D. Up: jump. Down: duck. E: back", 5); } },
    moth: { toy: "The lever: E switches the lamp. The Moth loves the light", use(j, p) { if (!aims(j, p, j.d.use.lever)) return; j.dark = !j.dark; j.wild = j.dark ? .15 : 2.2; vis(j, "glow", !j.dark); lamp(j, WARM, j.dark ? .1 : 1.4); part(j, "lever", j.dark ? { at: j.d.pieces.find(q => q[0] === "lever").slice(1, 4), roll: -24 } : undefined); noise(j, "click", j.d.use.lever); } },
    // the Hand overlooks a lot on purpose: João lost too often
    hand: {
        toy: "The board: E on a field. Three in a row win. Alone the Hand plays too", LINES: [[0, 1, 2], [3, 4, 5], [6, 7, 8], [0, 3, 6], [1, 4, 7], [2, 5, 8], [0, 4, 8], [2, 4, 6]], cell: (j, k) => [(Math.floor(k / 3) - 1) * j.d.board[3], (k % 3 - 1) * j.d.board[3], j.d.board[2]],
        fresh(j) { j.b = { f: Array(9).fill(0), n: [0, 0], who: [undefined, undefined], turn: 0 }; for (let i = 0; i < 5; i++) { vis(j, "cross_" + i, false); vis(j, "round_" + i, false); } }, won: f => GAMES.hand.LINES.find(l => f[l[0]] && l.every(k => f[k] === f[l[0]])),
        put(j, k, p) { const b = j.b, s = b.turn, tag = (s ? "round_" : "cross_") + b.n[s]++; b.f[k] = s + 1; part(j, tag, { at: this.cell(j, k) }, true); vis(j, tag, true); noise(j, "click", [0, 0, 44]); b.turn = 1 - s; const l = this.won(b.f), here = players.filter(q => isIn(j, q)); if (l || b.f.every(Boolean)) { b.end = now + 3; big(here, l ? (p?.name ?? "THE HAND").slice(0, 16) : "DRAW", l ? "wins the board" : "", 2); noise(j, l ? "win" : "beep"); } },
        idle(j) { const b = j.b; if (!b) return this.fresh(j); if (b.end) { if (now > b.end) this.fresh(j); return; } if (b.hand && now > b.hand) { b.hand = 0; const s = b.turn + 1, free = b.f.map((v, k) => v ? -1 : k).filter(k => k >= 0), test = v => free.find(k => { const f = [...b.f]; f[k] = v; return this.won(f); }), see = (v, chance) => Math.random() < chance ? test(v) : undefined; this.put(j, see(s, .75) ?? see(3 - s, .55) ?? pick(free)); } },
        use(j, p) { const b = j.b; if (!b || b.end || b.hand || j.phase === "fly") return; const k = best(j, p, [...Array(9)].map((_, i) => this.cell(j, i)), 150, 13); if (k < 0) return; if (b.f[k]) return hint(p, "This field is taken", 1); const solo = players.filter(q => q.alive && isIn(j, q)).length === 1; if (!solo && b.last === p.slot) return hint(p, "Now the other side", 1); b.last = p.slot; this.put(j, k, p); if (solo && !b.end) b.hand = now + .8; },
    },
};
/** the eye of the telescope flies where he looks. It stays over the plaza and between the jails, not under the floor */
function flyScope(p, dt) {
    const s = p.scope, a = p.pawn.GetEyeAngles(), x = a.pitch * Math.PI / 180, y = a.yaw * Math.PI / 180, on = k => p.pawn.IsInputPressed(k) ? 1 : 0, f = on(CSInputs.FORWARD) - on(CSInputs.BACK), r = on(CSInputs.RIGHT) - on(CSInputs.LEFT), u = on(CSInputs.JUMP) - on(CSInputs.DUCK);
    const go = [f * Math.cos(x) * Math.cos(y) + r * Math.sin(y), f * Math.cos(x) * Math.sin(y) - r * Math.cos(y), -f * Math.sin(x) + u], l = Math.hypot(...go), v = s.v ??= [0, 0, 0], k = Math.min(1, dt * 7); for (let i = 0; i < 3; i++) v[i] += ((l ? go[i] / l * 750 : 0) - v[i]) * k; if (Math.hypot(...v) < 1) return;
    s.at = [clamp(s.at[0] + v[0] * dt, -4200, 4200), clamp(s.at[1] + v[1] * dt, -4200, 4200), clamp(s.at[2] + v[2] * dt, 40, 3600)]; s.c.Teleport({ position: V(...s.at) });
}
/** the bowls of fire burn who stands at them or in them */
function burn(p, j) { if (now < (p.burnt ?? 0) || !j.d.burn) return; const [x, y, z] = L(j, p.at); if (z < 90 && j.d.burn.some(b => Math.hypot(b[0] - x, b[1] - y) < 44)) { p.burnt = now + .5; p.pawn.TakeDamage({ damage: 5, damageTypes: CSDamageTypes.BURN, damageFlags: CSDamageFlags.IGNORE_ARMOR }); sound("sizzle", p.at); } }
const dist = (a, b) => Math.hypot(...a.at.map((x, i) => x - b.at[i]));
function endToys(p) { if (!p.scope) return; const c = p.scope.c; p.scope = undefined; safely("scope", () => { if (p.pawn?.IsValid() && p.pawn.IsAlive()) p.pawn.SetMoveType(CSMoveType.WALK); if (c.IsValid()) c.SetMode(CustomCameraMode.DISABLED); }); }

// ---------------------------------------------------------------- prizes. Armor at once, everything that hurts or blinds some time after landing
const ITEMS = { wolf: ["weapon_taser"], spider: ["weapon_smokegrenade", "weapon_flashbang"], serpent: ["weapon_hegrenade"], kraken: ["weapon_deagle"], mask: ["weapon_flashbang"] }, power = { fire: {}, charge: {} };
function armor(p) { p.pawn.SetArmor(100); p.pawn.SetHasHelmet(true); }
function prize(j, p) { p.won = { j, pawn: p.pawn, items: ITEMS[j.name] ?? [] }; if (j.name === "dragon" || j.name === "whale") armor(p); if (j.name === "dragon") power.fire = { p, pawn: p.pawn, state: "won" }; if (j.name === "ram") power.charge = { p, pawn: p.pawn, state: "won" }; if (j.name !== "whale") hint(p, `You get it ${options.play.wake} s after landing`, 4); }
function landed(j) { for (const p of players) { const w = p.won; if (w?.j !== j || w.pawn !== p.pawn || !p.alive) continue; w.at = now + +options.play.wake; for (const f of Object.values(power)) if (f.p === p) f.at = w.at; p.pawn.Glow({ r: 255, g: 200, b: 60 }); later(5, () => { if (p.pawn.IsValid()) p.pawn.Unglow(); }); } }
function runPrizes() { for (const p of players) { const w = p.won; if (!w) continue; if (w.pawn !== p.pawn || !p.alive) { p.won = undefined; continue; } if (!w.at || now < w.at) continue; p.won = undefined; if (!w.items.length) continue; for (const n of w.items) p.pawn.GiveNamedItem(n, false); big(p, "YOUR PRIZE", { wolf: "taser", spider: "smoke and bang", serpent: "grenade", kraken: "Deagle, 3 bullets", mask: "bang" }[w.j.name], 2); sound("coin", p.at); if (w.j.name === "kraken") later(.1, () => { const d = p.pawn.IsValid() && p.pawn.FindWeapon("weapon_deagle"); if (d) { d.SetClipAmmo(3); d.SetReserveAmmo(0); } }); } }
const breathOff = () => { for (let i = 0; i < 6; i++) tell("breath_" + i, "Stop"); };
function ready(f, name, what) { if (!f.p) return false; if (!alive(f.p) || f.p.pawn !== f.pawn) { if (what === "fire") breathOff(); power[what] = {}; return false; } if (f.state === "won" && f.at && now >= f.at) { f.state = "ready"; big(f.p, name, "press R", 3); sound("growl", f.p.at); } return true; }
function runFire() {
    const f = power.fire; if (!ready(f, "FIRE BREATH", "fire")) return; const p = f.p;
    if (f.state === "ready" && p.pawn.WasInputJustPressed(CSInputs.RELOAD)) { f.state = "burn"; f.end = now + 3; f.next = 0; sound("fire", p.at); sound("growl", p.at); for (let i = 0; i < 6; i++) tell("breath_" + i, "Start"); }
    if (f.state !== "burn") return; if (now >= f.end) { power.fire = {}; breathOff(); return; }
    const a = p.pawn.GetEyeAngles(), x = a.pitch * Math.PI / 180, y = a.yaw * Math.PI / 180, d = [Math.cos(x) * Math.cos(y), Math.cos(x) * Math.sin(y), -Math.sin(x)], q = p.pawn.GetEyePosition(), e = [q.x, q.y, q.z], hit = Instance.TraceLine({ start: V(...e), end: V(...e.map((v, i) => v + d[i] * 280)), ignorePlayers: true }), far = 280 * hit.fraction;
    for (let i = 0; i < 6; i++) { const l = Math.min(far, 45 + 45 * i); for (const b of named("breath_" + i)) b.Move({ position: V(...e.map((v, k) => v + d[k] * l - (k === 2 ? 22 : 0))) }); }
    if (now < f.next) return; f.next = now + .1;
    for (const o of players) if (o !== p && o.alive && o.team !== p.team) { const m = add(o.at, [0, 0, 40]).map((v, i) => v - e[i]), l = Math.hypot(...m); if (l > 290 || l > 30 && m.reduce((s, v, i) => s + v * d[i], 0) / l < .82) continue; const t = Instance.TraceLine({ start: V(...e), end: V(...add(o.at, [0, 0, 40])), ignorePlayers: true }); if (t.fraction > .98) o.pawn.TakeDamage({ damage: 2, damageTypes: CSDamageTypes.BURN, damageFlags: CSDamageFlags.IGNORE_ARMOR, attacker: p.pawn, inflictor: p.pawn }); }
}
function runCharge() {
    const f = power.charge; if (!ready(f, "CHARGE", "charge")) return; const p = f.p;
    if (f.state === "ready" && p.pawn.WasInputJustPressed(CSInputs.RELOAD) && !p.frozen && power.fire.state !== "burn") { const y = p.pawn.GetEyeAngles().yaw * Math.PI / 180; Object.assign(f, { state: "run", end: now + .6, d: [Math.cos(y), Math.sin(y)], hit: new Set() }); sound("growl", p.at); sound("wind", p.at); }
    if (f.state !== "run") return; if (now >= f.end) { power.charge = {}; return; } p.pawn.Teleport({ velocity: V(f.d[0] * 850, f.d[1] * 850, Math.min(0, p.pawn.GetAbsVelocity().z)) });
    for (const o of players) if (o !== p && o.alive && !o.frozen && !f.hit.has(o.slot) && dist(o, p) < 80) { f.hit.add(o.slot); const m = [o.at[0] - p.at[0], o.at[1] - p.at[1]], l = Math.hypot(...m) || 1; o.pawn.Teleport({ velocity: V((m[0] / l + f.d[0]) * 380, (m[1] / l + f.d[1]) * 380, 300) }); sound("land", o.at); }
}

// ---------------------------------------------------------------- the rest
function runPeople(dt) {
    for (const p of players) {
        if (!p.alive) { endToys(p); continue; } const j = jailOf(p); if (j && p.team === 2) p.home = j; if (p.fresh !== false) { p.fresh = false;          // new in the round: he stands where the map file has his jail, bring him to where it hangs now
             const b = p.team === 2 && born.findIndex(q => isIn(q, p)); if (b !== false && b >= 0 && JAILS[b].phase === "up") { const q = JAILS[b]; move(p, W(q, L(born[b], p.at)), Math.atan2(...((l) => [-l[1], -l[0]])(L(born[b], p.at))) * 57.2958 + q.face); p.home = q; continue; } }
        if (p.frozen || p.pawn.IsNoclipping()) continue; if (p.scope) flyScope(p, dt); if (j) burn(p, j); if (!alive(p)) continue;
        if (p.at[2] < -420) { move(p, pick(MAP.back), 90); continue; } if (p.at[2] > 700 && p.team === 2 && p.home?.phase === "up" && p.at[2] < p.home.at[2] - 420) { goIn(p, p.home); continue; }
        if (p.bot || !useKey(p) || p.menu) continue; if (aimOff(p, MAP.open, 120) < 34) { allowed(p) ? openAll(p) : hint(p, "Only guards can open"); continue; } if (p.scope) endToys(p); else if (j && aimOff(p, j.sign, 110) >= 34) GAMES[j.name].use?.(j, p);
    }
    for (const j of JAILS) safely("idle " + j.name, () => GAMES[j.name].idle?.(j)); const up = JAILS.filter(j => j.phase === "up"), wait = Math.ceil(Math.min(...up.map(waitFor))), t = !up.length ? "ALL OPEN" : wait > 0 ? String(wait) : "OPEN ALL"; if (t !== lobby.open) { lobby.open = t; tell("open_text", "SetMessage", t); }
}
function runScreens() {
    for (const p of players) { const j = JAILS.find(q => q.g.phase === "play" && q.g.list.includes(p)); css(p, "gold", "Off", !j); if (!j) continue; const [state, own, other, look] = GAMES[j.name].text(j, j.g, p); css(p, "gold", "Stir", look === "Stir"); css(p, "gold", "Look", look === "Look"); say(p, "state", state); say(p, "own", own); say(p, "best", other); say(p, "left", String(Math.max(0, Math.ceil(j.g.end - now)))); }
}
const goIn = (p, j, i = 0) => { const s = j.d.spawn[i % j.d.spawn.length]; move(p, W(j, [s[0], s[1], 4]), Math.atan2(-s[1], -s[0]) * 57.2958 + j.face); p.home = j; };
/** the jail is up again and closed, its game can be played again. alone = only this one, over its own dock */
function lift(j, alone = false) { if (j.g.phase !== "off") finish(j, []); thaw(j); if (alone) { j.at = [j.d.dock[0], j.d.dock[1], j.path[0][2]]; j.face = born[j.i].face; } else hang(j); Object.assign(j, { alone, phase: "up", doors: 0, goal: 0, since: now, done: false, over: {}, g: { phase: "off" }, dark: false, wild: 1, wheel: 0, b: undefined, shown: {}, k0: 0, k1: 0, k2: 0, k3: 0, tune: undefined, down: {} }); place(j, true); clear(j); }
function clear(j) { if (j.g.phase !== "off") return; j.shown = {}; GAMES[j.name].clean?.(j); if (j.name === "ram") vis(j, "signal", false); if (j.name === "moth") vis(j, "glow", !j.dark); if (j.name === "hand" && !j.b?.f.some(Boolean)) GAMES.hand.fresh(j); if (!j.dark) lamp(j); }
/** somebody goes away in the middle of a game: the others play on, alone it just stops */
function leave(p) { for (const j of JAILS) { const g = j.g; if (g.phase === "off" || !g.list.includes(p)) continue; g.list = g.list.filter(q => q !== p); if (g.list.length) continue; g.phase = "off"; safely("clean " + j.name, () => GAMES[j.name].clean?.(j, g)); lamp(j); } p.m_big = (p.m_big ?? 0) + 1; css(p, "big", "Off"); }
function visit(p, n) { const j = byName(n); if (!j) return; leave(p); menu(p, false); endToys(p); if (p.frozen) { p.frozen = undefined; p.pawn.SetMoveType(CSMoveType.WALK); } if (j.phase !== "up") lift(j, true); else if (j.done) { j.done = false; j.since = now; clear(j); } p.bet = false; goIn(p, j); hint(p, `${n.toUpperCase()}: starts in 3 s`, 2.5); if (p.team !== 2) hint(p, "Only T can play", 3); }
function newRound() {
    const carry = players.filter(p => p.alive && p.team === 2).map(p => [p, JAILS.find(j => j.phase === "up" && isIn(j, p))]).filter(q => q[1]).map(([p, j]) => [p, j, L(j, p.at)]);
    newPlan(); for (const p of people.values()) { p.fresh = true; if (p.frozen?.pawn?.IsValid()) safely("free", () => p.frozen.pawn.SetMoveType(CSMoveType.WALK)); endToys(p); Object.assign(p, { frozen: undefined, gold: 0, won: undefined, bet: false, home: undefined }); } power.fire = {}; power.charge = {}; lobby.open = undefined; JAILS.forEach(j => { j.g = { phase: "off" }; lift(j); }); for (const [p, j, l] of carry) { p.fresh = false; move(p, W(j, l)); p.home = j; } later(5, check);
}
const game_ = {
    near: () => true, help: ["Every jail holds a monster. Most have a fast game for a prize.", "It starts by itself. The text in the middle says what to do.", "E is the only key: gong, organ, egg, masks, telescope ...", "After 25 s the guards can open. The jails dance and land.", "Prizes that hurt come some seconds after landing.", "Test: E on the golden words over the door, or write a name (wolf) in the chat."],
    about: () => "TEST brings you into any jail and starts its game. Or write its name in the chat: wolf, whale, eye ...", start: p => { const j = jailOf(p); j ? (j.phase === "up" ? start(j, p) : visit(p, j.name)) : hint(p, "Go into a jail first: TEST"); }, stop: () => JAILS.forEach(j => j.g.phase !== "off" && finish(j, [])), changed() {}, locked: () => false, abort: newRound, reset: () => { for (const j of JAILS) { if (j.phase === "up") place(j, true); clear(j); } breathOff(); },
    spawned: p => { p.fresh = true; if (p.pawn.GetMoveType() === CSMoveType.NONE) p.pawn.SetMoveType(CSMoveType.WALK); p.frozen = undefined; if (p.team === 2 && now - Math.min(...JAILS.map(j => j.since)) > 5) { p.fresh = false; const j = JAILS.find(q => q.phase === "up"); j ? goIn(p, j, random(0, 3)) : move(p, pick(MAP.back), 90); } }, left: p => { leave(p); for (const k of ["fire", "charge"]) if (power[k].p === p) { power[k] = {}; if (k === "fire") breathOff(); } },
    tick: { jails: runJails, games: runGames, prizes: runPrizes, fire: runFire, charge: runCharge, people: runPeople, screens: runScreens },
    tests: { ...Object.fromEntries(JAILS.map(j => ["go" + j.name, p => visit(p, j.name)])), cts: () => { for (let i = 0; i < 3; i++) Console.ServerCommand("bot_add_ct"); }, fire: p => { power.fire = { p, pawn: p.pawn, state: "ready" }; hint(p, "press R"); }, charge: p => { power.charge = { p, pawn: p.pawn, state: "ready" }; hint(p, "press R"); }, open: () => { JAILS.forEach(j => { if (j.phase === "up") j.since = -99; }); openAll(); }, again: () => Console.ServerCommand("mp_restartgame 1") },
};
Instance.OnPlayerChat(({ player, text }) => { const n = text.trim().toLowerCase().replace(/^[!/.]/, ""), p = DEBUG && player && people.get(player.GetPlayerSlot()); if (p && alive(p) && byName(n)) safely("chat", () => visit(p, n)); });
Instance.OnScriptInput("check", check); Instance.OnScriptInput("open", () => game_.tests.open()); run();
