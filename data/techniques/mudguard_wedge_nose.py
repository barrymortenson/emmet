# SPDX-License-Identifier: Apache-2.0
"""Mudguard wedge nose: an 8-wide sports car's front, two curved mudguard wedges side by side, each rolling down from
the hood over a front wheel's arch to the nose, with a course of headlights and a grille under them.

m.use("mudguard_wedge_nose", x, y, z, color="Red", lights="Trans-Clear", grille="Black", shape="round",
title="Nose") builds a car's front 4 studs (x to x + 4, its face to -x) across 8 studs (y to y + 8) on chassis studs
at z: in the first column a course whose face is studs-out, a headlight brick at each end with a round clear lens and
grille tiles on side-stud bricks between, capped with a 1 x 8 tile, and behind it two 3 x 4 curved mudguard wedges (shape "round": 93587;
"sharp": 98835, its front more angled), their arches open for the front wheels under them. The hood goes on the
wedges' studs at x + 3. Returns the z of the wedges' top.
"""

JOB = "vehicle front"
FAMILY = "vehicle parts"
SCALE = ("figure",)
STYLE = ("modern",)

PROVENANCE = """Emmet's own (session E4), written from general building knowledge: the curved 3 x 4 mudguard wedges that
shape the rounded nose and front fenders of current 8-wide cars, with headlights and a grille in the front face
(set 76914 shows the look). Not derived from any model file."""

# The view its render is taken from (scripts/render-techniques); iso shows a vehicle from behind.
VIEW = "left"

PARTS = ["93587", "98835", "4070", "98138", "30414", "11211", "2412b", "4162"]


def build(
    m,
    x,
    y,
    z,
    color="Red",
    lights="Trans-Clear",
    grille="Black",
    shape="round",
    title="Nose",
):
    """The light course and the two wedges; returns the z of the wedges' top."""
    if shape not in ("round", "sharp"):
        raise ValueError(
            f"mudguard_wedge_nose's shape is 'round' or 'sharp', not {shape!r}"
        )
    with m.step(f"{title}: headlights"):
        for side in (y, y + 7):
            lamp = m.add("4070", color, at=(x, side, z), rot=2)
            m.attach("98138", lights, onto=lamp.connector("stud 1"))
    with m.step(f"{title}: grille"):
        for at_y, part in ((y + 1, "30414"), (y + 5, "11211")):
            brick = m.add(part, color, at=(x, at_y, z), rot=2)
            studs = sorted(
                brick.connectors(kind="stud", facing="-x"), key=lambda s: s.at[1]
            )
            for k in range(0, len(studs), 2):
                m.attach("2412b", grille, onto=studs[k : k + 2])
    with m.step(f"{title}: wedges"):
        m.add("4162", color, at=(x, y, z + 3))
        for side in (y, y + 4):
            wedge = m.add(
                "93587" if shape == "round" else "98835",
                color,
                at=(x + 1, side, z),
                rot=2,
            )
    return wedge.max[2]


def example(m):
    """The nose of an 8-wide car on its chassis plate."""
    from emmet_dsl import Plate

    with m.step("Chassis"):
        m.fill(Plate, "Black", at=(0, 0, 0), size=(4, 8))
    m.use("mudguard_wedge_nose", x=0, y=0, z=1)
