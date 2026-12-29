// Builder: a layout file calls these, the result is plain data (solids, looks, areas, games, paths ...).
import { createRequire } from 'module';
const pc = createRequire(import.meta.url)('polygon-clipping');
import { inside, nearest, topAt } from './core.js';
export const rad = d => d * Math.PI / 180;
export function rng(seed) { let a = seed >>> 0; return () => { a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
export const rect = (x, y, w, d, rot = 0) => { const c = Math.cos(rad(rot)), s = Math.sin(rad(rot)); return [[-w / 2, -d / 2], [w / 2, -d / 2], [w / 2, d / 2], [-w / 2, d / 2]].map(([a, b]) => [x + a * c - b * s, y + a * s + b * c]); };
export const ngon = (x, y, r, n = 14, rough = 0, R = Math.random, a0 = 0) => Array.from({ length: n }, (_, i) => { const a = a0 + i / n * Math.PI * 2, q = r * (1 + rough * (R() * 2 - 1)); return [x + Math.cos(a) * q, y + Math.sin(a) * q]; });
const close = r => [...r, r[0]], rings = mp => mp.map(p => p.map(r => r.slice(0, -1).map(q => [q[0], q[1]])));
const area = r => { let a = 0; for (let i = 0, j = r.length - 1; i < r.length; j = i++) a += r[j][0] * r[i][1] - r[i][0] * r[j][1]; return a / 2; };
export const diff = (rs, ...cut) => rings(pc.difference([rs.map(close)], ...cut.map(c => [close(c)])));
export const clip = (rs, c) => rings(pc.intersection([rs.map(close)], [close(c)]));
export const overlap = (a, b) => rings(pc.intersection([close(a)], [close(b)])).reduce((s, p) => s + Math.abs(area(p[0])), 0);
export function band(pts, w) { // outline pieces of a wide line, corners fitted
  const n = pts.length, L = [], R = [];
  for (let i = 0; i < n; i++) {
    const d = (a, b) => { const x = b[0] - a[0], y = b[1] - a[1], l = Math.hypot(x, y) || 1; return [x / l, y / l]; };
    const a = i ? d(pts[i - 1], pts[i]) : d(pts[0], pts[1]), b = i < n - 1 ? d(pts[i], pts[i + 1]) : a;
    let nx = -(a[1] + b[1]), ny = a[0] + b[0]; const l = Math.hypot(nx, ny) || 1; nx /= l; ny /= l;
    const k = Math.min(1.6, 1 / Math.max(0.3, nx * -a[1] + ny * a[0])) * w / 2;
    L.push([pts[i][0] + nx * k, pts[i][1] + ny * k]); R.push([pts[i][0] - nx * k, pts[i][1] - ny * k]);
  }
  return Array.from({ length: n - 1 }, (_, i) => [R[i], R[i + 1], L[i + 1], L[i]]);
}
export const bandOutline = (pts, w) => { const b = band(pts, w); return [...b.map(q => q[0]), b[b.length - 1][1], ...b.map(q => q[2]).reverse(), b[0][3]]; };

export function maker(info) {
  const R = rng(info.seed || 7);
  const D = { ...info, solids: [], deco: [], lamps: [], areas: [], games: [], paths: [], stairs: [], landmarks: [], connections: [], notes: [], secrets: [], labels: [], keep: [], spots: {} };
  const B = { D, R };
  const slope = (a, b) => { const dx = b[0] - a[0], dy = b[1] - a[1], l2 = dx * dx + dy * dy || 1, g = (b[2] - a[2]) / l2; return { x: a[0], y: a[1], gx: g * dx, gy: g * dy }; };
  B.solid = (outline, z0, z1, m, o = {}) => { const s = { r: Array.isArray(outline[0][0]) ? outline : [outline], z0, z1, m, ...o }; D.solids.push(s); return s; };
  // natural edges: every side gets extra points that are pushed around
  B.rough = (pts, amp = 28, step = 170, keep = []) => { const o = []; pts.forEach((p, i) => { const q = pts[(i + 1) % pts.length], l = Math.hypot(q[0] - p[0], q[1] - p[1]), n = Math.max(1, Math.round(l / step)); o.push(p); if (keep.includes(i)) return; for (let k = 1; k < n; k++) { const t = (k + (R() - .5) * .5) / n, a = (R() * 2 - 1) * amp; o.push([p[0] + (q[0] - p[0]) * t - (q[1] - p[1]) / l * a, p[1] + (q[1] - p[1]) * t + (q[0] - p[0]) / l * a]); } }); return o; };
  B.ground = (name, pts, z, m = 'pave', o = {}) => { D.areas.push({ name, outline: pts.map(p => p.map(Math.round)), z, hidden: o.hidden }); return B.solid(pts, o.z0 ?? info.deep ?? -900, z, m, { t: 'ground', ...o }); };
  B.box = (x, y, z0, w, d, h, rot = 0, m = 'wood', o = {}) => B.solid(rect(x, y, w, d, rot), z0, z0 + h, m, o);
  B.cyl = (x, y, z0, r, h, m = 'stone', o = {}) => B.solid(ngon(x, y, r, o.n || 12, 0, R, o.a0 || 0), z0, z0 + h, m, o);
  // take a room, door, trench or tunnel out of everything that is there
  B.carve = (poly, za, zb, o = {}) => {
    const out = [];
    for (const s of D.solids) {
      if ((o.only && !o.only(s)) || s.r[0].length < 3) { out.push(s); continue; }
      const lo = s.th ? -1e9 : s.z0, hi = s.s ? 1e9 : s.z1;
      if (hi <= za || lo >= zb) { out.push(s); continue; }
      const cut = clip(s.r, poly); if (!cut.length) { out.push(s); continue; }
      for (const p of diff(s.r, poly)) out.push({ ...s, r: p });
      if (s.th || s.s) { if (o.slopes === false) for (const p of cut) out.push({ ...s, r: p }); continue; }
      for (const p of cut) { if (s.z0 < za) out.push({ ...s, r: p, z1: za, s: undefined, ...(o.fm ? { m: o.fm } : {}) }); if (s.z1 > zb) out.push({ ...s, r: p, z0: zb }); }
    }
    D.solids = out;
  };
  B.stair = (a, b, w, o = {}) => { // one straight flight
    D.stairs.push({ start: a.map(Math.round), end: b.map(Math.round), width: w, kind: o.kind || 'main' });
    const run = Math.hypot(b[0] - a[0], b[1] - a[1]), g = Math.abs(b[2] - a[2]) / run; if (g > 0.72) (D.steep ||= []).push('steep stair ' + g.toFixed(2) + ' at ' + a);
    const lo = Math.min(a[2], b[2]);
    if (o.dig !== false) B.carve(band([a, b], w)[0], lo, Math.max(a[2], b[2]), { only: s => s.t === 'ground' });
    return B.solid(band([a, b], w)[0], o.z0 ?? lo - 40, a[2], o.m || 'stair', { s: slope(a, b), t: o.kind === 'guard' ? 'guard' : 'stair', steps: { a, b, w }, ...(o.th ? { th: o.th } : {}), ...o.o });
  };
  // kind main/side: only marked on the ground. bridge: true = a real slab. full = solid down to z0
  B.path = (name, kind, pts, w, o = {}) => {
    D.paths.push({ name, kind, points: pts.map(p => p.map(Math.round)), width: w });
    if (!o.bridge && !o.full) return;
    const q = band(pts, w);
    q.forEach((poly, i) => { const a = pts[i], b = pts[i + 1], flat = Math.abs(a[2] - b[2]) < 0.5;
      B.solid(poly, o.full ?? 0, a[2], o.m || (kind === 'guard' ? 'guard' : 'wood'), { s: flat ? undefined : slope(a, b), t: kind, ...(o.full == null ? flat ? { z0: a[2] - (o.th || 16) } : { th: o.th || 16 } : {}) }); });
    if (o.rail !== false) B._rail = (B._rail || []).concat([{ q, pts, kind }]);
    if (o.posts) for (let i = 0; i < pts.length - 1; i++) { const a = pts[i], b = pts[i + 1], l = Math.hypot(b[0] - a[0], b[1] - a[1]), n = Math.max(1, Math.round(l / o.posts)); for (let k = i ? 0 : 1; k < n; k++) { const t = k / n; B.later.push(() => B.post(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t - (o.th || 16), o.postm || 'wood', w * .36, Math.atan2(b[1] - a[1], b[0] - a[0]) * 57.3)); } }
  };
  B.later = [];
  const floorBelow = (x, y, z) => { let t = -1e9; for (const s of D.solids) if (!s.nc && !s.rise) { const h = topAt(s, x, y); if (h <= z + 1 && h > t && inside(s.r, x, y)) t = h; } return t; };
  B.floorBelow = floorBelow;
  B.post = (x, y, z, m, off, rot) => { for (const s of [-1, 1]) { const px = x - Math.sin(rad(rot)) * off * s, py = y + Math.cos(rad(rot)) * off * s; const f = floorBelow(px, py, z - 40); if (f < -800 || D.keep.some(k => !k.house && inside([k.p], px, py))) continue; B.box(px, py, f, 20, 20, z - f, rot, m); } };
  B.gate = (x, y, z, w, rot, h = 120) => { B.box(x, y, z, w, 10, h, rot, 'gate', { gate: true }); };
  B.lamp = (x, y, z, s = 1, c = 'lamp') => D.lamps.push([x, y, z, s, c]);
  B.lantern = (x, y, s = 1) => { const f = floorBelow(x, y, 1e4); B.box(x, y, f, 8, 8, 110, 20, 'iron'); B.box(x, y, f + 110, 20, 20, 24, 20, 'glow', { nc: true }); B.lamp(x, y, f + 122, s); };
  B.wall = (pts, h, th, m = 'wall', o = {}) => band(pts, th).forEach((q, i) => B.solid(q, o.z0 ?? Math.min(pts[i][2] ?? 0, pts[i + 1][2] ?? 0), (o.top != null ? o.top : (pts[i][2] ?? 0) + h * (o.ruin ? 1 - R() * o.ruin : 1)), m, o));
  // ---------- houses
  B.keepOut = (p, house) => D.keep.push({ p, house });
  B.house = (x, y, w, d, rot, h, o = {}) => {
    const p = rect(x, y, w, d, rot), deepF = o.front, pad = rect(x, y, w + 10, d + 10, rot);
    if (!o.force) { for (const k of D.keep) if (overlap(pad, k.p) > 30) return null; }
    let base = 1e9, topB = -1e9; for (const q of [...p, [x, y]]) { const f = floorBelow(q[0], q[1], o.max ?? 1e4); base = Math.min(base, f); topB = Math.max(topB, f); }
    if (base < -800 || topB - base > (o.tol ?? 60)) return null;
    B.keepOut(p, true); const z = deepF ? base : topB; if (deepF) h += topB - base; const m = o.m || 'house' + (R() * 4 | 0), c = Math.cos(rad(rot)), s = Math.sin(rad(rot)), P = (u, v) => [x + u * c - v * s, y + u * s + v * c];
    const ruin = o.ruin ?? (R() < (info.ruin ?? .3));
    if (ruin) { // four broken walls, open to the sky
      const hh = [h * (.35 + R() * .5), h * (.2 + R() * .6), h * (.35 + R() * .6), h * (.15 + R() * .5)], T = 18;
      [[0, -d / 2 + T / 2, w, T], [w / 2 - T / 2, 0, T, d - 2 * T], [0, d / 2 - T / 2, w, T], [-w / 2 + T / 2, 0, T, d - 2 * T]].forEach(([u, v, a, b], i) => { const long = Math.max(a, b), n = Math.max(2, Math.round(long / 70)); for (let k = 0; k < n; k++) { const t = (k + .5) / n - .5, q = P(u + (a > b ? t * a : 0), v + (a > b ? 0 : t * b)); B.box(...q, base, a > b ? a / n + .5 : a, a > b ? b : b / n + .5, z - base + hh[i] * (.7 + R() * .45), rot, m, { t: 'house' }); } });
      const q = P((R() - .5) * w * .3, (R() - .5) * d * .3); B.solid(ngon(q[0], q[1], Math.min(w, d) * .3, 7, .3, R), z, z + 20 + R() * 30, 'rubble', { t: 'house' });
    } else {
      B.solid(p, base, z + h, m, { t: 'house' });
      const upper = R() < .55 && h > 170; if (upper) B.solid(rect(x, y, w + 22, d + 22, rot), z + h * .55, z + h, m, { t: 'house' });
      const e = upper ? 30 : 14, W2 = w / 2 + e, D2 = d / 2 + e, along = w > d, rh = (along ? d : w) * (.38 + R() * .3);
      const f = (pts, a, b) => B.solid(pts.map(q => P(...q)), z + h, z + h + 6, o.roof || 'roof' + (R() * 3 | 0), { s: slope([...P(...a), 0], [...P(...b), rh]), t: 'house', roof: 1 });
      if (R() < .85) { if (along) { f([[-W2, -D2], [W2, -D2], [W2, 0], [-W2, 0]], [0, -D2], [0, 0]); f([[-W2, 0], [W2, 0], [W2, D2], [-W2, D2]], [0, D2], [0, 0]); } else { f([[-W2, -D2], [0, -D2], [0, D2], [-W2, D2]], [-W2, 0], [0, 0]); f([[0, -D2], [W2, -D2], [W2, D2], [0, D2]], [W2, 0], [0, 0]); } }
      if (R() < .5) { const q = P((R() - .5) * w * .5, (R() - .5) * d * .5); B.box(q[0], q[1], z + h, 34, 34, rh + 40, rot, 'stone', { t: 'house' }); }
    }
    const n = o.windows === false ? 0 : Math.floor(w / 85), fl = Math.floor(h / 105);
    if (!ruin) for (const side of [-1, 1]) for (let i = 0; i < n; i++) for (let k = 0; k < fl; k++) if (R() < .75) D.deco.push({ k: 'win', p: [...P((i + .5) / n * w - w / 2, side * (d / 2 + (k * 105 + 100 > h * .55 ? 12 : 1))), z + 50 + k * 105], w: 34, h: 50, rot: rot + (side > 0 ? 180 : 0), door: k === 0 && i === (n >> 1) });
    return { x, y, z, h, w, d, rot };
  };
  B.clipTo = (s, o) => clip(s.r, o).map(r => ({ ...s, r }));
  // houses along a line. side 1 = left of the line. Every house a bit different
  B.row = (pts, side, o = {}) => {
    const { h = [150, 280], w = [150, 280], d = [150, 240], gap = [4, 40], back = 0, turn = 7 } = o, u = a => a[0] + R() * (a[1] - a[0]);
    for (let i = 0; i < pts.length - 1; i++) {
      const a = pts[i], b = pts[i + 1], L = Math.hypot(b[0] - a[0], b[1] - a[1]), rot = Math.atan2(b[1] - a[1], b[0] - a[0]), nx = -Math.sin(rot) * side, ny = Math.cos(rot) * side; let t = 0;
      while (t < L - 90) { const ww = Math.min(u(w), L - t), dd = u(d), m = t + ww / 2, off = dd / 2 + back + R() * 22; let done = null;
        for (const k of [1, .75, .55]) { done = B.house(a[0] + Math.cos(rot) * (t + ww * k / 2) + nx * off, a[1] + Math.sin(rot) * (t + ww * k / 2) + ny * off, ww * k, dd * k, rot * 57.2958 + (side > 0 ? 180 : 0) + (R() * 2 - 1) * turn, u(h), o); if (done) { t += ww * k + u(gap); break; } }
        if (!done) t += 45; }
    }
  };
  // fills a quarter with houses, each turned like the nearest street, biggest first
  B.fill = (poly, o = {}) => {
    const { n = 400, h = [130, 280], w = [150, 290], d = [140, 230], turn = 9 } = o, u = a => a[0] + R() * (a[1] - a[0]), xs = poly.map(p => p[0]), ys = poly.map(p => p[1]), x0 = Math.min(...xs), y0 = Math.min(...ys), x1 = Math.max(...xs), y1 = Math.max(...ys);
    const seg = D.paths.filter(p => p.kind === 'main' || p.kind === 'side').flatMap(p => p.points.slice(1).map((q, i) => [p.points[i], q]));
    for (let k = 0; k < n; k++) { const x = x0 + R() * (x1 - x0), y = y0 + R() * (y1 - y0); if (!inside([poly], x, y)) continue; let bd = 1e9, rot = o.rot ?? 0; if (o.rot == null) for (const [a, b] of seg) { const [dd] = nearest([[a, b]], x, y); if (dd < bd) { bd = dd; rot = Math.atan2(b[1] - a[1], b[0] - a[0]) * 57.2958; } } const q = k < n * .4 ? 1 : k < n * .75 ? .75 : .55; B.house(x, y, u(w) * q, u(d) * q, rot + (R() * 2 - 1) * turn, u(h) * (.6 + .4 * q), o); } };
  // scattered rocks, broken things
  B.scatter = (poly, n, f) => { const xs = poly.map(p => p[0]), ys = poly.map(p => p[1]), x0 = Math.min(...xs), y0 = Math.min(...ys), x1 = Math.max(...xs), y1 = Math.max(...ys); let k = 0; for (let i = 0; i < n * 12 && k < n; i++) { const x = x0 + R() * (x1 - x0), y = y0 + R() * (y1 - y0); if (!inside([poly], x, y) || D.keep.some(q => inside([q.p], x, y) || nearest([q.p], x, y)[0] < 60)) continue; f(x, y); k++; } };
  B.rock = (x, y, r, h, m = 'rock') => { const f = floorBelow(x, y, 1e4); if (f < -800) return; B.solid(ngon(x, y, r, 7, .25, R, R() * 6), f - 30, f + h, m, { t: 'rock' }); if (h > 50) B.solid(ngon(x + r * .1, y, r * .62, 6, .25, R, R() * 6), f, f + h * 1.45, m, { t: 'rock' }); };
  // ---------- the four games, with their fixed sizes
  const SIZE = { casino: [1640, 1400], gartic: [1240, 1020], roulette: [880, 880], maze: [1408, 1408] };
  B.game = (kind, x, y, z, rot, o = {}) => {
    const [L, W] = SIZE[kind], c = Math.cos(rad(rot)), s = Math.sin(rad(rot)), p = (u, v, zz) => [x + u * c - v * s, y + u * s + v * c, ...(zz == null ? [] : [z + zz])];
    const foot = kind === 'roulette' ? ngon(x, y, 440, 24) : rect(x, y, L, W, rot), G = { kind, x, y, z, rot, L, W, p, foot };
    const bx = (u, v, zz, a, b, h, m, t = 0, oo) => B.box(...p(u, v), z + zz, a, b, h, rot + t, m, { t: 'game', ...oo });
    D.games.push({ name: o.name || kind, kind, middle: [x, y, z], turn: rot, size: [L, W], place: o.place }); D.keep.push({ p: kind === 'roulette' ? ngon(x, y, 520, 20) : rect(x, y, L + (o.pad ?? 70), W + (o.pad ?? 70), rot) });
    D.spots[kind] = { p: p(0, o.spot ?? 0, 0), foot };
    if (kind === 'casino') {
      B.solid(foot, z - 6, z + 2, 'carpet', { t: 'gamefloor' });
      for (const v of [-520, -330]) for (let i = 0; i < 7; i++) bx(-640 + i * 105, v, 2, 62, 46, 78, 'slot');
      const [a, b] = p(430, -330); B.solid(ngon(a, b, 120, 12), z + 2, z + 38, 'felt', { t: 'game' }); B.solid(ngon(a, b, 48, 12), z + 38, z + 46, 'gold', { t: 'game' });
      for (const u of [-460, -120, 220]) { const [q, w] = p(u, 300); B.solid(ngon(q, w, 92, 9), z + 2, z + 36, 'felt', { t: 'game' }); }
      for (let i = 0; i < 5; i++) bx(-60, 520 + i * 26 - 0, 2, 1180, 20, 4, i % 2 ? 'track1' : 'track2');
      bx(690, 60, 2, 60, 360, 44, 'counter'); bx(780, 60, 2, 30, 360, 120, 'shelf');
      for (const [t, u, v] of [['slot machines', -300, -430], ['roulette table', 430, -330], ['blackjack', -120, 300], ['animal race', -60, 570], ['shop', 700, 60]]) D.labels.push({ t, p: p(u, v, 120), s: .55 });
    } else if (kind === 'gartic') {
      B.solid(foot, z - 6, z + 2, 'floor2', { t: 'gamefloor' });
      bx(596, 0, 30, 24, 720, 330, 'canvas'); bx(590, 0, 0, 40, 780, 30, 'wood');
      for (let r = 0; r < 3; r++) for (let i = 0; i < 12; i++) bx(-240 + r * 130, (i - 5.5) * 74, 2, 44, 50, 12, 'seat');
      bx(470, 330, 2, 50, 50, 44, 'counter'); D.labels.push({ t: 'canvas', p: p(560, 0, 390), s: .6 });
    } else if (kind === 'roulette') {
      for (let i = 0; i < 12; i++) { const a0 = i / 12 * Math.PI * 2 + rad(rot), a1 = a0 + Math.PI / 6, q = [[x + Math.cos(a0) * 90, y + Math.sin(a0) * 90]]; for (let k = 0; k <= 4; k++) { const a = a0 + (a1 - a0) * k / 4; q.push([x + Math.cos(a) * 438, y + Math.sin(a) * 438]); } q.push([x + Math.cos(a1) * 90, y + Math.sin(a1) * 90]); B.solid(q, z - 6, z + 6, 'field' + i % 3, { t: 'gamefloor' }); D.labels.push({ t: '' + (i + 1), p: [x + Math.cos(a0 + Math.PI / 12) * 330, y + Math.sin(a0 + Math.PI / 12) * 330, z + 40], s: .45 }); }
      B.solid(ngon(x, y, 88, 12), z - 6, z + 14, 'gold', { t: 'game' });
    } else {
      B.solid(foot, z - 6, z + 2, 'mazefloor', { t: 'gamefloor' });
      const N = 11, S = 128, seen = new Set(['5,0']), open = new Set(), st = [[5, 0]], rr = rng(o.mazeSeed || 5);
      while (st.length) { const [i, j] = st[st.length - 1], n = [[1, 0], [-1, 0], [0, 1], [0, -1]].map(([a, b]) => [i + a, j + b]).filter(([a, b]) => a >= 0 && b >= 0 && a < N && b < N && !seen.has(a + ',' + b)); if (!n.length) { st.pop(); continue; } const q = n[rr() * n.length | 0]; seen.add(q + ''); open.add([i + ',' + j, q + ''].sort().join('|')); st.push(q); }
      for (let i = 0; i < N; i++) for (let j = 0; j < N; j++) for (const [a, b] of [[1, 0], [0, 1]]) { if (i + a >= N || j + b >= N || open.has([i + ',' + j, (i + a) + ',' + (j + b)].sort().join('|')) || rr() < .12) continue; bx((i - 5 + a / 2) * S, (j - 5 + b / 2) * S, 2, a ? 10 : S + 10, a ? S + 10 : 10, 110, 'mazewall', 0, { rise: true }); }
      for (let i = 0; i < N; i++) for (let j = 0; j < N; j++) if ((i + j) % 2) bx((i - 5) * S, (j - 5) * S, 0, S, S, 3, 'mazefloor2', 0, { t: 'gamefloor' });
    }
    // walls around a game: doors = [[side, along, width, from, to]]
    G.hall = (h, m, doors, oo = {}) => {
      const T = 24, l = L / 2 + (oo.gap ?? 30), w = W / 2 + (oo.gap ?? 30), S = { e: [[l, -w - T / 2], [l, w + T / 2]], w: [[-l, w + T / 2], [-l, -w - T / 2]], n: [[l, w], [-l, w]], s: [[-l, -w], [l, -w]] };
      for (const k of oo.sides || 'nesw') { const [a, b] = S[k], len = Math.hypot(a[0] - b[0], a[1] - b[1]), n = Math.round(len / 150);
        for (let i = 0; i < n; i++) { const q0 = i / n, q1 = (i + 1) / n, f = t => p(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t), hh = h * (1 - R() * (oo.ruin ?? 0)); B.solid(band([f(q0), f(q1)], T)[0], z - 40, z + hh, m, { t: 'hall' }); } }
      for (const [k, at, ww, z0 = 0, z1 = 170] of doors) { const v = k === 'e' ? [l, at] : k === 'w' ? [-l, at] : k === 'n' ? [at, w] : [at, -w], al = k === 'e' || k === 'w'; B.carve(rect(...p(...v), al ? 90 : ww, al ? ww : 90, rot), z + z0, z + z1, { only: s => s.t === 'hall' }); if (!z0) D.labels.length; }
      if (oo.beams) for (let i = 0; i < oo.beams; i++) { const u = ((i + .5) / oo.beams - .5) * L, br = R() < .25; bx(u, br ? W * .2 : 0, h - 20, 26, (W + 80) * (br ? .6 : 1), 26, 'wood', 0, { t: 'roof' }); }
      if (oo.roof) for (let i = 0; i < oo.roof.length; i++) { const [u, v, a, b] = oo.roof[i]; bx(u, v, h + 6, a, b, 14, 'roof1', 0, { t: 'roof' }); }
    };
    return G;
  };
  B.landmark = (name, pos, size, note) => D.landmarks.push({ name, position: pos, size, note });
  B.connection = (name, kind, pts, o = {}) => D.connections.push({ name, kind, position: pts[0].map(Math.round), top: pts[pts.length - 1].map(Math.round), size: o.size, ride: { pts, speed: o.speed || 100 }, down: o.down, note: o.note });
  B.secret = (name, pts, text) => { D.secrets.push({ name, text }); D.paths.push({ name, kind: 'secret', points: pts.map(p => p.map(Math.round)), width: 72 }); };
  B.tunnel = (pts, w, h) => { B.trench(pts, w, h, 'secret', 'secret'); };
  // a street dug into the ground, open to the sky when h is large. It keeps the heights of its points
  B.dig = (pts, w, m = 'trench') => { pts.forEach((p, i) => { if ((i && Math.abs(pts[i - 1][2] - p[2]) < 1) || !i || i === pts.length - 1) B.carve(B.rough(ngon(p[0], p[1], w * .56, 9, .08, R, R()), 10, 90), p[2], 2000, { only: s => s.t === 'ground', fm: m }); }); B.trench(pts, w, 900, m, 'ground'); };
  B.trench = (pts, w, h, m, t) => { band(pts, w).forEach((q, i) => { const a = pts[i], b = pts[i + 1], lo = Math.min(a[2], b[2]), hi = Math.max(a[2], b[2]); B.carve(q, lo, hi + h, { slopes: false, ...(t === 'ground' ? { fm: m } : {}) }); if (hi > lo) B.solid(q, lo - 30, a[2], m, { s: slope(a, b), t }); }); };
  B.note = t => D.notes.push(t);
  B.label = (t, x, y, z, s = 1) => D.labels.push({ t, p: [x, y, z], s });
  // streets, stairs and guard ways stay free of houses
  B.reserve = () => { for (const p of D.paths) if (p.kind !== 'secret') p.points.forEach((b, i) => { if (i) B.keepOut(bandOutline([p.points[i - 1], b], p.width * (p.kind === 'guard' ? 1.05 : 1) + 10)); }); for (const s of D.stairs) B.keepOut(bandOutline([s.start, s.end], s.width + 30)); };
  // stairs of the guards: straight flight with a door at the foot, a short landing at the top
  B.guardStair = (a, b, w = 104, land = 78) => { const l = Math.hypot(b[0] - a[0], b[1] - a[1]), ux = (b[0] - a[0]) / l, uy = (b[1] - a[1]) / l, t = 26 / (l - land), e = [b[0] - ux * land, b[1] - uy * land, b[2]]; B.stair(a, e, w, { kind: 'guard', th: 20 }); B.solid(rect((e[0] + b[0]) / 2, (e[1] + b[1]) / 2, land, w, Math.atan2(uy, ux) * 57.3), b[2] - 16, b[2], 'guard', { t: 'guard' }); B.gate(a[0] + ux * 26, a[1] + uy * 26, a[2] + (b[2] - a[2]) * t, w, Math.atan2(uy, ux) * 57.3 + 90); };
  B.trim = floor => { D.solids = D.solids.flatMap(s => s === floor ? [s] : B.clipTo(s, floor.r[0])); D.areas = D.areas.flatMap(a => { const c = B.clipTo({ r: [a.outline] }, floor.r[0]); return c.length ? [{ ...a, outline: c[0].r[0].map(p => p.map(Math.round)) }] : []; }); };
  B.cliffs = (pts, n, h = [230, 650], r = [150, 210], z0 = -900, m = 'cliff') => { const L = pts.slice(1).map((p, i) => Math.hypot(p[0] - pts[i][0], p[1] - pts[i][1])), T = L.reduce((a, b) => a + b, 0); for (let k = 0; k < n; k++) { let t = (k + .5) / n * T, i = 0; while (t > L[i]) t -= L[i++]; const q = t / L[i], a = pts[i], b = pts[i + 1]; B.solid(ngon(a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q, r[0] + R() * (r[1] - r[0]), 7, .25, R, R() * 6), z0, h[0] + R() * (h[1] - h[0]), m, { t: 'cliff', out: true }); } };
  B.done = () => {
    B.later.forEach(f => f()); B.later = [];
    // rails only where there is a drop next to a slab
    for (const { q, pts } of B._rail || []) q.forEach((poly, i) => { const a = pts[i], b = pts[i + 1];
      for (const [e0, e1] of [[poly[0], poly[1]], [poly[3], poly[2]]]) { const l = Math.hypot(e1[0] - e0[0], e1[1] - e0[1]), n = Math.max(1, Math.round(l / 60)), nx = (e0[0] + e1[0]) / 2 - (a[0] + b[0]) / 2, ny = (e0[1] + e1[1]) / 2 - (a[1] + b[1]) / 2, nl = Math.hypot(nx, ny) || 1;
        for (let k = 0; k < n; k++) { const at = t => [e0[0] + (e1[0] - e0[0]) * t, e0[1] + (e1[1] - e0[1]) * t, a[2] + (b[2] - a[2]) * t], A = at(k / n), C = at((k + 1) / n), M = at((k + .5) / n);
          const ok = [14, 34].every(d => { const f = floorBelow(M[0] + nx / nl * d, M[1] + ny / nl * d, M[2] + 30); return f < M[2] - 60; }); if (!ok) continue;
          const mv = p => [p[0] - nx / nl * 5, p[1] - ny / nl * 5, p[2]]; B.solid(band([mv(A), mv(C)], 7)[0], 0, A[2] + 38, 'rail', { th: 40, glass: true, s: slope(A, C), t: 'rail' }); } } });
    D.solids = D.solids.filter(s => s.r[0] && s.r[0].length > 2 && Math.abs(area(s.r[0])) > 4);
    for (const s of D.solids) s.r = s.r.map(r => r.map(p => [Math.round(p[0] * 10) / 10, Math.round(p[1] * 10) / 10]));
    return D;
  };
  return B;
}
