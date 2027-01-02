// node projects/sky_islands/archive/sky_test1/sky_test1.sim.mjs : the script with fake islands and players. Run build_sky_test1.py first. It knows positions and times, not looks or feel
import fs from "node:fs";
const DIR = process.env.SKY_MAPS ?? "C:/Program Files (x86)/Steam/steamapps/common/Counter-Strike Global Offensive/content/csgo_addons/jail_sky_islands/maps/";
const src = fs.readFileSync(DIR + "scripts/sky_test1.js", "utf8").replace(/^import .*$/m, ""), MAP = JSON.parse(src.match(/const MAP = (\{.*\});/)[1]);
const inMap = new Set(fs.readFileSync(DIR + "sky_test1.vmap", "latin1").split(/[^\x20-\x7e]+/)), dt = 1 / 64, allErrors = [];
const ok = (name, c) => { console.log(c ? "ok  " : "FAIL", name); if (!c) process.exitCode = 1; }, dist = (a, b) => Math.hypot(...a.map((x, i) => x - b[i]));
const run = new Function("Instance", "Console", "Entities", "CSInputs", "CSMoveType", "CSDamageTypes", "CSDamageFlags", src);
// what stands on a moving island: [x0, y0, x1, y1, height]
const BLOCKS = [[-800, -800, 800, 800, 0], [290, 200, 550, 460, 154], [-60, -8, 60, 8, 290]], surface = (x, y, z = 1e9) => Math.max(-1e4, ...BLOCKS.filter(b => x > b[0] - 15.5 && x < b[2] + 15.5 && y > b[1] - 15.5 && y < b[3] + 15.5 && b[4] <= z).map(b => b[4]));
function world(count = 1) {
    const w = { now: 10, ents: new Map(), said: [], cb: {}, players: [], convars: {}, heard: [], text: "" }; let think;
    const home = name => { let m; if (m = name.match(/^island_(\w)$/)) return MAP.docks[MAP.islands.indexOf(m[1])].slice(1); return [0, 0, 0]; };
    const node = n => { const [, i, part] = n.match(/^way_(\d)_(far|dock)$/); return { i: +i, part, at: part === "far" ? MAP.far[i] : MAP.docks[i].slice(1) }; };
    function entity(name) {
        let e = w.ents.get(name); if (e) return e; if (!inMap.has(name)) return undefined;
        e = { name, at: home(name), on: !/^(road|east|west|bud|v_|rain|gust|sky_(clouds|storm|moon)|look_(?!clear))/.test(name), v: 0, dir: 1, train: /^island_/.test(name), IsValid: () => true, GetAbsAngles: () => ({}),
            GetAbsOrigin() { const m = name.match(/^panel_(\w)$/), p = m ? entity("island_" + m[1]).at.map((x, i) => x + [0, -11, 80][i]) : e.at; return { x: p[0], y: p[1], z: p[2] }; },
            Teleport: o => { if (o.position) { e.at = [o.position.x, o.position.y, o.position.z]; if (e.at.some(x => !Number.isFinite(x))) throw Error("bad position " + name); } if (o.angles) { e.ang = [o.angles.pitch, o.angles.yaw, o.angles.roll]; if (e.ang.some(x => !Number.isFinite(x))) throw Error("bad angles " + name); } }, Move: o => e.Teleport(o), SetColor: c => { if (!Number.isFinite(c.r)) throw Error("color"); e.color = c; }, Glow: () => e.glow = true, Unglow: () => e.glow = false,
            FireInput: ({ input, value }) => { if (input === "Enable") e.on = true; else if (input === "Disable") e.on = false; else if (input === "StartSound") w.heard.push(name);
                else if (e.train) { if (input === "TeleportToPathNode") { const n = node(value); e.at = [...n.at]; e.path = n.i; e.v = 0; } else if (input === "StartForward") { e.dir = 1; e.v = 900; } else if (input === "StartBackward") { e.dir = -1; e.v = 900; } else if (input === "SetSpeedReal") e.v = Math.min(900, value); else if (input === "Stop") e.v = 0; else throw Error("train " + input); }
                else if (!/^(SetMessage|SetFog\w+|TurnOn|TurnOff)$/.test(input)) throw Error(`${name} ${input}`); e.message = value; } };
        w.ents.set(name, e); return e;
    }
    w.entity = entity;
    const Instance = new Proxy({ GetGameTime: () => w.now, SetNextThink() {}, SetThink: f => think = f, DebugScreenText: o => w.text = o.text, QueueAfterThinks: f => f(), TraceBox: o => {
            const n = MAP.islands.find(n => { const a = entity("island_" + n).at; return Math.abs(o.start.x - a[0]) < 900 && Math.abs(o.start.y - a[1]) < 900 && Math.abs(o.start.z - a[2]) < 1000; }); if (!n) return { didHit: false, end: o.end };
            const a = entity("island_" + n).at, x = o.start.x - a[0], y = o.start.y - a[1], z = o.start.z - a[2], top = surface(x, y); if (top > z) return { startedInSolid: true, didHit: true, end: o.start }; return top < o.end.z - a[2] ? { didHit: false, end: o.end } : { didHit: true, end: { x: o.start.x, y: o.start.y, z: a[2] + top } }; }, GetAllPlayerControllers: () => w.players.map(p => p.ctl) }, { get: (t, k) => t[k] ?? (f => { w.cb[k] = f; }) });
    const Console = { Log: t => { w.said.push(t.replace("sky: ", "")); if (/problem:/.test(t)) allErrors.push(t); }, SetConvar: (k, v) => w.convars[k] = v };
    for (let slot = 0; slot < count; slot++) {
        const p = { p: [-200, 0, 4], v: [0, 0, 0], a: { pitch: 0, yaw: 0 }, hp: 100, keys: new Set(), duck: false, fly: false };
        p.pawn = { IsValid: () => true, IsAlive: () => p.hp > 0, IsNoclipping: () => false, GetMoveType: () => 2, GetGroundEntity: () => p.air || p.fly ? undefined : {}, IsDucked: () => p.duck, GetAbsOrigin: () => ({ x: p.p[0], y: p.p[1], z: p.p[2] }), GetEyePosition: () => ({ x: p.p[0], y: p.p[1], z: p.p[2] + 64 }), GetEyeAngles: () => p.a, GetAbsVelocity: () => ({ x: p.v[0], y: p.v[1], z: p.v[2] }), GetPlayerController: () => p.ctl, IsInputPressed: k => p.hold === k, WasInputJustPressed: k => p.keys.has(k), TakeDamage: o => { p.hp -= o.damage; }, Teleport: o => { if (o.position) p.p = [o.position.x, o.position.y, o.position.z]; if (o.velocity) p.v = [o.velocity.x, o.velocity.y, o.velocity.z]; if ([...p.p, ...p.v].some(x => !Number.isFinite(x))) throw Error("player NaN"); } };
        p.ctl = { GetPlayerPawn: () => p.pawn, GetPlayerSlot: () => slot }; w.players.push(p);
    }
    run(Instance, Console, { FindByName: n => { const e = entity(n); return e ? [e] : []; } }, { USE: "use", FORWARD: "f", BACK: "b", LEFT: "l", RIGHT: "r" }, { WALK: 2 }, {}, {});
    w.tick = (seconds, each) => { for (let n = Math.round(seconds / dt); n-- > 0;) { w.now += dt; each?.();
        for (const e of w.ents.values()) if (e.train && e.v && e.path !== undefined) { const a = MAP.far[e.path], b = MAP.docks[e.path].slice(1), to = e.dir > 0 ? b : a, l = dist(e.at, to), s = Math.min(l, e.v * dt); if (l) e.at = e.at.map((x, i) => x + (to[i] - x) / l * s); if (s === l) e.v = 0; }
        for (const p of w.players) if (p.fly) { p.v[2] -= (w.convars.sv_gravity ?? 800) * dt; p.p = p.p.map((x, i) => x + p.v[i] * dt); }
        think(); for (const p of w.players) p.keys.clear(); } };
    w.chat = (p, text) => w.cb.OnPlayerChat({ player: p.ctl, text });
    w.look = (p, at) => { const d = at.map((x, i) => x - p.p[i] - (i === 2 ? 64 : 0)); p.a = { yaw: Math.atan2(d[1], d[0]) * 180 / Math.PI, pitch: -Math.atan2(d[2], Math.hypot(d[0], d[1])) * 180 / Math.PI }; };
    w.press = (p, at) => { w.look(p, at); p.keys.add("use"); w.tick(dt); };
    w.home = () => MAP.islands.map(n => { const at = entity("island_" + n).at; return MAP.docks.findIndex(d => dist(d.slice(1), at) < .01); });
    w.cb.OnRoundStart(); return w;
}

// ---- parts and islands
{
    const w = world(1), [p] = w.players; w.tick(1); w.chat(p, "!check"); ok("every part that the script uses is in the map: " + w.said.find(t => /parts are there|MISSING/.test(t)), w.said.some(t => /parts are there/.test(t)));
    const off = w.said.filter(t => /wrong by/.test(t)).map(t => Number(t.match(/wrong by ([\d.]+)/)[1])); ok("islands are where the script thinks, also while they fly: " + off, off.length === 6 && off.every(x => x < 12));
    let t = 1; while (!w.said.some(s => /islands are here/.test(s)) && t < 60) { w.tick(.25); t += .25; } ok(`first flight takes ${t} s`, t > 7 && t < 15);
    let h = w.home(), same = 0, bad = 0, close = 1e9; const seen = new Set(); ok("all 6 docks have an island: " + h, new Set(h).size === 6 && !h.includes(-1));
    for (let n = 0; n < 60; n++) { w.chat(p, "!shuffle"); w.tick(30, () => { if (n < 6) for (let i = 0; i < 6; i++) for (let j = 0; j < i; j++) { const a = w.entity("island_" + MAP.islands[i]).at, b = w.entity("island_" + MAP.islands[j]).at; close = Math.min(close, Math.max(Math.abs(a[0] - b[0]), Math.abs(a[1] - b[1]), Math.abs(a[2] - b[2]))); } }); const now = w.home(); if (new Set(now).size !== 6 || now.includes(-1)) bad++; now.forEach((d, i) => { if (d === h[i]) same++; seen.add(i + "" + d); }); h = now; }
    ok(`60 shuffles: ${bad} wrong, ${same} islands on the same dock as before, ${seen.size} of 36 places seen`, !bad && !same && seen.size === 36); ok(`islands never touch on the way (smallest distance ${close.toFixed(0)}, an island is 1600 wide)`, close > 1600);
    for (const n of MAP.islands) { const at = w.entity("island_" + n).at; p.p = [at[0], at[1] - 70, at[2] + 2]; w.press(p, [at[0], at[1] - 11, at[2] + 80]); ok(`button on island ${n}`, w.said.at(-1).includes(`island ${n} works`)); }
}
// ---- roads: a runner stays a little behind the head, a slow one falls
{
    const SPEED = { calm: 170, normal: 210, fast: 235 }, w = world(1), [p] = w.players; w.tick(14); let runs = 0; const bad = [], slow = [], times = {};
    for (const r of MAP.roads.filter(q => q.kind === "wild")) for (const sp of Object.keys(SPEED)) for (const back of [0, 1]) for (const way of r.name === "west" ? ["narrow", "wide"] : ["one"]) for (const pace of [250, 120]) {
        const idx = r.pieces.map((q, i) => ({ q, i })).filter(({ q, i }) => { const x = (q.a[0] + q.b[0]) / 2, branch = r.name === "west" && x < -2100 && x > -3400; return !branch || (way === "narrow") === (q.w < 60) || way === "one"; });
        const list = (back ? [...idx].reverse() : idx).map(({ q, i }) => ({ i, a: back ? q.b : q.a, b: back ? q.a : q.b })); w.chat(p, "!speed " + sp); const s = r.seeds[back]; p.p = [s[0], s[1] - 60, 4]; w.press(p, [s[0], s[1], s[2] + 20]);
        let k = 0, t = 0, fell = 0, late = 0, air = 0, start = w.now; w.tick(70, () => {
            if (k >= list.length) return; const e = w.entity(`${r.name}_${list[k].i}`), begun = r.pieces.some((_, i) => w.entity(`${r.name}_${i}`).on);
            if (!begun && !late) return; late ||= w.now; if (fell) return; const { a, b } = list[k], l = dist(a, b), next = list[k + 1], gap = next ? dist(b, next.a) : 0;
            p.p = a.map((x, i) => x + (b[i] - x) * Math.min(1, t / l)); if (!e.on) { if (pace === 250 && t < 2 && !air) { return; } fell = w.now - late; return; }
            t += pace * dt; if (t >= l) { const ahead = next && w.entity(`${r.name}_${next.i}`); if (next && !ahead.on && pace === 250) { t = l - .01; if (w.now - late > 60) fell = 99; return; } if (gap > 5) t -= gap; t -= l; k++; }
        });
        const made = w.said.slice(-12).some(x => /you made it/.test(x)); runs++; if (pace === 250) { times[`${r.name} ${way} ${sp}`] ??= w.said.findLast(x => /you made it/.test(x))?.match(/([\d.]+) s,/)?.[1]; if (fell || k < list.length || !made) bad.push(`${r.name} ${sp} ${back} ${way}: piece ${k} of ${list.length}, fell ${fell}`); } else if (!fell) slow.push(`${r.name} ${sp} ${back} ${way}`);
        if (r.pieces.some((_, i) => w.entity(`${r.name}_${i}`).on)) bad.push(`${r.name} not clean`); w.said.length = 0;
    }
    ok(`wild roads: ${runs / 2} runs with 250 reach the end ` + bad.join(" | "), !bad.length); ok("wild roads: a player with 120 always loses the road " + slow.join(" | "), !slow.length); console.log("     seconds:", JSON.stringify(times));
    bad.length = 0; const c = [...Object.values(MAP.roads)].slice(0, 6); for (const r of c) for (const [i, q] of r.pieces.entries()) if (i && dist(q.a, r.pieces[i - 1].b) > .2) bad.push("hole"); const slope = Math.max(...MAP.roads.flatMap(r => r.pieces.map(q => Math.atan2(Math.abs(q.b[2] - q.a[2]), Math.hypot(q.b[0] - q.a[0], q.b[1] - q.a[1])) * 180 / Math.PI)));
    ok(`roads have no holes, steepest place ${slope.toFixed(0)} degrees (45 is the limit)`, !bad.length && slope < 40);
    bad.length = 0; for (const [i, r] of c.entries()) { const a = r.ends[1], d = MAP.docks[i]; if (dist(a, [d[1], d[2] - 800 * Math.sign(d[2]), d[3] + 2]) > 1) bad.push("end " + i); } ok("every road ends exactly at the landing of its dock " + bad, !bad.length);
}
// ---- the visible pieces: what you see is where you walk, and nothing stays behind
{
    const w = world(1), [p] = w.players, r = MAP.roads[6], bad = []; w.tick(14); const s = r.seeds[0]; p.p = [s[0], s[1] - 60, 4]; w.press(p, [s[0], s[1], s[2] + 20]); let solidMoved = 0, seen = new Set(), wrong = 0;
    const home = r.pieces.map(q => q.a.map((x, i) => (x + q.b[i]) / 2));
    w.tick(40, () => r.pieces.forEach((q, i) => { const a = w.entity(`east_${i}`), v = w.entity(`v_east_${i}`); if (a.at.some(x => x)) solidMoved++; if (a.on && !v.on) wrong++; if (v.on) { const d = dist(v.at, home[i]); if (d < .01) seen.add(i); if (a.on && a.since && w.now - a.since > .6 && d > 4) wrong++; } a.since = a.on ? a.since ?? w.now : undefined; }));
    ok(`road pieces: the solid part never moves (${solidMoved}), the picture fits (${wrong} wrong), ${seen.size} of ${r.pieces.length} came to rest`, !solidMoved && !wrong && seen.size === r.pieces.length);
    ok("afterwards every piece is hidden and back at its place", r.pieces.every((_, i) => { const v = w.entity(`v_east_${i}`); return !v.on && dist(v.at, home[i]) < .01 && v.ang.every(x => !x); }));
}
// ---- riding: a player walks on a flying island and tries to jump, the script holds the player down. The fake game adds the speed of the island to every jump, like the real one
for (const n of MAP.islands) {
    const w = world(1), [p] = w.players; w.tick(14); w.chat(p, "!ride " + n.toLowerCase()); const isl = w.entity("island_" + n); let began = false, still = 0, before = [...isl.at], off = p.p.map((x, i) => x - isl.at[i]), top = 0, lost = 0, jumps = 0; off[2] = 0; const walk = 100; let dir = 1;
    w.tick(30, () => {
        const u = isl.at.map((x, i) => (x - before[i]) / dt), jumpNow = dist(isl.at, before) > 400; before = [...isl.at]; if (jumpNow) return;
        if (!p.air) { off = p.p.map((x, i) => x - isl.at[i] + (Math.abs(u[i]) * dt < 30 ? u[i] * dt : 0)); if (off[0] > 500) dir = -1; if (off[0] < -500) dir = 1; off[0] += dir * walk * dt; off[2] = 0; p.p = isl.at.map((x, i) => x + off[i]); if (Math.floor(w.now * 1.2) !== Math.floor((w.now - dt) * 1.2)) { p.air = true; jumps++; p.v = [dir * walk + 2 * u[0], 2 * u[1], 301 + Math.max(0, u[2])]; p.p[2] += 5; } }
        else { p.v[2] -= 800 * dt; p.p = p.p.map((x, i) => x + p.v[i] * dt); const h = p.p[2] - isl.at[2]; if (Math.hypot(...u) > 15) { if (p.v[2] > 200) began = true; if (began) top = Math.max(top, h); } else { began = false; still = Math.max(still, h); } if (h <= 0 && p.v[2] < u[2] + 50) { p.air = false; p.p[2] = isl.at[2]; } }
        if (Math.abs(p.p[0] - isl.at[0]) > 800 || Math.abs(p.p[1] - isl.at[1]) > 800 || p.p[2] < isl.at[2] - 30) lost++;
    });
    ok(`ride ${n}: ${jumps} tries to jump, at most ${top.toFixed(0)} off the ground while it moves (${still.toFixed(0)} when it stands still), ${lost} ticks off the island`, jumps > 15 && top < 15 && !lost && p.hp > 0);
    ok("jump strength is normal after the flight", w.convars.sv_jump_impulse > 300); w.tick(6); p.p = [-200, 0, 30]; p.v = [0, 0, 200]; p.air = true; w.chat(p, "!shuffle"); w.tick(5); ok("people on the main island are not held, but nobody has jump strength", p.v[2] === 200 && p.p[2] === 30 && w.convars.sv_jump_impulse === 0); p.air = false;
}
// ---- on top of something: a roof, the sign. Jumps do nothing, walking off the edge is a normal fall
for (const [what, x, y, high] of [["roof", 420, 330, 154], ["sign", 0, 0, 290]]) for (const leave of [false, true]) {
    const w = world(1), [p] = w.players; w.tick(14); w.chat(p, "!ride a"); const isl = w.entity("island_A"); p.p = [isl.at[0] + x, isl.at[1] + y, isl.at[2] + high]; let before = [...isl.at], low = 1e9, top = 0, step = 0, moving = 0, last = high, end; p.air = false;
    w.tick(30, () => {
        const d = isl.at.map((q, i) => q - before[i]); before = [...isl.at]; if (Math.hypot(...d) > 400) { last = undefined; return; } const u = d.map(q => q / dt), fly = Math.hypot(...u) > 15; if (fly) moving += dt; const go = leave && moving > 3 && moving < 4.5 ? 200 : 0; p.a = { yaw: 90, pitch: 0 }; p.hold = go ? "f" : undefined;
        if (!p.air) { p.p = p.p.map((q, i) => q + d[i]); p.p[1] += go * dt; const r = p.p.map((q, i) => q - isl.at[i]); if (surface(r[0], r[1], r[2] + 5) < r[2] - 2) { p.air = true; p.v = [u[0], u[1] + go, -10]; } else if (fly && Math.floor(w.now * 5) !== Math.floor((w.now - dt) * 5)) { p.air = true; p.v = [2 * u[0], 2 * u[1], 60]; p.p[2] += 1; } }
        else { p.v[2] -= 800 * dt; p.p = p.p.map((q, i) => q + p.v[i] * dt); const r = p.p.map((q, i) => q - isl.at[i]), f = surface(r[0], r[1], r[2] + 25); if (r[2] <= f + .1) { p.air = false; p.p[2] = isl.at[2] + f; } }
        const h = p.p[2] - isl.at[2]; if (fly) { low = Math.min(low, h); top = Math.max(top, h); if (last !== undefined) step = Math.max(step, last - h); } last = h; end = h;
    });
    ok(`${what}, ${leave ? "walks off" : "stays"}: height ${low.toFixed(0)} to ${top.toFixed(0)}, biggest step down in one tick ${step.toFixed(1)}, at the end ${end.toFixed(0)}`, p.hp > 0 && top < high + 12 && (leave ? Math.abs(end) < 3 && low > -10 && step < 15 : low > high - 10 && Math.abs(end - high) < 3));
}
// ---- table
{
    const w = world(1), [p] = w.players; w.tick(14); p.p = [...MAP.pads[1]]; p.p[1] -= 60; p.p[2] = 4; w.press(p, MAP.pads[1]); const on = () => MAP.roads[1].pieces.filter((_, i) => w.entity("road1_" + i).on).length; w.tick(8); const full = on(); w.press(p, MAP.pads[1]); w.tick(4); const blink = on(); w.tick(4); ok(`table: the road grows (${full}), warns (${blink}) and falls (${on()})`, full === MAP.roads[1].pieces.length && blink === full && !on());
    w.chat(p, "!all"); w.tick(8); w.chat(p, "!shuffle"); w.tick(4); ok("a shuffle takes the roads away before the islands leave", MAP.roads.slice(0, 6).every(r => r.pieces.every((_, i) => !w.entity(`${r.name}_${i}`).on))); w.press(p, MAP.pads[1]); w.tick(3); ok("no road while the islands move", !on());
    w.tick(30); for (const k of ["weather", "speed", "shuffle"]) { p.p = [MAP.pads[k][0], MAP.pads[k][1] - 40, 4]; w.press(p, MAP.pads[k]); } ok("table: weather, speed and shuffle " + w.said.slice(-3).join(" | "), /leave in 3/.test(w.said.at(-1)) && w.said.some(t => /Weather: clouds/.test(t)) && w.said.some(t => /roads: fast/.test(t)));
    w.tick(5); w.cb.OnRoundStart(); w.tick(14); ok("a new round in the middle of a shuffle", new Set(w.home()).size === 6 && !w.home().includes(-1));
}
// ---- wind, mushroom, rocks, fall, weather
{
    const w = world(1), [p] = w.players; w.tick(14); const bad = [];
    for (const r of MAP.rides) for (const kind of ["clear", "wind"]) { w.chat(p, "!weather " + kind); p.p = [r.pad[0] + 30, r.pad[1], r.pad[2] + 2]; p.v = [0, 0, 0]; p.fly = true; let t = 0, off = 0; w.tick(12, () => { if (p.fly && dist(p.p, r.line.at(-1)) < 60) p.fly = false; if (p.fly) { t += dt; off = Math.max(off, Math.min(...r.line.map(q => dist(q, p.p)))); } }); if (p.fly || off > 90) bad.push(`${r.name} ${kind} ${off.toFixed(0)}`); else console.log(`     wind ${r.name} ${kind}: ${t.toFixed(1)} s, at most ${off.toFixed(0)} from its line`); p.fly = false; w.tick(2); }
    ok("wind streams bring a player to their end " + bad, !bad.length);
    for (const kind of ["clear", "moon"]) { w.chat(p, "!weather " + kind); p.p = [...MAP.mushroom]; p.v = [0, 0, -50]; p.fly = true; let top = 0; w.tick(1.5, () => top = Math.max(top, p.p[2])); p.fly = false; ok(`mushroom, ${kind}: up to ${top.toFixed(0)}, the rock is at 420`, top > 520 && top < 700); p.p = [-200, 0, 4]; w.tick(1); }
    const k = MAP.rocks[2]; p.p = [k[0], k[1], k[2]]; w.tick(.5); const at = w.entity("rock_2").at[2]; p.p = [-200, 0, 4]; w.tick(1); const low = w.entity("rock_2").at[2]; w.tick(2); const gone = !w.entity("rock_2").on; w.tick(8); ok(`falling rock: waits (${at}), falls (${low.toFixed(0)}), gone (${gone}), back`, at === k[2] && low < k[2] - 50 && gone && w.entity("rock_2").on && w.entity("rock_2").at[2] === k[2]);
    w.chat(p, "!weather storm"); w.tick(60); ok("storm: rocks fall and come back, thunder", w.heard.filter(x => x === "snd_thunder").length > 5); w.chat(p, "!weather clear"); const n = w.heard.length; w.tick(30); ok("no lightning after the storm", !w.heard.slice(n).includes("snd_thunder")); for (const k of ["clear", "clouds", "storm", "moon", "wind"]) { w.chat(p, "!weather " + k); w.tick(1); const on = ["sky_clouds", "sky_storm", "sky_moon", "look_clear", "look_clouds", "look_storm", "look_moon", "look_wind", "look_flash", "rain", "gust"].filter(x => w.entity(x).on).join(" "), want = { clear: "look_clear", clouds: "sky_clouds look_clouds", storm: "sky_storm look_storm rain", moon: "sky_moon look_moon", wind: "look_wind gust" }[k]; ok(`weather ${k} shows: ${on}`, on === want); } w.chat(p, "!weather clear");
    for (const place of ["main", "table", "cell", "east", "west", "mushroom", "wind", "hut", "ledge", "tower", "surf", "far", "rocks", "a", "b", "c", "d", "e", "f"]) { const from = [...p.p]; w.chat(p, "!go " + place); if (dist(from, p.p) < 5 && place !== "main") bad.push(place); } ok("every !go place " + bad, !bad.length);
    for (const c of ["!help", "!where", "!ride c", "!nonsense", "!road ne"]) w.chat(p, c); w.tick(2); p.p = [0, 1500, -2200]; w.tick(dt * 2); ok("falling into the clouds kills", p.hp <= 0);
}
ok("no script errors " + [...new Set(allErrors)].join(" | "), !allErrors.length);
