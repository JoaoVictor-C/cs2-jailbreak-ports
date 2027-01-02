// The gray hotel: prisoners wake up in the old inn, one bell opens all its doors. Hatches and the cover of the well have to be broken. Few weak guns: lost luggage, the prize of the casino, the hidden room, and a dumbwaiter that carries them. Places and numbers: hidden.py. Test without the game: node projects/jb_hotel_cs2/hotel.sim.mjs
import { Instance, Console, Entities, CSInputs, CSGearSlot, CSWeaponAttackType } from "cs_script/point_script";
const MAP = /*MAPDATA*/{};
const SETTINGS = { sv_falldamage_scale: 0, mp_freezetime: 0, mp_buytime: 0, mp_roundtime: 60, mp_ignore_round_win_conditions: true, mp_warmuptime: 0, mp_solid_teammates: 0, mp_autoteambalance: false, mp_limitteams: 0, mp_give_player_c4: false, mp_autokick: false, mp_t_default_secondary: "" };
const settings = () => { for (const [k, v] of Object.entries(SETTINGS)) Console.SetConvar(k, v); };
const T = 2, CT = 3, REACH = 120, random = n => Math.floor(Math.random() * n), pick = l => l[random(l.length)], mixed = l => { const a = [...l]; for (let i = a.length - 1; i > 0; i--) { const j = random(i + 1); [a[i], a[j]] = [a[j], a[i]]; } return a; };
const V = ([x, y, z]) => ({ x, y, z }), tell = (name, input, value) => { for (const e of Entities.FindByName(name)) if (e?.IsValid()) e.FireInput(value === undefined ? { input } : { input, value }); }, sound = (name, at) => { for (const e of Entities.FindByName("snd_" + name)) { e.Teleport({ position: V(at) }); e.FireInput({ input: "StartSound" }); } };
let start = 0, dealt = true, lying = [], shown = false; const lids = MAP.lids.map(l => ({ ...l, open: false, hp: 0 })), gates = MAP.gates.map(g => ({ ...g, k: 0, until: 0 })), cells = MAP.cells.map(c => ({ ...c, k: 0 })), house = { open: false, touched: false, beds: new Map(), came: new Map(), ready: new Set() }, puzzle = { order: [], done: 0, solved: false }, busy = new Map();
function people() {
    const out = [];
    for (const c of Instance.GetAllPlayerControllers()) { if (!c?.IsConnected()) continue; const w = c.GetPlayerPawn(); if (!w?.IsValid() || !w.IsAlive()) continue; const q = w.GetAbsOrigin(); out.push({ w, slot: c.GetPlayerSlot(), bot: c.IsBot(), team: w.GetTeamNumber(), at: [q.x, q.y, q.z] }); }
    return out;
}
const far = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
function gatesMove(men, now, dt) {        // only a guard opens them, also when no guard is on the server. Who walks close behind a guard slips through
    for (const g of gates) {
        if (men.some(m => m.team === CT && Math.hypot(m.at[0] - g.at[0], m.at[1] - g.at[1]) < 110 && Math.abs(m.at[2] - g.at[2] + 56) < 60)) { if (!g.k && now > g.until) sound("door", g.at); g.until = now + 1.2; }
        slide(g, now < g.until, dt, .5);
    }
}
function slide(g, open, dt, seconds) { const k = Math.max(0, Math.min(1, g.k + (open ? dt : -dt) / seconds)); if (k === g.k) return; g.k = k; for (const e of Entities.FindByName(g.n)) e.Move(g.turn ? { angles: { pitch: 0, yaw: g.turn * k, roll: 0 } } : { position: V(g.at.map((a, i) => a + g.to[i] * k)) }); }        // turn = a door with a hinge
// ---------------- the old inn
/** every prisoner wakes up in the inn, without the guns of the last round. Guards start with armor, more health, a rifle and a pistol */
function wakeUp(men, now) {
    const here = new Set(men.map(m => `${m.slot} ${m.team}`)); for (const s of house.came.keys()) if (!here.has(s)) { house.came.delete(s); house.beds.delete(s); house.ready.delete(s); }
    for (const m of men) {
        const s = `${m.slot} ${m.team}`; if (m.team !== T && m.team !== CT) continue; if (!house.came.has(s)) house.came.set(s, now);
        if (now - house.came.get(s) > 1 && !house.ready.has(s)) {        // the game itself gives weapons and puts people on their places at the start of a round, sometimes after us
            house.ready.add(s); const most = m.team === CT ? MAP.rules.guard : 100; strip(m.w); m.w.SetMaxHealth(most); m.w.SetHealth(most); if (m.team === CT) { m.w.SetArmor(100); m.w.SetHasHelmet(true); for (const w of ["m4a1", "deagle"]) m.w.GiveNamedItem("weapon_" + w, true); } else m.w.SetArmor(0);
        }
        if (m.team !== T) continue; let b = house.beds.get(s);
        if (!b) { const taken = new Set(house.beds.values()), free = MAP.beds.filter(q => !taken.has(q)); b = pick(free.length ? free : MAP.beds); house.beds.set(s, b); }
        else if (now - house.came.get(s) > 1 || far(m.at, b.at) < 200) continue;
        m.w.Teleport({ position: V(b.at), angles: { pitch: 0, yaw: b.at[3], roll: 0 }, velocity: V([0, 0, 0]) }); m.at = b.at.slice(0, 3);
    }
}
/** everything away except the knife. Not DestroyWeapons and a new knife: then the prisoner had two, one of them of the guards */
function strip(w) { for (const [k, slot] of Object.entries(CSGearSlot)) { if (!isNaN(k) || slot === CSGearSlot.KNIFE) continue; let last; for (let i = 0; i < 8; i++) { const q = w.FindWeaponBySlot(slot); if (!q || q === last) break; last = q; w.DestroyWeapon(q); } } if (!w.FindWeaponBySlot(CSGearSlot.KNIFE)) w.GiveNamedItem("weapon_knife"); }
function cellsMove(men, now, dt) {
    if (!house.open && !house.touched && now - start > (men.some(m => m.team === CT) ? MAP.rules.cells : 3)) openCells(true);        // nobody waits for a sleeping guard, or for no guard at all
    for (const c of cells) { const blocked = !house.open && c.k > 0 && men.some(m => far(m.at, [c.mid[0] + c.out[0] * 36, c.mid[1] + c.out[1] * 36, m.at[2]]) < 84 && Math.abs(m.at[2] + 56 - c.mid[2]) < 70); slide(c, house.open || blocked, dt, .8); }
}
function openCells(open) { house.open = open; if (open) sound("bell", MAP.press.find(p => p.kind === "cells").at); sound("door", cells[2].at); }
// ---------------- hatches, panels, the cover of the well and the glass over the prize: a knife or a gun breaks them, everybody hears it
function hit(e, damage) {
    const n = e?.GetEntityName?.(), l = n && lids.find(q => q.n === n); if (!l || l.open || l.locked) return; l.hp -= damage; const glass = l.kind === "glass"; if (l.hp > 0) return sound(glass ? "glass" : "knock", l.at);
    setLid(l, true); sound(glass ? "shatter" : "crash", l.at); if (glass) { alarm.until = Instance.GetGameTime() + MAP.rules.alarm; alarm.next = 0; alarm.at = l.at; }
}
function bullet({ weapon, hitEntity }) { hit(hitEntity, weapon.GetData().GetDamage()); }
function knife({ weapon, attackType }) {
    const w = weapon.GetOwner(); if (!w?.IsValid()) return; const e = w.GetEyePosition(), a = w.GetEyeAngles(), p = a.pitch * Math.PI / 180, y = a.yaw * Math.PI / 180, r = 72;
    const t = Instance.TraceLine({ start: e, end: { x: e.x + Math.cos(p) * Math.cos(y) * r, y: e.y + Math.cos(p) * Math.sin(y) * r, z: e.z - Math.sin(p) * r }, ignoreEntity: w }); if (t.didHit) hit(t.hitEntity, attackType === CSWeaponAttackType.SECONDARY ? MAP.rules.stab : MAP.rules.slash);
}
const alarm = { until: 0, next: 0, at: [0, 0, 0] }; function ring(now) { if (now < alarm.until && now >= alarm.next) { alarm.next = now + 2; sound("alarm", alarm.at); } }
// ---------------- lost luggage: one suitcase hides the pistol. The dumbwaiter: carries one gun to the other floor, a bell rings when it starts and when it arrives
const cases = MAP.press.filter(p => p.kind === "case"), luggage = { full: "", open: new Set() }, lifts = MAP.press.filter(p => p.kind === "lift"), lift = { load: null, until: 0 };
function openCase(p, now) {
    if (now - start < MAP.rules.first || luggage.open.has(p.n)) return sound("no", p.at); luggage.open.add(p.n); sound("hatch", p.at); if (p.n !== luggage.full) return tell(p.n, "Enable");
    const s = MAP.stash.find(q => q.n === "luggage"); lay(MAP.models.find(m => m.w === s.w), "luggage", [p.at[0], p.at[1], p.at[2] + 2], s); sound("take", p.at);
}
function sendLift(m, p, now) {
    const gun = m.w.GetActiveWeapon(), d = gun?.GetData(), slot = d?.GetGearSlot(), w = d?.GetName().replace("weapon_", ""), model = MAP.models.find(q => q.w === w && q.kind !== "small"), there = lifts.find(q => q !== p);
    if (lift.load || !model || ![CSGearSlot.RIFLE, CSGearSlot.PISTOL].includes(slot) || lying.some(g => g.name === model.name || g.place === "dumbwaiter")) return sound("no", p.at);        // empty hands, a knife, or something is still in it
    lift.load = { model, there, more: { clip: gun.GetClipAmmo(), reserve: gun.GetReserveAmmo(), pistol: slot === CSGearSlot.PISTOL, yaw: 90 } }; lift.until = now + MAP.rules.lift; m.w.DestroyWeapon(gun); sound("lift", p.at);
}
function liftMove(now) { if (!lift.load || now < lift.until) return; const { model, there, more } = lift.load; lift.load = null; lay(model, "dumbwaiter", [there.at[0], there.at[1], there.at[2] - 6], more); sound("lift", there.at); }
// ---------------- the four things in lost and found, every round in another order. The order hangs in the speakeasy
const GREEN = { r: 110, g: 255, b: 120, a: 255 };
function newPuzzle() { puzzle.order = mixed(MAP.press.filter(p => p.kind === "thing").map(p => p.n)); puzzle.done = 0; puzzle.solved = false; tell("order", "SetMessage", puzzle.order.join(", ")); for (const n of puzzle.order) tell("thing_" + n, "Disable"); }        // the names show only on what was pressed right
function touch(p) {
    if (puzzle.solved || puzzle.order.indexOf(p.n) < puzzle.done) return; if (puzzle.order[puzzle.done] !== p.n) { puzzle.done = 0; for (const n of puzzle.order) tell("thing_" + n, "Disable"); return sound("no", p.at); }
    puzzle.done++; tell("thing_" + p.n, "Enable"); tell("thing_" + p.n, "SetTextColor", GREEN); sound("take", p.at); if (puzzle.done < puzzle.order.length) return;
    puzzle.solved = true; const l = lids.find(q => q.locked); setLid(l, true); sound("hatch", l.at); sound("hatch", p.at); for (const c of MAP.cache) lay(MAP.models.find(m => m.w === c[3]), "hidden room", c);
}
// ---------------- armory and infirmary
const racks = MAP.racks, staff = { medicine: 0, had: new Set(), healed: 0 };
function newStaff() { staff.medicine = MAP.rules.medicine; staff.had.clear(); tell("medicine", "SetMessage", `MEDICINE ${staff.medicine}`); }
function swap(m, w, slot) { const old = slot === undefined ? undefined : m.w.FindWeaponBySlot(slot); if (old) m.w.DestroyWeapon(old); m.w.GiveNamedItem("weapon_" + w, true); return m.w.FindWeapon("weapon_" + w); }
function takeRack(m, r) { sound("take", r.at); if (r.kind === "armor") { m.w.SetArmor(100); m.w.SetHasHelmet(true); return; } swap(m, r.w, r.kind === "rifle" ? CSGearSlot.RIFLE : r.kind === "pistol" ? CSGearSlot.PISTOL : undefined); }        // everything as often as somebody wants, also for a prisoner who slips in
function takeMedicine(m) { const once = `${m.slot} medicine`; if (!staff.medicine || staff.had.has(once)) return sound("no", MAP.cabinet); staff.had.add(once); staff.medicine--; tell("medicine", "SetMessage", staff.medicine ? `MEDICINE ${staff.medicine}` : "EMPTY"); m.w.GiveNamedItem("weapon_healthshot"); sound("take", MAP.cabinet); }
function healBeds(men, now) {
    if (now < staff.healed) return; staff.healed = now + 1;
    for (const m of men) { const h = m.w.GetHealth(), most = m.w.GetMaxHealth(); if (h < most && MAP.heal.some(b => Math.hypot(m.at[0] - b[0], m.at[1] - b[1]) < 46 && Math.abs(m.at[2] - b[2]) < 24)) { const to = Math.min(most, h + MAP.rules.heal); m.w.SetHealth(to); if (to === most) sound("take", m.at); } }
}
function lay(m, place, at, more = {}) { const p = [at[0], at[1], at[2] + 4]; lying.push({ ...m, place, at: p, clip: more.clip, reserve: more.reserve, pistol: more.pistol ?? !["ssg08", "awp"].includes(m.w), lid: more.lid }); for (const e of Entities.FindByName(m.name)) { e.Teleport({ position: V(p), angles: { pitch: 0, yaw: more.yaw ?? random(360), roll: 90 } }); e.FireInput({ input: "Enable" }); } }
function setLid(l, open) { if (l.open === open) return; l.open = open; l.hp = MAP.rules.vent; tell(l.n, open ? "Disable" : "Enable"); }
/** new round: everything closed and whole again */
function newRound(now) { start = now; dealt = false; lying = []; for (const l of lids) { l.open = true; setLid(l, false); } for (const g of [...gates, ...cells]) { g.k = .001; g.until = 0; } house.open = house.touched = false; house.beds.clear(); house.came.clear(); house.ready.clear(); staff.healed = alarm.until = 0; luggage.open.clear(); luggage.full = pick(cases).n; for (const c of cases) tell(c.n, "Disable"); lift.load = null; newPuzzle(); newStaff(); for (const n of MAP.models) tell(n.name, "Disable"); }
function deal(men) {
    dealt = true; const n = men.filter(m => m.team === T).length, places = mixed(MAP.loot), models = mixed(MAP.models.filter(m => m.kind === "small")); lying = [];
    for (let j = 0; j < Math.min(Math.max(1, Math.round(n / MAP.rules.small)), places.length, models.length); j++) lay(models[j], places[j].n, places[j].at);
    for (const s of MAP.stash) if (s.n !== "luggage") lay(MAP.models.find(m => m.w === s.w), s.n, pick(s.at), s);
}
function press(m, men, now) {
    if (now < (busy.get(m.slot) ?? 0)) return; const e = m.w.GetEyePosition(), a = m.w.GetEyeAngles(), p = a.pitch * Math.PI / 180, y = a.yaw * Math.PI / 180, d = [Math.cos(p) * Math.cos(y), Math.cos(p) * Math.sin(y), -Math.sin(p)];
    const look = (at, wide) => { const v = [at[0] - e.x, at[1] - e.y, at[2] - e.z], l = v.reduce((s, q, i) => s + q * d[i], 0), off = Math.hypot(...v.map((q, i) => q - d[i] * l)); return l > 0 && l < REACH && off < wide ? off / wide : 9; };
    let best = { k: 1 }; for (const g of lying) { if (g.lid && !lids.find(l => l.n === g.lid).open) continue; const k = look(g.at, 30) * .5; if (k < best.k) best = { k, g }; } for (const l of lids) { if (l.locked || !l.open || l.kind === "glass") continue; const k = look(l.at, l.kind === "hatch" ? 60 : 44); if (k < best.k) best = { k, l }; }
    for (const r of racks) { const k = look(r.at, 30); if (k < best.k) best = { k, r }; } { const k = look(MAP.cabinet, 34); if (k < best.k) best = { k, cabinet: true }; }
    for (const b of MAP.press) { if (luggage.open.has(b.n)) continue; const k = look(b.at, 26) * .8; if (k < best.k) best = { k, b }; }
    if (best.k >= 1) return; busy.set(m.slot, now + .4); const guard = m.team === CT && men.some(q => q.team === T && !q.bot);        // alone on the server: a guard may try everything
    if (best.r) return takeRack(m, best.r); if (best.cabinet) return takeMedicine(m);
    if (best.b) {
        if (best.b.kind === "thing") return guard ? sound("no", best.b.at) : touch(best.b); if (best.b.kind === "case") return openCase(best.b, now); if (best.b.kind === "lift") return sendLift(m, best.b, now);
        if (m.team !== CT) return sound("no", best.b.at); house.touched = true; openCells(!house.open); return sound("take", best.b.at);        // the cells: only guards, also when nobody else is there
    } else if (best.g) {
        if (now - start < MAP.rules.first) return sound("no", best.g.at); lying.splice(lying.indexOf(best.g), 1); tell(best.g.name, "Disable"); sound("take", best.g.at); if (guard) return;        // a guard takes it away
        const gun = swap(m, best.g.w, best.g.kind === "small" ? undefined : best.g.pistol ? CSGearSlot.PISTOL : CSGearSlot.RIFLE); if (best.g.kind === "small") return; gun?.SetReserveAmmo(best.g.reserve ?? 0); if (best.g.clip !== undefined) gun?.SetClipAmmo(best.g.clip);
    } else if (best.l) {
        if (!guard || men.some(q => far(q.at, [best.l.at[0], best.l.at[1], q.at[2]]) < 62 && Math.abs(q.at[2] - best.l.at[2]) < 90)) return sound("no", best.l.at); setLid(best.l, false); sound("hatch", best.l.at);        // a guard puts a broken one back, and nobody gets stuck in it
    }
}
let last = 0;
function think() {
    Instance.SetNextThink(Instance.GetGameTime());        // every tick: a key press is only visible in one tick, with 32 looks per second half of them got lost
    const now = Instance.GetGameTime(), dt = Math.min(.1, Math.max(0, now - last)); last = now; const men = people();
    if (!dealt && now - start > 3) deal(men);
    wakeUp(men, now); gatesMove(men, now, dt); healBeds(men, now); cellsMove(men, now, dt); ring(now); liftMove(now); for (const m of men) if (m.w.WasInputJustPressed(CSInputs.USE)) press(m, men, now);
}
// for testing: who is the only human on the server writes  guns  in the chat and sees all of them through the walls and in the console.  new = deal again
function chat({ player, text }) {
    const word = text.trim().toLowerCase(), humans = Instance.GetAllPlayerControllers().filter(c => c?.IsConnected() && !c.IsBot()); if (!player || humans.length !== 1) return;
    if (word === "new") { newRound(Instance.GetGameTime() - MAP.rules.first); return; } if (word !== "guns") return;
    Console.Log(`order: ${puzzle.order.join(", ")} | luggage: ${luggage.full}`); const me = player.GetPlayerPawn(); if (me?.IsAlive()) Console.Log(`you: health ${me.GetHealth()} armor ${me.GetArmor()} has ${[...(me.FindWeaponBySlot(CSGearSlot.KNIFE) ? ["knife"] : []), ...["healthshot", "hkp2000", ...racks.map(r => r.w).filter(w => w !== "armor")].filter(w => me.FindWeapon("weapon_" + w))].join(" ")}`); for (const g of lying) { Console.Log(`${g.w}: ${g.place}, setpos ${g.at.map(Math.round).join(" ")}`); for (const e of Entities.FindByName(g.name)) e.Glow({ r: 255, g: 190, b: 60 }); }
}
const wake = () => { settings(); newRound(Instance.GetGameTime()); Instance.SetNextThink(Instance.GetGameTime()); };
Instance.SetThink(think); Instance.OnActivate(wake); Instance.OnRoundStart(wake); Instance.OnPlayerChat(chat); Instance.OnBulletImpact(bullet); Instance.OnKnifeAttack(knife); Instance.OnScriptReload({ after: wake });
