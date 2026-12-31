// ---------------------------------------------------------------- core.js: what every game after Colors shares. The game file sets GAME, MAP, DEBUG, O before, and gives `game_` (see run at the end)
const SETTINGS = { sv_airaccelerate: 300, sv_enablebunnyhopping: true, sv_falldamage_scale: 0, sv_jump_precision_enable: false, mp_freezetime: 0, mp_buytime: 0, mp_roundtime: 60, mp_roundtime_defuse: 60, mp_ignore_round_win_conditions: true, mp_warmuptime: 0, mp_solid_teammates: 0, mp_autoteambalance: false, mp_limitteams: 0, mp_give_player_c4: false, mp_autokick: false };
const V = (x, y, z) => ({ x, y, z }), add = (a, b) => a.map((x, i) => x + b[i]), clamp = (x, a, b) => Math.max(a, Math.min(b, x)), blend = (a, b, t) => a.map((x, i) => x + (b[i] - x) * t);
const random = (a, b) => a + Math.floor(Math.random() * (b - a + 1)), pick = list => list[random(0, list.length - 1)], mixed = list => { const l = [...list]; for (let i = l.length - 1; i > 0; i--) { const j = random(0, i); [l[i], l[j]] = [l[j], l[i]]; } return l; };
const reported = new Set(), people = new Map(); let now = 0, players = [], waiting = [], found = new Map();
function safely(what, action) { try { return action(); } catch (error) { if (!reported.has(what)) Console.Log(`${GAME}: ${what} problem: ${error}`); reported.add(what); } }
function named(name) { let l = found.get(name); if (!l?.length || l.some(e => !e?.IsValid())) found.set(name, l = Entities.FindByName(name).filter(e => e?.IsValid())); return l; }
function tell(name, input, value) { const o = { input }; if (value !== undefined) o.value = value; for (const e of named(name)) e.FireInput(o); }
const show = (name, on = true) => tell(name, on ? "Enable" : "Disable"), put = (name, at) => { for (const e of named(name)) e.Teleport({ position: V(...add(O, at)) }); }, tint = (name, c) => { for (const e of named(name)) e.SetColor({ r: Math.round(c[0]), g: Math.round(c[1]), b: Math.round(c[2]) }); };
function sound(name, at = [0, 0, 80]) { put("snd_" + name, at); tell("snd_" + name, "StartSound"); }
function later(seconds, action, group = "game") { waiting.push({ time: now + seconds, action, group }); }
const forget = group => { waiting = waiting.filter(w => w.group !== group); };
function runWaiting() { for (;;) { let first; for (const w of waiting) if (w.time <= now + 1e-4 && (!first || w.time < first.time)) first = w; if (!first) return; waiting.splice(waiting.indexOf(first), 1); safely("later " + first.group, first.action); } }
let turn = {}; function effect(kind, count, at, stop) { const n = `${kind}_${turn[kind] = ((turn[kind] ?? -1) + 1) % count}`; tell(n, "Stop"); put(n, at); later(.03, () => tell(n, "Start"), "effect"); later(stop, () => tell(n, "Stop"), "effect"); }
function lights(c, bright = 1) { for (let k = 0; k < 4; k++) { tell("live_" + k, "SetColor", c.map(x => Math.round(clamp(x, 0, 255))).join(" ")); tell("live_" + k, "SetBrightnessScale", bright); } }
function personOf(pawn) {
    const c = pawn.GetPlayerController(), slot = c?.GetPlayerSlot() ?? -1; let p = people.get(slot); if (!p) { people.set(slot, p = { slot }); if (slot >= 0) hud()?.ResetForPlayer?.(slot); }        // somebody new: the screen of who had this place before must not stay
    const q = pawn.GetAbsOrigin(); p.pawn = pawn; p.name = c?.GetPlayerName() ?? "?"; p.bot = !!c?.IsBot(); p.team = pawn.GetTeamNumber(); p.alive = pawn.IsAlive(); p.at = [q.x - O[0], q.y - O[1], q.z - O[2]]; return p;
}
const alive = p => p.pawn.IsValid() && p.pawn.IsAlive() && people.get(p.slot) === p, grounded = p => !!p.pawn.GetGroundEntity();
function move(p, at, yaw) { const o = { position: V(...add(O, at)), velocity: V(0, 0, 0) }; if (yaw !== undefined) o.angles = { pitch: 0, yaw, roll: 0 }; p.pawn.Teleport(o); p.at = [...at]; p.fly = undefined; }
const near = p => game_.near ? game_.near(p) : Math.abs(p.at[0]) < 1000 && Math.abs(p.at[1]) < 1000 && Math.abs(p.at[2]) < 900;

// screens
const hud = () => named(GAME + "_hud")[0], who = list => list === undefined ? players.filter(near) : Array.isArray(list) ? list : [list];
const changed = (p, key, value) => { const c = p.sent ??= {}; if (c[key] === value) return false; c[key] = value; return true; };      // only what is new goes over the network
const plain = t => /\p{L}/u.test(t) && t.length < 60 ? t + "\u00a0" : t;        // CS2 translates a text that is exactly one of its own names (checkers = Xadrez, green = Verde). The invisible space at the end stops that
function word(list, panel, name, text) { const h = hud(); if (h) for (const p of who(list)) if (changed(p, `${panel} ${name}=`, text)) h.SetDialogVariableStringForPlayer(p.slot, panel, name, plain(text)); }
const say = (list, name, text) => word(list, name, name, text);
function css(list, panel, name, on = true) { const h = hud(); if (h) for (const p of who(list)) if (changed(p, `${panel}.${name}`, !!on)) h.SetHasClassForPlayer(p.slot, panel, name, !!on); }
function message(p, panel, seconds) { const id = p["m_" + panel] = (p["m_" + panel] ?? 0) + 1; css(p, panel, "Off", false); later(seconds, () => { if (p["m_" + panel] === id) css(p, panel, "Off"); }, "screen"); }        // a newer message keeps its full time
function big(list, text, small = "", seconds = 1) { for (const p of who(list)) { say(p, "bigtext", text); say(p, "bigsmall", small); message(p, "big", seconds); } }
function result(p, good, text, why = "", seconds = 1.6) { say(p, "resulttext", text); say(p, "why", why); css(p, "result", "Bad", !good); message(p, "result", seconds); if (!good) message(p, "edge", .4); }
function hint(p, text, seconds = 3) { say(p, "hinttext", text); message(p, "hint", seconds); }
function card(p, on) { p.card = on; if (on) game_.help.forEach((t, i) => say(p, `help${i}`, t)); if (on) say(p, "way", WAY); css(p, "card", "Off", !on); }

// the waiting room and the podium (heaven.lobby). Only for a game whose map has MAP.room, all others do not notice it. In the room = in the next game
const lobby = { locked: false, until: 0, at: 0, text: "" }, guarded = () => players.some(q => q.team === 3 && !q.bot);
const inLobby = p => { const r = MAP.room?.box; return !!r && p.at[0] > r[0] && p.at[1] > r[1] && p.at[0] < r[2] && p.at[1] < r[3] && Math.abs(p.at[2] - r[4]) < 90; };
const single = () => players.filter(p => !p.bot && p.team > 1).length < 2;
const lobbyList = () => players.filter(p => p.alive && near(p) && (inLobby(p) || p.bot || single()));       // bots of a test do not walk: they always count. Only one on the server: START works wherever he stands (João, 2026-12-28)
const toLobby = (p, i) => { const s = MAP.room.slots[i % MAP.room.slots.length]; move(p, s, 90); };
function lockLobby(on) {        // without a guard anybody can press the button, so then it opens by itself: nobody can lock people up
    if (!MAP.room) return; const [x, y, z] = MAP.room.gate; if (on) players.filter(p => p.alive && Math.abs(p.at[0] - x) < 84 && Math.abs(p.at[1] - y) < 28 && Math.abs(p.at[2] - z) < 90).forEach((p, i) => toLobby(p, i));       // nobody gets stuck in the gate
    lobby.locked = on; lobby.until = on && !guarded() ? now + 60 : 0; lobby.at = 0; show("room_gate", on);
}
/** the end of a game. list = everybody, best first. The first three on the podium, who is safe in front of it, the others in the room. With a guard the room is locked then */
function toPodium(list, safe) { const { podium, front } = MAP.room; list.forEach((p, i) => i < safe ? i < 3 ? move(p, podium[i], 90) : move(p, front[(i - 3) % front.length], 270) : toLobby(p, i - safe)); if (guarded() && list.length > safe) lockLobby(true); }
function runLobby() {
    if (lobby.until && now > lobby.until) lockLobby(false); if (now < lobby.at) return; lobby.at = now + .3; const names = lobbyList().map(p => p.name.slice(0, 12)), text = `${lobby.locked}|${names.join()}`; if (text === lobby.text) return; lobby.text = text;
    const lines = [lobby.locked ? "LOCKED" : "WAITING ROOM", names.length ? `${names.length} IN THE NEXT GAME` : "walk in to play", names.slice(0, 5).join("  "), names.length > 10 ? names.slice(5, 9).join("  ") + `  and ${names.length - 9} more` : names.slice(5, 10).join("  ")]; lines.forEach((t, i) => tell("room_" + i, "SetMessage", t)); refreshMenus();
}
const lobbyNames = () => { const n = lobbyList().map(p => p.name.slice(0, 12)); return n.length ? `In the room (${n.length}): ${n.slice(0, 6).join(", ")}${n.length > 6 ? " ..." : ""}. ` : "Nobody is in the waiting room. "; };

// settings and the desk. A line = [id, name, values, value at the start]
const DAMAGES = { none: 0, 25: 25, 50: 50, deadly: 1000 }, defaults = list => Object.fromEntries(list.map(([id, , values, first]) => [id, first ?? values[0]]));
const options = { play: defaults(PLAY), adv: defaults(ADV), mods: new Set() };
const allowed = p => p.team === 3 || !players.some(q => q.team === 3 && !q.bot), TABS = ["play", "adv", "mods", "test"];
function menuText(p) {
    const tab = p.tab ??= "play"; if (MAP.room) say(p, "locktext", lobby.locked ? "OPEN ROOM" : "LOCK ROOM"); css(p, "tab_test", "Off", !DEBUG); for (const k of TABS) { css(p, "page_" + k, "Off", k !== tab); css(p, "tab_" + k, "On", k === tab); }
    if (tab === "play") { PLAY.forEach(([id, name], i) => { say(p, "pn" + i, name); say(p, "p" + i, options.play[id]); }); say(p, "about", game_.about()); }
    if (tab === "adv") ADV.forEach(([id, name], i) => { say(p, "an" + i, name); say(p, "a" + i, options.adv[id]); });
    if (tab === "mods") MODS.forEach(([id, name, info], i) => { say(p, "mt" + i, name); say(p, "mi" + i, info); css(p, "m" + i, "On", options.mods.has(id)); });
}
const cursor = p => hud()?.SetInputCaptureEnabled(p.slot, !!(p.menu || p.mouse));
function menu(p, on) { if (!on && !p.menu) return; p.menu = on; if (on) { card(p, false); menuText(p); } css(p, "menu", "Off", !on); cursor(p); }
function refreshMenus() { for (const p of people.values()) if (p.menu) menuText(p); }
const toggle = (set, id) => { if (!set.delete(id)) set.add(id); };
function click(p, id) {
    if (!p.menu || !allowed(p)) return menu(p, false); const [what, way] = id.split("_"), q = what.match(/^([pam])(\d+)$/); sound("click", p.at);
    if (id === "close") return menu(p, false); if (id === "start") { menu(p, false); return game_.start(p); } if (id === "end") { menu(p, false); return game_.stop(); }
    if (id === "lock") { lockLobby(!lobby.locked); return refreshMenus(); }
    if (what === "t") { if (!DEBUG) return; menu(p, false); return way === "bots" ? addBots(8) : way === "kick" ? Console.ServerCommand("bot_kick") : game_.tests[way]?.(p); }
    if (what === "tab") p.tab = way; else if (id === "defaults") { options.adv = defaults(ADV); game_.changed(); }
    else if (q?.[1] === "m") { const m = MODS[q[2]]; if (m) { toggle(options.mods, m[0]); game_.changed(m[0]); } }
    else if (q) { const list = q[1] === "p" ? PLAY : ADV, set = q[1] === "p" ? options.play : options.adv, line = list[q[2]]; if (line) { const [key, , values] = line; if (game_.locked(key)) return hint(p, "Stop the game first"); set[key] = values[(values.indexOf(set[key]) + (way === "more" ? 1 : -1) + values.length) % values.length]; game_.changed(key); } }
    refreshMenus();
}
function addBots(n) { Console.SetConvar("bot_stop", 1); for (let i = 0; i < n; i++) Console.ServerCommand("bot_add_t"); }
function aimOff(p, at, far) { const a = p.pawn.GetEyeAngles(), x = a.pitch * Math.PI / 180, y = a.yaw * Math.PI / 180, e = p.pawn.GetEyePosition(), d = [Math.cos(x) * Math.cos(y), Math.cos(x) * Math.sin(y), -Math.sin(x)], v = [at[0] + O[0] - e.x, at[1] + O[1] - e.y, at[2] + O[2] - e.z], l = v.reduce((s, q, i) => s + q * d[i], 0); return l > 0 && l < far ? Math.hypot(...v.map((q, i) => q - d[i] * l)) : Infinity; }       // how far beside the point does he aim
/** Servers have plugins that move you to the spectators when your place and your view stay the same for 20 to 35 seconds (13 players, 2026-12-28: chess). Who thinks at a table, reads the menu or steers a kart does nothing of the two, so his view turns a little for him. After 3 minutes without a key or a click he is really away */
const busy = p => !!(p.menu || p.mouse || p.held || (p.camera ?? 0) > 2), ACTIVE_KEYS = [CSInputs.FORWARD, CSInputs.BACK, CSInputs.LEFT, CSInputs.RIGHT, CSInputs.JUMP, CSInputs.USE, CSInputs.ATTACK, CSInputs.ATTACK2];
function runAwake() {
    for (const p of players) {
        if (p.bot || !p.alive || now < (p.lookAt ?? 0)) continue; p.lookAt = now + .25; const e = p.pawn.GetEyeAngles(), key = `${e.pitch.toFixed(2)} ${e.yaw.toFixed(2)}`; if (key !== p.eyeKey) { p.eyeKey = key; p.eyeSince = p.acted = now; } if (ACTIVE_KEYS.some(k => p.pawn.IsInputPressed(k))) p.acted = now;
        if (!busy(p) || now - p.eyeSince < 12 || now - (p.acted ?? now) > 180) continue; p.eyeTurn = -(p.eyeTurn ?? 2); const to = { pitch: e.pitch, yaw: e.yaw + p.eyeTurn, roll: 0 }; p.pawn.SetEyeAngles(to); p.eyeKey = `${to.pitch.toFixed(2)} ${to.yaw.toFixed(2)}`; p.eyeSince = now; p.nudged = now;
    }
}
/** out of the game, from everywhere: help card, then R. In the hub world.py sends him to the portals */
const WAY = "NOW PRESS R: leave the game, back to the start";
function goOut(p) {
    const s = MAP.room?.slots, at = s ? s[p.slot % s.length] : p.born; menu(p, false); card(p, false); safely("out", () => game_.left?.(p)); hud()?.SetInputCaptureEnabled(p.slot, false); camera(p, 0); people.delete(p.slot); if (!p.pawn.IsValid()) return; p.pawn.SetMoveType(CSMoveType.WALK); const q = personOf(p.pawn); q.told = true; q.born = p.born; q.view = p.view; if (at) move(q, at.slice(0, 3), at[3] ?? 90); p.alive = false;
}
function runKeys() {
    for (const p of players) if (p.alive && !p.bot && near(p)) {
        if (!p.told) { p.told = true; p.born ??= [...p.at, p.pawn.GetEyeAngles().yaw]; hint(p, "Walk (Shift) + E: help, camera, way out", 5); }
        if (helpKey(p)) { p.viewKey = true; if (!p.menu) card(p, !p.card); continue; }
        if (p.card && p.pawn.WasInputJustPressed(CSInputs.RELOAD)) { goOut(p); continue; }
        if (p.pawn.WasInputJustPressed(CSInputs.USE)) { const open = p.card; if (open) card(p, false); if (MAP.desks.some(d => aimOff(p, d, 110) < 34)) allowed(p) ? menu(p, !p.menu) : hint(p, "Only guards can use the desk"); else if (open) flipView(p); }
    }
    for (const p of people.values()) if (p.menu && (!p.alive || !allowed(p))) menu(p, false);
}

// players
/** what he sees: his own choice (F, then E) counts more than what the game asks for. 2 and more = a camera of the game itself, that one always wins */
function camera(p, kind) { if (kind < 2) p.asked = kind; setCamera(p, kind < 2 ? viewOf(p) : kind); }
const viewOf = p => !p.alive ? 0 : near(p) ? p.view ?? p.asked ?? 0 : p.asked ?? 0;
function runView() { for (const p of players) if (!p.bot && (p.camera ?? 0) < 2) setCamera(p, viewOf(p)); }
function flipView(p) { card(p, false); p.viewKey = true; if ((p.camera ?? 0) > 1) return hint(p, "This game has its own camera"); p.view = 1 - (p.camera ?? 0); hint(p, p.view ? "You see yourself from behind" : "You see with your own eyes", 2); setCamera(p, p.view); }
/** the key E for a game: not while the help card is open, there it changes the view. holdKey: also not until he lets go of it */
const helpKey = p => p.pawn.WasInputJustPressed(CSInputs.USE) && p.pawn.IsInputPressed(CSInputs.WALK), useKey = p => !p.card && !helpKey(p) && p.pawn.WasInputJustPressed(CSInputs.USE), holdKey = p => { const on = p.pawn.IsInputPressed(CSInputs.USE); if (!on) p.viewKey = false; return on && !p.card && !p.viewKey; };
function setCamera(p, kind) {        // 0 = normal, 1 = from behind, 2 = the winner sees himself
    if ((p.camera ?? 0) === kind) return; safely("camera", () => { p.camera = kind; if (!p.pawn?.IsValid()) return; const c = p.pawn.GetCustomCamera(); if (kind) { c.SetFollowConfig({ followEntity: p.pawn, followEyes: true, followOffset: V(0, 0, 6), cameraOffset: kind === 2 ? V(-150, 0, 30) : V(game_.follow?.[0] ?? -120, 0, game_.follow?.[1] ?? 34), clipCameraOffset: true, cameraOffsetReturnStrength: .2 }); c.SetMode(CustomCameraMode.FOLLOW_POSITION); } else c.SetMode(CustomCameraMode.DISABLED); });
}
function hop(p, on, most = 1e9) {       // hold jump: the speed of the last moment in the air is kept, but never more than most
    const v = p.pawn.GetAbsVelocity(); if (!grounded(p)) { p.fly = { x: v.x, y: v.y, ticks: 0 }; return; } const f = p.fly; if (!f) return; if (++f.ticks > 4) { p.fly = undefined; return; }
    if (!on || p.menu || now < (p.hopAt ?? 0) || !p.pawn.IsInputPressed(CSInputs.JUMP)) return; const k = Math.hypot(f.x, f.y) > Math.hypot(v.x, v.y) ? f : v, c = Math.min(1, most / (Math.hypot(k.x, k.y) || 1)); p.hopAt = now + .05; p.pawn.Teleport({ velocity: V(k.x * c, k.y * c, 301.99) }); return true;
}
function moon(p, dt) { if (grounded(p)) return; const v = p.pawn.GetAbsVelocity(); p.pawn.Teleport({ velocity: V(v.x, v.y, v.z + 480 * dt) }); }
function hurt(p, d) { if (d && alive(p)) p.pawn.TakeDamage({ damage: d, damageTypes: CSDamageTypes.SHOCK, damageFlags: CSDamageFlags.IGNORE_ARMOR }); }
function celebrate(winner, small) { sound("win"); sound("party"); big(undefined, winner.name, small, 4); lights([255, 215, 90], 2.2); if (alive(winner)) { effect("confetti", 6, add(winner.at, [0, 0, 90]), 4); if (!winner.bot) { camera(winner, 2); later(4.5, () => camera(winner, 0), "party"); } } }

// events
function clean() {
    forget("game"); forget("party"); found.clear(); for (const p of people.values()) { menu(p, false); camera(p, 0); card(p, false); } hud()?.Reset(); for (const p of people.values()) { p.told = false; p.sent = {}; }
    safely("abort", game_.abort); lobby.text = ""; lockLobby(false); game_.reset(); later(1, game_.reset, "refresh"); later(3, game_.reset, "refresh");      // an input at the moment of the round start can get lost
}
function tick() {
    Instance.SetNextThink(Instance.GetGameTime()); const dt = clamp(Instance.GetGameTime() - now, 0, .1); now = Instance.GetGameTime(); players = [];
    for (const c of Instance.GetAllPlayerControllers()) { const pawn = c?.GetPlayerPawn(); if (pawn?.IsValid() && c.IsConnected()) players.push(personOf(pawn)); }
    safely("waiting", runWaiting); for (const [name, f] of Object.entries(game_.tick)) safely(name, () => f(dt)); safely("keys", runKeys); safely("view", runView); safely("awake", runAwake); if (MAP.room) safely("lobby", runLobby);
}
function settings() { for (const [k, v] of Object.entries(SETTINGS)) safely("setting " + k, () => Console.SetConvar(k, v)); }
function run() {
    const wake = () => Instance.SetNextThink(Instance.GetGameTime()); Instance.SetThink(tick); wake(); Instance.OnActivate(() => { wake(); safely("start", () => { settings(); clean(); }); });
    Instance.OnRoundStart(() => { wake(); now = Instance.GetGameTime(); safely("round", () => { settings(); clean(); }); });
    Instance.OnPlayerReset(({ player }) => { wake(); Instance.QueueAfterThinks(() => safely("spawn", () => { if (!player.IsValid()) return; const p = personOf(player); p.asked = 0; p.camera = 1; setCamera(p, 0); game_.spawned?.(p); })); });
    Instance.OnPlayerDisconnect(({ playerSlot }) => { const p = people.get(playerSlot); if (p) safely("left", () => game_.left?.(p)); people.delete(playerSlot); });
    Instance.OnPlayerKill(({ player }) => { wake(); if (DEBUG) later(3, () => { if (player.IsValid() && !player.IsAlive()) player.Reset(); }, "respawn"); });
    Instance.OnCustomHudClicked(({ player, layout, buttonId }) => { if (layout !== hud()) return; const p = people.get(player.GetPlayerSlot()); if (p) { p.acted = now; safely("click", () => game_.clicked?.(p, buttonId) || click(p, buttonId));  } });
    Instance.OnScriptReload({ before: () => { for (const p of people.values()) { p.camera = 1; setCamera(p, 0); hud()?.SetInputCaptureEnabled(p.slot, false); } }, after: () => { now = Instance.GetGameTime(); settings(); clean(); } });
}
