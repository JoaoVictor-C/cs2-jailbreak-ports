// The rules of moving and seeing, used by the checks (node) AND by the 3D model (browser), so both say the same.
// A solid is an outline (rings, first one outside, others are holes) from z0 to z1.
// s = slope of the top {x,y,gx,gy}: top(x,y) = z1 + gx*(x-s.x) + gy*(y-s.y). th = thickness, then the bottom follows the top.
export const HULL = { r: 16, h: 72, step: 18, eye: 64, speed: 250 };
export const topAt = (s, x, y) => s.s ? s.z1 + s.s.gx * (x - s.s.x) + s.s.gy * (y - s.s.y) : s.z1;
export const botAt = (s, x, y) => s.th ? topAt(s, x, y) - s.th : s.z0;
export function inside(rings, x, y) {
  let c = false;
  for (const p of rings) for (let i = 0, j = p.length - 1; i < p.length; j = i++) {
    const a = p[i], b = p[j];
    if ((a[1] > y) !== (b[1] > y) && x < (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) + a[0]) c = !c;
  }
  return c;
}
export function nearest(rings, x, y) {
  let best = 1e18, bx = 0, by = 0;
  for (const p of rings) for (let i = 0, j = p.length - 1; i < p.length; j = i++) {
    const ax = p[j][0], ay = p[j][1], dx = p[i][0] - ax, dy = p[i][1] - ay, l = dx * dx + dy * dy || 1;
    const t = Math.max(0, Math.min(1, ((x - ax) * dx + (y - ay) * dy) / l)), qx = ax + t * dx, qy = ay + t * dy;
    const d = (x - qx) ** 2 + (y - qy) ** 2;
    if (d < best) { best = d; bx = qx; by = qy; }
  }
  return [Math.sqrt(best), bx, by];
}
export function makeWorld(solids, cell = 48) {
  const grid = new Map(), key = (i, j) => i * 4096 + j, O = 150;
  const list = solids.filter(s => !s.nc);
  for (const s of list) {
    let a = 1e9, b = 1e9, c = -1e9, d = -1e9;
    for (const p of s.r[0]) { a = Math.min(a, p[0]); b = Math.min(b, p[1]); c = Math.max(c, p[0]); d = Math.max(d, p[1]); }
    s.bb = [a, b, c, d];
    for (let i = Math.floor((a - 17) / cell); i <= Math.floor((c + 17) / cell); i++)
      for (let j = Math.floor((b - 17) / cell); j <= Math.floor((d + 17) / cell); j++) {
        const k = key(i + O, j + O); let g = grid.get(k); if (!g) grid.set(k, g = []); g.push(s);
      }
  }
  const none = [], near = (x, y) => grid.get(key(Math.floor(x / cell) + O, Math.floor(y / cell) + O)) || none;
  const skip = (s, team, up) => (s.gate && team === 'guard') || (s.rise && !up);
  const W = { list, near, team: 'prisoner', up: false };
  // highest floor at x,y that is not higher than z
  W.floor = (x, y, z) => {
    let best = -1e9, who = null;
    for (const s of near(x, y)) {
      if (skip(s, W.team, W.up) || x < s.bb[0] || x > s.bb[2] || y < s.bb[1] || y > s.bb[3]) continue;
      const t = topAt(s, x, y);
      if (t <= z && t > best && inside(s.r, x, y)) { best = t; who = s; }
    }
    return [best, who];
  };
  W.floors = (x, y) => {
    const o = [];
    for (const s of near(x, y)) if (!skip(s, W.team, W.up) && inside(s.r, x, y)) o.push([topAt(s, x, y), s]);
    return o.sort((a, b) => a[0] - b[0]);
  };
  // pushes a standing player out of walls. Returns [x, y, touched]
  W.push = (x, y, z, r = HULL.r, step = HULL.step, tall = HULL.h) => {
    let hit = false;
    for (let k = 0; k < 4; k++) {
      let moved = false;
      for (const s of near(x, y)) {
        if (skip(s, W.team, W.up) || x < s.bb[0] - r || x > s.bb[2] + r || y < s.bb[1] - r || y > s.bb[3] + r) continue;
        if (!s.s && (s.z1 <= z + step || (s.th ? s.z1 - s.th : s.z0) >= z + tall)) continue;
        const inn = inside(s.r, x, y), [d, qx, qy] = nearest(s.r, x, y);
        if (!inn && d >= r - 0.01) continue;
        const px = inn ? x : qx, py = inn ? y : qy;
        if (topAt(s, px, py) <= z + step || botAt(s, px, py) >= z + tall) continue;
        const dd = d || 1e-6, m = inn ? (d + r) / dd : -(r - d) / dd;
        x += (qx - x) * m; y += (qy - y) * m; moved = hit = true;
      }
      if (!moved) break;
    }
    return [x, y, hit];
  };
  W.blocked = (x, y, z, r = HULL.r - 2) => {
    for (const s of near(x, y)) {
      if (skip(s, W.team, W.up) || x < s.bb[0] - r || x > s.bb[2] + r || y < s.bb[1] - r || y > s.bb[3] + r) continue;
      if (!s.s && (s.z1 <= z + HULL.step || (s.th ? s.z1 - s.th : s.z0) >= z + HULL.h)) continue;
      const inn = inside(s.r, x, y); let px = x, py = y;
      if (!inn) { const n = nearest(s.r, x, y); if (n[0] >= r) continue; px = n[1]; py = n[2]; }
      if (topAt(s, px, py) > z + HULL.step && botAt(s, px, py) < z + HULL.h) return true;
    }
    return false;
  };
  // is there a free line between two points?
  W.sees = (a, b) => {
    const dx = b[0] - a[0], dy = b[1] - a[1], dz = b[2] - a[2], L = Math.hypot(dx, dy), n = Math.ceil(L / 48) || 1, seen = new Set();
    for (let i = 0; i <= n; i++) for (const s of near(a[0] + dx * i / n, a[1] + dy * i / n)) {
      if (seen.has(s) || s.gate || s.glass || (s.rise && !W.up)) continue; seen.add(s);
      if (!s.s && (Math.min(a[2], b[2]) >= s.z1 || Math.max(a[2], b[2]) <= (s.th ? s.z1 - s.th : s.z0))) continue;
      const ts = [0, 1];
      for (const p of s.r) for (let u = 0, v = p.length - 1; u < p.length; v = u++) {
        const ex = p[u][0] - p[v][0], ey = p[u][1] - p[v][1], q = dx * ey - dy * ex; if (Math.abs(q) < 1e-9) continue;
        const wx = p[v][0] - a[0], wy = p[v][1] - a[1], t = (wx * ey - wy * ex) / q, w = (wx * dy - wy * dx) / q;
        if (t > 0 && t < 1 && w >= 0 && w <= 1) ts.push(t);
      }
      ts.sort((m, o) => m - o);
      for (let k = 0; k + 1 < ts.length; k++) {
        if (ts[k + 1] - ts[k] < 1e-6) continue;
        const m = (ts[k] + ts[k + 1]) / 2; if (!inside(s.r, a[0] + dx * m, a[1] + dy * m)) continue;
        const f = t => { const x = a[0] + dx * t, y = a[1] + dy * t, z = a[2] + dz * t; return [z - topAt(s, x, y), z - botAt(s, x, y)]; };
        const A = f(ts[k]), B = f(ts[k + 1]);
        if (!((A[0] >= -0.5 && B[0] >= -0.5) || (A[1] <= 0.5 && B[1] <= 0.5))) return false;
      }
    }
    return true;
  };
  return W;
}
