// ---------------------------------------------------------------- tables.js: rules and computer of the other board games: checkers, reversi, four in a row. No engine calls. Fields and colors like in engine.js: field = line * 16 + column, piece = kind + 8 for black
// A game has: b, turn, moves(), play(m), child(m), copy(), san(m), over() -> { winner, why } or undefined, judge() for the side that is to move. A move is an object
const DIAG = [15, 17, -15, -17], AROUND = [15, 16, 17, 1, -1, -15, -16, -17], off = s => (s & 0x88) !== 0;
class Table {
    constructor() { this.b = new Uint8Array(128); this.turn = 0; }
    copy() { return Object.assign(Object.create(Object.getPrototypeOf(this)), this, { b: this.b.slice(), seen: this.seen && [...this.seen] }); }
    child(m) { const g = Object.assign(Object.create(Object.getPrototypeOf(this)), this, { b: this.b.slice(), seen: undefined }); g.play(m); return g; }
    count(side) { let n = 0; for (const s of SQUARES) if (this.b[s] && this.b[s] >> 3 === side) n++; return n; }
    enough() { return true; }
    check() { return false; }
}
class Checkers extends Table {      // 1 = man, 2 = king. brazilian: flying kings, men take backwards, the longest jump is a must. english: short kings, men take only forwards, any jump
    constructor(rules = "brazilian") { super(); this.far = rules !== "english"; this.quiet = 0; this.seen = []; for (const s of SQUARES) if (((s >> 4) + s) % 2 === 0) { if (s >> 4 < 3) this.b[s] = 1; else if (s >> 4 > 4) this.b[s] = 9; } }
    jumps(from) {
        const b = this.b, c = b[from], king = (c & 7) === 2, foe = 1 - (c >> 3), up = c >> 3 ? -1 : 1, out = []; b[from] = 0;
        const go = (s, path, dead) => {
            let more = false; for (const d of DIAG) {
                if (!king && !this.far && Math.sign(d) !== up) continue; let q = s + d; if (king && this.far) while (!off(q) && !b[q]) q += d; if (off(q) || !b[q] || b[q] >> 3 !== foe || dead.includes(q)) continue;
                for (let t = q + d; !off(t) && !b[t]; t += d) { more = true; go(t, [...path, t], [...dead, q]); if (!king || !this.far) break; }
            } if (!more && dead.length) out.push({ from, to: s, path, dead });
        }; go(from, [], []); b[from] = c; return out;
    }
    moves() {
        const b = this.b, mine = SQUARES.filter(s => b[s] && b[s] >> 3 === this.turn); let out = mine.flatMap(s => this.jumps(s)); if (out.length) { if (this.far) { const most = Math.max(...out.map(m => m.dead.length)); out = out.filter(m => m.dead.length === most); } }
        else for (const s of mine) { const king = (b[s] & 7) === 2, up = this.turn ? -1 : 1; for (const d of DIAG) { if (!king && Math.sign(d) !== up) continue; for (let t = s + d; !off(t) && !b[t]; t += d) { out.push({ from: s, to: t, path: [t], dead: [] }); if (!king || !this.far) break; } } }
        for (const m of out) m.crown = (b[m.from] & 7) === 1 && m.to >> 4 === (this.turn ? 0 : 7); return out;
    }
    key() { return this.b.join("") + this.turn; }
    play(m) { const b = this.b, c = b[m.from]; this.quiet = m.dead.length || (c & 7) === 1 ? 0 : this.quiet + 1; b[m.from] = 0; for (const s of m.dead) b[s] = 0; b[m.to] = m.crown ? c + 1 : c; this.turn = 1 - this.turn; if (this.seen) { if (!this.quiet) this.seen = []; this.seen.push(this.key()); } }
    san(m) { return nameOf(m.from) + (m.dead.length ? "x" : "-") + nameOf(m.to); }
    over(moves = this.moves()) { if (!moves.length) return { winner: 1 - this.turn, why: this.count(this.turn) ? "no move left" : "all pieces taken" }; if (this.quiet >= 40) return { winner: -1, why: "20 moves without progress" }; if (this.seen?.length > 8 && this.seen.filter(k => k === this.seen.at(-1)).length > 2) return { winner: -1, why: "same position 3 times" }; }
    judge() { let v = 0; const b = this.b; for (const s of SQUARES) { const c = b[s]; if (!c) continue; const side = c >> 3, r = side ? 7 - (s >> 4) : s >> 4, f = s & 7; const w = (c & 7) === 2 ? (this.far ? 310 : 165) + (f > 1 && f < 6 ? 6 : 0) : 100 + r * 4 + (r === 0 ? 14 : 0) + (f > 1 && f < 6 ? 4 : 0); v += side === this.turn ? w : -w; } return v; }
    loud(moves) { return moves[0].dead.length > 0; }
}
const CORNERS = [0, 7, 112, 119], PLACES = (() => { const t = new Int16Array(128), rows = [[120, -25, 20, 6, 6, 20, -25, 120], [-25, -45, -4, -4, -4, -4, -45, -25], [20, -4, 12, 3, 3, 12, -4, 20], [6, -4, 3, 2, 2, 3, -4, 6]]; for (const s of SQUARES) { const r = s >> 4; t[s] = rows[Math.min(r, 7 - r)][s & 7]; } return t; })();
class Reversi extends Table {       // 1 = disc. Black begins, that is the rule
    constructor() { super(); this.turn = 1; this.b[51] = this.b[68] = 1; this.b[52] = this.b[67] = 9; this.passed = false; this.left = [30, 30]; }
    flips(s, side) { const b = this.b, out = []; for (const d of AROUND) { const line = []; let q = s + d; while (!off(q) && b[q] && b[q] >> 3 !== side) { line.push(q); q += d; } if (line.length && !off(q) && b[q]) out.push(...line); } return out; }
    moves(side = this.turn) { const out = []; for (const s of SQUARES) if (!this.b[s]) { const f = this.flips(s, side); if (f.length) out.push({ from: -1, to: s, path: [s], dead: [], flips: f }); } return out; }
    play(m) { const c = 1 + this.turn * 8, own = this.left[this.turn] ? this.turn : 1 - this.turn; this.left = this.left.map((n, i) => i === own ? n - 1 : n); this.b[m.to] = c; for (const s of m.flips) this.b[s] = c; this.turn = 1 - this.turn; this.passed = false; if (!this.moves().length && this.moves(1 - this.turn).length) { this.turn = 1 - this.turn; this.passed = true; } }
    san(m) { return nameOf(m.to); }
    over(moves = this.moves()) { if (moves.length) return; const w = this.count(0), k = this.count(1); return { winner: w > k ? 0 : k > w ? 1 : -1, why: `${Math.max(w, k)} to ${Math.min(w, k)}`, counted: true }; }
    judge(moves) { let v = 0, n = 0; for (const s of SQUARES) { const c = this.b[s]; if (!c) continue; n++; let w = PLACES[s]; if (w < 0) { const k = CORNERS[(s >> 4 > 3 ? 2 : 0) + ((s & 7) > 3 ? 1 : 0)]; if (this.b[k]) w = 8; } if (n > 0) v += c >> 3 === this.turn ? w : -w; } if (n > 50) v += (this.count(this.turn) - this.count(1 - this.turn)) * (n - 48) * 2; return v + ((moves ?? this.moves()).length - this.moves(1 - this.turn).length) * 9; }
    loud() { return false; }
}
const COLS = 7, ROWS = 6, FOURS = (() => { const out = []; for (let r = 0; r < ROWS; r++) for (let c = 0; c < COLS; c++) for (const [x, y] of [[1, 0], [0, 1], [1, 1], [-1, 1]]) if (c + 3 * x >= 0 && c + 3 * x < COLS && r + 3 * y < ROWS) out.push([0, 1, 2, 3].map(k => (r + k * y) * 16 + c + k * x)); return out; })();
class Four extends Table {       // columns 0-6, lines 0-5 from below
    moves() { const out = []; for (const c of [3, 2, 4, 1, 5, 0, 6]) for (let r = 0; r < ROWS; r++) if (!this.b[r * 16 + c]) { out.push({ from: -1, to: r * 16 + c, path: [r * 16 + c], dead: [], col: c }); break; } return this.line() ? [] : out; }
    play(m) { this.b[m.to] = 1 + this.turn * 8; this.last = m.to; this.turn = 1 - this.turn; }
    line() { const b = this.b, s = this.last; if (s === undefined || !b[s]) return; for (const l of FOURS) if (l.includes(s) && l.every(q => b[q] === b[s])) return l; }
    san(m) { return "ABCDEFG"[m.col]; }
    over(moves = this.moves()) { const l = this.line(); if (l) return { winner: 1 - this.turn, why: "four in a row", line: l }; if (!moves.length) return { winner: -1, why: "the frame is full" }; }
    judge() { let v = 0; const b = this.b, me = 1 + this.turn * 8; for (const l of FOURS) { let a = 0, f = 0; for (const s of l) if (b[s]) b[s] === me ? a++ : f++; if (a && f) continue; const n = a || f, w = n === 3 ? 34 : n === 2 ? 8 : n; v += a ? w : -w; } return v; }
    loud() { return false; }
}
function* search(g, { nodes = 20000, depth = 30, slip = 0, random = Math.random } = {}) {       // looks deeper and deeper until the nodes are used up. slip = how wrong it may be. Gives the best move, works on its own copies
    let used = 0; const WIN = 100000, look = function* (g, d, a, b, far) {
        if (++used % 10 === 0) yield; const moves = g.moves(), o = g.over(moves); if (o) return o.winner < 0 ? 0 : (o.winner === g.turn ? 1 : -1) * (WIN - far); if (d <= 0 && !(g.loud(moves) && far < 24) || used > nodes) return g.judge(moves);
        let best = -Infinity; for (const m of moves) { const c = g.child(m), same = c.turn === g.turn, v = same ? yield* look(c, d - 1, a, b, far + 1) : -(yield* look(c, d - 1, -b, -a, far + 1)); if (v > best) best = v; if (v > a) a = v; if (a >= b) break; } return best;
    };
    let list = mixedBy(g.moves(), random).map(m => ({ m, v: 0, n: random() * slip })); if (list.length < 2) return list[0]?.m;
    for (let d = 1; d <= depth && used < nodes; d++) { const next = []; let a = -Infinity; for (const q of list) { const c = g.child(q.m), same = c.turn === g.turn, floor = a - slip - 1, v = same ? yield* look(c, d - 1, floor, Infinity, 1) : -(yield* look(c, d - 1, -Infinity, -floor, 1)); if (used > nodes && d > 1) break; next.push({ ...q, v }); a = Math.max(a, v); } if (next.length < list.length) { if (next.length && next[0].v > list[0].v - 60 && next.length > 1) list = [...next.sort((x, y) => y.v + y.n - x.v - x.n), ...list.filter(q => !next.some(p => p.m === q.m))]; break; } list = next.sort((x, y) => y.v + y.n - x.v - x.n); if (Math.abs(list[0].v) > WIN - 100) break; }
    return list[0].m;
}
const mixedBy = (list, random) => { const l = [...list]; for (let i = l.length - 1; i > 0; i--) { const j = Math.floor(random() * (i + 1)); [l[i], l[j]] = [l[j], l[i]]; } return l; };
