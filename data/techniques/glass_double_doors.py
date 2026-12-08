# SPDX-License-Identifier: Apache-2.0
"""Glass double doors: a shop's main entrance, two glass doors side by side in white frames, set half a stud behind
the wall's face on jumper plates, with a glass transom over them and a tiled landing in front.

m.use("glass_double_doors", x, y, z, length=12, rows=8, offset=2, color="Tan", frame_color="White",
glass="Trans-Clear", step_color="Light Bluish Gray", title="Entrance") builds a front wall (its face to -y) one stud
thick and `length` studs long from (x, y), on a plinth course one plate high at z, `rows` bricks tall above it (at
least 8: 6 for the doors, 1 for the transom, 1 over it), with the doors' 8-stud opening `offset` studs from its start.
Jumper plates set the frames half a stud back, so the doorway has depth; a row of clear bricks makes the transom, and
2 x 2 tiles lie on the street in front. It keeps clear the way through both doors. Returns the z of the wall's top,
with .door_top (the z of the doors' top) and .door ((x0, y0), (x1, y1), the doorway's footprint).
"""

from emmet_dsl.core import APPROACH, DOOR_TOP, fit

JOB = "door"
FAMILY = "frames and glass"
SCALE = ("figure",)
STYLE = ("modern",)

PROVENANCE = """Emmet's own (session E4), written from general building knowledge: doors set back half a stud on
jumper plates so the doorway has depth, a glass transom over a pair of shop doors, as current modular buildings and
City shops show them. Not derived from any model file."""

PARTS = [
    "60596",
    "60616b",
    "15573",
    "3065",
    "3068b",
    "3023",
    "3004",
    "3010",
    "3009",
    "3008",
]

# The door's corner inside its frame, the frame at rot=0 (its front toward +x): door_frame's measure.
DOOR_AT = (0.1, 0.2, 0.875)


def _doors(m, frame_color, glass):
    for i in range(2):
        with m.step(f"Frame {i + 1}"):
            m.add("60596", frame_color, at=(0, 4 * i, 0), id=f"frame{i + 1}")
        with m.step(f"Door {i + 1}"):
            m.add(
                "60616b",
                glass,
                at=(DOOR_AT[0], 4 * i + DOOR_AT[1], DOOR_AT[2]),
                id=f"door{i + 1}",
            )


def build(
    m,
    x,
    y,
    z,
    length=12,
    rows=8,
    offset=2,
    color="Tan",
    frame_color="White",
    glass="Trans-Clear",
    step_color="Light Bluish Gray",
    title="Entrance",
):
    """The plinth, the doors, the transom, the wall, and the landing; returns the wall's top."""
    if rows < 8:
        raise ValueError(
            f"glass_double_doors needs 8 rows or more (doors, transom, lintel), not {rows}"
        )
    if offset < 1 or offset + 8 > length - 1:
        raise ValueError(
            f"the doors' 8-stud opening at offset {offset} doesn't fit a wall {length} long"
        )
    door = [(x + offset + i, y) for i in range(8)]
    with m.step(f"{title}: plinth"):
        for a, n in ((0, offset), (offset + 8, length - offset - 8)):
            m.row(_plate(), color, at=(x + a, y, z), length=n)
    with m.step(f"{title}: jumpers"):
        # The jumpers run back from the face, their center studs half a stud behind the wall's own.
        for i in range(8):
            m.add("15573", color, at=(x + offset + i, y, z))
    unit = m.submodel(
        "Glass double doors", _doors, frame_color=frame_color, glass=glass
    )
    with m.step(f"{title}: doors"):
        m.place(unit, at=(x + offset, y + 0.5, z + 1), rot=3)
    m.wall(x, y, z + 1, length, color=color, rows=6, openings=door)
    with m.step(f"{title}: transom"):
        for i in range(0, 8, 2):
            m.add("3065", glass, at=(x + offset + i, y + 0.5, z + 19))
    m.wall(x, y, z + 19, length, color=color, rows=1, openings=door)
    top = z + 22
    if rows > 7:
        m.wall(x, y, top, length, color=color, rows=rows - 7)
        top += 3 * (rows - 7)
    with m.step(f"{title}: landing"):
        for i in range(0, 8, 2):
            m.add("3068b", step_color, at=(x + offset + i, y - 2, z))
    lo, hi = z + 2, z + 1 + DOOR_TOP
    m.keep_clear(
        [
            ((x + offset, y - APPROACH, lo), (x + offset + 8, y + 0.5, hi)),
            ((x + offset, y + 1.5, lo), (x + offset + 8, y + 1.5 + APPROACH, hi)),
        ],
        f"a figure walking through the doors of {title}",
    )
    return fit(
        top, door_top=z + 1 + DOOR_TOP, door=((x + offset, y), (x + offset + 8, y + 1))
    )


def _plate():
    from emmet_dsl import Plate

    return Plate


def example(m):
    """A shop's front wall with its glass doors, on a plate."""
    from emmet_dsl import Plate

    with m.step("Base"):
        m.fill(Plate, "Dark Bluish Gray", at=(0, -3, 0), size=(12, 8))
    m.use("glass_double_doors", x=0, y=0, z=1)
