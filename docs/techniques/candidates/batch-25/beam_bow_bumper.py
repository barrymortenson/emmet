# SPDX-License-Identifier: Apache-2.0
"""Beam bow bumper: a classic small car's thin tube bumper, a silver Technic beam standing a stud off the nose on two
pins, finished at each corner with a small curved-top brick that wraps the corner back.

m.use("beam_bow_bumper", x, y, z, color="Dark Green", beam="Metallic Silver", corners="bow", trim="Light Bluish Gray",
title="Bumper") builds a 6-wide car's front (y to y + 6, its face at x, the front to -x) on a plate at z: a 4 x 6 plate
(x to x + 4), and on its face row two Technic bricks 1 x 2 with a hole, their
holes pointing forward, with a brick behind them. A friction pin in each hole stands a
stud out, and a Technic beam 3 in `beam` rides on the two pins across the middle 3 studs of the nose, a thin bar
standing off the body. `corners` is how the bumper ends: "bow" (a 2 x 1 brick with a curved top at each corner, in
`trim`, on the face row and the row behind it, its curve rolling down to the front beside the beam's ends), "round" (a
1 x 1 brick at each end of the face row with a 1 x 1 round brick on it, a post at each corner), or "none" (just the
1 x 1 bricks). Returns the z of the bricks' top.
"""

from emmet_dsl import Plate

JOB = "vehicle front"
FAMILY = "Technic"
SCALE = ("figure",)
STYLE = ("classic",)

PROVENANCE = """Emmet's own (session E10), written from the method described in The Earth Green machine (review of
10242 Mini Cooper) (docs/techniques/sources.json s118). Not derived from any model file."""

# The view its render is taken from (scripts/render-techniques); iso shows a vehicle from behind.
VIEW = "left"

PARTS = ["3032", "3700", "3005", "3009", "3010", "2780", "32523", "6091", "3062b"]

CORNERS = ("bow", "round", "none")


def build(
    m,
    x,
    y,
    z,
    color="Dark Green",
    beam="Metallic Silver",
    corners="bow",
    trim="Light Bluish Gray",
    title="Bumper",
):
    """The plate, the face course with its Technic bricks, the pins and the beam, and the corners."""
    if corners not in CORNERS:
        raise ValueError(
            f"beam_bow_bumper's corners are 'bow', 'round', or 'none', not {corners!r}"
        )
    with m.step(f"{title}: plate"):
        m.add(Plate(4, 6), color, at=(x, y, z))
    zc = z + 1
    with m.step(f"{title}: face course"):
        # A bow corner stands on the face row itself; the others leave a 1 x 1 brick there.
        if corners != "bow":
            m.add("3005", color, at=(x, y, zc))
            m.add("3005", color, at=(x, y + 5, zc))
        left = m.add("3700", color, at=(x, y + 1, zc))
        right = m.add("3700", color, at=(x, y + 3, zc))
        if corners == "bow":
            m.add("3010", color, at=(x + 1, y + 1, zc))
        else:
            m.add("3009", color, at=(x + 1, y, zc))
    holes = [left.hole("1"), right.hole("1")]
    with m.step(f"{title}: pins and beam"):
        for h in holes:
            m.insert("2780", "Black", h, out="-x", out_by=1)
        a, b = holes
        # The pins' tips are a stud and a half ahead of the holes' middles; the beam's end holes go on them.
        m.beam(
            "32523",
            beam,
            at=(a.at[0] - 1.5, a.at[1], a.at[2]),
            to=(b.at[0] - 1.5, b.at[1], b.at[2]),
            axis="x",
            holes=(1, 3),
        )
    if corners != "none":
        with m.step(f"{title}: corners"):
            for cy in (y, y + 5):
                if corners == "bow":
                    m.add("6091", trim, at=(x, cy, zc), rot=2)
                else:
                    m.add("3062b", trim, at=(x, cy, zc + 3))
    return zc + 3


def example(m):
    """The nose of a 6-wide classic car with a silver tube bumper."""
    m.use("beam_bow_bumper", x=0, y=0, z=0)
