"""Reads the shape and the main pictures of a model that comes with CS2, so that our previews can show it. Only to look at: the cache lies in TEMP, never in git.
    python projects/jb_miragem/look/valve_mesh.py models/a.vmdl ...      tries the reader"""
import os, struct, sys
import numpy as np, numba
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "../../jb_hotel_cs2/design")); import valve_models as vm; from valve_textures import colors, picture; from valve_models import s2
CACHE = os.path.join(os.environ["TEMP"], "miragem_valve"); ALL = None
def index():
    global ALL
    if ALL is None: ALL = {q[0]: q for q in vm.vpk.read(vm.P) if q[0].endswith((".vmdl_c", ".vmat_c", ".vmesh_c"))}
    return ALL
@numba.njit(cache=True)
def vertices(d, n, size):
    """meshoptimizer vertex stream, version 0 and 1"""
    d = d.astype(np.int64); ver = d[0] & 15; out = np.zeros((n, size), np.int64); tail = size if ver == 0 else size + size // 4; tail_ = max(tail, 32 if ver == 0 else 24); last = d[len(d) - tail:len(d) - tail + size].copy(); chan = d[len(d) - tail + size:].copy(); p = 1; block = min(256, (8192 // size) & ~15); i0 = 0
    while i0 < n:
        m = min(block, n - i0); al = (m + 15) & ~15; ctrl = None
        cp = p
        if ver: p += size // 4
        buf = np.zeros((4, al), np.int64)
        for k in range(0, size, 4):
            c = d[cp + k // 4] if ver else 0
            for j in range(4):
                mode = (c >> (j * 2)) & 3 if ver else 0; b = buf[j]; b[:] = 0
                if ver and mode == 2: continue
                if ver and mode == 3: b[:m] = d[p:p + m]; p += m; continue
                hp = p; p += (al // 16 + 3) // 4
                for g in range(al // 16):
                    h = (d[hp + g // 4] >> ((g % 4) * 2)) & 3; bits = ((0, 2, 4, 8) if not ver else ((0, 1, 2, 4) if mode == 0 else (1, 2, 4, 8)))[h]
                    if bits == 0: continue
                    if bits == 8: b[g * 16:g * 16 + 16] = d[p:p + 16]; p += 16; continue
                    w = p; q = p + 2 * bits; full = (1 << bits) - 1
                    for t in range(16):
                        if bits == 1: v = (d[w + t // 8] >> (t % 8)) & 1
                        else: v = (d[w + t * bits // 8] >> (8 - bits - (t * bits) % 8)) & full
                        if v == full: v = d[q]; q += 1
                        b[g * 16 + t] = v
                    p = q
            ch = chan[k // 4] if ver else 0
            if ch & 3 == 0:
                for j in range(4):
                    a = last[k + j]
                    for t in range(m): v = buf[j, t]; a = (a + ((v >> 1) ^ (255 if v & 1 else 0))) & 255; out[i0 + t, k + j] = a
            elif ch & 3 == 1:
                for j in (0, 2):
                    a = int(last[k + j]) | int(last[k + j + 1]) << 8
                    for t in range(m): v = int(buf[j, t]) | int(buf[j + 1, t]) << 8; a = (a + ((v >> 1) ^ (65535 if v & 1 else 0))) & 65535; out[i0 + t, k + j] = a & 255; out[i0 + t, k + j + 1] = a >> 8
            else:
                r = ch >> 4; a = 0
                for j in range(4): a |= int(last[k + j]) << (8 * j)
                for t in range(m):
                    v = 0
                    for j in range(4): v |= int(buf[j, t]) << (8 * j)
                    if r: v = ((v << r) | (v >> (32 - r))) & 0xffffffff
                    a ^= v
                    for j in range(4): out[i0 + t, k + j] = (a >> (8 * j)) & 255
        last = out[i0 + m - 1].copy(); i0 += m
    return out.astype(np.uint8)
@numba.njit(cache=True)
def triangles(d, n):
    """meshoptimizer index stream"""
    d = d.astype(np.int64); ver = d[0] & 15; out = np.zeros(n, np.int64); ef = np.zeros((16, 2), np.int64); vf = np.zeros(16, np.int64); eo = vo = 0; nxt = last = 0; code = 1; p = 1 + n // 3; aux = len(d) - 16; fecmax = 13 if ver >= 1 else 15
    def vint(p):
        r = 0; s = 0
        while True:
            b = int(d[p]); p += 1; r |= (b & 127) << s; s += 7
            if b < 128: return r, p
    def dec(v): return (v >> 1) ^ -(v & 1)
    for i in range(0, n, 3):
        c = d[code]; code += 1
        if c < 0xf0:
            fe = c >> 4; a, b = ef[(eo - 1 - fe) & 15]; fec = c & 15
            if fec < fecmax:
                if fec == 0: cc = nxt; nxt += 1
                else: cc = vf[(vo - 1 - fec) & 15]
                if fec == 0: vf[vo] = cc; vo = (vo + 1) & 15
            else:
                if fec != 15: last = cc = last + (fec - (fec ^ 3))
                else: v, p = vint(p); last = cc = last + dec(v)
                vf[vo] = cc; vo = (vo + 1) & 15
            out[i], out[i + 1], out[i + 2] = a, b, cc; ef[eo, 0], ef[eo, 1] = cc, b; eo = (eo + 1) & 15; ef[eo, 0], ef[eo, 1] = a, cc; eo = (eo + 1) & 15
        else:
            if c < 0xfe: x = d[aux + (c & 15)]; fb = x >> 4; fc = x & 15; fa = 0
            else:
                x = d[p]; p += 1; fa = 0 if c == 0xfe else 15; fb = x >> 4; fc = x & 15
                if x == 0: nxt = 0
            if fa == 0: a = nxt; nxt += 1
            else: a = 0
            if c < 0xfe or True:
                if fb == 0: b = nxt; nxt += 1
                else: b = vf[(vo - fb) & 15]
                if fc == 0: cc = nxt; nxt += 1
                else: cc = vf[(vo - fc) & 15]
            if c >= 0xfe:
                if fa == 15: v, p = vint(p); last = a = last + dec(v)
                if fb == 15: v, p = vint(p); last = b = last + dec(v)
                if fc == 15: v, p = vint(p); last = cc = last + dec(v)
            out[i], out[i + 1], out[i + 2] = a, b, cc; vf[vo] = a; vo = (vo + 1) & 15
            if fb == 0 or (c >= 0xfe and fb == 15): vf[vo] = b; vo = (vo + 1) & 15
            if fc == 0 or (c >= 0xfe and fc == 15): vf[vo] = cc; vo = (vo + 1) & 15
            for e0, e1 in ((b, a), (cc, b), (a, cc)): ef[eo, 0], ef[eo, 1] = e0, e1; eo = (eo + 1) & 15
    return out
def buffers(b):
    """[(count, size, {name: (format, offset)}, bytes)] vertex buffers, then the index buffers"""
    res = []
    for head in (0, 8):
        o, n = struct.unpack_from("<II", b, head); L = []
        for i in range(n):
            q = head + o + 24 * i; cnt, sz, lo, ln, do, ds = struct.unpack_from("<6I", b, q); meshopt = bool(sz & 0x8000000 == 0 and (sz & 0x80000000)) ; zst = bool(sz & 0x8000000); size = sz & 0x3ffffff; A = {}
            for j in range(ln): e = q + 8 + lo + 56 * j; name = b[e:e + 32].split(b"\0")[0].decode().upper(); ix, fmt, off = struct.unpack_from("<III", b, e + 32); A[f"{name}{ix}"] = (fmt, off)
            raw = b[q + 16 + do:q + 16 + do + ds]
            if ds != cnt * size:
                d = np.frombuffer(raw, np.uint8)
                if raw[:4] == b"\x28\xb5\x2f\xfd": from compression import zstd; raw = zstd.decompress(raw); d = np.frombuffer(raw, np.uint8)
                if len(raw) != cnt * size:
                    if head == 0: raw = vertices(d, cnt, size).tobytes()
                    else: t = triangles(d, cnt); raw = (t.astype("<u2") if size == 2 else t.astype("<u4")).tobytes()
            L.append((cnt, size, A, raw))
        res.append(L)
    return res
def read_attr(raw, cnt, size, fmt, off):
    a = np.frombuffer(raw, np.uint8).reshape(cnt, size)[:, off:]
    g = lambda t, n: np.frombuffer(a[:, :n * np.dtype(t).itemsize].tobytes(), t).reshape(cnt, n).astype("f4")
    return {6: lambda: g("<f4", 3), 2: lambda: g("<f4", 4), 16: lambda: g("<f4", 2), 34: lambda: g("<f2", 2), 10: lambda: g("<f2", 4), 37: lambda: g("<i2", 2) / 32767, 35: lambda: g("<u2", 2) / 65535, 41: lambda: g("<f4", 1)}.get(fmt, lambda: None)()
def texture(path, name):
    """one picture of a material as png in the cache"""
    out = os.path.join(CACHE, name + ".png")
    if os.path.exists(out): return out
    im = picture(path); im.thumbnail((1024, 1024)); tmp = out + f".{os.getpid()}.png"; im.convert("RGBA").save(tmp); os.replace(tmp, out); return out
def material(path):
    """color picture, see through or not"""
    import json; key = path.replace("/", "_").replace(".vmat", ""); j = os.path.join(CACHE, key + ".json"); os.makedirs(CACHE, exist_ok=True)
    if os.path.exists(j): return json.load(open(j))
    r = dict(color=None, alpha=False, tint=[1, 1, 1], rough=.7, metal=0)
    try:
        sh, T, V = colors(index()[path + "_c"]); D = s2.data(vm.read(index()[path + "_c"])); I = {t["m_name"]: t["m_nValue"] for t in D["m_intParams"]}; c = [v for k, v in sorted(T.items()) if "olor" in k and v.endswith(".vtex")]
        if c: r["color"] = texture(c[0], key)
        r["alpha"] = bool(I.get("F_ALPHA_TEST") or I.get("F_TRANSLUCENT") or I.get("F_BLEND_MODE")); r["shader"] = sh
        if I.get("F_BLEND_MODE", 0) or "glass" in sh: r["glass"] = True
        for k, v in V.items():
            if k in ("g_vColorTint", "g_vLayer1Tint", "g_vColorTint1"): r["tint"] = [round(float(x), 3) for x in v[:3]]
    except Exception as e: r["why"] = f"{type(e).__name__} {e}"[:100]
    json.dump(r, open(j, "w")); return r
def model(path):
    """[(points n x 3, uv n x 2, triangles m x 3, material)] in the cache as npz. None = can not be read"""
    os.makedirs(CACHE, exist_ok=True); f = os.path.join(CACHE, path.replace("/", "_").replace(".vmdl", "") + ".npz")
    if os.path.exists(f): z = np.load(f, allow_pickle=True); return [tuple(q) for q in z["parts"]] if "parts" in z else None
    d = vm.read(index()[path + "_c"]); B = s2.blocks(d); C = next((s2.kv3(b) for n, b in B if n == "CTRL"), {}); em = C.get("embedded_meshes") or []; L = []; todo = []
    if em:
        lod = [e for e in em if "lod1" not in e["name"] and "lod2" not in e["name"] and "lod3" not in e["name"] and "lod4" not in e["name"]] or em[:1]
        todo = [(s2.kv3(B[e["data_block"]][1]), B[e["vbib_block"]][1]) for e in lod]
    else:
        D = s2.data(d); refs = [str(r).replace("resource:", "").strip('"') for r in D.get("m_refMeshes", [])]
        for r in refs[:1]:
            if r + "_c" in index(): x = vm.read(index()[r + "_c"]); X = s2.blocks(x); todo.append((s2.kv3(next(b for n, b in X if n in ("MDAT", "DATA"))), next(b for n, b in X if n in ("MBUF", "VBIB"))))
    for M, vb in todo:
        V, I = buffers(vb); got = {}
        for o in M["m_sceneObjects"]:
            for c in o["m_drawCalls"]:
                h = c["m_vertexBuffers"][0]["m_hBuffer"]; n, size, A, raw = V[h]
                if h not in got: got[h] = (read_attr(raw, n, size, *A["POSITION0"])[:, :3], read_attr(raw, n, size, *A["TEXCOORD0"])[:, :2] if "TEXCOORD0" in A else np.zeros((n, 2), "f4"))
                k = c["m_indexBuffer"]["m_hBuffer"]; cnt, isz, _, ir = I[k]; t = np.frombuffer(ir, "<u2" if isz == 2 else "<u4")[c["m_nStartIndex"]:c["m_nStartIndex"] + c["m_nIndexCount"]].astype("i8") + c["m_nBaseVertex"]; u, t = np.unique(t, return_inverse=True); L.append((got[h][0][u].astype("f4"), got[h][1][u].astype("f4"), t.reshape(-1, 3).astype("i4"), str(c["m_material"]).replace("resource:", "").strip('"')))
    a = np.empty((len(L), 4), object)
    for i, q in enumerate(L): a[i, 0], a[i, 1], a[i, 2], a[i, 3] = q
    tmp = f + f".{os.getpid()}.npz"; np.savez(tmp, parts=a); os.replace(tmp, f); return L
if __name__ == "__main__":
    for p in sys.argv[1:]: L = model(p); print(p, [(len(v), len(t), m, v.min(0).round(1).tolist(), v.max(0).round(1).tolist()) for v, u, t, m in L]); [print("  ", m, material(m)) for *_, m in L]
