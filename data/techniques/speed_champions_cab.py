# SPDX-License-Identifier: Apache-2.0
"""Speed Champions cab: the back half and roof of a 6-wide muscle car, as LEGO set 75893's Dodge Challenger SRT Demon
builds them: a rear deck and trunk lid, a tail panel of plates turned to face back with four round-ended tail lights and
a bumper, door tops on door rails, C-pillars of inverted and cut-out slopes with small side windows, the dash and hood
scoop, and a 3 x 4 windscreen under a 4 x 4 roof plate with studs on one edge.

m.use("speed_champions_cab", x, y, z, color="Yellow", trim="Black", chassis="Black", glass="Trans Clear", title="Cab")
builds it on a speed_champions_chassis and speed_champions_nose at the same x, y, z (the car's front is -x): 6 studs
wide (y to y + 6), the windscreen's foot 4.5 studs behind x, the roof from x + 6.5 to x + 10.5, and the tail 16.4 studs
behind x. The tail lights are printed black tiles and stay black. It is 6 wide by its chassis; the width doesn't change.
Returns the z of the roof's top, z + 14.
"""

JOB = "cab"
FAMILY = "vehicle parts"
SCALE = ("figure",)
STYLE = ("modern",)

PROVENANCE = """Mined from an official model (session E11, D-65): the tail, C-pillars, windscreen, and roof of LEGO set
75893-1's 2018 Dodge Challenger SRT Demon, every part at its place in the model, its stickers left out and its side
windows in trans-clear (the model's trans-black isn't made in these parts). Based on LEGO set 75893-1 2018 Dodge
Challenger SRT Demon and 1970 Dodge Charger R/T ("75893 - 75893-1.ldr"), an LDraw model from the Official Model
Repository by Magnus Forsberg [MagFors], CC BY 2.0."""

VIEW = "iso"

PARTS = [
    "3666",
    "2431",
    "11477",
    "3021",
    "87079",
    "85984",
    "87609",
    "3710",
    "3023b",
    "3004",
    "41740",
    "35480",
    "85861",
    "3069b",
    "24246p02",
    "29119",
    "29120",
    "15068",
    "32028",
    "54200",
    "3665b",
    "28192",
    "60470b",
    "98834",
    "15573",
    "6141",
    "57783",
    "6179",
    "25269",
]

# Each part as 75893 places it, in the chassis's frame: its front at x 0, the left side at y 0, the ground at z 0.
# (part, role, footprint corner (x, y, z), quarter turns) for m.add; (part, role, LDraw transform in LDU from the same
# origin) for m.add_raw, the parts turned to face back or sideways.
STEPS = (
    (
        "rear deck",
        (
            ("3666", "color", (10, 0, 9), 1),
            ("3666", "color", (10, 5, 9), 1),
            ("2431", "color", (11, 5, 10), 1),
            ("2431", "color", (11, 0, 10), 1),
            ("11477", "color", (9, 5, 9), 2),
            ("11477", "color", (9, 0, 9), 2),
        ),
    ),
    (
        "trunk",
        (
            ("3021", "color", (13, 3, 9), 3),
            ("3021", "color", (13, 1, 9), 3),
            ("87079", "color", (13, 1, 10), 0),
            ("85984", "trim", (15, 2, 10), 2),
            ("87609", "color", (60, -42, -296, 1, 0, 0, 0, 0, -1, 0, 1, 0)),
            ("3710", "chassis", (60, -62, -296, 1, 0, 0, 0, 0, -1, 0, 1, 0)),
        ),
    ),
    (
        "tail panel",
        (
            ("3023b", "chassis", (30, -52, -304, 0, 0, 1, 1, 0, 0, 0, 1, 0)),
            ("3023b", "chassis", (90, -52, -304, 0, 0, 1, 1, 0, 0, 0, 1, 0)),
            ("3004", "color", (10, -52, -312, 0, 0, 1, 1, 0, 0, 0, 1, 0)),
            ("3004", "color", (110, -52, -312, 0, 0, 1, 1, 0, 0, 0, 1, 0)),
            ("41740", "trim", (60, -62, -312, 1, 0, 0, 0, 0, -1, 0, 1, 0)),
            ("3666", "trim", (60, -24, -290, 1, 0, 0, 0, -1, 0, 0, 0, -1)),
        ),
    ),
    (
        "bumper",
        (
            ("35480", "trim", (30, -32, -312, 0, 0, 1, 1, 0, 0, 0, 1, 0)),
            ("35480", "trim", (90, -32, -312, 0, 0, 1, 1, 0, 0, 0, 1, 0)),
            ("85861", "chassis", (30, -22, -320, 0, 0, 1, 1, 0, 0, 0, 1, 0)),
            ("85861", "chassis", (90, -22, -320, 0, 0, 1, 1, 0, 0, 0, 1, 0)),
            ("3710", "color", (60, -42, -320, 1, 0, 0, 0, 0, -1, 0, 1, 0)),
            ("3069b", "color", (60, -42, -328, 1, 0, 0, 0, 0, -1, 0, 1, 0)),
        ),
    ),
    (
        "tail lights",
        (
            ("24246p02", "lights", (10, -62, -320, 0, 0, 1, 1, 0, 0, 0, 1, 0)),
            ("24246p02", "lights", (30, -62, -320, 0, 0, -1, -1, 0, 0, 0, 1, 0)),
            ("24246p02", "lights", (90, -62, -320, 0, 0, 1, 1, 0, 0, 0, 1, 0)),
            ("24246p02", "lights", (110, -62, -320, 0, 0, -1, -1, 0, 0, 0, 1, 0)),
            ("11477", "color", (100, -42, -312, 0, 0, -1, -1, 0, 0, 0, 1, 0)),
            ("11477", "color", (20, -42, -312, 0, 0, 1, 1, 0, 0, 0, 1, 0)),
        ),
    ),
    (
        "valance and door tops",
        (
            ("29119", "trim", (110, -32, -300, -1, 0, 0, 0, -1, 0, 0, 0, 1)),
            ("29120", "trim", (10, -32, -300, -1, 0, 0, 0, -1, 0, 0, 0, 1)),
            ("15068", "trim", (60, -32, -300, -1, 0, 0, 0, -1, 0, 0, 0, 1)),
            ("85984", "trim", (15, 4, 10), 2),
            ("85984", "trim", (15, 0, 10), 2),
            ("32028", "color", (11.5, 3, 10), 0),
            ("32028", "color", (11.5, 1, 10), 0),
        ),
    ),
    (
        "C-pillars",
        (
            ("3004", "trim", (10.5, 2, 10), 0),
            ("3069b", "color", (10.5, 2, 13), 0),
            ("54200", "glass", (11.5, 3, 11), 0),
            ("54200", "glass", (11.5, 2, 11), 0),
            ("3665b", "color", (9.5, 4, 10), 2),
            ("3665b", "color", (9.5, 1, 10), 2),
            ("28192", "color", (10.5, 1, 11), 0),
            ("28192", "color", (10.5, 4, 11), 0),
        ),
    ),
    (
        "dash and scoop",
        (
            ("60470b", "chassis", (1.798, 2, 7.819), 2),
            ("98834", "trim", (1, 1.044, 8.094), 0),
            ("15573", "trim", (2.5, 3, 9), 2),
            ("15573", "trim", (2.5, 1, 9), 2),
            ("6141", "trim", (5, 0, 9), 2),
            ("6141", "trim", (5, 5, 9), 2),
            ("11477", "trim", (2.5, 3.5, 9), 0),
            ("15068", "trim", (2.5, 1.5, 9), 0),
        ),
    ),
    (
        "windscreen and roof",
        (
            ("57783", "glass", (4.5, 1, 9), 2),
            ("6179", "color", (6.5, 1, 13), 2),
            ("25269", "trim", (5, 0, 10), 2),
            ("25269", "trim", (5, 5, 10), 1),
        ),
    ),
)


def build(
    m,
    x,
    y,
    z,
    color="Yellow",
    trim="Black",
    chassis="Black",
    glass="Trans Clear",
    title="Cab",
):
    """The deck, tail, pillars, dash, windscreen, and roof; returns the z of the roof's top."""
    colors = {
        "color": color,
        "trim": trim,
        "chassis": chassis,
        "glass": glass,
        "lights": "Black",
    }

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
    return z + 14


def example(m):
    """The whole Challenger, in yellow: its chassis, nose, and cab."""
    m.use("speed_champions_chassis", x=0, y=0, z=0, chin=True)
    m.use("speed_champions_nose", x=0, y=0, z=0)
    m.use("speed_champions_cab", x=0, y=0, z=0)
