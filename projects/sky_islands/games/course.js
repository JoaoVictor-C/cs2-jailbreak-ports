// ---------------------------------------------------------------- course.js: time, checkpoints, best times, race and podium for bhop and surf. Included after core.js.
// Everybody can always practice. The desk starts a race. The game gives `track` = { where(p, c) -> number of the part he touches (0 = start, n = goal) or -1, fallen(p, c), back(p, c, part), ahead = how many parts may be skipped }
const WHITE = [255, 250, 235], LEVELS = ["easy", "medium", "hard"], game = { phase: "off", list: [], done: [], best: [[], [], []] }, sent = {};
const running = () => game.phase !== "off", playing = p => game.list.includes(p), still = p => p.pawn?.IsValid() && alive(p) && !p.gone, clockText = t => `${Math.floor(t / 60)}:${(t % 60).toFixed(1).padStart(4, "0")}`;
const once = (key, value, action) => { if (sent[key] !== value) { sent[key] = value; action(); } }, forgetSent = () => { for (const k of Object.keys(sent)) delete sent[k]; }, visible = (name, on) => once("v" + name, !!on, () => show(name, !!on)), paint = (name, c) => once("c" + name, c.map(Math.round).join(), () => tint(name, c));
const safeCount = n => clamp(options.play.safe === "half" ? Math.ceil(n / 2) : +options.play.safe, 1, Math.max(1, n - 1)), course = c => MAP.courses[c], lastCheck = p => options.mods.has("noback") ? 0 : Math.max(0, ...course(p.course).checks.filter(i => i <= p.step));
const toStart = (p, i = 0) => { const s = course(p.course).start; p.step = 0; p.began = undefined; p.fly = undefined; move(p, s[i % s.length], course(p.course).yaw); };
function record(p, c, time) { const b = game.best[c], old = b.find(q => q.name === p.name), first = !b.length || time < b[0].time; if (old) old.time = Math.min(old.time, time); else b.push({ name: p.name, time }); b.sort((a, q) => a.time - q.time); b.length = Math.min(b.length, 40); return first; }
function goal(p) {
    const time = now - (p.began ?? now), c = p.course, first = record(p, c, time); p.step = course(c).n; sound("goal", p.at); effect("confetti", 6, add(p.at, [0, 0, 60]), 3);
    if (playing(p) && game.phase === "run") { p.time = Math.min(p.time ?? 1e9, time); if (!game.done.includes(p)) game.done.push(p); result(p, true, options.play.mode === "race" ? `PLACE ${game.done.length}` : clockText(time), first ? "the best time" : clockText(time), 2); if (options.play.mode === "race") { p.home = true; later(1.6, () => { if (playing(p) && still(p)) move(p, MAP.watch[game.done.indexOf(p) % MAP.watch.length], 90); }); return; } }
    else result(p, true, clockText(time), first ? "the best time" : "again?", 2);
    p.home = true; later(1.6, () => { p.home = false; if (still(p) && p.course === c) toStart(p); }, "home" + p.slot);
}
function fell(p) { if (p.home) return; const i = lastCheck(p); sound("hit", p.at); p.falls = (p.falls ?? 0) + 1; if (!i) toStart(p); else { p.step = i; p.fly = undefined; track.back(p, p.course, i); } }
function runCourse() {
    for (const p of players) if (p.alive && near(p)) {
        if (game.phase === "count" && playing(p)) { if (Math.hypot(p.at[0] - p.start[0], p.at[1] - p.start[1]) > 30 || p.at[2] < p.start[2] - 24) move(p, p.start, course(p.course).yaw); continue; }
        if (p.home) continue; const racing = playing(p) && game.phase === "run";
        if (!racing) { const c = MAP.courses.findIndex((_, i) => track.where(p, i) === 0); if (c >= 0 && (running() && c === game.course)) { move(p, pick(MAP.watch), 270); hint(p, "A race runs here, try another course"); continue; } if (c >= 0) { if (p.course !== c) hint(p, `${course(c).name}: go, the clock starts when you leave`); p.course = c; p.step = 0; p.began = now; p.on = true; continue; } }
        if (p.course === undefined || !racing && !p.on) { if (p.at[2] < MAP.low) move(p, pick(MAP.watch), 90); continue; }
        const i = track.where(p, p.course); if (!i) { if (racing && options.play.mode === "race") p.began ??= game.began; else p.began = now; if (racing) p.step = 0; continue; }
        if (i > 0) { if (i > p.step + track.ahead) { hint(p, "No short cuts", 1.5); fell(p); continue; } if (i > p.step) { p.step = i; track.touch?.(p, i); if (course(p.course).checks.includes(i)) { sound("check", p.at); hint(p, "Checkpoint", 1); } if (i >= course(p.course).n) { goal(p); continue; } } else track.touch?.(p, i); }
        if (track.home?.(p)) { p.on = false; p.course = undefined; continue; } if (track.fallen(p, p.course)) fell(p);
    }
}
function start(p) {
    if (running()) return hint(p, "Stop the game first"); const all = lobbyList(), t = all.filter(q => q.team === 2), list = mixed(t.length > 1 ? t : all); if (!list.length) return hint(p, "Nobody is in the waiting room", 4);
    lockLobby(false); forget("party"); const c = LEVELS.indexOf(options.play.course); for (const q of players) if (!list.includes(q) && q.course === c && q.on && q.step >= 0 && !q.bot) { q.on = false; q.course = undefined; if (q.at[1] > MAP.north) move(q, pick(MAP.watch), 90); }
    Object.assign(game, { phase: "count", list, done: [], course: c, size: list.length, alone: list.length === 1 }); const s = course(c).start;
    list.forEach((q, i) => { Object.assign(q, { gone: false, home: false, course: c, step: 0, began: undefined, time: undefined, falls: 0, on: true }); forget("home" + q.slot); q.start = s[i % s.length]; if (q.menu) menu(q, false); card(q, false); move(q, q.start, course(c).yaw); if (options.mods.has("camera") && !q.bot) camera(q, 1); });
    const n = +options.adv.count; for (let i = 0; i < n; i++) later(i + .01, () => { sound("beep"); big(undefined, String(n - i), i ? "" : `${course(c).name}: ${options.play.mode}`, .8); }); later(n, () => { game.phase = "run"; game.began = now; game.end = now + 60 * +options.play.minutes; sound("go"); big(undefined, "GO", "", .8); });
}
const part = p => (p.step ?? 0) / course(game.course).n, order = () => [...(options.play.mode === "race" ? game.done : [...game.done].sort((a, b) => a.time - b.time)), ...game.list.filter(p => !game.done.includes(p)).sort((a, b) => part(b) - part(a))];
function runGame() {
    if (game.phase !== "run") return; for (const p of [...game.list]) if (!still(p)) game.list = game.list.filter(q => q !== p); game.done = game.done.filter(p => game.list.includes(p));
    if (!game.list.length) return close(); const need = game.alone ? 1 : safeCount(game.size); if (now > game.end || options.play.mode === "race" && game.done.length >= Math.min(need, game.list.length)) finish();
}
function finish() {
    const l = order().filter(still), safe = game.alone ? 1 : safeCount(l.length), d = DAMAGES[options.play.damage], best = l[0], text = best?.time ? clockText(best.time) : `${Math.round(100 * part(best))} percent`, alone = game.alone;
    Console.Log(`${MAP.title} ${Object.values(options.play).join(" ")}: ${game.size} players, ${game.done.length} arrived, ${(now - game.began).toFixed(0)} s, winner ${best?.name} ${text}`); close(); toPodium(l, safe); celebrate(best, text);
    if (d && !alone) later(2.5, () => { for (const p of l.slice(safe)) if (still(p)) hurt(p, d); }, "party");
}
function close() { forget("game"); for (const p of game.list) { p.on = p.home = false; p.course = undefined; camera(p, 0); } Object.assign(game, { phase: "off", list: [], done: [] }); track.reset?.(); forgetSent(); lights(WHITE, 1); }
function stop() { if (!running()) return; const l = game.list.filter(still); close(); l.forEach((p, i) => toLobby(p, i)); big(undefined, "STOPPED", "", 1); }
function runScreens() {
    if (now < (game.screenAt ?? 0)) return; game.screenAt = now + .1; const on = game.phase === "run", l = on ? order() : [];
    for (const p of players) if (near(p)) { const own = playing(p), show_ = running() || p.on; css(p, "run", "Off", !show_); if (!show_) continue; const c = own ? game.course : p.on && p.course !== undefined ? p.course : game.course, b = game.best[c]?.[0]; say(p, "hearts", course(c).name); say(p, "left", own && on && p.time === undefined || !own && p.on ? clockText(now - (p.began ?? now)) : own && p.time ? clockText(p.time) : on ? clockText(Math.max(0, game.end - now)) : "ready"); say(p, "own", own && on ? `place ${l.indexOf(p) + 1} of ${l.length}` : p.on ? `part ${p.step ?? 0} of ${course(c).n}` : "you watch"); say(p, "pace", b ? clockText(b.time) : "no time"); }
    const best = LEVELS.map((n, c) => { const b = game.best[c][0]; return `${course(c).name}   ${b ? `${clockText(b.time)}  ${b.name.slice(0, 12)}` : "no time yet"}`; }), lines = running() ? [on ? clockText(Math.max(0, game.end - now)) : MAP.title, `${course(game.course).name}: ${game.done.length} of ${game.size} arrived`, ...l.slice(0, 5).map((p, i) => `${i + 1}  ${p.name.slice(0, 14)}  ${p.time ? clockText(p.time) : Math.round(100 * part(p)) + " %"}`)] : [MAP.title, "best times of this map", ...best, "practice: just go", "race: waiting room and desk"];
    for (let i = 0; i < MAP.lines; i++) once("b" + i, lines[i] ?? "", () => tell("board_" + i, "SetMessage", lines[i] ?? ""));
}
const courseGame = more => ({
    about: () => lobbyNames() + (options.play.mode === "race" ? "The first ones at the goal are safe." : "As often as you want, the best time counts."), start, stop, locked: key => running() && key !== "damage", changed: key => { if (key === "camera" && running()) for (const p of game.list) if (!p.bot) camera(p, options.mods.has("camera") ? 1 : 0); track.reset?.(); },
    abort: () => { for (const p of people.values()) { p.gone = p.on = p.home = false; p.course = undefined; } close(); }, reset: () => { forgetSent(); track.reset?.(); }, spawned: p => { p.on = p.home = false; p.course = undefined; if (playing(p)) game.list = game.list.filter(q => q !== p); }, left: p => { p.gone = true; }, ...more });
