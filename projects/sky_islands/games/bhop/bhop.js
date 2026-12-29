// Bhop: three courses out over the clouds and back. Practice at any time, race from the desk. Places come from build_bhop.py.
import { Instance, Console, Entities, CSInputs, CSDamageTypes, CSDamageFlags, CustomCameraMode, CSMoveType } from "cs_script/point_script";

const GAME = "bhop", MAP = /*MAPDATA*/{};
const DEBUG = true;             // tab TEST, bots, dead players come back
const O = [0, 0, 0];
const PLAY = [["mode", "Mode", ["race", "best time"]], ["course", "Course", ["easy", "medium", "hard"]], ["minutes", "Minutes", ["1", "2", "3", "5"], "2"], ["safe", "How many are safe", ["1", "3", "5", "half"]], ["damage", "Losers: damage", ["none", "25", "50", "deadly"]]];
const ADV = [["hop", "Hold jump = hop", ["not on hard", "always", "never"]], ["fall", "Blocks fall", ["on hard", "always", "never"]], ["count", "Countdown", ["3", "5"]]];
const MODS = [["noback", "NO CHECKPOINTS", "a fall starts from the beginning"], ["moon", "MOON", "everybody jumps high and lands late"], ["camera", "FROM BEHIND", "everybody sees himself"]];
/*INCLUDE ../core.js*/
/*INCLUDE ../course.js*/
Object.assign(SETTINGS, { sv_staminajumpcost: 0, sv_staminalandcost: 0 });
const broken = new Map(), lit = new Map(), falls = c => options.adv.fall === "always" || options.adv.fall === "on hard" && c === 2, hops = c => options.adv.hop === "always" || options.adv.hop === "not on hard" && c !== 2;
const track = {
    ahead: 2, where(p, c) { if (!grounded(p) && p.pawn.GetAbsVelocity().z < 250) return -1;       /* a perfect hop: up again in the same tick */ return course(c).parts.findIndex(([x, y, z, hx, hy]) => Math.abs(p.at[0] - x) < hx + 17 && Math.abs(p.at[1] - y) < hy + 17 && Math.abs(p.at[2] - z) < 14); },
    fallen: p => p.at[2] < MAP.low, back(p, c, i) { const [x, y, z] = course(c).parts[i], n = course(c).parts[i + 1]; move(p, [x, y, z + 4], Math.atan2(n[1] - y, n[0] - x) * 180 / Math.PI); },
    home: p => grounded(p) && p.at[1] < MAP.north - 20 && !playing(p),
    touch(p, i) { const c = p.course, k = `${c}_${i}`, [, , , hx] = course(c).parts[i]; if (!lit.has(k)) sound("step", p.at); lit.set(k, now + .7); if (falls(c) && hx < 80 && i < course(c).n && !broken.has(k)) broken.set(k, now + .35); },
    reset() { broken.clear(); lit.clear(); },
};
/** a block that somebody touched shines, on hard it falls for 1.5 seconds */
function runBlocks() { MAP.courses.forEach((q, c) => q.parts.forEach((b, i) => { const k = `${c}_${i}`, t = broken.get(k), gone = t !== undefined && now > t; if (t !== undefined && now > t + 1.5) broken.delete(k); const pad = !i || i === q.n; if (!pad) visible("block_" + k, !gone); visible("lamp_" + k, !gone); paint("lamp_" + k, (lit.get(k) ?? 0) > now ? [255, 255, 255] : blend(MAP.tint[c], [20, 20, 30], .35)); })); }
const game_ = courseGame({
    near: p => Math.abs(p.at[0]) < 1200 && p.at[1] > -1300 && p.at[1] < MAP.far + 400 && Math.abs(p.at[2]) < 1200,
    help: ["Three courses: EASY left, MEDIUM in the middle, HARD right.", "Hold jump: you hop by yourself (not on HARD).", "Look where you want to go, A and D steer in the air.", "On HARD the blocks fall behind you.", "Out and back again. The best time stands on the board.", "Race: walk into the waiting room. The golden desk starts it."],
    tick: { game: runGame, course: runCourse, hop: dt => { for (const p of players) if (p.alive && near(p) && p.course !== undefined && (p.on || playing(p)) && !p.bot && game.phase !== "count") { hop(p, hops(p.course), 420); if (options.mods.has("moon")) moon(p, dt); } }, blocks: runBlocks, screens: runScreens },
    tests: { next: p => { if (p.course === undefined) return hint(p, "Stand on a start first"); const i = Math.min(course(p.course).n - 1, (p.step ?? 0) + 1); p.step = i; track.back(p, p.course, i); }, goal: p => { if (p.course === undefined) return hint(p, "Stand on a start first"); const i = course(p.course).n - 1; p.step = i; track.back(p, p.course, i); } },
});
run();
