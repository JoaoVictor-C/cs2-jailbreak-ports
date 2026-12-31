import { maker, rect, ngon, rad } from './build.js';
export default function () {
  const outline = [[-2960, 250], [-2920, 1250], [-2380, 1830], [-1500, 2060], [-760, 2400], [500, 2470], [1330, 2330], [1950, 1950], [2700, 1600], [2950, 700], [2900, -420], [2450, -900], [2000, -1600], [1150, -2150], [250, -2440], [-800, -2400], [-1500, -2080], [-2450, -1650], [-2930, -760]];
  const B = maker({ id: 'under_feathers', title: 'Under Feathers', seed: 41, deep: -900, ruin: .12, outline, air: { fog: '#8b8f98', top: '#d6d9e0', near: 900, far: 8000, sun: '#fff0d8', from: [-2500, 1500, 4300], exposure: 1.02, up: '#c4ccdc', down: '#6d6459' }, colors: { dust: '#d5d1c8', trench: '#6d5f50', pave: '#75685a', house0: '#7d4a3a', house1: '#4f5f66', house2: '#8b6a3f', house3: '#5d6a4e', roof0: '#46302a', roof1: '#33424a', roof2: '#5b4531', white0: '#7f9a86', mazefloor: '#a08f76', mazefloor2: '#8d7c65', mazewall: '#6d5436', stone: '#8a8277', dome: '#a8957c' },
    idea: 'A town that was buried slowly. The feathers of the angels fell for three hundred years like snow, up to the roofs. The last people dug their streets free again, so the crowd walks in deep trenches and the guards walk on top of the drift.' });
  const { D, R } = B, T = 224;
  const floor = B.ground('On the drift', B.rough(outline, 24, 200), T, 'dust');
  // ---- games: all guard levels are exactly the height of the drift
  const cas = B.game('casino', -1915, 330, 0, 82, { name: 'Casino', pad: 250, place: 'the bath house, dug out from the inside, daylight falls through the broken domes', spot: 60 });
  const gar = B.game('gartic', 330, 1610, 48, 85, { name: 'Gartic', pad: 220, place: 'the theatre: the canvas is its stage curtain, the guards stand in the balcony' });
  const maz = B.game('maze', 1850, 440, -16, 74, { name: 'Maze', pad: 200, place: 'the dig: string squares of the people who searched for the old town. The walls come up out of the ground' });
  const rou = B.game('roulette', -40, -1660, -64, 7, { name: 'Roulette', place: 'the grain silo: a round pit, the floor turned to empty the grain' });
  const pit = (G, m, z) => B.carve(B.rough(rect(G.x, G.y, G.L + m * 2, G.W + m * 2, G.rot), 26, 220), z, 2000, { only: s => s.t === 'ground', fm: 'trench' });
  pit(cas, 150, 0); pit(gar, 150, 48); pit(maz, 130, -16); B.carve(B.rough(ngon(rou.x, rou.y, 650, 13, .06, R), 24, 150), -64, 2000, { only: s => s.t === 'ground', fm: 'trench' });
  D.areas.push({ name: 'Bath yard', outline: rect(cas.x, cas.y, 1980, 1740, 82).map(p => p.map(Math.round)), z: 0 }, { name: 'Theatre yard', outline: rect(gar.x, gar.y, 1540, 1320, 85).map(p => p.map(Math.round)), z: 48 }, { name: 'The dig', outline: rect(maz.x, maz.y, 1668, 1668, 74).map(p => p.map(Math.round)), z: -16 }, { name: 'Silo pit', outline: ngon(rou.x, rou.y, 650, 13).map(p => p.map(Math.round)), z: -64 });
  // ---- square and the pit of the statue
  const X = -60, Y = 430, sq = B.rough([[-470, -480], [-160, -720], [420, -690], [760, -420], [720, -20], [480, 200], [-520, 140]], 26, 160); B.carve(sq, 0, 2000, { only: s => s.t === 'ground', fm: 'pave' }); B.keepOut(sq); D.areas.push({ name: 'Diggers square', outline: sq.map(p => p.map(Math.round)), z: 0 });
  const sp = B.rough(ngon(X, Y, 520, 12, .05, R), 18, 160); B.carve(sp, 0, 2000, { only: s => s.t === 'ground', fm: 'trench' }); B.keepOut(sp); D.areas.push({ name: 'Feet of the Founder', outline: sp.map(p => p.map(Math.round)), z: 0 });
  D.spots.square = [180, -330, 0];
  // ---- streets, dug out. The name of a street belongs to the kind of its width
  const street = (name, kind, pts, w) => { B.path(name, kind, pts, Math.round(w * .84)); B.dig(pts, w); };
  street('Bath street', 'main', [[-360, -330, 0], [-760, -250, 0], [-1080, -60, 0], [-1240, 60, 0]], 400);
  street('Curtain street', 'main', [[330, 640, 0], [520, 830, 0], [470, 1000, 48], [380, 1120, 48]], 380);
  street('String street', 'main', [[640, -160, 0], [860, -70, 0], [960, 60, 0], [1040, 200, -16]], 390);
  street('Grain street', 'main', [[170, -620, 0], [240, -860, 0], [130, -1060, -64], [90, -1150, -64]], 380);
  street('Soap alley', 'side', [[-1890, 1290, 0], [-1450, 1560, 0], [-960, 1500, 0], [-640, 1620, 48], [-330, 1700, 48]], 250);
  street('Lamp alley', 'side', [[980, 1690, 48], [1230, 1560, 48], [1560, 1520, 0], [1790, 1250, -16]], 250);
  street('Cart alley', 'side', [[1760, -420, -16], [1620, -740, -16], [1240, -1010, -64], [860, -1390, -64], [520, -1510, -64]], 250);
  street('Low alley', 'side', [[-630, -1700, -64], [-1010, -1520, -64], [-1430, -1430, -64], [-1700, -1130, 0], [-1800, -640, 0]], 250);
  street('Rope alley', 'side', [[-740, -330, 0], [-900, -760, 0], [-840, -1130, -64], [-950, -1460, -64]], 220);
  street('Nail alley', 'side', [[960, 0, 0], [1180, -420, 0], [1230, -700, 0], [1290, -960, -64]], 220);
  street('Bird alley', 'side', [[-440, 640, 0], [-760, 860, 0], [-860, 1180, 0], [-1000, 1480, 0]], 220);
  // landing place of the fallers: a deep soft heap
  const PX = 960, PY = 770; const lp = B.rough(ngon(PX, PY, 270, 12, .1, R), 20, 130); B.carve(lp, 0, 2000, { only: s => s.t === 'ground', fm: 'trench' }); B.keepOut(lp); D.areas.push({ name: 'The soft heap', outline: lp.map(p => p.map(Math.round)), z: 0 });
  street('Heap way west', 'side', [[530, 800, 0], [740, 770, 0]], 200); street('Heap way north', 'side', [[1030, 960, 0], [1190, 1170, 0], [1250, 1400, 48], [1250, 1540, 48]], 200);
  for (let i = 0; i < 4; i++) B.solid(ngon(PX + 20, PY + 10, 205 - i * 46, 13, .1, R), -10, 14 + i * 14, 'dust', { t: 'rock' });
  B.connection('The Well of the Thirteenth', 'way down only', [[PX, PY, 56], [PX, PY, 2000]], { down: true, size: [600, 600, 60], note: 'Feathers fall out of the well all the time and make a soft heap below it. Jump in and you land in the heap, alive. Two ways lead out of it.' }); D.spots.landing = [PX, PY]; D.deco.push({ k: 'fall', p: [PX, PY, 40], h: 1960, r: 70, c: '#ffffff' }); D.keep.push({ p: ngon(PX, PY, 330, 12) });

  cas.hall(400, 'stone', [['s', -60, 320, 0, 190], ['s', 520, 190], ['n', -300, 200], ['e', 260, 240], ['w', -200, 260], ['e', -170, 170, 224, 360], ['w', -170, 170, 224, 360], ...[-560, 250].map(u => ['s', u, 150, 100, 200]), ...[200, 520].map(u => ['n', u, 150, 100, 200])], { ruin: .12, beams: 0 });
  gar.hall(400, 'brick', [['w', 0, 380, 0, 150], ['w', 300, 130, 176, 330], ['w', -300, 130, 176, 330], ['n', -200, 220], ['s', -160, 220], ['s', -540, 150, 176, 320], ['n', -540, 150, 176, 320], ['s', 250, 120, 60, 260]], { sides: 'nsew', ruin: .2, beams: 5 });
  // broken domes over the bath
  for (const [u, v, r, k] of [[-430, -330, 360, 5], [330, 330, 350, 5], [470, -400, 260, 4], [-480, 420, 240, 4]]) { const [x, y] = cas.p(u, v), gap = R() * 6; for (let i = 0; i < k; i++) { const r0 = r * Math.cos(i / (k + .6) * 1.5), r1 = r0 - 26, seg = 14; for (let q = 0; q < seg; q++) { if (((q + gap | 0) % seg) < i + 2) continue; const a = q / seg * 6.2832, b = (q + 1) / seg * 6.2832, P = (w, t) => [x + Math.cos(t) * w, y + Math.sin(t) * w]; B.solid([P(r1 - 30, a), P(r0, a), P(r0, b), P(r1 - 30, b)], 392 + i * 30, 392 + i * 30 + 32, 'dome', { t: 'roof' }); } } }
  // columns in the bath
  for (const u of [-690, -230, 230, 690]) for (const v of [-170 + 0, 170]) { const [x, y] = cas.p(u, v < 0 ? -80 : 160); B.cyl(x, y, 0, 24, v < 0 ? 200 : 392, 'stone', { t: 'game' }); }

  // ---- landmark: the Founder, a statue buried up to the knees, one arm holds a lamp to the sky
  const blob = (z, a, b, dx = 0, dy = 0, h = 40, m = 'white0', rot = 0) => { const c = Math.cos(rad(rot)), s = Math.sin(rad(rot)); return B.solid(Array.from({ length: 16 }, (_, i) => { const t = i / 16 * 6.2832, u = Math.cos(t) * a, v = Math.sin(t) * b; return [X + dx + u * c - v * s, Y + dy + u * s + v * c]; }), z, z + h, m, { t: 'tower' }); };
  for (let z = -20; z < 560; z += 40) { const k = z / 560; blob(z, 250 - 62 * k + Math.sin(z / 47) * 5, 225 - 78 * k); }
  for (let z = 540; z < 780; z += 40) { const k = (z - 540) / 240; blob(z, 186 + 60 * Math.sin(k * 2.4), 146 + 14 * Math.sin(k * 3)); }
  blob(780, 190, 128); blob(820, 118, 96); for (let z = 850; z < 920; z += 40) blob(z, 58, 58, 0, -6);
  for (let i = 0; i < 6; i++) { const k = (i + .5) / 6; blob(910 + i * 40, 116 * Math.sin(k * 2.9 + .12), 122 * Math.sin(k * 2.9 + .12), 0, -14); } blob(960, 24, 40, 0, -136, 60); blob(1112, 128, 128, 0, -10, 22, 'copper'); blob(1134, 92, 92, 0, -10, 46, 'copper');
  for (let i = 0; i < 17; i++) { const k = i / 16; blob(740 + i * 38, 74 - 24 * k, 70 - 24 * k, 205 + 110 * k + Math.sin(k * 3) * 40, -10 - 60 * k, 40); }
  const hx = X + 315, hy = Y - 70; blob(1386, 74, 66, 315, -70, 44); B.solid(ngon(hx, hy, 84, 8), 1430, 1444, 'copper', { t: 'tower' }); B.cyl(hx, hy, 1444, 46, 96, 'glow', { nc: true }); for (let i = 0; i < 4; i++) B.cyl(hx + Math.cos(i * 1.571) * 66, hy + Math.sin(i * 1.571) * 66, 1444, 8, 100, 'copper', { n: 6, t: 'tower' }); B.solid(ngon(hx, hy, 92, 8), 1542, 1560, 'copper', { t: 'tower' }); B.lamp(hx, hy, 1490, 12);
  for (let i = 0; i < 3; i++) blob(700 - i * 30, 66 - i * 8, 62 - i * 8, -225 - i * 16, 6, 40); // the stump of the other arm
  D.keep.push({ p: ngon(X, Y, 540, 14) });
  { // stairs around her coat up to the shoulder
    const n = 22, a0 = rad(-62), da = rad(-13.2), r0 = 236, r1 = 372, H = 700 / n, P = (r, i) => [X + Math.cos(a0 + da * i) * r, Y + Math.sin(a0 + da * i) * r];
    for (let i = 0; i < n; i++) { const am = a0 + da * (i + .5), g = H / (2 * 304 * Math.sin(-da / 2)), dx = Math.sin(am), dy = -Math.cos(am); B.solid([P(r1, i), P(r0 - Math.min(60, i * 4), i), P(r0 - Math.min(60, i * 4), i + 1), P(r1, i + 1)], 0, H * i + H / 2, 'wood', { s: { x: X + Math.cos(am) * 304, y: Y + Math.sin(am) * 304, gx: g * dx, gy: g * dy }, th: 20, t: 'stair' }); if (i % 3 === 1) B.cyl(X + Math.cos(am) * 356, Y + Math.sin(am) * 356, 0, 9, Math.max(1, H * i - 6), 'wood', { n: 6 }); }
    const e = a0 + da * n, Q = []; for (let i = 0; i <= 6; i++) { const a = e - .12 * i; Q.push([X + Math.cos(a) * 372, Y + Math.sin(a) * 372]); } for (let i = 6; i >= 0; i--) { const a = e - .12 * i; Q.push([X + Math.cos(a) * 170, Y + Math.sin(a) * 170]); } B.solid(Q, 684, 700, 'wood', { t: 'tower' }); const a = e - .45; D.spots.hoist = [X + Math.cos(a) * 310, Y + Math.sin(a) * 310, 700];
    // a broken plank from the stairs to the edge of the drift: the third secret
    const i = (T + 12) / H, b = a0 + da * i, q = [X + Math.cos(b) * 440, Y + Math.sin(b) * 440], f = [X + Math.cos(b) * 330, Y + Math.sin(b) * 330], g2 = [X + Math.cos(b) * 600, Y + Math.sin(b) * 600]; D.spots.plank = [f, q, g2, b];
    B.box(X + Math.cos(b) * 470, Y + Math.sin(b) * 470, T + 38, 196, 64, 14, b * 57.3, 'wood', { t: 'secret' }); B.path('Hole in the fence', 'guard', [[f[0], f[1], T + 12]], 10, { rail: false }); D.paths.pop(); }
  B.landmark('The Founder', [X, Y, 0], [500, 450, 1560], 'The people built her. She stands in the drift up to her knees, one arm is broken off, the other holds a lamp up to the clouds.');
  D.probe = [[X, Y, 1010], [hx, hy, 1500], [X, Y, 760]];
  B.connection('Hoist of the Founder', 'slow and safe', [D.spots.hoist, [D.spots.hoist[0], D.spots.hoist[1], 2000]], { speed: 75, size: [120, 120, 90], note: 'Wooden stairs wind around her coat up to the shoulder, there hangs a hoist for people. 18 seconds. Everybody on the drift sees you go up.' });

  // ---- risky: the first feather
  const F0 = [1010, -560, 0], F1 = [960, -640, 700], F2 = [820, -800, 1350], F3 = [600, -980, 2020];
  { const pts = [F0, F1, F2, F3], N = 26, at = t => { const u = 1 - t; return [0, 1, 2].map(i => u * u * u * pts[0][i] + 3 * u * u * t * pts[1][i] + 3 * u * t * t * pts[2][i] + t * t * t * pts[3][i]); }, v = [], sh = [];
    for (let i = 0; i < N; i++) { const a = at(i / N), b = at((i + 1) / N), wd = t => t < .16 ? 0 : 330 * Math.sin(Math.min(1, (t - .16) / .84 * 1.05 + .12) * 2.9), wa = wd(i / N), wb = wd((i + 1) / N), dx = .72, dy = .69, cut = R() < .16 ? .55 : 1; for (const s of [1, -1]) { const k = s > 0 ? cut : 1, A = [a[0] + dx * s * wa * k, a[1] - dy * s * wa * k, a[2] + wa * .45], C = [b[0] + dx * s * wb * k, b[1] - dy * s * wb * k, b[2] + wb * .45 - 14]; v.push(a, A, C, a, C, b); } for (const [p, q] of [[-1, 0], [0, -1], [1, 0], [0, 1]]) { const r = 26 - i * .6, n = [-q, p], P = (o, s) => [o[0] + (p + n[0] * s) * r, o[1] + (q + n[1] * s) * r, o[2]]; sh.push(P(a, -1), P(a, 1), P(b, 1), P(a, -1), P(b, 1), P(b, -1)); } }
    D.deco.push({ k: 'mesh', v, c: '#f2efe8' }, { k: 'mesh', v: sh, c: '#d9b56a' }); D.keep.push({ p: ngon(1010, -560, 90, 8) });
    B.connection('The first feather', 'risky', [[1165, -520, 0], [1010, -560, 224], at(.4), at(.7), F3], { speed: 110, size: [660, 600, 2020], note: 'The largest feather stuck in the ground when it fell. Climb the shaft from branch to branch. Whoever falls off lands on the drift, among the guards.' }); }

  // ---- secrets
  B.tunnel([[-650, 810, 0], [-480, 1010, 0], [-420, 1160, 60], [-420, 1430, 224]], 96, 112);
  B.secret('The attic', [[-690, 800, 0], [-480, 1010, 0], [-420, 1160, 60], [-420, 1430, 224]], 'A cellar door in Bird alley. Stairs inside a buried house lead to its roof window, on the drift next to the theatre.');
  const crypt = [[560, -1420, -64], [640, -1290, -64], [800, -1080, -190], [1000, -860, -250], [1330, -560, -250], [1560, -390, -120], [1650, -270, -16]]; B.tunnel(crypt, 100, 112);
  B.secret('The crypt', crypt, 'A long cellar under the buried church, from the silo pit to the dig. It passes below Nail alley.');
  { const [f, q, g2] = D.spots.plank; const st = [X + Math.cos(rad(-62)) * 304, Y + Math.sin(rad(-62)) * 304]; B.secret('The plank', [[...f, T + 12], [X + Math.cos(D.spots.plank[3]) * 470, Y + Math.sin(D.spots.plank[3]) * 470, T + 52], [...g2, T]], 'Halfway up the stairs of the Founder a broken plank points to the drift. Jump on it, run, and you stand on the level of the guards.'); }

  // ---- guards: boards on the drift, bridges over the streets
  const cp = cas.p, gp = gar.p, mp = maz.p, V = (u, z) => [u[0], u[1], z];
  const W = (name, pts, w = 120, o = {}) => B.path(name, 'guard', pts.map(p => [p[0], p[1], p[2] ?? T + 4]), w, { bridge: true, th: 14, ...o });
  W('Casino bridge', [cp(-1010, -170), cp(-300, -130), cp(300, -190), cp(1010, -170)], 130);
  W('Gartic balcony', [gp(-540, -590), gp(-540, 0), gp(-540, 700)], 140, { posts: 5000 });
  W('Maze bridge', [mp(-860, 0), mp(0, 0), mp(860, 0)], 100);
  const gW = gp(-540, 700), gE = gp(-540, -590), cN = cp(1010, -170), cS = cp(-1010, -170), mS = mp(-860, 0), mN = mp(860, 0);
  W('North boards', [cN, [-1500, 1320], [-1050, 1260], [-700, 1190], gW]);
  W('Lamp boards', [gE, [1090, 1200], [1260, 1270], [1560, 1260], [2080, 1400], mN]);
  W('Cart boards', [mS, [1440, -640], [1420, -1000 + 80], [1060, -1000], [760, -1210], [520, -1230]]);
  W('Low boards', [cS, [-1960, -900], [-1480, -1200], [-1180, -1260], [-740, -1330], [-610, -1390]]);
  W('Silo rim', [[520, -1230], [330, -1010], [0, -960], [-340, -1040], [-610, -1390]], 130);
  W('Silo balcony', [[-60, -940], [-70, -1130]], 170); 
  W('Inner boards', [[330, -1010], [560, -850], [860, -600], [880, -330], [900, 260], [650, 480], [640, 700], [250, 880], [-240, 900], gW], 120);
  W('Bath boards', [[-340, -1040], [-420, -860], [-600, -560], [-640, -60], [-860, 160], [-900, 500], [-1000, 900], [-1050, 1260]], 120);
  const G = (a, b) => B.guardStair(a, [...b, T + 4]);
  G([-480, 90, 0], [-880, 330]); G([880, -170, 0], [880, -590]); G([-740, 800, 0], [-1030, 1130]); G([1420, 1540, 20], [1800, 1330]); G([-1460, -1440, -64], [-960, -1297]); G([1200, -510, 0], [1430, -900]);

  B.reserve(); B.keepOut([[-420, -1130], [-420, -760], [420, -760], [420, -1130]]);
  for (const [p, r] of [[[-420, 1450], 150], [[D.spots.plank[2][0], D.spots.plank[2][1]], 110], [[560, -1400], 120]]) B.keepOut(ngon(p[0], p[1], r, 8));
  for (const p of D.paths) if (p.kind === 'main' || p.kind === 'side') for (const s of [1, -1]) B.row(p.points.map((q, i, A) => { const a = A[Math.max(0, i - 1)], b = A[Math.min(A.length - 1, i + 1)], l = Math.hypot(b[0] - a[0], b[1] - a[1]), o = p.width / 2 / .84 * .9; return [q[0] - (b[1] - a[1]) / l * o * s, q[1] + (b[0] - a[0]) / l * o * s]; }), s, { front: true, tol: 330, h: [10, 105], d: [110, 200], w: [120, 240], gap: [20, 150], ruin: 0, turn: 3 });
  B.fill(outline, { n: 2600, h: [22, 120], w: [130, 250], d: [110, 190], tol: 40, turn: 26, windows: false });
  // dunes
  B.scatter(outline, 46, (x, y) => { if (B.floorBelow(x, y, 1e4) !== T) return; const r = 70 + R() * 130, a = R() * 3; for (let i = 0; i < 2; i++) B.solid(ngon(x, y, r * (1 - i * .45), 11, .12, R, a).map(p => [p[0], y + (p[1] - y) * .6]), T - 4, T + 13 + i * 13, 'dust', { t: 'rock' }); });
  // things of the diggers: beams that hold the walls, carts, ladders without rungs
  for (const [x, y] of [[-380, -520], [420, -560], [620, -120], [60, -600], [-280, 60], [330, 180], [-880, -120], [-1140, -170], [700, 760], [420, 1040], [980, 60], [1150, 330], [90, -960], [270, -760], [-1500, 1490], [-820, 1560], [1330, 1620], [1700, 1390], [1590, -650], [1000, -1270], [-1260, -1400], [-1780, -880], [-930, -930], [1130, -330], [-700, 740], [-560, -1560], [480, -1760], [-300, -2140], [1090, 1150], [2700, 300], [1080, 700]]) B.lantern(x, y, 1);
  for (const [x, y, r] of [[-120, -420, 20], [430, -330, -12], [250, -90, 60]]) { B.box(x, y, 0, 130, 64, 40, r, 'counter'); B.box(x, y, 40, 90, 50, 26, r, 'dust', { t: 'rock' }); }
B.cliffs([...outline, outline[0]].map(p => [p[0] * 1.03, p[1] * 1.03]), 54, [170, 330], [130, 210], -900, 'dust');

  B.label('Diggers square', 180, -330, 290, 1.2); B.label('Casino', ...cas.p(0, 0), 700, 1.5); B.label('Gartic', ...gar.p(0, 0), 560, 1.5); B.label('Maze', ...maz.p(0, 0), 330, 1.5); B.label('Roulette', rou.x, rou.y, 200, 1.5); B.label('The Founder', X, Y, 1240, 1.6); B.label('The soft heap', PX, PY, 190, 1);
  D.starts = { prisoner: [180, -480, 0, 110], guard: [-20, -970, T + 6, 95] };
  D.planLabels = [[180, -330, 'Diggers square|main square'], [X - 30, Y + 270, 'the Founder', 60], [PX, PY - 170, 'soft heap', 60], [940, -760, 'first feather', 60], [-2250, -1050, 'the drift +224', 74], [-1300, 1400, '', 60]];
  D.sectionLabels = [[[180, -330], 'main square', -170], [[X, Y], 'the Founder', 1190]];
  D.section = { line: [[-2850, 700], [-1915, 330], [-760, -250], [180, -330], [X, Y], [330, 1610], [960, 770], [1850, 440], [1010, -560], [-40, -1660], [-200, -2400]] };
  D.views = [['air', -2500, -2700, 1420, 50, -26], ['air2', 3000, 2200, 1420, -140, -26], ['square', 330, -640, 66, 112, 14], ['street', -860, -260, 66, 160, 4], ['guard', -20, -970, T + 68, 95, -6], ['alley', 1210, -640, 66, 100, 4], ['maze', ...mp(-300, 0), T + 68, 74, -14], ['casino', ...cp(-300, -130), T + 68, 60, -12], ['gartic', ...gp(-540, 0), T + 68, 85, -8], ['roulette', -70, -1090, T + 68, -90, -24], ['drift', 900, 100, T + 68, 185, 4]];
  B.trim(floor); ["Story: the feathers of the angels fell for three hundred years like snow and turned to chalk. The last people dug their streets free again.",
    "Feeling: white, silent and soft on top, brown, warm and narrow below. Wooden beams hold the walls. Feathers fall all the time.",
    "Everything of the guards has one height, z = 224 to 228, because each game floor was chosen so that its guard bridge ends exactly there (Casino 0, Gartic +48, Maze -16).",
    "The loose feathers beside the boards should slow people down to half speed (trigger), so guards stay on the boards and a prisoner up there is slow too.",
    "House fronts stand in the walls of the streets, only their roofs look out on top.",
    "The Founder: wooden stairs around her coat from z = 0 to 700, 136 wide, less than one turn.",
    "The heights in this file are floors. Guard ways are slabs 14 to 24 thick with rails 38 high.",
    "The walls of the maze are drawn 110 high, because the brief gives no height. The view of the guards was checked with walls that high and a sample maze.",
    "Golden bars in the model = doors only for guards, at the foot of every guard stair. Every guard way has rails where there is a drop.",
    "No fall damage in the landing place (trigger). Everybody who jumps from the sanctuary into the well is put above it, so nobody can miss it.",
    "The ways up are only drawn, the lift and the climb must be built and tested in the game. In the model, key E carries you up.",
    "Colours, houses and roofs in the model are placeholders. The outline, floor heights, streets, stairs, doors and guard ways are the design."].forEach(B.note);
  return B.done();
}
