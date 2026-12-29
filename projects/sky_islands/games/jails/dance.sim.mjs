// random rounds (60, or: node dance.sim.mjs 200) of the dance alone, looked at 64 times a second: nothing touches, no jumps, all come to their docks.   node dance.sim.mjs   (after build_jails.py --script)
import fs from "node:fs";
const DIR = process.env.GAMES_OUT ?? "C:/Program Files (x86)/Steam/steamapps/common/Counter-Strike Global Offensive/content/csgo_addons/jail_sky_games", MAP = JSON.parse(fs.readFileSync(`${DIR}/maps/scripts/jails.js`, "utf8").match(/MAP = (\{.*\});/)[1]);
const D = new Function(fs.readFileSync(new URL("dance.js", import.meta.url), "utf8") + "\nreturn { danceRound, danceAt, danceClear, DANCE };")(), T = MAP.jails.map(j => ({ dock: j.dock, face: j.s > 0 ? 0 : 180, box: j.box })), still = { box: [[-440, -MAP.end, -40], [440, MAP.end, 280]] };
const N = +(process.argv[2] ?? 60); let bad = 0, none = 0, slow = 0, speed = 0, far = 0; const long = [];
for (let i = 0; i < N; i++) {
    const a = performance.now(), p = D.danceRound(T, Math.random, still); slow = Math.max(slow, performance.now() - a); if (!p) { none++; continue; } long.push(p.long); const t = D.danceClear(T, p, 0, 1 / 64); if (t >= 0) { bad++; console.log("touch at", t); }
    T.forEach((o, j) => { let l; for (let s = 0; s <= p.long; s += 1 / 64) { const q = D.danceAt(o, p[j], s); if (l) speed = Math.max(speed, Math.hypot(...q.at.map((x, m) => x - l.at[m])) * 64); l = q; far = Math.max(far, ...q.at.map(Math.abs)); } if (!l.done && !D.danceAt(o, p[j], p.long + .01).done) bad++; });
}
console.log(`${N} rounds: ${none} without a plan, ${bad} bad, planning at most ${slow.toFixed(0)} ms, fastest ${speed.toFixed(0)} units/s, farthest ${far.toFixed(0)}, natural length ${Math.min(...long).toFixed(0)} to ${Math.max(...long).toFixed(0)} s`); process.exit(none || bad ? 1 : 0);
