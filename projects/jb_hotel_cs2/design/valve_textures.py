"""Contact sheet of materials that come with CS2: what does it look like, how big is the picture?
    python projects/jb_hotel_cs2/design/valve_textures.py OUT.jpg WORD ...        materials whose path contains a word. Only to look at, never save a picture of Valve in the repo"""
import io, os, re, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from valve_models import P, find, read, s2, vpk
from PIL import Image, ImageDraw
ALL = None
def picture(path):
    """the biggest picture of a compiled texture as PIL image"""
    global ALL
    if ALL is None: ALL = {q[0]: q for q in vpk.read(P) if q[0].endswith(".vtex_c")}
    d = read(ALL[path + "_c"]); size = struct.unpack_from("<I", d)[0]; o, n = struct.unpack_from("<II", d, 8)
    for p in range(8 + o, 8 + o + 12 * n, 12):
        if d[p:p + 4] == b"DATA": a, s = struct.unpack_from("<II", d, p + 4); h = p + 4 + a
    w, hh, _ = struct.unpack_from("<HHH", d, h + 20); f, mips = d[h + 26], d[h + 27]; eo, en = struct.unpack_from("<II", d, h + 32); packed = None
    for i in range(en):
        q = h + 32 + eo + 12 * i; t, a, s = struct.unpack_from("<III", d, q)
        if t == 4: b = q + 4 + a; flag, _, k = struct.unpack_from("<III", d, b); packed = struct.unpack_from(f"<{k}I", d, b + 12) if flag else None
    bpp = {1: 8, 2: 16, 4: 4, 20: 16, 27: 8, 21: 16, 22: 16}[f]; raw = (lambda w, h: max(1, (w + 3) // 4) * max(1, (h + 3) // 4) * bpp) if f != 4 else (lambda w, h: w * h * 4); want = raw(w, hh); last = packed[0] if packed else want; b = d[-last:]
    if packed and last < want: out = bytearray(); s2.lz4(b, out); b = bytes(out)
    if f == 4: return Image.frombytes("RGBA", (w, hh), b)
    four = {1: 71, 2: 77, 20: 98, 27: 80, 21: 83, 22: 83}[f]; dds = b"DDS " + struct.pack("<7I44x", 124, 0x1007, hh, w, 0, 1, 1) + struct.pack("<2I4s5I", 32, 4, b"DX10", 0, 0, 0, 0, 0) + struct.pack("<5I", 0x1000, 0, 0, 0, 0) + struct.pack("<5I", four, 3, 0, 1, 0)
    return Image.open(io.BytesIO(dds + b))
def colors(q):
    D = s2.data(read(q)); return D.get("m_shaderName"), {t["m_name"]: str(t["m_pValue"]).replace("resource:", "").strip('"') for t in D["m_textureParams"]}, {t["m_name"]: t["m_value"] for t in D["m_vectorParams"] if "Tint" in t["m_name"]}
if __name__ == "__main__":
    L = []
    for q in find(sys.argv[2:], ".vmat_c"):
        try:
            sh, T, V = colors(q); c = [v for k, v in T.items() if "olor" in k and not v.startswith("materials/default")]
            if c: i = picture(c[0]); L.append((q[0][:-2], i.size, i.convert("RGB")))
        except Exception as e: print(q[0], type(e).__name__, str(e)[:80])
    w, n = 380, 5; S = Image.new("RGB", (w * n, (w + 30) * ((len(L) + n - 1) // n)), "white"); D = ImageDraw.Draw(S)
    for k, (name, z, i) in enumerate(L): i.thumbnail((w - 6, w - 6)); x, y = w * (k % n), (w + 30) * (k // n); S.paste(i, (x, y)); p = name.split("/"); D.text((x + 2, y + w), p[-1][:52], fill="black"); D.text((x + 2, y + w + 12), "/".join(p[:-1])[-44:] + f" {z[0]}x{z[1]}", fill="black")
    S.save(sys.argv[1], quality=85); print(len(L), "materials", S.size)
