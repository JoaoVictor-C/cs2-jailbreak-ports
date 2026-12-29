import { maker, rect, ngon, bandOutline, rad } from './build.js';
export default function () {
  const outline = [[-2700, 1380], [-2750, 1900], [-2350, 2330], [-1350, 2440], [-500, 2200], [250, 2230], [1000, 2440], [2150, 2380], [2830, 2010], [2960, 900], [2840, -250], [2980, -1500], [2830, -2230], [2200, -2330], [1200, -2230], [500, -2400], [-600, -2330], [-1500, -2380], [-2480, -1980], [-2900, -700]];
  const B = maker({ id: 'low_tide', title: 'Low Tide', seed: 11, deep: -900, ruin: .28, sky: 'sea', outline,
    idea: 'A harbour town whose sea is gone. The angels pulled the water up into the sky, their clouds are the sea of this town, and ships, quays and people were left standing around an empty basin.' });
  const { D, R } = B;
  // ---- the ground, from low to high
  const floor = B.ground('Harbour floor', B.rough(outline, 45, 210), -192, 'mud');
  const quay = [[-3000, -330], [-2330, -330], [-2080, -120], [-1760, 120], [-1050, 330], [-560, 300], [-300, 250], [330, 330], [620, 420], [960, 290], [1210, -60], [1230, -420], [1700, -500], [3000, -430], [3100, 2600], [-3000, 2600]];
  const land = (name, p, z, m, o) => B.ground(name, p, z, m, o);
  const inOut = p => p; // the district edge is a cliff, the town may touch it
  land('Quay', B.rough(quay, 9, 260, [12, 13, 14, 15]), 0, 'pave');
  land('Sail hill', B.rough([[-3000, 860], [-2240, 800], [-1700, 740], [-980, 800], [-690, 1010], [-720, 1500], [-640, 1760], [-880, 2600], [-3000, 2600]], 10, 240, [6, 7, 8]), 128, 'pave2');
  land('Exchange hill', B.rough([[850, 2600], [900, 1750], [830, 1150], [890, 420], [1150, 230], [1900, 180], [2500, 260], [3100, 210], [3100, 2600]], 10, 240, [6, 7, 8]), 96, 'pave2');
  land('Salt flats', B.rough([[1060, -620], [1230, -420], [1700, -500], [3000, -430], [3100, -2500], [1240, -2500], [1130, -2050], [960, -1500]], 10, 260, [2, 3, 4]), -96, 'salt');
  // keep the town inside the district
  { const o2 = floor.r[0]; const big = rect(0, 0, 9000, 9000); const { solids } = D; const { clipTo } = B; D.solids = solids.flatMap(s => s === floor ? [s] : clipTo(s, o2)); D.areas.forEach(a => { if (a.name !== 'Harbour floor') a.outline = clipTo({ r: [a.outline] }, o2)[0].r[0].map(p => p.map(Math.round)); }); }

  // ---- the four games
  const gar = B.game('gartic', -1560, 1430, 128, 169, { name: 'Gartic', pad: 300, place: 'the sail loft: the canvas is a real sail' });
  const cas = B.game('casino', 1900, 1130, 96, 5, { name: 'Casino', place: 'the old Exchange, where fish and ships were traded', pad: 300, spot: 60 });
  const maz = B.game('maze', 1960, -1360, -96, 98, { name: 'Maze', place: 'the salt pans: the walls are sluice boards that rise out of the pans' });
  const rou = B.game('roulette', -1430, -960, -192, 9, { name: 'Roulette', place: 'the turning basin, where ships were turned around on a wheel' });
  D.spots.square = [90, 900, 0];
  gar.hall(300, 'brick', [['s', 180, 260], ['n', -250, 200], ['e', -300, 0, 0, 0], ['w', 330, 240], ['w', -330, 180], ['w', -165, 260, 176, 320], ['n', -540, 200, 160, 330]], { sides: 'nsw', ruin: .35, beams: 5 });
  B.solid(rect(...gar.p(660, 0), 40, 1080, 169), 100, 560, 'wood', { t: 'hall' });
  cas.hall(430, 'stone', [['w', -60, 380, 0, 210], ['s', -240, 300, 0, 200], ['n', 330, 220], ['e', -430, 180], ['w', -150 + 330, 170, 224, 360], ['e', 180, 170, 224, 360], ...[-560, 200, 560].map(u => ['s', u, 130, 130, 330]), ...[-520, -180, 640].map(u => ['n', u, 130, 130, 330])], { ruin: .3, beams: 9, roof: [[-610, 420, 380, 560], [500, -380, 520, 620], [60, 560, 460, 300]] });

  // ---- square, streets
  B.path('Fish market', 'main', [[-560, 860, 0], [90, 900, 0], [760, 900, 0]], 460);
  B.path('Sail street', 'main', [[-560, 880, 0], [-800, 910, 128], [-1130, 800, 128]], 300);
  B.path('Exchange street', 'main', [[740, 900, 0], [990, 990, 96]], 420);
  B.path('Slipway', 'main', [[150, 520, 0], [70, 330, 0], [-60, -230, -192]], 420);
  B.path('Harbour floor road', 'main', [[-930, -960, -192], [-450, -760, -192], [250, -700, -192], [760, -960, -192], [1090, -1100, -96]], 320);
  B.path('Sluice steps', 'main', [[1650, 330, 96], [1640, 60, 0], [1560, -330, 0], [1560, -640, -96]], 280);
  B.path('Chandler lane', 'side', [[-1760, 740, 128], [-1840, 480, 0], [-1840, 60, 0], [-1690, -330, -192], [-1560, -560, -192]], 240);
  B.path('Low quay', 'side', [[-1840, 460, 0], [-1000, 560, 0], [-500, 640, 0]], 240);
  B.path('Net lane', 'side', [[-1230, 2050, 128], [-820, 1960, 128], [-470, 1880, 0], [300, 1830, 0], [760, 1960, 0], [1050, 2010, 96], [1540, 1960, 96]], 220);
  B.path('East quay', 'side', [[760, 640, 0], [1060, 330, 0], [1330, 40, 0], [1600, 0, 0], [2350, -60, 0], [2520, -330, 0], [2560, -620, -96]], 220);
  // ---- stairs and ramps
  B.stair([-700, 1100, 0], [-960, 1090, 128], 10, { kind: 'side', o: { nc: true } }); D.stairs.pop(); D.solids.pop();
  B.carve(rect(-760, 905, 270, 330, 7), 0, 128); B.stair([-625, 890, 0], [-895, 925, 128], 330);
  B.carve(rect(955, 955, 230, 460, 12), 0, 96); B.stair([845, 930, 0], [1065, 980, 96], 440);
  B.stair([20, 300, 0], [-100, -250, -192], 440);
  B.stair([-1850, 520, 0], [-1770, 790, 128], 250, { kind: 'side' }); 
  B.stair([-1815, 120, 0], [-1665, -400, -192], 240, { kind: 'side' });
  B.stair([-460, 1880, 0], [-740, 1925, 128], 220, { kind: 'side' });
  B.stair([780, 1965, 0], [980, 2000, 96], 220, { kind: 'side' });
  B.stair([1640, 0, 0], [1650, 215, 96], 320);
  B.stair([1555, -700, -96], [1560, -460, 0], 300);
  B.stair([2570, -650, -96], [2550, -430, 0], 220, { kind: 'side' });
  B.stair([850, -1010, -192], [1070, -1090, -96], 420);
  B.stair([930, -1790, -192], [1140, -1760, -96], 200, { kind: 'side' });
  B.path('Pilot path', 'side', [[1230, -1760, -96], [900, -1790, -192], [420, -1720, -192], [-260, -1540, -192], [-760, -1500, -192], [-1080, -1330, -192]], 220);

  // ---- landmark: the lighthouse, its lamp is turned to the sky
  const LX = -350, LY = -1930, LZ = -160;
  B.solid(ngon(LX, LY, 390, 13, .1, R), -300, -176, 'rock', { t: 'ground' }); B.solid(ngon(LX, LY, 330, 12, .06, R), -300, LZ, 'rock', { t: 'ground' });
  const TW = ngon(LX, LY, 226, 16), TI = ngon(LX, LY, 196, 16);
  for (const [a, b, m] of [[LZ - 20, 120, 'white0'], [120, 330, 'red0'], [330, 540, 'white0'], [540, 720, 'red0']]) D.solids.push({ r: [TW, TI], z0: a, z1: b, m, t: 'tower' });
  B.carve(rect(LX, LY + 210, 130, 90), LZ, LZ + 140);
  { // stairs inside, 1.7 turns
    const n = 34, a0 = rad(-60), da = rad(18.6), r0 = 62, r1 = 194, H = 880 / n; const P = (r, i) => [LX + Math.cos(a0 + da * i) * r, LY + Math.sin(a0 + da * i) * r];
    for (let i = 0; i < n; i++) { const am = a0 + da * (i + .5), len = 2 * 130 * Math.sin(da / 2), g = H / len, dx = -Math.sin(am), dy = Math.cos(am); B.solid([P(r0, i), P(r1, i), P(r1, i + 1), P(r0, i + 1)], 0, LZ + H * i + H / 2, 'stair', { s: { x: LX + Math.cos(am) * 128, y: LY + Math.sin(am) * 128, gx: g * dx, gy: g * dy }, th: 22, t: 'stair' }); }
    B.cyl(LX, LY, LZ, 62, 880, 'stone', { n: 10, t: 'tower' });
    const aE = a0 + da * n, open = rad(150), ring = []; for (let i = 0; i <= 18; i++) { const a = aE + (Math.PI * 2 - open) * i / 18; ring.push([LX + Math.cos(a) * 330, LY + Math.sin(a) * 330]); } for (let i = 18; i >= 0; i--) { const a = aE + (Math.PI * 2 - open) * i / 18; ring.push([LX + Math.cos(a) * 60, LY + Math.sin(a) * 60]); }
    B.solid(ring, 704, 720, 'wood', { t: 'tower' }); const ring2 = []; for (let i = 0; i <= 10; i++) { const a = aE - open * i / 10; ring2.push([LX + Math.cos(a) * 330, LY + Math.sin(a) * 330]); } for (let i = 10; i >= 0; i--) { const a = aE - open * i / 10; ring2.push([LX + Math.cos(a) * 196, LY + Math.sin(a) * 196]); } B.solid(ring2, 704, 720, 'wood', { t: 'tower' });
    for (let i = 0; i < 20; i++) { const a = i / 20 * 6.2832, b = (i + 1) / 20 * 6.2832; B.solid([[LX + Math.cos(a) * 324, LY + Math.sin(a) * 324], [LX + Math.cos(b) * 324, LY + Math.sin(b) * 324], [LX + Math.cos(b) * 330, LY + Math.sin(b) * 330], [LX + Math.cos(a) * 330, LY + Math.sin(a) * 330]], 720, 758, 'rail', { t: 'rail' }); }
    for (let i = 0; i < 6; i++) { const a = i / 6 * 6.28; B.cyl(LX + Math.cos(a) * 185, LY + Math.sin(a) * 185, 720, 9, 230, 'iron', { n: 6 }); }
    B.solid(ngon(LX, LY, 235, 12), 950, 974, 'red0', { t: 'tower' }); B.cyl(LX, LY, 720, 46, 170, 'glow', { nc: true }); B.lamp(LX, LY, 860, 9); D.deco.push({ k: 'beam', p: [LX, LY, 900], h: 1300, r: 60 });
    // window slits
    for (let i = 3; i < n; i += 5) { const a = a0 + da * i; B.carve(rect(LX + Math.cos(a) * 212, LY + Math.sin(a) * 212, 70, 34, a * 57.3), LZ + H * i + 40, LZ + H * i + 120, { only: s => s.t === 'tower' && s.r.length > 1 || s.t === 'tower' && s.z1 < 700 }); }
    D.spots.basket = [LX + Math.cos(aE + 1.6) * 265, LY + Math.sin(aE + 1.6) * 265, 720];
    // door of the guards at 144
    const i = (144 - LZ) / H, a = a0 + da * i; D.spots.gdoor = [LX + Math.cos(a) * 211, LY + Math.sin(a) * 211, 144, a * 57.2958]; B.carve(rect(D.spots.gdoor[0], D.spots.gdoor[1], 110, 116, a * 57.2958), 140, 290, { only: s => s.t === 'tower' && s.m !== 'stone' });
  }
  B.landmark('The lighthouse', [LX, LY, LZ], [452, 452, 1134], 'Red and white, on the rock in the old harbour mouth. The people turned its lamp upwards, to the thing that took their sea.');
  B.connection('Basket of the lighthouse', 'slow and safe', [D.spots.basket, [D.spots.basket[0], D.spots.basket[1], 2000]], { speed: 75, size: [110, 110, 90], note: 'Stairs to the lamp, then a basket on a rope through the clouds. The guards see everybody who goes in. It takes 17 seconds and comes only when it is called.' });

  // ---- the last pool, under the well: fallers land here
  const PX = 270, PY = -1290; const pool = ngon(PX, PY, 380, 15, .1, R);
  B.carve(pool, -272, -192); D.deco.push({ k: 'water', r: pool, z: -206 }); D.deco.push({ k: 'fall', p: [PX, PY, -206], h: 2200, r: 46 }); D.keep.push({ p: pool });
  D.areas.push({ name: 'The last pool', outline: pool.map(p => p.map(Math.round)), z: -272 });
  B.stair([PX - 150, PY + 170, -272], [PX - 270, PY + 330, -192], 260, { kind: 'side', z0: -400 }); B.stair([PX + 190, PY - 130, -272], [PX + 370, PY - 230, -192], 220, { kind: 'side', z0: -400 });
  B.connection('The Well of the Thirteenth', 'way down only', [[PX, PY, -272], [PX, PY, 2000]], { down: true, speed: 0, size: [700, 700, 70], note: 'The well in the plaza leaks. Its water falls into the last pool of the harbour. Jump in and you land in water, alive.' });
  D.spots.landing = [PX, PY];

  // ---- the wreck
  const wx = -130, wy = -290, wr = 24, W = (u, v) => { const c = Math.cos(rad(wr)), s = Math.sin(rad(wr)); return [wx - 370 + u * c - v * s, wy - 150 + u * s + v * c]; };
  const hull = k => [[-470, 0], [-400, -90], [-240, -145], [120, -150], [370, -120], [430, -95], [430, 95], [370, 120], [120, 150], [-240, 145], [-400, 90]].map(([u, v]) => W(u * (k ? .93 : 1), v * (k ? .8 : 1)));
  B.solid(hull(), -200, 24, 'hull', { t: 'ship' }); B.carve(hull(1), -186, 8, { only: s => s.t === 'ship' });
  B.solid(hull(1), -200, -186, 'wood', { t: 'ship' });
  B.carve(rect(...W(300, -120), 150, 120, wr), -186, -40, { only: s => s.t === 'ship' }); B.stair([...W(300, -190), -192], [...W(300, -120), -186], 130, { kind: 'secret', z0: -200 }); D.stairs.pop();
  B.carve(rect(...W(60, 40), 250, 90, wr), 0, 30, { only: s => s.t === 'ship' });
  B.stair([...W(-240, 40), -186], [...W(70, 40), 24], 80, { kind: 'secret', th: 20 }); B.solid(rect(...W(128, 40), 118, 80, wr), 8, 24, 'wood', { t: 'ship' });
  for (const [u, v, a, b] of [[-20, -148, 760, 14], [-20, 148, 760, 14], [428, 0, 14, 200]]) B.box(...W(u, v), 24, a * .82, b, 40, wr, 'hull', { t: 'ship' });
  B.box(...W(330, 0), 24, 180, 180, 110, wr, 'house1', { t: 'ship' });
  B.cyl(...W(-180, 0), 24, 18, 70, 'wood', { n: 8 }); D.keep.push({ p: rect(...W(-20, 0), 960, 360, wr) });
  B.carve(rect(...W(-60, 148), 260, 60, wr), 24, 70, { only: s => s.t === 'ship' });
  // fallen mast from the deck to the crane on the quay
  const m0 = [...W(-95, 112), 24], cr = [-420, 420, 176]; 
  B.path('Fallen mast', 'secret', [m0, [cr[0] - 50, cr[1] - 60, 176]], 50, { bridge: true, rail: false, th: 26, m: 'wood' }); D.paths.pop();
  B.box(cr[0], cr[1], 160, 190, 170, 16, 12, 'wood'); for (const [a, b] of [[-75, -65], [75, -65], [75, 65], [-75, 65]]) B.box(cr[0] + a, cr[1] + b, -10, 20, 20, 170, 12, 'wood'); B.box(cr[0] + 60, cr[1] + 60, 176, 50, 40, 34, 12, 'chest');
  B.secret('The mast', [[...W(300, -230), -192], [...W(200, 0), -186], [...W(-250, 40), -186], [...W(100, 40), 24], [cr[0], cr[1], 176]], 'In through the hole in the ship, up its stairs to the deck, over the fallen mast into the cabin of the old crane. A chest stands there. Out: drop down to the square.');

  // ---- secret 2: storm drain from the harbour floor to the yard behind the sail
  const drain = [[-1180, 180, -192], [-1230, 430, -192], [-1500, 640, -192], [-2050, 700, -150], [-2380, 900, -110], [-2470, 1080, 20], [-2480, 1290, 128]];
  B.tunnel(drain, 100, 112); B.solid(ngon(-1175, 170, 1, 3), -900, -899, 'rock');
  B.carve(rect(-1160, 250, 110, 260, 11), -192, -80);
  B.secret('The storm drain', [[-1160, 120, -192], ...drain], 'A round drain in the quay wall by the harbour floor. It comes out in the yard behind the sail, next to the way of the guards.');
  // ---- secret 3: ice cellar from the quay wall to behind the shop of the casino
  const ice = [[1130, 40, -192], [1350, 180, -192], [1900, 300, -192], [2550, 420, -140], [2850, 800, -60], [2840, 1240, 96]];
  B.tunnel(ice, 100, 112); B.carve(rect(1120, 40, 260, 104, 30), -192, -80);
  B.secret('The ice cellar', [[1000, -40, -192], ...ice], 'The fishermen kept their ice in a long cellar under the Exchange. In by the harbour floor, out behind the shop of the casino.');

  // ---- ways of the guards
  const gp = gar.p, cp = cas.p, mp = maz.p;
  const g0 = gp(-540, 430, 176), g1 = gp(-540, -430, 176); // platform behind the rows
  B.path('Gartic gallery', 'guard', [g0, gp(-540, 0, 176), g1], 150, { bridge: true, posts: 260 });
  const c0 = cp(-900, 180, 224), c1 = cp(900, 180, 224);
  B.path('Crane way', 'guard', [gp(-470, 0, 176), [-700, 1590, 304], [-150, 1500, 308], [420, 1560, 314], [860, 1420, 318], c0], 130, { bridge: true, posts: 300 });
  B.path('Casino bridge', 'guard', [c0, cp(-300, 150, 224), cp(300, 210, 224), c1], 130, { bridge: true, posts: 420, postm: 'stone' });
  const m2 = mp(790, 0, 240), m3 = mp(-790, 0, 240);
  B.path('Salt way', 'guard', [c1, [2880, 1230, 318], [2900, 900, 314], [2900, 400, 290], [2740, -100, 230], [2380, -420, 180], m2], 120, { bridge: true, posts: 280 });
  B.path('Maze bridge', 'guard', [m2, mp(0, 0, 240), m3], 100, { bridge: true, posts: 5000 });
  const bw = [[2060, -2170, 144], [1300, -2130, 144], [820, -2260, 144], [260, -2230, 144], [-40, -2020, 144]];
  B.path('East breakwater', 'guard', [m3, ...bw], 170, { full: -900, m: 'quayw' });
  const ringp = ngon(LX, LY, 330, 18), rin = ngon(LX, LY, 224, 18); D.solids.push({ r: [ringp, rin], z0: 128, z1: 144, m: 'guard', t: 'guard' });
  { const [x, y, z, a] = D.spots.gdoor; B.gate(x + Math.cos(rad(a)) * 24, y + Math.sin(rad(a)) * 24, z, 100, a + 90); }
  B.path('Sea gate bridge', 'guard', [[-650, -2010, 144], [-1010, -2130, 144]], 130, { bridge: true, th: 24 });
  B.path('West breakwater', 'guard', [[-1010, -2130, 144], [-1600, -2150, 144], [-2220, -1840, 144], [-2560, -1240, 144], [-2600, -650, 144]], 170, { full: -900, m: 'quayw' });
  B.wall([[-700, -2120, -192], [-1010, -2150, -192]], 250, 14, 'iron'); B.wall([[40, -2190, -192], [-130, -2140, -192]], 250, 14, 'iron');
  B.path('Pilot wall', 'guard', [[-2600, -650, 144], [-2590, -60, 190], [-2420, 420, 240], [-2060, 640, 260], [-1500, 660, 285], [-1050, 860, 304], g0].slice(0, 7), 120, { bridge: true, posts: 300 });
  B.path('Wheel balcony', 'guard', [[-2550, -980, 144], [-2230, -980, 100], [-1970, -960, 60]], 120, { bridge: true, posts: 240 }); B.solid(ngon(-1960, -960, 110, 9), 44, 60, 'guard', { t: 'guard' });
  // stairs of the guards, each with a door
  B.stair([-420, 1760, 0], [-560, 1610 - 20, 0], 10); D.solids.pop(); D.stairs.pop();
  B.stair([-1080, 1930, 128], [-800, 1545, 304], 110, { kind: 'guard', th: 20 }); B.gate(-1062, 1907, 134, 110, 36);
  B.stair([420, 1100 + 80, 0], [420, 1500, 314 - 104], 10); D.solids.pop(); D.stairs.pop();
  B.stair([1010, 1830, 96], [890, 1430, 318], 104, { kind: 'guard', th: 20 }); B.gate(1003, 1806, 108, 104, 17);
  B.stair([2010, -560, -96], [2300, -480, 178 - 60], 10); D.solids.pop(); D.stairs.pop();
  B.stair([2800, -960, -96], [2700, -500, 184], 104, { kind: 'guard', th: 20 }); B.gate(2794, -934, -80, 104, -12); B.path('Salt landing', 'guard', [[2700, -510, 184], [2620, -330, 200]], 104, { bridge: true });
  B.stair([-1930, -590, -192], [-2320, -620, 60], 104, { kind: 'guard', th: 20 }); B.gate(-1954, -592, -176, 104, 96); B.stair([-2310, -620, 54], [-2540, -640, 144], 104, { kind: 'guard', th: 20 });

  // ---- keep streets free, then let the town grow
  for (const p of D.paths) if (p.kind !== 'secret') for (const [i, a] of p.points.entries()) { if (!i) continue; const b = p.points[i - 1]; B.keepOut(bandOutline([b, a], p.width * (p.kind === 'guard' ? 1.05 : 1) + 10)); }
  for (const s of D.stairs) B.keepOut(bandOutline([s.start, s.end], s.width + 30));
  B.keepOut([[-520, 480], [-200, 420], [420, 450], [700, 600], [760, 1180], [500, 1390], [-420, 1330], [-600, 1050]]); // the square
  B.keepOut(rect(-2480, 1250, 190, 620)); B.keepOut(rect(2850, 1000, 150, 620)); B.keepOut(rect(cr[0], cr[1], 230, 210, 12)); B.keepOut(rect(...cas.p(-960, 0), 200, 1100, 5)); 
  B.keepOut(rect(1130, 80, 200, 200)); B.keepOut(rect(-1160, 200, 160, 300));
  B.keepOut(ngon(LX, LY, 420, 14)); B.keepOut(rect(1640, 110, 360, 260)); B.keepOut(rect(1570, -400, 340, 300));
  const F = (p, o) => B.fill(p, o);
  B.row([[-2300, 2250], [-1350, 2360], [-560, 2150], [250, 2150], [1000, 2330], [2100, 2290], [2700, 1980]], -1, { h: [240, 430], d: [150, 230] });
  F([[-640, 1980], [-560, 2180], [250, 2210], [820, 2380], [830, 2060], [300, 1950], [-440, 2000]], { h: [180, 330] });
  F([[-640, 1400], [-560, 1780], [820, 1840], [840, 1330], [560, 1400], [-420, 1350]], { h: [120, 215], n: 500 }); // stays under the crane way
  F([[850, 2100], [880, 2420], [2150, 2360], [2800, 1990], [2700, 1900]], { h: [170, 330] });
  F([[-2700, 1500], [-2740, 1900], [-2350, 2310], [-1300, 2420], [-900, 2300], [-900, 2150], [-2150, 2110]], { h: [160, 330] });
  F([[-2950, -300], [-2940, 830], [-2300, 800], [-2000, 700], [-2000, 250], [-2330, -320]], { h: [100, 190], n: 600 });
  F([[-1700, 180], [-1680, 420], [-560, 520], [-540, 330], [-1050, 360]], { h: [90, 170], w: [110, 200], d: [90, 150], n: 400 });
  F([[-1680, 600], [-1650, 740], [-1000, 790], [-560, 700], [-560, 640]], { h: [80, 150], w: [100, 180], d: [80, 130], n: 300 });
  F([[640, 460], [720, 640], [900, 640], [900, 420], [980, 300]], { h: [100, 190], d: [90, 150] });
  F([[1260, -390], [1240, -90], [2900, -200], [2830, -440], [1700, -470]], { h: [110, 210], n: 500 });
  F([[1200, 200], [1500, 30], [2900, 60], [2900, 200], [1900, 170]], { h: [90, 200], d: [70, 130], w: [100, 220], n: 500 });
  F([[2560, 0], [2950, 0], [2960, 600], [2560, 300]], { h: [100, 190], n: 200 });
  F([[1090, -1750], [1150, -2100], [1300, -2000], [1220, -1400]], { h: [80, 150], w: [90, 150], d: [80, 130], n: 60, m: 'wood' }); // sheds for the salt
  // ships that fell over, rocks, boats
  const boat = (x, y, l, r) => { const c = Math.cos(rad(r)), s = Math.sin(rad(r)), f = B.floorBelow(x, y, 1e4), o = [[-.5, 0], [-.3, -.17], [.35, -.16], [.5, -.1], [.5, .1], [.35, .16], [-.3, .17]].map(([u, v]) => [x + (u * c - v * s) * l, y + (u * s + v * c) * l]); if (D.keep.some(k => k.p && Math.hypot(0, 0) && 0)) return; B.solid(o, f - 10, f + l * .2, 'hull' + (R() < .5 ? '' : '2'), { t: 'ship' }); D.keep.push({ p: o }); };
  boat(620, -250, 330, 70); boat(820, 60, 220, 115); boat(-760, -1230 + 420, 10, 0); boat(-2060, -560 + 60, 200, 20); boat(700, -1420, 260, -35); boat(-420, -1130, 240, 160); boat(-900, -1700, 300, 12); boat(-2100, -1520, 330, 60); boat(820, -1980, 240, 5); boat(1340, -1930 + 60, 10, 0);
  B.scatter([[-2400, -1700], [900, -2000], [1000, -500], [-300, -200], [-1500, -200], [-2400, -400]], 60, (x, y) => B.rock(x, y, 14 + R() * 38, 10 + R() * 34, 'rock'));
  for (const p of [[-60, 60], [-520, 200], [420, 260]]) 0;
  // bollards and lanterns on the quay edge
  for (const [x, y] of [[-350, 560], [560, 560], [620, 1120], [-480, 1180], [90, 1310], [-980, 860], [-2000, 760], [1000, 1330], [1450, 330], [1430, -300], [2380, 40], [1160, -760], [1100, -1420], [-1720, 500], [-850, -780], [-1600, -520], [-700, -1500], [640, -760], [-560, 1780], [700, 1830], [1350, 2010], [-1300, 2000], [2700, -1500], [-1960, 100]]) if (!D.keep.some(k => k.house && 0)) B.lantern(x, y, 1);
  for (const [x, y] of [[-900, 270], [-200, 215], [250, 290], [480, 340], [1130, 90], [-1500, 170], [1400, -430]]) B.cyl(x, y, 0, 12, 34, 'iron', { n: 8 });
  // market stalls
  for (const [x, y, r] of [[-230, 1150, 8], [120, 1180, -4], [430, 1130, 12], [-330, 690, 70], [470, 760, 100]]) { B.box(x, y, 0, 150, 70, 38, r, 'counter'); B.box(x, y, 118, 180, 110, 8, r, 'cloth' + (Math.abs(r) % 3), { t: 'roof' }); for (const s of [-1, 1]) B.box(x + Math.cos(rad(r)) * 80 * s, y + Math.sin(rad(r)) * 80 * s, 0, 8, 8, 118, r, 'wood'); }
  // the angels' anchor: a risky way up
  const ax = 1010, ay = -260; const chain = [[ax, ay, -150], [ax - 60, ay + 40, 500], [ax - 160, ay + 90, 1200], [ax - 300, ay + 160, 2000]];
  B.solid(ngon(ax, ay, 100, 9, .15, R), -240, -168, 'gold', { t: 'anchor' }); B.box(ax + 20, ay, -200, 330, 46, 60, 30, 'gold', { t: 'anchor' }); B.box(ax + 20, ay, -200, 46, 330, 40, 30, 'gold', { t: 'anchor' });
  D.deco.push({ k: 'chain', pts: chain, r: 46 }); D.keep.push({ p: ngon(ax, ay, 190, 10) });
  B.connection('The anchor chain', 'risky', [[ax - 90, ay - 110, -192], ...chain.slice(1)], { speed: 110, size: [120, 120, 2150], note: 'The golden anchor of the angels stands in the mud. Climb from link to link, 20 to 25 seconds, in full view of the quay. Whoever falls, lands in the mud alive and starts again.' });
  D.keep.length = D.keep.length;
  // cliffs behind the town
  for (let i = 0; i < 26; i++) { const t = i / 25, k = [[-3110, -330], [-3050, 1550], [-2630, 2400], [-1300, 2590], [200, 2430], [1400, 2570], [2850, 2330], [3140, 900], [3050, -330]], f = t * 7.999, a = k[f | 0], b = k[(f | 0) + 1], q = f % 1; B.solid(ngon(a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q, 150 + R() * 60, 7, .25, R, R() * 6), -900, 230 + R() * 420, 'cliff', { t: 'cliff', out: true }); }

  B.label('Fish market', 90, 900, 260, 1.2); B.label('Casino', ...cas.p(0, 0), 620, 1.5); B.label('Gartic', ...gar.p(0, 0), 560, 1.5); B.label('Maze', ...maz.p(0, 0), 260, 1.5); B.label('Roulette', -1430, -960, 60, 1.5); B.label('Lighthouse', LX, LY, 1060, 1.6); B.label('The wreck', ...W(0, 0), 170, 1); B.label('The last pool', PX, PY, -60, 1);
  D.starts = { prisoner: [90, 760, 0, 110], guard: [150, 1520, 310, -90] };
  D.planLabels = [[90, 860, 'Fish market|main square'], [LX - 20, LY - 440, 'lighthouse'], [PX, PY - 170, 'last pool', 60], [ax + 60, ay - 250, 'anchor chain', 60], [-430, -590, 'the wreck', 60], [-2350, 2110, 'Sail hill'], [2560, 300, ''], [600, -480, 'Harbour floor', 80], [-2380, 60, 'Low quay'], [2150, -330, 'East quay'], [1450, -2010, 'Salt flats'], [-1780, -2050, 'West breakwater', 60]];
  D.sectionLabels = [[[-1430, 300], 'Low quay', 330], [[LX, LY], 'lighthouse', 1090], [[PX, PY], 'last pool', -420], [[1010, -260], 'anchor', 40], [[1920, -100], 'East quay', 330]];
  D.views = [['air', -2500, -3100, 1440, 53, -23], ['air2', 3000, 2900, 1440, -137, -23], ['square', -420, 700, 70, -20, 4], ['basin', 60, 420, 76, -100, 0], ['guard', -100, 1500, 378, -80, -12], ['roulette', -1960, -1080, 124, 0, -14], ['maze', 1960, -1360, 210, 110, -14], ['casino', 1500, 1250, 390, -20, -14], ['gartic', -1040, 1330, 370, 169, -12], ['light', 500, -900, -120, -130, 12], ['quay', -1840, 250, 70, -10, 3]];
  D.section = { a: [-1560, 2400], b: [-1560, 2400], line: [[-1500, 2350], [-1430, -200], [-1430, -1080], [-350, -1930], [270, -1290], [1010, -260], [1960, -1360], [1900, 1130], [1850, 2250]] };
  ["Story: the angels lifted their island, the sea went up with it in one night and became the clouds. That is why ships lie on dry ground and why the lamp of the lighthouse points up.",
    "Feeling: wet, dark, cold green-grey light from above, warm small lamps. Wood, tar, rust, brick, fish nets, barnacles on every wall below z = 0. A line of old water on all walls at z = -10.",
    "The only gold is the anchor of the angels, the only white is the salt. So the sanctuary is always the thing that does not belong here.",
    "Lighthouse: round stairs inside, 1.8 turns from z = -160 to 720, 132 wide, inner radius 62, outer radius 194. At z = 144 a guard door opens to the breakwater.",
    "The wheel of the Roulette is a real turning wheel for ships, let it move slowly between two rounds.",
    "Salt flats: shallow mirror of water, 2 deep, looks good and costs little.",
    "The breakwater is solid down to the ground. The gap west of the lighthouse is closed with an iron sea gate, behind it the ground ends and you see clouds below.",
    "Fps: the basin is open, most of the town is seen at once. Keep the houses simple on the side that looks at the basin, and use fog from about 900.",
    "The heights in this file are floors. Guard ways are slabs 14 to 24 thick with rails 38 high.",
    "The walls of the maze are drawn 110 high, because the brief gives no height. The view of the guards was checked with walls that high and a sample maze.",
    "Golden bars in the model = doors only for guards, at the foot of every guard stair. Every guard way has rails where there is a drop.",
    "No fall damage in the landing place (trigger). Everybody who jumps from the sanctuary into the well is put above it, so nobody can miss it.",
    "The ways up are only drawn, the lift and the climb must be built and tested in the game. In the model, key E carries you up.",
    "Colours, houses and roofs in the model are placeholders. The outline, floor heights, streets, stairs, doors and guard ways are the design."].forEach(B.note);
  return B.done();
}
