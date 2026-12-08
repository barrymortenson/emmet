# SPDX-License-Identifier: Apache-2.0
"""Warm mixed tile floor: a floor of 2 x 2 tiles mostly in one pale color, with tiles in two related warm colors
scattered through it at random, so it reads as mottled terracotta or sandstone rather than one flat color.

m.use("warm_mixed_tile_floor", x, y, z, length=8, depth=6, scheme="terracotta", share=0.35, border=False, seed=1,
title="Floor") covers the rectangle `length` studs along x and `depth` along y from (x, y), on the studs at height z: a
layer of plates in strips, then 2 x 2 tiles over all of it (a 1 x 2 or 1 x 1 tile where an odd edge leaves room for
only that). `length` and `depth` are 2 to 32. scheme picks the three colors: "terracotta" (light yellow mixed with
light orange and pearl gold), "sandstone" (tan mixed with light yellow and dark tan), or "slate" (light bluish gray mixed
with sand blue and dark bluish gray). share (0 to 0.6) is about how many tiles are one of the two mix colors, the rest
the main color; seed picks which. border=True lays a 1-stud border of the darkest mix color round the edge (length and
depth then 4 or more). Returns the z of the floor's top, z + 2.
"""

import random

from emmet_dsl import Plate
from emmet_dsl.core import in_steps

JOB = "floor"
FAMILY = "tiles"
SCALE = ("figure",)
STYLE = ("town", "medieval")

PROVENANCE = """Emmet's own (session E10), written from the method described in Creator Expert review: 10270
Bookshop - The techniques (docs/techniques/sources.json s003). Not derived from any model file."""

PARTS = [
    "3068b",
    "3069b",
    "3070b",
    "3020",
    "3021",
    "3022",
    "3023b",
    "3024",
    "3710",
    "3666",
    "3460",
    "3795",
    "3034",
    "3832",
    "4477",
    "60479",
]

SCHEMES = {
    "terracotta": ("Bright Light Yellow", ("Bright Light Orange", "Pearl Gold")),
    "sandstone": ("Tan", ("Bright Light Yellow", "Dark Tan")),
    "slate": ("Light Bluish Gray", ("Sand Blue", "Dark Bluish Gray")),
}


def build(
    m,
    x,
    y,
    z,
    length=8,
    depth=6,
    scheme="terracotta",
    share=0.35,
    border=False,
    seed=1,
    title="Floor",
):
    """The plates and the tiles; returns the z of the floor's top."""
    if not 2 <= length <= 32 or not 2 <= depth <= 32:
        raise ValueError(
            f"warm_mixed_tile_floor takes a length and depth of 2 to 32, not {length}, {depth}"
        )
    if scheme not in SCHEMES:
        raise ValueError(
            f"warm_mixed_tile_floor's scheme is one of {', '.join(SCHEMES)}, not {scheme!r}"
        )
    if not 0 <= share <= 0.6:
        raise ValueError(f"warm_mixed_tile_floor's share is 0 to 0.6, not {share}")
    if border and min(length, depth) < 4:
        raise ValueError(
            "warm_mixed_tile_floor needs a length and depth of 4 or more for a border"
        )
    main, mix = SCHEMES[scheme]
    rng = random.Random(seed)

    # The plates under it, in strips 2 studs wide along x (a 1-wide strip when depth is odd).
    plates = []
    j = 0
    while j < depth:
        w = 2 if depth - j >= 2 else 1
        i = 0
        while i < length:
            n = min(8, length - i)
            if n in (5, 7):  # no plate 5 or 7 long: a shorter one, the rest next
                n -= 1
            part = Plate(w, n) if w <= n else Plate(n, w)

            def add(part=part, i=i, j=j, w=w, n=n):
                m.add(part, main, at=(x + i, y + j, z), rot=1 if n > w else 0)

            plates.append((1, add))
            i += n
        j += w
    in_steps(m, f"{title}: plates", plates)

    edge = mix[1]
    tiles = []
    x0, y0, x1, y1 = (1, 1, length - 1, depth - 1) if border else (0, 0, length, depth)
    for j in range(y0, y1, 2):
        for i in range(x0, x1, 2):
            w, d = min(2, x1 - i), min(2, y1 - j)
            part = {(2, 2): "3068b", (1, 1): "3070b"}.get((w, d), "3069b")
            color = rng.choice(mix) if rng.random() < share else main

            def add(part=part, i=i, j=j, w=w, d=d, color=color):
                m.add(part, color, at=(x + i, y + j, z + 1), rot=1 if w > d else 0)

            tiles.append((1, add))
    if border:
        for i in range(0, length, 2):
            for jj in (0, depth - 1):
                w = min(2, length - i)
                part = "3069b" if w == 2 else "3070b"
                tiles.append(
                    (
                        1,
                        lambda part=part, i=i, jj=jj, w=w: m.add(
                            part,
                            edge,
                            at=(x + i, y + jj, z + 1),
                            rot=1 if w == 2 else 0,
                        ),
                    )
                )
        for j in range(1, depth - 1, 2):
            for ii in (0, length - 1):
                d = min(2, depth - 1 - j)
                part = "3069b" if d == 2 else "3070b"
                tiles.append(
                    (
                        1,
                        lambda part=part, j=j, ii=ii: m.add(
                            part, edge, at=(x + ii, y + j, z + 1)
                        ),
                    )
                )
    in_steps(m, f"{title}: tiles", tiles)
    return z + 2


def example(m):
    """A floor 8 x 6 studs of mixed warm tiles."""
    m.use("warm_mixed_tile_floor", x=0, y=0, z=0, length=8, depth=6)
