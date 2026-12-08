# SPDX-License-Identifier: Apache-2.0
"""Inverted cornice: a modular building's roofline cornice, a row of studs-out dentils under inverted slopes that carry
a tiled cap a stud out over the facade, so the top of the building has a shadow line and a crisp edge.

m.use("inverted_cornice", x, y, z, length=8, wall="Tan", trim="White", title="Cornice") caps a wall 1 stud thick and
`length` studs long (2 or more) along x from (x, y), facing front (-y), whose top is z: a course of bricks with studs
on the side, a 1 x 1 tile on each side stud, every other one in `trim` (the dentils)
and the rest in `wall`; then a 2 x 1 inverted slope (3665b) on
each stud of the wall, its foot on the wall and its top a stud out in front; then 2-deep plates over the slopes and
the wall, tiled. Returns the z of the cornice's top.
"""

from emmet_dsl import Brick, Plate, Tile

JOB = "facade trim"
FAMILY = "slopes and wedges"
SCALE = ("figure",)
STYLE = ("town",)

PROVENANCE = """Emmet's own (session E4), written from general building knowledge: a cornice of studs-out dentils under
inverted slopes carrying a projecting tiled cap, as current modular buildings finish their rooflines. Not derived from
any model file."""

PARTS = [
    "30414",
    "11211",
    "87087",
    "3070b",
    "3665b",
    "3460",
    "3666",
    "3023b",
    "4162",
    "2431",
    "3069b",
]

BRICKS = {4: "30414", 2: "11211", 1: "87087"}


def build(m, x, y, z, length=8, wall="Tan", trim="White", title="Cornice"):
    """The dentil course, the inverted slopes, and the cap; returns the z of the top."""
    if length < 2:
        raise ValueError(f"inverted_cornice takes a length of 2 or more, not {length}")
    with m.step(f"{title}: dentil course"):
        studs, a = [], 0
        for n in (
            (4,) * (length // 4)
            + ((2,) if length % 4 >= 2 else ())
            + ((1,) if length % 2 else ())
        ):
            studs += m.add(BRICKS[n], wall, at=(x + a, y, z), rot=3).connectors(
                kind="stud", facing="-y"
            )
            a += n
        studs.sort(key=lambda c: c.at[0])
    with m.step(f"{title}: dentils"):
        for i, s in enumerate(studs):
            m.attach("3070b", trim if i % 2 == 0 else wall, onto=s)
    with m.step(f"{title}: inverted slopes"):
        # A 3665b runs along its x with its foot at the low end; turned 3, its foot is on the wall's row and its top
        # reaches a stud out in front.
        for a in range(length):
            m.add("3665b", trim, at=(x + a, y - 1, z + 3), rot=3)
    with m.step(f"{title}: cap"):
        m.fill(Plate, trim, at=(x, y - 1, z + 6), size=(length, 2))
        m.fill(Tile, trim, at=(x, y - 1, z + 7), size=(length, 2))
    return z + 8


def example(m):
    """A cornice on a wall 8 long."""
    with m.step("Wall"):
        m.fill(Plate, "Dark Bluish Gray", at=(0, 0, 0), size=(8, 2))
        m.row(Brick, "Tan", at=(0, 1, 1), length=8, axis="x")
    m.use("inverted_cornice", x=0, y=1, z=4, length=8)
