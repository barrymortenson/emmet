# SPDX-License-Identifier: Apache-2.0
"""Churning rapids: a band of broken, foaming water across a stream, clear 1 x 2 plates stacked to uneven heights on
clear 1 x 2 bricks, capped with white and clear round plates for foam, spilling into the calm water below over white
wedge plates that point downstream.

m.use("churning_rapids", x, y, z, length=10, width=4, axis="x", height=3, foam="mixed", seed=1, title="Rapids")
builds a stream flowing along the axis ("x" or "y", downstream toward +), `length` studs (8 to 16) along it and
`width` (2 to 8) across, on the studs at height z: a blue bed, then, across the middle of it, the rapids: for each
stud across, a clear 1 x 2 brick laid along the flow with 1 to `height` clear 1 x 2 plates (height 1 to 4) stacked on
it, each column at its own height and set a stud upstream or downstream of its neighbors at random, so the band is
broken and stepped. Round 1 x 1 plates stand on the columns as foam. Just below the band, pairs of 3 x 2 wing plates in
white make tongues of foam pointing downstream (a stud left over across gets a round plate of foam), and the rest of
the stream is clear light blue tiles. foam: "white" (all the round plates white), "clear", or "mixed" (the default).
seed picks the columns' heights, offsets, and foam. Returns the z of the calm water's top, with .crest (the highest
column's top).
"""

import random

from emmet_dsl import Plate
from emmet_dsl.core import fit, in_steps

JOB = "water"
FAMILY = "plates"
SCALE = ("figure",)
STYLE = ("any",)

PROVENANCE = """Emmet's own (session E10), written from the method described in LEGO Waterfall Techniques: Don't Go
Chasing Them, We've Done That for You (docs/techniques/sources.json s071). Not derived from any model file."""

PARTS = [
    "3004",
    "3023b",
    "6141",
    "43722a",
    "43723a",
    "3070b",
    "3069b",
    "2431",
    "3034",
    "3795",
    "3020",
    "3021",
    "3022",
    "3460",
    "3666",
    "3710",
    "3623",
    "3024",
]

FOAM = {
    "white": ("White",),
    "clear": ("Trans-Clear",),
    "mixed": ("White", "White", "Trans-Clear"),
}
BED, WATER, CLEAR = "Blue", "Trans-Light Blue", "Trans-Clear"
TILES = {4: "2431", 2: "3069b", 1: "3070b"}


def build(
    m,
    x,
    y,
    z,
    length=10,
    width=4,
    axis="x",
    height=3,
    foam="mixed",
    seed=1,
    title="Rapids",
):
    """The bed, the rapids, the foam, and the calm water; returns the z of the calm water's top, with .crest."""
    if not 8 <= length <= 16 or not 2 <= width <= 8:
        raise ValueError(
            f"churning_rapids takes a length of 8 to 16 and a width of 2 to 8, not {length}, {width}"
        )
    if axis not in ("x", "y"):
        raise ValueError(f'churning_rapids: axis must be "x" or "y", not {axis!r}')
    if not 1 <= height <= 4:
        raise ValueError(
            f"churning_rapids takes a height of 1 to 4 plates over the bricks, not {height}"
        )
    if foam not in FOAM:
        raise ValueError(
            f"churning_rapids: foam is one of {', '.join(FOAM)}, not {foam!r}"
        )
    rng = random.Random(seed)
    along_x = axis == "x"

    def put(part, color, u, v, h, du, dv, rot=0):
        """A part whose footprint is du along the flow and dv across (as laid with rot along x), its corner u studs
        down the stream and v across, h plates up. Along y the whole layout turns a quarter."""
        if along_x:
            return m.add(part, color, at=(x + u, y + v, z + h), rot=rot)
        return m.add(
            part, color, at=(x + width - v - dv, y + u, z + h), rot=(rot + 1) % 4
        )

    with m.step(f"{title}, bed"):
        for v in range(0, width, 2):
            w = min(2, width - v)
            if along_x:
                m.row(
                    Plate,
                    BED,
                    at=(x, y + v, z),
                    length=length,
                    axis="x",
                    width=w,
                    sizes=(8, 6, 4, 3, 2, 1),
                )
            else:
                m.row(
                    Plate,
                    BED,
                    at=(x + width - v - w, y, z),
                    length=length,
                    axis="y",
                    width=w,
                    sizes=(8, 6, 4, 3, 2, 1),
                )
    a = length // 2 - 2  # the band's first stud along the flow
    offs = [rng.randrange(2) for _ in range(width)]
    tall = [rng.randint(1, height) for _ in range(width)]
    wings = (
        width - width % 2
    )  # the columns the wing pairs cover; one left over gets a round plate
    foot = a + 3
    busy = {}
    for v in range(width):
        busy[v] = {a + offs[v], a + offs[v] + 1}
        busy[v] |= {foot, foot + 1, foot + 2} if v < wings else {foot}
    for v in range(width):
        n = tall[v]

        def column(v=v, n=n):
            u = a + offs[v]
            put("3004", CLEAR, u, v, 1, 2, 1, rot=1)
            for k in range(n):
                put("3023b", CLEAR, u, v, 4 + k, 2, 1, rot=1)

        in_steps(m, f"{title}, column {v + 1}", [(1 + n, column)])
    actions = []
    for v in range(width):
        u = a + offs[v]
        top = 4 + tall[v]
        for k in sorted(rng.sample((0, 1), rng.choice((1, 2)))):
            c = rng.choice(FOAM[foam])
            actions.append(
                (1, lambda u=u + k, v=v, top=top, c=c: put("6141", c, u, v, top, 1, 1))
            )
    in_steps(m, f"{title}, foam on the crest", actions)
    actions = []
    for v in range(0, wings, 2):
        # Wings in pairs, their full edges together, so each pair tapers downstream.
        part = "43722a" if v % 4 == 0 else "43723a"
        actions.append((1, lambda v=v, part=part: put(part, "White", foot, v, 1, 3, 2)))
    if wings < width:
        actions.append((1, lambda: put("6141", "White", foot, width - 1, 1, 1, 1)))
    in_steps(m, f"{title}, foam below", actions)
    for v in range(width):
        row, u = [], 0
        while u < length:
            if u in busy[v]:
                u += 1
                continue
            n = 1
            while n < 4 and u + n < length and u + n not in busy[v]:
                n += 1
            n = 4 if n == 4 else 2 if n >= 2 else 1
            row.append(
                (
                    1,
                    lambda u=u, n=n, v=v: put(
                        TILES[n], WATER, u, v, 1, n, 1, rot=1 if n > 1 else 0
                    ),
                )
            )
            u += n
        in_steps(m, f"{title}, water, row {v + 1}", row)
    return fit(z + 2, crest=z + 4 + max(tall) + 1)


def example(m):
    """Rapids across a stream 10 studs long and 4 wide."""
    m.use("churning_rapids", x=0, y=0, z=0, length=10, width=4)
