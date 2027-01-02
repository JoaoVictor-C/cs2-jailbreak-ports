"""mistakes on purpose: check_place.py selftest must find each of them (used by check_place.py --selftest)"""
import gray
q = next(s for s in gray.SPACE if "SALON" in s["n"]); X0, Y0, X1, Y1 = q["p"].bounds; X, Y, Z = (X0 + X1) / 2, (Y0 + Y1) / 2, q["z"]
BOX = ((X - 1100, Y - 700, Z - 30), (X + 1000, Y + 700, q["top"] + 20))
import shapely; B = shapely.box(*BOX[0][:2], *BOX[1][:2]); DOOR = next((o for o in gray.OPEN if o[1] == Z and 90 < o[2] - o[1] and 200 < o[0].area < 9000 and B.contains(o[0])), None); BLOCK = next((b for b in gray.SOLID if b[1] == Z and 20 < b[2] - b[1] < 80 and 200 < b[0].area < 20000 and B.contains(b[0])), None)
def plan(k): (k.hide(*[v + d for v, d in zip(BLOCK[0].bounds, (-1, -1, 1, 1))], BLOCK[1], BLOCK[2]) if BLOCK else None)        # INVISIBLE
def build(k):
    if DOOR: c = DOOR[0].centroid; k.prop("GreenChair_01", c.x, c.y, Z)        # IN A DOOR
    C = "GreenChair_01"; k.prop(C, X, Y, Z); k.prop(C, X + 100, Y, Z + 5)                                    # right | FLOATS
    k.prop(C, X + 200, Y, Z); k.prop(C, X + 205, Y + 4, Z)                                                 # IN EACH OTHER
    k.prop(C, X + 300, Y, Z - 14); k.prop(C, X + 400, Y, Z, solid=False)                                    # IN THE WALL | WALK THROUGH
    k.lamp(X, Y, Z + 200); k.ball(X + 100, Y + 200, Z + 200, 8, "lit"); k.lamp(X + 100, Y + 200, Z + 200)    # LIGHT | FLOATS | right
    k.cyl(X + 100, Y + 300, Z + 200, q["top"], 1, "brass"); k.ball(X + 100, Y + 300, Z + 198, 8, "lit")      # right: hangs from the ceiling
    k.box((X, Y + 100, Z), (X + 40, Y + 140, Z + 30), "walnut", solid=True); k.box((X + 10, Y + 110, Z + 10), (X + 50, Y + 150, Z + 30), "marble", solid=True)        # FLICKERS
    k.text("IN THE AIR", X, Y - 200, Z + 80, 270, 40)                                                        # LETTERS
