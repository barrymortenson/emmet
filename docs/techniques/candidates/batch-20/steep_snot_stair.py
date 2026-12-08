# SPDX-License-Identifier: Apache-2.0
"""Steep SNOT stair: a tight, steep attic stair built on its side, plates layered with their studs toward the climber,
so each step rises a stud and is only two plates deep, hung on side studs in the wall at its head.

m.use("steep_snot_stair", x, y, z, steps=6, width=2, toward="+x", color="Reddish Brown", wall="Tan",
title="Attic stair") builds `steps` steps (2, 4, 6, or 8) climbing toward ("+x", "-x", "+y", or "-y") to a column of
wall one stud deep and `width` (2 or 3) across at its head, the column's cell corner at (x, y), standing on the studs
at height z. The column is plate courses and courses of bricks with studs on the side, 5 plates apart, facing down the
stair, up to its top, z + 2.5 × steps. The stair is a sub-assembly built lying down: layers of plates `width` wide, two
a step, each step a stud shorter than the one behind it, then stood up with the layers' studs toward the climber and
hung by its back layer on the column's side studs. Each step rises 1 stud (2.5 plates) and is 2 plates (0.8 studs)
deep, its tread the smooth edges of its plates and its riser the studs of the layer behind, so the flight takes 0.8 ×
steps studs of floor in front of the column, about 1.25 steps a stud. Its bottom edge rests on the floor. It keeps
clear the walk up its treads. Returns the z of the top tread, z + 2.5 × steps.
"""

from emmet_dsl import Plate, Rot, frame
from emmet_dsl.core import HEADROOM, in_steps

JOB = "stairs"
FAMILY = "studs out"
SCALE = ("figure",)
STYLE = ("town", "medieval")

PROVENANCE = """Emmet's own (session E10), written from the method described in Review: #10350 Tudor Corner
(docs/techniques/sources.json s007). Not derived from any model file."""

PARTS = [
    "11211",
    "87087",
    "3023b",
    "3623",
    "3020",
    "3021",
    "3022",
    "3795",
    "3034",
    "3710",
    "3666",
    "3460",
    "3024",
]

DEEP = 0.8  # a step's depth, in studs: two plates
TURN = {"+x": 0, "+y": 1, "-x": 2, "-y": 3}
STAND = Rot(
    x=90, z=-90
)  # the flight, built flat, stood up: its x across to -y, its y up, its layers back to front


def _corner(size, point, rot, target):
    """The footprint corner that puts `point` (from the part's or submodel's corner) on `target`, turned by `rot`."""
    r = frame.rotation(rot.x, rot.y, rot.z)
    scale = (1.0, 1.0, 0.4)  # plates to studs, so the turn works in one unit

    def turn(p):
        q = [p[i] * scale[i] for i in range(3)]
        return [sum(r[i][k] * q[k] for k in range(3)) for i in range(3)]

    corners = [
        turn((a, b, c))
        for a in (0, size[0])
        for b in (0, size[1])
        for c in (0, size[2])
    ]
    low = [min(c[i] for c in corners) for i in range(3)]
    p = turn(point)
    return tuple(target[i] - (p[i] - low[i]) / scale[i] for i in range(3))


def _flight(m, steps, width, color):
    """The flight lying down: x across, y up the stair (in studs), z from its back layer toward the climber."""
    for s in range(steps, 0, -1):
        layer = 2 * (steps - s)
        in_steps(
            m,
            f"Step {steps - s + 1}",
            [
                (
                    2,
                    lambda c=c, s=s: m.fill(
                        Plate, color, at=(0, 0, c), size=(width, s)
                    ),
                )
                for c in (layer, layer + 1)
            ],
        )


def _stair(m, steps, width, color, wall):
    """The whole stair climbing +x: the wall column at x 0 to 1, the flight in front of it, from x = -0.8 × steps."""
    sizes = {2: [("11211", 2)], 3: [("11211", 2), ("87087", 1)]}[width]
    zc = 0
    top = 2.5 * steps
    k = 0
    while zc < top:
        # Two plates, then a course of side-stud bricks, their studs to -x: 5 plates apart, a stud pitch of 2.
        for _ in range(2):
            with m.step(f"Column, plates {k + 1}"):
                m.add("3623" if width == 3 else "3023b", wall, at=(0, 0, zc))
            zc += 1
            k += 1
        with m.step(f"Column, side studs {k + 1}"):
            a = 0
            for part, n in sizes:
                m.add(part, wall, at=(0, a, zc), rot=2)
                a += n
        zc += 3
        k += 1
    flight = m.submodel("Flight", _flight, steps=steps, width=width, color=color)
    lo, hi = flight.box
    size = tuple(hi[i] - lo[i] for i in range(3))
    with m.step("Flight"):
        m.place(flight, at=_corner(size, (0, 0, 0), STAND, (0, width, 0)), rot=STAND)
    boxes = []
    for s in range(1, steps + 1):
        x0 = -DEEP * (steps - s + 1)
        boxes.append(((x0, 0, 2.5 * s), (x0 + DEEP, width, 2.5 * s + HEADROOM)))
    m.keep_clear(boxes, "a figure climbing the stair")


def build(
    m,
    x,
    y,
    z,
    steps=6,
    width=2,
    toward="+x",
    color="Reddish Brown",
    wall="Tan",
    title="Attic stair",
):
    """The column and its hung flight, a sub-assembly turned to climb `toward`; returns the z of the top tread."""
    if steps not in (2, 4, 6, 8):
        raise ValueError(f"steep_snot_stair takes 2, 4, 6, or 8 steps, not {steps}")
    if width not in (2, 3):
        raise ValueError(f"steep_snot_stair: width is 2 or 3, not {width}")
    if toward not in TURN:
        raise ValueError(
            f'steep_snot_stair: toward is "+x", "-x", "+y", or "-y", not {toward!r}'
        )
    sub = m.submodel(title, _stair, steps=steps, width=width, color=color, wall=wall)
    run = DEEP * steps
    at = {
        "+x": (x - run, y),
        "-x": (x, y),
        "+y": (x, y - run),
        "-y": (x, y),
    }[toward]
    with m.step(title):
        m.place(sub, at=(at[0], at[1], z), rot=TURN[toward])
    return z + 2.5 * steps


def example(m):
    """Six steep steps up to a column of wall, on a strip of floor."""
    with m.step("Floor"):
        m.fill(Plate, "Dark Bluish Gray", at=(0, 0, 0), size=(6, 2))
    m.use("steep_snot_stair", x=5, y=0, z=1)
