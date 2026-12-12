# SPDX-License-Identifier: Apache-2.0
"""Rounded building corner: a shop's front-left corner rounded off in 4 x 4 round corner bricks, with bands of a trim
color running around the curve and along both walls, the walls running on from it in a running bond.

m.use("rounded_building_corner", x, y, z, length=8, depth=8, rows=6, bands=(0, 5), color="Medium Azure",
trim="White", title="Corner") builds two walls one stud thick from z, `rows` bricks tall: the front (its face to
-y) `length` studs along x from (x, y), and the left side `depth` studs along y from (x, y), the corner where they meet
a quarter circle 4 studs across, with its outer curve to the front left. The courses in `bands` (counted from 0) are
in `trim`, all the way round: a plinth, a sill line, or a cornice band. `length` and `depth` are 6 or more. Returns the z of the walls' top.
"""

from emmet_dsl import Brick

JOB = "wall"
FAMILY = "curved slopes"
SCALE = ("figure",)
STYLE = ("modern",)

PROVENANCE = """Emmet's own (session E4), written from general building knowledge: a building's street corner rounded
with round corner bricks, often with a curved corner window, as current City shops and corner modular buildings show
it. Not derived from any model file."""

PARTS = ["48092", "3004", "3010", "3009", "3008", "3622"]


def build(
    m,
    x,
    y,
    z,
    length=8,
    depth=8,
    rows=6,
    bands=(0, 5),
    color="Medium Azure",
    trim="White",
    title="Corner",
):
    """The corner, a course at a time, with the two walls; returns their top."""
    if length < 6 or depth < 6:
        raise ValueError(
            f"rounded_building_corner needs walls 6 studs or more, not {length} x {depth}"
        )
    for k in range(rows):
        zk = z + 3 * k
        # Every other course starts each wall with a 2-long brick, so its joints don't line up with the course below.
        first = 2 if k % 2 else None
        c = trim if k in bands else color
        with m.step(f"{title}, row {k + 1}"):
            m.add("48092", c, at=(x, y, zk))
            m.row(Brick, c, at=(x + 4, y, zk), length=length - 4, first=first)
            m.row(Brick, c, at=(x, y + 4, zk), length=depth - 4, axis="y", first=first)
    return z + 3 * rows


def example(m):
    """A shop's rounded corner, on a plate."""
    from emmet_dsl import Plate

    with m.step("Base"):
        m.fill(Plate, "Dark Bluish Gray", at=(0, 0, 0), size=(8, 8))
    m.use("rounded_building_corner", x=0, y=0, z=1)
