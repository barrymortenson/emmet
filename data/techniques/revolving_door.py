# SPDX-License-Identifier: Apache-2.0
"""Revolving door: a hotel's or a department store's grand entrance, a glass drum half out of the wall with four
glass wings around a center post, glass sides, and a canopy cap the wall above stands on.

m.use("revolving_door", x, y, z, length=14, rows=8, offset=3, color="Tan", post="Light Bluish Gray",
glass="Trans-Clear", canopy="Dark Bluish Gray", title="Revolving door") builds a front wall (its face to -y) one
stud thick and `length` studs long from (x, y), `rows` bricks tall from z (at least 7), with the drum's 8-stud opening
`offset` studs from its start. The drum is 8 wide and 6 deep, centered on the wall line (3 studs out, 3 in): a floor,
a post of 2 x 2 round bricks, four wings of clear 1 x 2 bricks in a pinwheel, a 1 x 6 x 5 glass panel each side, and a
cap two plates thick, tiled in `canopy`. It keeps clear the approach in front of the drum and behind it. Returns the
z of the wall's top, with .door_top (the z of the drum's cap) and .door ((x0, y0), (x1, y1), the drum's footprint).
"""

from emmet_dsl import Plate, Tile
from emmet_dsl.core import APPROACH, fit

JOB = "door"
FAMILY = "frames and glass"
SCALE = ("figure",)
STYLE = ("town",)

PROVENANCE = """Emmet's own (session E4), written from general building knowledge: a revolving door as a glass drum
standing half out of the facade, four glass wings around a post under a canopy, as grand hotel, bank, and department
store entrances show it; a figure-scale answer to "a turnstile glass door or a grand entrance".
Not derived from any model file."""

PARTS = [
    "3941",
    "3065",
    "59349",
    "3036",
    "3032",
    "3068b",
    "87079",
    "3004",
    "3010",
    "3009",
    "3008",
]

WIDE, DEEP, HIGH = (
    8,
    6,
    5,
)  # the drum's footprint and its height in bricks (wings, post, and glass)


def build(
    m,
    x,
    y,
    z,
    length=14,
    rows=8,
    offset=3,
    color="Tan",
    post="Light Bluish Gray",
    glass="Trans-Clear",
    canopy="Dark Bluish Gray",
    title="Revolving door",
):
    """The drum and the wall around it; returns the wall's top."""
    if rows < 7:
        raise ValueError(
            f"revolving_door needs 7 rows or more (the drum is 6), not {rows}"
        )
    if offset < 1 or offset + WIDE > length - 1:
        raise ValueError(
            f"the drum's {WIDE}-stud opening at offset {offset} doesn't fit a wall {length} long"
        )
    x0, y0 = x + offset, y - DEEP // 2
    with m.step(f"{title}: drum floor"):
        m.fill(Plate, canopy, at=(x0, y0, z), size=(WIDE, DEEP))
    inner = (x0 + 1, y0)  # the 6 x 6 inside the glass sides
    with m.step(f"{title}: post"):
        for k in range(HIGH):
            m.add("3941", post, at=(inner[0] + 2, inner[1] + 2, z + 1 + 3 * k))
    # Four wings in a pinwheel around the post, each a stack of clear 1 x 2 bricks: (cell, along x).
    wings = [((3, 4), False), ((2, 0), False), ((4, 2), True), ((0, 3), True)]
    for n, ((i, j), along_x) in enumerate(wings):
        with m.step(f"{title}: wing {n + 1}"):
            for k in range(HIGH):
                m.add(
                    "3065",
                    glass,
                    at=(inner[0] + i, inner[1] + j, z + 1 + 3 * k),
                    rot=1 if along_x else 0,
                )
    with m.step(f"{title}: glass sides"):
        m.add("59349", glass, at=(x0, y0, z + 1))
        m.add("59349", glass, at=(x0 + WIDE - 1, y0, z + 1))
    with m.step(f"{title}: cap"):
        m.fill(Plate, canopy, at=(x0, y0, z + 16), size=(WIDE, DEEP))
        m.fill(Plate, canopy, at=(x0, y0, z + 17), size=(WIDE, DEEP))
    with m.step(f"{title}: canopy tiles"):
        m.fill(Tile, canopy, at=(x0, y0, z + 18), size=(WIDE, y - y0))
    opening = [(x0 + i, y) for i in range(WIDE)]
    m.wall(x, y, z, length, color=color, rows=6, openings=opening)
    top = z + 18
    m.wall(x, y, top, length, color=color, rows=rows - 6)
    top += 3 * (rows - 6)
    m.keep_clear(
        [
            ((x0, y0 - APPROACH, z + 1), (x0 + WIDE, y0, z + 16)),
            ((x0, y0 + DEEP, z + 1), (x0 + WIDE, y0 + DEEP + APPROACH, z + 16)),
        ],
        f"a figure walking up to {title}",
    )
    return fit(top, door_top=z + 18, door=((x0, y0), (x0 + WIDE, y0 + DEEP)))


def example(m):
    """A hotel's front wall with its revolving door, on a plate."""
    with m.step("Base"):
        m.fill(Plate, "Dark Bluish Gray", at=(0, -7, 0), size=(14, 14))
    m.use("revolving_door", x=0, y=0, z=1)
