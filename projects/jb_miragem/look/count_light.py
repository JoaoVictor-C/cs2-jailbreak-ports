"""What fills the lightmap? Faces of meshes and triangles of models per area (every one is about one piece, limit at 4096: some millions).    python count_light.py [AREA]"""
import collections, os, sys
import preview, common, gray, house
if __name__ == "__main__":
    common.HERE = os.path.normpath(os.path.join(preview.HERE, "..", "..")); g = common.Game("jb_miragem", "x"); R = preview.Record(g); A = sys.argv[1:]; M = __import__("areas." + A[0], fromlist=["x"]) if A else None
    k = house.build(g, gray, (tuple(M.BOX[0]), tuple(M.BOX[1])) if M else None, A or None); C, P = collections.Counter(), collections.defaultdict(lambda: [0, 0])
    for f, m, s, i in R.meshes: C[k.owner.get(i, "glass")] += sum("tools" not in m[q[2]] for q in f)
    for kv, pos, ang, i in R.points:
        if kv["classname"] != "prop_static" or str(kv.get("bakelighting", 1)) == "0": continue
        n = kv["model"].split("/")[-1][:-5]; q = next((q for q in k.lib.values() if q["model"] == kv["model"]), None); t = q["tris"] if q else 2000; P[(k.owner.get(i, "?"), n)][0] += 1; P[(k.owner.get(i, "?"), n)][1] += t; C[k.owner.get(i, "?") + " props"] += t
    print("total", sum(C.values()), C.most_common()); [print(a, n, c, t) for (a, n), (c, t) in sorted(P.items(), key=lambda q: -q[1][1])[:45]]
