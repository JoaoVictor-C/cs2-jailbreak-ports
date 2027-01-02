"""Finds models and materials that come with CS2, with their sizes (everybody has them: no download for players, nothing in git).
    python projects/jb_hotel_cs2/design/valve_models.py WORD ...        models whose path contains one of the words: low and high corner, size
    python projects/jb_hotel_cs2/design/valve_models.py mat WORD ...    materials"""
import os, struct, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../tools")); import source2 as s2, vpk
P = "C:/Program Files (x86)/Steam/steamapps/common/Counter-Strike Global Offensive/game/csgo/pak01_dir.vpk"
def read(q):
    n, t, pre, arc, off, size = q; f = P if arc == 0x7FFF else P.replace("_dir", f"_{arc:03d}")
    with open(P, "rb") as h: _, ver, tree = struct.unpack("<III", h.read(12)); base = tree + (28 if ver == 2 else 12)
    with open(f, "rb") as h: h.seek(off if arc == 0x7FFF else off - base); return pre + h.read(size)
def bounds(d):
    lo, hi = [1e9] * 3, [-1e9] * 3
    for n, b in s2.blocks(d):
        if n != "MDAT": continue
        for o in s2.kv3(b).get("m_sceneObjects", []): lo = [min(a, b) for a, b in zip(lo, o["m_vMinBounds"])]; hi = [max(a, b) for a, b in zip(hi, o["m_vMaxBounds"])]
    return [round(v, 1) for v in lo], [round(v, 1) for v in hi]
def find(words, ext=".vmdl_c"): return [q for q in vpk.read(P) if q[0].endswith(ext) and any(w in q[0] for w in words)]
if __name__ == "__main__":
    W = sys.argv[1:]
    if W[0] == "mat": [print(q[0][:-2]) for q in find(W[1:], ".vmat_c")]; sys.exit()
    for q in find(W):
        try: lo, hi = bounds(read(q)); print(q[0][:-2], lo, hi, [round(b - a) for a, b in zip(lo, hi)])
        except Exception as e: print(q[0][:-2], type(e).__name__, e)
