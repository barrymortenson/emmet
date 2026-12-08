# SPDX-License-Identifier: Apache-2.0
"""Sill cheese rocker: a car's lower side shaped by small slopes mounted sideways on brackets along the sill, so the
body tucks in under the doors instead of standing as a flat wall.

m.use("sill_cheese_rocker", x, y, z, length=8, side="left", color="Black", trim="Black", style="cheese",
title="Sill") puts 1 x 2 - 1 x 2 brackets `length` studs along x from (x, y) on the chassis studs at z, along the
outer row y, their upright faces out to the side ("left" faces -y, "right" faces +y), and on each side stud a 1 x 1
cheese slope in `trim` falling inward toward the bottom (style "cheese"), or a 1 x 2 tile per bracket for a flat
rocker strip in a second color (style "tile"). The bracket plates take the side wall or doors on their studs.
`length` is even. Returns the z of the bracket plates' top.
"""

JOB = "vehicle side"
FAMILY = "studs out"
SCALE = ("figure",)
STYLE = ("modern",)

PROVENANCE = """Emmet's own (session E4), written from general building knowledge: sideways cheese slopes along the sill
of current City and Speed Champions cars, which shape the lower body for one plate of width (sets 60312 and 76914 show
the look). Not derived from any model file."""

PARTS = ["99780", "54200", "3069b"]


def build(
    m,
    x,
    y,
    z,
    length=8,
    side="left",
    color="Black",
    trim="Black",
    style="cheese",
    title="Sill",
):
    """The brackets and the slopes or tiles on them; returns the z of the bracket plates' top."""
    if length < 2 or length % 2:
        raise ValueError(
            f"sill_cheese_rocker takes an even length of 2 or more, not {length}"
        )
    if side not in ("left", "right") or style not in ("cheese", "tile"):
        raise ValueError(
            f"sill_cheese_rocker's side is 'left' or 'right' and style 'cheese' or 'tile', not {side!r}, {style!r}"
        )
    out = "-y" if side == "left" else "+y"
    # The bracket's upright stands 0.2 stud outside its plate, so on the left its lowest corner is 0.2 past the row.
    at_y, rot, spin = (y - 0.2, 3, 3) if side == "left" else (y, 1, 1)
    with m.step(f"{title}: brackets"):
        brackets = [
            m.add("99780", color, at=(x + a, at_y, z), rot=rot)
            for a in range(0, length, 2)
        ]
    with m.step(f"{title}: {'slopes' if style == 'cheese' else 'trim'}"):
        for b in brackets:
            studs = b.connectors(kind="stud", facing=out)
            if style == "tile":
                m.attach("3069b", trim, onto=studs)
            else:
                for s in studs:
                    m.attach("54200", trim, onto=s, spin=spin)
    return z + 1


def example(m):
    """Both sills of a 6-wide car, 8 long, on its chassis plate."""
    from emmet_dsl import Plate

    with m.step("Chassis"):
        m.fill(Plate, "Black", at=(0, 0, 0), size=(8, 6))
    m.use("sill_cheese_rocker", x=0, y=0, z=1, side="left", color="Red", trim="Red")
    m.use("sill_cheese_rocker", x=0, y=5, z=1, side="right", color="Red", trim="Red")
