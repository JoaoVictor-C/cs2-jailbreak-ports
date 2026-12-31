import { maker, rect, ngon, rad } from './build.js';
export default function () {
  const outline = [[-2880, -1150], [-2960, -300], [-2820, 900], [-2900, 1700], [-2450, 2330], [-1500, 2440], [-500, 2300], [450, 2460], [1500, 2420], [2350, 2200], [2900, 1700], [2960, 700], [2800, -500], [2870, -1500], [2350, -2130], [1300, -2230], [300, -2420], [-900, -2480], [-1900, -2220], [-2500, -1850]];
  const B = maker({ id: 'the_cut', title: 'The Cut', seed: 23, deep: -1000, ruin: .3, outline, air: { fog: '#6b6f6a', top: '#c2bfae', near: 900, far: 8500, sun: '#ffdfb0', from: [2300, -2200, 4300] }, colors: { pave: '#857a69', pave2: '#93866f', mud: '#4a4a44', house0: '#a08660', house1: '#8c6f55', house2: '#6f7466', house3: '#b09a78', roof0: '#7a4632', roof1: '#6d5140', roof2: '#4d4a45', stone: '#9b9078', white0: '#b7a986' },
    idea: 'A hill town that was torn in two. The angels tied their island to its rock with golden chains, and the chains pulled for a hundred years until the town broke along its main street.' });
  const { D, R } = B;
  const S = [[-3100, -1180], [-2100, -960], [-1500, -800], [-900, -640], [-450, -520], [100, -360], [560, -260], [1100, -130], [1550, 60], [2050, 420], [2500, 780], [3100, 930]];
  const N = [[-3100, -540], [-2200, -330], [-1650, -150], [-1100, -60], [-600, 170], [-150, 330], [400, 420], [850, 560], [1250, 700], [1700, 1060], [2300, 1480], [3100, 1680]];
  const floor = B.ground('The Cut, bottom', B.rough(outline, 45, 210), -560, 'mud');
  const jag = p => { const o = []; p.forEach((a, i) => { o.push(a); const b = p[i + 1]; if (b) for (const t of [.35, .7]) o.push([a[0] + (b[0] - a[0]) * t + (R() - .5) * 40, a[1] + (b[1] - a[1]) * t + (R() - .5) * 46]); }); return o; };
  const sEdge = jag(S), nEdge = jag(N);
  B.ground('Lower town', [...sEdge, [3100, -2600], [-3100, -2600]], 0, 'pave');
  B.ground('Upper town', [...nEdge, [3100, 2600], [-3100, 2600]], 256, 'pave2');
  B.ground('Weavers hill', [...sEdge.filter(p => p[0] < -1480), [-1500, -1020], [-1560, -1500], [-1440, -1850], [-1600, -2600], [-3100, -2600]], 96, 'pave2');
  // the ground of the maze lies a bit lower: cut it out of the lower town
  const pit = B.rough([[1010, -430], [1900, -270], [2700, -330], [3100, -300], [3100, -2600], [1080, -2600], [960, -1700]], 8, 260, [2, 3, 4]);
  B.carve(pit, -64, 0); D.areas.push({ name: 'Archive yard', outline: pit.map(p => p.map(Math.round)), z: -64 });
  B.ground('Cellar row', [[-450, -520], [100, -360], [560, -260], [530, -40], [60, -160], [-200, -240], [-480, -300]], -272, 'trench');
  B.ground('The half houses', [[800, 530], [1250, 690], [1700, 1050], [1830, 900], [1360, 500], [870, 350]], -152, 'trench');
  B.trim(floor);

  // ---- games
  const cas = B.game('casino', -1750, 1070, 256, -6, { name: 'Casino', pad: 300, place: 'the Mint: the chips are the last coins this town made', spot: 60 });
  const gar = B.game('gartic', 610, 1500, 256, 7, { name: 'Gartic', pad: 300, place: 'the church: the canvas hangs where the altar picture was' });
  const maz = B.game('maze', 1890, -1130, -64, 12, { name: 'Maze', place: 'the archive: shelves of stone rise out of the floor' });
  const rou = B.game('roulette', -700, -1560, 0, 4, { name: 'Roulette', place: 'the face of the clock, 12 hours = 12 fields. It fell from the tower and was laid flat here' });
  D.spots.square = [330, -780, 0];
  cas.hall(420, 'stone', [['e', -60, 360, 0, 210], ['s', 60, 300, 0, 200], ['n', 330, 220], ['w', -330, 180], ['e', 180, 170, 224, 360], ['w', 180, 170, 224, 360], ...[-560, -300, 400, 660].map(u => ['s', u, 110, 120, 330]), ...[-520, -180, 640].map(u => ['n', u, 130, 130, 330])], { ruin: .35, beams: 8, roof: [[-560, -380, 480, 560], [560, 420, 480, 480]] });
  gar.hall(460, 'brick', [['w', 0, 280, 0, 160], ['w', 0, 260, 176, 400], ['s', 120, 220], ['n', 200, 200], ['n', -540, 190, 176, 330], ...[-330, -80, 370].flatMap(u => [['s', u, 90, 150, 400], ['n', u + 10, 90, 190, 400]])], { sides: 'nsew', ruin: .4, beams: 6 });

  // ---- streets
  B.path('Old Bridge', 'main', [[300, -720, 0], [170, -420, 0], [40, 400, 256], [-60, 780, 256]], 320);
  B.path('Mint street', 'main', [[-60, 780, 256], [-480, 900, 256], [-850, 960, 256]], 340);
  B.path('Church street', 'main', [[-80, 800, 256], [-260, 1150, 256], [-130, 1410, 256]], 300);
  B.path('Clock street', 'main', [[200, -850, 0], [-60, -1180, 0], [-300, -1390, 0]], 340);
  B.path('Archive street', 'main', [[600, -820, 0], [860, -880, 0], [1130, -960, -64]], 340);
  B.path('East bridge', 'main', [[700, -480, 0], [1090, -290, 0], [960, 660, 256], [900, 800, 256]], 240);
  B.path('Weavers way', 'main', [[-1120, -1440, 0], [-1380, -1330, 0], [-1700, -1190, 96], [-1930, -1000, 96], [-2020, -230, 256], [-1780, 160, 256]], 240);
  B.path('Rim of the north', 'side', [[-1700, 130, 256], [-1080, 190, 256], [-700, 480, 256], [-520, 860, 256]], 220);
  B.path('Canon lane', 'side', [[930, 740, 256], [1420, 1080, 256], [1500, 1700, 256], [1240, 2190, 256], [500, 2240, 256], [-250, 2090, 256], [-420, 1500, 256], [-330, 1150, 256]], 220);
  B.path('Coin lane', 'side', [[-420, 1500, 256], [-760, 1960, 256], [-1500, 2020, 256], [-2350, 2090, 256], [-2700, 1700, 256], [-2700, 700, 256], [-2300, 80, 256], [-1900, 60, 256]], 200);
  B.path('Rim of the south', 'side', [[1090, -290, 0], [1500, -180, 0], [2000, -60, 0], [2250, -140, 0], [2300, -480, -64]], 220);
  B.path('Low lane', 'side', [[-480, -1980, 0], [150, -2010, 0], [740, -1850, 0], [1160, -1830, -64]], 220);
  // ---- stairs
  B.stair([150, -330, 0], [55, 345, 256], 320, { th: 40 }); B.stair([1100, -190, 0], [975, 640, 256], 230, { th: 34 }); B.stair([-1955, -905, 96], [-2010, -270, 256], 200, { th: 24, m: 'wood' });
  B.box(120, -345, -20, 330, 60, 20, 0, 'stone'); B.box(1105, -180, -20, 240, 80, 20, 8, 'stone'); B.box(50, 375, 236, 330, 80, 20, 0, 'stone'); B.box(965, 655, 236, 240, 70, 20, 8, 'stone'); B.box(-2010, -258, 236, 210, 70, 20, 0, 'wood'); B.box(-1950, -925, 76, 210, 70, 20, 0, 'wood');
  for (const [x, y] of [[110, -60], [85, 160]]) B.box(x, y, -560, 250, 60, 620 + (y + 330) * .38 - 45 - 60 + 0, 8, 'stone'); for (const [x, y] of [[1060, 90], [1015, 390]]) B.box(x, y, -560, 170, 50, 560 + (y + 190) * .305 - 38, 8, 'stone');
  B.stair([900, -890, 0], [1080, -945, -64], 340); B.stair([2262, -190, 0], [2295, -390, -64], 220, { kind: 'side' }); B.stair([940, -1840, 0], [1110, -1835, -64], 220, { kind: 'side' });
  B.stair([-1385, -1328, 0], [-1590, -1235, 96], 240);
  // down into the cut, and out again on both sides
  B.carve(rect(545, -490, 180, 540, 16.7), -272, 0); B.stair([640, -760, 0], [490, -260, -272], 170, { kind: 'side' });
  B.stair([-400, -400, -272], [-930, -510, -560], 150, { kind: 'side' });
  B.stair([140, 205, -560], [880, 445, -152], 150, { kind: 'side' }); 
  B.carve(rect(1660, 1190, 180, 720, -17.5), -152, 256); B.stair([1555, 855, -152], [1765, 1520, 256], 170, { kind: 'side' });
  B.path('Cellar stairs', 'side', [[640, -790, 0], [470, -200, -272], [-300, -350, -272], [-950, -510, -560], [-500, -100, -560], [120, 190, -560], [900, 450, -152], [1520, 800, -152], [1780, 1560, 256]], 150);
  D.deco.push({ k: 'water', r: [[-2900, -950], [-2000, -720], [-1100, -430], [-300, -60], [500, 60], [1200, 200], [1900, 620], [2900, 1180], [2900, 1420], [2000, 860], [1250, 420], [450, 230], [-250, 90], [-900, -160], [-1500, -330], [-2900, -700]], z: -548, depth: 14 });

  // ---- landmark: the leaning clock tower
  const tx = -330, ty = 560, lean = [.13, -.085], wT = 270;
  D.keep.push({ p: rect(tx, ty, 330, 330, 14) });
  const ringBox = (cx, cy, w, t) => [rect(cx, cy, w, w, 14), rect(cx, cy, w - 2 * t, w - 2 * t, 14)];
  for (let z = 256; z < 1380; z += 34) { const k = z - 256, sh = [tx + k * lean[0], ty + k * lean[1]], w = wT - k * .035 + (z > 1090 && z < 1130 ? 40 : 0); D.solids.push({ r: ringBox(...sh, w, 34), z0: z, z1: z + 34, m: z > 1090 && z < 1130 ? 'stone' : 'white0', t: 'tower' }); }
  B.carve(rect(tx + Math.cos(rad(-76)) * 135, ty + Math.sin(rad(-76)) * 135, 120, 130, 14), 256, 392, { only: s => s.t === 'tower' });
  { const k = 1124, sh = [tx + k * lean[0], ty + k * lean[1]]; for (const [u, v] of [[-90, -90], [90, -90], [90, 90], [-90, 90]]) { const c = Math.cos(rad(14)), s = Math.sin(rad(14)); B.box(sh[0] + u * c - v * s, sh[1] + u * s + v * c, 1380, 30, 30, 110, 14, 'stone', { t: 'tower' }); } B.solid(rect(...sh, 270, 270, 14), 1490, 1512, 'roof0', { t: 'tower' }); B.solid(rect(...sh, 170, 170, 14), 1512, 1580, 'roof0', { t: 'tower' }); B.solid(rect(...sh, 70, 70, 14), 1580, 1660, 'roof0', { t: 'tower' }); B.cyl(sh[0], sh[1], 1400, 48, 70, 'copper', { t: 'tower' });
    // the empty hole of the clock face, dark, on the side of the lower town
    for (const [side, m] of [[-1, '#1c1a17']]) { const kz = 1000 - 256, c = [tx + kz * lean[0], ty + kz * lean[1]], n = [Math.sin(rad(14)) * 1, -Math.cos(rad(14))], u = [Math.cos(rad(14)), Math.sin(rad(14))], v = []; for (let i = 0; i < 20; i++) for (const a of [i, i + 1, -1]) { const q = a < 0 ? [0, 0] : [Math.cos(a / 20 * 6.2832) * 92, Math.sin(a / 20 * 6.2832) * 92], o = 136; v.push([c[0] + u[0] * q[0] + n[0] * o + lean[0] * q[1], c[1] + u[1] * q[0] + n[1] * o + lean[1] * q[1], 1000 + q[1]]); } D.deco.push({ k: 'mesh', v, c: m }); }
    D.deco.push({ k: 'chain', pts: [[sh[0], sh[1], 1500], [sh[0] + 210, sh[1] - 130, 1760], [sh[0] + 520, sh[1] - 330, 2050]], r: 40 }); }
  B.landmark('The leaning clock tower', [tx, ty, 256], [270, 270, 1400], 'It leans over the Cut and has a black hole where its clock was. A golden chain still pulls at its top. The clock face lies in the lower town, it is the Roulette.');
  D.probe = [1000, 1200, 1350, 1600].map(z => [tx + (z - 256) * lean[0], ty + (z - 256) * lean[1], z]);
  B.connection('Lift of the clock weight', 'slow and safe', [[tx, ty, 256], [tx + 1000 * lean[0], ty + 1000 * lean[1], 1256], [tx + 1200 * lean[0], ty + 1200 * lean[1], 2000]], { speed: 75, size: [190, 190, 130], note: 'Stand on the plate at the foot of the clock tower. The old clock weight goes down, the plate goes up. 23 seconds, loud, and the bell rings once when it starts.' });

  // ---- pool for the fallers
  const PX = -1290, PY = -400, pool = ngon(PX, PY, 250, 14, .1, R); B.carve(pool, -640, -560); D.areas.push({ name: 'The last pool', outline: pool.map(p => p.map(Math.round)), z: -640 }); D.keep.push({ p: pool });
  D.deco.push({ k: 'water', r: pool, z: -556, depth: 84 }, { k: 'fall', p: [PX, PY, -556], h: 2560, r: 40 }); B.stair([PX + 110, PY + 40, -640], [PX + 285, PY + 80, -560], 230, { kind: 'side', z0: -800 }); B.stair([PX - 110, PY - 30, -640], [PX - 285, PY - 60, -560], 200, { kind: 'side', z0: -800 });
  B.connection('The Well of the Thirteenth', 'way down only', [[PX, PY, -640], [PX, PY, 2000]], { down: true, size: [460, 460, 80], note: 'The well in the plaza leaks into the Cut. Jump in and you land in the deep river, alive, 560 below the streets.' }); D.spots.landing = [PX, PY];
  // ---- risky chain
  const ax = 1330, ay = -330; B.solid(ngon(ax, ay, 74, 8), -10, 46, 'gold', { t: 'anchor' }); D.keep.push({ p: ngon(ax, ay, 110, 8) }); const ch = [[ax, ay, 40], [ax - 90, ay + 60, 600], [ax - 260, ay + 170, 1250], [ax - 470, ay + 300, 2000]]; D.deco.push({ k: 'chain', pts: ch, r: 46 });
  B.connection('The pulled chain', 'risky', [[ax - 110, ay - 60, 0], ...ch.slice(1)], { speed: 110, size: [120, 120, 2000], note: 'The last chain of the angels that did not break. It hangs over the Cut: who falls off goes down to the river and has to walk up again.' });

  // ---- secrets
  const vault = [[-1010, -20, -560], [-1010, 200, -560], [-1090, 700, -300], [-1100, 1200, -60], [-1330, 1700, 180], [-1450, 1850, 256]];
  B.tunnel(vault, 100, 112); B.carve(rect(-1010, -40, 104, 160, 0), -560, -448);
  B.secret('The vault of the Mint', [[-1010, -190, -560], ...vault], 'A crack in the north wall of the Cut, near the pool. It climbs under the Mint and comes out behind the casino.');
  const beam = [[1500, -300, 0], [1330, -240, -40], [1190, -200, -152], [1150, -90, -152]];
  B.carve(rect(1500, -300, 104, 130, 0), -60, 0); B.tunnel([[1560, -330, 0], [1330, -235, -152], [1170, -185, -152], [1140, -60, -152]], 96, 112);
  B.carve(rect(1062, 160, 110, 560, 8.7), -152, -60, { only: s => s.m === 'stone' && s.z0 === -560 }); B.solid(rect(1066, 150, 60, 600, 8.7), -168, -152, 'wood', { t: 'secret' }); 
  B.secret('Under the east bridge', [[1590, -340, 0], [1330, -235, -152], [1170, -185, -152], [1120, -100, -152], [1025, 400, -152], [1100, 560, -152]], 'A cellar door on the rim leads to a plank under the bridge. Guards on the bridge hear steps, but see nobody.');
  const sew = [[-150, -1820, 0], [-60, -1560, -150], [-160, -1000, -210], [-250, -600, -272], [-250, -430, -272]]; B.tunnel(sew, 96, 112);
  B.secret('The sewer', [...sew, [-200, -330, -272]], 'Behind the houses of the clock yard a grate is open. The sewer runs under the clock street into the wall of the Cut.');

  // ---- guards
  const gp = gar.p, cp = cas.p, mp = maz.p, V = (p, z) => [p[0], p[1], z];
  const cE = cp(900, 180, 224), cW = cp(-900, 180, 224), gN = gp(-540, 430, 176), gS = gp(-540, -430, 176);
  B.path('Gartic gallery', 'guard', [gN, gp(-540, 0, 176), gS], 150, { bridge: true, posts: 280 });
  B.path('Casino bridge', 'guard', [cW, cp(-300, 220, 224), cp(300, 150, 224), cE], 130, { bridge: true, posts: 420, postm: 'stone' });
  B.path('Bell walk', 'guard', [cE, [-560, 1120, 474], [-330, 1190, 462], gp(-470, 0, 176)], 130, { bridge: true, posts: 300 });
  B.path('Bell balcony', 'guard', [[-600, 1115, 475], [-640, 800, 470], [-590, 400, 470], [-500, 330, 470]], 120, { bridge: true, posts: 260 }); B.solid(ngon(-500, 330, 130, 9), 454, 470, 'guard', { t: 'guard' }); B.box(-520, 350, 256, 30, 30, 200, 0, 'wood');
  B.path('North aqueduct', 'guard', [gN, gp(-540, 720, 180), [560, 2210, 440], [1230, 2230, 440], [1740, 2010, 436], [2350, 1780, 420], [2640, 1300, 370], [2620, 500, 270], [2640, -200, 200], [2690, -700, 180], mp(790, 0, 240)], 120, { bridge: true, posts: 330, postm: 'stone' });
  B.path('Maze bridge', 'guard', [mp(790, 0, 240), mp(0, 0, 240), mp(-790, 0, 240)], 100, { bridge: true, posts: 5000 });
  B.path('South wall', 'guard', [mp(-790, 0, 240), [860, -1560, 190], [480, -1690, 200], [60, -2160, 216], [-500, -2230, 220], [-1150, -2060, 220], [-1290, -1620, 220]], 130, { bridge: true, posts: 320 });
  B.path('West aqueduct', 'guard', [[-1290, -1620, 220], [-1700, -1520, 270], [-2280, -1400, 340], [-2560, -850, 400], [-2620, -100, 460], [-2800, 700, 480], [-2790, 1150, 480], cW], 120, { bridge: true, posts: 330, postm: 'stone' });
  B.solid(ngon(-1270, -1620, 105, 9), 204, 220, 'guard', { t: 'guard' });
  B.path('Square lookout', 'guard', [[480, -1690, 200], [560, -1330, 200], [420, -1130, 196]], 110, { bridge: true, posts: 240 });
  const gst = B.guardStair;
  gst([-640, 1560, 256], [-560, 1150, 474]); gst([-980, -2300 + 60, 0], [-560, -2235, 219]); gst([700, -1180, 0], [850, -1540, 189]); gst([2300, 2130, 256], [2090, 1885, 427]); gst([-1900, -1960, 96], [-1985, -1461, 304]);
  D.solids = D.solids.filter(Boolean);

  B.reserve();
  B.keepOut([[-40, -520], [60, -330], [620, -230], [820, -480], [840, -1050], [520, -1200], [60, -1120], [-120, -800]]); B.keepOut(rect(-90, 740, 300, 420)); B.keepOut(rect(1560, -330, 180, 130)); B.keepOut(rect(-150, -1840, 130, 170)); B.keepOut(rect(-1450, 1870, 190, 170)); B.keepOut(rect(...cas.p(930, 0), 200, 900, -6)); B.keepOut(rect(-700, -1560, 1130, 1130, 20));
  const st = (p, h) => p.map(q => [q[0], q[1] + h]);
  B.row(st(S.slice(1, 9), -60), -1, { h: [130, 240], d: [120, 190] });
  B.row(st(N.slice(1, 10), 60), 1, { h: [140, 230], d: [110, 170] });
  const F = B.fill;
  F([[-3000, -1000], [-1550, -780], [-1480, -2500], [-3000, -2500]], { h: [130, 280], n: 900 });
  F([[-1480, -780], [-60, -480], [-120, -1100], [-1100, -1000], [-1450, -1050]], { h: [130, 260], n: 700 });
  F([[-1500, -1900], [-1500, -2480], [1000, -2480], [1000, -1950], [100, -2090], [-1000, -2000]], { h: [120, 200], n: 700 });
  F([[-150, -1250], [560, -1250], [800, -1100], [960, -1750], [500, -1900], [-150, -1900]], { h: [110, 175], n: 700 });
  F([[1100, -430], [1500, -330], [2900, -200], [2900, 700], [2300, 550], [1600, -40]], { h: [120, 240], n: 600 });
  F([[1050, -1900], [1100, -2230], [2300, -2120], [2800, -1500], [2750, -1300], [2300, -1950]], { h: [110, 200], n: 400 });
  F([[-2900, 2400], [-2900, 1900], [-300, 1900], [-300, 2400]], { h: [170, 340], n: 700 });
  F([[-2950, 1700], [-2950, -300], [-2500, -250], [-2650, 1700]], { h: [150, 290], n: 500 });
  F([[-2450, -150], [-900, 0], [-600, 350], [-900, 420], [-2450, 330]], { h: [110, 190], n: 500 });
  F([[-820, 1080], [-820, 1880], [-150, 1980], [-150, 1500], [-560, 1200]], { h: [120, 205], n: 500 });
  F([[-300, 2150], [500, 2300], [1400, 2350], [2800, 1750], [2700, 1500], [1650, 1700], [1300, 2250]], { h: [150, 300], n: 700 });
  F([[1000, 700], [1400, 950], [1700, 1200], [2300, 1600], [2300, 1700], [1620, 1500]], { h: [120, 210], n: 400 });
  // things in the bottom of the cut: fallen house fronts, rubble
  B.scatter([[-2700, -1000], [-900, -600], [300, -120], [1300, 100], [2700, 1000], [2700, 1400], [1200, 500], [300, 320], [-700, 60], [-2700, -500]], 60, (x, y) => B.rock(x, y, 16 + R() * 40, 12 + R() * 46, R() < .5 ? 'rubble' : 'rock'));
  // houses cut in half show their rooms: floors that stick out of both walls
  for (let i = 0; i < 16; i++) { const north = i % 2, E = north ? N : S, k = 1 + (R() * 9 | 0), t = R(), a = E[k], b = E[k + 1], x = a[0] + (b[0] - a[0]) * t, y = a[1] + (b[1] - a[1]) * t, r = Math.atan2(b[1] - a[1], b[0] - a[0]) * 57.3, z = (north ? 150 : -110) - R() * 150; if (D.keep.some(q => !q.house && Math.hypot(q.p[0][0] - x, q.p[0][1] - y) < 260) || Math.abs(x - 1060) < 260 || Math.abs(x - 90) < 280) continue; B.box(x, y, z, 90 + R() * 90, 60 + R() * 50, 12, r, 'wood', { t: 'rock' }); }
  for (const [x, y] of [[90, -600], [560, -600], [330, -1080], [760, -650], [-60, -960], [-120, 520], [60, 980], [-480, 740], [-820, 760], [-1100, -1350], [-360, -1210], [-350, -1890], [-1050, -1830], [1000, -380], [1160, -740], [2330, -330], [-1750, -1330], [-2080, -1080], [-1900, 0], [-1400, 240], [-320, 1300], [820, 820], [1380, 1300], [1100, 2100], [-600, 1850], [-2300, 1980], [0, -260], [400, -130], [-800, -330], [500, 330], [1300, 610], [-1500, -560], [1500, -2050]]) B.lantern(x, y, 1);
  for (const [x, y, r] of [[180, -1000, 20], [560, -960, -10], [640, -640, 65], [-560, -880 + 10, 0]].slice(0, 3)) { B.box(x, y, 0, 150, 70, 38, r, 'counter'); B.box(x, y, 118, 180, 110, 8, r, 'cloth' + (Math.abs(r) % 3), { t: 'roof' }); for (const s of [-1, 1]) B.box(x + Math.cos(rad(r)) * 80 * s, y + Math.sin(rad(r)) * 80 * s, 0, 8, 8, 118, r, 'wood'); }
  B.cliffs([[-3060, 700], [-3010, 1800], [-2500, 2480], [-1450, 2590], [-450, 2460], [450, 2610], [1600, 2570], [2500, 2330], [3050, 1800]], 22, [480, 800]); B.cliffs([[-3080, -1100], [-3060, -520]], 3, [-300, 60], [170, 230]); B.cliffs([[3040, 900], [3030, 1500]], 3, [-250, 100], [170, 230]); B.cliffs([[-3000, -1250], [-2620, -1950], [-1950, -2360], [-900, -2620], [300, -2570], [1350, -2380], [2600, -2380], [3100, -1650], [2950, -500], [3090, 700]], 26, [30, 230]);

  B.label('Main square', 330, -780, 250, 1.2); B.label('Casino', ...cas.p(0, 0), 780, 1.5); B.label('Gartic', ...gar.p(0, 0), 800, 1.5); B.label('Maze', ...maz.p(0, 0), 300, 1.5); B.label('Roulette', -700, -1560, 240, 1.5); B.label('Clock tower', tx + 140, ty - 90, 1720, 1.6); B.label('The last pool', PX, PY, -430, 1);
  D.starts = { prisoner: [330, -960, 0, 100], guard: [-560, 1120, 478, -70] };
  D.planLabels = [[330, -760, 'main square'], [-330, 780, 'clock tower', 60], [PX, PY - 170, 'last pool', 60], [90, -60, 'Old Bridge', 60], [1040, 160, 'East bridge', 60], [-1990, -620, 'Weavers bridge', 56], [30, -300, 'Cellar row', 54], [1330, 640, 'half houses', 54], [-2150, -1500, 'Weavers hill', 70], [-1400, 2230, 'Upper town', 76], [250, -2250, 'Lower town', 76], [ax + 250, ay - 40, 'chain', 60], [2200, 1020, 'The Cut', 80]];
  D.sectionLabels = [[[330, -780], 'main square', 260], [[tx, ty], '', 1700], [[-900, -300], 'The Cut -560', -420]];
  D.section = { line: [[-1950, 2150], [-1750, 1070], [-1290, -400], [-700, -1560], [330, -780], [40, 400], [-330, 560], [610, 1500], [1100, -100], [1330, -330], [1890, -1130], [2100, -2000]] };
  D.views = [['air', -2300, -2900, 1440, 52, -24], ['air2', 3200, -1300, 1400, 158, -22], ['square', 420, -1130, 66, 105, 12], ['bridge', 60, 380, 330, -110, -8], ['guard', -500, 330, 534, -70, -16], ['cut', -300, -40, -490, 200, 14], ['cut2', -1500, -480, -480, 22, 16], ['maze', 1890, -1130, 240, 150, -10], ['casino', -1300, 1210, 545, 200, -14], ['gartic', 80, 1430, 495, 6, -10], ['roulette', -1270, -1620, 284, 8, -16]];
  ["Story: the angels tied their island to this rock with golden chains. The chains pulled for a hundred years, then the town broke along its main street.",
    "Feeling: dry, warm stone, dust in the light, half rooms that hang open over the Cut with beds and tables still in them. The bottom is cold and wet.",
    "The clock tower leans 0.13 to the east and 0.085 to the south for every unit of height. Its top is 1400 above its foot.",
    "All three bridges are stairs, because the upper town is 256 higher. The two stone bridges are 320 and 230 wide. Watch the crowd here: this is where people get pushed.",
    "Bridges have low rails for the crowd (not in the model). Without them a push ends 560 below.",
    "The bottom of the Cut is a place to walk back up, not a street for groups.",
    "The heights in this file are floors. Guard ways are slabs 14 to 24 thick with rails 38 high.",
    "The walls of the maze are drawn 110 high, because the brief gives no height. The view of the guards was checked with walls that high and a sample maze.",
    "Golden bars in the model = doors only for guards, at the foot of every guard stair. Every guard way has rails where there is a drop.",
    "No fall damage in the landing place (trigger). Everybody who jumps from the sanctuary into the well is put above it, so nobody can miss it.",
    "The ways up are only drawn, the lift and the climb must be built and tested in the game. In the model, key E carries you up.",
    "Colours, houses and roofs in the model are placeholders. The outline, floor heights, streets, stairs, doors and guard ways are the design."].forEach(B.note);
  return B.done();
}
