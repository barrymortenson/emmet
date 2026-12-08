# SPDX-License-Identifier: Apache-2.0
"""Entrance canopy: a flat canopy over a shop or office door, a plate slab built into the wall's course over the door
and reaching 3 studs out, a smooth fascia of tiles on brackets along its front, tiles on top.

m.use("entrance_canopy", x, y, z, length=8, rows=8, offset=2, color="Tan", canopy="White", edge="Dark Blue",
door_color="Dark Blue", title="Canopy") builds a front wall (its face to -y) one stud thick and `length` studs long from
(x, y) with a door 1 x 4 x 6 `offset` studs from its start (door_frame, 6 rows), lays the canopy slab across the whole
wall at the door's top, 4 studs deep (3 out, 1 in the wall), stands brackets along its front edge with 1 x 4 and 1 x 2
tiles in `edge` on their side studs, tiles the rest of its top, and builds the wall on up from the slab to `rows` bricks
over z (7 or more). `length` is even, 6 or more. A figure walks under it: it starts at the top of the door's kept- clear
way. Returns the z of the wall's top, with .door_top and .door from door_frame.
"""

from emmet_dsl import Plate, Tile

JOB = "awning"
FAMILY = "plates"
SCALE = ("figure",)
STYLE = ("modern",)

PROVENANCE = """Emmet's own (session E4), written from general building knowledge: a cantilevered entrance canopy, a
slab tied into the wall over the door with a smooth fascia, as current City shops and offices show it. Not derived from
any model file."""

PARTS = ["99780", "2431", "3069b", "3032", "3035", "3068b", "87079", "60596", "60623"]


def build(
    m,
    x,
    y,
    z,
    length=8,
    rows=8,
    offset=2,
    color="Tan",
    canopy="White",
    edge="Dark Blue",
    door_color="Dark Blue",
    title="Canopy",
):
    """The wall and door, the slab, the fascia, and the wall above; returns the wall's top."""
    if length < 6 or length % 2:
        raise ValueError(
            f"entrance_canopy takes an even length of 6 or more, not {length}"
        )
    if rows < 7:
        raise ValueError(
            f"entrance_canopy needs 7 rows or more (6 for the door), not {rows}"
        )
    m.use(
        "door_frame",
        x=x,
        y=y,
        z=z,
        length=length,
        rows=6,
        offset=offset,
        color=color,
        door_color=door_color,
        title=f"{title} wall",
    )
    slab = z + 18
    with m.step(f"{title}: slab"):
        m.fill(Plate, canopy, at=(x, y - 3, slab), size=(length, 4))
    with m.step(f"{title}: brackets"):
        brackets = [
            m.add("99780", canopy, at=(x + i, y - 3.2, slab + 1), rot=3)
            for i in range(0, length, 2)
        ]
    with m.step(f"{title}: fascia"):
        for i in range(0, len(brackets) - 1, 2):
            studs = brackets[i].connectors(kind="stud", facing="-y") + brackets[
                i + 1
            ].connectors(kind="stud", facing="-y")
            m.attach("2431", edge, onto=studs)
        if len(brackets) % 2:
            m.attach(
                "3069b", edge, onto=brackets[-1].connectors(kind="stud", facing="-y")
            )
    with m.step(f"{title}: top"):
        m.fill(Tile, canopy, at=(x, y - 2, slab + 1), size=(length, 2))
    m.wall(x, y, slab + 1, length, color=color, rows=rows - 6)
    return slab + 1 + 3 * (rows - 6)


def example(m):
    """An office's front wall with a door and its canopy, on a plate."""
    with m.step("Base"):
        m.fill(Plate, "Dark Bluish Gray", at=(0, -6, 0), size=(8, 10))
    m.use("entrance_canopy", x=0, y=0, z=1)
