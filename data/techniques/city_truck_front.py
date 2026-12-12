# SPDX-License-Identifier: Apache-2.0
"""City truck front: a current City cab-over truck's front and running gear from the ground to the belt line, as LEGO
set 60216's fire truck builds it: a spine of two 2 x 16 plates, the front axle on two 2 x 2 wheel-pin plates under
4 x 2.5 x 2 mudguards, door-rail plates along the sills, the cab floor with its steering wheel, a stripe of 1 x 8
plates at the belt line, and a studs-forward front of grille tiles, round lamps, and 1 x 1 slopes at the corners.

m.use("city_truck_front", x, y, z, color="Red", chassis="Dark Bluish Gray", trim="Light Bluish Gray",
stripe="Bright Light Yellow", beacons="Trans Dark Blue", rim="White", spine=16, wheels=True, title="Front") builds
it 6 studs wide (y to y + 6) on the ground at height z, the windscreen's foot at x (the truck's front is -x, the front
face's lamps reach 0.6 of a stud ahead of x). The cab sits over the front axle, 4 to 6 studs behind x. `spine=16`
runs the spine to x + 17, as 60216's, for a body or bed behind the cab; `spine=10` stops it with the cab, at x + 11.
`beacons` colors the four round lamps on the front (60216's emergency lights): a solid color such as "Black" or
"Light Bluish Gray" for a truck that isn't an emergency vehicle. `wheels=False` leaves off the front wheels. The width
is fixed at 6 by the mudguards and the 2 x 6 front. Returns the z of the belt line (z + 8.75), where `city_crew_cab`
stands at the same x and y.
"""

JOB = "vehicle front"
FAMILY = "vehicle parts"
SCALE = ("figure",)
STYLE = ("modern",)

PROVENANCE = """Mined from an official model (session E11, D-65): the front, chassis, and cab floor of LEGO set 60216-1
Downtown Fire Brigade's fire truck, every part at its place in the model. Changed: the obsolete ids 3660 and 6014 are
the current 3660b and 6014b; the radio and axe and everything behind the cab are left out; `spine=10`
swaps the two 2 x 16 plates for 2 x 10. Based on LEGO set 60216-1 Downtown Fire Brigade ("60216 - firetruck.ldr"), an
LDraw model from the Official Model Repository by Philippe Hurbain [Philo], CC BY 2.0."""

VIEW = "iso"

PARTS = [
    "4282",
    "3832",
    "3032",
    "3069b",
    "4488",
    "3795",
    "4477",
    "3009",
    "3007",
    "32028",
    "3660b",
    "50745",
    "3002",
    "3031",
    "3460",
    "2877",
    "60475b",
    "2432",
    "3024",
    "3829c01",
    "2412b",
    "50950",
    "3020",
    "87609",
    "98138",
    "54200",
    "6014b",
    "87697",
]

SPINES = {16: "4282", 10: "3832"}

# Each part as 60216 places it, in the front's own frame: the windscreen's foot at x 0, the left side at y 0, the
# ground at z 0 (the spine's underside is at 1.75). (part, color, footprint corner (x, y, z), quarter turns) for m.add;
# (part, color, LDraw transform in LDU from the same origin) for m.add_raw, the front face's parts on their side.
CHASSIS = (
    ("3032", "chassis", (7, 0, 2.75), 0),
    ("3069b", "Blue", (6, 2, 2.75), 0),
    ("3069b", "Blue", (3, 2, 2.75), 0),
    ("4488", "Black", (4, 3, 1.75), 0),
    ("4488", "Black", (4, 0.3, 1.75), 2),
    ("3795", "chassis", (1, 0, 2.75), 2),
)

# On the spine behind the cab, with the 16-long spine only.
TAIL = (("3069b", "Blue", (11, 2, 2.75), 0),)

DECK = (
    ("4477", "color", (1, 1, 3.75), 1),
    ("4477", "color", (1, 4, 3.75), 1),
)

RAILS = (
    ("32028", "chassis", (1, 5, 3.75), 1),
    ("32028", "chassis", (1, -0.45, 3.75), 3),
    ("32028", "chassis", (9, -0.45, 3.75), 3),
    ("32028", "chassis", (7, -0.45, 3.75), 3),
    ("32028", "chassis", (9, 5, 3.75), 1),
    ("32028", "chassis", (7, 5, 3.75), 1),
)

ARCHES = (
    ("3009", "chassis", (1, 0, 4.75), 0),
    ("3007", "White", (2, 2, 4.75), 3),
    ("3660b", "chassis", (2, 0, 4.75), 0),
    ("3660b", "chassis", (2, 4, 4.75), 0),
    ("50745", "chassis", (3, -0.4, 2.75), 3),
    ("50745", "chassis", (3, 4, 2.75), 1),
)

BEHIND_ARCHES = (
    ("3660b", "chassis", (6, 4, 4.75), 2),
    ("3660b", "chassis", (6, 0, 4.75), 2),
    ("3002", "chassis", (8, 0, 4.75), 1),
    ("3002", "chassis", (8, 4, 4.75), 1),
)

FLOOR = (
    ("3031", "Black", (8, 1, 7.75), 0),
    ("3460", "stripe", (1, 0, 7.75), 3),
    ("3460", "stripe", (1, 5, 7.75), 3),
    ("2877", "trim", (9, 2, 8.75), 0),
    ("60475b", "trim", (9, 0.3, 8.75), 3),
    ("60475b", "trim", (9, 4, 8.75), 1),
)

INTERIOR = (
    ("2432", "White", (7, 2, 7.75), 2),
    ("2432", "White", (4, 2, 7.75), 2),
    ("3024", "Blue", (1, 4, 7.75), 2),
    ("3024", "Blue", (1, 1, 7.75), 2),
    ("3829c01", "White", (0.988, 2, 7.75), 2),
)

FRONT = (
    ("3795", "chassis", (60, -34, -12, 1, 0, 0, 0, 0, 1, 0, -1, 0)),
    ("3020", "trim", (60, -54, -4, 1, 0, 0, 0, 0, 1, 0, -1, 0)),
    ("87609", "color", (60, -84, -4, 1, 0, 0, 0, 0, 1, 0, -1, 0)),
)

LIGHTS = (
    ("2412b", "Black", (60, -44, 4, 1, 0, 0, 0, 0, 1, 0, -1, 0)),
    ("98138", "beacons", (30, -44, 4, 1, 0, 0, 0, 0, 1, 0, -1, 0)),
    ("98138", "beacons", (90, -44, 4, 1, 0, 0, 0, 0, 1, 0, -1, 0)),
    ("2412b", "Black", (40, -64, 4, 1, 0, 0, 0, 0, 1, 0, -1, 0)),
    ("2412b", "Black", (80, -64, 4, 1, 0, 0, 0, 0, 1, 0, -1, 0)),
    ("98138", "beacons", (90, -84, 4, 1, 0, 0, 0, 0, 1, 0, -1, 0)),
    ("98138", "beacons", (30, -84, 4, 1, 0, 0, 0, 0, 1, 0, -1, 0)),
    ("3069b", "color", (60, -84, 4, 1, 0, 0, 0, 0, 1, 0, -1, 0)),
)

# The bumper's grille tile and corners, held by the lamps' plates, so after them.
BUMPER = (
    ("2412b", "Black", (60, -24, -4, 1, 0, 0, 0, 0, 1, 0, -1, 0)),
    ("50950", "chassis", (30, -24, 12, 0, 0, 1, -1, 0, 0, 0, -1, 0)),
    ("50950", "chassis", (90, -24, 12, 0, 0, -1, 1, 0, 0, 0, -1, 0)),
)

# Indicators, headlights, and the top corners, each a 1 x 1 slope on its side.
CORNERS = (
    ("54200", "Trans Orange", (10, -44, -12, 0, 0, 1, -1, 0, 0, 0, -1, 0)),
    ("54200", "Trans Orange", (110, -44, -12, 0, 0, -1, 1, 0, 0, 0, -1, 0)),
    ("54200", "Trans Clear", (110, -64, -12, 0, 0, -1, 1, 0, 0, 0, -1, 0)),
    ("54200", "Trans Clear", (10, -64, -12, 0, 0, 1, -1, 0, 0, 0, -1, 0)),
    ("54200", "color", (10, -84, -12, 0, 0, 1, -1, 0, 0, 0, -1, 0)),
    ("54200", "color", (110, -84, -12, 0, 0, -1, 1, 0, 0, 0, -1, 0)),
)

WHEELS = (
    ("6014b", "rim", (4.35, -0.5, 1.5), 3),
    ("87697", "Black", (3.75, -0.5, 0), 3),
    ("6014b", "rim", (4.35, 5.1, 1.5), 1),
    ("87697", "Black", (3.75, 5.1, 0), 1),
)


def build(
    m,
    x,
    y,
    z,
    color="Red",
    chassis="Dark Bluish Gray",
    trim="Light Bluish Gray",
    stripe="Bright Light Yellow",
    beacons="Trans Dark Blue",
    rim="White",
    spine=16,
    wheels=True,
    title="Front",
):
    """The spine, deck, sills, arches, floor, front face, and front wheels; returns the z of the belt line."""
    if spine not in SPINES:
        raise ValueError(
            f"city_truck_front's spine is 16 or 10 studs long, not {spine!r}"
        )
    roles = {
        "color": color,
        "chassis": chassis,
        "trim": trim,
        "stripe": stripe,
        "beacons": beacons,
        "rim": rim,
    }

    def put(parts):
        for part, c, (dx, dy, dz), turns in parts:
            m.add(part, roles.get(c, c), at=(x + dx, y + dy, z + dz), rot=turns)

    def raw(parts):
        # The front's origin in LDraw's frame (LDU, -Y up): DSL (x, y, z) is (20 y, -8 z, -20 x).
        ox, oy, oz = 20 * y, -8 * z, -20 * x
        for part, c, t in parts:
            m.add_raw(
                part, roles.get(c, c), (t[0] + ox, t[1] + oy, t[2] + oz) + tuple(t[3:])
            )

    with m.step(f"{title}: chassis"):
        m.add(SPINES[spine], "Light Bluish Gray", at=(x + 1, y + 2, z + 1.75), rot=1)
        put(CHASSIS)
        if spine == 16:
            put(TAIL)
    with m.step(f"{title}: deck"):
        m.add(SPINES[spine], "Light Bluish Gray", at=(x + 1, y + 2, z + 3.75), rot=1)
        put(DECK)
    with m.step(f"{title}: sills"):
        put(RAILS)
    with m.step(f"{title}: wheel arches"):
        put(ARCHES)
    with m.step(f"{title}: behind the arches"):
        put(BEHIND_ARCHES)
    with m.step(f"{title}: floor and belt line"):
        put(FLOOR)
    with m.step(f"{title}: seats and steering wheel"):
        put(INTERIOR)
    with m.step(f"{title}: front, grille"):
        raw(FRONT)
    with m.step(f"{title}: front, lamps"):
        raw(LIGHTS)
    with m.step(f"{title}: front, bumper"):
        raw(BUMPER)
    with m.step(f"{title}: front, corners"):
        raw(CORNERS)
    if wheels:
        with m.step(f"{title}: front wheels"):
            put(WHEELS)
    return z + 8.75


def example(m):
    """60216's front and running gear in red, with its cab (`city_crew_cab`) standing on the belt line."""
    belt = m.use("city_truck_front", x=0, y=0, z=0, spine=10)
    m.use("city_crew_cab", x=0, y=0, z=belt)
