"""What is a good looking map made of? Counts materials, objects and lamps in compiled maps. Numbers only, nothing is copied.
    python projects/jb_hotel_cs2/design/look_numbers.py MAP_OR_VPK_OR_WORKSHOP_ID ..."""
import os, re, struct, sys
from collections import Counter
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../tools")); import source2 as s2
GAME = "C:/Program Files (x86)/Steam/steamapps/common/Counter-Strike Global Offensive/game"
def path(m): return m if m.isdigit() or os.path.exists(m) else next(p for p in (f"{GAME}/csgo/maps/{m}.vpk", f"{GAME}/csgo_addons/jail_sky_games/maps/{m}.vpk") if os.path.exists(p))
def count(m):
    f = s2.files(path(m), ("vwnod_c", "vents_c")); mats = Counter(); props = Counter(); deco = 0
    for n, d in f.items():
        if not n.endswith("vwnod_c"): continue
        q = s2.data(d)
        for a in q.get("m_aggregateSceneObjects", []):
            r = os.path.basename(a["m_renderableModel"])[:-5]; k = max(1, len(a["m_aggregateMeshes"])); t = re.sub(r"^.*?_agg(_merge)?\d*_(\d+_)?", "", r); t = re.sub(r"_\d+$", "", t) if "merge" not in r else t
            (props if "_model_" in r or "_merge" not in r and "_world_" not in r else mats)[t] += k
        for o in q.get("m_sceneObjects", []):
            r = o["m_renderableModel"]
            if "overlay" in r: deco += 1
            if r.startswith("models/"): props[os.path.basename(r)[:-5]] += 1
    E = s2.entities(f); L = [e for e in E if str(e.get("classname", "")).startswith("light_")]; allm = mats + props
    has = lambda *w: sum(1 for k in allm if any(x in k.lower() for x in w))
    return dict(map=f["name"].split("/")[-1][:-4], materials=len(allm), blend=has("blend"), trim=has("trim", "molding", "moulding", "baseboard"), overlay=has("decal", "overlay", "stain", "leak", "grime", "graffiti", "poster", "sign", "dirt", "crack", "puddle"), pieces=sum(allm.values()), lamps=len(L), sky=sum(e["classname"] == "light_environment" for e in L), props=sum(e.get("classname", "").startswith("prop_") for e in E)), allm, L
if __name__ == "__main__":
    for i, m in enumerate(sys.argv[1:]):
        try: r, M, L = count(m)
        except Exception as e: print(m, "FAILED", type(e).__name__, str(e)[:120]); continue
        if not i: print("  ".join(f"{k:>10}" for k in r))
        print("  ".join(f"{str(v):>10}" for v in r.values()), flush=True)
