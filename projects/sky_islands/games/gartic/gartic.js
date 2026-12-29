// Gartic: one draws, the others click letters until the word is right. Words in English and Portuguese, everybody chooses his language. Places come from build_gartic.py.
import { Instance, Console, Entities, CSInputs, CSDamageTypes, CSDamageFlags, CustomCameraMode, CSMoveType } from "cs_script/point_script";

const GAME = "gartic", MAP = /*MAPDATA*/{};
const DEBUG = true;             // tab TEST, bots, dead players come back
const O = [0, 0, 0];
const PLAY = [["mode", "Mode", ["normal", "fast", "teams", "vanishing ink"]], ["turns", "How many draw", ["5", "8", "3", "everybody"]], ["words", "Words", ["easy", "hard", "mixed"]], ["safe", "How many are safe", ["1", "3", "5", "half"], "3"], ["damage", "Losers: damage", ["none", "25", "50", "deadly"]]];
const ADV = [["time", "Seconds to draw", ["60", "80", "40"]], ["hint", "First letter as help", ["half time", "never", "at once"]], ["wrong", "Wait after a wrong word", ["1 s", "3 s", "0 s"]], ["lang", "Language at the start", ["PT", "EN"]], ["count", "Countdown", ["3", "5"]]];
const MODS = [["one", "ONE COLOR", "only black ink"], ["shake", "SHAKY HAND", "the pen trembles"]];
/*INCLUDE ../core.js*/
/*INCLUDE words.js*/
const WHITE = [255, 250, 235], game = { phase: "off", list: [], turn: 0, used: new Set() }, sent = {}, running = () => game.phase !== "off", playing = p => game.list.includes(p), still = p => p.pawn?.IsValid() && alive(p) && !p.gone, teams = () => options.play.mode === "teams", present = () => game.list.filter(still), safeCount = n => clamp(options.play.safe === "half" ? Math.ceil(n / 2) : +options.play.safe, 1, Math.max(1, n - 1));
const once = (key, value, action) => { if (sent[key] !== value) { sent[key] = value; action(); } }, paint = (name, c) => once("c" + name, c.map(Math.round).join(), () => tint(name, c)), write = (name, t) => once("t" + name, t, () => tell(name, "SetMessage", t));
// ---- the canvas (the paint room of Undertale): a line = two pieces of the same length, one from each end
const RAD = Math.PI / 180, STEPS = MAP.steps, BRUSH = [1.5, 3.2, 8], MOST = 900, [X0, X1, Z0, Z1] = MAP.sheet, c = { strokes: [], pieces: 0, order: 1, color: 0, size: 1, rubber: false };
function piece(kind, x, y, z, roll, scale, color) { const e = named("make_ink" + kind)[0]?.ForceSpawn(V(x + O[0], y + O[1], z + O[2]), { pitch: 0, yaw: 270, roll })?.[0]; if (!e) return; if (scale !== 1) e.SetModelScale(scale); e.SetColor({ r: color[0], g: color[1], b: color[2] }); return e; }
const erase = e => { if (e?.IsValid()) e.Remove(); }, drop = l => { for (const q of l.parts) if (q) { erase(q.e); c.pieces--; } l.parts = []; };
function wipe() { for (const s of c.strokes) for (const l of s) safely("wipe", () => drop(l)); Object.assign(c, { strokes: [], pieces: 0, order: 1, pen: undefined }); }
function undo() { c.pen = undefined; for (const l of c.strokes.pop() ?? []) drop(l); }
function drawLine(l) {
    const [ax, az] = l.a, [bx, bz] = l.b, long = Math.hypot(bx - ax, bz - az); let kind = 0; while (kind + 1 < STEPS.length && STEPS[kind + 1] * l.r <= long) kind++;
    const roll = Math.atan2(bz - az, bx - ax) / RAD, want = long < l.r * .4 ? [[bx, bz, 0]] : [[ax, az, roll], [bx, bz, roll > 0 ? roll - 180 : roll + 180]], y = MAP.paper - .1 - l.order * .003;
    want.forEach(([x, z, turned], j) => { const old = l.parts[j]; if (old?.kind === kind && old.e.IsValid()) return old.e.Teleport({ position: V(x + O[0], y + O[1], z + O[2]), angles: { pitch: 0, yaw: 270, roll: turned } }); const e = piece(kind, x, y, z, turned, l.r, l.color); if (!e) return; if (old) erase(old.e); else c.pieces++; l.parts[j] = { kind, e }; });
}
const offLine = (p, a, b) => { const v = [b[0] - a[0], b[1] - a[1]], n = v[0] * v[0] + v[1] * v[1], t = n ? clamp(((p[0] - a[0]) * v[0] + (p[1] - a[1]) * v[1]) / n, 0, 1) : 0; return Math.hypot(p[0] - a[0] - v[0] * t, p[1] - a[1] - v[1] * t); };
function penTo(at) {
    const line = a => ({ a, b: a, via: [], parts: [], order: c.order++, color: c.rubber ? [251, 250, 245] : MAP.ink[options.mods.has("one") ? 0 : c.color], r: BRUSH[c.size] * (c.rubber ? 2.4 : 1), at: now });
    if (!c.pen) { c.pen = line(at); c.strokes.push([c.pen]); return drawLine(c.pen); } let l = c.pen; if (Math.hypot(at[0] - l.b[0], at[1] - l.b[1]) < .4) return;
    if (l.via.length > 60 || STEPS.at(-1) * l.r * 2 < Math.hypot(at[0] - l.a[0], at[1] - l.a[1]) || l.via.some(q => offLine(q, l.a, at) > .15 + l.r * .1) || options.play.mode === "vanishing ink" && now > l.at + .5) { l = c.pen = line(l.b); c.strokes.at(-1).push(l); }
    l.via.push(at); l.b = at; drawLine(l);
}
/** where does he aim on the wall of the paper: [x, z] */
function aimWall(p) { const e = p.pawn.GetEyePosition(), a = p.pawn.GetEyeAngles(), y = a.yaw * RAD, x = a.pitch * RAD, d = [Math.cos(x) * Math.cos(y), Math.cos(x) * Math.sin(y), -Math.sin(x)]; if (d[1] < .02) return; const k = (MAP.paper + O[1] - e.y) / d[1]; return k > 0 ? [e.x - O[0] + d[0] * k, e.z - O[2] + d[2] * k] : undefined; }
function runPen() {
    const p = game.artist; if (options.play.mode === "vanishing ink" && running()) { for (const s of c.strokes) for (const l of s) if (l.parts.length && l !== c.pen && now > l.at + 7) drop(l); } if (game.phase !== "draw" || !p || !still(p) || p.menu) { c.pen = undefined; return; }
    const at = aimWall(p), fresh = p.pawn.WasInputJustPressed(CSInputs.USE) || p.pawn.WasInputJustPressed(CSInputs.ATTACK), holds = holdKey(p) || p.pawn.IsInputPressed(CSInputs.ATTACK); if (p.pawn.WasInputJustPressed(CSInputs.ATTACK2)) { undo(); return; } if (!at || !holds && !fresh) { c.pen = undefined; return; }
    if (fresh) { const t = MAP.tools.find(q => Math.abs(at[0] - q[2]) < q[4] + 3 && Math.abs(at[1] - q[3]) < 18); if (t) { sound("click", p.at); const [kind, v] = t; if (kind === "color") { c.color = v; c.rubber = false; } if (kind === "size") c.size = v; if (kind === "rubber") c.rubber = !c.rubber; if (kind === "undo") undo(); if (kind === "clear") wipe(); return; } }
    const r = BRUSH[c.size]; if (at[0] < X0 || at[0] > X1 || at[1] < Z0 || at[1] > Z1) { c.pen = undefined; return; } if (now < (c.next ?? 0)) return; c.next = now + .014; if (c.pieces >= MOST) { c.pen = undefined; hint(p, "The paper is full: undo or clear"); return; } const shake = options.mods.has("shake") ? 5 * Math.sin(now * 31) : 0; penTo([clamp(at[0] + shake, X0 + r, X1 - r), clamp(at[1] + shake, Z0 + r, Z1 - r)]);
}
function runTools() { MAP.tools.forEach(([kind, v], i) => { const on = kind === "color" ? !c.rubber && v === c.color : kind === "size" ? v === c.size : kind === "rubber" && c.rubber, base = kind === "color" ? MAP.ink[v] : [170, 176, 200]; paint("tool_" + i, on && Math.floor(now * 3) % 2 ? kind === "color" ? blend(base, base[0] + base[1] + base[2] > 380 ? [0, 0, 0] : [255, 255, 255], .4) : [255, 215, 90] : base); }); }

// ---- words and letters
const bare = t => t.normalize("NFD").replace(/[^A-Za-z]/g, "").toUpperCase(), mine = p => bare(game.word[p.lang === "EN" ? 0 : 1]), gives = p => options.adv.hint === "at once" || options.adv.hint === "half time" && now > game.end - game.time / 2;
/** 14 letters: the ones of the word and wrong ones, always the same for this player and word */
function deal(p) { const w = mine(p), abc = p.lang === "EN" ? "EEAIOTNSRHLDCUM" : "AAEEOSRINDMUTCL"; p.letters = mixed([...w, ...Array.from({ length: Math.max(0, 14 - w.length) }, () => abc[random(0, abc.length - 1)])]); p.picked = []; showGuess(p); }
function showGuess(p) { const w = mine(p), got = p.picked.map(i => p.letters[i]); say(p, "slots", [...w].map((_, i) => got[i] ?? "_").join(" ")); say(p, "clue_", gives(p) ? `${w.length} letters, starts with ${w[0]}` : `${w.length} letters`); p.letters.forEach((t, i) => { say(p, "lt" + i, t); css(p, "l" + i, "Used", p.picked.includes(i)); }); say(p, "langtext", p.lang === "EN" ? "ENGLISH" : "PORTUGUES"); }
const guesses = p => game.phase === "draw" && playing(p) && p !== game.artist && !p.right && (!teams() || p.side === game.artist.side || game.steal);
function panel(p, on) { on = !!on; if (p.guessing === on) return; p.guessing = on; css(p, "guess", "Off", !on); p.mouse = on || !!p.choosing; cursor(p); if (on) showGuess(p); }
function clicked(p, id) {
    if (p.choosing && /^w[0-2]$/.test(id)) { pickWord(+id[1]); return true; } const l = id.match(/^l(\d+)$/); if (!l && !["back", "lang", "hide"].includes(id)) return /^w[0-2]$/.test(id); if (!guesses(p) || !p.guessing) return true;
    if (id === "hide") { p.hidden = true; panel(p, false); hint(p, "R: letters again", 2); return true; } if (id === "lang") { p.lang = p.lang === "EN" ? "PT" : "EN"; deal(p); return true; } if (id === "back") { p.picked.pop(); showGuess(p); return true; } if (now < (p.waits ?? 0)) return true;
    const i = +l[1], w = mine(p); if (p.picked.includes(i) || p.picked.length >= w.length) return true; p.picked.push(i); sound("letter", p.at); showGuess(p); if (p.picked.length < w.length) return true;
    if (p.picked.map(k => p.letters[k]).join("") === w) right(p); else { p.waits = now + parseInt(options.adv.wrong); css(p, "guess", "Wrong", true); sound("bad", p.at); later(Math.max(.4, parseInt(options.adv.wrong)), () => { css(p, "guess", "Wrong", false); if (guesses(p)) { p.picked = []; showGuess(p); } }, "turn"); } return true;
}
function right(p) { p.right = true; panel(p, false); const n = ++game.found, pts = Math.max(3, 11 - n) + (now < game.end - game.time * .7 ? 2 : 0); p.points += pts; game.artist.points += n === 1 ? 6 : 2; result(p, true, `+ ${pts}`, game.word.join(" / "), 2); sound("good", p.at); hint(game.artist, `${p.name.slice(0, 14)} knows it`, 2); }

// ---- turns
const seat = (p, i) => { const s = MAP.seats[i % MAP.seats.length]; p.seat = s; move(p, s, 90); };
function newTurn() {
    forget("turn"); const l = present(); if (!l.length || game.turn >= game.turns || !game.order.some(still)) return finish(); let p; if (game.force && still(game.force)) { p = game.force; game.order = game.order.filter(q => q !== p); } else do p = game.order.shift(); while (p && !still(p)); game.force = undefined; if (!p) return finish(); game.turn++;
    wipe(); Object.assign(c, { color: 0, size: 1, rubber: false }); if (game.artist && still(game.artist) && game.artist !== p) seat(game.artist, game.list.indexOf(game.artist)); const pool = options.play.words === "easy" ? EASY : options.play.words === "hard" ? HARD : [...EASY, ...HARD]; if (game.used.size > pool.length - 6) game.used.clear(); const words = mixed(pool.filter(w => !game.used.has(w[0]))).slice(0, 3); words.forEach(w => game.used.add(w[0]));
    Object.assign(game, { phase: "choose", artist: p, words, word: undefined, found: 0, end: now + 10, last: "" }); for (const q of l) { q.right = q.hidden = false; panel(q, false); } move(p, [0, 130, 4], 90); if (p.bot) return later(1, () => pickWord(0), "turn"); words.forEach((w, i) => say(p, "wt" + i, [...new Set(w)].join(" / "))); p.choosing = true; css(p, "words", "Off", false); p.mouse = true; if (p.menu) menu(p, false); cursor(p);
}
function closeWords(p) { if (!p?.choosing) return; p.choosing = false; css(p, "words", "Off"); p.mouse = !!p.guessing; cursor(p); }
function pickWord(i) { if (game.phase !== "choose") return; closeWords(game.artist); game.time = options.play.mode === "fast" ? 30 : +options.adv.time; Object.assign(game, { word: game.words[i], phase: "draw", end: now + game.time, helped: false }); sound("go"); hint(game.artist, `Draw: ${[...new Set(game.word)].join(" / ")}`, 5); for (const p of present()) if (p !== game.artist) deal(p); }
function endTurn(why) { game.phase = "show"; closeWords(game.artist); for (const p of game.list) panel(p, false); c.pen = undefined; const t = game.word ? [...new Set(game.word)].join(" / ") : ""; if (t) big(undefined, t.toUpperCase(), why, 3); Console.Log(`GARTIC turn ${game.turn}: ${game.artist?.name}, ${t}, ${game.found} knew it`); later(4, newTurn, "turn"); }
function runGame() {
    if (!running() || game.phase === "count") return; for (const p of game.list) if (!still(p) && (p.guessing || p.choosing)) { p.guessing = p.choosing = p.mouse = false; css(p, "guess", "Off"); css(p, "words", "Off"); if (p.pawn?.IsValid()) cursor(p); } if (!present().length) return close(); game.list = present(); const a = game.artist;
    if (game.phase === "choose") { if (!still(a)) return endTurn("the painter left"); if (now > game.end) pickWord(random(0, 2)); } else if (game.phase === "draw") {
        const g = present().filter(guesses); if (!still(a)) return endTurn("the painter left"); if (!g.length && present().length > 1) return endTurn("everybody knew it"); if (now > game.end) return endTurn(game.found ? `${game.found} knew it` : "nobody knew it"); if (!game.helped && gives()) { game.helped = true; g.forEach(showGuess); }
        for (const p of g) { if (p.bot) { if (Math.random() < .0006) right(p); continue; } if (p.pawn.WasInputJustPressed(CSInputs.RELOAD)) p.hidden = false; panel(p, !p.menu && !p.hidden); }
    }
    if (still(a) && ["choose", "draw"].includes(game.phase) && (Math.abs(a.at[0]) > 330 || a.at[1] < 40 || a.at[1] > MAP.paper - 6)) move(a, [0, 130, 4], 90);
}
function runBorders() { for (const p of players) if (p.alive && p.at[2] < MAP.low) { if (playing(p) && p.seat) move(p, p.seat, 90); else move(p, pick(MAP.watch), 90); } }
function start(p) {
    if (running()) return hint(p, "Stop the game first"); const all = lobbyList(), t = all.filter(q => q.team === 2), list = mixed(t.length > 1 ? t : all); if (!list.length) return hint(p, "Nobody is in the waiting room", 4); lockLobby(false); forget("party"); const n = options.play.turns === "everybody" ? list.length : Math.min(list.length, +options.play.turns); Object.assign(game, { phase: "count", list, order: mixed(list), turn: 0, turns: teams() ? n + n % 2 : n, size: list.length, artist: undefined, began: now });
    if (teams()) { const a = list.filter((_, i) => !(i % 2)), b = list.filter((_, i) => i % 2); game.order = a.flatMap((q, i) => b[i] ? [q, b[i]] : [q]); } list.forEach((q, i) => { Object.assign(q, { points: 0, gone: false, right: false, guessing: false, choosing: false, hidden: false, side: i % 2 }); q.lang ??= options.adv.lang; if (q.menu) menu(q, false); card(q, false); seat(q, i); if (teams()) big(q, i % 2 ? "BLUE TEAM" : "RED TEAM", "", 2); });
    const s = +options.adv.count; for (let i = 0; i < s; i++) later(i + .01, () => { sound("beep"); }); later(s, newTurn);
}
const teamPoints = s => game.list.filter(p => p.side === s).reduce((a, p) => a + p.points, 0), order = () => present().sort((a, b) => (teams() ? teamPoints(b.side) - teamPoints(a.side) || a.side - b.side : 0) || b.points - a.points);
function finish() { const l = order(), side = teams() ? l[0]?.side : undefined, safe = l.length < 2 ? 1 : teams() ? l.filter(p => p.side === side).length : safeCount(l.length), d = DAMAGES[options.play.damage], text = l[0] ? `${l[0].points} points` : ""; Console.Log(`GARTIC ${Object.values(options.play).join(" ")}: ${game.size} players, ${game.turn} turns, ${(now - game.began).toFixed(0)} s, winner ${l[0]?.name} ${text}`); close(); if (!l.length) return; toPodium(l, safe); celebrate(l[0], teams() ? `${side ? "BLUE" : "RED"} TEAM WINS` : text); if (d && l.length > 1) later(2.5, () => { for (const p of l.slice(safe)) if (still(p)) hurt(p, d); }, "party"); }
function close() { forget("game"); forget("turn"); for (const p of game.list) { closeWords(p); panel(p, false); p.mouse = false; if (p.pawn?.IsValid()) cursor(p); css(p, "bar", "Off"); } Object.assign(game, { phase: "off", list: [], artist: undefined, word: undefined, force: undefined }); wipe(); lights(WHITE, 1); }
function stop() { if (!running()) return; const l = present(); close(); l.forEach((p, i) => toLobby(p, i)); big(undefined, "STOPPED", "", 1); }
function runScreens() {
    if (now < (game.screenAt ?? 0)) return; game.screenAt = now + .1; const on = ["choose", "draw", "show"].includes(game.phase), a = game.artist, word_ = game.word ? [...new Set(game.word)].join(" / ") : "", line = !on ? "" : game.phase === "choose" ? `${a.name.slice(0, 14)} picks a word` : game.phase === "draw" ? `${a.name.slice(0, 14)} draws` : word_;
    for (const p of players) if (near(p)) { css(p, "bar", "Off", !on); if (!on) continue; say(p, "clock", game.phase === "show" ? " " : String(Math.max(0, Math.ceil(game.end - now)))); say(p, "info", p === a && game.phase === "draw" ? `Draw: ${word_}` : playing(p) && p.right && game.phase === "draw" ? `right! ${word_}` : line); say(p, "points", playing(p) ? `${p.points} points` : ""); }
    write("clue", on ? line : "GARTIC"); const l = running() ? order().slice(0, 5) : [], lines = running() ? ["GARTIC", `drawing ${game.turn} of ${game.turns}`, ...(teams() ? [`RED ${teamPoints(0)}   BLUE ${teamPoints(1)}`] : []), ...l.map((p, i) => `${i + 1}  ${p.name.slice(0, 14)}  ${p.points}`)] : ["GARTIC", "walk into the waiting room", "press E at the golden desk"]; for (let i = 0; i < MAP.lines; i++) write("board_" + i, lines[i] ?? "");
}
const game_ = {
    near: p => Math.abs(p.at[0]) < 1200 && Math.abs(p.at[1]) < 1400 && Math.abs(p.at[2]) < 1200, about: () => lobbyNames() + (teams() ? "Only your own team can guess your picture." : "Guess fast: the first one gets the most points."), clicked,
    help: ["One draws, the others click letters until the word is right.", "Draw: hold LEFT CLICK or E. Colors and sizes are on the wall.", "RIGHT CLICK takes back the last line.", "PT or EN: choose your language in the letters.", "R: letters away or back. Fast guesses give more points.", "To play: walk into the waiting room. The golden desk starts it."],
    start, stop, locked: key => running() && ["mode", "turns", "words", "time"].includes(key), changed: () => {}, abort: () => { for (const p of people.values()) p.gone = p.mouse = false; close(); }, reset: () => { for (const k of Object.keys(sent)) delete sent[k]; }, left: p => { p.gone = true; }, spawned: p => { if (playing(p)) { game.list = game.list.filter(q => q !== p); closeWords(p); panel(p, false); if (game.artist === p) endTurn("the painter left"); } },
    tick: { game: runGame, pen: runPen, tools: runTools, borders: runBorders, screens: runScreens },
    tests: { me: p => { game.force = p; hint(p, "You draw next"); }, next: () => { if (["draw", "choose"].includes(game.phase)) game.end = now; } },
};
run();
