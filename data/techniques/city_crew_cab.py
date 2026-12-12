# SPDX-License-Identifier: Apache-2.0
"""City crew cab: a current City truck's four-door cab from the belt line up, as LEGO set 60216's fire truck builds it:
1 x 2 x 2 window panels on 1 x 2 brick sills, a 1 x 1 x 3 B-pillar between the doors, a 2 x 6 x 2 windscreen on
bricks with side studs, 2 x 2 corner bricks at the back, and a roof of two 4 x 6 curved triple wedges back to back,
rounded at the front, back, and sides, tied by a 2 x 4 jumper plate across the joint, that lifts off its two hinge
plates.

m.use("city_crew_cab", x, y, z, color="Red", glass="Trans Light Blue", trim="Black", back="Light Bluish Gray",
mirrors=True, grab_bars=False, title="Cab") builds the cab 6 studs wide (y to y + 6) and 9 long, its windscreen's
foot at x (the car's front is -x), standing on the plate whose top is z: the belt line, where the doors' sills start.
The windscreen leans forward over x - 1 to x; the back wall ends in a 2 x 4 slope that reaches a stud behind x + 9.
`mirrors` hangs a chamfered tile on a hinge plate at each A-pillar; `grab_bars` clips a bar to each B-pillar, as the
fire truck has. Returns the z of the jumper plate's top, z + 13, where a light bar or a rack goes.
"""

from emmet_dsl import Plate

JOB = "cab"
FAMILY = "vehicle parts"
SCALE = ("figure",)
STYLE = ("modern",)

PROVENANCE = """Mined from an official model (session E11, D-65): the cab of LEGO set 60216-1 Downtown Fire Brigade's fire
truck, every part at its place in the model, the ladder's clips left out. Based on LEGO set 60216-1 Downtown Fire
Brigade ("60216 - firetruck.ldr"), an LDraw model from the Official Model Repository by Philippe Hurbain [Philo],
CC BY 2.0."""

VIEW = "iso"

PARTS = [
    "3010",
    "3037",
    "3245c",
    "3004",
    "60583b",
    "11211",
    "2357",
    "87552",
    "4176",
    "60471",
    "2431",
    "6636",
    "44301a",
    "96910",
    "52031",
    "65509",
    "30374",
]

# Each part as 60216 places it, in the cab's own frame: the windscreen's foot at x 0, the left side at y 0, the belt
# line at z 0. (part, color, footprint corner (x, y, z), quarter turns) for m.add; (part, color, LDraw transform in
# LDU from the same origin) for m.add_raw, the parts on their side.
BACK = (
    ("3010", "color", (8, 1, 0), 0),
    ("3037", "back", (8, 1, 3), 0),
)

WALLS = (
    ("3245c", "color", (7, 0, 0), 3),
    ("3245c", "color", (7, 5, 0), 3),
    ("3004", "color", (5, 5, 0), 3),
    ("3004", "color", (5, 0, 0), 3),
    ("60583b", "color", (4, -0.702, 0), 3),
    ("60583b", "color", (4, 5, 0), 1),
    ("3004", "color", (2, 0, 0), 3),
    ("3004", "color", (2, 5, 0), 3),
)

WINDOWS = (
    ("11211", "color", (1, 4, 0), 2),
    ("11211", "color", (1, 0, 0), 2),
    ("2357", "color", (7, 4, 6), 1),
    ("2357", "color", (7, 0, 6), 0),
    ("87552", "glass", (5, 5, 3), 3),
    ("87552", "glass", (2, 5, 3), 3),
    ("87552", "glass", (5, 0, 3), 1),
    ("87552", "glass", (2, 0, 3), 1),
)

WINDSCREEN = (
    ("4176", "glass", (0, 0, 3), 2),
    ("60471", "color", (1, 5, 9), 1),
    ("60471", "color", (1, -0.8, 9), 3),
    ("2431", "color", (1, 1, 9), 2),
)

ROOF_DECK = (
    ("2431", "color", (8, 1, 9), 2),
    ("6636", "color", (3, 5, 9), 1),
    ("6636", "color", (3, 0, 9), 1),
)

MIRRORS = (
    ("44301a", "trim", (-12, -48, -40, 0, 1, 0, -1, 0, 0, 0, 0, 1)),
    ("96910", "trim", (-20, -48, -40, 0, 1, 0, -1, 0, 0, 0, 0, 1)),
    ("44301a", "trim", (132, -48, -40, 0, -1, 0, -1, 0, 0, 0, 0, -1)),
    ("96910", "trim", (140, -48, -40, 0, -1, 0, -1, 0, 0, 0, 0, -1)),
)

ROOF = (
    ("52031", "color", (1, 0, 10), 2),
    ("52031", "color", (5, 0, 10), 0),
)

# The two roof halves meet at x 5 with nothing under the joint: 60216 ties them with its light brick; without one, a
# 2 x 4 jumper plate across the joint, its two studs in the middle.
ROOF_TIE = (("65509", "color", (4, 1, 12), 0),)

BARS = (
    ("30374", "trim", (-10, -2, -90, 1, 0, 0, 0, -1, 0, 0, 0, -1)),
    ("30374", "trim", (130, -2, -90, 1, 0, 0, 0, -1, 0, 0, 0, -1)),
)


def build(
    m,
    x,
    y,
    z,
    color="Red",
    glass="Trans Light Blue",
    trim="Black",
    back="Light Bluish Gray",
    mirrors=True,
    grab_bars=False,
    title="Cab",
):
    """The walls, windows, windscreen, roof deck, mirrors, and roof; returns the z of the roof tie's top."""
    colors = {"color": color, "glass": glass, "trim": trim, "back": back}

    def put(parts):
        for part, role, (dx, dy, dz), turns in parts:
            m.add(part, colors[role], at=(x + dx, y + dy, z + dz), rot=turns)

    def raw(parts):
        # The cab's origin in LDraw's frame (LDU, -Y up): DSL (x, y, z) is (20 y, -8 z, -20 x).
        ox, oy, oz = 20 * y, -8 * z, -20 * x
        for part, role, t in parts:
            m.add_raw(
                part, colors[role], (t[0] + ox, t[1] + oy, t[2] + oz) + tuple(t[3:])
            )

    with m.step(f"{title}: back wall"):
        put(BACK)
    with m.step(f"{title}: walls"):
        put(WALLS)
    with m.step(f"{title}: windows and corners"):
        put(WINDOWS)
    with m.step(f"{title}: windscreen"):
        put(WINDSCREEN)
    with m.step(f"{title}: roof deck"):
        put(ROOF_DECK)
        if mirrors:
            raw(MIRRORS)
    with m.step(f"{title}: roof"):
        put(ROOF)
        put(ROOF_TIE)
        if grab_bars:
            raw(BARS)
    return z + 13


def example(m):
    """The cab in red on a 6 x 11 plate, with the fire truck's grab bars."""
    m.fill(Plate, "Dark Bluish Gray", at=(-1, 0, 0), size=(11, 6))
    m.use("city_crew_cab", x=0, y=0, z=1, grab_bars=True)
