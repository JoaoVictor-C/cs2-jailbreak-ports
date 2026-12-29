// Surf: three courses of ramps, one piece each, with air between them. Practice at any time, race from the desk. Places come from build_surf.py and ride.py.
import { Instance, Console, Entities, CSInputs, CSDamageTypes, CSDamageFlags, CustomCameraMode, CSMoveType } from "cs_script/point_script";

const GAME = "surf", MAP = /*MAPDATA*/{};
const DEBUG = true;             // tab TEST, bots, dead players come back
const O = [0, 0, 0];
const PLAY = [["mode", "Mode", ["race", "best time"]], ["course", "Course", ["easy", "medium", "hard"]], ["minutes", "Minutes", ["2", "3", "5", "8"], "3"], ["safe", "How many are safe", ["1", "3", "5", "half"]], ["damage", "Losers: damage", ["none", "25", "50", "deadly"]]];
const ADV = [["wait", "Wait after a fall", ["0.6", "1", "0.3"]], ["count", "Countdown", ["3", "5"]]];
const MODS = [["noback", "NO CHECKPOINTS", "a fall starts from the beginning"], ["camera", "FROM BEHIND", "everybody sees himself"]];
/*INCLUDE ../core.js*/
/*INCLUDE ../course.js*/
/** a place seen from a ramp: along, sideways from the ridge, how high over the slope */
function local(p, [x, y, z, yaw, , L, grade, W, H]) { const c = Math.cos(yaw), s = Math.sin(yaw), dx = p.at[0] - x, dy = p.at[1] - y, a = dx * c + dy * s, u = dy * c - dx * s; return [a, u, p.at[2] - (z - grade * a - H * Math.abs(u) / W)]; }
const track = {
    ahead: 2, where(p, c) {
        const q = course(c), [gx, gy, gz, r] = q.goal; if (Math.abs(p.at[2]) < 12 && p.at[1] > -334 && p.at[1] < -180 && Math.abs(p.at[0] - q.sx) < 92 && grounded(p)) return 0; if (Math.hypot(p.at[0] - gx, p.at[1] - gy) < r + 20 && Math.abs(p.at[2] - gz) < 30) return q.n;
        const from = p.course === c ? Math.max(0, (p.step ?? 1) - 1) : 0; for (let i = from; i < Math.min(q.ramps.length, from + 4); i++) { const m = q.ramps[i], [a, u, over] = local(p, m); if (a > -16 && a < m[5] + 16 && Math.abs(u) < m[7] + 16 && over > -30 && over < 46) return i + 1; } return -1;
    },
    fallen(p, c) { const q = course(c), s = p.step ?? 0, m = q.ramps[Math.min(s, q.ramps.length - 1)], low = s >= q.ramps.length ? q.goal[2] - 200 : m[2] - Math.max(0, m[6]) * m[5] - m[8] - 200; return p.at[2] < low; },
    back(p, c, i) { const b = course(c).back[i]; if (!b) return toStart(p); p.held = { until: now + +options.adv.wait, b }; hold(p); }, home: p => grounded(p) && p.at[1] < MAP.north - 20 && p.at[2] > -20 && !playing(p),
};
const hold = p => { const [x, y, z] = p.held.b; p.pawn.Teleport({ position: V(...add(O, [x, y, z])), velocity: V(0, 0, 0), angles: { pitch: 5, yaw: p.held.b[6], roll: 0 } }); p.at = [x, y, z]; };
/** after a fall: he hangs in the air for a moment before his ramp, then he gets the speed that belongs there */
function runHeld() { for (const p of players) if (p.held) { if (!p.alive || p.course === undefined) { p.held = undefined; continue; } if (now < p.held.until) hold(p); else { const [x, y, z, vx, vy, vz] = p.held.b; p.held = undefined; p.pawn.Teleport({ position: V(...add(O, [x, y, z])), velocity: V(vx, vy, vz) }); } } }
const game_ = courseGame({
    near: p => p.at[2] > -9000 && Math.abs(p.at[0]) < 15000 && Math.abs(p.at[1]) < 15000,
    help: ["Three courses: EASY left, MEDIUM in the middle, HARD right.", "On a ramp: hold A or D towards the ramp, never W.", "In the air: turn the mouse, look at the next ramp.", "After a fall you go on in front of a ramp, with speed.", "The best times stand on the board.", "Race: walk into the waiting room. The golden desk starts it."],
    tick: { held: runHeld, game: runGame, course: runCourse, look: () => { for (let c = 0; c < 3; c++) paint("start_" + c, [[70, 220, 170], [255, 200, 90], [190, 130, 255]][c]); }, screens: runScreens },
    tests: { next: p => { if (p.course === undefined) return hint(p, "Stand on a start first"); const i = course(p.course).checks.find(k => k > (p.step ?? 0)); if (!i) return; p.step = i; track.back(p, p.course, i); }, goal: p => { if (p.course === undefined) return hint(p, "Stand on a start first"); const q = course(p.course); p.step = q.n - 1; move(p, add(q.goal.slice(0, 3), [0, 0, 260])); } },
});
run();
