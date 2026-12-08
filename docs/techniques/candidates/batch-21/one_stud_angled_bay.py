# SPDX-License-Identifier: Apache-2.0
"""One stud angled bay: a small oriel window turned 45 degrees to the wall, a sub-assembly held only by a single stud
under it and a single stud over it, so it breaks the facade's grid.

m.use("one_stud_angled_bay", x, y, z, length=8, offset=3, sill=1, above=1, angle=45, color="White", trim="Black",
glass="Trans-Clear", title="Angled bay") builds a front wall (its face to -y) one stud thick and `length` studs long
(6 to 16) from (x, y), standing on the studs at z, with the bay `offset` studs from its start (2 to length - 3): `sill`
rows of bricks (1 to 4), a course of plates with a Plate 1 x 4 that runs 3 studs out of the wall at x + offset, 3
rows of bricks and a course of plates beside the bay, a second such course with the same plate 1 x 4 over the first,
and `above` rows of bricks (1 to 4). The bay is a sub-assembly 4 x 4 studs and 11 plates tall: a round plate 1 x 1
under a Plate 4 x 4, a Brick 1 x 1 post at each corner, a Window 1 x 2 x 2 with its glass on each of the two sides
that face out and Bricks 1 x 2 on the two that face the wall, a Plate 4 x 4 cap, and a round plate 1 x 1 on it, both
round plates over the same stud, 1.5 studs in from the corner that faces the wall. That stud is the pivot: the lower
round plate goes on the lower outrigger's end stud and the upper one into the upper outrigger, so the bay hangs on
two single studs, turned `angle` degrees (30 to 60) from square, its back corner short of the wall. trim colors the
posts, floor, and cap. It brings its own steps and returns the z of the wall's top.
"""

import math

from emmet_dsl import Brick, Plate, Rot

JOB = "window"
FAMILY = "plates"
SCALE = ("figure",)
STYLE = ("town", "medieval")

PROVENANCE = """Emmet's own (session E10), written from the method described in Review: #10350 Tudor Corner
(docs/techniques/sources.json s007). Not derived from any model file."""

PARTS = [
    "3031",
    "6141",
    "3005",
    "3004",
    "60592",
    "60601",
    "3710",
    "3024",
    "3023b",
    "3623",
    "3666",
    "3460",
    "3622",
    "3010",
    "3009",
    "3008",
]

# The pivot in the bay's own frame: the middle of the stud 1.5 studs in from its back corner, (0, 0).
PIVOT = (1.5, 1.5)


def _bay(m, trim, wall, glass):
    with m.step("Floor"):
        m.add("6141", trim, at=(1, 1, 0), id="pivot-low")
        m.add("3031", trim, at=(0, 0, 1), id="floor")

    def posts(r):
        with m.step(f"Posts and back, row {r + 1}"):
            for u, v in ((0, 0), (3, 0), (0, 3), (3, 3)):
                m.add("3005", trim, at=(u, v, 2 + 3 * r))
            m.add("3004", wall, at=(0, 1, 2 + 3 * r))
            m.add("3004", wall, at=(1, 0, 2 + 3 * r), rot=1)

    posts(0)
    with m.step("Windows"):
        f = m.add("60592", trim, at=(3, 1, 2), rot=0)
        (x0, y0, z0), (x1, y1, _) = f.min, f.max
        m.add(
            "60601",
            glass,
            at=((x0 + x1 - 0.2) / 2, (y0 + y1 - 1.65) / 2, z0 + 0.875),
            rot=0,
        )
        f = m.add("60592", trim, at=(1, 3, 2), rot=1)
        (x0, y0, z0), (x1, y1, _) = f.min, f.max
        m.add(
            "60601",
            glass,
            at=((x0 + x1 - 1.65) / 2, (y0 + y1 - 0.2) / 2, z0 + 0.875),
            rot=1,
        )
    posts(1)
    with m.step("Cap"):
        m.add("3031", trim, at=(0, 0, 8), id="cap")
        m.add("6141", trim, at=(1, 1, 9), id="pivot-high")


def _turned(box, point, angle):
    """Where a box's footprint corner goes so that `point` (in its own frame) lands at the origin, turned `angle`
    degrees counterclockwise about z: the offset from the point's place to the footprint corner."""
    (x0, y0, _), (x1, y1, _) = box
    c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))

    def turn(u, v):
        return (c * u - s * v, s * u + c * v)

    corners = [turn(u, v) for u in (x0, x1) for v in (y0, y1)]
    px, py = turn(*point)
    return (min(a for a, _ in corners) - px, min(b for _, b in corners) - py)


def build(
    m,
    x,
    y,
    z,
    length=8,
    offset=3,
    sill=1,
    above=1,
    angle=45,
    color="White",
    trim="Black",
    glass="Trans-Clear",
    title="Angled bay",
):
    """The wall, its two outriggers, and the bay hung on them; returns the z of the wall's top."""
    if not 6 <= length <= 16:
        raise ValueError(
            f"one_stud_angled_bay takes a wall 6 to 16 studs long, not {length}"
        )
    if not 2 <= offset <= length - 3:
        raise ValueError(
            f"one_stud_angled_bay needs an offset of 2 to {length - 3} in a wall {length} long, not {offset}"
        )
    if not 1 <= sill <= 4 or not 1 <= above <= 4:
        raise ValueError(
            f"one_stud_angled_bay takes 1 to 4 rows under and 1 to 4 over the bay, not {sill} and {above}"
        )
    if not 30 <= angle <= 60:
        raise ValueError(
            f"one_stud_angled_bay turns the bay 30 to 60 degrees, not {angle}"
        )
    xp = x + offset
    m.wall(x, y, z, length, color=color, rows=sill)
    zb = z + 3 * sill

    def outrigger_course(zc, name):
        with m.step(f"{title}: {name}"):
            m.add("3710", color, at=(xp, y - 3, zc))
            m.row(Plate, color, at=(x, y, zc), length=offset)
            m.row(Plate, color, at=(xp + 1, y, zc), length=length - offset - 1)

    outrigger_course(zb, "lower outrigger")
    bay = m.submodel("Angled bay", _bay, trim=trim, wall=color, glass=glass)
    # The back corner faces the wall: the bay turns 225 degrees, less or more than square by the angle's difference.
    turn = 180 + angle
    dx, dy = _turned(((0, 0, 0), (4, 4, 11)), PIVOT, turn)
    with m.step(f"{title}: bay"):
        m.place(bay, at=(xp + 0.5 + dx, y - 2.5 + dy, zb + 1), rot=Rot(z=turn))
    m.wall(x, y, zb + 1, length, color=color, rows=3)
    with m.step(f"{title}: plates beside the bay"):
        m.row(Plate, color, at=(x, y, zb + 10), length=length)
    outrigger_course(zb + 11, "upper outrigger")
    m.wall(x, y, zb + 12, length, color=color, rows=above)
    return zb + 12 + 3 * above


def example(m):
    """A white wall with a black angled bay hung on it, on a plate."""
    with m.step("Floor"):
        m.fill(Plate, "Dark Bluish Gray", at=(0, 0, 0), size=(8, 2))
    m.use("one_stud_angled_bay", x=0, y=0, z=1)
