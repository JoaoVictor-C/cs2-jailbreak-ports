"""The VIEWS of the areas as a list for pictures inside CS2 (projects/jb_hotel_cs2/design/look.py OUT jb_miragem FILE).    python game_views.py OUT.txt [AREA ...]"""
import importlib, sys
import preview, common, gray, house        # noqa: F401  (paths)
if __name__ == "__main__":
    L = []
    for a in sys.argv[2:] or house.AREAS:
        for n, v in importlib.import_module("areas." + a).VIEWS.items(): L.append(f"{a}_{n} " + " ".join(str(round(x, 1)) for x in v[:5]))
    open(sys.argv[1], "w", encoding="utf8", newline="\n").write("\n".join(L) + "\n"); print(len(L), "views")
