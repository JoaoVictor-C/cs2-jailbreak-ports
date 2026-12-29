// The hub of the minigames: portals to every game and back, who falls comes back. The games run in their own scripts (world_GAME.js, made by ../world.py): each one sees only the players on its own island.
import { Instance, Console, Entities, CSMoveType } from "cs_script/point_script";
const MAP = /*MAPDATA*/{};
const SETTINGS = { sv_airaccelerate: 300, sv_enablebunnyhopping: true, sv_falldamage_scale: 0, mp_freezetime: 0, mp_buytime: 0, mp_roundtime: 60, mp_ignore_round_win_conditions: true, mp_warmuptime: 0, mp_solid_teammates: 0, mp_autoteambalance: false, mp_limitteams: 0, mp_give_player_c4: false, mp_autokick: false };
const settings = () => { for (const [k, v] of Object.entries(SETTINGS)) Console.SetConvar(k, v); };
const WIDE = { door: 58, home: 26 }, FIGHTS = new Set(["arenas", "hiderun"]);        // how close to the middle of a portal, and the games that decide themselves who may hurt whom
const people = new Map(), turn = {}, shown = {}; let now = 0, reported = new Set();
const safely = (what, f) => { try { return f(); } catch (e) { if (!reported.has(what)) Console.Log(`hub: ${what} problem: ${e}`); reported.add(what); } };
const V = (x, y, z) => ({ x, y, z }), slotOf = pawn => pawn?.GetPlayerController?.()?.GetPlayerSlot?.() ?? -1;
const placeOf = q => { for (const [n, b] of Object.entries(MAP.boxes)) if (q.x > b[0] && q.y > b[1] && q.x < b[2] && q.y < b[3] && q.z > b[4] && q.z < b[5]) return n; return Math.abs(q.x) < 3200 && Math.abs(q.y) < 3400 && q.z < 5000 ? "hub" : undefined; };
const tidy = w => { w.SetMoveType(CSMoveType.WALK); w.Unglow(); w.SetMaxHealth(100); if (w.GetHealth() < 100) w.SetHealth(100); };        // whoever leaves a game: walking, not glowing, healthy
function go(p, where) {        // the games notice by themselves who left and who came
    const list = MAP.arrive[where], a = list[turn[where] = ((turn[where] ?? -1) + 1) % list.length], w = p.pawn;
    if (where === "hub" || p.where !== where) tidy(w);
    w.Teleport({ position: V(a[0], a[1], a[2]), angles: { pitch: 0, yaw: a[3], roll: 0 }, velocity: V(0, 0, 0) }); p.where = where; p.at = V(a[0], a[1], a[2]); p.free = false;
    for (const e of Entities.FindByName("snd_portal")) { e.Teleport({ position: V(a[0], a[1], a[2] + 40) }); e.FireInput({ input: "StartSound" }); }
}
function portals(p) {
    const q = p.pawn.GetAbsOrigin(), far = p.at ? Math.hypot(q.x - p.at.x, q.y - p.at.y) : 999, door = p.where === "hub", list = door ? MAP.doors : MAP.homes.filter(d => d[0] === p.where), r = door ? WIDE.door : WIDE.home; p.at = q;
    const d = list.find(d => Math.hypot(q.x - d[1], q.y - d[2]) < r + 34 && Math.abs(q.z - d[3]) < 100); if (far > 120) { p.free = false; if (d) return; }         // put there by a game: he must walk away first
    if (!d) p.free = true; else if (p.free && Math.hypot(q.x - d[1], q.y - d[2]) < r) go(p, door ? d[0] : "hub");
}
function signs() {
    const n = {}; for (const p of people.values()) if (p.alive) n[p.where] = (n[p.where] ?? 0) + 1;
    for (const [id] of MAP.doors) { const t = n[id] ? `${n[id]} PLAYING` : ""; if (shown[id] === t) continue; shown[id] = t; for (const e of Entities.FindByName("count_" + id)) e.FireInput({ input: "SetMessage", value: t }); }
}
function tick() {
    Instance.SetNextThink(Instance.GetGameTime()); now = Instance.GetGameTime(); const seen = new Set();
    for (const c of Instance.GetAllPlayerControllers()) safely("player", () => {
        const pawn = c?.GetPlayerPawn(); if (!pawn?.IsValid() || !c.IsConnected()) return; const s = c.GetPlayerSlot(); seen.add(s); let p = people.get(s); if (!p) people.set(s, p = { slot: s, where: "hub" });
        p.pawn = pawn; p.bot = c.IsBot(); p.alive = pawn.IsAlive() && pawn.GetTeamNumber() > 1; if (!p.alive) { p.free = false; if (pawn.GetTeamNumber() > 1 && now - (p.died ??= now) > (p.where === "hub" ? 3 : 12)) { p.died = undefined; pawn.Reset(); } return; } p.died = undefined;        // the games bring their own dead back, this is only if one does not
        const q = pawn.GetAbsOrigin(), at = placeOf(q); if (at) { if (at === "hub" && p.where !== at) tidy(pawn); p.where = at; } if (!at || q.z < MAP.low[p.where]) return go(p, p.where); portals(p);
    });
    for (const s of people.keys()) if (!seen.has(s)) people.delete(s);
    const leader = [...people.values()].find(p => p.alive && !p.bot); if (leader) for (const p of people.values()) if (p.bot && p.alive && p.where !== leader.where && now > (p.follow ?? 0)) { p.follow = now + 2; go(p, leader.where); }        // bots are only there for tests: they go where the first player goes
    signs();
}
const fresh = () => { for (const k of Object.keys(shown)) delete shown[k]; };
Instance.OnModifyPlayerDamage(e => { const v = people.get(slotOf(e.player)), a = people.get(slotOf(e.attacker)); if (v && a && v !== a && !(v.where === a.where && FIGHTS.has(v.where))) return { abort: true }; });
Instance.OnPlayerChat(({ player, text }) => safely("chat", () => { const m = /^!(hub|go)\s*(\w*)/.exec(text ?? ""), p = people.get(player?.GetPlayerSlot()); if (!m || !p?.alive) return; const to = m[1] === "hub" ? "hub" : m[2]; if (MAP.arrive[to]) go(p, to); }));      // a short way for tests, the portals do the same
Instance.SetThink(tick); Instance.SetNextThink(Instance.GetGameTime());
Instance.OnActivate(() => { settings(); fresh(); }); Instance.OnRoundStart(() => { settings(); fresh(); });
Instance.OnScriptReload({ after: () => { settings(); fresh(); } });
