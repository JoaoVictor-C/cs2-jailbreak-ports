// Colors: the floor is a screen of 15 x 15 cells. Places come from build_colors.py, measured from the middle of the island. floor.js = pictures of the floor, kinds.js = the commands.
// Orders and times: Arcade (Thorgot, with João's changes). New: floor as a screen, moving colors, the mode "Floor drops", reasons for a mistake.
import { Instance, Console, Entities, CSInputs, CSGearSlot, CSDamageTypes, CSDamageFlags, CustomCameraMode, CSMoveType } from "cs_script/point_script";

const MAP = /*MAPDATA*/{};
const DEBUG = true;             // test commands in the chat, bots that play, dead players come back
const O = [0, 0, 0];            // middle of the island. The final map moves it
const N = MAP.n, S = MAP.size, H = N * S / 2, CELLS = N * N;
const SETTINGS = { sv_airaccelerate: 300, sv_enablebunnyhopping: true, sv_falldamage_scale: 0, sv_jump_precision_enable: false, mp_freezetime: 0, mp_buytime: 0, mp_roundtime: 60, mp_roundtime_defuse: 60, mp_ignore_round_win_conditions: true, mp_warmuptime: 0, mp_solid_teammates: 0, mp_autoteambalance: false, mp_limitteams: 0, mp_give_player_c4: false, mp_autokick: false };

// ---------------------------------------------------------------- helpers
const V = (x, y, z) => ({ x, y, z }), add = (a, b) => a.map((x, i) => x + b[i]), clamp = (x, a, b) => Math.max(a, Math.min(b, x));
const random = (a, b) => a + Math.floor(Math.random() * (b - a + 1)), pick = list => list[random(0, list.length - 1)], mixed = list => { const l = [...list]; for (let i = l.length - 1; i > 0; i--) { const j = random(0, i); [l[i], l[j]] = [l[j], l[i]]; } return l; };
const reported = new Set(), people = new Map(); let now = 0, players = [], waiting = [], found = new Map();
function safely(what, action) { try { return action(); } catch (error) { if (!reported.has(what)) Console.Log(`colors: ${what} problem: ${error}`); reported.add(what); } }
function named(name) { let l = found.get(name); if (!l?.length || l.some(e => !e?.IsValid())) found.set(name, l = Entities.FindByName(name).filter(e => e?.IsValid())); return l; }
function tell(name, input, value) { const o = { input }; if (value !== undefined) o.value = value; for (const e of named(name)) e.FireInput(o); }
const show = (name, on = true) => tell(name, on ? "Enable" : "Disable"), put = (name, at) => { for (const e of named(name)) e.Teleport({ position: V(...add(O, at)) }); };
function sound(name, at = [0, 0, 80]) { put("snd_" + name, at); tell("snd_" + name, "StartSound"); }
function later(seconds, action, group = "game") { waiting.push({ time: now + seconds, action, group }); }
const forget = group => { waiting = waiting.filter(w => w.group !== group); };
function runWaiting() { for (;;) { let first; for (const w of waiting) if (w.time <= now + 1e-4 && (!first || w.time < first.time)) first = w; if (!first) return; waiting.splice(waiting.indexOf(first), 1); safely("later " + first.group, first.action); } }
let turn = {}; function effect(kind, count, at, stop) { const n = `${kind}_${turn[kind] = ((turn[kind] ?? -1) + 1) % count}`; tell(n, "Stop"); put(n, at); later(.03, () => tell(n, "Start"), "effect"); later(stop, () => tell(n, "Stop"), "effect"); }
function personOf(pawn) {
    const c = pawn.GetPlayerController(), slot = c?.GetPlayerSlot() ?? -1; let p = people.get(slot); if (!p) people.set(slot, p = { slot });
    const q = pawn.GetAbsOrigin(); p.pawn = pawn; p.name = c?.GetPlayerName() ?? "?"; p.bot = !!c?.IsBot(); p.team = pawn.GetTeamNumber(); p.alive = pawn.IsAlive(); p.at = [q.x - O[0], q.y - O[1], q.z - O[2]]; return p;
}
const alive = p => p.pawn.IsValid() && p.pawn.IsAlive() && people.get(p.slot) === p;
function move(p, at, yaw) { const o = { position: V(...add(O, at)), velocity: V(0, 0, 0) }; if (yaw !== undefined) o.angles = { pitch: 0, yaw, roll: 0 }; p.pawn.Teleport(o); p.at = [...at]; }
const near = p => Math.abs(p.at[0]) < 1000 && Math.abs(p.at[1]) < 1000 && Math.abs(p.at[2]) < 900;

// ---------------------------------------------------------------- screens
const hud = () => named("colors_hud")[0], who = list => list === undefined ? players.filter(near) : Array.isArray(list) ? list : [list];
const changed = (p, key, value) => { const c = p.sent ??= {}; if (c[key] === value) return false; c[key] = value; return true; };      // only what is new goes over the network
const plain = t => /\p{L}/u.test(t) && t.length < 60 ? t + "\u00a0" : t;        // CS2 translates a text that is exactly one of its own names (checkers = Xadrez, green = Verde). The invisible space at the end stops that
function word(list, panel, name, text) { const h = hud(); if (h) for (const p of who(list)) if (changed(p, `${panel} ${name}=`, text)) h.SetDialogVariableStringForPlayer(p.slot, panel, name, plain(text)); }
function css(list, panel, name, on = true) { const h = hud(); if (h) for (const p of who(list)) if (changed(p, `${panel}.${name}`, !!on)) h.SetHasClassForPlayer(p.slot, panel, name, !!on); }
function message(p, panel, seconds) { const id = p[panel] = (p[panel] ?? 0) + 1; css(p, panel, "Off", false); later(seconds, () => { if (p[panel] === id) css(p, panel, "Off"); }, "screen"); }        // a newer message keeps its full time
function big(list, text, small = "", seconds = 1) { for (const p of who(list)) { word(p, "bigtext", "bigtext", text); word(p, "bigsmall", "bigsmall", small); message(p, "big", seconds); } }
function result(p, good, why = "") { word(p, "resulttext", "resulttext", good ? "SAFE" : "WRONG"); word(p, "why", "why", why); css(p, "result", "Bad", !good); message(p, "result", good ? 1 : 2.2); if (!good) message(p, "edge", .5); }
function hint(p, text, seconds = 3) { word(p, "hinttext", "hinttext", text); message(p, "hint", seconds); }
function chips(list, parts) {
    for (const p of parts.length ? who(list) : [...people.values()]) {
        for (const i of [0, 1]) { css(p, `chip${i}`, "Off", !parts[i]); if (!parts[i]) continue; word(p, `word${i}`, `word${i}`, parts[i].text); for (let c = 0; c < 9; c++) css(p, `chip${i}`, "c" + c, parts[i].color === c); }
        css(p, "order", "Off", !parts.length);
    }
}
const BAR = 60; function bar(list, part) { const n = clamp(Math.round(part * BAR), 0, BAR); for (const p of who(list)) if (p.bar !== n) { css(p, "bar", "w" + n); if (p.bar !== undefined) css(p, "bar", "w" + p.bar, false); p.bar = n; } }      // the script sets the length twice per second. One long css transition over the whole order was empty at once in the game (João, 2026-12-26)
const HELP = ["Do what the screen says before the time is over.", "The floor shows lines and shapes: stand on WHITE.", "Two orders at once? Do both.", "STAR, HEART, MOON, BOLT are the signs on the towers.", "Hold jump to hop. Math and words: click the buttons.", "Guards: press E at the golden desk."];
function card(p, on) { p.card = on; if (on) HELP.forEach((t, i) => word(p, `help${i}`, `help${i}`, t)); if (on) word(p, "way", "way", WAY); css(p, "card", "Off", !on); }
// the towers: three lines, long words wrap, letters come one after the other
const tower = { text: "", at: 0, sent: ["", "", ""], next: 0, page: 0, turn: 0, last: "" }, WIDE = 14;
function wrap(text) { const lines = [""]; for (const w of text.split(" ")) { const l = lines.at(-1); if (l && (l + " " + w).length > WIDE && lines.length < 3) lines.push(w); else lines[lines.length - 1] = l ? l + " " + w : w; } const l = lines.map(q => q.slice(0, WIDE + 4)); return l.length === 1 ? ["", l[0], ""] : [...l, "", ""].slice(0, 3); }
function screens(order, info) { if (order !== undefined && order !== tower.text) { tower.text = order; tower.lines = wrap(order); tower.at = now; } if (info !== undefined && info !== tower.info) tell("screen_info", "SetMessage", tower.info = info); }
function runTowers() {
    if (now < tower.next || !players.some(near)) return; tower.next = now + 1 / 12; const idle = !game.on && !game.count && !game.party;
    if (idle && now > tower.turn) { tower.turn = now + 6; const pages = ["COLORS", "PRESS E AT THE DESK", `${KINDS.length} COMMANDS`, ...(tower.last ? [tower.last] : [])]; screens(pages[tower.page++ % pages.length]); }
    let left = Math.floor((now - tower.at) * 34); (tower.lines ?? []).forEach((l, i) => { const t = l.slice(0, Math.max(0, left)); left -= l.length; if (t !== tower.sent[i]) tell("screen_" + i, "SetMessage", tower.sent[i] = t); });
    tower.step = (tower.step ?? 0) + 1; const o = game.order, hurry = o && !o.judged && o.end - now < 2;
    if (tower.step % 3 === 0) for (let i = 0; i < 3; i++) tell("screen_" + i, "SetTextColor", (idle || game.party ? blend(rainbow(now * .12 + i * .12), WHITE, .35) : hurry ? (tower.step % 6 ? [255, 60, 70] : WHITE) : o?.tint ? blend(o.tint, WHITE, .3) : WHITE).map(Math.round).join(" "));
    MAP.signColors.forEach((c, k) => { const beat = .5 + .5 * Math.sin(now * (hurry ? 14 : 2.4) - k * 1.57), q = (idle || game.party ? blend(rainbow(now * .1 + k / 4), c, .5) : c).map((x, i) => Math.round(clamp(blend([x, x, x], [255, 255, 255], beat * .45)[0], 0, 255))); for (const e of named("sign_" + k)) { e.SetColor({ r: q[0], g: q[1], b: q[2] }); e.Move({ position: V(...add(O, add(MAP.signAt[k], [0, 0, 7 * Math.sin(now * 1.8 + k * 1.57)]))) }); } });
}

/*INCLUDE floor.js*/
/*INCLUDE crazy.js*/
/*INCLUDE kinds.js*/
// ---------------------------------------------------------------- settings of the guards
const LEVELS = ["easy", "medium", "hard", "extreme"], MODES = ["classic", "drops"], DAMAGES = [0, 25, 50, 100], TIME = [5, 4.5, 4.2, 5.2], SHORTEST = [5, 4.5, 3, 3.7], HIDE_FROM = 10, HIDE_AFTER = 2, MIX_EVERY = [3, 2, 1, 1], PAUSE = { short: .1, normal: .4, long: 1.6 };
const ADV = [["speed", "Time", ["60%", "80%", "100%", "125%", "150%", "200%"], "100%"], ["rounds", "Orders per level", ["4", "6", "8", "10", "15", "20"], "8"], ["size", "Square size", ["auto", "1", "2", "3", "5"]], ["mix", "Shuffle floor", ["auto", "always", "sometimes", "never"]], ["two", "Two orders at once", ["auto", "always", "never"]], ["hide", "Hide the order", ["auto", "always", "never"]], ["touch", "How exact", ["auto", "feet", "body"]],
    ["pause", "Break", ["short", "normal", "long"], "normal"], ["boxes", "Boxes", ["auto", "half", "one less", "everybody"]], ["tower", "Climb: blocks", ["auto", "4", "5", "6", "7"]], ["simon", "Simon: length", ["auto", "3", "4", "5", "6", "7", "8"]], ["heal", "Heal each level", ["no", "yes"], "no"], ["winner", "Winner camera", ["on", "off"], "on"], ["idle", "Floor show", ["auto", ...Object.keys(IDLE)]], ["bhop", "Bhop (hold jump)", ["on", "off"], "on"]];
const MODS = [["dark", "DARK FLOOR", "The floor gets dim and bright again. Around players it stays bright."], ["moon", "LOW GRAVITY", "Everybody jumps high and lands late."], ["third", "THIRD PERSON", "Players see themselves from behind."], ["swap", "SWITCH PLACES", "Two players change places in the middle of an order."], ["liar", "WRONG COLORS", "The word says RED, but the box around it is blue. Read the word."], ["blink", "SHORT LOOK", "The order is only on the screen for one second."]];
const defaults = () => Object.fromEntries(ADV.map(([id, , list, first]) => [id, first ?? list[0]]));
const options = { level: 0, mode: 0, damage: 2, stop: 1, auto: true, adv: defaults(), mods: new Set(), off: new Set() }, sizeOf = L => options.adv.size === "auto" ? SQUARE[L] : Number(options.adv.size);

// ---------------------------------------------------------------- giving and judging orders
const game = {}; const fresh = () => ({ on: false, count: 0, party: undefined, order: undefined, level: 0, round: 0, total: 0, last: "", mixedAt: 0, startLevel: options.level, pack: [], packKey: "", inside: new Map(), started: 0 }); Object.assign(game, fresh()); floor.size = 5;
const usable = k => !options.off.has(k.id) && game.inside.size >= (k.need ?? 1);
function nextKind() {       // a pack of cards: nothing comes twice before all were there
    const key = [...options.off].join(); if (!game.pack.length || game.packKey !== key) { game.packKey = key; game.pack = mixed(KINDS.filter(usable).map(k => k.id)); if (!game.pack.length) game.pack = ["color"]; if (game.pack.at(-1) === game.last) game.pack.unshift(game.pack.pop()); }
    const id = game.pack.pop(); return KIND[id].need > game.inside.size ? nextKind() : game.last = id;
}
const orderTime = () => { const t = TIME[game.level]; return (game.level < 2 ? t : Math.max(SHORTEST[game.level], t - game.round * .1)) * parseInt(options.adv.speed) / 100; };
function giveOrder(kind = nextKind()) {
    const L = game.level, k = KIND[kind], o = { kind, tests: [], movers: [], clean: [], done: new Set(), failed: new Set(), at: now, simple: k.group !== "crazy" }, parts = [], free = list => list.filter(id => !options.off.has(id)), two = options.adv.two;
    o.time = k.time ? k.time(L) * Math.max(1, parseInt(options.adv.speed) / 100) : orderTime(); o.end = now + o.time; for (const p of players) p.jumps = 0; game.order = o; game.round++; game.total++;
    const part = (id, alone) => { const q = KIND[id].make(o, L, alone); if (q.why) o.tests.push([p => under(o, p), q.why]); parts.push(q); };
    if (k.group === "where") { const more = free(WITH[kind] ?? []), both = more.length && (two === "always" || two === "auto" && (L === 3 || L === 2 && ["corners", "side", "color", "not"].includes(kind))); part(kind, !both); if (both) part(pick(more), false); }
    else if (k.group === "what") { const place = free(["side", "color", "corners"]).filter(id => WITH[id].includes(kind)), both = place.length && (two === "always" || two === "auto" && L > 0); if (both) part(pick(place), false); part(kind, !both); }
    else part(kind, true);
    if (options.mods.has("liar")) { o.tint = undefined; for (const q of parts) if (q.color !== undefined && o.simple) q.color = pick([0, 1, 2, 3, 4, 5, 6, 7, 8].filter(c => c !== q.color)); }
    o.parts = parts; const text = parts.map(p => p.text).join(" + "); if (o.own) for (const p of players_in()) chips(p, o.own(p)); else chips(undefined, parts); bar(undefined, 1); game.barAt = now + .1; css(undefined, "timer", "Off", false); screens(text, `${game.inside.size} left   round ${game.total}`); sound("order"); ring([0, 0], WHITE, 1500, .6, 80); lights(o.tint ?? [200, 215, 255], 1.6); if (DEBUG) botsPlay(o);
    const still = () => game.order === o && !o.judged; for (const s of [2, 1, 0]) later(o.time - s - .5, () => { if (still()) sound("beep"); });
    if (o.simple) { const hide = options.adv.hide; if (hide === "always" || hide === "auto" && L === 3 && game.round > HIDE_FROM) later(Math.min(HIDE_AFTER, o.time * .5), () => { if (!still()) return; o.hidden = true; chips(undefined, []); screens("REMEMBER"); }); else if (options.mods.has("blink")) later(1, () => { if (still()) { chips(undefined, []); screens("REMEMBER"); } });
        if (options.mods.has("swap")) later(o.time * .45, () => { const [a, b] = mixed(players_in()); if (!still() || !b) return; const at = a.at; move(a, b.at); move(b, at); for (const p of [a, b]) { hint(p, "YOU SWITCHED PLACES", 1.5); ring(p.at, CYAN, 500, .5); } sound("shuffle"); }); }
    later(o.time, () => judge(o));
}
function done(o, p, why) { if (o.judged || o.done.has(p.slot) || o.failed.has(p.slot) || !game.inside.has(p.slot)) return; o.done.add(p.slot); result(p, true, why); mine(p, ""); if (p.pad) pad(p); sound("good", p.at); ring(p.at, LIME, 420, .7); }
function fail(o, p, why) { if (o.judged || o.lucky?.has(p.slot) || o.done.has(p.slot) || o.failed.has(p.slot) || !game.inside.has(p.slot)) return; o.failed.add(p.slot); mine(p, ""); if (p.pad) pad(p); sound("bad", p.at); mistake(p, why, false, MODES[options.mode] === "drops"); }
function runOrder(dt) {
    const o = game.order; if (!o) return;
    for (const m of o.movers) if (!m.there) { const t = clamp((now - m.at) / .3, 0, 1), z = m.to[2] - 42 * (1 - t) ** 2, box = m.name.startsWith("box"), top = z + (box ? 23 : 20); for (const e of named(m.name)) e.Move({ position: V(...add(O, [m.to[0], m.to[1], z])) }); for (const p of players) if (alive(p) && Math.abs(p.at[0] - m.to[0]) < 46 && Math.abs(p.at[1] - m.to[1]) < 46 && p.at[2] > -10 && p.at[2] < top) move(p, [p.at[0], p.at[1], top + 1]); m.there = t >= 1; }      // who walks onto it while it comes up is lifted
    if (o.judged) return; o.tick?.(dt); if (o.bot && o.lucky && now > (o.botAt ?? o.at + .7)) { o.botAt = now + .25; [...o.lucky].forEach((slot, k) => { const p = people.get(slot); if (p && alive(p) && game.inside.has(slot)) o.bot(p, k); }); } if (now < o.at + .6 || o.judged) return; const all = players_in();
    if (all.every(p => o.failed.has(p.slot) && !o.untilEnd || o.early && o.done.has(p.slot)) || o.finished?.()) judge(o);
}
function judge(o) {
    if (game.order !== o || o.judged) return; const drops = MODES[options.mode] === "drops", holes = drops && o.safe && !o.keep; let wrong = o.failed.size;
    for (const p of [...game.inside.values()]) {
        if (!alive(p) || o.failed.has(p.slot) || o.done.has(p.slot)) continue; const bad = o.lucky?.has(p.slot) ? undefined : o.early ? [0, o.late] : o.tests.find(([test]) => !safely("order " + o.kind, () => test(p)));
        if (!bad) result(p, true); else { wrong++; mistake(p, bad[1], holes && !under(o, p), drops && !holes); }
    }
    o.judged = true; o.judgedAt = now; for (const p of people.values()) if (p.pad) pad(p); css([...people.values()], "timer", "Off"); later(.3, () => { if (game.order === o) bar([...people.values()], 1); }, "screen"); sound(wrong ? "bad" : "good"); lights(wrong ? [255, 30, 40] : LIME, 2); if (!wrong) ring([0, 0], LIME, 1200, .7, 90);
    if (holes) { sound("drop"); for (const i of ALL) if (!o.safe.has(i)) later(.1 + Math.random() * .2, () => { if (game.on) solid(i, false); }); }
    later(holes ? 1.7 : KIND[o.kind].rest ?? .7, () => { finishOrder(); later((holes ? .4 : 0) + PAUSE[options.adv.pause], next); });
}
function mistake(p, why, falls, out) {       // falls = the pit does the rest. out = mode Floor drops, but this order has no holes
    result(p, false, why); safely("glow", () => { p.pawn.Glow({ r: 255, g: 30, b: 40 }); later(1, () => { if (p.pawn.IsValid()) p.pawn.Unglow(); }, "effect"); });
    if (falls) return; effect("spark", 8, add(p.at, [0, 0, 40]), .6); ring(p.at, [255, 0, 30], 380, .7); if (out) later(.6, () => { if (alive(p) && game.inside.has(p.slot)) bringOut(p); }); else hurt(p);
}
function hurt(p) { const d = DAMAGES[options.damage]; if (d && alive(p)) p.pawn.TakeDamage({ damage: d === 100 ? 1000 : d, damageTypes: CSDamageTypes.SHOCK, damageFlags: CSDamageFlags.IGNORE_ARMOR }); }
function finishOrder() { const o = game.order; if (o) for (const c of o.clean) safely("clean " + o.kind, c); game.order = undefined; for (const p of people.values()) if (p.pad) pad(p); for (const p of people.values()) if (p.sent?.["mine.Off"] === false) mine(p, ""); closeFloor(); chips(undefined, []); css([...people.values()], "timer", "Off"); lights([150, 170, 255], 1); }
function closeFloor() { for (const p of players) if (alive(p) && p.at[2] < -4 && p.at[2] > -76 && inside(p, 20)) bringOut(p); for (const i of ALL) solid(i, true); }      // nobody may be in a cell when it comes back
function next() {
    if (!game.on || enough()) return;
    if (options.level !== game.level) { game.level = options.level; game.round = 0; return announce(); }
    if (game.round >= Number(options.adv.rounds) && options.auto && game.level < 3) { game.round = 0; game.level = ++options.level; sound("level"); if (options.adv.heal === "yes") for (const p of players_in()) p.pawn.SetHealth(100); return announce(); }
    const every = { auto: MIX_EVERY[game.level], always: 1, sometimes: 3, never: 0 }[options.adv.mix], size = sizeOf(game.level);
    if (size !== floor.size || every && game.total && game.total % every === 0 && game.mixedAt !== game.total) { game.mixedAt = game.total; floor.size = size; wipeTo(mixFloor(size), .6); sound("shuffle"); later(.75, next); return; }
    giveOrder(game.viewOf);
}
function announce() { floor.size = sizeOf(game.level); game.mixedAt = game.total; wipeTo(mixFloor(floor.size), 1.3); sound("shuffle"); big(undefined, LEVELS[game.level].toUpperCase(), ["", "smaller squares, two orders", "even smaller, less time", "one square for each player"][game.level], 1.6); screens(LEVELS[game.level].toUpperCase()); refreshMenus(); later(2, next); }

// ---------------------------------------------------------------- start, players, end
const inside = (p, more = 0) => Math.abs(p.at[0]) < H + more && Math.abs(p.at[1]) < H + more;
const candidates = () => { const on = players.filter(p => p.alive && inside(p) && p.at[2] > -20 && p.at[2] < 200), t = on.filter(p => p.team === 2); return t.length ? t : DEBUG ? on : []; };       // guards do not play. Only when João tests alone
function start(by) {
    if (game.on || game.count) return; endParty(); Object.assign(game, fresh()); game.level = options.level; floor.size = sizeOf(game.level); wipeTo(mixFloor(floor.size), .9); if (DEBUG) botsCome();
    { const one = players.filter(p => !p.bot && p.team > 1); if (one.length === 1 && one[0].alive && near(one[0]) && !candidates().includes(one[0])) move(one[0], [0, 0, 4]); }        // only one on the server: START works wherever he stands
    if (!candidates().length) { if (by) hint(by, "Nobody is on the floor"); return; }
    for (const [i, n] of [3, 2, 1].entries()) later(i, () => { game.count = n; big(undefined, String(n), "", .7); sound("beep"); screens(String(n)); });
    game.count = 3; later(3, () => {
        game.count = 0; for (const p of candidates()) game.inside.set(p.slot, p); game.started = game.inside.size; if (!game.started) { screens("COLORS"); return; }
        game.on = true; show("field"); sound("go"); big(undefined, "GO", LEVELS[game.level], .8); later(1, next); refreshMenus();
    });
}
function stop(text = "COLORS") { forget("game"); const was = game.on || game.count; finishOrder(); game.on = false; game.count = 0; game.inside.clear(); show("field", false); if (was) { options.level = game.startLevel; if (text !== "COLORS") tower.last = text; screens(text, "press E at the desk"); tower.turn = now + 6; css([...people.values()], "state", "Off"); } refreshMenus(); }
function enough() {
    const left = [...game.inside.values()].filter(alive); if (left.length && !(game.started > options.stop && left.length <= options.stop)) return false;
    stop(left.length ? left.length === 1 ? `${left[0].name} WINS` : `${left.length} WINNERS` : "NOBODY WINS"); if (left.length) party(left); else big(undefined, "NOBODY WINS", "", 2.5); return true;
}
function party(winners) {
    const p = winners[0]; game.party = { at: p.at, time: now, kind: random(0, 2) }; sound("win"); sound("party"); big(undefined, winners.length === 1 ? p.name : `${winners.length} WINNERS`, winners.length === 1 ? "wins Colors" : winners.map(w => w.name).slice(0, 6).join(", "), 4); lights([255, 215, 90], 2.2);
    for (const w of winners.slice(0, 6)) { effect("confetti", 6, add(w.at, [0, 0, 90]), 4); if (!w.bot && options.adv.winner === "on") camera(w, 2); } later(4.5, endParty, "party");
}
function endParty() { if (!game.party) return; game.party = undefined; forget("party"); for (const p of people.values()) camera(p, 0); lights([150, 170, 255], 1); }
/** what he sees: his own choice (F, then E) counts more than what the game asks for. 2 and more = a camera of the game itself, that one always wins */
function camera(p, kind) { if (kind < 2) p.asked = kind; setCamera(p, kind < 2 ? viewOf(p) : kind); }
const viewOf = p => !p.alive ? 0 : near(p) ? p.view ?? p.asked ?? 0 : p.asked ?? 0;
function runView() { for (const p of players) if (!p.bot && (p.camera ?? 0) < 2) setCamera(p, viewOf(p)); }
function flipView(p) { card(p, false); p.viewKey = true; if ((p.camera ?? 0) > 1) return hint(p, "This game has its own camera"); p.view = 1 - (p.camera ?? 0); hint(p, p.view ? "You see yourself from behind" : "You see with your own eyes", 2); setCamera(p, p.view); }
/** the key E for a game: not while the help card is open, there it changes the view. holdKey: also not until he lets go of it */
const helpKey = p => p.pawn.WasInputJustPressed(CSInputs.USE) && p.pawn.IsInputPressed(CSInputs.WALK), useKey = p => !p.card && !helpKey(p) && p.pawn.WasInputJustPressed(CSInputs.USE), holdKey = p => { const on = p.pawn.IsInputPressed(CSInputs.USE); if (!on) p.viewKey = false; return on && !p.card && !p.viewKey; };
function setCamera(p, kind) {        // 0 = normal, 1 = from behind, 2 = the winner sees himself
    if ((p.camera ?? 0) === kind) return; safely("camera", () => { p.camera = kind; if (!p.pawn?.IsValid()) return; const c = p.pawn.GetCustomCamera(); if (kind) { c.SetFollowConfig({ followEntity: p.pawn, followEyes: true, followOffset: V(0, 0, 6), cameraOffset: kind === 2 ? V(-150, 0, 30) : V(-120, 0, 34), clipCameraOffset: true, cameraOffsetReturnStrength: .2 }); c.SetMode(CustomCameraMode.FOLLOW_POSITION); } else c.SetMode(CustomCameraMode.DISABLED); });
}
const jumped = p => { p.jumps = (p.jumps ?? 0) + 1; p.jumpedAt = now; p.since = undefined; };
function hop(p, onGround) {       // like in Arcade and Undertale: hold jump, the speed of the last moment in the air is kept
    const v = p.pawn.GetAbsVelocity(); if (!onGround) { p.fly = { x: v.x, y: v.y, ticks: 0 }; return; } const f = p.fly; if (!f) return; if (++f.ticks > 4) { p.fly = undefined; return; }
    if (options.adv.bhop !== "on" || !game.on || !game.inside.has(p.slot) || p.menu || p.pad || now < (p.hopAt ?? 0) || !p.pawn.IsInputPressed(CSInputs.JUMP)) return; const k = Math.hypot(f.x, f.y) > Math.hypot(v.x, v.y) ? f : v; p.hopAt = now + .05; p.pawn.Teleport({ velocity: V(k.x, k.y, 301.99) }); jumped(p);
}
function bringOut(p) { move(p, pick(MAP.out), 90); if (game.inside.delete(p.slot)) hurt(p); }
function runPlayers(dt) {
    for (const p of players) {
        if (!p.alive) { camera(p, 0); continue; }
        const floorBelow = grounded(p); if (!floorBelow) p.since = undefined; else if (p.since === undefined) p.since = p.landed = now; hop(p, floorBelow); const plays = game.on && game.inside.has(p.slot); if (p.camera !== 2) camera(p, plays && !p.bot && options.mods.has("third") ? 1 : 0);
        if (inside(p, 40) && p.at[2] < -150 && p.at[2] > MAP.pit - 100) { const played = game.inside.has(p.slot); if (played && game.order?.fell && MODES[options.mode] === "classic") { game.order.fell(p); continue; } if (played) result(p, false, "you fell, you are out"); bringOut(p); continue; }       // the hole is never a trap for anybody
        if (!plays) continue; if (!floorBelow && options.mods.has("moon")) { const v = p.pawn.GetAbsVelocity(); p.pawn.Teleport({ velocity: V(v.x, v.y, v.z + 480 * dt) }); }
        const m = H - 18; if (p.at[2] > -10 && (Math.abs(p.at[0]) > m + 4 || Math.abs(p.at[1]) > m + 4)) { const v = p.pawn.GetAbsVelocity(), at = [clamp(p.at[0], -m, m), clamp(p.at[1], -m, m), p.at[2]]; p.pawn.Teleport({ position: V(...add(O, at)), velocity: V(at[0] === p.at[0] ? v.x : -.3 * v.x, at[1] === p.at[1] ? v.y : -.3 * v.y, v.z) }); p.at = at; }       // the wall of light
    }
    for (const [slot, p] of game.inside) if (!alive(p) || !players.includes(p)) game.inside.delete(slot);
    if (game.on && !game.order && game.inside.size === 0) enough();
}
function runState() {       // small box on the right and the seconds
    if (now < (game.stateAt ?? 0)) return; game.stateAt = now + .1; if (!game.on) return; const o = game.order, left = o && !o.judged ? Math.max(0, Math.ceil(o.end - now)) : undefined;
    if (left !== undefined && now >= game.barAt) { game.barAt = now + .5; bar(undefined, (o.end - now - .5) / o.time); }      // where it has to be when the slide of half a second is over
    const a = `${game.inside.size} STILL IN`, b = `${LEVELS[game.level]}   order ${game.total}`; for (const p of players) if (near(p)) { word(p, "alive", "alive", a); word(p, "info", "info", b); css(p, "state", "Off", false); if (left !== undefined) { word(p, "secs", "secs", String(left)); css(p, "timer", "Hurry", left <= 3); } } else { css(p, "state", "Off"); css(p, "timer", "Off"); }
}

// ---------------------------------------------------------------- the desk of the guards
const ABOUT = ["Classic: a mistake costs health.", "Floor drops: wrong cells fall. Who falls is out."];
const allowed = p => p.team === 3 || !players.some(q => q.team === 3 && !q.bot);
const TABS = ["play", "games", "adv", "mods", "test"];
function menuText(p) {
    const t = { level: LEVELS[options.level], mode: ["classic", "floor drops"][options.mode], damage: ["none", "25", "50", "deadly"][options.damage], stop: options.stop ? String(options.stop) : "never", auto: options.auto ? "yes" : "no", about: ABOUT[options.mode] }; for (const [k, v] of Object.entries(t)) word(p, k, k, v);
    const tab = p.tab ??= "play"; css(p, "tab_test", "Off", !DEBUG); for (const k of TABS) { css(p, "page_" + k, "Off", k !== tab); css(p, "tab_" + k, "On", k === tab); }
    if (tab === "games") KINDS.forEach((k, i) => { word(p, "gt" + i, "gt" + i, k.name); css(p, "g" + i, "On", !options.off.has(k.id)); });
    if (tab === "adv") ADV.forEach(([id, name], i) => { word(p, "an" + i, "an" + i, name); word(p, "a" + i, "a" + i, options.adv[id]); });
    if (tab === "mods") MODS.forEach(([id, name, info], i) => { word(p, "mt" + i, "mt" + i, name); word(p, "mi" + i, "mi" + i, info); css(p, "m" + i, "On", options.mods.has(id)); });
}
function menu(p, on) { if (!on && !p.menu) return; p.menu = on; if (on) { card(p, false); menuText(p); } css(p, "menu", "Off", !on); cursor(p); }
const cursor = p => hud()?.SetInputCaptureEnabled(p.slot, !!(p.menu || p.pad));
function refreshMenus() { for (const p of people.values()) if (p.menu) menuText(p); }
const turnOff = test => options.off = new Set(KINDS.filter(test).map(k => k.id));
const STEP = { level: d => game.startLevel = options.level = clamp(options.level + d, 0, 3), mode: d => options.mode = (options.mode + d + MODES.length) % MODES.length, damage: d => options.damage = clamp(options.damage + d, 0, 3), stop: d => options.stop = clamp(options.stop + d, 0, 10), auto: () => options.auto = !options.auto };
const toggle = (set, id) => { if (!set.delete(id)) set.add(id); };
function setAdv(i, d) { const [id, , list] = ADV[i], k = (list.indexOf(options.adv[id]) + d + list.length) % list.length; options.adv[id] = list[k]; if (id === "idle") { floor.idle = undefined; if (list[k] !== "auto") nextIdle(list[k]); } }
function click(p, id) {
    if (/^k\d+$/.test(id)) return game.order?.tap?.(p, Number(id.slice(1)));
    if (DEBUG) { Console.Log("colors: clicked " + id); hint(p, "clicked: " + id, 1.5); }      // João's cursor is too high (2026-12-26): this shows what the game thinks
    if (!p.menu || !allowed(p)) return menu(p, false); const [what, way] = id.split("_"), d = way === "more" ? 1 : -1, q = what.match(/^([gam])(\d+)$/); sound("click", p.at);
    if (id === "close") return menu(p, false); if (id === "start") { menu(p, false); return start(p); } if (id === "end") { menu(p, false); return stop(); }
    if (what === "t") { if (!DEBUG) return; menu(p, false); return { bots: () => COMMANDS.bots(p, 8), kick: COMMANDS.kick, win: () => COMMANDS.win(p), hole: COMMANDS.floor, floor: () => COMMANDS.go(p, "floor") }[way]?.(); }
    if (what === "tab") p.tab = way; else if (id === "all") turnOff(() => false); else if (id === "none") turnOff(() => true); else if (id === "simple") turnOff(k => k.group === "crazy"); else if (id === "crazy") turnOff(k => k.group !== "crazy");
    else if (id === "defaults") { options.adv = defaults(); floor.idle = undefined; } else if (q) { const i = Number(q[2]); if (q[1] === "g" && KINDS[i]) toggle(options.off, KINDS[i].id); else if (q[1] === "m" && MODS[i]) toggle(options.mods, MODS[i][0]); else if (q[1] === "a" && ADV[i]) setAdv(i, d); }
    else if (what === "mode" && game.on) return hint(p, "Stop the game first"); else STEP[what]?.(d); refreshMenus();
}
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
    const s = MAP.room?.slots, at = s ? s[p.slot % s.length] : p.born; menu(p, false); card(p, false); safely("out", () => game.inside.delete(p.slot)); hud()?.SetInputCaptureEnabled(p.slot, false); camera(p, 0); people.delete(p.slot); if (!p.pawn.IsValid()) return; p.pawn.SetMoveType(CSMoveType.WALK); const q = personOf(p.pawn); q.told = true; q.born = p.born; q.view = p.view; if (at) move(q, at.slice(0, 3), at[3] ?? 90); p.alive = false;
}
function runKeys() {
    for (const p of players) if (p.alive && !p.bot && near(p)) {
        if (!p.told) { p.told = true; p.born ??= [...p.at, p.pawn.GetEyeAngles().yaw]; hint(p, "Walk (Shift) + E: help, camera, way out", 5); }
        if (helpKey(p)) { p.viewKey = true; if (!p.menu) card(p, !p.card); continue; }
        if (p.card && p.pawn.WasInputJustPressed(CSInputs.RELOAD)) { goOut(p); continue; }
        if (p.pawn.WasInputJustPressed(CSInputs.USE)) { const open = p.card; if (open) card(p, false); if (MAP.desks.some(d => aimOff(p, d, 110) < 34)) allowed(p) ? menu(p, !p.menu) : hint(p, "Only guards can use the desk"); else if (open) flipView(p); else { const o = game.order; if (o?.press && !o.judged && game.inside.has(p.slot)) o.press(p); } }
    }
    for (const p of people.values()) { if (p.menu && (!p.alive || !allowed(p))) menu(p, false); if (p.pad && (!p.alive || !game.inside.has(p.slot))) pad(p); }
}

// ---------------------------------------------------------------- bots for a test alone: they stand on the floor and follow most orders
const bots = () => players.filter(p => p.bot && p.alive && p.team === 2);
function botsCome() { for (const p of bots()) move(p, [random(-300, 300), random(-300, 300), 4], random(0, 359)); }
function botsPlay(o) {      // most bots do everything right, whatever the order is
    o.lucky = new Set(bots().filter(p => game.inside.has(p.slot) && Math.random() < .88).map(p => p.slot)); const list = o.safe && [...o.safe]; let n = 0;
    for (const p of bots()) if (o.lucky.has(p.slot)) { const k = n++; later(o.time * (.3 + .5 * Math.random()), () => { if (game.order !== o || o.judged || !alive(p)) return; if (o.early) return done(o, p, ""); if (o.boxes) { const b = o.boxes[k]; if (b && !b.owner) move(p, [...b.at, 2]); else o.lucky.delete(p.slot); return; } if (list) { const c = middle(pick(list)); move(p, [c[0] + random(-18, 18), c[1] + random(-18, 18), o.kind === "blocks" ? BLOCK_TOP + 2 : 4]); } }); }
}
const COMMANDS = {
    help: () => Console.Log("colors: !start !stop !bots 8 !kick !level hard !mode drops !damage 0 !order simon (no name = random again) !kinds !mod dark !adv size 1 !show snake !win !floor !go desk|floor|pit !where"),
    start: p => start(p), stop: () => { stop(); endParty(); }, bots: (p, n) => { Console.SetConvar("bot_stop", 1); for (let i = 0; i < clamp(Number(n) || 5, 1, 20); i++) Console.ServerCommand("bot_add_t"); }, kick: () => Console.ServerCommand("bot_kick"),
    level: (p, n) => { const i = LEVELS.indexOf(n); if (i >= 0) game.startLevel = options.level = i; refreshMenus(); }, mode: (p, n) => { const i = MODES.indexOf(n); if (i >= 0 && !game.on) options.mode = i; refreshMenus(); }, damage: (p, n) => { const i = DAMAGES.indexOf(Number(n)); if (i >= 0) options.damage = i; refreshMenus(); },
    order: (p, n) => { game.viewOf = game.keepWish = KIND[n] ? n : undefined; }, kinds: () => Console.Log("colors: " + KINDS.map(k => k.id).join(" ")), mod: (p, n) => { if (MODS.some(m => m[0] === n)) toggle(options.mods, n); refreshMenus(); }, adv: (p, n, ...v) => { const a = ADV.find(q => q[0] === n); if (a?.[2].includes(v.join(" "))) options.adv[n] = v.join(" "); refreshMenus(); }, show: (p, n) => { floor.idle = undefined; if (IDLE[n]) nextIdle(n); },
    win: p => { stop(); party([p]); }, floor: () => { for (const i of ALL) solid(i, false); later(3, closeFloor, "test"); },
    go: (p, n) => { const at = { desk: [-600, 620, 100], floor: [0, 0, 4], pit: [0, 0, -100] }[n]; if (at) move(p, at); }, where: p => Console.Log("colors: " + p.at.map(Math.round).join(" ")),
};

// ---------------------------------------------------------------- events
function settings() { for (const [k, v] of Object.entries(SETTINGS)) safely("setting " + k, () => Console.SetConvar(k, v)); }
function clean() {      // everything to the beginning: new round, script saved again
    if (game.order) finishOrder(); waiting = []; found.clear(); const wish = game.keepWish; for (const p of people.values()) { menu(p, false); camera(p, 0); card(p, false); } Object.assign(game, fresh(), { party: undefined, wish, keepWish: wish }); floor.map = floor.old = PLAIN; floor.wipe = undefined; floor.idle = undefined; floor.fx = []; if (options.adv.idle !== "auto") nextIdle(options.adv.idle); Object.assign(tower, { text: "", info: undefined, sent: ["-", "-", "-"], turn: 0, lines: ["", "", ""] });
    floor.shown.fill(""); floor.rim.fill(""); floor.solid.fill(true); hud()?.Reset(); for (const p of people.values()) { p.told = false; p.sent = {}; p.bar = undefined; }
    const send = () => { if (game.on) return; for (const i of ALL) show("cell_" + i); for (let i = 0; i < 24; i++) { show("block_" + i, false); show("box_" + i, false); } for (const [n, count] of MAP.hidden) for (let k = 0; k < count; k++) show(n + k, false); for (let k = 0; k < 4; k++) { show("target_" + k, false); show("sign_" + k); for (let j = 0; j < 4; j++) show(`pad_${k}_${j}`, false); } show("field", false); tower.sent = ["-", "-", "-"]; tower.info = undefined; screens(undefined, "press E at the desk"); lights([150, 170, 255], 1); }; send(); later(1, send, "refresh"); later(3, send, "refresh");      // an input at the moment of the round start can get lost
}
function tick() {
    Instance.SetNextThink(Instance.GetGameTime()); const dt = clamp(Instance.GetGameTime() - now, 0, .1); now = Instance.GetGameTime(); players = [];
    for (const c of Instance.GetAllPlayerControllers()) { const pawn = c?.GetPlayerPawn(); if (pawn?.IsValid() && c.IsConnected()) players.push(personOf(pawn)); }
    safely("waiting", runWaiting); safely("players", () => runPlayers(dt)); safely("order", () => runOrder(dt)); safely("keys", runKeys); safely("awake", runAwake); safely("state", runState); safely("floor", runFloor); safely("towers", runTowers);
}
const wake = () => Instance.SetNextThink(Instance.GetGameTime());
Instance.SetThink(tick); wake(); Instance.OnActivate(() => { wake(); safely("start", () => { settings(); clean(); }); });
Instance.OnRoundStart(() => { wake(); now = Instance.GetGameTime(); safely("round", () => { settings(); clean(); }); });
Instance.OnPlayerReset(({ player }) => { wake(); Instance.QueueAfterThinks(() => safely("spawn", () => { if (!player.IsValid()) return; const p = personOf(player); game.inside.delete(p.slot); p.asked = 0; p.camera = 1; setCamera(p, 0); player.Unglow(); })); });
Instance.OnPlayerDisconnect(({ playerSlot }) => { people.delete(playerSlot); game.inside.delete(playerSlot); });
Instance.OnPlayerKill(({ player }) => { wake(); if (DEBUG) later(3, () => { if (player.IsValid() && !player.IsAlive()) player.Reset(); }, "respawn"); });
Instance.OnPlayerJump(({ player }) => { const p = people.get(player.GetPlayerController()?.GetPlayerSlot()); if (p) jumped(p); });
Instance.OnGrenadeThrow(({ weapon, projectile }) => safely("grenade", () => { const o = game.order, p = people.get(weapon?.GetOwner()?.GetPlayerController()?.GetPlayerSlot()); if (p && o?.grenade && !o.judged && /decoy/.test(projectile.GetClassName())) o.grenade(p, projectile); }));
Instance.OnCustomHudClicked(({ player, layout, buttonId }) => { if (layout !== hud()) return; const p = people.get(player.GetPlayerSlot()); if (p) { p.acted = now; safely("click", () => click(p, buttonId));  } });
// only a short way for tests alone: on servers the chat does not come here, everything is in the menu too
Instance.OnPlayerChat(({ player, text }) => { const pawn = player?.GetPlayerPawn(); if (!pawn) return; if (!DEBUG || text[0] !== "!") return; const [name, ...rest] = text.slice(1).trim().toLowerCase().split(/\s+/); safely("command " + name, () => COMMANDS[name]?.(personOf(pawn), ...rest)); });
Instance.OnScriptReload({ before: () => { for (const p of people.values()) { p.camera = 1; setCamera(p, 0); hud()?.SetInputCaptureEnabled(p.slot, false); } }, after: () => { now = Instance.GetGameTime(); settings(); clean(); } });
