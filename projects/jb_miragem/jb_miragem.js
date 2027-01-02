// Hotel Miragem, gray version: cabins and one bell, guard doors, one loud drain, lift and cable car, JOGO DO BICHO (five hidden animals), the last boat. Places and numbers: layout.py, gray.py. Why: JAIL.md. Test without the game: node projects/jb_miragem/miragem.sim.mjs
import { Instance, Console, Entities, CSInputs, CSGearSlot, CSWeaponAttackType } from "cs_script/point_script";
const MAP = /*MAPDATA*/{};
const SETTINGS = { sv_falldamage_scale: 0, mp_freezetime: 0, mp_buytime: 0, mp_roundtime: 60, mp_ignore_round_win_conditions: true, mp_warmuptime: 0, mp_solid_teammates: 0, mp_autoteambalance: false, mp_limitteams: 0, mp_give_player_c4: false, mp_autokick: false, mp_t_default_secondary: "" };
const settings = () => { for (const [k, v] of Object.entries(SETTINGS)) Console.SetConvar(k, v); };
const T = 2, CT = 3, REACH = 120, random = n => Math.floor(Math.random() * n), pick = l => l[random(l.length)], mixed = l => { const a = [...l]; for (let i = a.length - 1; i > 0; i--) { const j = random(i + 1); [a[i], a[j]] = [a[j], a[i]]; } return a; };
const V = ([x, y, z]) => ({ x, y, z }), far = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]), say = text => Console.ServerCommand(`say ${text}`);
const tell = (name, input, value) => { for (const e of Entities.FindByName(name)) if (e?.IsValid()) e.FireInput(value === undefined ? { input } : { input, value }); };
const sound = (name, at) => { for (const e of Entities.FindByName("snd_" + name)) { e.Teleport({ position: V(at) }); e.FireInput({ input: "StartSound" }); } };
const lids = MAP.lids.map(l => ({ ...l, open: false, hp: 0 })), gates = MAP.gates.map(g => ({ ...g, k: 0, until: 0, open: false })), cells = MAP.cells.map(c => ({ ...c, k: 0 })), rides = MAP.rides.map(r => ({ ...r, far: false, until: 0 })), rules = MAP.rules;
const house = { open: false, touched: false, beds: new Map(), came: new Map(), ready: new Set() }, busy = new Map(), bicho = { tiles: [], found: [] }, boat = { until: 0, next: 0, out: 0 }, alarm = { until: 0, next: 0, at: [0, 0, 0] };
let start = 0, dealt = true, lying = [], last = 0;
function people() {
    const out = [];
    for (const c of Instance.GetAllPlayerControllers()) { if (!c?.IsConnected()) continue; const w = c.GetPlayerPawn(); if (!w?.IsValid() || !w.IsAlive()) continue; const q = w.GetAbsOrigin(); out.push({ w, slot: c.GetPlayerSlot(), bot: c.IsBot(), team: w.GetTeamNumber(), at: [q.x, q.y, q.z] }); }
    return out;
}
const put = (m, at, yaw) => { m.w.Teleport({ position: V(at), angles: { pitch: 0, yaw, roll: 0 }, velocity: V([0, 0, 0]) }); m.at = at.slice(0, 3); };
// ---------------- doors. Staff doors open by themselves for a guard who stands there. The big ones (north, club, vault, lift) stay how a guard leaves them: E
function slide(g, open, dt, seconds) { const k = Math.max(0, Math.min(1, g.k + (open ? dt : -dt) / seconds)); if (k === g.k) return; g.k = k; for (const e of Entities.FindByName(g.n)) e.Move({ position: V(g.at.map((a, i) => a + g.to[i] * k)) }); }
const under = (men, d) => men.some(m => Math.hypot(m.at[0] - d.at[0], m.at[1] - d.at[1]) < 70 && Math.abs(m.at[2] - d.at[2] + 60) < 60);
function doorsMove(men, now, dt) {
    for (const g of gates) {
        if (g.kind === "staff" && men.some(m => m.team === CT && Math.hypot(m.at[0] - g.at[0], m.at[1] - g.at[1]) < 110 && Math.abs(m.at[2] - g.at[2] + 56) < 60)) { if (!g.k && now > g.until) sound("door", g.at); g.until = now + 1.2; }
        const open = g.kind === "staff" ? now < g.until : g.open; slide(g, open || g.k > 0 && under(men, g), dt, .6); const words = g.k === 0; if (words !== g.words) { g.words = words; tell("words_" + g.n, words ? "Enable" : "Disable"); }        // no name in the air of an open door
    }
    if (!house.open && !house.touched && now - start > (men.some(m => m.team === CT) ? rules.cells : 3)) openCells(true);        // nobody waits for a sleeping guard, or for no guard at all
    for (const c of cells) slide(c, house.open || c.k > 0 && under(men, c), dt, .8);
}
function openCells(open) { house.open = open; if (open) sound("bell", MAP.press.find(p => p.kind === "cells").at); sound("door", cells[2].at); }
// ---------------- who wakes up where
function strip(w) { for (const [k, slot] of Object.entries(CSGearSlot)) { if (!isNaN(k) || slot === CSGearSlot.KNIFE) continue; let before; for (let i = 0; i < 8; i++) { const q = w.FindWeaponBySlot(slot); if (!q || q === before) break; before = q; w.DestroyWeapon(q); } } if (!w.FindWeaponBySlot(CSGearSlot.KNIFE)) w.GiveNamedItem("weapon_knife"); }
function wakeUp(men, now) {
    const here = new Set(men.map(m => `${m.slot} ${m.team}`)); for (const s of house.came.keys()) if (!here.has(s)) { house.came.delete(s); house.beds.delete(s); house.ready.delete(s); }
    for (const m of men) {
        const s = `${m.slot} ${m.team}`; if (m.team !== T && m.team !== CT) continue; if (!house.came.has(s)) house.came.set(s, now);
        if (now - house.came.get(s) > 1 && !house.ready.has(s)) {        // the game gives its own weapons at the start of a round, sometimes after us
            house.ready.add(s); const most = m.team === CT ? rules.guard : 100; strip(m.w); m.w.SetMaxHealth(most); m.w.SetHealth(most); m.w.SetArmor(m.team === CT ? 100 : 0); if (m.team === CT) { m.w.SetHasHelmet(true); for (const w of ["m4a1", "deagle"]) m.w.GiveNamedItem("weapon_" + w, true); }
        }
        if (m.team !== T) continue; let b = house.beds.get(s);
        if (!b) { const taken = new Set(house.beds.values()), free = MAP.beds.filter(q => !taken.has(q)); const row = Math.min(...free.map(q => Math.floor(MAP.beds.indexOf(q) / 12))); b = free.length ? pick(free.filter(q => Math.floor(MAP.beds.indexOf(q) / 12) === row)) : pick(MAP.beds); house.beds.set(s, b); }        // the first twelve get a cabin each, then the second places
        else if (now - house.came.get(s) > 1 || far(m.at, b) < 200) continue;
        put(m, b.slice(0, 3), b[3]);
    }
}
/** who falls into deep water, the canyon or the ground of the mine games comes back */
function bringBack(men) { for (const m of men) { const z = MAP.zones.find(z => m.at[2] >= z.lo[2] && m.at[2] <= z.hi[2] && m.at[0] >= z.lo[0] && m.at[0] <= z.hi[0] && m.at[1] >= z.lo[1] && m.at[1] <= z.hi[1]); if (z) { put(m, [z.to[0] + random(5) * 40 - 80, z.to[1], z.to[2]], z.to[3]); sound("splash", m.at); } } }
// ---------------- what can be broken: a knife or a gun does it, everybody hears it
function setLid(l, open) { if (l.open === open) return; l.open = open; l.hp = rules.vent; tell(l.n, open ? "Disable" : "Enable"); }
function hit(e, damage) {
    const n = e?.GetEntityName?.(), l = n && lids.find(q => q.n === n); if (!l || l.open || l.kind === "locked") return; l.hp -= damage; const glass = l.kind === "glass"; if (l.hp > 0) return sound(glass ? "glass" : "knock", l.at);
    setLid(l, true); sound(glass ? "shatter" : "crash", l.at); if (glass) Object.assign(alarm, { until: Instance.GetGameTime() + rules.alarm, next: 0, at: l.at });
}
function bullet({ weapon, hitEntity }) { hit(hitEntity, weapon.GetData().GetDamage()); }
const aim = w => { const e = w.GetEyePosition(), a = w.GetEyeAngles(), p = a.pitch * Math.PI / 180, y = a.yaw * Math.PI / 180; return { e: [e.x, e.y, e.z], d: [Math.cos(p) * Math.cos(y), Math.cos(p) * Math.sin(y), -Math.sin(p)] }; };
function knife({ weapon, attackType }) { const w = weapon.GetOwner(); if (!w?.IsValid()) return; const { e, d } = aim(w), t = Instance.TraceLine({ start: V(e), end: V(e.map((v, i) => v + d[i] * 72)), ignoreEntity: w }); if (t.didHit) hit(t.hitEntity, attackType === CSWeaponAttackType.SECONDARY ? rules.stab : rules.slash); }
function noise(now) { if (now < alarm.until && now >= alarm.next) { alarm.next = now + 2; sound("alarm", alarm.at); } }
// ---------------- lift and cable car
function ride(r, now) { if (now < r.until) return false; r.far = !r.far; r.until = now + r.seconds; tell(r.n, r.far ? "Open" : "Close"); return true; }
// ---------------- JOGO DO BICHO: every area has three tiles, one of them shows an animal this round
const ANIMALS = "OSTRICH EAGLE DONKEY BUTTERFLY DOG GOAT RAM CAMEL SNAKE RABBIT HORSE ELEPHANT ROOSTER CAT ALLIGATOR LION MONKEY PIG PEACOCK TURKEY BULL TIGER BEAR DEER COW".split(" ");
function newBicho() {
    bicho.found = []; const a = mixed(ANIMALS); bicho.tiles = MAP.tiles.map((area, i) => ({ area, animal: a[i], at: random(area.places.length), taken: false })); for (const area of MAP.tiles) for (const p of area.places) tell(p.n, "SetMessage", "- -"); for (const t of bicho.tiles) tell(t.area.places[t.at].n, "SetMessage", t.animal); board();
}
function board() { tell("board", "SetMessage", `JOGO DO BICHO   ${bicho.found.length} OF ${MAP.tiles.length}${bicho.found.length ? ": " + bicho.found.join(", ") : ""}`); }
function touchTile(m, t, now, guard) {
    const p = t.area.places[t.at]; if (t.taken || now - start < rules.first) return sound("no", p.at);
    if (guard) { const to = (t.at + 1 + random(t.area.places.length - 1)) % t.area.places.length; tell(p.n, "SetMessage", "- -"); t.at = to; tell(t.area.places[to].n, "SetMessage", t.animal); return sound("hatch", p.at); }        // a guard who finds one hangs it up at another place of the same area
    t.taken = true; bicho.found.push(t.animal); tell(p.n, "SetMessage", "FOUND"); sound("take", p.at); board();
    if (bicho.found.length === rules.drawer) { setLid(lids.find(l => l.n === "drawer"), true); sound("hatch", lids.find(l => l.n === "drawer").at); } if (bicho.found.length === MAP.tiles.length) { const g = lids.find(l => l.n === "boat_gate"); setLid(g, true); sound("horn", g.at); say("All five animals are found. The last boat can leave."); }
}
// ---------------- the last boat: loud, needs 20 seconds, a guard stops it with the same button
function startBoat(m, p, now, guard) {
    if (guard) { if (!boat.until) return sound("no", p.at); boat.until = 0; tell("escape", "SetMessage", "A GUARD STOPPED THE BOAT"); return sound("door", p.at); }
    if (boat.until || bicho.found.length < MAP.tiles.length) return sound("no", p.at); boat.until = now + rules.boat; boat.next = now; sound("horn", p.at); say("The engine of the last boat is running!");
}
function boatMove(men, now) {
    if (!boat.until) return; if (now < boat.until) { if (now >= boat.next) { boat.next = now + 1; tell("escape", "SetMessage", `THE BOAT LEAVES IN ${Math.ceil(boat.until - now)}`); sound("motor", MAP.boat.at); } return; }
    boat.until = 0; const { lo, hi } = MAP.boat, out = men.filter(m => m.team === T && m.at.every((v, i) => v >= lo[i] && v <= hi[i])); out.forEach((m, i) => { strip(m.w); put(m, [MAP.free[0] + (i % 6) * 60, MAP.free[1] + Math.floor(i / 6) * 60, MAP.free[2]], MAP.free[3]); });
    boat.out += out.length; tell("escape", "SetMessage", boat.out ? `CHECKED OUT: ${boat.out}` : "NOBODY HAS CHECKED OUT YET"); sound("horn", MAP.boat.at); if (out.length) say(`${out.length} checked out of Hotel Miragem.`);
}
// ---------------- guns
function lay(m, place, at, more = {}) { const p = [at[0], at[1], at[2] + 4]; lying.push({ ...m, place, at: p, clip: more.clip, lid: more.lid }); for (const e of Entities.FindByName(m.name)) { e.Teleport({ position: V(p), angles: { pitch: 0, yaw: random(360), roll: 90 } }); e.FireInput({ input: "Enable" }); } }
function deal(men) {
    dealt = true; lying = []; const n = men.filter(m => m.team === T).length, places = mixed(MAP.small), models = mixed(MAP.models.filter(m => m.kind === "small"));
    for (let j = 0; j < Math.min(Math.max(1, Math.round(n / rules.small)), places.length, models.length); j++) lay(models[j], "small", places[j]); for (const g of MAP.guns) lay(MAP.models.find(m => m.w === g.w && m.kind === "gun"), g.n, g.at, g);
}
function swap(m, w, slot) { const old = slot === undefined ? undefined : m.w.FindWeaponBySlot(slot); if (old) m.w.DestroyWeapon(old); m.w.GiveNamedItem("weapon_" + w, true); return m.w.FindWeapon("weapon_" + w); }
const slotOf = w => ["usp_silencer", "deagle", "fiveseven", "p250"].includes(w) ? CSGearSlot.PISTOL : ["taser", "flashbang", "smokegrenade", "hegrenade", "healthshot"].includes(w) ? undefined : CSGearSlot.RIFLE;
function takeRack(m, r) { sound("take", r.at); if (r.w === "armor") { m.w.SetArmor(100); m.w.SetHasHelmet(true); m.w.SetHealth(m.w.GetMaxHealth()); } else swap(m, r.w, slotOf(r.w)); }
function takeGun(m, g, now, guard) { if (now - start < rules.first) return sound("no", g.at); lying.splice(lying.indexOf(g), 1); tell(g.name, "Disable"); sound("take", g.at); if (guard) return; const gun = swap(m, g.w, slotOf(g.w)); if (g.kind !== "small") { gun?.SetReserveAmmo(0); gun?.SetClipAmmo(g.clip); } }        // a guard takes it away
// ---------------- E
function press(m, men, now) {
    if (now < (busy.get(m.slot) ?? 0)) return; const { e, d } = aim(m.w); let best, k = 1;
    const look = (at, wide, more, go) => { const v = at.map((q, i) => q - e[i]), l = v.reduce((s, q, i) => s + q * d[i], 0), off = Math.hypot(...v.map((q, i) => q - d[i] * l)) / wide * more; if (l > 0 && l < REACH && off < k) { k = off; best = go; } }, guard = m.team === CT;
    for (const g of lying) if (!g.lid || lids.find(l => l.n === g.lid).open) look(g.at, 30, .5, () => takeGun(m, g, now, guard)); for (const r of MAP.racks) look(r.at, 26, 1, () => takeRack(m, r)); for (const t of bicho.tiles) look(t.area.places[t.at].at, 34, .8, () => touchTile(m, t, now, guard));
    for (const g of gates) if (g.kind === "guard") look([g.at[0], g.at[1], e[2]], 60, 1, () => { if (!guard) return sound("no", g.at); g.open = !g.open; sound("door", g.at); });
    for (const l of lids) if (l.open && l.kind !== "glass" && l.kind !== "locked") look(l.at, 50, 1, () => { if (!guard || men.some(q => q.at[0] > l.lo[0] - 17 && q.at[0] < l.hi[0] + 17 && q.at[1] > l.lo[1] - 17 && q.at[1] < l.hi[1] + 17 && q.at[2] > l.lo[2] - 73 && q.at[2] < l.hi[2] + 1)) return sound("no", l.at); setLid(l, false); sound("hatch", l.at); });        // a guard puts it back
    for (const p of MAP.press) look(p.at, 26, .8, () => {
        if (p.kind === "boat") return startBoat(m, p, now, guard); const r = rides.find(r => r.n === p.kind); if (r) { if (p.n === "lift_top_out" && !guard) return sound("no", p.at); return sound(ride(r, now) ? "lift" : "no", p.at); }
        if (!guard) return sound("no", p.at); if (p.kind === "recall") { sound("recall", MAP.boat.hall); return say("ALL PRISONERS TO THE PALM COURT"); } house.touched = true; openCells(!house.open);
    });
    if (best) { busy.set(m.slot, now + .4); best(); }
}
/** new round: everything closed and whole again */
function newRound(now) {
    start = now; dealt = false; lying = []; for (const l of lids) { l.open = true; setLid(l, false); } for (const g of [...gates, ...cells]) { g.k = .001; g.until = 0; g.open = false; } for (const m of MAP.models) tell(m.name, "Disable"); for (const r of rides) { r.far = false; r.until = 0; tell(r.n, "Close"); }
    house.open = house.touched = false; house.beds.clear(); house.came.clear(); house.ready.clear(); alarm.until = boat.until = boat.out = 0; busy.clear(); tell("escape", "SetMessage", "NOBODY HAS CHECKED OUT YET"); newBicho();
}
function think() {
    Instance.SetNextThink(Instance.GetGameTime()); const now = Instance.GetGameTime(), dt = Math.min(.1, Math.max(0, now - last)); last = now; const men = people(); if (!dealt && now - start > 3) deal(men);
    wakeUp(men, now); doorsMove(men, now, dt); bringBack(men); noise(now); boatMove(men, now); for (const m of men) if (m.w.WasInputJustPressed(CSInputs.USE)) press(m, men, now);
}
// for testing, only when one human is on the server. Chat:  open = all guard doors,  animals = where they are,  go NAME = jump to a place,  find = collect all animals,  new = new round
function chat({ player, text }) {
    const word = text.trim().toLowerCase(), humans = Instance.GetAllPlayerControllers().filter(c => c?.IsConnected() && !c.IsBot()); if (!player || humans.length !== 1) return; const now = Instance.GetGameTime(), me = player.GetPlayerPawn();
    if (word === "new") newRound(now - rules.first); if (word === "open") for (const g of gates) { g.open = g.kind === "guard"; }
    if (word === "animals") for (const t of bicho.tiles) { const line = `${t.area.name}: ${t.animal}, ${t.area.places[t.at].hint}${t.taken ? " (found)" : ""}`; Console.Log(line); say(line); }
    if (word === "find") { start = Math.min(start, now - rules.first); for (const t of bicho.tiles) if (!t.taken) touchTile({}, t, now, false); }
    if (word.startsWith("go")) { const n = word.slice(2).trim(), g = MAP.go[n]; if (g && me?.IsAlive()) me.Teleport({ position: V([g[0], g[1], g[2] + 8]), velocity: V([0, 0, 0]) }); else say(`go ${Object.keys(MAP.go).join(", ")}`); }
}
const wake = () => { settings(); newRound(Instance.GetGameTime()); Instance.SetNextThink(Instance.GetGameTime()); };
Instance.SetThink(think); Instance.OnActivate(wake); Instance.OnRoundStart(wake); Instance.OnPlayerChat(chat); Instance.OnBulletImpact(bullet); Instance.OnKnifeAttack(knife); Instance.OnScriptReload({ after: wake });
