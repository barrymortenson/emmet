# SPDX-License-Identifier: Apache-2.0
"""Bracket bond wall: a brick wall whose face is 1 x 2 brackets, each upright flange a brick face standing proud, with
a deep joint under every course and, at the ends, brackets turned to face sideways so the bond turns the corner.

m.use("bracket_bond_wall", x, y, z, length=8, rows=4, color="Dark Red", mortar="Light Bluish Gray", bond="running",
title="Bracket wall") builds a wall 2 studs thick and `length` studs long along x from (x, y, z), facing front (-y),
`rows` courses tall, each course 3 plates. In each course, 1 x 2 brackets (99780) stand on their base with their
flanges to the front, each flange a brick face 2 studs wide and 2 1/2 plates tall, a fifth of a stud proud of the
wall; a row of plates fills the back; and two courses of 2-wide plates go over them, the top one in `mortar`, whose
edge shows in the half-plate joint under the next course's flanges. bond: "running" sets every other course half a
brick over, with a bracket at each end of it turned to face out of the wall's end, so the ends show bond too;
"stacked" lines every course's joints up. length is even, 4 to 14; rows is 1 to 10. Returns the z of the top.
"""

from emmet_dsl import Plate

JOB = "wall"
FAMILY = "studs out"
SCALE = ("figure",)
STYLE = ("town", "modern")

PROVENANCE = """Emmet's own (session E10), written from the method described in LEGO Modular Buildings Collection
10278 Police Station [Review] (docs/techniques/sources.json s002). Not derived from any model file."""

PARTS = [
    "99780",
    "3023b",
    "3710",
    "3666",
    "3460",
    "4477",
    "60479",
    "3022",
    "3020",
    "3795",
    "3034",
    "3832",
    "2445",
    "91988",
]


def build(
    m,
    x,
    y,
    z,
    length=8,
    rows=4,
    color="Dark Red",
    mortar="Light Bluish Gray",
    bond="running",
    title="Bracket wall",
):
    """The courses of brackets and plates; returns the z of the top."""
    if length < 4 or length > 14 or length % 2:
        raise ValueError(
            f"bracket_bond_wall takes an even length from 4 to 14, not {length}"
        )
    if not 1 <= rows <= 10:
        raise ValueError(f"bracket_bond_wall takes 1 to 10 rows, not {rows}")
    if bond not in ("running", "stacked"):
        raise ValueError(
            f"bracket_bond_wall's bond is 'running' or 'stacked', not {bond!r}"
        )
    for r in range(rows):
        zr = z + 3 * r
        half = bond == "running" and r % 2 == 1
        with m.step(f"{title}, row {r + 1}: brackets"):
            if half:
                # The ends turn the corner: a bracket facing out of each end of the wall, its base across it.
                m.add("99780", color, at=(x - 0.2, y, zr), rot=2)
                m.add("99780", color, at=(x + length - 1, y, zr), rot=0)
                start, run = x + 1, length - 2
            else:
                start, run = x, length
            for k in range(0, run, 2):
                m.add("99780", color, at=(start + k, y - 0.2, zr), rot=3)
        with m.step(f"{title}, row {r + 1}: plates"):
            m.row(Plate, color, at=(start, y + 1, zr), length=run)
            m.row(Plate, color, at=(x, y, zr + 1), length=length, width=2)
            m.row(Plate, mortar, at=(x, y, zr + 2), length=length, width=2)
    return z + 3 * rows


def example(m):
    """A wall 8 studs long and 4 courses tall on a plate."""
    with m.step("Base"):
        m.fill(Plate, "Dark Bluish Gray", at=(-1, -1, 0), size=(10, 4))
    m.use("bracket_bond_wall", x=0, y=0, z=1, length=8, rows=4)
