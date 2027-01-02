"""Did CS2 get our models as Blender made them? Size, direction, collision, error material.   python projects/jb_miragem/look/check_models.py [WORD in the name]      (after compiling)"""
import glob, json, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); U = "C:/Program Files (x86)/Steam/steamapps/common/Counter-Strike Global Offensive"; G = U + "/game/csgo_addons/jail_sky_games/"; word = sys.argv[1] if sys.argv[1:] else ""
J = {n: q for f in glob.glob(HERE + "/models/*.json") for n, q in json.load(open(f)).items() if word in n}; num = lambda s: [float(v) for v in s.replace("\n", " ").split(",")]
def one(n):
    q = J[n]; f = G + q["model"] + "_c"
    if not os.path.exists(f): return [n + ": not compiled"], 0
    t = subprocess.run([U + "/game/bin/win64/resourceinfo.exe", "-i", f, "-all"], capture_output=True, text=True, errors="replace").stdout; k = t.find("m_hulls"); head = t if k < 0 else t[:k]; out = []
    lo, hi = [num(re.search(a + r"\s*=\s*\[([^\]]+)\]", head)[1]) for a in ("m_vMinBounds", "m_vMaxBounds")]
    if max(abs(a - b) for a, b in zip(lo + hi, q["lo"] + q["hi"])) > .12: out.append(f"{n}: Blender {q['lo']} {q['hi']}, CS2 {[round(v, 2) for v in lo]} {[round(v, 2) for v in hi]}")
    hulls = 0 if k < 0 else len(re.findall(r"m_vMinBounds", t[k:]))
    if hulls != q["hulls"]: out.append(f"{n}: {q['hulls']} hulls made, {hulls} in CS2")
    if "models/dev/error" in t or "materials/error" in t: out.append(n + ": error material")
    return out, os.path.getsize(f)
if __name__ == "__main__":
    with ThreadPoolExecutor(8) as p: r = list(p.map(one, J))
    bad = [b for q, _ in r for b in q]; [print("PROBLEM", b) for b in bad]; print(f"{len(J)} models checked in CS2 files, {sum(s for _, s in r) / 1e6:.2f} MB, {len(bad)} problems"); sys.exit(bool(bad))
