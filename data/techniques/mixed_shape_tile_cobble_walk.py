# SPDX-License-Identifier: Apache-2.0
"""Mixed shape tile cobble walk: a fine cobbled walk of 1 x 1 tiles in four shapes (square, round, quarter round, and
round-ended) and two grays, no stone matching its neighbors, with a raised cobbled edge of round tiles on round plates
at a doorstep.

m.use("mixed_shape_tile_cobble_walk", x, y, z, length=8, width=3, seed=1, colors=("Dark Bluish Gray", "Light Bluish
Gray"), threshold="end", title="Cobbled walk") covers a walk `length` studs along x (2 to 32) and `width` across (1 to
6) from (x, y), on the studs at height z (a baseplate or a layer of plates). Every stud gets one 1 x 1 tile: square,
round, quarter round, or round at one end, each of the shaped ones turned at random, in one of `colors`, chosen so
that no stone has the same shape and color as the one before it along the walk or the one beside it, and no two
neighbors share a shape where another will do. threshold lays the row at "start" (x), "end" (x + length - 1), "both",
or "none" as a doorstep edge: a 1 x 1 round plate under each round tile, a plate higher than the walk. seed picks the
stones. The walk keeps clear the space a figure walking along it needs. Returns the z of the walk's top.
"""

import random

from emmet_dsl.core import in_steps

JOB = "path"
FAMILY = "tiles"
SCALE = ("figure",)
STYLE = ("medieval", "town", "fantasy")

PROVENANCE = """Emmet's own (session E10), written from the method described in Review: #10332 Medieval Town Square
(LEGO Icons) (docs/techniques/sources.json s060). Not derived from any model file."""

PARTS = ["3070b", "98138", "25269", "24246", "6141"]

SHAPES = ("3070b", "98138", "25269", "24246")
HEADROOM = (
    15  # plates of clear space over the walk: a figure with a hat and a brick to spare
)


def build(
    m,
    x,
    y,
    z,
    length=8,
    width=3,
    seed=1,
    colors=("Dark Bluish Gray", "Light Bluish Gray"),
    threshold="end",
    title="Cobbled walk",
):
    """The stones row by row, then the doorstep edge; returns the walk's top z."""
    if not 2 <= length <= 32 or not 1 <= width <= 6:
        raise ValueError(
            f"mixed_shape_tile_cobble_walk takes a length of 2 to 32 and a width of 1 to 6, not {length}, {width}"
        )
    if threshold not in ("start", "end", "both", "none"):
        raise ValueError(
            f'mixed_shape_tile_cobble_walk: threshold is "start", "end", "both", or "none", not {threshold!r}'
        )
    if not colors:
        raise ValueError("mixed_shape_tile_cobble_walk needs at least one color")
    rng = random.Random(seed)
    edge = {"start": {0}, "end": {length - 1}, "both": {0, length - 1}, "none": set()}[
        threshold
    ]
    laid = {}
    stones, step_up = [], []
    for i in range(length):
        for j in range(width):
            if i in edge:
                color = rng.choice(colors)
                at = (x + i, y + j, z)
                step_up.append(
                    (
                        2,
                        lambda at=at, c=color: [
                            m.add("6141", c, at=at),
                            m.add("98138", c, at=(at[0], at[1], z + 1)),
                        ],
                    )
                )
                continue
            near = [laid.get((i - 1, j)), laid.get((i, j - 1))]
            combos = [(s, c) for s in SHAPES for c in colors if (s, c) not in near]
            fresh = [sc for sc in combos if sc[0] not in {n[0] for n in near if n}]
            shape, color = rng.choice(fresh or combos)
            laid[(i, j)] = (shape, color)
            turn = rng.randrange(4) if shape in ("25269", "24246") else 0
            at = (x + i, y + j, z)
            stones.append(
                (1, lambda at=at, s=shape, c=color, t=turn: m.add(s, c, at=at, rot=t))
            )
    in_steps(m, f"{title}: stones", stones)
    in_steps(m, f"{title}: doorstep edge", step_up)
    m.keep_clear(
        ((x, y, z + 2), (x + length, y + width, z + 1 + HEADROOM)),
        "a figure walking along the walk",
    )
    return z + 1


def example(m):
    """A short cobbled walk on a plate, with a raised doorstep edge at its far end."""
    from emmet_dsl import Plate

    with m.step("Base"):
        m.fill(Plate, "Dark Tan", at=(0, 0, 0), size=(8, 4))
    m.use("mixed_shape_tile_cobble_walk", x=0, y=0, z=1, length=8, width=4)
