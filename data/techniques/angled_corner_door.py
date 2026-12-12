# SPDX-License-Identifier: Apache-2.0
"""Angled corner door: a corner entrance, a door set at 45 degrees across the cut-off corner of a building, turned on
a single stud at its foot and caught by a single stud at its head, over a tiled landing.

m.use("angled_corner_door", x, y, z, side=6, corner="right", door="panes", landing="checker", color="Dark Orange",
frame_color="White", door_color="Dark Red", landing_color="White", landing_alt="Black", title="Corner door") builds
the front corner of a building whose outer corner is (x, y), its walls one stud thick: corner "right" (the building
lies to -x and +y of it) or "left" (to +x and +y). A front wall (its face to -y) runs along x from 4 studs in from the
corner, and a side wall along y from 4 studs back, each `side` studs long (2 to 12), standing on the studs at z and 6
bricks tall on a course of plates. The 4 x 4 corner between them is cut off: it is tiled level with the plates (the
landing), and a Plate 1 x 1 Round in it, 1 stud in and 2 back, gives the one stud the door turns on. The door is a
sub-assembly, a Plate 1 x 4 under a Door 1 x 4 x 6 Frame and its door, placed turned 45 degrees to face out of the
corner with one of its plate's anti-studs on that stud; the frame's top stud over it lands on the grid again, so a
Plate 6 x 6 laid over the corner and the walls' tops catches it and holds the door at the top as well. door is the
door's style: "panes" (a door with four panes) or "smooth" (a plain slab, not made in Dark Red: give it a
door_color such as Reddish Brown). landing is the landing's pattern: "plain"
(all `landing_color`) or "checker" (1 x 1 tiles in `landing_color` and `landing_alt`). It keeps clear the way through
the door on both sides. It brings its own steps and returns the z of the ceiling plate's top, with .door_top.
"""

import math

from emmet_dsl import Brick, Plate, Rot
from emmet_dsl.core import fit, in_steps

JOB = "door"
FAMILY = "plates"
SCALE = ("figure",)
STYLE = ("town", "modern")

PROVENANCE = """Emmet's own (session E10), written from the method described in Review: #10255 Assembly Square and
Review: 10312 Jazz Club (docs/techniques/sources.json s009, s019). Not derived from any model file."""

PARTS = [
    "60596",
    "60623",
    "60616b",
    "3710",
    "6141",
    "3070b",
    "3958",
    "3005",
    "3004",
    "3622",
    "3010",
    "3009",
    "3008",
    "3024",
    "3023",
    "3623",
    "3666",
    "3460",
    "41539",
]

DOORS = {"panes": "60623", "smooth": "60616b"}
LANDINGS = ("plain", "checker")
CORNERS = ("left", "right")
DOOR_AT = (
    0.1,
    0.2,
    0.875,
)  # the door's corner in its frame, the frame at rot=0: door_frame's measure
PIVOT = (1.5, 2.5)  # the stud the door turns on, from the building's corner
# The anti-stud of the door's plate that goes on it, in the sub-assembly's frame: the second from the wall's end.
LOCAL = {"left": (0.5, 1.5), "right": (0.5, 2.5)}


def _door(m, door, frame_color, door_color):
    with m.step("Plate"):
        m.add("3710", frame_color, at=(0, 0, 0), id="plate")
    with m.step("Frame"):
        m.add("60596", frame_color, at=(0, 0, 1), id="frame")
    with m.step("Door"):
        m.add(
            DOORS[door],
            door_color,
            at=(DOOR_AT[0], DOOR_AT[1], DOOR_AT[2] + 1),
            id="door",
        )


def _corner_at(px, py, angle, local):
    """The footprint corner of the door sub-assembly turned `angle` degrees, so its anti-stud at `local` lands on
    the point (px, py)."""
    c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))

    def turn(u, v):
        return (c * u - s * v, s * u + c * v)

    lx, ly = turn(*local)
    corners = [turn(u, v) for u in (0, 1) for v in (0, 4)]
    return (
        px - lx + min(p[0] for p in corners),
        py - ly + min(p[1] for p in corners),
    )


def build(
    m,
    x,
    y,
    z,
    side=6,
    corner="right",
    door="panes",
    landing="checker",
    color="Dark Orange",
    frame_color="White",
    door_color="Dark Red",
    landing_color="White",
    landing_alt="Black",
    title="Corner door",
):
    """The landing and wall plates, the door on its stud, the walls, and the ceiling plate; returns its top."""
    if door not in DOORS:
        raise ValueError(f"door={door!r} isn't a style: use {', '.join(DOORS)}")
    if landing not in LANDINGS:
        raise ValueError(
            f"landing={landing!r} isn't a pattern: use {', '.join(LANDINGS)}"
        )
    if not 2 <= side <= 12:
        raise ValueError(
            f"angled_corner_door takes walls 2 to 12 studs long, not {side}"
        )
    if corner not in CORNERS:
        raise ValueError(f"corner={corner!r} isn't a corner: use {', '.join(CORNERS)}")
    sign = 1 if corner == "left" else -1

    def cx(a, w=1):
        """The x of a piece `a` studs in from the corner and `w` wide, on the corner's side."""
        return x + a if sign > 0 else x - a - w

    cells = [(i, j) for j in range(4) for i in range(4) if (i, j) != (1, 2)]
    actions = [
        (
            1,
            lambda i=i, j=j: m.add(
                "3070b",
                landing_alt if landing == "checker" and (i + j) % 2 else landing_color,
                at=(cx(i), y + j, z),
            ),
        )
        for i, j in cells
    ]
    actions.append((1, lambda: m.add("6141", frame_color, at=(cx(1), y + 2, z))))
    in_steps(m, f"{title}: landing", actions)
    with m.step(f"{title}: wall plates"):
        m.row(Plate, color, at=(cx(4, side), y, z), length=side)
        m.row(Plate, color, at=(cx(0), y + 4, z), length=side, axis="y")
    unit = m.submodel(
        "Corner door",
        _door,
        door=door,
        frame_color=frame_color,
        door_color=door_color,
    )
    angle = 225 if sign > 0 else 315
    with m.step(f"{title}: door"):
        at = _corner_at(x + sign * PIVOT[0], y + PIVOT[1], angle, LOCAL[corner])
        m.place(unit, at=(*at, z + 1), rot=Rot(z=angle))
    for r in range(6):
        zr = z + 1 + 3 * r
        first = 1 if r % 2 else None
        with m.step(f"{title}, row {r + 1}"):
            m.row(Brick, color, at=(cx(4, side), y, zr), length=side, first=first)
            m.row(
                Brick, color, at=(cx(0), y + 4, zr), length=side, axis="y", first=first
            )
    top = z + 19
    with m.step(f"{title}: top plates"):
        m.row(Plate, color, at=(cx(4, side), y, top), length=side)
        m.row(Plate, color, at=(cx(0), y + 4, top), length=side, axis="y")
    with m.step(f"{title}: ceiling"):
        m.add("3958", color, at=(cx(0, 6), y, top + 1))
    # The way through, either side of the door's face (3.3 studs in from the corner, at 45 degrees), clear of the
    # walls and of the frame's sill.
    m.keep_clear(
        [
            ((cx(-2, 3), y - 2, z + 3), (cx(-2, 3) + 3, y + 1, z + 19)),
            ((cx(3, 3), y + 3, z + 3), (cx(3, 3) + 3, y + 6, z + 19)),
        ],
        f"a figure walking through the corner door of {title}",
    )
    return fit(top + 2, door_top=z + 20)


def example(m):
    """A building's corner with its angled door, on a plate."""
    with m.step("Base"):
        m.add("41539", "Dark Bluish Gray", at=(0, 0, 0))
    m.use("angled_corner_door", x=8, y=0, z=1, side=4)
