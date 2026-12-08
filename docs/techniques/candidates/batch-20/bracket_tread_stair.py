# SPDX-License-Identifier: Apache-2.0
"""Bracket tread stair: a stair inside a stairwell, its thin treads standing out from the walls either side on
brackets turned on their sides, each tread a tile with a dark nosing line under it.

m.use("bracket_tread_stair", x, y, z, steps=5, color="Tan", bracket="Reddish Brown", tread="Medium Nougat",
title="Stairwell") builds a stairwell climbing toward +x from (x, y): two walls one stud thick along x, at cells
y - 1 and y + 2, 2 × steps studs long and steps + 1 bricks tall from the studs at height z, with the flight 2 studs
wide between them. In each wall's course k (from 0) two Bricks 1 x 2 with Two Studs on One Side, at x + 2k, face the
stairwell; on each pair a Bracket 1 x 2 - 1 x 2 Up (99780) goes on its side, its plate flat on the wall and its face
standing out a stud, studs up, carrying a tile 1 x 2 in `tread`. The two tiles meet in the middle: a tread 2 studs
deep and 2 wide, the bracket's edge showing as a dark line under it. Tread k's top is 4.5 + 3k plates over z (the first
rise is 4.5 plates, the rest 3), and under each tread the riser is open. steps is 2 to 10. It keeps clear the walk up
the treads. Returns the z of the walls' top, z + 3 × (steps + 1).
"""

from emmet_dsl import Brick
from emmet_dsl.core import HEADROOM, in_steps, row_actions

JOB = "stairs"
FAMILY = "studs out"
SCALE = ("figure",)
STYLE = ("town", "medieval")

PROVENANCE = """Emmet's own (session E10), written from the method described in 10350: Tudor Corner [Rambling Review]
and LEGO Icons 10350 Tudor Corner modular building [Review] (docs/techniques/sources.json s005, s006). Not derived
from any model file."""

PARTS = ["11211", "99780", "3069b", "3004", "3010", "3009", "3008", "3622", "3005"]

UP = 4.5  # a tread's top over its course's bottom, in plates


def _wall(m, steps, facing, color, bracket, tread):
    """One wall of the stairwell, built on its own along x from (0, 0): its courses, with a pair of side studs facing
    the stairwell (`facing`) in course k at x = 2k, and on each pair a bracket and its tread tile."""
    length = 2 * steps
    turn = 1 if facing == "+y" else 3
    sizes = (1, 2, 3, 4, 6, 8)
    for k in range(steps + 1):
        zc = 3 * k
        if k == steps:
            in_steps(
                m,
                f"Row {k + 1}",
                row_actions(m, Brick, color, (0, 0, zc), length, sizes=sizes),
            )
            continue
        a = 2 * k
        actions = row_actions(m, Brick, color, (0, 0, zc), a, sizes=sizes) if a else []
        held = []
        actions.append(
            (
                1,
                lambda a=a, zc=zc: held.append(
                    m.add("11211", color, at=(a, 0, zc), rot=turn)
                ),
            )
        )
        if a + 2 < length:
            actions += row_actions(
                m, Brick, color, (a + 2, 0, zc), length - a - 2, sizes=sizes
            )
        in_steps(m, f"Row {k + 1}", actions)
        with m.step(f"Tread {k + 1}"):
            # The bracket's anti-studs onto the side studs in order along +x, so its face turns up.
            row = sorted(
                held[0].connectors(kind="stud", facing=facing), key=lambda s: s.at[0]
            )
            using = (
                ["anti-stud 1", "anti-stud 2"]
                if facing == "+y"
                else ["anti-stud 2", "anti-stud 1"]
            )
            arm = m.attach("99780", bracket, onto=row, using=using)
            m.attach("3069b", tread, onto=arm.connectors(kind="stud", facing="+z"))


def build(
    m,
    x,
    y,
    z,
    steps=5,
    color="Tan",
    bracket="Reddish Brown",
    tread="Medium Nougat",
    title="Stairwell",
):
    """The two walls, each a sub-assembly with its brackets and treads; returns the z of the walls' top."""
    if not 2 <= steps <= 10:
        raise ValueError(f"bracket_tread_stair takes 2 to 10 steps, not {steps}")
    left = m.submodel(
        f"{title}: left wall",
        _wall,
        steps=steps,
        facing="+y",
        color=color,
        bracket=bracket,
        tread=tread,
    )
    right = m.submodel(
        f"{title}: right wall",
        _wall,
        steps=steps,
        facing="-y",
        color=color,
        bracket=bracket,
        tread=tread,
    )
    with m.step(f"{title}: left wall"):
        m.place(left, at=(x, y - 1, z))
    with m.step(f"{title}: right wall"):
        # Its treads reach a stud in from its face (y + 2), so its box starts at y + 1.
        m.place(right, at=(x, y + 1, z))
    boxes = [
        (
            (x + 2 * k, y, z + 3 * k + UP),
            (x + 2 * k + 2, y + 2, z + 3 * k + UP + HEADROOM),
        )
        for k in range(steps)
    ]
    m.keep_clear(boxes, f"a figure climbing {title}")
    return z + 3 * (steps + 1)


def example(m):
    """A stairwell of four steps on a plate."""
    from emmet_dsl import Plate

    with m.step("Floor"):
        m.fill(Plate, "Dark Bluish Gray", at=(0, -1, 0), size=(8, 4))
    m.use("bracket_tread_stair", x=0, y=0, z=1, steps=4)
