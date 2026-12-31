// Walks and looks through a layout with the same rules as the 3D model. Nothing here is guessed.
import { makeWorld, inside, nearest, topAt, HULL } from './core.js';
import { overlap } from './build.js';
const G = 32, DIR = []; for (let a = -2; a <= 2; a++) for (let b = -2; b <= 2; b++) if ((a || b) && Math.abs(a) + Math.abs(b) !== 4 && !(a % 2 === 0 && b % 2 === 0)) DIR.push([a, b, Math.hypot(a, b) * G]);
export function navigate(D, team, { jump = 0, drop = 40, up = false } = {}) {
  const W = makeWorld(D.solids); W.team = team; W.up = up;
  const nodes = [], at = new Map(), xs = D.outline.map(p => p[0]), ys = D.outline.map(p => p[1]);
  const i0 = Math.floor(Math.min(...xs) / G) - 1, i1 = Math.ceil(Math.max(...xs) / G) + 1, j0 = Math.floor(Math.min(...ys) / G) - 1, j1 = Math.ceil(Math.max(...ys) / G) + 1;
  for (let i = i0; i <= i1; i++) for (let j = j0; j <= j1; j++) { const x = i * G, y = j * G; let last = -1e9;
    for (const [z, s] of W.floors(x, y)) { if (z < -800 || s.t === 'house' && z > 5000) continue; if (z - last < 2) continue; if (W.floor(x, y, z + HULL.step)[0] > z + 1) continue; if (W.blocked(x, y, z)) continue; last = z; const n = { x, y, z, s, id: nodes.length }; nodes.push(n); const k = i + ',' + j; (at.get(k) || at.set(k, []).get(k)).push(n); } }
  const step = (n, a, b, d) => { const k = Math.ceil(d / 15); let z = n.z, x = n.x, y = n.y, pen = 0;
    for (let q = 1; q <= k; q++) { const X = n.x + a * G * q / k, Y = n.y + b * G * q / k; let [f] = W.floor(X, Y, z + HULL.step); if (z - f > drop) return null;
      if (W.blocked(X, Y, Math.max(f, z - 18))) { if (!jump) return null; const [g] = W.floor(X, Y, z + jump); if (g <= z + 18 || W.blocked(X, Y, g)) return null; f = g; pen += 60; }
      z = f; } return [z, pen]; };
  const link = n => n.l || (n.l = (() => { const o = [], i = Math.round(n.x / G), j = Math.round(n.y / G); for (const [a, b, d] of DIR) { const c = at.get((i + a) + ',' + (j + b)); if (!c) continue; const r = step(n, a, b, d); if (!r) continue; const m = c.find(m => Math.abs(m.z - r[0]) < 6); if (m) o.push([m, d + r[1]]); } return o; })());
  const find = p => { let b = null, bd = 1e9; for (let r = 0; r < 6 && (!b || r < 2); r++) for (let a = -r; a <= r; a++) for (let c = -r; c <= r; c++) for (const n of at.get((Math.round(p[0] / G) + a) + ',' + (Math.round(p[1] / G) + c)) || []) { const d = Math.hypot(n.x - p[0], n.y - p[1]) + Math.abs(n.z - p[2]) * 2; if (d < bd) { bd = d; b = n; } } return bd < 400 ? b : null; };
  const from = (start, bad, stop) => { const dist = new Float64Array(nodes.length).fill(Infinity), prev = new Array(nodes.length), H = [[0, start]]; dist[start.id] = 0;
    const push = e => { let i = H.push(e) - 1; while (i) { const p = i - 1 >> 1; if (H[p][0] <= H[i][0]) break; [H[p], H[i]] = [H[i], H[p]]; i = p; } }, pop = () => { const t = H[0], e = H.pop(); if (H.length) { H[0] = e; let i = 0; for (;;) { let c = 2 * i + 1; if (c >= H.length) break; if (c + 1 < H.length && H[c + 1][0] < H[c][0]) c++; if (H[i][0] <= H[c][0]) break; [H[c], H[i]] = [H[i], H[c]]; i = c; } } return t; };
    while (H.length) { const [d, n] = pop(); if (n === stop) break; if (d > dist[n.id]) continue; for (const [m, w] of link(n)) if (d + w < dist[m.id] && !(bad && bad(m))) { dist[m.id] = d + w; prev[m.id] = n; push([d + w, m]); } }
    return { dist, prev, way: g => { const o = []; for (let n = g; n; n = prev[n.id]) o.push(n); return o.reverse(); } }; };
  // straight lines instead of grid corners, so the way is not longer than a person would run
  const pull = w => { if (w.length < 2) return 0; let L = 0, i = 0; const clear = (a, b) => { const d = Math.hypot(b.x - a.x, b.y - a.y), r = step(a, (b.x - a.x) / G, (b.y - a.y) / G, d); return r && Math.abs(r[0] - b.z) < 6; };
    while (i < w.length - 1) { let j = Math.min(w.length - 1, i + 40); while (j > i + 1 && !clear(w[i], w[j])) j--; L += Math.hypot(w[j].x - w[i].x, w[j].y - w[i].y); i = j; } return L; };
  return { W, nodes, find, from, pull, link };
}
export function check(D, log = console.log) {
  let T0 = Date.now(); const tick = n => { if (process.env.T) log(n, Date.now() - T0); T0 = Date.now(); };
  const out = { problems: [], times: {}, guards: {}, info: {} }, bad = t => out.problems.push(t);
  for (let i = 0; i < D.games.length; i++) for (let j = i + 1; j < D.games.length; j++) { const a = overlap(D.spots[D.games[i].kind].foot, D.spots[D.games[j].kind].foot); if (a > 1) bad(`${D.games[i].name} overlaps ${D.games[j].name}`); }
  (D.steep || []).forEach(bad);
  for (const q of D.games) for (const s of D.solids) if (['ship', 'house', 'rock', 'anchor', 'cliff', 'tower'].includes(s.t) && s.z1 > q.middle[2] + 4 && s.z0 < q.middle[2] + 200) { const a = overlap(D.spots[q.kind].foot, s.r[0]); if (a > 60) bad(`${s.t} (${s.m}) stands in ${q.name}: ${Math.round(a)}`); }
  const X = D.outline.map(p => p[0]), Y = D.outline.map(p => p[1]); out.info.size = [Math.max(...X) - Math.min(...X), Math.max(...Y) - Math.min(...Y)].map(Math.round); if (out.info.size[0] > 6000 || out.info.size[1] > 5000) bad('too big ' + out.info.size);
  const N = navigate(D, 'prisoner'), all = N.from; N.from = (a, bad, stop) => all(a, m => m.s.t === 'secret' || (bad && bad(m)), stop); // times and ways never use a secret way
  const sq = N.find([...D.spots.square, 0].slice(0, 3)); if (!sq) { bad('no square'); return out; }
  for (let i = 0; i < 24; i++) { const a = i * 2.4, r = 170 * Math.sqrt(i / 24), x = D.spots.landing[0] + Math.cos(a) * r, y = D.spots.landing[1] + Math.sin(a) * r, [z, s] = N.W.floor(x, y, 1900); if (z > D.connections.find(c => c.down).position[2] + 90) bad(`a faller hits ${s.t || s.m} at ${Math.round(z)}`); }
  const F = N.from(sq), P = {}; const pts = { square: sq }; for (const g of D.games) { pts[g.kind] = N.find(D.spots[g.kind].p); if (!pts[g.kind]) bad('no floor in ' + g.kind); }
  for (const c of D.connections) { pts['way: ' + c.name] = N.find(c.position); }
  const keys = Object.keys(pts).filter(k => pts[k]);
  for (const a of keys) { P[a] = N.from(pts[a]); out.times[a] = {}; for (const b of keys) out.times[a][b] = P[a].dist[pts[b].id] < 1e9 ? +(N.pull(P[a].way(pts[b])) / HULL.speed).toFixed(1) : null; }
  for (const k of keys) if (out.times.square[k] == null) bad('prisoner can not walk to ' + k);
  tick('walk');
  // two ways into every game: block the first entrance, still reachable?
  out.ways = {};
  for (const g of D.games) { if (!pts[g.kind]) continue; const f = D.spots[g.kind].foot, doors = []; for (let k = 0; k < 6; k++) { const r = N.from(sq, m => doors.some(d => Math.hypot(m.x - d.x, m.y - d.y) < 230)); if (!(r.dist[pts[g.kind].id] < 1e9)) break; const w = r.way(pts[g.kind]), e = w.find(n => inside([f], n.x, n.y) || nearest([f], n.x, n.y)[0] < 40); doors.push(e); (e.sec = r.dist[pts[g.kind].id] / 250); } out.ways[g.kind] = doors.map(d => [d.x, d.y, Math.round(d.z), +d.sec.toFixed(1)]); if (doors.length < 2) bad(`only ${doors.length} way into ${g.kind}`); }
  tick('ways');
  // no dead ends: every end of a main or side way must be walkable and stay reachable when the way itself is cut in the middle
  for (const p of D.paths) { if (p.kind === 'secret') continue; const nav = p.kind === 'guard' ? (out._g ||= (() => { const g = navigate(D, 'guard'); g.F = g.from(g.find([...D.spots.square, 0].slice(0, 3))); return g; })()) : Object.assign(N, { F });
    for (const q of p.points) { const n = nav.find(q); if (!n || !(nav.F.dist[n.id] < 1e9) || Math.hypot(n.x - q[0], n.y - q[1]) > 130 || Math.abs(n.z - q[2]) > 40) bad(`${p.kind} way "${p.name}" not reached at ${q}` + (n ? ` (nearest floor ${Math.round(n.x)},${Math.round(n.y)},${Math.round(n.z)} ${nav.F.dist[n.id] < 1e9 ? 'ok' : 'cut off'})` : '')); }
    for (let i = 1; i < p.points.length; i++) { const a = p.points[i - 1], b = p.points[i], A = nav.find(a), Z = nav.find(b), l = Math.hypot(b[0] - a[0], b[1] - a[1]); if (A && Z) { const d = nav.from(A, null, Z).dist[Z.id]; if (d > l * 1.45 + 260) bad(`${p.kind} way "${p.name}" is blocked between ${a} and ${b}: ${Math.round(d)} instead of ${Math.round(l)}`); } }
    if (p.kind === "main" && p.points.length > 2) { const mid = p.points[p.points.length >> 1], a = p.points[0], b = p.points[p.points.length - 1], cut = N.from(N.find(a), m => Math.hypot(m.x - mid[0], m.y - mid[1]) < Math.min(200, p.width * .75 + 60) && Math.abs(m.z - mid[2]) < 60); for (const e of [a, b]) { const n = N.find(e); if (n && Math.hypot(e[0] - mid[0], e[1] - mid[1]) > p.width && !(cut.dist[n.id] < 1e9)) bad(`dead end: "${p.name}" at ${e} when the middle is blocked`); } } }
  tick('ends');
  // can prisoners get onto the ways of the guards by walking?
  const reach = N.nodes.filter(n => F.dist[n.id] < 1e9), leak = reach.filter(n => n.s.t === 'guard' && !n.s.shared); if (leak.length > 6) bad(`prisoners can walk onto guard ways: ${leak.length} places, e.g. ${[leak[0].x, leak[0].y, Math.round(leak[0].z)]}`);
  const Nj = navigate(D, 'prisoner', { jump: 60, drop: 1200 }), Fj = Nj.from(Nj.find([...D.spots.square, 0].slice(0, 3)));
  out.secrets = D.paths.filter(p => p.kind === 'secret').map(p => ({ name: p.name, ok: p.points.map(q => { const n = Nj.find(q); return !!n && Fj.dist[n.id] < 1e9 && Math.abs(n.z - q[2]) < 50 && Math.hypot(n.x - q[0], n.y - q[1]) < 90; }) }));
  for (const s of out.secrets) if (s.ok.includes(false)) bad(`secret way "${s.name}" broken at point ${s.ok.indexOf(false)}`);
  tick('secrets');
  // what the guards see. Spots: floor of the guard ways. Targets: heads of prisoners (60 high) everywhere they can walk
  const g = out._g, spots = g ? g.nodes.filter(n => n.s.t === 'guard' && g.F.dist[n.id] < 1e9 && Math.round(n.x / 32) % 2 === 0 && Math.round(n.y / 32) % 2 === 0) : []; out.info.guardSpots = spots.length; if (g) { out.guardTimes = {}; const near = q => { let b = null, d = 1e9; for (const s of spots) { const e = Math.hypot(s.x - q.middle[0], s.y - q.middle[1]); if (e < d) { d = e; b = s; } } return b; }; for (const a of D.games) { const f = g.from(near(a)); out.guardTimes[a.kind] = {}; for (const b of D.games) out.guardTimes[a.kind][b.kind] = +(g.pull(f.way(near(b))) / 250).toFixed(1); } }
  delete out._g; if (!spots.length) { bad('no guard spots'); return out; }
  const see = (W, t, R, need) => { let k = 0; for (const s of spots) { if (Math.hypot(s.x - t.x, s.y - t.y) > R) continue; if (W.sees([s.x, s.y, s.z + 64], [t.x, t.y, t.z + 60])) { k++; if (k >= need) return k; } } return k; };
  const V = N.W;
  for (const q of D.games) { const f = D.spots[q.kind].foot; let W = V, T = reach.filter(n => Math.abs(n.z - q.middle[2]) < 40 && inside([f], n.x, n.y)); if (q.kind === 'maze') { W = makeWorld(D.solids); W.up = true; T = T.filter(n => !W.blocked(n.x, n.y, n.z)); } T = T.filter((n, i) => (Math.round(n.x / 32) + Math.round(n.y / 32)) % 2 === 0);
    const near = spots.filter(s => Math.hypot(s.x - q.middle[0], s.y - q.middle[1]) < 1500), seen = new Array(T.length).fill(false); let best = 0, where = null; for (const s of near) { let k = 0; T.forEach((t, i) => { if (W.sees([s.x, s.y, s.z + 64], [t.x, t.y, t.z + 60])) { k++; seen[i] = true; } }); if (k > best) { best = k; where = s; } }
    const all = seen.filter(Boolean).length / T.length; out.guards[q.kind] = { all: Math.round(all * 100), one: Math.round(best / T.length * 100), spot: where && [where.x, where.y, Math.round(where.z)], blind: T.filter((t, i) => !seen[i]).slice(0, 400).map(t => [t.x, t.y]) }; }
  tick('games seen');
  const open = reach.filter(n => n.s.t !== 'guard' && !n.s.roof && Math.round(n.x / 32) % 3 === 0 && Math.round(n.y / 32) % 3 === 0); const ds = open.map(n => { let R = 1700, ok = see(V, n, R, 1) > 0; return [n.x, n.y, Math.round(n.z), ok]; }); out.map = ds; out.guards.streets = Math.round(ds.filter(d => d[3]).length / ds.length * 100);
  tick('streets');
  { const S = spots.filter((_, i) => i % 5 === 0), T = open.filter((_, i) => i % 4 === 0), see4 = S.map(s => T.map(t => Math.hypot(s.x - t.x, s.y - t.y) < 1700 && V.sees([s.x, s.y, s.z + 64], [t.x, t.y, t.z + 60]))), got = T.map(() => false); out.guards.best = []; for (let k = 0; k < 4; k++) { let b = 0, w = 0; see4.forEach((r, i) => { const c = r.filter((v, j) => v && !got[j]).length; if (c > b) { b = c; w = i; } }); see4[w].forEach((v, j) => { if (v) got[j] = true; }); out.guards.best.push([S[w].x, S[w].y, Math.round(S[w].z), Math.round(got.filter(Boolean).length / T.length * 100)]); } }
  out.areas = D.areas.filter(a => !a.hidden).map(a => { const q = ds.filter(d => inside([a.outline], d[0], d[1]) && Math.abs(d[2] - a.z) < 30); return [a.name, q.length, q.length ? Math.round(q.filter(d => d[3]).length / q.length * 100) : null]; });
  // how much of the landmark do you see from the streets?
  const L = D.landmarks[0]; if (L) { const eye = open.filter((_, i) => i % 2 === 0), pr = D.probe || [.95, .75, .5].map(k => [L.position[0], L.position[1], L.position[2] + L.size[2] * k]), e = Math.max(...L.size.slice(0, 2)) / 2 + 40; out.info.landmark = Math.round(eye.filter(n => pr.some(p => { const dx = n.x - p[0], dy = n.y - p[1], d = Math.hypot(dx, dy) || 1; return d < e + 50 || V.sees([n.x, n.y, n.z + 64], [p[0] + dx / d * e, p[1] + dy / d * e, p[2]]); })).length / eye.length * 100); }
  return out;
}
