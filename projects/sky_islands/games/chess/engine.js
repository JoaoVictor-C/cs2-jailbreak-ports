// ---------------------------------------------------------------- engine.js: the rules of chess and a computer player. Knows nothing about CS2. Board = 128 numbers (0x88), square = 16 * rank + file, a1 = 0. White 1..6 = P N B R Q K, black = the same + 8
const LETTERS = "pnbrqk", KIND = c => LETTERS[(c & 7) - 1], STEPS = { 2: [31, 33, 14, 18, -31, -33, -14, -18], 3: [15, 17, -15, -17], 4: [16, 1, -16, -1], 5: [15, 17, -15, -17, 16, 1, -16, -1], 6: [15, 17, -15, -17, 16, 1, -16, -1] };
const sq = s => (s.charCodeAt(0) - 97) + 16 * (s.charCodeAt(1) - 49), nameOf = s => String.fromCharCode(97 + (s & 7), 49 + (s >> 4)), SQUARES = Array.from({ length: 64 }, (_, i) => (i >> 3) * 16 + (i & 7)), START = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1";
const RIGHTS = new Uint8Array(128).fill(15); RIGHTS[4] = 12; RIGHTS[0] = 13; RIGHTS[7] = 14; RIGHTS[116] = 3; RIGHTS[112] = 7; RIGHTS[119] = 11;       // castling: 1 = K, 2 = Q, 4 = k, 8 = q
const KEYS = (() => { let s = 20261226; const r = () => { s = Math.imul(s ^ s >>> 15, 0x2c1b3c6d) + 0x9e3779b9 | 0; let t = Math.imul(s ^ s >>> 12, 0x297a2d39); return (t ^ t >>> 15) >>> 0; }; const pair = () => [r(), r()]; return { p: Array.from({ length: 16 * 128 }, pair), c: Array.from({ length: 16 }, pair), e: Array.from({ length: 128 }, pair), t: pair() }; })();
class Chess {
    constructor(fen = START) { this.b = new Uint8Array(128); this.load(fen); }
    load(fen) {
        const [rows, turn, c, e, half, full] = fen.split(" "); this.b.fill(0); this.kings = [0, 0]; rows.split("/").forEach((row, r) => { let f = 0; for (const x of row) if (x > "0" && x < "9") f += +x; else { const s = (7 - r) * 16 + f++, low = x.toLowerCase(), k = LETTERS.indexOf(low) + 1; this.b[s] = x === low ? k + 8 : k; if (k === 6) this.kings[x === low ? 1 : 0] = s; } });
        this.turn = turn === "b" ? 1 : 0; this.castle = [..."KQkq"].reduce((a, x, i) => a + (c.includes(x) ? 1 << i : 0), 0); this.ep = e && e !== "-" ? sq(e) : -1; this.half = +(half ?? 0); this.full = +(full ?? 1); this.undo = []; this.keys = [this.key()];
    }
    fen() { let out = ""; for (let r = 7; r >= 0; r--) { let gap = 0; for (let f = 0; f < 8; f++) { const c = this.b[r * 16 + f]; if (!c) { gap++; continue; } if (gap) out += gap; gap = 0; const l = KIND(c); out += c > 8 ? l : l.toUpperCase(); } if (gap) out += gap; if (r) out += "/"; } return `${out} ${"wb"[this.turn]} ${[..."KQkq"].filter((_, i) => this.castle >> i & 1).join("") || "-"} ${this.ep < 0 ? "-" : nameOf(this.ep)} ${this.half} ${this.full}`; }
    // the en passant square counts only when a pawn stands ready to take: otherwise the same position would look new
    key() { let a = 0, b = 0; const x = k => { a ^= k[0]; b ^= k[1]; }; for (const s of SQUARES) if (this.b[s]) x(KEYS.p[this.b[s] * 128 + s]); x(KEYS.c[this.castle]); if (this.ep >= 0) { const d = this.turn ? 16 : -16, me = this.turn ? 9 : 1; for (const s of [this.ep + d - 1, this.ep + d + 1]) if (!(s & 0x88) && this.b[s] === me) { x(KEYS.e[this.ep]); break; } } if (this.turn) x(KEYS.t); return (a >>> 0) * 1048576 + ((b >>> 0) & 1048575); }
    attacked(s, by) {        // does side `by` reach this square
        const b = this.b, o = by * 8, d = by ? 16 : -16; if (!(s + d - 1 & 0x88) && b[s + d - 1] === o + 1 || !(s + d + 1 & 0x88) && b[s + d + 1] === o + 1) return true;
        for (const x of STEPS[2]) if (!(s + x & 0x88) && b[s + x] === o + 2) return true; for (const x of STEPS[6]) if (!(s + x & 0x88) && b[s + x] === o + 6) return true;
        for (let k = 0; k < 8; k++) { const x = STEPS[5][k]; for (let t = s + x; !(t & 0x88); t += x) { const c = b[t]; if (!c) continue; if (c === o + 5 || c === o + (k < 4 ? 3 : 4)) return true; break; } } return false;
    }
    check(side = this.turn) { return this.attacked(this.kings[side], 1 - side); }
    // a move is one number: from | to << 7 | promotion << 14 | flag << 17 (1 = en passant, 2 = castling, 3 = two steps)
    pseudo(onlyTakes = false) {
        const b = this.b, us = this.turn, o = us * 8, out = [], add = (f, t, p = 0, g = 0) => out.push(f | t << 7 | p << 14 | g << 17);
        for (let s = 0; s < 120; s++) {
            if (s & 0x88) { s += 7; continue; } const c = b[s]; if (!c || c >> 3 !== us) continue; const k = c & 7;
            if (k === 1) {
                const d = us ? -16 : 16, last = us ? 0 : 7, t = s + d, put = (to, g) => { if (to >> 4 === last) for (const p of [5, 2, 4, 3]) add(s, to, p, g); else add(s, to, 0, g); };
                if (!b[t] && (!onlyTakes || t >> 4 === last)) { put(t, 0); if (!onlyTakes && s >> 4 === (us ? 6 : 1) && !b[t + d]) add(s, t + d, 0, 3); } for (const x of [t - 1, t + 1]) if (!(x & 0x88)) { if (b[x] && b[x] >> 3 !== us) put(x, 0); else if (x === this.ep) add(s, x, 0, 1); }
            } else for (const x of STEPS[k]) for (let t = s + x; !(t & 0x88); t += x) { const q = b[t]; if (q) { if (q >> 3 !== us) add(s, t); break; } if (!onlyTakes) add(s, t); if (k === 2 || k === 6) break; }
        }
        if (!onlyTakes) { const k = us ? 116 : 4, r = this.castle >> 2 * us; if (r & 3 && !this.attacked(k, 1 - us)) { if (r & 1 && !b[k + 1] && !b[k + 2] && !this.attacked(k + 1, 1 - us)) add(k, k + 2, 0, 2); if (r & 2 && !b[k - 1] && !b[k - 2] && !b[k - 3] && !this.attacked(k - 1, 1 - us)) add(k, k - 2, 0, 2); } } return out;
    }
    make(m) {
        const b = this.b, f = m & 127, t = m >> 7 & 127, p = m >> 14 & 7, g = m >> 17, us = this.turn, c = b[f], at = g === 1 ? t + (us ? 16 : -16) : t, dead = b[at]; this.undo.push(m, dead, this.castle, this.ep, this.half); if (dead) b[at] = 0; b[f] = 0; b[t] = p ? p + us * 8 : c; if ((c & 7) === 6) this.kings[us] = t;
        if (g === 2) { const [x, y] = t > f ? [t + 1, t - 1] : [t - 2, t + 1]; b[y] = b[x]; b[x] = 0; } this.castle &= RIGHTS[f] & RIGHTS[t]; this.ep = g === 3 ? (f + t) / 2 : -1; this.half = dead || (c & 7) === 1 ? 0 : this.half + 1; this.full += us; this.turn = 1 - us; return !this.attacked(this.kings[us], 1 - us);
    }
    unmake() {
        const u = this.undo; this.half = u.pop(); this.ep = u.pop(); this.castle = u.pop(); const dead = u.pop(), m = u.pop(), b = this.b, f = m & 127, t = m >> 7 & 127, p = m >> 14 & 7, g = m >> 17, us = this.turn = 1 - this.turn; this.full -= us; const c = p ? 1 + us * 8 : b[t]; b[t] = 0; b[f] = c; if ((c & 7) === 6) this.kings[us] = f;
        if (dead) b[g === 1 ? t + (us ? 16 : -16) : t] = dead; if (g === 2) { const [x, y] = t > f ? [t + 1, t - 1] : [t - 2, t + 1]; b[x] = b[y]; b[y] = 0; }
    }
    moves() { return this.pseudo().filter(m => { const ok = this.make(m); this.unmake(); return ok; }); }
    san(m) {       // the way moves are written: Nf3, exd5, O-O, e8=Q+
        const f = m & 127, t = m >> 7 & 127, p = m >> 14 & 7, g = m >> 17, k = this.b[f] & 7; let s; if (g === 2) s = t > f ? "O-O" : "O-O-O"; else {
            const take = this.b[t] || g === 1; if (k === 1) s = (take ? nameOf(f)[0] + "x" : "") + nameOf(t) + (p ? "=" + LETTERS[p - 1].toUpperCase() : ""); else { const same = this.moves().filter(q => (q >> 7 & 127) === t && (q & 127) !== f && this.b[q & 127] === this.b[f]).map(q => q & 127); s = LETTERS[k - 1].toUpperCase() + (!same.length ? "" : !same.some(q => (q & 7) === (f & 7)) ? nameOf(f)[0] : !same.some(q => q >> 4 === f >> 4) ? nameOf(f)[1] : nameOf(f)) + (take ? "x" : "") + nameOf(t); }
        } this.make(m); if (this.check()) s += this.moves().length ? "+" : "#"; this.unmake(); return s;
    }
    play(m) { this.make(m); this.undo.length = 0; if (!this.half) this.keys.length = 0; this.keys.push(this.key()); }       // for real, no way back
    enough(side) { const l = SQUARES.filter(s => this.b[s] && (side === undefined || this.b[s] >> 3 === side)).map(s => [this.b[s] & 7, (s >> 4) + s & 1]).filter(q => q[0] !== 6); return l.some(q => q[0] === 1 || q[0] > 3) || (side === undefined ? l.length > 1 && !(l.every(q => q[0] === 3) && new Set(l.map(q => q[1])).size === 1) : l.length > 0); }       // could anybody (or this side) still give mate
    over() { if (!this.moves().length) return this.check() ? "checkmate" : "stalemate"; if (!this.enough()) return "too few pieces"; if (this.keys.filter(k => k === this.keys.at(-1)).length > 2) return "same position 3 times"; return this.half >= 100 ? "50 moves without progress" : undefined; }
}

// ---------------------------------------------------------------- the computer. think() is a generator: every next() does some work, so the game never stands still
const WORTH = [0, 100, 320, 333, 500, 950, 0], TABLE = (() => {      // where a piece likes to stand, seen from white, a1 first. Middle game and end game
    const mid = (f, r) => 3.5 - Math.max(Math.abs(f - 3.5), Math.abs(r - 3.5)), far = (f, r) => Math.abs(f - 3.5) + Math.abs(r - 3.5), T = [0, 1].map(() => Array.from({ length: 7 }, () => new Int16Array(128)));
    for (const s of SQUARES) {
        const f = s & 7, r = s >> 4, c = mid(f, r), pawn = [0, 0, 4, 10, 22, 45, 85, 0][r]; T[0][1][s] = pawn * .5 + (f > 1 && f < 6 ? [0, 0, 6, 16, 22, 20, 10, 0][r] : 0) + (r === 1 && (f === 3 || f === 4) ? -22 : 0) + ((f === 5 || f === 6) && r > 1 && r < 5 ? -12 : 0); T[1][1][s] = pawn * 1.3;
        T[0][2][s] = T[1][2][s] = c * 14 - 34 + (r === 0 ? -8 : 0); T[0][3][s] = T[1][3][s] = c * 7 - 12 + (r === 0 ? -8 : 0) + ((f === 1 || f === 6) && r === 1 ? 14 : 0); T[0][4][s] = (r === 6 ? 18 : 0) + (r === 0 && (f === 3 || f === 4 || f === 5) ? 8 : 0); T[1][4][s] = r === 6 ? 10 : 0; T[0][5][s] = c * 2 - (r > 1 && r < 5 ? 4 : 0); T[1][5][s] = c * 9 - 10;
        T[0][6][s] = r === 0 ? [24, 34, 12, -6, 0, -4, 36, 26][f] : -22 * r - 8; T[1][6][s] = 30 - far(f, r) * 10;
    } return T;
})();
function judge(g) {      // in centipawns, for the side that is to move
    const b = g.b, men = [0, 0]; let a = 0, z = 0, phase = 0; const pawns = [[], []];
    for (let s = 0; s < 120; s++) { if (s & 0x88) { s += 7; continue; } const c = b[s]; if (!c) continue; const k = c & 7, w = c < 8, q = w ? s : s ^ 112, m = w ? 1 : -1; a += m * (WORTH[k] + TABLE[0][k][q]); z += m * ((k === 1 ? 118 : WORTH[k]) + TABLE[1][k][q]); phase += k === 5 ? 4 : k === 4 ? 2 : k > 1 && k < 4 ? 1 : 0; if (k === 1) pawns[w ? 0 : 1].push(s); else if (k === 3) men[w ? 0 : 1]++; }
    for (const side of [0, 1]) { const m = side ? -1 : 1, foe = pawns[1 - side]; for (const s of pawns[side]) { const f = s & 7, r = side ? 7 - (s >> 4) : s >> 4; if (!foe.some(q => Math.abs((q & 7) - f) < 2 && (side ? q < s - (s & 7) : q > (s | 7)))) { z += m * [0, 5, 10, 20, 38, 65, 100, 0][r]; a += m * r * 3; } if (pawns[side].some(q => q !== s && (q & 7) === f)) { a -= m * 9; z -= m * 13; } } if (men[side] > 1) { a += m * 28; z += m * 42; } }
    phase = Math.min(24, phase); let v = (a * phase + z * (24 - phase)) / 24;
    if (phase < 9 && Math.abs(v) > 350) { const w = v > 0 ? 0 : 1, K = g.kings[w], L = g.kings[1 - w], d = Math.max(Math.abs((K & 7) - (L & 7)), Math.abs((K >> 4) - (L >> 4))), e = Math.abs((L & 7) - 3.5) + Math.abs((L >> 4) - 3.5); v += (w ? -1 : 1) * (e * 12 + (7 - d) * 9); }       // winning: push the king to the edge
    return Math.round(g.turn ? -v : v) + 10;
}
const MATE = 30000;
function* think(g, { nodes = 40000, depth = 30, slip = 0, random = Math.random } = {}, slice = 50) {        // slip = so many centipawns it may be wrong. Returns the best move
    const table = new Map(), hist = new Int32Array(16 * 128), killers = []; let count = 0, stop = false, best = 0; const root = g.moves(); if (root.length < 2) return root[0]; const seen = new Set(g.keys), noise = new Map(root.map(m => [m, slip * (random() + random() - 1)]));
    const value = (m, first, ply) => { if (m === first) return 1e9; const t = g.b[m >> 7 & 127], p = m >> 14 & 7; if (t || m >> 17 === 1) return 1e6 + WORTH[t & 7 || 1] * 16 - (g.b[m & 127] & 7); if (p) return 9e5 + p; return killers[ply]?.includes(m) ? 8e5 : hist[g.b[m & 127] * 128 + (m >> 7 & 127)]; };
    const sorted = (list, first, ply) => list.map(m => [value(m, first, ply), m]).sort((x, y) => y[0] - x[0]);
    function* calm(a, b, ply) {
        if (++count % slice === 0) yield; if (count > nodes) { stop = true; return 0; } const chk = ply < 40 && g.check(); let v = -MATE + ply; if (!chk) { v = judge(g); if (v >= b || ply > 50) return v; if (v > a) a = v; } let any = false;
        for (const [, m] of sorted(g.pseudo(!chk), 0, 63)) { const dead = g.b[m >> 7 & 127] & 7; if (!chk && v + WORTH[dead || 1] + 200 < a && !(m >> 14 & 7)) continue; if (!g.make(m)) { g.unmake(); continue; } any = true; const s = -(yield* calm(-b, -a, ply + 1)); g.unmake(); if (stop) return 0; if (s > v) v = s; if (v > a) a = v; if (a >= b) break; } return v;
    }
    function* search(d, a, b, ply, quiet) {
        const chk = g.check(); if (chk) d++; if (d <= 0) return yield* calm(a, b, ply); if (++count % slice === 0) yield; if (count > nodes) { stop = true; return 0; } if (g.half >= 100) return 0; const key = g.key(); if (seen.has(key)) return 0; const old = table.get(key);
        if (old && old[0] >= d && Math.abs(old[1]) < MATE - 200) { if (old[2] === 0 || old[2] === 1 && old[1] >= b || old[2] === 2 && old[1] <= a) return old[1]; }
        if (!chk && !quiet && d > 2 && g.enough(g.turn) && judge(g) >= b) { const e = g.ep; g.turn = 1 - g.turn; g.ep = -1; const s = -(yield* search(d - 3, -b, -b + 1, ply + 1, true)); g.turn = 1 - g.turn; g.ep = e; if (stop) return 0; if (s >= b && s < MATE - 200) return s; }
        let v = -Infinity, n = 0, pick = 0; const low = a; seen.add(key);
        for (const [, m] of sorted(g.pseudo(), old?.[3], ply)) {
            const plain = !g.b[m >> 7 & 127] && !(m >> 14 & 7); if (!g.make(m)) { g.unmake(); continue; } n++; let s;
            if (n > 1) { const less = plain && n > 4 && d > 2 && !chk && !g.check() ? 1 + (n > 12) : 0; s = -(yield* search(d - 1 - less, -a - 1, -a, ply + 1)); if (!stop && s > a && (less || s < b)) s = -(yield* search(d - 1, -b, -a, ply + 1)); } else s = -(yield* search(d - 1, -b, -a, ply + 1));
            g.unmake(); if (stop) { seen.delete(key); return 0; } if (s > v) { v = s; pick = m; } if (v > a) a = v; if (a >= b) { if (plain) { (killers[ply] ??= []).unshift(m); killers[ply].length = Math.min(2, killers[ply].length); hist[g.b[m & 127] * 128 + (m >> 7 & 127)] += d * d; } break; }
        } seen.delete(key); if (!n) return chk ? -MATE + ply : 0; table.set(key, [d, v, v >= b ? 1 : v <= low ? 2 : 0, pick]); return v;
    }
    let order = root; best = root[Math.floor(random() * root.length)];
    for (let d = 1; d <= depth && !stop; d++) { let a = -Infinity, now = 0; const got = []; for (const m of order) { g.make(m); const twice = seen.has(g.key()), s = (twice ? 0 : -(yield* search(d - 1, -Infinity, slip ? Infinity : -a, 1))) + (noise.get(m) ?? 0); g.unmake(); if (stop) break; got.push([s, m]); if (s > a) { a = s; now = m; } } if (now && (!stop || got.length > 1 || now === order[0])) best = now; if (!stop) order = got.sort((x, y) => y[0] - x[0]).map(q => q[1]); if (a > MATE - 200) break; }
    return best;
}
// names for the first moves of well known openings, the longest that fits counts
const OPENINGS = { "e4": "King's Pawn", "d4": "Queen's Pawn", "c4": "English Opening", "Nf3": "Reti Opening", "f4": "Bird's Opening", "b3": "Larsen's Opening", "g4": "Grob's Attack", "e4 e5": "Open Game", "e4 c5": "Sicilian Defense", "e4 e6": "French Defense", "e4 c6": "Caro-Kann Defense", "e4 d5": "Scandinavian Defense", "e4 g6": "Modern Defense", "e4 d6": "Pirc Defense", "e4 Nf6": "Alekhine's Defense", "e4 e5 Nf3 Nc6": "Knight Opening", "e4 e5 Nf3 Nc6 Bc4": "Italian Game", "e4 e5 Nf3 Nc6 Bc4 Nf6": "Two Knights Defense", "e4 e5 Nf3 Nc6 Bc4 Bc5 b4": "Evans Gambit", "e4 e5 Nf3 Nc6 Bb5": "Ruy Lopez", "e4 e5 Nf3 Nc6 d4": "Scotch Game", "e4 e5 Nf3 Nf6": "Petrov's Defense", "e4 e5 Nf3 d6": "Philidor Defense", "e4 e5 f4": "King's Gambit", "e4 e5 Nc3": "Vienna Game", "e4 e5 Qh5": "Wayward Queen Attack", "e4 e5 Bc4": "Bishop's Opening", "e4 e5 Ke2": "Bongcloud Attack", "e4 c5 Nf3 d6 d4 cxd4 Nxd4 Nf6 Nc3 a6": "Sicilian, Najdorf", "e4 c5 Nf3 d6 d4 cxd4 Nxd4 Nf6 Nc3 g6": "Sicilian, Dragon", "e4 c5 c3": "Sicilian, Alapin", "e4 e6 d4 d5 e5": "French, Advance", "e4 c6 d4 d5 e5": "Caro-Kann, Advance", "d4 d5": "Closed Game", "d4 d5 c4": "Queen's Gambit", "d4 d5 c4 dxc4": "Queen's Gambit Accepted", "d4 d5 c4 e6": "Queen's Gambit Declined", "d4 d5 c4 c6": "Slav Defense", "d4 d5 Bf4": "London System", "d4 Nf6 Bf4": "London System", "d4 Nf6 c4 g6": "King's Indian Defense", "d4 Nf6 c4 g6 Nc3 d5": "Grunfeld Defense", "d4 Nf6 c4 e6 Nc3 Bb4": "Nimzo-Indian Defense", "d4 Nf6 c4 c5": "Benoni Defense", "d4 f5": "Dutch Defense" };
function openingOf(list) { for (let n = Math.min(10, list.length); n; n--) { const o = OPENINGS[list.slice(0, n).join(" ")]; if (o) return o; } }
