# SPDX-License-Identifier: Apache-2.0
"""Sliding glass door: a patio door that slides instead of swinging, a glass panel standing in a door rail behind a
door-sized opening, free to slide back behind the wall beside it.

m.use("sliding_glass_door", x, y, z, length=12, rows=7, offset=2, opened=0, surround="frame", color="White",
frame_color="Black", glass="Trans-Clear", title="Sliding door") builds a front wall (its face to -y) one stud thick
and `length` studs long from (x, y), standing on the studs at z: a base course one plate high, whose 8 studs from
`offset` are a Plate 2 x 8 with Door Rail, its studs under the wall and its rail behind it; then `rows` bricks of
wall (7 to 12) with a doorway 4 studs wide and 6 bricks tall at `offset` (at least 1, with 5 studs of wall after it),
the 4 studs after it the wall the panel slides behind. A Glass for Window 1 x 4 x 6 stands in the rail behind the
doorway, `opened` studs (0 for shut, to 4 for wide open) toward the wall beside it, and the course over the doorway
and the wall the panel slides behind is 2 studs deep, bricks 2 x n with a Plate 1 x 8 hung under their back half as
the head the panel's top runs under. surround is the doorway's style: "frame" (a Door 1 x 4 x 6 Frame with no door
in it, so the glass shows through its opening) or "open" (a bare opening in the bricks, for a modern look). It keeps
clear the way through the doorway on both sides, behind the rail. The validator knows no door rails, so the
panel's floating finding is allowed, with that reason. It brings its own steps and returns the z of the
wall's top, with .door_top and .door.
"""

from emmet_dsl import Brick, Plate
from emmet_dsl.core import APPROACH, fit

JOB = "door"
FAMILY = "frames and glass"
SCALE = ("figure",)
STYLE = ("modern", "town")

PROVENANCE = """Emmet's own (session E10), written from the method described in Getting Started: MOC'ing the LEGO
Modular Building Standard (docs/techniques/sources.json s008). Not derived from any model file."""

PARTS = [
    "30586",
    "57895",
    "60596",
    "3460",
    "3001",
    "3002",
    "3003",
    "3007",
    "2456",
    "3005",
    "3004",
    "3622",
    "3010",
    "3009",
    "3008",
    "3024",
    "3023",
    "3623",
    "3710",
    "3666",
]

SURROUNDS = ("frame", "open")
GLASS_IN = 1.4  # the glass's back face from the rail plate's front edge: the middle of its channel


def build(
    m,
    x,
    y,
    z,
    length=12,
    rows=7,
    offset=2,
    opened=0,
    surround="frame",
    color="White",
    frame_color="Black",
    glass="Trans-Clear",
    title="Sliding door",
):
    """The base and rail, the frame, the panel, the wall, and its head; returns the wall's top, .door_top and .door."""
    if surround not in SURROUNDS:
        raise ValueError(
            f"surround={surround!r} isn't a style: use {', '.join(SURROUNDS)}"
        )
    if not 7 <= rows <= 12:
        raise ValueError(
            f"sliding_glass_door takes 7 to 12 rows (doorway, head, wall over it), not {rows}"
        )
    if offset < 1 or offset + 9 > length:
        raise ValueError(
            f"the doorway at offset {offset} and the wall its panel slides behind don't fit a wall {length} long: "
            "leave a stud before it and 5 after"
        )
    if opened not in (0, 1, 2, 3, 4):
        raise ValueError(
            f"opened is how many studs the panel slides, 0 to 4, not {opened}"
        )
    d0 = x + offset
    zw = z + 1
    with m.step(f"{title}: base and rail"):
        m.add("30586", frame_color, at=(d0, y, z), rot=1)
        m.row(Plate, color, at=(x, y, z), length=offset)
        m.row(Plate, color, at=(d0 + 8, y, z), length=length - offset - 8)
    with m.step(f"{title}: panel"):
        pane = m.add("57895", glass, at=(d0 + 0.19 + opened, y + GLASS_IN, zw), rot=1)
        # A door rail holds its panel by the edge in a channel, the way it slides; the rule knows only studs, clips,
        # pins, and hinges.
        m.allow(
            "floating",
            pane,
            "the glass panel stands in the door rail's channel, under the head plate, which hold it and let it slide",
        )
        if surround == "frame":
            m.add("60596", frame_color, at=(d0, y, zw), rot=3)
    span = [(d0 + i, y) for i in range(4)]
    m.wall(x, y, zw, length, color=color, rows=6, openings=span)
    top = zw + 18
    with m.step(f"{title}: head"):
        m.add("3460", frame_color, at=(d0, y + 1, top - 1), rot=1)
    with m.step(f"{title}: lintel"):
        m.row(Brick, color, at=(d0, y, top), length=8, width=2)
    holes = [(d0 + i, y) for i in range(8)]
    m.wall(x, y, top, length, color=color, rows=1, openings=holes)
    top += 3
    if rows > 7:
        m.wall(x, y, top, length, color=color, rows=rows - 7)
        top += 3 * (rows - 7)
    lo, hi = z + 2, zw + 18
    m.keep_clear(
        [
            ((d0, y - APPROACH, lo), (d0 + 4, y, hi)),
            ((d0, y + 2.1, lo), (d0 + 4, y + 2.1 + APPROACH, hi)),
        ],
        f"a figure walking through the sliding door of {title}",
    )
    return fit(top, door_top=zw + 18, door=((d0, y), (d0 + 4, y + 1)))


def example(m):
    """A patio wall with its sliding door half open, on a plate."""
    with m.step("Base"):
        m.fill(Plate, "Dark Bluish Gray", at=(0, -4, 0), size=(12, 10))
    m.use("sliding_glass_door", x=0, y=0, z=1, opened=2)
