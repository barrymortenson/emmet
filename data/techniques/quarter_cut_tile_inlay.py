# SPDX-License-Identifier: Apache-2.0
"""Quarter-cut tile inlay: a patterned floor of 2 x 2 tiles with two curved corner cutouts, turned in a checkerboard so
four cutouts meet in a circle at every other tile corner, each circle filled with four quarter-round tiles.

m.use("quarter_cut_tile_inlay", x, y, z, length=8, depth=8, pattern="checker", color="Black", color2="Light Nougat",
inlay="Dark Tan", title="Inlay floor") covers the rectangle `length` studs along x and `depth` along y from (x, y), on
the studs at height z: a layer of plates, then 2 x 2 tiles with two 1 x 1 curved cutouts (3396), each turned a quarter
from its neighbors so the cutouts meet in circles 2 studs across on a diamond lattice, each circle filled with four
1 x 1 corner round tiles (25269) in `inlay` (a quarter or half circle where it meets the edge). `length` and `depth` are
even, 4 to 24. pattern: "checker" (the tiles alternate `color` and color2, so every circle sits where two of each
meet), "bands" (rows of tiles alternate along y, so the circles sit on the joints between stripes), or "plain" (all
tiles `color`, the circles alone in `inlay`). Returns the z of the floor's top, z + 2.
"""

from emmet_dsl import Plate
from emmet_dsl.core import in_steps

JOB = "floor"
FAMILY = "tiles"
SCALE = ("figure",)
STYLE = ("town", "classic")

PROVENANCE = """Emmet's own (session E10), written from the method described in 10350: Tudor Corner [Rambling Review]
(docs/techniques/sources.json s005). Not derived from any model file."""

PARTS = ["3396", "25269", "3034", "3795", "3020", "3022"]

PATTERNS = ("checker", "bands", "plain")
# The 1 x 1 corner round's quarter disc is centered on its front-left corner at rot 0; the turn that centers it on
# the corner (dx, dy) of its cell, where dx, dy are 0 (left, front) or 1 (right, back).
QUARTER = {(0, 0): 0, (1, 0): 1, (1, 1): 2, (0, 1): 3}


def build(
    m,
    x,
    y,
    z,
    length=8,
    depth=8,
    pattern="checker",
    color="Black",
    color2="Light Nougat",
    inlay="Dark Tan",
    title="Inlay floor",
):
    """The plates, the cut tiles, and the inlay; returns the z of the floor's top."""
    if length % 2 or depth % 2 or not 4 <= length <= 24 or not 4 <= depth <= 24:
        raise ValueError(
            f"quarter_cut_tile_inlay takes an even length and depth of 4 to 24, not {length}, {depth}"
        )
    if pattern not in PATTERNS:
        raise ValueError(
            f"quarter_cut_tile_inlay's pattern is one of {', '.join(PATTERNS)}, not {pattern!r}"
        )

    plates = []
    for j in range(0, depth, 2):
        i = 0
        while i < length:
            n = min(8, length - i)
            part = Plate(2, n)

            def add(part=part, i=i, j=j, n=n):
                m.add(part, color, at=(x + i, y + j, z), rot=1 if n > 2 else 0)

            plates.append((1, add))
            i += n
    in_steps(m, f"{title}: plates", plates)

    tiles = []
    for tj in range(depth // 2):
        for ti in range(length // 2):
            even = (ti + tj) % 2 == 0
            if pattern == "checker":
                tint = color if even else color2
            elif pattern == "bands":
                tint = color if tj % 2 == 0 else color2
            else:
                tint = color
            # Even tiles have their cutouts front-left and back-right (rot 1), odd ones the other two corners (rot 0),
            # so at every corner where the tile indices sum even, all four tiles meeting there are cut.
            tiles.append(
                (
                    1,
                    lambda ti=ti, tj=tj, even=even, tint=tint: m.add(
                        "3396",
                        tint,
                        at=(x + 2 * ti, y + 2 * tj, z + 1),
                        rot=1 if even else 0,
                    ),
                )
            )
    in_steps(m, f"{title}: tiles", tiles)

    quarters = []
    for vj in range(depth // 2 + 1):
        for vi in range(length // 2 + 1):
            if (vi + vj) % 2:
                continue
            vx, vy = 2 * vi, 2 * vj
            for dx in (0, 1):
                for dy in (0, 1):
                    cx, cy = vx - 1 + dx, vy - 1 + dy
                    if not (0 <= cx < length and 0 <= cy < depth):
                        continue
                    # The cell's corner at the circle's center is the far one from (dx, dy).
                    rot = QUARTER[(1 - dx, 1 - dy)]
                    quarters.append(
                        (
                            1,
                            lambda cx=cx, cy=cy, rot=rot: m.add(
                                "25269", inlay, at=(x + cx, y + cy, z + 1), rot=rot
                            ),
                        )
                    )
    in_steps(m, f"{title}: inlay", quarters)
    return z + 2


def example(m):
    """An 8 x 8 inlay floor, black and light nougat."""
    m.use("quarter_cut_tile_inlay", x=0, y=0, z=0, length=8, depth=8)
