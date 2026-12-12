# SPDX-License-Identifier: Apache-2.0
"""Speed Champions chassis: the 6-wide chassis LEGO's 2018 to 2020 Speed Champions cars stand on, as set 75893's Dodge
Challenger SRT Demon builds it: a 10 x 4 car base between two 2 x 4 axle plates with side bricks, 1 x 2 - 1 x 2 brackets
and 2 x 2 plates with edge studs down each side, 1 x 1 headlight bricks for the side panels, a 4 x 2.5 x 2 rounded
mudguard over each wheel, and 18 mm wheels on axle pins.

m.use("speed_champions_chassis", x, y, z, color="Yellow", chassis="Black", frame="Dark Bluish Gray", rim="Black",
chin=False, title="Chassis") stands the chassis on the ground at height z, 6 studs wide (y to y + 6, the mudguards half a stud past
each side) and 14 long from x (the car's front is -x), the front axle 2 studs behind x and the rear 12. It is 6 wide and
14 long by its car base and mudguards; neither changes. The rims are made in black and a few other colors, not light
bluish gray; the tires are black and the axle pins tan, as the model's. speed_champions_nose and
speed_champions_cab build the rest of the Challenger on it. The side panels go on the headlight bricks' side studs
(from x + 4 to x + 7, and at x + 9), a nose on the brick with side studs at x, facing -x
(`chin=True` lays the 1 x 6 plate its chin hangs from, which only the nose holds),
and the tail on the 1 x 4 brick with side studs at x + 13, facing +x. Returns the z of the car base's top, z + 4.
"""

JOB = "chassis"
FAMILY = "vehicle parts"
SCALE = ("figure",)
STYLE = ("modern",)

PROVENANCE = """Mined from an official model (session E11, D-65): the chassis, arches, and wheels of LEGO set 75893-1's
2018 Dodge Challenger SRT Demon, every part at its place in the model; 75892 and 75893's Charger stand on the same
car base, axle plates, and mudguards. Based on LEGO set 75893-1 2018 Dodge Challenger SRT Demon and 1970 Dodge Charger
R/T ("75893 - 75893-1.ldr"), an LDraw model from the Official Model Repository by Magnus Forsberg [MagFors],
CC BY 2.0."""

VIEW = "iso"

PARTS = [
    "3666",
    "18975",
    "3020",
    "4032a",
    "99206",
    "3021",
    "30029",
    "3003",
    "3023b",
    "34103",
    "99780",
    "33909",
    "35789",
    "6141",
    "30414",
    "4070",
    "3039",
    "11211",
    "3749",
    "18976",
    "18977",
    "18978a",
    "49098",
]

# Each part as 75893 places it, in the chassis's own frame: its front at x 0, the left side at y 0, the ground at z 0.
# (part, role, footprint corner (x, y, z), quarter turns) for m.add; (part, role, LDraw transform in LDU from the same
# origin) for m.add_raw.
BASE = (
    ("30029", "chassis", (2, 1, 1.75), 0),
    ("18975", "frame", (11, 1, 1), 0),
    ("3020", "frame", (10, 2, 2), 1),
    ("18975", "frame", (1, 1, 1), 0),
    ("3021", "color", (1, 2, 2), 1),
)

# The nose's chin plate, under the front of the car base: it goes in before the axle plate above it closes the way in,
# and the nose's chin parts hold it, so it is only wanted when speed_champions_nose follows (chin=True).
CHIN = (("3666", "chassis", (60, -14, 0, 1, 0, 0, 0, 0, 1, 0, -1, 0)),)

AXLE_TOPS = (
    ("4032a", "chassis", (12, 2, 3), 0),
    ("99206", "chassis", (12, 2, 4), 0),
)

FRAME = (
    ("99206", "chassis", (0, 2, 3), 2),
    ("3003", "chassis", (10, 2, 4), 2),
    ("3003", "chassis", (5, 2, 2), 2),
    ("3023b", "chassis", (4, 2, 4), 2),
    ("34103", "chassis", (1, 3, 4), 3),
    ("34103", "chassis", (1, 2, 4), 3),
)

LEFT_BRACKETS = (
    ("99780", "chassis", (4, 0.8, 2), 3),
    ("99780", "chassis", (6, 0.8, 2), 3),
    ("99780", "chassis", (8, 0.8, 2), 3),
    ("33909", "chassis", (4, 0, 1), 3),
    ("33909", "chassis", (6, 0, 1), 3),
    ("33909", "chassis", (8, 0, 1), 3),
)

RIGHT_BRACKETS = (
    ("99780", "chassis", (8, 4, 2), 1),
    ("99780", "chassis", (6, 4, 2), 1),
    ("99780", "chassis", (4, 4, 2), 1),
    ("33909", "chassis", (8, 4, 1), 1),
    ("33909", "chassis", (6, 4, 1), 1),
    ("33909", "chassis", (4, 4, 1), 1),
)

REAR_ARCHES = (
    ("35789", "color", (10, -0.493, 3), 3),
    ("35789", "color", (10, 4, 3), 1),
    ("6141", "chassis", (10, 4, 6), 1),
    ("6141", "chassis", (10, 1, 6), 1),
    ("30414", "chassis", (13, 1, 6), 0),
    ("3003", "chassis", (4, 2, 5), 0),
)

SIDE_STUDS = (
    ("4070", "chassis", (9, 1, 4), 3),
    ("4070", "chassis", (6, 1, 4), 3),
    ("4070", "chassis", (5, 1, 4), 3),
    ("4070", "chassis", (4, 1, 4), 3),
    ("4070", "chassis", (4, 4, 4), 1),
    ("4070", "chassis", (5, 4, 4), 1),
    ("4070", "chassis", (6, 4, 4), 1),
    ("4070", "chassis", (9, 4, 4), 1),
)

FRONT_ARCHES = (
    ("3039", "chassis", (1.5, 2, 5), 2),
    ("11211", "chassis", (0, 2, 5), 2),
    ("35789", "color", (0, -0.493, 3), 3),
    ("35789", "color", (0, 4, 3), 1),
    ("6141", "chassis", (0, 4, 6), 1),
    ("6141", "chassis", (0, 1, 6), 1),
    ("6141", "chassis", (3, 1, 6), 1),
    ("6141", "chassis", (3, 4, 6), 1),
)

WHEELS = (
    ("3749", "pin", (1.6, 0.025, 2.75), 2),
    ("3749", "pin", (11.6, 0.025, 2.75), 2),
    ("3749", "pin", (11.6, 4, 2.75), 0),
    ("3749", "pin", (1.6, 4, 2.75), 0),
    ("18976", "rim", (0.9, -0.5, 1), 3),
    ("18976", "rim", (10.9, -0.5, 1), 3),
    ("18976", "rim", (10.9, 5, 1), 1),
    ("18976", "rim", (0.9, 5, 1), 1),
)

TIRES = (
    ("18977", "tire", (0.5, -0.5, 0), 3),
    ("18977", "tire", (10.5, -0.5, 0), 3),
    ("18977", "tire", (10.5, 5.1, 0), 1),
    ("18977", "tire", (0.5, 5.1, 0), 1),
)

HUBS = (
    ("18978a", "rim", (1.062, 6.1, 1.406), 1),
    ("18978a", "rim", (-6, -30, -40, 0, 0, 1, 0, -1, 0, 1, 0, 0)),
    ("49098", "rim", (-6, -30, -240, 0, 0, 1, 0, -1, 0, 1, 0, 0)),
    ("49098", "rim", (10.6, 6.1, 0.25), 1),
)


def build(
    m,
    x,
    y,
    z,
    color="Yellow",
    chassis="Black",
    frame="Dark Bluish Gray",
    rim="Black",
    chin=False,
    title="Chassis",
):
    """The axles, base, brackets, arches, and wheels; returns the z of the car base's top."""
    colors = {
        "color": color,
        "chassis": chassis,
        "frame": frame,
        "rim": rim,
        "tire": "Black",
        "pin": "Tan",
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
                # The chassis's origin in LDraw's frame (LDU, -Y up): DSL (x, y, z) is (20 y, -8 z, -20 x).
                ox, oy, oz = 20 * y, -8 * z, -20 * x
                m.add_raw(
                    part,
                    colors[role],
                    (at[0] + ox, at[1] + oy, at[2] + oz) + tuple(at[3:]),
                )

    for name, parts in (
        ("car base and axles", BASE + (CHIN if chin else ())),
        ("axle tops", AXLE_TOPS),
        ("frame", FRAME),
        ("left brackets", LEFT_BRACKETS),
        ("right brackets", RIGHT_BRACKETS),
        ("rear arches", REAR_ARCHES),
        ("side studs", SIDE_STUDS),
        ("front arches", FRONT_ARCHES),
        ("wheels", WHEELS),
        ("tires", TIRES),
        ("hubs", HUBS),
    ):
        with m.step(f"{title}: {name}"):
            put(parts)
    return z + 4


def example(m):
    """The chassis in yellow, as the Challenger's."""
    m.use("speed_champions_chassis", x=0, y=0, z=0)
