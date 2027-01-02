// node projects/sky_islands/archive/map/sky_base.sim.mjs [PART] : the script of the full map with fake islands and players, and checks of the shapes. All parts run side by side.
// Run build_sky_base.py first. It knows positions and times, not looks or feel. SKY_MAPS = other maps folder
import fs from "node:fs"; import { spawn } from "node:child_process"; import { fileURLToPath } from "node:url";
const PART = process.argv[2], PARTS = ["shapes", "round", "islands", "roads", "pieces", "ride0", "ride1", "ride2", "ride3", "ride4", "ride5", "top", "table", "air"];
if (!PART) {        // 5 at a time
    const todo = [...PARTS]; let good = 0, bad = 0; const worker = async () => { for (let p; p = todo.shift();) await new Promise(done => { const c = spawn(process.execPath, [fileURLToPath(import.meta.url), p]); let out = ""; c.stdout.on("data", d => out += d); c.stderr.on("data", d => out += d); c.on("close", code => { good += (out.match(/^ok/gm) ?? []).length; if (code) bad++; console.log(`== ${p}${code ? "  FAILED" : ""}\n${out.trimEnd()}`); done(); }); }); };
    await Promise.all(Array.from({ length: 5 }, worker)); console.log(`\n${good} checks ok, ${bad} parts with problems`); process.exit(bad ? 1 : 0);
}
const part = (name, f) => { if (PART === name) f(); };
const DIR = process.env.SKY_MAPS ?? "C:/Program Files (x86)/Steam/steamapps/common/Counter-Strike Global Offensive/content/csgo_addons/jail_sky_islands/maps/";
const src = fs.readFileSync(DIR + "scripts/sky_base.js", "utf8").replace(/^import .*$/m, ""), MAP = JSON.parse(src.match(/const MAP = (\{.*\});/)[1]);
const inMap = new Set(fs.readFileSync(DIR + "sky_base.vmap", "latin1").split(/[^\x20-\x7e]+/)), dt = 1 / 64, allErrors = [];
const ok = (name, c) => { console.log(c ? "ok  " : "FAIL", name); if (!c) process.exitCode = 1; }, dist = (a, b) => Math.hypot(...a.map((x, i) => x - b[i]));
const run = new Function("Instance", "Console", "Entities", "CSInputs", "CSMoveType", "CSDamageTypes", "CSDamageFlags", "CSGearSlot", src);
const G = JSON.parse(fs.readFileSync(new URL("blocks.json", import.meta.url), "utf8")), B = G.blocks, H = 15.5;      // blocks [lo, hi] from the middle of their island, "fixed" = everything that never moves
const over = (b, x, y, h = H) => x > b[0][0] - h && x < b[1][0] + h && y > b[0][1] - h && y < b[1][1] + h, surface = (n, x, y, z = 1e9) => Math.max(-1e4, ...B[n].filter(b => over(b, x, y) && b[1][2] <= z).map(b => b[1][2])), blocked = (n, x, y, z, high = 72) => B[n].some(b => over(b, x, y) && b[1][2] > z + .1 && b[0][2] < z + high);
function world(count = 1) {
    const w = { now: 10, ents: new Map(), said: [], cb: {}, players: [], convars: {}, heard: [], text: "" }; let think;
    const home = name => { let m; if (m = name.match(/^island_(\w+)$/)) return MAP.docks[MAP.islands.indexOf(m[1])].slice(1); return [0, 0, 0]; };
    const node = n => { const [, i, part] = n.match(/^way_(\d)_(far|dock)$/); return { i: +i, part, at: part === "far" ? MAP.far[i] : MAP.docks[i].slice(1) }; };
    function entity(name) {
        let e = w.ents.get(name); if (e) return e; if (!inMap.has(name)) return undefined;
        e = { name, at: home(name), on: !/^(road|east_|west_|bud|v_|rain|gust|sky_(clouds|storm|moon)|look_(?!clear))/.test(name), v: 0, dir: 1, train: /^island_/.test(name), IsValid: () => true, GetAbsAngles: () => ({}),
            GetAbsOrigin() { const m = name.match(/^panel_(\w+)$/), p = m ? entity("island_" + m[1]).at.map((x, i) => x + MAP.panel[i]) : e.at; return { x: p[0], y: p[1], z: p[2] }; },
            Teleport: o => { if (o.position) { e.at = [o.position.x, o.position.y, o.position.z]; if (e.at.some(x => !Number.isFinite(x))) throw Error("bad position " + name); } if (o.angles) { e.ang = [o.angles.pitch, o.angles.yaw, o.angles.roll]; if (e.ang.some(x => !Number.isFinite(x))) throw Error("bad angles " + name); } }, Move: o => e.Teleport(o), SetColor: c => { if (!Number.isFinite(c.r)) throw Error("color"); e.color = c; }, Glow: () => e.glow = true, Unglow: () => e.glow = false,
            FireInput: ({ input, value }) => { if (input === "Enable") e.on = true; else if (input === "Disable") e.on = false; else if (input === "StartSound") w.heard.push(name);
                else if (e.train) { if (input === "TeleportToPathNode") { const n = node(value); e.at = [...n.at]; e.path = n.i; e.v = 0; } else if (input === "StartForward") { e.dir = 1; e.v = 900; } else if (input === "StartBackward") { e.dir = -1; e.v = 900; } else if (input === "SetSpeedReal") e.v = Math.min(900, value); else if (input === "Stop") e.v = 0; else throw Error("train " + input); }
                else if (!/^(SetMessage|SetFog\w+|TurnOn|TurnOff)$/.test(input)) throw Error(`${name} ${input}`); e.message = value; } };
        w.ents.set(name, e); return e;
    }
    w.entity = entity;
    const Instance = new Proxy({ GetGameTime: () => w.now, SetNextThink() {}, SetThink: f => think = f, DebugScreenText: o => w.text = o.text, QueueAfterThinks: f => f(), TraceBox: o => {
            const n = MAP.islands.find(n => { const a = entity("island_" + n).at; return Math.abs(o.start.x - a[0]) < 900 && Math.abs(o.start.y - a[1]) < 900 && Math.abs(o.start.z - a[2]) < 1000; }); if (!n) return { didHit: false, end: o.end };
            const a = entity("island_" + n).at, x = o.start.x - a[0], y = o.start.y - a[1], z = o.start.z - a[2], top = surface(n, x, y, z); if (blocked(n, x, y, z, 40)) return { startedInSolid: true, didHit: true, end: o.start }; return top < o.end.z - a[2] ? { didHit: false, end: o.end } : { didHit: true, end: { x: o.start.x, y: o.start.y, z: a[2] + top } }; }, GetAllPlayerControllers: () => w.players.map(p => p.ctl) }, { get: (t, k) => t[k] ?? (f => { w.cb[k] = f; }) });
    const Console = { Log: t => { w.said.push(t.replace("sky: ", "")); if (/problem:/.test(t)) allErrors.push(t); }, SetConvar: (k, v) => w.convars[k] = v };
    for (let slot = 0; slot < count; slot++) {
        const p = { p: [-200, 0, 4], v: [0, 0, 0], a: { pitch: 0, yaw: 0 }, hp: 100, mt: 2, keys: new Set(), team: slot ? 2 : 3, guns: new Map(), duck: false, fly: false };
        p.pawn = { GetTeamNumber: () => p.team, FindWeaponBySlot: k => p.guns.get(k), DestroyWeapon: g => { for (const [k, v] of p.guns) if (v === g) p.guns.delete(k); }, GiveNamedItem: n => p.guns.set(/deagle|usp/.test(n) ? "pistol" : /shot$|grenade/.test(n) && n !== "weapon_xm1014" ? n : "rifle", n), IsValid: () => true, IsAlive: () => p.hp > 0, IsNoclipping: () => false, GetMoveType: () => p.mt, SetMoveType: m => p.mt = m, Move: o => p.pawn.Teleport(o), GetGroundEntity: () => p.air || p.fly ? undefined : {}, IsDucked: () => p.duck, GetAbsOrigin: () => ({ x: p.p[0], y: p.p[1], z: p.p[2] }), GetEyePosition: () => ({ x: p.p[0], y: p.p[1], z: p.p[2] + 64 }), GetEyeAngles: () => p.a, GetAbsVelocity: () => ({ x: p.v[0], y: p.v[1], z: p.v[2] }), GetPlayerController: () => p.ctl, IsInputPressed: k => p.hold === k, WasInputJustPressed: k => p.keys.has(k), TakeDamage: o => { p.hp -= o.damage; }, Teleport: o => { if (o.position) p.p = [o.position.x, o.position.y, o.position.z]; if (o.velocity) p.v = [o.velocity.x, o.velocity.y, o.velocity.z]; if ([...p.p, ...p.v].some(x => !Number.isFinite(x))) throw Error("player NaN"); } };
        p.ctl = { GetPlayerPawn: () => p.pawn, GetPlayerSlot: () => slot }; w.players.push(p);
    }
    run(Instance, Console, { FindByName: n => { const e = entity(n); return e ? [e] : []; } }, { USE: "use", FORWARD: "f", BACK: "b", LEFT: "l", RIGHT: "r" }, { NONE: 0, WALK: 2 }, {}, {}, { RIFLE: "rifle", PISTOL: "pistol" });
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

// ---- the shapes
part("shapes", () => {
    const bad = [], F = "fixed", clean = (what, l) => { ok(what + " " + l.join(" | "), !l.length); l.length = 0; };
    for (const [k, l] of Object.entries(G.spawns)) l.forEach((q, i) => { if (blocked(F, ...q)) bad.push(`${k} ${i} in a wall`); if (q[2] - surface(F, ...q) > 6) bad.push(`${k} ${i} in the air`); l.forEach((o, j) => { if (j < i && Math.abs(o[2] - q[2]) < 72 && Math.max(Math.abs(o[0] - q[0]), Math.abs(o[1] - q[1])) < 32) bad.push(`${k} ${i} in ${j}`); }); }); clean(`${G.spawns.t.length} + ${G.spawns.ct.length} spawns are free`, bad);
    for (const n of MAP.islands) { for (const s of [-1, 1]) for (let x = -72; x <= 72; x += 12) for (let y = 600; y <= 784; y += 8) if (blocked(n, x, y * s, 2)) bad.push(`${n} landing ${x} ${y * s}`); for (let x = -560; x <= 560; x += 10) if (blocked(n, x, -640, 2)) bad.push(`${n} strip ${x}`); for (const b of B[n]) if (Math.max(...b.flat().slice(0, 2).map(Math.abs), Math.abs(b[1][0]), Math.abs(b[1][1])) > 800) bad.push(n + " sticks out"); } clean("landings and the free strip of every island", bad);
    // walking: from the landing in the south to the one in the north, without a jump (steps up to 18)
    const walk = (n, from, to, box, step = 16) => { const key = (x, y) => x + "," + y, open = [[...from, surface(n, ...from, from[2] ?? 30)].slice(-3)], seen = new Set([key(from[0], from[1])]); open[0] = [from[0], from[1], surface(n, from[0], from[1], (from[2] ?? 0) + 18)]; while (open.length) { const [x, y, z] = open.shift(); if (Math.hypot(x - to[0], y - to[1]) < step && Math.abs(z - (to[2] ?? z)) < 20) return true; for (const [i, j] of [[step, 0], [-step, 0], [0, step], [0, -step]]) { const a = x + i, c = y + j; if (a < box[0] || c < box[1] || a > box[2] || c > box[3]) continue; const f = surface(n, a, c, z + 18), k = key(a, c) + "," + Math.round(f / 40); if (f < z - 40 || seen.has(k) || blocked(n, a, c, f)) continue; seen.add(k); open.push([a, c, f]); } } return false; };
    for (const n of MAP.islands) if (!walk(n, [0, -720, 0], [0, 720], [-784, -784, 784, 784])) bad.push(n); clean("every island: a way on foot from landing to landing", bad);
    const M = [-1584, -884, 1584, 884], yard = [-200, 0, 0]; for (const [what, to] of [["north west", [-1150, 820]], ["north", [0, 820]], ["north east", [1150, 820]], ["south west", [-1150, -820]], ["south", [0, -820]], ["south east", [1150, -820]], ["wind lift", [800, 220]], ["wind", [-1400, 330]], ["west road", [-1520, -300]], ["east road", [1520, -300]], ["wild east", [1560, 0]], ["wild west", [-1560, 0]], ["armory door", [1230, 636]], ["lower cell door", [-1070, -420, 0]], ["gallery", [-1070, -420, 142]]]) if (!walk(F, yard, to, M)) bad.push(what); clean("on foot from the yard to every place", bad);
    ok("nobody walks out of a closed cell", !walk(F, [-1105, -550, 4], yard, [-1172, -636, -1040, -454]) );
    if (!walk(F, [-3950, 0, 0], [-4700, -1650], [-4960, -2100, -3920, 1900])) bad.push("way to the start"); if (!walk(F, [-4700, -1650, 0], [-4700, 1470], [-4984, -2100, -4416, 1540])) bad.push("through the lane"); clean("hide and run can be walked", bad);
    // jumps: 302 up, 800 down, 250 forward. Edge to edge, 32 of it is the width of the player
    let least = 1e9; for (const c of G.climb) for (let i = 1; i < c.steps.length; i++) { const [a, b] = [c.steps[i - 1], c.steps[i]], gap = Math.max(Math.abs(a[0] - b[0]), Math.abs(a[1] - b[1])) - (a[3] + b[3]) / 2, up = b[2] - a[2], far = up > 56 ? 0 : (302 + Math.sqrt(302 ** 2 - 1600 * up)) / 800 * 250 + 32; const dx = Math.max(0, Math.abs(a[0] - b[0]) - (a[3] + b[3]) / 2), dy = Math.max(0, Math.abs(a[1] - b[1]) - (a[3] + b[3]) / 2), real = Math.hypot(dx, dy); least = Math.min(least, far - real); if (far - real < 20) bad.push(`${c.name} ${i}: ${real.toFixed(0)} of ${far.toFixed(0)}`); if (blocked(F, b[0], b[1], b[2], 130)) bad.push(`${c.name} ${i} head`); }
    clean(`sky climb: all ${G.climb.reduce((s, c) => s + c.steps.length - 1, 0)} jumps are possible, the hardest has ${least.toFixed(0)} units to spare, top at ${G.top}`, bad);
    for (const [i, q] of G.rings.entries()) for (const [k, d] of MAP.docks.entries()) if (Math.abs(q[0] - d[1]) < 950 && Math.abs(q[1] - d[2]) < 950 && q[2] < d[3] + 450) bad.push(`ring ${i} in dock ${k}`); clean("rings are free of the islands", bad);
    for (const r of MAP.roads) for (const [i, q] of r.pieces.entries()) if (i > 1 && i < r.pieces.length - 2) { const m = q.a.map((x, k) => (x + q.b[k]) / 2); if (blocked(F, m[0], m[1], m[2] + 20, 60)) bad.push(`${r.name} ${i}`); } clean("no block stands on a road", bad);
    for (const r of MAP.rides) for (const q of r.line.slice(2)) if (blocked(F, q[0], q[1], q[2], 72)) bad.push(`${r.name} ${q.map(Math.round)}`); clean("no wind stream goes through a block", bad);
});
// ---- cells, armory, portals
part("round", () => {
    const w = world(3), [g, t, u] = w.players; w.tick(1); const c = MAP.cells[0], at = () => w.entity("cell_0").at; ok("cells are closed at the start", dist(at(), c.at) < .01); t.p = [-200, 0, 4];
    const cells = MAP.pads.cells; t.p = [cells[0], cells[1] - 80, 324]; w.press(t, cells); w.tick(1); ok("a prisoner can not open the cells", dist(at(), c.at) < .01); g.p = [...t.p]; t.p = [-200, 0, 4]; w.press(g, cells); w.tick(1); ok("a guard can: all 12 are open", MAP.cells.every(q => dist(w.entity(q.name).at, q.to) < .01)); w.press(g, cells); w.tick(1); ok("and closes them", dist(at(), c.at) < .01); w.tick(80); ok("closed by a guard: they stay closed", dist(at(), c.at) < .01);
    w.cb.OnRoundStart(); w.tick(59); const before = dist(at(), c.at); w.tick(2.5); ok("alone after 60 s", before < .01 && dist(at(), c.to) < .01);
    for (const d of MAP.doors) { const e = w.entity(d.name); t.p = [d.at[0] - 40, d.at[1], 4]; g.p = [0, 0, 4]; w.tick(1); const shut = dist(e.at, d.at) < .01; g.p = [d.at[0] - 40, d.at[1], 4]; w.tick(1); const open = dist(e.at, d.to) < .01; g.p = [0, 0, 4]; w.tick(3); ok(`${d.name} opens for guards only and closes again`, shut && open && dist(e.at, d.at) < .01); }
    t.p = u.p = [0, 0, 4]; const stand = (p, q) => { p.p = q.at[2] > 130 ? [q.at[0] - 60, q.at[1], 132] : q.at[1] > 800 ? [q.at[0], q.at[1] - 60, 4] : [q.at[0] - 60, q.at[1], 4]; w.press(p, q.at); w.tick(1.1); }, wrong = []; for (const q of MAP.guns) { stand(g, q); if (![...g.guns.values()].includes(q.weapon)) wrong.push(q.weapon); } ok(`all ${MAP.guns.length} plates give their weapon, one rifle and one pistol at a time ` + wrong, !wrong.length && g.guns.size <= 4);
    stand(t, MAP.guns.find(q => q.guards)); const none = t.guns.size; stand(t, MAP.guns[0]); stand(u, MAP.guns[1]); stand(u, MAP.guns[6]); ok("prisoners: 2 guns per round, nothing from the sniper stand", !none && t.guns.size === 1 && u.guns.size === 1);
    MAP.portals.forEach((q, i) => { t.p = [q.pad[0], q.pad[1], 4]; w.tick(.2); const stay = dist(t.p, q.pad) < 5; g.p = [q.button[0] + 70, q.button[1], 4]; w.press(g, q.button); w.tick(.2); ok(`portal ${q.name}: closed, then a guard opens it`, stay && dist(t.p, q.to) < 1); });
    const s = world(1), [p] = s.players; p.team = 2; s.tick(1); p.p = [cells[0], cells[1] - 80, 324]; s.press(p, cells); s.tick(1); ok("alone on the server a prisoner may use everything", dist(s.entity("cell_0").at, c.to) < .01);
});
// ---- parts and islands
part("islands", () => {
    const w = world(1), [p] = w.players; w.tick(1); w.chat(p, "!check"); ok("every part that the script uses is in the map: " + w.said.find(t => /parts are there|MISSING/.test(t)), w.said.some(t => /parts are there/.test(t)));
    const off = w.said.filter(t => /wrong by/.test(t)).map(t => Number(t.match(/wrong by ([\d.]+)/)[1])); ok("islands are where the script thinks, also while they fly: " + off, off.length === 6 && off.every(x => x < 12));
    let t = 1; while (!w.said.some(s => /islands are here/.test(s)) && t < 60) { w.tick(.25); t += .25; } ok(`first flight takes ${t} s`, t > 7 && t < 15);
    let h = w.home(), same = 0, bad = 0, close = 1e9; const seen = new Set(); ok("all 6 docks have an island: " + h, new Set(h).size === 6 && !h.includes(-1));
    for (let n = 0; n < 60; n++) { w.chat(p, "!shuffle"); w.tick(30, () => { if (n < 6) for (let i = 0; i < 6; i++) for (let j = 0; j < i; j++) { const a = w.entity("island_" + MAP.islands[i]).at, b = w.entity("island_" + MAP.islands[j]).at; close = Math.min(close, Math.max(Math.abs(a[0] - b[0]), Math.abs(a[1] - b[1]), Math.abs(a[2] - b[2]))); } }); const now = w.home(); if (new Set(now).size !== 6 || now.includes(-1)) bad++; now.forEach((d, i) => { if (d === h[i]) same++; seen.add(i + "" + d); }); h = now; }
    ok(`60 shuffles: ${bad} wrong, ${same} islands on the same dock as before, ${seen.size} of 36 places seen`, !bad && !same && seen.size === 36); ok(`islands never touch on the way (smallest distance ${close.toFixed(0)}, an island is 1600 wide)`, close > 1600);
    for (const n of MAP.islands) { const at = w.entity("island_" + n).at; const q = MAP.panel; p.p = [at[0] + q[0], at[1] + q[1] - 60, at[2] + 2]; w.press(p, q.map((x, i) => x + at[i])); ok(`button on island ${n}`, w.said.at(-1).includes(`island ${n} works`)); }
});
// ---- roads: a runner stays a little behind the head, a slow one falls
part("roads", () => {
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
    bad.length = 0; const c = [...Object.values(MAP.roads)].slice(0, 8); for (const r of c) for (const [i, q] of r.pieces.entries()) if (i && dist(q.a, r.pieces[i - 1].b) > .2) bad.push("hole"); const slope = Math.max(...MAP.roads.flatMap(r => r.pieces.map(q => Math.atan2(Math.abs(q.b[2] - q.a[2]), Math.hypot(q.b[0] - q.a[0], q.b[1] - q.a[1])) * 180 / Math.PI)));
    ok(`roads have no holes, steepest place ${slope.toFixed(0)} degrees (45 is the limit)`, !bad.length && slope < 40);
    bad.length = 0; for (const [i, r] of c.entries()) { const a = r.ends[1], d = MAP.docks[i]; if (!d) continue; if (dist(a, [d[1], d[2] - 800 * Math.sign(d[2]), d[3] + 2]) > 1) bad.push("end " + i); } ok("every road ends exactly at the landing of its dock " + bad, !bad.length);
});
// ---- the visible pieces: what you see is where you walk, and nothing stays behind
part("pieces", () => {
    const w = world(1), [p] = w.players, r = MAP.roads.find(q => q.name === "east"), bad = []; w.tick(14); const s = r.seeds[0]; p.p = [s[0], s[1] - 60, 4]; w.press(p, [s[0], s[1], s[2] + 20]); let solidMoved = 0, seen = new Set(), wrong = 0;
    const home = r.pieces.map(q => q.a.map((x, i) => (x + q.b[i]) / 2));
    w.tick(40, () => r.pieces.forEach((q, i) => { const a = w.entity(`east_${i}`), v = w.entity(`v_east_${i}`); if (a.at.some(x => x)) solidMoved++; if (a.on && !v.on) wrong++; if (v.on) { const d = dist(v.at, home[i]); if (d < .01) seen.add(i); if (a.on && a.since && w.now - a.since > .6 && d > 4) wrong++; } a.since = a.on ? a.since ?? w.now : undefined; }));
    ok(`road pieces: the solid part never moves (${solidMoved}), the picture fits (${wrong} wrong), ${seen.size} of ${r.pieces.length} came to rest`, !solidMoved && !wrong && seen.size === r.pieces.length);
    ok("afterwards every piece is hidden and back at its place", r.pieces.every((_, i) => { const v = w.entity(`v_east_${i}`); return !v.on && dist(v.at, home[i]) < .01 && v.ang.every(x => !x); }));
});
// ---- freeze: nobody moves while islands fly, who stands on one goes along on exactly the same spot
MAP.islands.forEach((n, nr) => part("ride" + nr, () => {
    const w = world(4), [p, yard, air, late] = w.players; ok("round start: people stand still while the first islands arrive", (w.tick(1), p.mt === 0 && yard.mt === 0)); w.tick(14); ok("and can move when they are there", p.mt === 2 && w.convars.sv_jump_impulse > 300);
    const isl = w.entity("island_" + n), roof = n === "hall" ? [-300, 400, 214] : [-600, -730, 230]; late.hp = 0; const spot = nr % 2 ? roof : [300, -640, 0]; p.p = isl.at.map((x, i) => x + spot[i]); yard.p = [-200, 0, 4]; air.p = [0, 100, 300]; air.air = true; air.v = [0, 0, -100];
    w.chat(p, "!shuffle"); w.tick(2.5); ok("free during the warning", p.mt === 2 && yard.mt === 2); let far = 0, moved = 0, wrong = 0, ticks = 0, came = 0, jump = 0, last;
    w.tick(1, () => { if (air.air) { air.v[2] -= 800 * dt; air.p[2] += air.v[2] * dt; if (air.p[2] <= 0) { air.p[2] = 0; air.air = false; } } }); ok("who was in the air lands first, then stands still", air.p[2] === 0 && air.mt === 0);
    w.tick(4); late.hp = 100; late.p = [-1105, -550, 4]; w.tick(.1); ok("a new life in the middle of the flight stands still too", late.mt === 0);
    w.tick(30, () => { if (p.mt !== 0) return; ticks++; const d = p.p.map((x, i) => x - isl.at[i] - spot[i]); wrong = Math.max(wrong, Math.hypot(d[0], d[1]), Math.abs(d[2] - 3)); far = Math.max(far, dist(p.p, spot)); });
    const end = p.p.map((x, i) => x - isl.at[i] - spot[i]); ok(`island ${n}: carried for ${(ticks * dt).toFixed(0)} s, at most ${wrong.toFixed(1)} from the spot, at the end ${dist(end, [0, 0, 1]).toFixed(1)}`, ticks > 300 && wrong < 9 && dist(end, [0, 0, 1]) < .1);
    ok("everybody can move again, the one in the yard never left", w.players.every(q => q.mt === 2 && q.hp === 100) && dist(yard.p, [-200, 0, 4]) < .01 && w.convars.sv_jump_impulse > 300);
    w.chat(p, "!shuffle"); w.tick(5); const froze = p.mt === 0; p.p = [-1105, -550, 4]; yard.p = [-1000, -550, 4]; if (nr % 2) { p.p = isl.at.map((x, i) => x + spot[i]); w.cb.OnRoundStart(); w.tick(.5); p.p = [-1105, -550, 4]; p.mt = 2; w.cb.OnPlayerReset({ player: p.pawn }); } else w.cb.OnRoundStart(); w.tick(16); ok("a new round in the middle of a flight sets everybody free at its end", froze && w.players.every(q => q.mt === 2) && dist(p.p, [-1105, -550, 4]) < .01);
}));
part("top", () => {     // the ground waits for frozen feet
    const w = world(1), [p] = w.players; w.tick(14); const r = MAP.roads.find(q => q.name === "east"), s = r.seeds[0]; p.p = [s[0], s[1] - 60, 4]; w.press(p, [s[0], s[1], s[2] + 20]); w.tick(5); const on = () => r.pieces.map((_, i) => w.entity("east_" + i).on ? 1 : 0).join(""), k = r.pieces.findLastIndex((_, i) => w.entity("east_" + i).on) - 2; w.chat(p, "!shuffle"); w.tick(3.1); const j = r.pieces.findLastIndex((_, i) => w.entity("east_" + i).on) - 2, q = r.pieces[j]; p.p = q.a.map((x, i) => (x + q.b[i]) / 2); w.tick(.1); const before = on(); w.tick(8); ok("a wild road waits while the islands move", p.mt === 0 && before.includes("1") && on() === before); w.tick(50); ok("and goes on afterwards", p.mt === 2 && !on().includes("1"));
    w.chat(p, "!shuffle"); w.tick(2.8); const f = MAP.rocks[1]; p.p = [...f]; w.tick(6); ok("a falling rock waits too", w.entity("rock_1").at[2] === f[2] && w.entity("rock_1").on && p.mt === 0);
});
// ---- table
part("table", () => {
    const w = world(1), [p] = w.players; w.tick(14); p.p = [...MAP.pads[1]]; p.p[1] -= 90; p.p[2] = 324; w.press(p, MAP.pads[1]); const on = () => MAP.roads[1].pieces.filter((_, i) => w.entity("road1_" + i).on).length; w.tick(8); const full = on(); w.press(p, MAP.pads[1]); w.tick(4); const blink = on(); w.tick(4); ok(`table: the road grows (${full}), warns (${blink}) and falls (${on()})`, full === MAP.roads[1].pieces.length && blink === full && !on());
    w.chat(p, "!all"); w.tick(8); w.chat(p, "!shuffle"); w.tick(4); ok("a shuffle takes the roads away before the islands leave", MAP.roads.slice(0, 6).every(r => r.pieces.every((_, i) => !w.entity(`${r.name}_${i}`).on))); w.press(p, MAP.pads[1]); w.tick(3); ok("no road while the islands move", !on());
    w.tick(30); for (const k of ["weather", "speed", "shuffle"]) { p.p = [MAP.pads[k][0], MAP.pads[k][1] - 80, 324]; w.press(p, MAP.pads[k]); } ok("table: weather, speed and shuffle " + w.said.slice(-3).join(" | "), /leave in 3/.test(w.said.at(-1)) && w.said.some(t => /Weather: clouds/.test(t)) && w.said.some(t => /roads: fast/.test(t)));
    w.tick(5); w.cb.OnRoundStart(); w.tick(14); ok("a new round in the middle of a shuffle", new Set(w.home()).size === 6 && !w.home().includes(-1));
});
// ---- wind, mushroom, rocks, fall, weather
part("air", () => {
    const w = world(1), [p] = w.players; w.tick(14); const bad = [];
    for (const r of MAP.rides) for (const kind of ["clear", "wind"]) { w.chat(p, "!weather " + kind); p.p = [r.pad[0] + 30, r.pad[1], r.pad[2] + 2]; p.v = [0, 0, 0]; p.fly = true; let t = 0, off = 0; w.tick(12, () => { if (p.fly && dist(p.p, r.line.at(-1)) < 60) p.fly = false; if (p.fly) { t += dt; off = Math.max(off, Math.min(...r.line.map(q => dist(q, p.p)))); } }); if (p.fly || off > 90) bad.push(`${r.name} ${kind} ${off.toFixed(0)}`); else console.log(`     wind ${r.name} ${kind}: ${t.toFixed(1)} s, at most ${off.toFixed(0)} from its line`); p.fly = false; w.tick(2); }
    ok("wind streams bring a player to their end " + bad, !bad.length);
    for (const kind of ["clear", "moon"]) { w.chat(p, "!weather " + kind); p.p = [...MAP.mushroom]; p.v = [0, 0, -50]; p.fly = true; let top = 0; w.tick(1.5, () => top = Math.max(top, p.p[2])); p.fly = false; ok(`mushroom, ${kind}: up to ${top.toFixed(0)}, the rock is at 420`, top > 520 && top < 700); p.p = [-200, 0, 4]; w.tick(1); }
    const k = MAP.rocks[2]; p.p = [k[0], k[1], k[2]]; w.tick(.5); const at = w.entity("rock_2").at[2]; p.p = [-200, 0, 4]; w.tick(1); const low = w.entity("rock_2").at[2]; w.tick(2); const gone = !w.entity("rock_2").on; w.tick(8); ok(`falling rock: waits (${at}), falls (${low.toFixed(0)}), gone (${gone}), back`, at === k[2] && low < k[2] - 50 && gone && w.entity("rock_2").on && w.entity("rock_2").at[2] === k[2]);
    w.chat(p, "!weather storm"); w.tick(60); ok("storm: rocks fall and come back, thunder", w.heard.filter(x => x === "snd_thunder").length > 5); w.chat(p, "!weather clear"); const n = w.heard.length; w.tick(30); ok("no lightning after the storm", !w.heard.slice(n).includes("snd_thunder")); for (const k of ["clear", "clouds", "storm", "moon", "wind"]) { w.chat(p, "!weather " + k); w.tick(1); const on = ["sky_clouds", "sky_storm", "sky_moon", "look_clear", "look_clouds", "look_storm", "look_moon", "look_wind", "look_flash", "rain", "gust"].filter(x => w.entity(x).on).join(" "), want = { clear: "look_clear", clouds: "sky_clouds look_clouds", storm: "sky_storm look_storm rain", moon: "sky_moon look_moon", wind: "look_wind gust" }[k]; ok(`weather ${k} shows: ${on}`, on === want); } w.chat(p, "!weather clear");
    for (const place of ["main", "table", "cell", "gallery", "armory", "lift", "east", "west", "mushroom", "wind", "ledge", "hide", "sniper", "climb", "easy", "medium", "hard", "extreme", "rocks", ...MAP.islands]) { const from = [...p.p]; w.chat(p, "!go " + place); if (dist(from, p.p) < 5 && place !== "main") bad.push(place); } ok("every !go place " + bad, !bad.length);
    for (const c of ["!help", "!where", "!ride wipeout", "!nonsense", "!road ne"]) w.chat(p, c); w.tick(2); w.cb.OnRoundStart(); p.p = [0, 1500, -2200]; w.tick(dt * 2); ok("a fall before the cells open brings you back", p.hp === 100 && p.p[2] === 4); w.tick(85); p.p = [0, 1500, -2200]; w.tick(dt * 2); ok("later falling into the clouds kills", p.hp <= 0);
});
ok("no script errors " + [...new Set(allErrors)].join(" | "), !allErrors.length);
