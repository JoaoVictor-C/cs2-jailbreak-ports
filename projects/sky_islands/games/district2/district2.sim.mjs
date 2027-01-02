import fs from "node:fs";
const joined=process.env.DEEP_JOINED==="1";
const prefix=joined?"uf_":"d2_";
const [dx,dy,dz]=joined?[6200,800,-1936]:[0,0,0];
const DIR = (process.env.GAMES_OUT ?? "C:/Program Files (x86)/Steam/steamapps/common/Counter-Strike Global Offensive/content/csgo_addons/jail_sky_games") + "/maps/scripts/", GAMES = ["casino","gartic","maze","roulette"], ALL = GAMES, names = new Set(JSON.parse(fs.readFileSync(DIR + "district2_names.json", "utf8")));
const js = Object.fromEntries(ALL.map(n => [n, fs.readFileSync(`${DIR}${prefix}${n}.js`, "utf8")])), O = {}, AREA = {}, M = {}; for (const n of ALL) { O[n] = JSON.parse(js[n].match(/^const O = (\[.*?\])/m)[1]); AREA[n] = JSON.parse(js[n].match(/^const AREA = (\[.*?\])/m)[1]); M[n] = JSON.parse(js[n].match(/\bMAP = (\{.*?\});?\s*(?:\/\/.*)?$/m)[1]); }
let good = 0, bad = 0; const ok = (n, c) => { if (!c) { bad++; console.log("FAIL", n); } else { good++; console.log("ok  ", n); } };
function world() {
    let time = 1; const logs = [], ents = new Map(), scripts = {}, missing = new Set(), calls = {}, convars = {}, men = [];
    const v = (x = 0, y = 0, z = 0) => ({ x, y, z });
    const ent = name => { if (!names.has(name)) { missing.add(name); return; } if (!ents.has(name)) ents.set(name, new Proxy({ name, at: v(), text: undefined, screens: {}, IsValid: () => true, GetAbsOrigin() { return this.at; }, GetAbsVelocity: () => v(), GetAbsAngles: () => ({ pitch: 0, yaw: 0, roll: 0 }), Teleport(o) { if (o.position) { for (const k of "xyz") if (!Number.isFinite(o.position[k])) throw Error("bad place for " + name); this.at = o.position; } }, Move(o) { if (o.position) this.at = o.position; if (o.angles) this.angles = o.angles; }, FireInput(o) { if (o.input === "SetMessage") this.text = o.value; if (/^(En|Dis)able$/.test(o.input)) this.on = o.input === "Enable"; },
        SetHasClassForPlayer(s, id, c, on) { (this.screens[s] ??= {})[id + "." + c] = on; }, SetDialogVariableStringForPlayer(s, id) { (this.screens[s] ??= {})[id] = 1; }, ResetForPlayer(s) { delete this.screens[s]; }, Reset() { this.screens = {}; }, SetInputCaptureEnabled(s, on) { men[s].mouse = on ? name : undefined; }, GetClassName: () => "x", GetEntityName: () => name, GetOwner: () => undefined }, { get: (t, k) => k in t ? t[k] : typeof k === "string" && /^[A-Z]/.test(k) ? () => undefined : undefined })); return ents.get(name); };
    function join(bot = false, team = 2) {
        const m = { slot: men.length, bot, team, live: true, hp: 100, at: v(-160, -240, 4), vel: v(), move: 2, keys: new Set(), camera: 0, jumps: 0 };
        const cam = new Proxy({ SetMode: k => m.camera = k, GetMode: () => m.camera }, { get: (t, k) => t[k] ?? (() => v()) });
        m.pawn = new Proxy({ IsValid: () => true, IsAlive: () => m.live, GetTeamNumber: () => m.team, GetPlayerController: () => m.ctl, GetAbsOrigin: () => ({ ...m.at }), GetEyePosition: () => v(m.at.x, m.at.y, m.at.z + 64), GetEyeAngles: () => ({ pitch: 0, yaw: m.yaw ?? 0, roll: 0 }), GetAbsAngles: () => ({ pitch: 0, yaw: 0, roll: 0 }), GetAbsVelocity: () => ({ ...m.vel }), GetGroundEntity: () => ({}), GetHealth: () => m.hp, SetHealth: h => m.hp = h, GetMaxHealth: () => 100, SetMoveType: t => m.move = t, GetMoveType: () => m.move, GetCustomCamera: () => cam,
            Teleport(o) { if (o.position) { for (const k of "xyz") if (!Number.isFinite(o.position[k])) throw Error("bad place for a player"); m.at = { ...o.position }; m.jumps++; } if (o.velocity) m.vel = { ...o.velocity }; }, GiveNamedItem(n) { (m.given ??= []).push(n); }, TakeDamage(o) { m.hp -= o.damage; if (m.hp <= 0 && m.live) kill(m); }, Reset() { spawn(m); }, IsInputPressed: k => m.keys.has(k), WasInputJustPressed: k => m.keys.has(k), IsDucked: () => false, IsNoclipping: () => false, FindWeapon: () => undefined, FindWeaponBySlot: () => undefined }, { get: (t, k) => k in t ? t[k] : typeof k === "string" && /^[A-Z]/.test(k) ? () => undefined : undefined });
        m.ctl = { GetPlayerSlot: () => m.slot, GetPlayerPawn: () => m.pawn, GetPlayerName: () => "P" + m.slot, IsBot: () => m.bot, IsConnected: () => true, IsValid: () => true, GetTeamNumber: () => m.team }; men.push(m); spawn(m); return m;
    }
    const fire = (what, e) => Object.values(scripts).map(s => s.on[what]?.(e)), afters = [];
    function spawn(m) { m.live = true; m.hp = 100; m.at = v(-160, -240, 4); m.move = 2; fire("OnPlayerReset", { player: m.pawn }); run_(); } function run_() { while (afters.length) afters.shift()(); }
    function kill(m) { m.live = false; fire("OnPlayerKill", { player: m.pawn }); }
    for (const n of ["district2", ...ALL]) {
        const s = scripts[n] = { on: {}, next: 0, runs: 0 }, src = fs.readFileSync(`${DIR}${n === "district2" ? (joined?"uf_city":n) : prefix + n}.js`, "utf8"), used = src.match(/^import \{([^}]*)\}/m)[1].split(",").map(x => x.trim());
        const kinds = new Proxy({}, { get: (_, k) => k }), Instance = new Proxy({ GetGameTime: () => time, SetThink: f => s.think = f, SetNextThink: t => s.next = t, GetAllPlayerControllers: () => men.map(m => m.ctl), QueueAfterThinks: f => afters.push(f), TraceBullet: () => ({ didHit: false, fraction: 1, end: v() }), TraceLine: () => ({ didHit: false, fraction: 1, end: v() }) }, { get: (t, k) => t[k] ?? (String(k).startsWith("On") ? f => s.on[k] = f : () => undefined) });
        const give = { Instance, Console: { Log: t => { if (/problem/.test(t)) logs.push(n + " " + t); }, SetConvar: (k, x) => convars[k] = x, ServerCommand: c => (calls.server ??= []).push(c) }, Entities: new Proxy({ FindByName: name => { const e = ent(name); return e ? [e] : []; } }, { get: (t, k) => t[k] ?? (() => []) }) };
        new Function(...used, src.replace(/^import .*$/m, ""))(...used.map(u => give[u] ?? kinds));
    }
    fire("OnActivate");
    scripts.district2?.think();
    fire("OnRoundStart");
    const w = { men, logs, ents, scripts, missing, convars, calls, join, spawn, kill, fire, now: () => time, tick(sec, each) { for (let i = 0; i < Math.round(sec * 64); i++) { time += 1 / 64; each?.(); for (const s of Object.values(scripts)) if (s.next <= time) { s.runs++; s.think(); } run_(); } },
        where(m) { for (const n of ALL) { const b = AREA[n], x = m.at.x - O[n][0], y = m.at.y - O[n][1], z = m.at.z - O[n][2]; if (x > b[0] && y > b[1] && z > b[2] && x < b[3] && y < b[4] && z < b[5]) return n; } return "street"; }, screens: (n, m) => ents.get(`${n}_${n}_hud`)?.screens[m.slot],
        walk(m, x, y, z) { m.at.z = z; for (let i = 0; i < 640; i++) { const d = Math.hypot(x - m.at.x, y - m.at.y), before = m.jumps; if (d < 3) break; m.at.x += (x - m.at.x) / d * Math.min(4, d); m.at.y += (y - m.at.y) / d * Math.min(4, d); w.tick(1 / 64); if (m.jumps !== before && Math.hypot(x - m.at.x, y - m.at.y) > 200) return true; } return false; } }; return w;
}

const abs = (n, p) => ({ x: p[0] + O[n][0], y: p[1] + O[n][1], z: p[2] + O[n][2] }), FIELD = { casino:[400,280],gartic:[380,180],maze:[560,560],roulette:[280,280] }, on = (n, m, e = 30) => { const x = m.at.x - O[n][0], y = m.at.y - O[n][1]; return Math.abs(x) < FIELD[n][0] + e && Math.abs(y) < FIELD[n][1] + e; };
const spot = (n, i, k = 6) => abs(n, [FIELD[n][0] * .8 * (2 * i / (k - 1) - 1), FIELD[n][1] * .3 * (i % 2 ? 1 : -1), 3]), tap = (w, m, ...k) => { k.forEach(q => m.keys.add(q)); w.tick(1 / 64); k.forEach(q => m.keys.delete(q)); w.tick(.05); };
function desk(w, n, m, i = 0) { const d = M[n].desks[i]; m.at = abs(n, [d[0] - 40, d[1], d[2] - 64]); m.yaw = 0; w.tick(.1); tap(w, m, "USE"); return m.mouse?.startsWith(n); }
const press = (w, n, m, id) => { w.fire("OnCustomHudClicked", { player: m.ctl, layout: w.ents.get(`${n}_${n}_hud`), buttonId: id }); w.tick(1 / 64); };
for (const n of ALL) {
    const w=world(), ts=Array.from({length:6},()=>w.join()), cop=w.join(false,3),late=w.join()
    w.tick(7)
    ts.forEach((m,i)=>m.at=spot(n,i))
    w.tick(.6)
    ok(n+" registers visitors",ts.every(m=>w.where(m)===n))
    ok(n+" denies T desk",!desk(w,n,late))
    late.at=abs(n,M[n].watch.at(-1))
    w.tick(.4)
    ok(n+" opens CT desk",desk(w,n,cop))
    press(w,n,cop,"close")
    w.tick(.25)
    ok(n+" guard balcony desk",desk(w,n,cop,1))
    const j=late.jumps
    press(w,n,cop,"start")
    w.tick(6)
    ok(n+" leaves bystander alone",late.jumps===j)
    ok(n+" field HUD",ts.every(m=>w.screens(n,m)))
    ok(n+" runtime "+w.logs.slice(0,2),!w.logs.length)
}
{
    const w=world(),m=w.join()
    w.tick(5)
    m.at={x:250+dx,y:22+dy,z:704+dz}
    tap(w,m,"USE")
    w.tick(19)
    ok("Hoist ascends",m.at.z-dz===2004)
    tap(w,m,"USE")
    w.tick(19)
    ok("Hoist descends",m.at.z-dz===708)
    m.at.z=-600+dz
    w.tick(.1)
    ok("fall recovery",m.at.z-dz===4)
}
for (const d of JSON.parse(fs.readFileSync(`${DIR}district2.js`,"utf8").match(/^const MAP = (\{.*\});$/m)[1]).doors) {
    const door=w=>w.ents.get(d.name).at, put=(m,along,z=0)=>m.at={x:d.at[0]+d.way[0]*along+dx,y:d.at[1]+d.way[1]*along+dy,z:z+dz};
    const shut=w=>Math.hypot(door(w).x-d.at[0]-dx,door(w).y-d.at[1]-dy,door(w).z-d.at[2]-dz)<.01, open=w=>Math.hypot(door(w).x-d.to[0]-dx,door(w).y-d.to[1]-dy)<.01;
    const w=world(),t=w.join(),cop=w.join(false,3);
    w.fire("OnRoundStart");
    put(t,-40); cop.at={x:dx,y:-300+dy,z:dz};
    w.tick(2);
    ok(d.name+" stays shut for a prisoner",shut(w));
    put(cop,-60);
    w.tick(.6);
    ok(d.name+" opens for a guard",open(w));
    cop.at={x:dx,y:-300+dy,z:dz};
    w.tick(2);
    ok(d.name+" shuts in front of a prisoner",shut(w));
    put(cop,60); w.tick(.6); put(t,5); put(cop,300,224);
    w.tick(2);
    ok(d.name+" waits for who stands in it",open(w));
    put(t,-300); w.tick(2);
    ok(d.name+" shuts again",shut(w));
    put(cop,0,224); w.tick(1);
    ok(d.name+" ignores a guard on the roof",shut(w));
    put(cop,-60,0); w.tick(1); cop.at={x:dx,y:-300+dy,z:dz};
    w.fire("OnRoundStart");
    if (!joined) ok(d.name+" is shut in a new round",shut(w));
    const alone=world(),solo=alone.join(); alone.fire("OnRoundStart"); put(solo,-60); alone.tick(1);
    ok(d.name+" stays shut for a prisoner without guards",shut(alone));
}
console.log(good+" ok, "+bad+" failed")
if(bad) process.exitCode=1
