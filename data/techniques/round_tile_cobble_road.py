# SPDX-License-Identifier: Apache-2.0
"""Round tile cobble road: a cobbled street of 1 x 1 round tiles, one on every stud of a plate base, between raised
pavements of square tiles.

m.use("round_tile_cobble_road", x, y, z, length=8, width=6, pavement=2, curb=2, seed=1, pattern="plain",
cobbles=("Light Bluish Gray", "Dark Bluish Gray"), base="Dark Bluish Gray", walk="Light Bluish Gray", title="Cobbled
road") builds a road running along x, `length` studs long (2 to 32), from (x, y) with its bottom at z on studs: a
layer of plates in `base` under it all, a carriageway `width` studs across (2 to 32) covered with 1 x 1 round tiles,
one a stud, and on each side a pavement `pavement` studs wide (0 to 4) standing `curb` plates higher (1 or 2) on
plates, finished with 2 x 2 and 1 x 2 tiles in `walk`. pattern sets the cobbles: "plain" all in the first of
`cobbles`; "speckled" about one in five in the second, at random; "courses" every fourth row across the road in the
second, like the setts' bands. seed picks the speckles. The road keeps clear the space above it that a figure or a car
needs. Returns the z of the cobbles' top.
"""

import random

from emmet_dsl import Plate
from emmet_dsl.core import in_steps

JOB = "road"
FAMILY = "round parts"
SCALE = ("figure",)
STYLE = ("town", "medieval")

PROVENANCE = """Emmet's own (session E10), written from the method described in L-Gauge Reference Instructions Sheet
308: MILS MultiRoad Cobblestone Road 32 (docs/techniques/sources.json s065). Not derived from any model file."""

PARTS = ["98138", "3068b", "3069b", "3070b", "3034", "3460", "3020"]

HEADROOM = (
    15  # plates of clear space over the road: a figure with a hat and a brick to spare
)


def build(
    m,
    x,
    y,
    z,
    length=8,
    width=6,
    pavement=2,
    curb=2,
    seed=1,
    pattern="plain",
    cobbles=("Light Bluish Gray", "Dark Bluish Gray"),
    base="Dark Bluish Gray",
    walk="Light Bluish Gray",
    title="Cobbled road",
):
    """The base, the pavements, then the cobbles row by row; returns the cobbles' top z."""
    if not 2 <= length <= 32 or not 2 <= width <= 32:
        raise ValueError(
            f"round_tile_cobble_road takes a length and width of 2 to 32, not {length}, {width}"
        )
    if not 0 <= pavement <= 4 or curb not in (1, 2):
        raise ValueError(
            "round_tile_cobble_road takes a pavement 0 to 4 studs wide and a curb of 1 or 2 plates"
        )
    if pattern not in ("plain", "speckled", "courses"):
        raise ValueError(
            f'round_tile_cobble_road: pattern is "plain", "speckled", or "courses", not {pattern!r}'
        )
    rng = random.Random(seed)
    road = y + pavement  # the carriageway's near edge
    span = width + 2 * pavement
    plates = []
    for j in range(0, span, 2):
        for i in range(0, length, 8):
            size = (min(8, length - i), min(2, span - j))
            plates.append(
                (
                    1,
                    lambda at=(x + i, y + j, z), size=size: m.fill(
                        Plate, base, at=at, size=size
                    ),
                )
            )
    in_steps(m, f"{title}: base", plates)

    walks = []
    for edge in (y, road + width) if pavement else ():
        for level in range(curb):
            for i in range(0, length, 8):
                n = min(8, length - i)
                walks.append(
                    (
                        (pavement + 1) // 2,
                        lambda edge=edge, level=level, i=i, n=n: m.fill(
                            Plate,
                            walk,
                            at=(x + i, edge, z + 1 + level),
                            size=(n, pavement),
                        ),
                    )
                )
        for j in range(0, pavement, 2):
            d = min(2, pavement - j)
            for i in range(0, length, 2):
                w = min(2, length - i)
                part = {
                    (2, 2): "3068b",
                    (1, 2): "3069b",
                    (2, 1): "3069b",
                    (1, 1): "3070b",
                }[(w, d)]
                rot = 1 if (w, d) == (2, 1) else 0
                at = (x + i, edge + j, z + 1 + curb)
                walks.append(
                    (
                        1,
                        lambda part=part, at=at, rot=rot: m.add(
                            part, walk, at=at, rot=rot
                        ),
                    )
                )
    in_steps(m, f"{title}: pavements", walks)

    stones = []
    for i in range(length):
        for j in range(width):
            if pattern == "speckled":
                color = cobbles[-1] if rng.random() < 0.2 else cobbles[0]
            elif pattern == "courses":
                color = cobbles[-1] if i % 4 == 3 else cobbles[0]
            else:
                color = cobbles[0]
            stones.append(
                (
                    1,
                    lambda at=(x + i, road + j, z + 1), c=color: m.add(
                        "98138", c, at=at
                    ),
                )
            )
    in_steps(m, f"{title}: cobbles", stones)
    m.keep_clear(
        ((x, road, z + 3), (x + length, road + width, z + 2 + HEADROOM)),
        "a figure or a car on the road",
    )
    return z + 2


def example(m):
    """A short cobbled street with pavements, its stones speckled."""
    m.use(
        "round_tile_cobble_road", x=0, y=0, z=0, length=8, width=6, pattern="speckled"
    )
