// ---------------------------------------------------------------- aimline.js: dots that show where a LEFT CLICK sends the ball. They use the same formulas as the real shot. CS2 can not show an entity to one player only, so everybody sees them (menu "Aim")
const AIM = { dots: 16, gap: 45, most: 1400 }, mayAim = p => !p.bot && !p.menu && (!running() || playing(p) && still(p)), aimOn = () => options.adv.aim !== "off" && (options.adv.aim !== "line, only alone" || !running() || game.alone);
/** flies o = { at, v } with `step` until it says stop. Gives the way as places */
function fly(o, step, most = AIM.most) { const way = [[...o.at]]; let far = 0; for (let i = 0; i < 1000 && far < most; i++) { const a = o.at, stop = step(o, 1 / 64); far += Math.hypot(...o.at.map((q, k) => q - a[k])); way.push([...o.at]); if (stop) break; } way.far = far; return way; }
const ringOnly = () => options.adv.aim === "only the ring", endName = i => i === 0 && sport !== sports.volleyball ? "ring" : "aimend_" + i;       /* "ring" is the big one. Volleyball needs it for the ball itself */
/* all = the dots of the second ball too, when there is only one */
function drawAim(i, line, all) {
    const n = AIM.dots * (all ? 2 : 1), dot = k => k < AIM.dots ? `aim_${i}_${k}` : `aim_1_${k - AIM.dots}`, set = (name, at) => { const jump = sent["v" + name] !== true; visible(name, !!at); if (at) { slideTo(name, at, jump); paint(name, line.color); } };
    if (!line) { for (let k = 0; k < n; k++) set(dot(k)); return set(endName(i)); } const w = ringOnly() || line.away ? [line.way.at(-1)] : line.way, gap = Math.max(AIM.gap, line.way.far / (n + .5)); let far = 0, k = 0;
    for (let j = 1; j < w.length && k < n; j++) { const a = w[j - 1], b = w[j], d = Math.hypot(...b.map((q, m) => q - a[m])); while (d > 0 && k < n && far + d >= gap * (k + 1)) { const t = (gap * (k + 1) - far) / d; set(dot(k++), b.map((q, m) => Math.max(m === 2 ? 5 : -1e9, a[m] + (q - a[m]) * t))); } far += d; }
    for (; k < n; k++) set(dot(k)); const e = w.at(-1); set(endName(i), [e[0], e[1], Math.max(2, e[2] - (line.r ?? 0))]);
}
function runAim() { const l = aimOn() && (!running() || ["play", "serve"].includes(game.phase)) && sport.aims?.() || []; const one = l[0] && !l[1]; drawAim(0, l[0], one); one ? set1() : drawAim(1, l[1]); }
const set1 = () => visible("aimend_1", false);
const aimColor = p => running() ? TEAM[p.side] : GOLDEN;
