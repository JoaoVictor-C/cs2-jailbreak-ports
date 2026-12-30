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
