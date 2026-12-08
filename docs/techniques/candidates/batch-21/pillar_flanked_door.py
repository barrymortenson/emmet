# SPDX-License-Identifier: Apache-2.0
"""Pillar flanked door: a door in a plain wall with a slim pilaster each side, Technic axle joiners threaded on an
axle, up to a lintel over the three.

m.use("pillar_flanked_door", x, y, z, length=10, rows=8, offset=3, pilaster="ridged", color="Sand Green",
trim="White", frame_color="Reddish Brown", door_color="Dark Green", title="Pillar door") builds a front wall (its face
to -y) one stud thick and `length` studs long from (x, y), standing on the studs at z, `rows` bricks tall (7 to 12: 6
for the door, 1 for the lintel, the rest over it), with a door 1 x 4 x 6 in its frame `offset` studs from its start
(at least 2, and 2 studs of wall left after it). In the cell either side of the door stands a pilaster the door's
height: a Brick 1 x 1 Round at the bottom, and on an Axle 7 seated in it, axle joiners stacked to the door's top.
pilaster is the joiners' style: "ridged" (two 3-long joiners with driving-ring ridges, made only in White) or "smooth"
(three plain 2-long ones). A Brick 1 x 6 lintel in `trim` spans both pilasters and the door. It keeps clear the way
through the door on both sides. It brings its own steps and returns the z of the wall's top, with .door_top and
.door.
"""

from emmet_dsl import Rot
from emmet_dsl.core import DOOR_TOP, door_space, fit

JOB = "door"
FAMILY = "Technic"
SCALE = ("figure",)
STYLE = ("town", "modern")

PROVENANCE = """Emmet's own (session E10), written from the method described in Review: 11371 Shopping Street
(docs/techniques/sources.json s011). Not derived from any model file."""

PARTS = [
    "60596",
    "60623",
    "3062b",
    "44294",
    "18948",
    "59443",
    "3009",
    "3005",
    "3004",
    "3622",
    "3010",
    "3008",
]

DOOR_AT = (
    0.1,
    0.2,
    0.875,
)  # the door's corner in its frame, the frame at rot=0: door_frame's measure
# Each pilaster style: the joiner, how many stack to the door's top, its height in plates, and its hole 1's middle
# above its bottom when stood up.
PILASTERS = {
    "ridged": ("18948", 2, 7.5, 6.25),
    "smooth": ("59443", 3, 5, 2.5),
}


def _door(m, frame_color, door_color):
    with m.step("Frame"):
        m.add("60596", frame_color, at=(0, 0, 0), id="frame")
    with m.step("Door"):
        m.add("60623", door_color, at=DOOR_AT, id="door")


def build(
    m,
    x,
    y,
    z,
    length=10,
    rows=8,
    offset=3,
    pilaster="ridged",
    color="Sand Green",
    trim="White",
    frame_color="Reddish Brown",
    door_color="Dark Green",
    title="Pillar door",
):
    """The wall, the door, its pilasters, and the lintel; returns the wall's top, with .door_top and .door."""
    if pilaster not in PILASTERS:
        raise ValueError(
            f"pilaster={pilaster!r} isn't a style: use {', '.join(PILASTERS)}"
        )
    if not 7 <= rows <= 12:
        raise ValueError(
            f"pillar_flanked_door takes 7 to 12 rows (door, lintel, wall over it), not {rows}"
        )
    if offset < 2 or offset + 6 > length:
        raise ValueError(
            f"the door at offset {offset} with its pilasters doesn't fit a wall {length} long: "
            "leave 2 studs before it and 2 after"
        )
    joiner, count, tall, hole = PILASTERS[pilaster]
    d0 = x + offset
    span = [(d0 - 1 + i, y) for i in range(6)]
    unit = m.submodel(
        "Pillar door", _door, frame_color=frame_color, door_color=door_color
    )
    with m.step(f"{title}: door"):
        m.place(unit, at=(d0, y, z), rot=3)
    for n, at in enumerate((d0 - 1, d0 + 4)):
        with m.step(f"{title}: pilaster {n + 1}"):
            base = m.add("3062b", trim, at=(at, y, z))
            m.insert("44294", "Light Bluish Gray", base.hole("1"), out="+z")
            for k in range(count):
                m.add(
                    joiner,
                    trim,
                    at=(at + 0.5, y + 0.5, z + 3 + k * tall + hole),
                    rot=Rot(y=90),
                    hole="1",
                )
    m.wall(x, y, z, length, color=color, rows=6, openings=span)
    with m.step(f"{title}: lintel"):
        m.add("3009", trim, at=(d0 - 1, y, z + DOOR_TOP), rot=1)
    m.wall(x, y, z + DOOR_TOP, length, color=color, rows=1, openings=span)
    top = z + DOOR_TOP + 3
    if rows > 7:
        m.wall(x, y, top, length, color=color, rows=rows - 7)
        top += 3 * (rows - 7)
    door_space(m, "x", y, d0, 4, z, f"a figure walking through the door of {title}")
    return fit(top, door_top=z + DOOR_TOP, door=((d0, y), (d0 + 4, y + 1)))


def example(m):
    """A shop wall with its pilastered door, on a plate."""
    from emmet_dsl import Plate

    with m.step("Base"):
        m.fill(Plate, "Dark Bluish Gray", at=(0, -4, 0), size=(10, 9))
    m.use("pillar_flanked_door", x=0, y=0, z=1)
