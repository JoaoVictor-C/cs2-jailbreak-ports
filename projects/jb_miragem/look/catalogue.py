"""Which models are there? Names, sizes and a picture.   python projects/jb_miragem/look/catalogue.py WORD [WORD ...]      our library (183 models) and own ones
    python projects/jb_miragem/look/catalogue.py --valve WORD [WORD ...]     models of CS2 itself (all words must be in the path). With --pic: a picture of the first 12
Pictures of the whole library: TEMP/hotel_library/sheet.jpg"""
import glob, json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import valve_mesh, materials
def size(path):
    L = valve_mesh.model(path); import numpy as np; v = np.concatenate([q[0] for q in L]); return [round(float(x)) for x in v.min(0)], [round(float(x)) for x in v.max(0)], sum(len(q[2]) for q in L)
if __name__ == "__main__":
    A = [a.lower() for a in sys.argv[1:] if not a.startswith("--")]
    if "--valve" not in sys.argv:
        D = json.load(open(f"{HERE}/../../jb_hotel_cs2/design/library.json")); [D.update(json.load(open(f))) for f in glob.glob(f"{HERE}/models/*.json")]
        for n, q in sorted(D.items()):
            if not A or any(a in n.lower() for a in A): print(f"{n:36} {q['tris']:6} triangles  from {q['lo']} to {q['hi']}  {'solid' if q['hulls'] else 'walk through'}")
    else:
        L = sorted(p for p in (q[:-2] for q in valve_mesh.index()) if p.endswith(".vmdl") and all(a in p.lower() for a in A)); print(len(L), "models")
        for p in L[:60]:
            try: print(p, *size(p) if len(L) < 40 else "")
            except Exception as e: print(p, "can not be read:", type(e).__name__)
