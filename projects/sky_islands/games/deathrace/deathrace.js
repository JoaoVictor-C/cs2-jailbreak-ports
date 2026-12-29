// Timer deathrace. Two tracks: CLASSIC (5 lanes over a pit) and SKY CLIMB (7 stages up into the air and down again). Every stage has several parts, every race mixes a new course. Places come from build_deathrace.py.
import { Instance, Console, Entities, CSInputs, CSDamageTypes, CSDamageFlags, CustomCameraMode, CSMoveType } from "cs_script/point_script";

const GAME = "deathrace", MAP = /*MAPDATA*/{};
const DEBUG = true;             // tab TEST, bots that play, dead players come back
const O = [0, 0, 0];            // middle of the island. The final map moves it. (The trains and their tracks are entities of the map)
// one number per level. BEAT = seconds of one color (music.py has the same numbers), BOTH = so long both are solid at a switch, ARM = degrees per second, FIST = seconds there and back, CRUMBLE = so long an orange block holds, SHINE = every so many seconds the good glass shines
const LEVELS = ["easy", "medium", "hard", "extreme", "insane"], BEAT = [3, 2.4, 1.9, 1.5, 1.3], BOTH = [.65, .55, .48, .42, .38], SLIDE = [90, 110, 130, 150, 170], ARM = [75, 95, 120, 145, 165], FIST = [3, 2.6, 2.2, 1.9, 1.7], CRUMBLE = [1.15, 1, .85, .75, .7], SHINE = [4, 8, 14, 0, 0], BEAM = [90, 120, 150, 180, 205], BARREL = [130, 160, 190, 220, 245], CABLE = [240, 280, 320, 360, 400];
const FASTER = [1, 1, .78, .6, 1];      // beat 0 = two colors, 1 2 3 = the three parts of the sprint, 4 = three colors
const COLOR = MAP.colors.map(c => c.slice(1)), NAME = MAP.colors.map(c => c[0]), GOLD = [255, 196, 60];
const PLAY = [["level", "Level", LEVELS], ["track", "Track", MAP.tracks.map(t => t.name)], ["course", "Course", ["new every race", "keep this one"]], ["safe", "Who is safe", ["first half", "all but one", "first 5", "first 3", "only the first"]], ["damage", "Damage for the others", ["none", "25", "50", "deadly"], "50"], ["limit", "Time limit", ["2 min", "3 min", "4 min", "6 min", "10 min"], "6 min"]];
const ADV = [["beat", "Time per color", ["60%", "80%", "100%", "125%", "150%"], "100%"], ["both", "Both solid", ["auto", "short", "long"]], ["size", "Blocks", ["auto", "big", "small"]], ["slide", "Machines", ["auto", "slow", "fast"]], ["crumble", "Orange blocks", ["auto", "slow", "fast"]], ["boxes", "Power-ups", ["on", "off"]], ["fall", "Damage of a fall", ["0", "5", "10", "25"]], ["bhop", "Bhop (hold jump)", ["on", "off"]], ["ticks", "Sound of the beat", ["music", "soft ticks", "off"]], ["winner", "Winner camera", ["on", "off"]]];
const MODS = [["hidden", "NO GHOSTS", "You only see the blocks that are solid now. Remember the way."], ["moon", "LOW GRAVITY", "Everybody jumps high and lands late."], ["third", "THIRD PERSON", "Players see themselves from behind."], ["dark", "NO CLOCK", "The white fields on the blocks are gone. Listen to the music."]];
/*INCLUDE ../core.js*/

// ---------------------------------------------------------------- places. A stage: s = way from its start, u = across, h = height over its line
const trackOf = p => p.at[0] > MAP.sky / 2 ? 1 : 0, isNear = p => p.at[0] > -1200 && p.at[0] < MAP.sky + 1700 && Math.abs(p.at[1]) < 1700 && p.at[2] < 1500 && p.at[2] > -900;
const sOf = (f, p) => f[3] * (p.at[f[2]] - f[f[2]]), uOf = (f, p) => p.at[1 - f[2]] - f[1 - f[2]], heightAt = (q, s) => q.z[0] + (q.z[1] - q.z[0]) * clamp(s / q.f[4], 0, 1);
const place = (f, s, u, z) => f[2] ? [f[0] + u, f[1] + f[3] * s, z] : [f[0] + f[3] * s, f[1] + u, z], speedOf = (f, s, u, z) => f[2] ? V(u, f[3] * s, z) : V(f[3] * s, u, z), alongOf = (f, v) => f[3] * (f[2] ? v.y : v.x);
for (const q of MAP.pieces) q.f = MAP.tracks[q.track].stages[q.stage].f;
const parts = MAP.tracks.map((t, k) => t.stages.map((_, i) => MAP.pieces.filter(q => q.track === k && q.stage === i))), course = parts.map(t => t.map(l => l[0])), current = () => MAP.tracks.findIndex(t => t.name === options.play.track);
const active = q => course[q.track][q.stage] === q, codeOf = t => course[t].map(q => q.id[2].toUpperCase()).join(""), namesOf = t => course[t].map(q => q.name.toLowerCase()).join(", "), all = () => course.flat();
const stagesOf = p => MAP.tracks[trackOf(p)].stages, stageNo = p => Math.min(p.cp ?? 0, stagesOf(p).length - 1);
function stageAt(p) { const list = stagesOf(p), here = k => { const { f, z } = list[k], s = sOf(f, p); return s > -150 && s < f[4] + 30 && Math.abs(uOf(f, p)) < 260 && p.at[2] > Math.min(...z) - 160 && p.at[2] < Math.max(...z) + 260; }, k = stageNo(p); if (here(k)) return k; const other = list.findIndex((_, i) => here(i)); return other < 0 ? k : other; }

// ---------------------------------------------------------------- the beat
const level = () => LEVELS.indexOf(options.play.level), size = () => options.adv.size === "auto" ? (level() < 2 ? 0 : 1) : options.adv.size === "big" ? 0 : 1, pace = () => ({ auto: 1, slow: .7, fast: 1.4 }[options.adv.slide]);
const beatTime = b => BEAT[level()] * FASTER[b] * parseInt(options.adv.beat) / 100, bothTime = b => Math.min(beatTime(b) * .45, BOTH[level()] * { auto: 1, short: .6, long: 1.6 }[options.adv.both] * Math.max(.85, FASTER[b])), colorsOf = b => b === 4 ? 3 : 2;
function beatNow(b) { const long = beatTime(b), t = now / long, n = Math.floor(t), part = t - n, k = colorsOf(b); return { color: n % k, next: (n + 1) % k, part, left: (1 - part) * long, both: (1 - part) * long < bothTime(b) }; }      // color = whose turn, left = seconds until it goes. "both" = the next one is solid already
const isSolid = (b, color) => { const q = beatNow(b); return q.color === color || q.both && q.next === color; };


function newCourse(track, list) { list.forEach((k, i) => course[track][i] = parts[track][i][k % parts[track][i].length]); refresh(); }
function mixCourse(track) {       // hard parts only from hard on. Insane: always the hard part, where there is one. Never the same course twice
    if (options.play.course === "keep this one") return refresh(); const was = codeOf(track); let list, tries = 0; do list = parts[track].map(l => { const hard = l.filter(q => q.hard), soft = l.filter(q => !q.hard); return l.indexOf(pick(level() === 4 && hard.length ? hard : level() < 2 ? soft : l)); }); while (list.map((k, i) => parts[track][i][k].id[2].toUpperCase()).join("") === was && tries++ < 20); newCourse(track, list);
}
function refresh() { state.size = -1; state.color = undefined; game.boardAt = undefined; for (const q of MAP.pieces) { if (q.tiles[0]?.glass) glass[q.id] = Array.from({ length: 1 + Math.max(...q.tiles.map(t => t.row)) }, () => random(0, 1)); if (q.cable.length) newStops(q); if (active(q)) tell("name_" + q.track + q.stage, "SetMessage", q.name); } }
const state = { solid: {}, plates: {}, tone: {}, curtain: {}, size: -1 }, glass = {}, stops = {}, tiles = new Map(), boxes = new Map();
function newStops(q) { let free = 1; const c = q.cable[0]; stops[q.id] = Array.from({ length: c.rows }, (_, r) => { if (r) free = clamp(free + random(-1, 1), 0, 2); const others = [0, 1, 2].filter(k => k !== free), one = pick(others); return [0, 1, 2].map(k => k !== free && (level() > 1 || k === one)); }); }       // the free cable moves at most one to the side, so there is always a way
function lifted(p, r, z) {       // nobody gets stuck in a block that appears: a little too low = lifted, else he falls on
    const d = p.at[2] - z; if (!p.alive || d >= 0 || d < -88 || p.at[0] < r[0] - 16 || p.at[0] > r[2] + 16 || p.at[1] < r[1] - 16 || p.at[1] > r[3] + 16) return; const v = p.pawn.GetAbsVelocity(), to = z + (d > -24 ? 1 : -90); p.pawn.Teleport({ position: V(O[0] + p.at[0], O[1] + p.at[1], O[2] + to), velocity: V(v.x, v.y, Math.min(0, v.z)) }); p.at[2] = to;
}
function setSolid(key, blocks, on) { if (state.solid[key] === on) return; const was = state.solid[key]; state.solid[key] = on; flip("b_" + key, on); if (on && was !== undefined) for (const p of players) for (const q of blocks) lifted(p, q.r, q.z); }
const known = new Map(), flip = (name, on = true) => { if (known.get(name) === !!on) return; known.set(name, !!on); show(name, on); };        // only what really changes goes to the game: a new course sent 1000 orders in one tick
const PIECE = Object.fromEntries(MAP.pieces.map(q => [q.id, q])), SETS = MAP.sets.map(([id, size, beat, color]) => ({ q: PIECE[id], size, beat, color, key: `${id}${size}_${beat}_${color}`, blocks: PIECE[id].blocks[size].filter(q => q.beat === beat && q.color === color) }));
const LIKE = { pads: "pad", arms: "arm", fists: "fist", barrels: "barrel", beams: "beam", curtains: "posts" }, tileColor = t => t.glass ? [150, 225, 255] : [255, 140, 40];
function setUp(s, ghosts, clock) {       // shows the parts of this course, hides the others
    state.size = s; state.solid = {}; state.plates = {}; state.tone = {}; state.curtain = {}; state.ghosts = ghosts; state.sets = SETS.filter(q => q.size === s && active(q.q)); const on = new Set(state.sets);
    for (const q of SETS) { if (!on.has(q)) { flip("b_" + q.key, false); for (let k = 0; k < 4; k++) flip(`q_${q.key}_${k}`, false); } flip("g_" + q.key, on.has(q) && ghosts); }
    for (const q of MAP.pieces) {
        const yes = active(q); if (q.solid.length) flip("solid_" + q.id, yes); for (const [kind, name] of Object.entries(LIKE)) q[kind].forEach((_, i) => flip(`${name}_${q.id}_${i}`, yes)); if (q.ramp.length) flip("ramp_" + q.id, yes); if (q.fists.length) flip("rails_" + q.id, yes);
        q.tiles.forEach((t, i) => { flip(`tile_${q.id}_${i}`, yes); tint(`tile_${q.id}_${i}`, tileColor(t)); }); if (q.box.length) flip("box_" + q.id, yes && options.adv.boxes === "on"); q.curtains.forEach((_, i) => flip(`curtain_${q.id}_${i}`, false)); q.ladders.forEach((_, i) => { flip(`ladder_${q.id}_${i}`, false); flip(`ladghost_${q.id}_${i}`, yes); });
        if (q.cable.length) { flip("cable_" + q.id, yes); stops[q.id].forEach((row, r) => row.forEach((b, k) => flip(`stop_${q.id}_${r}_${k}`, yes && b))); } if (q.surf.length) for (const z of [0, 1]) flip(`surf_${q.id}${z}`, yes && z === s);
    }
    tiles.clear(); boxes.clear();
}
function runBeat() {
    const s = size(), ghosts = !options.mods.has("hidden"), clock = !options.mods.has("dark"); if (state.size !== s) setUp(s, ghosts, clock);
    if (state.ghosts !== ghosts) { state.ghosts = ghosts; for (const q of state.sets) flip("g_" + q.key, ghosts); }
    for (const { key, beat, color, blocks } of state.sets) {
        const q = beatNow(beat), mine = q.color === color, on = mine || q.both && q.next === color; setSolid(key, blocks, on);
        const plates = !on || !clock ? 0 : mine ? 4 - Math.floor(q.part * 4) : 4; if (state.plates[key] !== plates) { const was = state.plates[key]; state.plates[key] = plates; for (let k = 0; k < 4; k++) if (was === undefined || (k >= 4 - was) !== (k >= 4 - plates)) flip(`q_${key}_${k}`, k >= 4 - plates); }
        const blink = mine && q.both && Math.floor(q.left * 8) % 2 === 0; if (state.tone[key] !== blink) { state.tone[key] = blink; tint("b_" + key, blink ? [255, 255, 255] : COLOR[color]); }        // it blinks white before it goes
    }
    const q = beatNow(0); for (const m of all()) {
        m.ladders.forEach((l, i) => { const key = `ladder_${m.id}_${i}`, mine = q.color === l.color, on = mine || q.both, blink = mine && q.both && Math.floor(q.left * 8) % 2 === 0; if (state.solid[key] !== on) { state.solid[key] = on; flip(key, on); } if (state.tone[key] !== blink) { state.tone[key] = blink; tint(key, blink ? [255, 255, 255] : COLOR[l.color]); } });
        m.curtains.forEach((l, i) => { const key = `curtain_${m.id}_${i}`, on = q.color === l.color, soon = !on && q.both && Math.floor(q.left * 8) % 2 === 0; if (state.curtain[key]?.on !== on) { state.curtain[key] = { on, since: now }; flip(key, on); } if (state.tone[key] !== soon) { state.tone[key] = soon; tint(`posts_${m.id}_${i}`, soon ? [255, 60, 60] : [190, 80, 255]); } });
    }
    if (state.color !== q.color) { const first = state.color === undefined; state.color = q.color; if (!game.party) lights(COLOR[q.color], 1.5); if (!first) music(); }
    if (options.adv.ticks !== "off") for (const b of [1, 2, 3]) { const t = beatNow(b); if ((state.heard ??= {})[b] === t.color) continue; const first = state.heard[b] === undefined; state.heard[b] = t.color; const p = players.find(p => p.alive && !p.bot && p.beat === b); if (p && !first) sound(t.color ? "wood" : "wood2", p.at); }       // the sprint has its own quick beat
}
function music() {       // one bar per color. The bar starts exactly with the switch and its last notes run up to the next one
    const T = beatTime(0), turn = Math.floor(now / T) % 8; for (const k of [0, 1]) { if (!players.some(p => p.alive && !p.bot && near(p) && trackOf(p) === k)) continue; const at = k ? [MAP.sky, 0, 300] : [0, 0, 80]; if (options.adv.ticks === "music") { const l = BEAT.findIndex(t => t <= T + .05); sound(`m${l < 0 ? 4 : l}_${turn}`, at); } else if (options.adv.ticks === "soft ticks") sound(turn % 2 ? "wood" : "wood2", players.find(p => p.alive && !p.bot && trackOf(p) === k).at); return; }
}

// ---------------------------------------------------------------- glass and orange blocks. tiles = what is broken or about to break
const inRect = (p, r, z, d = 14) => { const h = p.at[2] - z; return p.at[0] > r[0] - d && p.at[0] < r[2] + d && p.at[1] > r[1] - d && p.at[1] < r[3] + d && h > -6 && h < (p.bounced ? 16 : 6); };
function runTouch() {        // who holds jump is on the floor for less than a tick, GetGroundEntity does not see it. But he falls in one tick and goes up in the next: that is a landing too
    for (const p of players) { if (!p.alive || !near(p)) { p.touch = p.bounced = false; continue; } const z = p.pawn.GetAbsVelocity().z, on = grounded(p); p.bounced = !on && p.fallen < -40 && z > 60 && now > (p.padAt ?? 0) && now > (p.thrownAt ?? 0); p.touch = on || p.bounced; p.fallen = on ? 0 : z; if (now < (p.sink ?? 0)) sink(p); }
}
function sink(p) { const v = p.pawn.GetAbsVelocity(); p.pawn.Teleport({ velocity: V(clamp(v.x, -40, 40), clamp(v.y, -40, 40), Math.min(v.z, -260)) }); }      // the block under him broke: no jump saves him
const breaks = p => { p.sink = now + .4; p.fly = p.steer = undefined; p.touch = false; sink(p); };
// CRUMBLE: in every row one block is red, a new choice with every color. WARN = so long before it blinks
const WARN = .8, hotAt = (q, row, t) => { const x = Math.sin(Math.floor(t / beatTime(0)) * 12.9898 + row * 78.233 + q.stage) * 43758.5453; return x - Math.floor(x) < .5 ? 0 : 1; };
const pairs = {}, pairOf = (q, i) => (pairs[q.id] ??= q.tiles.map((t, k) => q.tiles.slice(0, k).some(o => o.row === t.row) ? 1 : 0))[i], RED = [255, 30, 50], ORANGE = [255, 140, 40];
function runTiles() {
    for (const q of all()) if (q.tiles.length) {
        const good = q.tiles[0].glass && glass[q.id], turn = now % beatTime(0);
        for (const p of players) if (p.alive && near(p) && trackOf(p) === q.track && p.touch) q.tiles.forEach((t, i) => {
            const key = q.id + "_" + i; if (tiles.has(key) && (good || tiles.get(key).gone)) return; const hot = !good && turn > .2 && hotAt(q, t.row, now) === pairOf(q, i);
            if (hot && inRect(p, t.r, t.z, 5) || good && good[t.row] !== t.col && inRect(p, t.r, t.z)) { tiles.set(key, { t, fall: now, back: now + (good ? game.on ? 1e9 : 6 : 2.6) }); breaks(p); if (!good) sound("glass", p.at); return; }       // at once, also for somebody who hops on. In a race broken glass stays broken: who is behind sees the way
            if (good || tiles.has(key) || !inRect(p, t.r, t.z)) return; const hold = CRUMBLE[level()] * { auto: 1, slow: 1.5, fast: .7 }[options.adv.crumble]; tiles.set(key, { t, fall: now + hold, back: now + hold + 2.6 }); sound("crumble", p.at);
        });
        if (good) { const every = SHINE[level()], on = every > 0 && now % every < .7; if (on !== !!state["shine" + q.id]) { state["shine" + q.id] = on; q.tiles.forEach((t, i) => { if (good[t.row] === t.col) tint(`tile_${q.id}_${i}`, on ? [255, 255, 255] : tileColor(t)); }); } }
        else q.tiles.forEach((t, i) => { const key = q.id + "_" + i, me = pairOf(q, i), hot = hotAt(q, t.row, now) === me, soon = !hot && beatTime(0) - turn < WARN && hotAt(q, t.row, now + WARN) === me, half = Math.floor(now * 10) % 2, look = hot ? 1 : soon ? 2 + half : tiles.has(key) ? 4 + half : 0; if (state.tone[key] !== look) { state.tone[key] = look; tint("tile_" + key, look === 1 || look === 3 ? RED : look === 5 ? [255, 255, 255] : ORANGE); } });       // red = breaks at once, orange and red = will be red, orange and white = is breaking
    }
    for (const [key, t] of tiles) {
        const name = "tile_" + key, me = t.t; if (!t.gone && now >= t.fall) { t.gone = true; flip(name, false); if (me.glass) sound("glass", [(me.r[0] + me.r[2]) / 2, (me.r[1] + me.r[3]) / 2, me.z]); }
        if (now >= t.back || t.back > 1e8 && !game.on) { tiles.delete(key); if (me.glass) tint(name, tileColor(me)); flip(name); for (const p of players) lifted(p, me.r, me.z); }
    }
}

// ---------------------------------------------------------------- machines: only pictures that the script moves, who touches one is thrown off or sent back. Nothing can get stuck in them
const glide = (name, at, angles, jump) => { const o = { position: V(...add(O, at)), angles: { pitch: 0, yaw: 0, roll: 0, ...angles } }; for (const e of named(name)) jump ? e.Teleport(o) : e.Move(o); };
const armAngle = m => (m.back ? -1 : 1) * (now * ARM[level()] * pace() + m.turn), fistAt = m => m.swing * Math.sin((now * pace() / FIST[level()] + m.turn) * 2 * Math.PI);
const rolling = (q, m, speed) => { const x = now * speed * pace() / q.f[4] + m.turn, pass = Math.floor(x); return { s: (1 - (x - pass)) * q.f[4], pass, u: [-72, 0, 72][(pass * 7 + Math.round(m.turn * 12) * 5) % 3] }; };
function thrown(p, v) { if (now < (p.thrownAt ?? 0)) return; p.thrownAt = now + .6; p.fly = undefined; p.steer = undefined; p.pawn.Teleport({ velocity: v }); sound("hit", p.at); message(p, "edge", .2); }
function zapped(p) { if (now < (p.thrownAt ?? 0)) return; p.thrownAt = now + .6; sound("zap", p.at); fell(p, true); }
function runMachines() {
    for (const q of all()) {
        if (!(q.arms.length || q.beams.length || q.barrels.length)) continue; const f = q.f, z0 = q.z[0], list = players.filter(p => { if (!p.alive || !near(p) || trackOf(p) !== q.track) return false; const s = p.s_ = sOf(f, p); p.u_ = uOf(f, p); p.h_ = p.at[2] - heightAt(q, s); return s > -20 && s < f[4] + 20 && Math.abs(p.u_) < 135 && p.h_ > -22 && p.h_ < 110; });
        q.arms.forEach((m, i) => {
            const a = armAngle(m), rad = a * Math.PI / 180, dx = Math.cos(rad), dy = Math.sin(rad), turn = m.back ? -1 : 1; glide(`arm_${q.id}_${i}`, m.at, { yaw: a % 360 });
            for (const p of list) { const x = p.at[0] - m.at[0], y = p.at[1] - m.at[1], along = x * dx + y * dy, side = -x * dy + y * dx, k = (Math.sign(along) || 1) * turn; if (Math.abs(along) < m.long + 12 && Math.abs(side) < 20 && p.h_ < 24) { const out = Math.sign(p.u_) || 1; thrown(p, speedOf(f, alongOf(f, V(-dy * k * 120, dx * k * 120, 0)), out * 430, 230)); } }       // always off the floor to the side, never only backwards
        });
        q.fists.forEach((m, i) => { const at = fistAt(m); glide(`fist_${q.id}_${i}`, place(f, m.s, at, m.at[2])); for (const p of list) if (Math.abs(p.s_ - m.s) < m.half[0] + 15 && Math.abs(p.u_ - at) < m.half[1] + 15 && p.h_ < 74) thrown(p, speedOf(f, 0, (Math.sign(p.u_ - at) || 1) * 450, 230)); });
        q.beams.forEach((m, i) => { const r = rolling(q, m, BEAM[level()]); glide(`beam_${q.id}_${i}`, place(f, r.s, 0, z0), {}, m.pass !== r.pass); m.pass = r.pass; for (const p of list) if (Math.abs(p.s_ - r.s) < 16 && p.h_ < 18 && p.s_ > 20) zapped(p); });
        q.curtains.forEach((m, i) => { const c = state.curtain[`curtain_${q.id}_${i}`]; if (c?.on && now - c.since > .12) for (const p of list) if (Math.abs(p.s_ - (m.s[0] + m.s[1]) / 2) < 17) zapped(p); });
        q.barrels.forEach((m, i) => { const r = rolling(q, m, BARREL[level()]), spin = r.s / 18 * 180 / Math.PI % 360; glide(`barrel_${q.id}_${i}`, place(f, r.s, r.u, heightAt(q, r.s) + 18), f[2] ? { roll: spin } : { pitch: spin }, m.pass !== r.pass); m.pass = r.pass; for (const p of list) if (Math.abs(p.s_ - r.s) < 30 && Math.abs(p.u_ - r.u) < 48 && p.h_ < 34) thrown(p, speedOf(f, -330, (Math.sign(p.u_ - r.u) || 1) * 330, 230)); });
    }
}

// ---------------------------------------------------------------- pink pads and blocks that throw you on: always the same arc, so you know where you land. In the air A and D steer
const RISE = 480, STEER = 170, gravity = p => options.mods.has("moon") && racing(p) ? 320 : 800;
const landing = (q, s) => q.blocks[size()].find(b => s > b.s[0] - 5 && s < b.s[1] + 5)?.z ?? q.z[1];
function toSide(p, f, pressed) { const c = pressed ? k => p.pawn.WasInputJustPressed(k) : k => p.pawn.IsInputPressed(k), d = (c(CSInputs.RIGHT) ? 1 : 0) - (c(CSInputs.LEFT) ? 1 : 0); if (!d) return 0; const y = p.pawn.GetEyeAngles().yaw * Math.PI / 180, right = [Math.sin(y), -Math.cos(y)][1 - f[2]]; return Math.abs(right) < .2 ? 0 : d * Math.sign(right); }       // A and D as he sees it: +1 or -1 across the stage
function runPads() {
    for (const p of players) {
        if (!p.alive || !near(p)) continue; const q = course[trackOf(p)][stageAt(p)], f = q.f;
        if (p.touch) {
            if (now > (p.padAt ?? 0)) p.steer = undefined; if (now <= (p.padAt ?? 0) || !(q.pads.length)) continue; const t = q.pads.find(t => inRect(p, t.r, t.z, 10)) ?? q.blocks[size()].find(b => b.to !== undefined && isSolid(b.beat, b.color) && inRect(p, b.r, b.z, 15)); if (!t) continue;
            const g = gravity(p), z = landing(q, t.to), up = RISE * Math.sqrt(g / 800), long = (up + Math.sqrt(up * up - 2 * g * (z - t.z))) / g, u = uOf(f, p), side = t.tu === undefined ? 0 : (t.tu - (t.cu ?? 0)) / long; p.padAt = now + .4; p.fly = undefined; p.steer = { f, side: t.tu === undefined ? 0 : side }; p.pawn.Teleport({ velocity: speedOf(f, (t.to - sOf(f, p)) / long, p.steer.side, up) }); sound("launch", p.at); continue;
        }
        if (p.steer) { const v = p.pawn.GetAbsVelocity(); p.pawn.Move({ velocity: speedOf(p.steer.f, alongOf(p.steer.f, v), p.steer.side + STEER * toSide(p, p.steer.f), v.z) }); }
    }
}

// ---------------------------------------------------------------- the cable: you hang on it and it pulls you. A and D change to the next cable, red walls knock you off
function runCables() {
    for (const p of players) {
        if (!p.alive || !near(p)) { p.ride = undefined; continue; }
        if (!p.ride) { const q = course[trackOf(p)][stageNo(p)]; if (!q.cable.length || now < (p.rideOff ?? 0)) continue; const s = sOf(q.f, p), u = uOf(q.f, p); const h = p.at[2] - heightAt(q, s); if (s < -12 || s > 170 || Math.abs(u) > 140 || h > 100 || h < -110) continue; /* run, jump or fall: the cable catches everybody at the edge */ const c = q.cable[0].u; p.ride = { q, k: c.reduce((b, x, i) => Math.abs(x - u) < Math.abs(c[b] - u) ? i : b, 0) }; p.fly = undefined; p.steer = undefined; sound("launch", p.at); }
        const { q, k } = p.ride, f = q.f, c = q.cable[0], s = sOf(f, p), u = uOf(f, p); if (s > f[4] + 12 || !active(q)) { p.ride = undefined; p.rideOff = now + 1; continue; }
        const d = toSide(p, f, true); if (d) p.ride.k = clamp(k + d, 0, 2);
        if (stops[q.id].some((row, r) => row.some((b, i) => b && Math.abs(s - c.first - c.step * r) < 20 && Math.abs(u - c.u[i]) < 46))) { p.ride = undefined; p.rideOff = now + 1.5; thrown(p, speedOf(f, -200, 0, 60)); continue; }
        const v = CABLE[level()] * pace(); p.pawn.Teleport({ velocity: speedOf(f, v, clamp((c.u[p.ride.k] - u) * 14, -520, 520), v * (q.z[1] - q.z[0]) / f[4] + clamp((heightAt(q, s) + 10 - p.at[2]) * 8, -200, 200)) });
    }
}

// ---------------------------------------------------------------- power-ups
const POWERS = { jump: ["DOUBLE JUMP: jump again in the air", 3], save: ["SAVE: the pit throws you up one time", 1] };
function power(p, kind) { p.power = kind; p.uses = kind ? POWERS[kind][1] : 0; if (kind) say(p, "power", POWERS[kind][0] + (p.uses > 1 ? `, ${p.uses} left` : "")); css(p, "powerbox", "Off", !kind); }
function usePower(p) { if (--p.uses > 0) say(p, "power", `${POWERS[p.power][0]}, ${p.uses} left`); else power(p); }
function runPowers() {
    if (options.adv.boxes === "on") for (const q of all()) if (q.box.length) {
        const at = q.box[0], gone = boxes.get(q.id); if (gone) { if (now < gone) continue; boxes.delete(q.id); flip("box_" + q.id); } glide("box_" + q.id, add(at, [0, 0, 5 * Math.sin(now * 3)]), { yaw: now * 90 % 360 });
        for (const p of players) if (p.alive && !p.power && Math.hypot(p.at[0] - at[0], p.at[1] - at[1]) < 40 && Math.abs(p.at[2] + 36 - at[2]) < 56) { boxes.set(q.id, now + 7); flip("box_" + q.id, false); power(p, pick(Object.keys(POWERS))); sound("box", p.at); break; }
    }
    for (const p of players) { if (!p.power || !p.alive || !near(p)) continue; const v = p.pawn.GetAbsVelocity(); if (p.power === "jump" && !grounded(p) && !p.ride && p.at[2] > lowOf(p) + 90 && v.z < 150 && p.pawn.WasInputJustPressed(CSInputs.JUMP)) { p.pawn.Teleport({ velocity: V(v.x, v.y, 302) }); usePower(p); sound("launch", p.at); } if (p.power === "save" && p.at[2] < lowOf(p) + 60 && p.at[2] > MAP.pit + 20) { p.pawn.Teleport({ velocity: V(v.x * .5, v.y * .5, 640) }); usePower(p); sound("launch", p.at); } }
}
// two trains in lane 4. The engine moves them and carries people, the script turns them around
const sliders = MAP.sliders.map((q, i) => ({ ...q, name: "slider_" + i, to: 1, wait: 0, still: 0, x: q.ends[0] })), WAIT = .9;
const slideSpeed = () => SLIDE[level()] * pace();
function runSliders(dt) {
    for (const s of sliders) {
        const e = named(s.name)[0]; if (!e) continue; const x = e.GetAbsOrigin().x - O[0]; s.still = Math.abs(x - s.x) < .01 ? s.still + dt : 0; s.x = x;
        if (s.wait) { if (now < s.wait) continue; s.wait = 0; s.still = 0; tell(s.name, s.to ? "StartForward" : "StartBackward"); tell(s.name, "SetSpeedReal", slideSpeed()); continue; }
        if (Math.abs(x - s.ends[s.to]) < 3 || s.still > .5) { tell(s.name, "Stop"); s.wait = now + WAIT; s.to = Math.abs(x - s.ends[0]) < Math.abs(x - s.ends[1]) ? 1 : 0; }
    }
}

// ---------------------------------------------------------------- the race
const game = { on: false, count: false, party: false, runners: new Map(), done: [], began: 0, end: 0, need: 1, record: {} };
const recordKey = (l = options.play.level) => l + current() + codeOf(current()), clockText = t => `${Math.floor(t / 60)}:${(t % 60).toFixed(1).padStart(4, "0")}`, seconds = () => parseInt(options.play.limit) * 60;
const racing = p => game.on && game.runners.has(p.slot) && !p.done, on = (p, [x0, y0, x1, y1, z]) => p.at[2] > z - 6 && p.at[2] < z + 80 && p.at[0] > x0 - 14 && p.at[0] < x1 + 14 && p.at[1] > y0 - 14 && p.at[1] < y1 + 14;
const lowOf = p => Math.min(...stagesOf(p)[stageNo(p)].z) - 150;       // deeper = fallen
function backTo(p, track = trackOf(p)) { const t = MAP.tracks[track], k = Math.min(p.cp ?? 0, t.stages.length - 1), q = t.stages[k], [x, y, z] = q.back, side = random(-85, 85), away = random(-35, 35); p.ride = p.steer = p.sink = undefined; p.row = -1; move(p, k ? [x + (q.f[2] ? side : away), y + (q.f[2] ? away : side), z + 4] : [...pick(t.start)], q.yaw); }
const far = p => { const k = p.cp ?? 0, l = stagesOf(p); return p.done ? 99 : k + clamp(sOf(l[Math.min(k, l.length - 1)].f, p) / l[Math.min(k, l.length - 1)].f[4], 0, .99); };        // how far he is on the whole track
const safeCount = n => n < 2 ? 1 : clamp({ "first half": Math.ceil(n / 2), "all but one": n - 1, "first 5": 5, "first 3": 3, "only the first": 1 }[options.play.safe], 1, n - 1);
const candidates = () => { const list = players.filter(p => p.alive && near(p)), t = list.filter(p => p.team === 2); return t.length ? t : DEBUG ? list : []; };       // guards do not race. Only when João tests alone
function start(by) {
    if (game.on || game.count) return; const list = candidates(); if (!list.length) { if (by) hint(by, "Nobody is here"); return; } if (game.party) endParty(); const T = game.track = current(), track = MAP.tracks[T]; mixCourse(T); game.count = true; game.runners.clear(); game.done = []; flip("gate"); for (const p of players) if (p.alive && p.team === 3 && !list.includes(p) && trackOf(p) !== T) move(p, T ? [...pick(track.ready)] : [-300 + 60 * random(0, 10), -720, 104], T ? 0 : 90);
    mixed(list).forEach((p, i) => { p.cp = 0; p.done = false; p.falls = 0; p.place = 0; p.row = -1; p.ride = p.steer = undefined; power(p); game.runners.set(p.slot, p); move(p, track.start[i % track.start.length], 0); css(p, "race", "Off", false); });
    for (const [i, n] of [3, 2, 1].entries()) later(i + .5, () => { big(undefined, String(n), i ? namesOf(T) : `${game.runners.size} players, ${options.play.safe} ${options.play.safe === "all but one" ? "are" : "is"} safe`, .8); sound("beep"); });
    later(3.5, () => { game.count = false; refresh(); game.on = true; game.began = now; game.end = now + seconds(); game.need = safeCount(game.runners.size); flip("gate", false); sound("go"); big(undefined, "GO", options.play.level, .8); board(); }); refreshMenus();
}
function checkpoint(p, k) {
    if (p.done || k !== (p.cp ?? 0) + 1) return; const track = trackOf(p), stages = MAP.tracks[track].stages, t = now - game.began; p.row = -1; p.ride = undefined;
    if (k < stages.length) { p.cp = k; sound("check", p.at); const q = course[track][k]; result(p, true, q.name, q.tip, 2); return; }
    if (!game.on || !game.runners.has(p.slot)) { sound("finish", p.at); result(p, true, "FINISHED", "that was practice"); later(1.2, () => { if (alive(p) && !game.on && !game.count) { p.cp = 0; backTo(p); } }, "practice"); p.cp = 0; return; }
    if (game.done.length >= game.need) return;      // several in the same moment: the safe places are gone
    p.done = true; p.time = t; p.place = game.done.push(p); sound("finish", p.at); result(p, true, p.place <= game.need ? "SAFE" : "DONE", `place ${p.place}   ${clockText(t)}`, 2.5); const best = game.record[recordKey()]; if (!p.bot && options.adv.beat === "100%" && !options.mods.size && (!best || t < best.time)) { game.record[recordKey()] = { name: p.name, time: t }; if (best) hint(p, "NEW RECORD", 4); save(); }
    if (p.place === 1) big([...game.runners.values()].filter(q => q !== p), p.name, "is first", 1.5); const ready = MAP.tracks[track].ready; later(1, () => { if (alive(p) && p.done) move(p, ready[(p.place - 1) % ready.length], 270); }, "screen"); board();
}
function finish(why) {
    const losers = [...game.runners.values()].filter(p => !p.done && alive(p)), first = game.done[0]; game.on = false; board(); forget("game");
    for (const p of losers) { result(p, false, "TOO LATE", why, 3); hurt(p, DAMAGES[options.play.damage]); } game.party = true; later(5, () => { endParty(); for (const p of game.runners.values()) { p.cp = 0; p.done = false; if (alive(p) && !p.bot && p.team === 2) backTo(p); css(p, "race", "Off"); } game.runners.clear(); }, "party");
    if (first) { celebrate(first, `wins in ${clockText(first.time)}`); if (options.adv.winner === "off") camera(first, 0); } else big(undefined, "NOBODY", "reached the end", 3); refreshMenus();
}
function endParty() { game.party = false; forget("party"); for (const p of people.values()) camera(p, 0); state.color = undefined; }
function stop() { const was = game.on || game.count; forget("game"); game.on = game.count = false; if (game.party) endParty(); for (const p of game.runners.values()) { css(p, "race", "Off"); if (p.done) p.cp = 0; p.done = false; } game.runners.clear(); flip("gate", false); if (was) big(undefined, "STOPPED", "", 1.2); board(); refreshMenus(); }
const running = () => [...game.runners.values()].filter(p => !p.done && alive(p));
function runRace() {
    for (const [slot, p] of game.runners) if (!alive(p) && !p.done) { game.runners.delete(slot); css(p, "race", "Off"); }
    if (!game.on) return; const left = running();
    if (game.done.length >= game.need || !left.length) return finish("the safe places are taken"); if (now > game.end) return finish("the time is over");
}
function fell(p, quiet) { p.falls = (p.falls ?? 0) + 1; if (!quiet) sound("fall", p.at); if (racing(p)) { hurt(p, Number(options.adv.fall)); power(p); if (!alive(p)) return; message(p, "edge", .25); } backTo(p); }
// after the surf: nobody takes its speed into the last part. True = he is on (or low over) that platform
const CALM = 250; function calm(p) {
    const [x0, y0, x1, y1, z] = MAP.tracks[1].stages[5].goal; if (trackOf(p) !== 1 || p.at[0] < x0 || p.at[0] > x1 || p.at[1] < y0 - 14 || p.at[1] > y1 + 14 || p.at[2] < z - 8 || p.at[2] > z + 130) return false;
    const v = p.pawn.GetAbsVelocity(), l = Math.hypot(v.x, v.y); if (l > CALM + 5) p.pawn.Teleport({ velocity: V(v.x / l * CALM, v.y / l * CALM, v.z) }); return true;
}
function runPlayers(dt) {
    for (const p of players) {
        if (!p.alive) { camera(p, 0); continue; } if (!near(p)) continue; const track = trackOf(p), t = MAP.tracks[track], n = t.stages.length, guard = p.team === 3 && !game.runners.has(p.slot), top = track ? 560 : 60, gallery = p.at[2] > top && (track ? Math.abs(p.at[0] - MAP.sky) < 170 && p.at[1] > -350 && p.at[1] < -10 : Math.abs(p.at[1]) > 650);
        if (gallery) continue; if (p.at[2] < lowOf(p)) { fell(p); continue; }      // a fall is never a trap, for nobody
        if (game.count && game.runners.has(p.slot) && !on(p, t.first)) backTo(p);
        if (!game.count && p.touch) { for (let k = 0; k < n; k++) if (on(p, t.stages[k].goal)) checkpoint(p, k + 1); if (!racing(p) && !p.done && !guard && on(p, t.first)) p.cp = 0; }
        const slow = !p.ride && calm(p); hop(p, options.adv.bhop === "on" && !p.ride, slow ? CALM : undefined); const race = racing(p); if (race && options.mods.has("moon") && !p.ride) moon(p, dt); if (p.camera !== 2) camera(p, race && !p.bot && options.mods.has("third") ? 1 : 0);
    }
}
function ranking() { const list = [...game.runners.values()].filter(alive); return [...game.done, ...list.filter(p => !p.done).sort((a, b) => far(b) - far(a))]; }
function runScreens() {
    if (now < (game.screenAt ?? 0)) return; game.screenAt = now + 1 / 16; const order = now >= (game.rankAt ?? 0) && ranking(); if (order) { game.rankAt = now + .25; order.forEach((p, i) => p.rank = i + 1); }
    const all = order ? order.length : game.lastAll; game.lastAll = all; const secs = Math.floor(game.on ? now - game.began : 0), clock = `${Math.floor(secs / 60)}:${String(secs % 60).padStart(2, "0")}`;
    for (const p of players) {
        const runs = game.runners.has(p.slot) && p.alive, free = !runs && !game.on && !game.count && near(p) && p.alive && !(p.team === 3 && p.at[2] > 90 && !(p.cp > 0)); css(p, "race", "Off", !(runs || free)); if (!runs && !free) { p.beat = undefined; continue; }
        const k = stageAt(p), me = course[trackOf(p)][k], at = sOf(me.f, p), u = uOf(me.f, p); let best; for (const q of me.blocks[size()]) { const d = Math.max(q.s[0] - at, at - q.s[1], 0) + (at > q.s[1] ? 40 : 0) + .1 * Math.max(q.u[0] - u, u - q.u[1], 0); if (!best || d < best.d) best = { d, b: q.beat }; }      // the beat of the blocks around him
        const b = p.beat = best?.b ?? (me.ladders.length || me.curtains.length ? 0 : undefined), q = b === undefined ? undefined : beatNow(b), left = q ? Math.ceil(q.left / beatTime(b) * MAP.seg) : 0; say(p, "nowtext", !q ? me.name : me.curtains.length ? `${NAME[q.color] === "GREEN" ? "1, 3, 5" : "2, 4, 6"} ARE ON` : b === 4 ? `${NAME[q.color]}, then ${NAME[q.next]}` : NAME[q.color]); css(p, "now", "Blue", !me.curtains.length && q?.color === 1); css(p, "now", "Red", me.curtains.length > 0 || q?.color === 2); css(p, "now", "None", !q); for (let i = 0; i < MAP.seg; i++) css(p, "seg" + i, "On", i < left);
        say(p, "place", runs ? `${p.rank ?? 1}.` : "-"); say(p, "of", runs ? `of ${all}, ${game.need} safe` : "practice"); say(p, "time", runs ? clock : "-"); say(p, "lane", p.done ? "finished" : `part ${k + 1} of ${stagesOf(p).length}`);
    }
    if (order && (game.on || game.boardAt === undefined || now > game.boardAt)) { game.boardAt = now + 1; board(); }
}
function board() {       // first line and four names over the platforms
    const lines = game.on || game.party || game.count ? ranking().slice(0, 4).map((p, i) => `${i + 1}. ${p.name.slice(0, 16)}${p.done ? "  " + clockText(p.time) : ""}`) : LEVELS.filter(l => game.record[recordKey(l)]).map(l => { const q = game.record[recordKey(l)]; return `${l}: ${q.name.slice(0, 14)} ${clockText(q.time)}`; }), first = game.on || game.count ? `RACE, ${options.play.level}` : game.party ? "RESULT" : lines.length ? `BEST, ${codeOf(current())}` : "TIMER DEATHRACE"; if (!lines.length) lines.push("press E at the desk");
    [first, ...lines, "", "", "", ""].slice(0, 5).forEach((t, i) => { if ((state.board ??= [])[i] !== t) tell("board_" + i, "SetMessage", state.board[i] = t); });
}
const RECORDS = "sky deathrace 3"; function saved() { try { return JSON.parse(Instance.GetSaveData() || "{}"); } catch { return {}; } }
function save() { if (!DEBUG) safely("save", () => Instance.SetSaveData(JSON.stringify({ ...saved(), [RECORDS]: game.record }))); }       // tests never save

// ---------------------------------------------------------------- bots for a test alone: from row to row with the beat, some are slow, some fall. Machines, ladders, surf and cables they skip after some seconds
function runBots() {
    if (!game.on) return; for (const p of game.runners.values()) if (p.bot && racing(p) && alive(p) && p.at[2] > lowOf(p) + 100 && now > (p.next ?? 0)) {
        const k = stageNo(p), me = course[trackOf(p)][k], row = p.row ?? -1, all = [...me.blocks[size()].filter(q => !q.way && q.row >= 0), ...me.tiles.filter((_, i) => !tiles.has(me.id + "_" + i))].filter(q => q.row > row), next = Math.min(...all.map(q => q.row)), here = all.filter(q => q.row === next), ready = here.filter(q => q.beat === undefined || isSolid(q.beat, q.color));
        if (here.length && !ready.length) continue; if (!me.blocks[0].length && !me.tiles.length && !p.waits) { p.waits = true; p.next = now + random(4, 9); continue; } p.waits = false;
        p.next = now + (Math.random() < .07 ? BEAT[level()] : .35 + .3 * Math.random()); if (ready.length) { const q = pick(ready); p.row = next; move(p, [(q.r[0] + q.r[2]) / 2 + random(-12, 12), (q.r[1] + q.r[3]) / 2 + random(-12, 12), q.z + 3]); } else { const c = stagesOf(p)[k].goal; move(p, [(c[0] + c[2]) / 2 + random(-60, 60), (c[1] + c[3]) / 2 + random(-60, 60), c[4] + 4]); p.next += 1; }
    }
}
const idle = p => game.on || game.count ? hint(p, "Stop the race first") : true;
function goTrack(k) { if (game.on || game.count) return; for (const p of players) if (p.alive && near(p) && trackOf(p) !== k) { p.cp = 0; p.done = false; if (p.team === 3) move(p, k ? [...pick(MAP.tracks[1].ready)] : [-300 + 60 * random(0, 10), -720, 104], 90); else backTo(p, k); } }
const game_ = {
    near: isNear, help: ["Reach the end. Every race has a new course. A fall: back to the start of the part.", "GREEN, BLUE and RED take turns with the music. The white fields go out, then the block goes.", "GOLD is safe. ORANGE breaks, RED breaks at once. PINK throws you: steer with A and D. GLASS: one of two breaks.", "PURPLE machines throw you off. RED light sends you back. CABLE: A and D change the cable.", "Small purple box: a power-up. Hold jump to hop.", "Guards: press E at the green desk."],
    about: () => `${current() ? "Seven parts up into the sky and down again." : "Five lanes over a pit."} One color lasts ${beatTime(0).toFixed(1)} seconds.`, locked: key => (game.on || game.count) && ["safe", "course", "level", "track"].includes(key), changed: key => { if (game.on || game.count) { state.size = -1; return; } refresh(); if (key === "track") goTrack(current()); }, start, stop,
    abort: () => { game.on = game.count = game.party = false; game.runners.clear(); game.done = []; for (const p of people.values()) { p.cp = 0; p.done = false; p.ride = p.steer = undefined; power(p); } },
    tick: { touch: runTouch, beat: runBeat, sliders: runSliders, tiles: runTiles, machines: runMachines, pads: runPads, cables: runCables, powers: runPowers, players: runPlayers, bots: runBots, race: runRace, screens: runScreens },
    reset: () => { known.clear(); if (!state.mixed) { state.mixed = true; for (const k of [0, 1]) mixCourse(k); } if (!game.on && !game.count) { game.runners.clear(); flip("gate", false); refresh(); } state.size = -1; state.color = undefined; state.board = []; game.boardAt = undefined; if (!game.party) lights([150, 170, 255], 1); for (const s of sliders) { s.wait = now + .1; tell(s.name, "Stop"); s.to = Math.abs(s.x - s.ends[0]) < Math.abs(s.x - s.ends[1]) ? 1 : 0; } },
    spawned: p => { p.cp = 0; p.done = false; p.ride = p.steer = undefined; power(p); game.runners.delete(p.slot); }, left: p => { game.runners.delete(p.slot); game.done = game.done.filter(q => q !== p); },
    tests: {
        next: p => { p.cp = Math.min(stagesOf(p).length - 1, (p.cp ?? 0) + 1); backTo(p); }, begin: p => { p.cp = 0; backTo(p); }, win: p => { if (!game.on) return hint(p, "Start a race first"); if (racing(p)) { p.cp = stagesOf(p).length - 1; checkpoint(p, p.cp + 1); } },
        part: p => { if (!idle(p)) return; const t = trackOf(p), k = stageNo(p), l = parts[t][k]; course[t][k] = l[(l.indexOf(course[t][k]) + 1) % l.length]; refresh(); backTo(p); const q = course[t][k]; result(p, true, q.name, q.tip, 3); },
        course: p => { if (!idle(p)) return; const o = options.play.course; options.play.course = "new every race"; mixCourse(trackOf(p)); options.play.course = o; hint(p, namesOf(trackOf(p)), 5); }, power: p => power(p, p.power === "jump" ? "save" : "jump"),
    },
};
safely("records", () => { const r = saved()[RECORDS]; if (r) game.record = r; });
run();
