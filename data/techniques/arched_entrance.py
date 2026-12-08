# SPDX-License-Identifier: Apache-2.0
"""Arched entrance: a door set half a stud back under a stone arch, with stone jambs either side, a glass fanlight in
the arch, and a keystone over it.

m.use("arched_entrance", x, y, z, length=10, rows=10, offset=3, color="Tan", stone="Light Bluish Gray",
door_color="Dark Green", glass="Trans-Clear", title="Arched entrance") builds a front wall (its face to -y) one stud
thick and `length` studs long from (x, y), on a plinth course one plate high at z, `rows` bricks tall above it (at
least 9: 6 for the door, 2 for the arch, 1 over it), with a door 1 x 4 x 6 `offset` studs from its start. Jumper
plates set the door half a stud back; columns of 1 x 1 bricks in `stone` make its jambs; a 1 x 6 x 2 arch spans them;
clear bricks behind the arch fill its fanlight, and a stone brick over its crown is the keystone. It keeps clear the
way through the door. Returns the z of the wall's top, with .door_top and .door.
"""

from emmet_dsl import Plate
from emmet_dsl.core import APPROACH, DOOR_TOP, fit

JOB = "door"
FAMILY = "arches"
SCALE = ("figure",)
STYLE = ("town",)

PROVENANCE = """Emmet's own (session E4), written from general building knowledge: a door set back in a masonry arch
with stone jambs, a fanlight, and a keystone, as townhouses and the older modular buildings carry it. Not derived from
any model file."""

PARTS = [
    "15254",
    "60596",
    "60623",
    "15573",
    "3005",
    "3065",
    "3004",
    "3010",
    "3009",
    "3008",
]

DOOR_AT = (
    0.1,
    0.2,
    0.875,
)  # the door's corner in its frame, the frame at rot=0: door_frame's measure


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
    rows=10,
    offset=3,
    color="Tan",
    stone="Light Bluish Gray",
    door_color="Dark Green",
    glass="Trans-Clear",
    title="Arched entrance",
):
    """The plinth, the door, the jambs, the arch, and the wall; returns the wall's top."""
    if rows < 9:
        raise ValueError(
            f"arched_entrance needs 9 rows or more (door, arch, keystone), not {rows}"
        )
    if offset < 2 or offset + 6 > length:
        raise ValueError(
            f"the door at offset {offset} and its jambs don't fit a wall {length} long"
        )
    d0, a0 = x + offset, x + offset - 1  # the door's first cell, the arch's
    with m.step(f"{title}: plinth"):
        m.row(Plate, color, at=(x, y, z), length=offset)
        m.row(Plate, color, at=(d0 + 4, y, z), length=length - offset - 4)
        for i in range(4):
            m.add("15573", stone, at=(d0 + i, y, z))
    unit = m.submodel(
        "Arched entrance door", _door, frame_color=stone, door_color=door_color
    )
    with m.step(f"{title}: door"):
        m.place(unit, at=(d0, y + 0.5, z + 1), rot=3)
    for n, at in enumerate((a0, d0 + 4)):
        with m.step(f"{title}: jamb {n + 1}"):
            for k in range(6):
                m.add("3005", stone, at=(at, y, z + 1 + 3 * k))
    span = [(a0 + i, y) for i in range(6)]
    m.wall(x, y, z + 1, length, color=color, rows=6, openings=span)
    with m.step(f"{title}: arch"):
        m.add("15254", stone, at=(a0, y, z + 19), rot=1)
        m.add("3065", glass, at=(d0, y + 0.5, z + 19), rot=1)
        m.add("3065", glass, at=(d0 + 2, y + 0.5, z + 19), rot=1)
    m.wall(x, y, z + 19, length, color=color, rows=2, openings=span)
    key = [(d0 + 1, y), (d0 + 2, y)]
    with m.step(f"{title}: keystone"):
        m.add("3004", stone, at=(d0 + 1, y, z + 25), rot=1)
    m.wall(x, y, z + 25, length, color=color, rows=1, openings=key)
    top = z + 28
    if rows > 9:
        m.wall(x, y, top, length, color=color, rows=rows - 9)
        top += 3 * (rows - 9)
    lo, hi = z + 2, z + 1 + DOOR_TOP
    m.keep_clear(
        [
            ((d0, y - APPROACH, lo), (d0 + 4, y + 0.5, hi)),
            ((d0, y + 1.5, lo), (d0 + 4, y + 1.5 + APPROACH, hi)),
        ],
        f"a figure walking through the door of {title}",
    )
    return fit(top, door_top=z + 1 + DOOR_TOP, door=((d0, y), (d0 + 4, y + 1)))


def example(m):
    """A townhouse's front wall with its arched door, on a plate."""
    with m.step("Base"):
        m.fill(Plate, "Dark Bluish Gray", at=(0, -4, 0), size=(10, 8))
    m.use("arched_entrance", x=0, y=0, z=1)
