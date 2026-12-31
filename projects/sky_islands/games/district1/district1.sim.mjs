// node projects/sky_islands/games/district1/district1.sim.mjs   District 1 and its four games together on one fake server: walking in and out, who plays, desks, losers, way out, death, falling. The games themselves have own tests; the look only the game can show.
import fs from "node:fs";
const DIR = (process.env.GAMES_OUT ?? "C:/Program Files (x86)/Steam/steamapps/common/Counter-Strike Global Offensive/content/csgo_addons/jail_sky_games") + "/maps/scripts/", GAMES = ["colors", "lasers", "rope", "dodge"], ARENA = ["stadium", "slither", "longjump"], ALL = [...GAMES, ...ARENA], names = new Set(JSON.parse(fs.readFileSync(DIR + "district1_names.json", "utf8")));
const js = Object.fromEntries(ALL.map(n => [n, fs.readFileSync(`${DIR}d1_${n}.js`, "utf8")])), O = {}, AREA = {}, M = {}; for (const n of ALL) { O[n] = JSON.parse(js[n].match(/^const O = (\[.*?\])/m)[1]); AREA[n] = JSON.parse(js[n].match(/^const AREA = (\[.*?\])/m)[1]); M[n] = JSON.parse(js[n].match(/\bMAP = (\{.*?\});?\s*(?:\/\/.*)?$/m)[1]); }
let good = 0, bad = 0; const ok = (n, c) => { if (!c) { bad++; console.log("FAIL", n); } else { good++; console.log("ok  ", n); } };
function world() {
    let time = 1; const logs = [], ents = new Map(), scripts = {}, missing = new Set(), calls = {}, convars = {}, men = [];
    const v = (x = 0, y = 0, z = 0) => ({ x, y, z });
    const ent = name => { if (!names.has(name)) { missing.add(name); return; } if (!ents.has(name)) ents.set(name, new Proxy({ name, at: v(), text: undefined, screens: {}, IsValid: () => true, GetAbsOrigin() { return this.at; }, GetAbsVelocity: () => v(), GetAbsAngles: () => ({ pitch: 0, yaw: 0, roll: 0 }), Teleport(o) { if (o.position) { for (const k of "xyz") if (!Number.isFinite(o.position[k])) throw Error("bad place for " + name); this.at = o.position; } }, Move(o) { if (o.position) this.at = o.position; if (o.angles) this.angles = o.angles; }, FireInput(o) { if (o.input === "SetMessage") this.text = o.value; if (/^(En|Dis)able$/.test(o.input)) this.on = o.input === "Enable"; },
        SetHasClassForPlayer(s, id, c, on) { (this.screens[s] ??= {})[id + "." + c] = on; }, SetDialogVariableStringForPlayer(s, id) { (this.screens[s] ??= {})[id] = 1; }, ResetForPlayer(s) { delete this.screens[s]; }, Reset() { this.screens = {}; }, SetInputCaptureEnabled(s, on) { men[s].mouse = on ? name : undefined; }, GetClassName: () => "x", GetEntityName: () => name, GetOwner: () => undefined }, { get: (t, k) => k in t ? t[k] : typeof k === "string" && /^[A-Z]/.test(k) ? () => undefined : undefined })); return ents.get(name); };
    function join(bot = false, team = 2) {
        const m = { slot: men.length, bot, team, live: true, hp: 100, at: v(-1800, -470, 4), vel: v(), move: 2, keys: new Set(), camera: 0, jumps: 0 };
        const cam = new Proxy({ SetMode: k => m.camera = k, GetMode: () => m.camera }, { get: (t, k) => t[k] ?? (() => v()) });
        m.pawn = new Proxy({ IsValid: () => true, IsAlive: () => m.live, GetTeamNumber: () => m.team, GetPlayerController: () => m.ctl, GetAbsOrigin: () => ({ ...m.at }), GetEyePosition: () => v(m.at.x, m.at.y, m.at.z + 64), GetEyeAngles: () => ({ pitch: 0, yaw: m.yaw ?? 0, roll: 0 }), GetAbsAngles: () => ({ pitch: 0, yaw: 0, roll: 0 }), GetAbsVelocity: () => ({ ...m.vel }), GetGroundEntity: () => ({}), GetHealth: () => m.hp, SetHealth: h => m.hp = h, GetMaxHealth: () => 100, SetMoveType: t => m.move = t, GetMoveType: () => m.move, GetCustomCamera: () => cam,
            Teleport(o) { if (o.position) { for (const k of "xyz") if (!Number.isFinite(o.position[k])) throw Error("bad place for a player"); m.at = { ...o.position }; m.jumps++; } if (o.velocity) m.vel = { ...o.velocity }; }, GiveNamedItem(n) { (m.given ??= []).push(n); }, TakeDamage(o) { m.hp -= o.damage; if (m.hp <= 0 && m.live) kill(m); }, Reset() { spawn(m); }, IsInputPressed: k => m.keys.has(k), WasInputJustPressed: k => m.keys.has(k), IsDucked: () => false, IsNoclipping: () => false, FindWeapon: () => undefined, FindWeaponBySlot: () => undefined }, { get: (t, k) => k in t ? t[k] : typeof k === "string" && /^[A-Z]/.test(k) ? () => undefined : undefined });
        m.ctl = { GetPlayerSlot: () => m.slot, GetPlayerPawn: () => m.pawn, GetPlayerName: () => "P" + m.slot, IsBot: () => m.bot, IsConnected: () => true, IsValid: () => true, GetTeamNumber: () => m.team }; men.push(m); spawn(m); return m;
    }
    const fire = (what, e) => Object.values(scripts).map(s => s.on[what]?.(e)), afters = [];
    function spawn(m) { m.live = true; m.hp = 100; m.at = v(-1800, -470, 4); m.move = 2; fire("OnPlayerReset", { player: m.pawn }); run_(); } function run_() { while (afters.length) afters.shift()(); }
    function kill(m) { m.live = false; fire("OnPlayerKill", { player: m.pawn }); }
    for (const n of ["district1", ...ALL]) {
        const s = scripts[n] = { on: {}, next: 0, runs: 0 }, src = fs.readFileSync(`${DIR}${n === "district1" ? n : "d1_" + n}.js`, "utf8"), used = src.match(/^import \{([^}]*)\}/m)[1].split(",").map(x => x.trim());
        const kinds = new Proxy({}, { get: (_, k) => k }), Instance = new Proxy({ GetGameTime: () => time, SetThink: f => s.think = f, SetNextThink: t => s.next = t, GetAllPlayerControllers: () => men.map(m => m.ctl), QueueAfterThinks: f => afters.push(f), TraceBullet: () => ({ didHit: false, fraction: 1, end: v() }), TraceLine: () => ({ didHit: false, fraction: 1, end: v() }) }, { get: (t, k) => t[k] ?? (String(k).startsWith("On") ? f => s.on[k] = f : () => undefined) });
        const give = { Instance, Console: { Log: t => { if (/problem/.test(t)) logs.push(n + " " + t); }, SetConvar: (k, x) => convars[k] = x, ServerCommand: c => (calls.server ??= []).push(c) }, Entities: new Proxy({ FindByName: name => { const e = ent(name); return e ? [e] : []; } }, { get: (t, k) => t[k] ?? (() => []) }) };
        new Function(...used, src.replace(/^import .*$/m, ""))(...used.map(u => give[u] ?? kinds));
    }
    fire("OnActivate");
    scripts.district1?.think();
    fire("OnRoundStart");
    const w = { men, logs, ents, scripts, missing, convars, calls, join, spawn, kill, fire, now: () => time, tick(sec, each) { for (let i = 0; i < Math.round(sec * 64); i++) { time += 1 / 64; each?.(); for (const s of Object.values(scripts)) if (s.next <= time) { s.runs++; s.think(); } run_(); } },
        where(m) { for (const n of ALL) { const b = AREA[n], x = m.at.x - O[n][0], y = m.at.y - O[n][1], z = m.at.z - O[n][2]; if (x > b[0] && y > b[1] && z > b[2] && x < b[3] && y < b[4] && z < b[5]) return n; } return "street"; }, screens: (n, m) => ents.get(`${n}_${n}_hud`)?.screens[m.slot],
        walk(m, x, y, z) { m.at.z = z; for (let i = 0; i < 640; i++) { const d = Math.hypot(x - m.at.x, y - m.at.y), before = m.jumps; if (d < 3) break; m.at.x += (x - m.at.x) / d * Math.min(4, d); m.at.y += (y - m.at.y) / d * Math.min(4, d); w.tick(1 / 64); if (m.jumps !== before && Math.hypot(x - m.at.x, y - m.at.y) > 200) return true; } return false; } }; return w;
}

const abs = (n, p) => ({ x: p[0] + O[n][0], y: p[1] + O[n][1], z: p[2] + O[n][2] }), FIELD = { colors: [440, 440], lasers: [400, 400], rope: [470, 66], dodge: [250, 190], stadium: [1100, 640], slither: [655, 655], longjump: [720, 528] }, on = (n, m, e = 30) => { const x = m.at.x - O[n][0], y = m.at.y - O[n][1]; return Math.abs(x) < FIELD[n][0] + e && Math.abs(y) < FIELD[n][1] + e; };
const spot = (n, i, k = 6) => abs(n, [FIELD[n][0] * .8 * (2 * i / (k - 1) - 1), FIELD[n][1] * .3 * (i % 2 ? 1 : -1), 3]), tap = (w, m, ...k) => { k.forEach(q => m.keys.add(q)); w.tick(1 / 64); k.forEach(q => m.keys.delete(q)); w.tick(.05); };
function desk(w, n, m, i = 0) { const d = M[n].desks[i]; m.at = abs(n, [d[0] - 40, d[1], d[2] - 64]); m.yaw = 0; w.tick(.1); tap(w, m, "USE"); return m.mouse?.startsWith(n); }
const press = (w, n, m, id) => { w.fire("OnCustomHudClicked", { player: m.ctl, layout: w.ents.get(`${n}_${n}_hud`), buttonId: id }); w.tick(1 / 64); };
{   // the street belongs to nobody, and through every field you can walk while no game runs
    const w = world(), a = w.join(), b = w.join(false, 3); w.tick(9); const r = Object.fromEntries(GAMES.map(n => [n, w.scripts[n].runs])); w.tick(2); ok("the games sleep while the street is empty", GAMES.every(n => w.scripts[n].runs - r[n] < 15)); ok("no screen, no mouse on the street", GAMES.every(n => !w.screens(n, a)) && !a.mouse);
    for (const n of GAMES) { a.at = spot(n, 0); w.tick(.3); const j = a.jumps; for (let i = 0; i < 6; i++) { a.at = spot(n, i); w.tick(.4); } ok(`${n}: walking over the field, nobody pushes him`, a.jumps === j && w.where(a) === n); if (n === "lasers") ok("  no wall around the glass", w.ents.get("lasers_fence")?.on === false); a.at = { x: -1800, y: -470, z: 4 }; w.tick(.5); ok("  back on the street: no screen, own eyes", !w.screens(n, a) && !a.mouse && (!a.camera || a.camera === "DISABLED")); }
    a.at = { x: 600, y: 200, z: -1000 }; w.tick(.2); ok("who falls between the isles is back", a.at.z > 0); w.kill(a); w.tick(4); ok("the dead come back, at the spawn", a.live && a.at.x === -1800); ok("no errors " + w.logs.slice(0, 5).join(" | "), !w.logs.length);
}
for (const n of GAMES) {   // a guard starts the game from the desk: the prisoners on the field play, the one beside it and the guard do not
    const w = world(), T = [0, 1, 2, 3, 4, 5].map(() => w.join()), late = w.join(), cop = w.join(false, 3); w.tick(9); T.forEach((m, i) => m.at = spot(n, i)); const side = M[n].watch?.at(-1) ?? M[n].out.at(-1); late.at = abs(n, side); w.tick(.5); ok(`${n}: a prisoner can not use the desk`, !desk(w, n, late)); late.at = abs(n, side); w.tick(.2);
    ok("  the guard can, all desks", M[n].desks.every((_, i) => { const q = desk(w, n, cop, i); if (i < M[n].desks.length - 1) { press(w, n, cop, "close"); w.tick(.2); } return q; })); const j = late.jumps, c = cop.jumps; press(w, n, cop, "start"); w.tick(n === "colors" ? 2 : .5); const run = () => T.filter(m => w.screens(n, m)); ok("  who stands on it plays", T.every(m => on(n, m)) && run().length === 6); ok("  who stands beside it is left alone, the guard too", late.jumps === j && cop.jumps === c);
    if (n === "lasers") ok("  the wall is there now", w.ents.get("lasers_fence").on === true); w.tick(5);
    if (n !== "colors") { late.at = spot(n, 3); w.tick(.3); ok("  who walks into a running game is put on the street", !on(n, late, 0)); }
    const p = T[0]; p.keys.add("WALK"); tap(w, p, "USE"); p.keys.delete("WALK"); w.tick(.1); tap(w, p, "RELOAD"); w.tick(.3); ok("  help card, R: out, next to the field", !on(n, p, 0) && w.where(p) === n);
    const f = T[1]; f.at = abs(n, [0, n === "dodge" ? 260 : n === "rope" ? 160 : 0, n === "lasers" ? -190 : -230]); if (n === "lasers") f.at.z = O[n][2] - 199; w.tick(n === "lasers" ? .05 : .3); if (n !== "lasers") ok("  who falls is taken out of the hole", f.at.z > O[n][2] - 20);
    w.kill(T[2]); w.tick(4); ok("  a dead player comes back at the spawn, not in the game", T[2].live && T[2].at.x === -1800);
    cop.at = { x: -1800, y: -470, z: 4 }; w.tick(.3); w.tick(200); ok("  the game ended, nobody left on the field", T.slice(3).every(m => m.live && !on(n, m, 0)) || n === "colors"); ok("  no errors " + w.logs.slice(0, 5).join(" | "), !w.logs.length); const lost = [...w.missing].filter(q => !/_room_|_board|^colors_target_3$/.test(q)); ok("  every name exists " + lost.slice(0, 6), !lost.length);
}
{   // the armory
    const w = world(), MAP = JSON.parse(fs.readFileSync(DIR + "district1.js", "utf8").match(/^const MAP = (\{.*\});/m)[1]), t = w.join(), cop = w.join(false, 3), d = MAP.doors[0], home = { x: -1800, y: -470, z: 4 }, front = { x: d.at[0], y: d.at[1] - 60, z: d.at[2] - 56 }, z = () => w.ents.get("armory_door")?.at.z ?? d.at[2]; w.tick(2); t.at = { ...front }; w.tick(2); ok("armory: the door stays closed for a prisoner", Math.abs(z() - d.at[2]) < 1 || z() === 0);
    t.at = { ...home }; cop.at = { ...front }; w.tick(1); ok("  it opens for a guard", z() > d.at[2] + 100); cop.at = { ...home }; w.tick(3); ok("  and closes behind him", Math.abs(z() - d.at[2]) < 1);
    const take = (m, i) => { const g = MAP.guns[i], n = g.face === 0 ? [1, 0, 180] : [-1, 0, 0]; m.at = { x: g.at[0] + n[0] * 60, y: g.at[1] + n[1] * 60, z: g.at[2] - 62 }; m.yaw = n[2]; w.tick(.6); tap(w, m, "USE"); return m.given?.at(-1) === g.weapon; }; ok("  a guard gets every gun", MAP.guns.every((_, i) => take(cop, i))); ok("no theft during flight", !take(t, 0));
    w.tick(41);
    ok("no theft immediately after landing", !take(t, 0));
    w.tick(7);
    ok("  a prisoner gets two, not three", take(t, 0) && take(t, 5) && !take(t, 2) && t.given.length === 2);
    ok("  every shrine has its parts", ["_a", "_b", "_f", "_w", "_model"].every(q => MAP.guns.every(g => names.has(g.name + q)))); w.fire("OnRoundStart"); w.tick(1); ok("new round resets the lock", !take(t, 2)); w.tick(63); ok("  in the next round again", take(t, 2)); ok("  no errors " + w.logs.slice(0, 4).join(" | "), !w.logs.length);
}
{   // all four at the same time, then a new round in the middle
    const w = world(), cop = w.join(false, 3), T = Array.from({ length: 16 }, () => w.join()); w.tick(9); T.forEach((m, i) => m.at = spot(GAMES[i % 4], i >> 2, 4)); w.tick(.5); for (const n of GAMES) { desk(w, n, cop); press(w, n, cop, "start"); } cop.at = { x: -1800, y: -470, z: 4 }; const lost = new Set(); w.tick(20, () => T.forEach((m, i) => { if (!m.live) m.fell = true; /* a penalty in Colors can kill: then the spawn is right */ if (!m.fell && w.where(m) !== GAMES[i % 4]) lost.add(GAMES[i % 4]); })); ok("four games side by side, nobody is pulled out of his place " + [...lost], !lost.size);
    w.fire("OnRoundStart"); w.men.forEach(m => w.spawn(m)); w.tick(6); ok("a new round: everybody at the spawn, no errors " + w.logs.slice(0, 5).join(" | "), !w.logs.length && w.men.every(m => m.live && m.at.x === -1800));
}
{
    console.log("the plaza"); const w = world(), P = JSON.parse(fs.readFileSync(DIR + "district1.js", "utf8").match(/^const MAP = (.*);$/m)[1]).plaza, c = w.join(false, 3), t = w.join(false, 2), yaw = {};
    const seat = (m, i, k = 0) => {
        const [x,y,z] = P.flights[i].seats[k];
        m.at = {x,y,z};
    };
    const passengers = P.flights.flatMap((j,i) => j.seats.map((seatAt,k) => {
        const m = w.join();
        seat(m,i,k);
        return {m,seatAt};
    }));
    w.tick(2);
    ok("all passengers are above the docks", passengers.length === 28 && passengers.every(({m}) => m.move === "NONE" && m.at.z > 1800));
    ok("all moving jail parts exist", P.flights.every(j => j.parts.every(([n]) => names.has(n))));
    ok("24 doors in the sky", P.cells.length === 24 && P.cells.every(d => w.ents.get(d.name)?.at.z > 1800));
    for (const d of P.cells) {
        const e = w.ents.get(d.name), move = e.Move.bind(e);
        e.Move = o => { move(o); yaw[d.name] = o.angles.yaw - d.yaw; };
    }
    const press = m => { m.at = { x: P.open[0] + 50, y: P.open[1], z: P.open[2] - 46 }; w.tick(.2); const old = m.pawn.WasInputJustPressed; let once = true; m.pawn.WasInputJustPressed = k => k === "USE" && once; w.tick(1 / 64); once = false; w.tick(2); m.pawn.WasInputJustPressed = old; };
    press(t);
    ok("a prisoner cannot launch", !Object.keys(yaw).length);
    press(c);
    ok("a guard launches the fleet", P.cells.every(d => Math.abs(yaw[d.name]) > 1));
    const late = w.join();
    seat(late, 3);
    w.tick(.1);
    ok("late spawn joins its moving jail", late.move === "NONE" && late.at.z > 1800);
    w.tick(22);
    ok("a guard opens all after landing", P.cells.every(d => Math.abs(yaw[d.name] - d.turn) < .01));
    ok("passengers land on their own floor", passengers.every(({m,seatAt:[x,y,z]}) =>
        m.move === "WALK" && Math.hypot(m.at.x-x,m.at.y-y,m.at.z-z)<.1));
    ok("jail parts return to their exact docks", P.flights.every(j => j.parts.every(([n,x,y,z]) => {
        const v = w.ents.get(n).at;
        return Math.hypot(v.x-x,v.y-y,v.z-z)<.1;
    })));
    t.at = { x: P.split - 1500, y: -400, z: -890 }; w.tick(.5); ok("  who falls in the west comes back to the plaza", t.at.x < P.split && t.at.z > 0); t.at = { x: 0, y: -3000, z: -890 }; w.tick(.5); ok("  who falls in the east comes back to the street", t.at.x > P.split && t.at.z > 0);
    w.fire("OnRoundStart"); w.tick(2); ok("  a new round closes them", P.cells.every(d => w.ents.get(d.name).at.z > 1800)); w.tick(46); ok("  without a guard they open by themselves", P.cells.every(d => Math.abs(yaw[d.name] - d.turn) < .01)); ok("  no errors " + w.logs.join(), !w.logs.length);
}
{
    const w = world(), p = w.join();
    const P = JSON.parse(fs.readFileSync(DIR + "district1.js", "utf8").match(/^const MAP = (.*);$/m)[1]).plaza;
    const [x,y,z] = P.flights[0].seats[0];
    p.at = {x,y,z};
    w.tick(21);
    ok("mid-flight restart starts with a frozen passenger", p.move === "NONE");
    w.fire("OnRoundStart");
    ok("restart releases previous passenger", p.move === "WALK");
    p.at = {x,y,z};
    w.tick(1);
    ok("reset passenger boards the new flight", p.move === "NONE" && p.at.z > 1800);
    p.team = 3;
    w.tick(.1);
    ok("switching teams releases the passenger", p.move === "WALK");
}
{   // the arena: the same rules as in the street
    console.log("the arena"); const MAP = JSON.parse(fs.readFileSync(DIR + "district1.js", "utf8").match(/^const MAP = (.*);$/m)[1]), home = { x: -1800, y: -470, z: 4 };
    const place = { stadium: i => [-900 + 330 * i, i % 2 ? 300 : -300, 3], longjump: i => [-600 + 220 * i, -400, 3], slither: i => [728 * Math.cos(1 + i * .9), 728 * Math.sin(1 + i * .9), 7] }, outside = n => abs(n, n === "slither" ? [-120, -838, 4] : M[n].watch.at(-1));
    for (const n of ARENA) {
        const w = world(), T = [0, 1, 2, 3, 4, 5].map(() => w.join()), late = w.join(), cop = w.join(false, 3); w.tick(9); T.forEach((m, i) => m.at = abs(n, place[n](i))); late.at = outside(n); w.tick(1); const j0 = T.map(m => m.jumps); w.tick(2); ok(`${n}: standing on the field, nobody is pushed`, T.every((m, i) => m.jumps === j0[i] && w.where(m) === n));
        if (n === "stadium") ok("  the gates are open", w.ents.get("stadium_gate_0").on === false && w.ents.get("stadium_gate_1").on === false); if (n === "longjump") ok("  no glass at the doors", w.ents.get("longjump_fence").on === false);
        ok("  a prisoner can not use the desk", !desk(w, n, late, M[n].desks.length - 1)); late.at = outside(n); w.tick(.2); ok("  the guard can, all desks", M[n].desks.every((_, i) => { const q = desk(w, n, cop, i); if (i < M[n].desks.length - 1) { press(w, n, cop, "close"); w.tick(.2); } return q; }));
        const j = late.jumps, c = cop.jumps; T.forEach((m, i) => m.at = abs(n, place[n](i))); press(w, n, cop, "start"); w.tick(.5); ok("  six play, the one beside it and the guard do not", T.every((m, i) => m.jumps > j0[i]) && late.jumps === j && cop.jumps === c);
        if (n === "stadium") ok("  the gates are closed now", w.ents.get("stadium_gate_0").on === true); if (n === "longjump") ok("  glass at the doors", w.ents.get("longjump_fence").on === true); w.tick(5);
        late.at = abs(n, n === "stadium" ? [0, 200, 3] : n === "slither" ? [100, 0, 3] : [100, -400, 3]); w.tick(.3); ok("  who walks into a running game is put outside", !on(n, late, -40) || n === "slither" && Math.hypot(late.at.x - O[n][0], late.at.y - O[n][1]) > 650);
        const p = T[0]; p.keys.add("WALK"); tap(w, p, "USE"); p.keys.delete("WALK"); w.tick(.1); tap(w, p, "RELOAD"); w.tick(.4); ok("  help card, R: out, next to the field, free to walk", w.where(p) === n && (n === "slither" ? p.at.y < O[n][1] - 800 : !on(n, p, 0)) && !/NONE/.test(p.move));
        w.kill(T[2]); w.tick(4); ok("  a dead player comes back at the spawn", T[2].live && T[2].at.x === -1800);
        desk(w, n, cop, 0); press(w, n, cop, "end"); w.tick(2); ok("  END: nobody is left on the field or frozen", T.slice(3).every(m => m.live && !/NONE/.test(m.move) && (n === "slither" || !on(n, m, 0)))); if (n === "stadium") ok("  the gates are open again", w.ents.get("stadium_gate_0").on === false); if (n === "longjump") ok("  the doors too", w.ents.get("longjump_fence").on === false);
        T.slice(3).forEach(m => m.at = { ...home }); w.tick(.5); ok("  back on the street: no screen, own eyes", T.slice(3).every(m => !w.screens(n, m) && !m.mouse && (!m.camera || m.camera === "DISABLED"))); const lost = [...w.missing].filter(q => !/_room_|_board|^colors_target_3$/.test(q)); ok("  every name exists " + lost.slice(0, 8), !lost.length); ok("  no errors " + w.logs.slice(0, 5).join(" | "), !w.logs.length);
    }
    for (const sport of ["volleyball", "hockey"]) { const w = world(), T = [0, 1, 2, 3].map(() => w.join()), cop = w.join(false, 3); w.tick(9); T.forEach((m, i) => m.at = abs("stadium", place.stadium(i))); w.tick(.3); desk(w, "stadium", cop); for (let i = 0; i < (sport === "hockey" ? 2 : 1); i++) press(w, "stadium", cop, "p0_more"); ok(`${sport}: its floor lies there`, w.ents.get("stadium_floor_" + sport).on === true && w.ents.get("stadium_floor_football").on === false); press(w, "stadium", cop, "start"); w.tick(20); ok("  it runs, no errors " + w.logs.slice(0, 4).join(" | "), !w.logs.length && T.every(m => on("stadium", m, 130))); }
    const w = world(), t = w.join(); w.tick(3); t.at = { x: -3200, y: 4400, z: -900 }; w.tick(.5); ok("who falls at the arena comes back to its south", t.at.y > 2000 && t.at.y < 2400 && t.at.z === 4); ok("  no errors " + w.logs, !w.logs.length);
}
{
    const w = world(), m = w.join();
    const {scene,puzzle} = JSON.parse(fs.readFileSync(DIR+"district1.js","utf8").match(/^const MAP = (.*);$/m)[1]).meridian;
    const use = i => {
        const [x,y,z] = puzzle.keys[i];
        m.at = {x:x-70,y,z:z-64};
        m.yaw = 0;
        tap(w,m,"USE");
        w.tick(.38);
    };
    const open = i => Math.abs(w.ents.get(puzzle.doors[i][0]).at.y-puzzle.doors[i][2])>108;
    const hand = () => w.ents.get(scene.find(e=>e[1]==="hand")[0]).angles.roll;
    w.tick(.25);
    ok("clock points at the missing hour before launch",hand()===180);
    ok("all scenery has a matching entity",scene.every(([n])=>w.ents.has(n)));
    use(4); use(0); use(1); use(2); w.tick(1);
    ok("wrong sequence and bypass cannot release either seal",!open(0)&&!open(1));
    use(1); use(0); use(2); w.tick(1);
    ok("first seal opens independently",open(0)&&!open(1));
    use(3); w.tick(1);
    ok("wrong hour leaves the second chamber closed",!open(1));
    use(4); w.tick(1);
    ok("both chambers remain accessible",open(0)&&open(1));
    w.tick(15);
    ok("hand moves during descent",hand()<180&&hand()>-180);
    w.tick(19);
    ok("landing releases the hand",hand()<-270);
    w.fire("OnRoundStart"); w.tick(.3);
    ok("round reset restores seals and clock",!open(0)&&!open(1)&&hand()===180&&!w.logs.length);
}
console.log(`${good} ok, ${bad} failed`); process.exit(bad ? 1 : 0);
