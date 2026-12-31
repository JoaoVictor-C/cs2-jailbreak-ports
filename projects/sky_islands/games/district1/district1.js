// District 1: only what no game does. The armory: its door goes up for guards, guns are taken from the wall with E, prisoners may take GUNS_FOR_T per round (rules of João from map/sky_base.js). Who falls between the isles comes back to the street, the dead come back (test map). The games run in d1_GAME.js, each sees only who is near its field (fit.py).
import { Instance, Console, Entities, CSMoveType, CSInputs, CSGearSlot } from "cs_script/point_script";
const MAP = /*MAPDATA*/{};
const SETTINGS = { sv_airaccelerate: 300, sv_enablebunnyhopping: true, sv_falldamage_scale: 0, mp_freezetime: 0, mp_buytime: 0, mp_roundtime: 60, mp_ignore_round_win_conditions: true, mp_warmuptime: 0, mp_solid_teammates: 0, mp_autoteambalance: false, mp_limitteams: 0, mp_give_player_c4: false, mp_autokick: false, mp_t_default_secondary: "" }, GUNS_FOR_T = 2, CELLS_WAIT = 15;
const settings = () => { for (const [k, v] of Object.entries(SETTINGS)) Console.SetConvar(k, v); }, died = new Map(); let turn = 0, told = false, last = 0, stolen = 0; const nextGun = new Map(), doors = MAP.doors.map(d => ({ ...d, k: 0, until: 0 }));
const sound = (name, [x, y, z]) => { for (const e of Entities.FindByName("snd_" + name)) { e.Teleport({ position: { x, y, z } }); e.FireInput({ input: "StartSound" }); } };
const guards = () => Instance.GetAllPlayerControllers().some(c => c?.IsConnected() && !c.IsBot() && c.GetPlayerPawn()?.GetTeamNumber() === 3);        // nobody plays guard: everything is allowed, for tests
function gates(men, now, dt) {
    for (const d of doors) {
        const near = men.some(({ w, guard }) => { const q = w.GetAbsOrigin(); return guard && Math.hypot(q.x - d.at[0], q.y - d.at[1]) < 120 && Math.abs(q.z - d.at[2] + 56) < 90; }); if (near) { if (now > d.until && !d.k) sound("door", d.at); d.until = now + 1.5; }
        const k = Math.max(0, Math.min(1, d.k + (now < d.until ? dt : -dt) / .5)); if (k === d.k) continue; d.k = k; const [x, y, z] = d.at.map((a, i) => a + (d.to[i] - a) * k); for (const e of Entities.FindByName(d.name)) e.Move({ position: { x, y, z } });
    }
}
function wall({ w, guard, slot }, now) {
    if (!w.WasInputJustPressed(CSInputs.USE) || now < (nextGun.get(slot) ?? 0)) return; const e = w.GetEyePosition(), a = w.GetEyeAngles(), p = a.pitch * Math.PI / 180, y = a.yaw * Math.PI / 180, d = [Math.cos(p) * Math.cos(y), Math.cos(p) * Math.sin(y), -Math.sin(p)]; let best, off = 34;        // the gun itself or the stone below it
   
    for (const g of MAP.guns) for (const down of [0, 45, 85]) { const v = [g.at[0] - e.x, g.at[1] - e.y, g.at[2] - down - e.z], l = v.reduce((s, q, i) => s + q * d[i], 0), o = l > 0 && l < 180 ? Math.hypot(...v.map((q, i) => q - d[i] * l)) : 99; if (o < off) { off = o; best = g; } }
    if (!best) return; nextGun.set(slot, now + .5); if (!guard && (!landed || now - landed < 25 || stolen >= GUNS_FOR_T)) return sound("no", best.at); if (!guard) stolen++;
    const old = w.FindWeaponBySlot(/deagle|usp/.test(best.weapon) ? CSGearSlot.PISTOL : CSGearSlot.RIFLE); if (old) w.DestroyWeapon(old); w.GiveNamedItem(best.weapon, true); sound("click", best.at); best.taken = now; const f = "burst_" + burst++ % 4; for (const e of Entities.FindByName(f)) { e.Teleport({ position: { x: best.at[0], y: best.at[1], z: best.at[2] } }); e.FireInput({ input: "Stop" }); e.FireInput({ input: "Start" }); }
}
let burst = 0, looked = 0;
function shrines(men, now) {        // the rings turn faster when somebody comes near. A weapon that was taken grows back out of the light
    for (const g of MAP.guns) if (g.taken !== undefined) { const k = Math.min(1, (now - g.taken) / 1.2), q = 1 - (1 - k) ** 3; for (const e of Entities.FindByName(g.name + "_model")) e.SetModelScale(g.size * Math.max(.02, q)); if (k === 1) g.taken = undefined; }
    if (now < looked) return; looked = now + .2;
    for (const g of MAP.guns) {
        const near = men.some(({ w }) => { const q = w.GetAbsOrigin(); return Math.hypot(q.x - g.at[0], q.y - g.at[1]) < 150 && Math.abs(q.z - g.at[2] + 108) < 70; }); if (near === g.near) continue; if (near && g.near === false) sound("near", g.at); g.near = near;
        for (const [part, slow, fast] of [["_a", .3, 1], ["_b", .3, 1], ["_f", .4, 1], ["_w", .5, .25]]) for (const e of Entities.FindByName(g.name + part)) e.FireInput({ input: "SetSpeed", value: near ? fast : slow });        // the weapon itself slows down, so that it can be looked at
    }
}
// Rotate all twelve dock footprints together. This keeps their horizontal
// separation invariant. Only descend once each jail is over its own dock.
const fleet = MAP.plaza.flights, riders = new Map(), zero = { x: 0, y: 0, z: 0 };
const smooth = x => x <= 0 ? 0 : x >= 1 ? 1 : x*x*(3-2*x);
let start, launch, rotation, landed, doorsOpen;
function pose(i, t) {
    const angle = rotation * (1 - smooth(t / 12));
    const c = Math.cos(angle), s = Math.sin(angle), [cx, cy] = MAP.plaza.center;
    const up = (2050 + 165 * Math.sin(i * 1.7 + t)) * (1 - smooth((t - 12 - i * .48) / 4.7));
    return { yaw: angle * 180 / Math.PI, point: (x, y, z) => ({
        x: cx + (x-cx)*c - (y-cy)*s, y: cy + (x-cx)*s + (y-cy)*c, z: z + up
    }) };
}
function placeFleet(t, jump) {
    for (const [i, jail] of fleet.entries()) {
        const f = pose(i, t);
        for (const [name, x, y, z, yaw, pitch] of jail.parts) {
            const to = { position: f.point(x,y,z), angles: { pitch, yaw: yaw + f.yaw, roll: 0 } };
            for (const e of Entities.FindByName(name)) jump ? e.Teleport(to) : e.Move(to);
        }
    }
}
function release(w) {
    if (w.IsValid() && w.IsAlive() && !w.IsNoclipping()) w.SetMoveType(CSMoveType.WALK);
}
function board(w, slot) {
    if (landed || w.GetTeamNumber() !== 2 || w.IsNoclipping()) return;
    const p = w.GetAbsOrigin();
    for (const [i, jail] of fleet.entries()) for (const seat of jail.seats) {
        if (Math.hypot(p.x-seat[0], p.y-seat[1], p.z-seat[2]) > 26) continue;
        riders.set(slot, { w, i, seat });
        w.SetMoveType(CSMoveType.NONE);
        return;
    }
}
function jails(men, now) {
    if (doorsOpen) return;
    const [x,y,z] = MAP.plaza.open;
    if (launch === undefined && (now - start >= CELLS_WAIT || men.some(({w, guard}) => {
        if (!guard || !w.WasInputJustPressed(CSInputs.USE)) return false;
        const e = w.GetEyePosition();
        return Math.hypot(e.x-x, e.y-y) < 95 && Math.abs(e.z-z) < 60;
    }))) launch = now;
    const t = launch === undefined ? 0 : now - launch;
    if (!landed) {
        if (launch !== undefined) placeFleet(t, false);
        for (const {w, slot} of men) {
            if (!riders.has(slot)) board(w, slot);
            const rider = riders.get(slot);
            if (!rider) continue;
            if (rider.w !== w || w.GetTeamNumber() !== 2 || w.IsNoclipping()) {
                release(rider.w); riders.delete(slot); continue;
            }
            const position = pose(rider.i, t).point(...rider.seat);
            w.Teleport({ position, velocity: zero });
        }
        if (t < 22) return;
        landed = now;
        for (const {w} of riders.values()) release(w);
        riders.clear();
        sound("open", [x, y, z + 200]);
    }
    const k = smooth((now-landed)/1.4);
    doorsOpen = k === 1;
    for (const d of MAP.plaza.cells) for (const e of Entities.FindByName(d.name))
        e.Move({ position: { x:d.at[0], y:d.at[1], z:d.at[2] }, angles: { pitch:0, yaw:d.yaw+d.turn*k, roll:0 } });
}
/*INCLUDE meridian.js*/
function fresh() {
    for (const {w} of riders.values()) release(w);
    riders.clear();
    start = Instance.GetGameTime();
    resetMeridian(start);
    launch = landed = undefined;
    doorsOpen = false;
    rotation = (Math.random() < .5 ? -1 : 1) * (1.5 + Math.random() * 1.1);
    placeFleet(0, true);
    died.clear(); nextGun.clear(); stolen = 0; for (const g of MAP.guns) { g.near = undefined; g.taken = undefined; } for (const d of doors) { d.k = 0; d.until = 0; } settings(); }
function tick() {
    const now = Instance.GetGameTime(); Instance.SetNextThink(now);
    const dt = Math.min(.1, Math.max(0, now - last)), men = []; last = now;
    try {
        const nobody = !guards();
        for (const c of Instance.GetAllPlayerControllers()) {
            const w = c?.GetPlayerPawn(); if (!w?.IsValid() || !c.IsConnected() || w.GetTeamNumber() < 2) continue; const s = c.GetPlayerSlot();
            if (!w.IsAlive()) { riders.delete(s); if (!died.has(s)) died.set(s, now); else if (now - died.get(s) > 3) { died.delete(s); w.Reset(); } continue; } died.delete(s); const one = { w, slot: s, guard: nobody || w.GetTeamNumber() === 3 }; men.push(one); if (!c.IsBot()) wall(one, now);
            if (w.GetAbsOrigin().z < MAP.low) { const q = w.GetAbsOrigin(), back = q.y > MAP.arena.y ? MAP.arena.back : q.x < MAP.plaza.split ? MAP.plaza.back : MAP.back, [x, y, z, yaw] = back[turn++ % back.length]; w.SetMoveType(CSMoveType.WALK); w.Teleport({ position: { x, y, z }, angles: { pitch: 0, yaw, roll: 0 }, velocity: { x: 0, y: 0, z: 0 } }); }
        }
        gates(men, now, dt); shrines(men, now); jails(men, now); meridian(men,now);
    } catch (e) { if (!told) Console.Log(`district1: tick problem: ${e}`); told = true; }
}
Instance.SetThink(tick); Instance.SetNextThink(Instance.GetGameTime());
Instance.OnActivate(settings); Instance.OnRoundStart(fresh); Instance.OnScriptReload({ after: fresh });
