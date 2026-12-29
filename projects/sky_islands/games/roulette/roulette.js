// Roulette: people stand on a wheel, golden needles turn over them. Where a needle stops, somebody pays. Places come from build_roulette.py.
import { Instance, Console, Entities, CSInputs, CSDamageTypes, CSDamageFlags, CustomCameraMode, CSMoveType } from "cs_script/point_script";

const GAME = "roulette", MAP = /*MAPDATA*/{};
const DEBUG = true;             // tab TEST, bots, dead players come back
const O = [0, 0, 0];            // middle of the wheel. The final map moves it
const PLAY = [["mode", "Mode", ["last one", "russian", "wheel of fate", "teams"]], ["lives", "Lives", ["1", "2", "3", "5"], "2"], ["speed", "Time to choose", ["10", "7", "5", "15"]], ["safe", "How many can be safe", ["1", "3", "5", "half"]], ["damage", "Losers: damage", ["none", "25", "50", "deadly"]]];
const ADV = [["needles", "Needles", ["auto", "1", "2", "3"]], ["empty", "Stops on empty fields", ["never", "can happen"]], ["most", "Most on one field", ["no limit", "3", "5"]], ["bullets", "Russian: bullets", ["1", "2", "3"]], ["count", "Countdown", ["4", "6"]]];
const MODS = [["camera", "FROM BEHIND", "everybody sees himself"], ["one", "ALL FOR ONE", "teams: a hit costs everybody in the team a life"]];
/*INCLUDE ../core.js*/
/*INCLUDE ../survive.js*/
Object.assign(game, { stage: "", turn: 0, needles: [] });
const FATES = { hurt: ["- 1 LIFE", [225, 45, 55]], life: ["+ 1 LIFE", [60, 200, 100]], dare: ["DARE", [150, 90, 230]], crown: ["ALL OTHERS - 1", [255, 200, 70]], none: ["NOTHING", [60, 70, 95]] }, DARES = ["ten jumps", "tell a joke", "sing a song", "dance for a minute", "say something nice about a guard", "crouch until the next turn", "be a sheep for a minute", "count to 20 backwards"];
const RED = [190, 34, 42], BLACK = [34, 36, 48], WIDE = 360 / MAP.n, SPIN = 4.6, fate = () => options.play.mode === "wheel of fate", russian = () => options.play.mode === "russian", angleOf = p => (Math.atan2(p.at[1], p.at[0]) * 180 / Math.PI + 360) % 360, fieldOf = p => Math.floor((angleOf(p) + WIDE / 2) / WIDE) % MAP.n, place = (i, r) => { const a = i * WIDE * Math.PI / 180; return [r * Math.cos(a), r * Math.sin(a), 6]; };
const spot = (i, n) => { const r = n <= 12 ? 300 : [340, 230, 140][Math.floor(i / 12)]; return place((i * (n <= 6 ? 2 : 1)) % 12, r); }, count = () => options.adv.needles !== "auto" ? +options.adv.needles : game.size > 14 ? 3 : game.size > 6 ? 2 : 1;
const lifeLost = (p, why) => { effect("spark", 6, add(p.at, [0, 0, 60]), .4); struck(p, why); }, crowd = i => active().filter(p => p.field === i);
function newTurn() {
    game.turn++; for (const p of active()) p.score = game.turn; if (russian()) return trigger(); game.stage = "choose"; game.until = now + +options.play.speed; game.needles = Array.from({ length: count() }, (_, i) => ({ at: game.needles[i]?.at ?? 120 * i }));
    if (fate()) { const l = ["hurt", "hurt", "hurt", "hurt", "hurt", "life", "dare", "crown", ...(game.turn > 8 ? ["hurt", "hurt", "hurt", "hurt"] : ["none", "none", "life", "dare"])]; game.fates = mixed(l); } big(undefined, "CHOOSE A FIELD", `${options.play.speed} seconds`, 1.4);
    for (const p of active()) if (p.bot) { const i = random(0, MAP.n - 1), r = random(130, 380); move(p, [...place(i, r).slice(0, 2), 6]); }
}
/** the fields are closed: everybody stays where he is. First the draw, then the needles turn to it */
function lock() {
    for (const p of active()) p.field = fieldOf(p); const most = +options.adv.most; if (most) for (let i = 0; i < MAP.n; i++) for (const p of mixed(crowd(i)).slice(most)) { const free = mixed([...Array(MAP.n).keys()]).find(k => crowd(k).length < most); if (free === undefined) break; p.field = free; move(p, place(free, 260)); hint(p, "Your field was full", 2); }
    for (const p of active()) p.locked = [...p.at]; const used = [...new Set(active().map(p => p.field))], pool = mixed(options.adv.empty === "never" ? used : [...Array(MAP.n).keys()]); game.stage = "spin"; game.spinAt = now; const mine = game.force !== undefined && game.force.field !== undefined && !game.force.out ? game.force.field : undefined; game.force = undefined;
    game.needles = game.needles.slice(0, Math.max(1, Math.min(game.needles.length, pool.length))).map((q, k) => { const to = !k && mine !== undefined ? mine : pool.filter(i => i !== mine)[k - (mine !== undefined ? 1 : 0)] ?? pool[0], end = to * WIDE + (Math.random() - .5) * WIDE * .7; return { from: q.at, at: q.at, to, turn: 360 * (3 + k) + (((end - q.at) % 360) + 360) % 360, dir: 1 }; }); for (const p of active()) big(p, "STAY", `field ${p.field + 1}`, 1);
}
function pay() {
    game.stage = "show"; const hit = [...new Set(game.needles.map(q => q.to))]; game.hit = hit; sound("bang"); const victims = active().filter(p => hit.includes(p.field)), others = active().filter(p => !hit.includes(p.field));
    if (!fate()) { for (const p of victims) lifeLost(p, `field ${p.field + 1}`); if (!victims.length) big(undefined, "NOBODY", "an empty field", 1.4); }
    else for (const i of hit) { const kind = game.fates[i], l = victims.filter(p => p.field === i); if (kind === "hurt") l.forEach(p => lifeLost(p, "the wheel wants it")); if (kind === "life") for (const p of l) { p.lives = Math.min(9, p.lives + 1); result(p, true, "+ 1 LIFE", "", 1.6); sound("good", p.at); } if (kind === "dare" && l.length) { const d = pick(DARES); big(undefined, "DARE: " + d.toUpperCase(), l.slice(0, 4).map(p => p.name.slice(0, 12)).join(", "), 4); } if (kind === "crown" && l.length) { sound("good"); for (const p of others) if (!p.out) lifeLost(p, `field ${i + 1} has the crown`); } if (kind === "none") l.forEach(p => result(p, true, "NOTHING", "lucky", 1.4)); }
    later(game.turn < 8 ? 2.4 : 1.6, () => { game.hit = undefined; if (game.phase === "run") newTurn(); });
}
// russian: one needle goes from person to person. Click, click, bang
function trigger() { const l = active().sort((a, b) => angleOf(a) - angleOf(b)); if (!l.length) return; game.stage = "russian"; const chambers = mixed([...Array(6).keys()]).slice(0, +options.adv.bullets), first = game.next && l.includes(game.next) ? l.indexOf(game.next) : random(0, l.length - 1); Object.assign(game, { line: l, step: 0, first, chambers, stepAt: now + 1.2, target: l[first] }); for (const p of l) p.locked = [...p.at]; big(undefined, options.adv.bullets === "1" ? "ONE BULLET" : options.adv.bullets + " BULLETS", "six chambers", 1.2); if (game.force && l.includes(game.force)) game.chambers = [((l.indexOf(game.force) - first) % l.length + l.length) % l.length].filter(i => i < 6); game.force = undefined; }
function runRussian() {
    const p = game.target; if (now < game.stepAt) return; const l = game.line, bang = game.chambers.includes(game.step) || game.step > 5; if (p && still(p) && !p.out) { if (bang) { sound("bang"); game.stage = "show"; game.next = l[(l.indexOf(p) + 1) % l.length]; lifeLost(p, "bang"); later(1.8, () => { if (game.phase === "run") newTurn(); }); return; } sound("tick", p.at); result(p, true, "CLICK", `chamber ${game.step + 1} of 6`, .8); game.step++; }
    if (!l.some(q => still(q) && !q.out)) return newTurn(); let i = l.indexOf(p); do i = (i + 1) % l.length; while (!still(l[i]) || l[i].out); game.target = l[i]; game.stepAt = now + Math.max(.55, 1.05 - .1 * game.step);
}
function runWheel(dt) {
    if (game.phase === "run") {
        if (game.stage === "choose") { if (now > game.until) lock(); } else if (game.stage === "spin") { const t = clamp((now - game.spinAt) / SPIN, 0, 1), k = 1 - (1 - t) ** 3; for (const q of game.needles) { const was = Math.floor((q.at + WIDE / 2) / WIDE); q.at = q.from + q.turn * k; if (Math.floor((q.at + WIDE / 2) / WIDE) !== was && q === game.needles[0]) sound("tick", [0, 0, 150]); } if (t >= 1) { for (const q of game.needles) q.at = q.at % 360; pay(); } } else if (game.stage === "russian") { const q = game.needles[0] ??= { at: 0 }; game.needles.length = 1; const d = ((angleOf(game.target) - q.at) % 360 + 540) % 360 - 180; q.at += d * (1 - Math.exp(-9 * dt)); runRussian(); }
        if (game.stage === "spin" || game.stage === "russian") for (const p of active()) if (p.locked && Math.hypot(p.at[0] - p.locked[0], p.at[1] - p.locked[1]) > 34) move(p, p.locked);
    } else if (!running()) game.needles = [{ at: now * 14 % 360 }];
    for (let i = 0; i < 3; i++) { const q = game.needles[i]; visible("needle_" + i, !!q); if (q) glide("needle_" + i, [0, 0, 148 + 9 * i], false, [0, q.at % 360, 0]); }
    for (let i = 0; i < MAP.n; i++) { const kind = running() && fate() ? game.fates?.[i] : undefined; let c = kind ? FATES[kind][1] : i % 2 ? RED : BLACK; if (game.hit?.includes(i) && Math.floor(now * 8) % 2) c = [255, 255, 255]; if (!running()) c = blend(c, [255, 220, 140], .12 + .12 * Math.round(4 * Math.sin(now * 2 + i)) / 4); paint("field_" + i, c); once("f" + i, kind ?? "", () => tell("fate_" + i, "SetMessage", kind ? FATES[kind][0] : "")); }
}
const rules = {
    name: "ROULETTE", first: "find a field", go: "GO", about: () => russian() ? "One bullet, six chambers. The last one wins." : fate() ? "Every field shows what it does. The last one wins." : "Where the needle stops, they lose a life. The last one wins.", places: n => Array.from({ length: n }, (_, i) => spot(i, n)), begin: () => { Object.assign(game, { stage: "", turn: 0, needles: [{ at: 0 }], hit: undefined, next: undefined, fates: undefined, force: undefined }); for (const p of game.list) p.locked = p.field = undefined; }, run: newTurn, close: () => { Object.assign(game, { stage: "", hit: undefined, needles: [], fates: undefined, target: undefined }); },
    report: () => `turn ${game.turn}`, won: p => `${p?.lives ?? 0} lives left`, own: p => game.stage === "choose" ? `field ${fieldOf(p) + 1}, ${Math.max(0, game.until - now).toFixed(0)} s` : game.stage === "spin" ? `field ${(p.field ?? 0) + 1}` : russian() ? game.target === p ? "it points at you" : "wait" : "", pace: () => String(game.turn),
};
const game_ = survive({
    near: p => Math.abs(p.at[0]) < 1200 && Math.abs(p.at[1]) < 1350 && Math.abs(p.at[2]) < 1200,
    help: ["Walk to a field of the wheel and wait there.", "The needles turn. Where one stops, everybody loses a life.", "RUSSIAN: the needle goes from one to the next. Click ... bang.", "WHEEL OF FATE: the signs show what each field does.", "The last one wins.", "To play: walk into the waiting room. The golden desk starts it."],
    reset: () => { forgetSent(); rules.close(); }, tick: { game: runGame, wheel: runWheel, borders: () => runBorders(p => p.at[2] < MAP.low || Math.hypot(p.at[0], p.at[1]) > MAP.r + 70, p => Math.hypot(p.at[0], p.at[1]) < MAP.r + 30 && p.at[2] > -60 && p.at[2] < 140, () => place(random(0, 11), 260)), screens: runScreens },
    tests: { me: p => { game.force = p; hint(p, "In the next turn"); }, now: () => { if (game.stage === "choose") game.until = now; } },
});
run();
