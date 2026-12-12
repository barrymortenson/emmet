# SPDX-License-Identifier: Apache-2.0
"""Speed Champions nose: the body of a 6-wide muscle car from the chassis up to the belt line, and its studs-forward
nose, as LEGO set 75893's Dodge Challenger SRT Demon builds them: side panels of curved slopes on the chassis's
headlight bricks, a back seat and sills, the dash and steering wheel, a 2 x 4 curved hood, and a nose of plates and
tiles turned to face forward on the chassis's 1 x 2 brick with side studs, its grille a 1 x 6 tile between round
headlight corners and a chin of curved slopes with cutouts.

m.use("speed_champions_nose", x, y, z, color="Yellow", trim="Black", chassis="Black", title="Nose") builds it on a
speed_champions_chassis at the same x, y, z (the car's front is -x): 6 studs wide (y to y + 6) and 14 long, the nose
standing 1.6 studs ahead of x. It is 6 wide by its chassis; the width doesn't change. speed_champions_cab goes on it
next. The steering wheel stays black. Returns the z of the sills' top, z + 9.
"""

JOB = "vehicle front"
FAMILY = "vehicle parts"
SCALE = ("figure",)
STYLE = ("modern",)

PROVENANCE = """Mined from an official model (session E11, D-65): the body sides, hood, and nose of LEGO set
75893-1's 2018 Dodge Challenger SRT Demon, every part at its place in the model, its stickers left out. Based on LEGO
set 75893-1 2018 Dodge Challenger SRT Demon and 1970 Dodge Charger R/T ("75893 - 75893-1.ldr"), an LDraw model from
the Official Model Repository by Magnus Forsberg [MagFors], CC BY 2.0."""

VIEW = "iso"

PARTS = [
    "3710",
    "2420",
    "3666",
    "3023b",
    "15068",
    "88930",
    "3021",
    "34103",
    "87580",
    "25269",
    "85984",
    "54200",
    "3024",
    "15573",
    "3829c01",
    "85861",
    "11477",
    "2431",
    "3020",
    "6636",
    "3069b",
    "29119",
    "29120",
]

# Each part as 75893 places it, in the chassis's frame: its front at x 0, the left side at y 0, the ground at z 0.
# (part, role, footprint corner (x, y, z), quarter turns) for m.add; (part, role, LDraw transform in LDU from the same
# origin) for m.add_raw, the parts turned to face forward or sideways.
STEPS = (
    (
        "side rails",
        (
            ("3710", "chassis", (3, 4, 7), 1),
            ("3710", "chassis", (3, 1, 7), 1),
            ("2420", "chassis", (9, 3, 7), 1),
            ("2420", "chassis", (9, 1, 7), 0),
            ("3666", "trim", (16, -46, -140, 0, 1, 0, 0, 0, 1, 1, 0, 0)),
            ("3666", "trim", (104, -46, -140, 0, -1, 0, 0, 0, -1, 1, 0, 0)),
        ),
    ),
    (
        "door panels",
        (
            ("3023b", "color", (8, -46, -180, 0, 1, 0, 0, 0, 1, 1, 0, 0)),
            ("15068", "color", (16, -36, -180, 0, 1, 0, 0, 0, -1, -1, 0, 0)),
            ("88930", "color", (16, -36, -120, 0, 1, 0, 0, 0, -1, -1, 0, 0)),
            ("3023b", "color", (112, -46, -180, 0, -1, 0, 0, 0, 1, -1, 0, 0)),
            ("15068", "color", (104, -36, -180, 0, -1, 0, 0, 0, -1, 1, 0, 0)),
            ("88930", "color", (104, -36, -120, 0, -1, 0, 0, 0, -1, 1, 0, 0)),
        ),
    ),
    (
        "back seat",
        (
            ("3021", "chassis", (10, 3, 8), 3),
            ("3021", "chassis", (10, 1, 8), 3),
            ("34103", "chassis", (10, 4, 9), 3),
            ("34103", "chassis", (10, 3, 9), 3),
            ("34103", "chassis", (10, 2, 9), 3),
            ("34103", "chassis", (10, 1, 9), 3),
        ),
    ),
    (
        "seat and sills",
        (
            ("87580", "trim", (4, 3, 8), 3),
            ("87580", "trim", (4, 1, 8), 3),
            ("25269", "trim", (6, 4, 8), 3),
            ("25269", "trim", (6, 1, 8), 0),
            ("3023b", "color", (9, 0, 8), 3),
            ("3666", "color", (4, 0, 7), 3),
            ("3023b", "color", (9, 5, 8), 3),
            ("3666", "color", (4, 5, 7), 3),
        ),
    ),
    (
        "sill slopes",
        (
            ("85984", "color", (7, 0, 8), 3),
            ("54200", "color", (6, 0, 8), 3),
            ("3024", "color", (5, 0, 8), 3),
            ("85984", "color", (7, 5, 8), 1),
            ("54200", "color", (6, 5, 8), 1),
            ("3024", "color", (5, 5, 8), 1),
        ),
    ),
    (
        "dash and wheel",
        (
            ("3023b", "color", (3, 0, 8), 1),
            ("3023b", "color", (3, 5, 8), 1),
            ("15573", "trim", (2, 4, 8), 1),
            ("15573", "trim", (2, 1, 8), 1),
            ("3829c01", "wheel", (5.988, 2, 5), 2),
        ),
    ),
    (
        "front corners",
        (
            ("54200", "trim", (1, 4, 8), 0),
            ("54200", "trim", (1, 1, 8), 0),
            ("85861", "chassis", (0, 4, 7), 0),
            ("85861", "chassis", (0, 1, 7), 0),
            ("3024", "color", (0, 5, 8), 0),
            ("3024", "color", (0, 0, 8), 0),
            ("3024", "color", (13, 5, 8), 0),
            ("3024", "color", (13, 0, 8), 0),
        ),
    ),
    (
        "hood",
        (
            ("88930", "color", (-1, 1, 8), 2),
            ("11477", "color", (-1, 5, 8), 2),
            ("11477", "color", (-1, 0, 8), 2),
            ("2431", "color", (1, 0, 9), 3),
            ("2431", "color", (1, 5, 9), 3),
        ),
    ),
    (
        "nose plates",
        (
            ("3021", "color", (80, -34, 8, 0, 0, -1, 1, 0, 0, 0, -1, 0)),
            ("3021", "color", (40, -34, 8, 0, 0, -1, 1, 0, 0, 0, -1, 0)),
            ("3020", "chassis", (60, -24, 16, 1, 0, 0, 0, 0, 1, 0, -1, 0)),
            ("6636", "color", (60, -54, 16, 1, 0, 0, 0, 0, 1, 0, -1, 0)),
            ("3023b", "color", (10, -44, 8, 0, 0, 1, -1, 0, 0, 0, -1, 0)),
            ("3023b", "color", (110, -44, 8, 0, 0, 1, -1, 0, 0, 0, -1, 0)),
        ),
    ),
    (
        "headlights",
        (
            ("3024", "color", (10, -34, 16, 0, 0, 1, -1, 0, 0, 0, -1, 0)),
            ("3024", "color", (110, -34, 16, 0, 0, 1, -1, 0, 0, 0, -1, 0)),
            ("3710", "color", (60, -34, 24, 1, 0, 0, 0, 0, 1, 0, -1, 0)),
            ("3069b", "color", (60, -34, 32, 1, 0, 0, 0, 0, 1, 0, -1, 0)),
            ("11477", "color", (100, -34, 16, 0, 0, -1, 1, 0, 0, 0, -1, 0)),
            ("11477", "color", (20, -34, 16, 0, 0, 1, -1, 0, 0, 0, -1, 0)),
        ),
    ),
    (
        "chin",
        (
            ("3069b", "trim", (60, -14, 24, 1, 0, 0, 0, 0, 1, 0, -1, 0)),
            ("25269", "color", (10, -14, 8, -1, 0, 0, 0, 0, -1, 0, -1, 0)),
            ("25269", "color", (110, -14, 8, 0, 0, -1, 1, 0, 0, 0, -1, 0)),
            ("29119", "trim", (20, -14, 8, 0, 0, 1, -1, 0, 0, 0, -1, 0)),
            ("29120", "trim", (100, -14, 8, 0, 0, -1, 1, 0, 0, 0, -1, 0)),
        ),
    ),
)


def build(m, x, y, z, color="Yellow", trim="Black", chassis="Black", title="Nose"):
    """The sides, seat, dash, hood, and nose; returns the z of the sills' top."""
    colors = {"color": color, "trim": trim, "chassis": chassis, "wheel": "Black"}

    def put(parts):
        for part, role, at, *turns in parts:
            if turns:
                m.add(
                    part,
                    colors[role],
                    at=(x + at[0], y + at[1], z + at[2]),
                    rot=turns[0],
                )
            else:
                # The car's origin in LDraw's frame (LDU, -Y up): DSL (x, y, z) is (20 y, -8 z, -20 x).
                ox, oy, oz = 20 * y, -8 * z, -20 * x
                m.add_raw(
                    part,
                    colors[role],
                    (at[0] + ox, at[1] + oy, at[2] + oz) + tuple(at[3:]),
                )

    for name, parts in STEPS:
        with m.step(f"{title}: {name}"):
            put(parts)
    return z + 9


def example(m):
    """The Challenger's nose on its chassis, in yellow."""
    m.use("speed_champions_chassis", x=0, y=0, z=0, chin=True)
    m.use("speed_champions_nose", x=0, y=0, z=0)
