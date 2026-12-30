"""Materials and planting specific to the sanctuary."""
import math
import random

from shapely.geometry import Point
import art
from common import M, lit

PAVE = M("d1_limestone")


def materials():
    """Offset courses with shallow worn joints. One repeat spans 512 world units."""
    import numpy as np
    from PIL import Image

    n = 1024
    y, x = np.mgrid[:n, :n]
    cloud = art.noise(n, 410, 1.7)
    grit = art.noise(n, 411, .75)
    erosion = art.noise(n, 412, 1.25)
    row = y // 128
    u = (x + (row % 2) * 128) % n
    tone = np.random.default_rng(413).uniform(-6, 6, (8, 4))[row, u // 256]
    edge = np.minimum(np.abs((u + 128) % 256 - 128), np.abs((y + 64) % 128 - 64))
    joint = np.exp(-edge / (1.2 + erosion ** 3 * 5))
    value = tone + 21 * (cloud - .5) + 15 * (grit - .5) - 34 * joint
    color = np.array([183, 183, 179]) + value[..., None]
    normal = art.bumps(.035 * grit - .22 * joint, .85)
    lit("d1_limestone", None, picture=Image.fromarray(color.astype("uint8")), normal=normal, rough=.78)


    # Weathering is local to District 1 so standalone minigames keep their materials.
    vein = np.exp(-abs(erosion-.51)*110)
    pore = np.maximum(0,.35-grit)*40
    for material,base,contrast in [("d1_travertine",(211,204,187),29),("d1_basalt",(98,108,124),49)]:
        wear = contrast*(cloud-.48)+22*(grit-.5)-20*vein-pore
        surface = np.clip(np.array(base)+wear[...,None],0,255).astype("uint8")
        lit(material,None,picture=Image.fromarray(surface),normal=art.bumps(.12*grit-.06*vein,.8),rough=.74)
    lit("d1_foam",(169,206,218),line=1,rough=.38)


def grove(g, bed, z, seed, limit):
    """Leave grass between groups. Keep the tallest fronds in the interior."""
    rng = random.Random(seed)
    inner = bed.buffer(-28)
    if inner.is_empty:
        return
    left, bottom, right, top = inner.bounds
    placed = []
    for _ in range(80):
        x, y = rng.uniform(left, right), rng.uniform(bottom, top)
        if not inner.contains(Point(x, y)) or any(math.dist((x, y), p) < 100 for p in placed):
            continue
        angle = rng.uniform(0, math.tau)
        for kind, radius, turn, size in (("fern", 0, 0, 1.38), ("hosta", 49, .3, .98),
                                         ("leaf", 44, 1.6, .78), ("fern", 63, -1, .82)):
            p = x + radius * math.cos(angle + turn), y + radius * math.sin(angle + turn)
            if inner.contains(Point(p)) and all(math.dist(p, q) >= 38 for q in placed):
                art.plant(g, kind, (*p, z), rng, (size * .92, size * 1.06))
                placed.append(p)
                if len(placed) >= limit:
                    return


def border(g, slab, points, z, seed, tree=None):
    """Low planting against a fixed edge. Never place a tree in the walking lane."""
    from shapely.geometry import Polygon
    bed = Polygon(points)
    slab(bed, z-4, z+4, art.GRASS, M("h_ivory"), 256)
    if tree:
        x, y, yaw, scale = tree
        assert bed.contains(Point(x,y))
        g.prop(art.MODEL["tree"], (x,y,z-4), yaw, scale, probed=True)
        bed = bed.difference(Point(x,y).buffer(22))
    grove(g, bed, z+4, seed, math.ceil(bed.area / 3800))

def court_edge(g, slab, x, y, z, land, court, walk):
    """Site-specific gardens. Reserve a player hull beyond each formation."""
    from shapely.geometry import box
    stone, dark = M("d1_travertine"), M("d1_basalt")
    reserved = court.buffer(32).union(walk)

    def check(shape):
        assert land.contains(shape) and shape.disjoint(reserved), shape.bounds
        return shape

    def bed(left, bottom, right, top, seed, trees=()):
        # Round the corners of the coping and recess the grass inside it.
        base = check(box(left+30,bottom+30,right-30,top-30).buffer(30,quad_segs=3))
        soil = base.buffer(-10,join_style=2)
        slab(base,z-2,z+6,dark)
        slab(base.difference(soil),z+6,z+12,stone)
        slab(soil,z+6,z+9,art.GRASS,stone,256)
        for kind,tx,ty,yaw,scale in trees:
            assert soil.contains(Point(tx,ty).buffer(15))
            g.model("mer_"+kind,(tx,ty,z+9),yaw,scale,probed=False)
            soil = soil.difference(Point(tx,ty).buffer(15))
        grove(g,soil,z+9,seed,math.ceil(soil.area/4700))

    def seat(tx,ty):
        check(box(tx-60,ty-17,tx+60,ty+17))
        g.model("mer_seat",(tx,ty,z),90,probed=False)

    if x == -7220:
        bed(-7580,4090,-6960,4270,932,[("olive",-7440,4170,34,1.24),
                                       ("cypress",-7050,4208,183,1.08)])
        seat(-7380,4056)
        bed(-7380,2910,-7080,3030,933,[("olive",-7150,2970,226,.83)])
    elif x == -2150:
        bed(-2330,3230,-1970,3340,934,[("cypress",-2188,3282,72,.78),
                                       ("cypress",-2113,3292,210,1.03)])
    else:
        bed(964,1310,1420,1440,935,[("olive",1062,1370,152,.69)])
        seat(1150,1273)
        for tx in (936,1448):
            check(Point(tx,1375).buffer(26))
            g.model("d1_pier_168_15",(tx,1375,z),0,1,probed=False)
        slab(check(box(910,1352,1474,1398)),z+168,z+183,stone)
        slab(check(box(906,1348,1478,1402)),z+183,z+189,dark)
        g.model("mer_lamp",(1330,1375,z+168),90,.56,probed=False)
