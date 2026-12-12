# SPDX-License-Identifier: Apache-2.0
"""Angled light nose: a current figure-scale car's front from the front axle forward, as LEGO set 42639's car builds
it: the front wheels' 2 x 4 axle plate, a chin of an inverted curve and two small slopes on a bracket down, two
trans tiles on 1 x 4 hinge plates swung 30 degrees for headlights, and bumper corners swung the same 30 degrees on
brackets with a curved slope and a round corner tile each. Two 4 x 2.5 mudguards make the front wheel arches, and
curved slopes roll the hood down to the lights.

m.use("angled_light_nose", x, y, z, color="Dark Turquoise", lights="Trans Clear", trim="Black",
frame="Dark Bluish Gray", base=True, title="Nose") builds the nose 6 studs wide (y to y + 6) and 6 long from x (the
car's front is -x; the bumper corners reach half a stud ahead of x), standing on a 6 x 12 car base (28324) whose
bottom is z, its front end at x + 2. `base=True` lays that base too, reaching back to x + 14; with `base=False` the car
gives its own. The base is black and the axle pins tan, the colors they're made in. The front axle runs across at x + 4, for `car_wheels` or 2 x 2.5 wheels on the axle pins. The width is
fixed by the car base and the mudguards. Returns the z of the hood's top, z + 8.5.
"""

JOB = "vehicle front"
FAMILY = "vehicle parts"
SCALE = ("figure",)
STYLE = ("modern",)

PROVENANCE = """Mined from an official model (session E11, D-65): the front of LEGO set 42639-1 Andrea's Modern Mansion's
car, every part at its place in the model, the cab's steering wheel left out and the hidden parts' colors gathered
into one. Based on LEGO set 42639-1 Andrea's Modern Mansion ("42639 - Car.ldr"), an LDraw model from the Official Model
Repository by Philippe Hurbain [Philo], CC BY 4.0."""

VIEW = "left"

PARTS = [
    "28324",
    "67446",
    "3749",
    "6141",
    "2432",
    "3003",
    "32803",
    "99781",
    "3710",
    "54200",
    "2430",
    "2429",
    "3069b",
    "3387",
    "3022",
    "3023b",
    "99780",
    "25269",
    "29120",
    "29119",
    "60470b",
    "61678",
    "80177",
    "80178",
    "63864",
]

# Each part as 42639 places it, in the nose's own frame: x 0 two studs ahead of the car base, the left side at y 0,
# the car base's bottom at z 0. (part, color, footprint corner (x, y, z), quarter turns) for m.add; (part, color,
# LDraw transform in LDU from the same origin) for m.add_raw, the parts swung 30 degrees or on their side.
BASE = (("28324", "base", (2, 0, 0), 1),)

AXLE = (
    ("67446", "frame", (3, 1, 0.5), 0),
    ("3749", "pin", (3.6, 4.025, 2.25), 2),
    ("3749", "pin", (3.6, 0, 2.25), 0),
    ("2432", "frame", (5, 2, 2.5), 0),
    ("3003", "frame", (3, 2, 2.5), 0),
)

CHIN = (
    ("32803", "frame", (1, 2, 0.507), 2),
    ("99781", "frame", (0.8, 2, 1), 2),
    ("3710", "color", (2, 1, 2.5), 2),
    ("6141", "frame", (2, 1, 3.5), 2),
    ("6141", "frame", (2, 4, 3.5), 2),
    ("54200", "trim", (70, -18, -16, 0, 0, -1, 1, 0, 0, 0, -1, 0)),
    ("54200", "trim", (50, -18, -16, 0, 0, 1, -1, 0, 0, 0, -1, 0)),
)

LIGHTS = (
    ("2430", "trim", (0.6, 1.6, 3.5), 3),
    ("2429", "trim", (0.6, 3, 3.5), 1),
    ("2430", "trim", (80, -36, -20, 0.866, 0, 0.5, 0, 1, 0, -0.5, 0, 0.866)),
    (
        "3069b",
        "lights",
        (102.367, -44, -21.354, 0.866, 0, 0.5, 0, 1, 0, -0.5, 0, 0.866),
    ),
    ("2429", "trim", (40, -36, -20, 0.866, 0, -0.5, 0, 1, 0, 0.5, 0, 0.866)),
    ("3069b", "lights", (17.702, -44, -21.354, 0.866, 0, -0.5, 0, 1, 0, 0.5, 0, 0.866)),
)

FENDERS = (
    ("3387", "color", (2, 4, 1.5), 1),
    ("3387", "color", (2, -0.493, 1.5), 3),
    ("3022", "frame", (3, 2, 5.5), 3),
    ("3023b", "color", (2, 2, 4.5), 2),
)

CORNERS = (
    (
        "99780",
        "frame",
        (101.367, -14, -23.087, 0.866, -0.5, 0, 0, 0, 1, -0.5, -0.866, 0),
    ),
    (
        "3023b",
        "color",
        (105.368, -14, -16.157, 0.866, -0.5, 0, 0, 0, 1, -0.5, -0.866, 0),
    ),
    ("25269", "color", (118, -14, -14.228, 0, -0.5, -0.866, 1, 0, 0, 0, -0.866, 0.5)),
    ("29120", "color", (84, -14, -13.084, 0, -0.5, 0.866, -1, 0, 0, 0, -0.866, -0.5)),
    ("99780", "frame", (18.702, -14, -23.086, 0.866, 0.5, 0, 0, 0, 1, 0.5, -0.866, 0)),
    ("3023b", "color", (14.701, -14, -16.156, 0.866, 0.5, 0, 0, 0, 1, 0.5, -0.866, 0)),
    ("25269", "color", (2, -14, -14.228, -0.866, 0.5, 0, 0, 0, -1, -0.5, -0.866, 0)),
    ("29119", "color", (36, -14, -13.084, 0, 0.5, -0.866, 1, 0, 0, 0, -0.866, -0.5)),
)

HOOD_DECK = (
    ("3023b", "color", (5, 4, 6.5), 0),
    ("3023b", "color", (2, 4, 6.5), 0),
    ("3023b", "color", (2, 0, 6.5), 0),
    ("3023b", "color", (5, 0, 6.5), 0),
    ("60470b", "frame", (4, 2, 6.319), 0),
    ("3023b", "color", (3, 1, 6.5), 3),
    ("3023b", "color", (3, 4, 6.5), 3),
    ("3710", "trim", (4, 1, 7.5), 2),
)

HOOD = (
    ("61678", "color", (0, 2, 4.5), 2),
    ("61678", "color", (0, 3, 4.5), 2),
    ("80177", "color", (0.075, 0, 5.5), 2),
    ("80178", "color", (0.075, 4, 5.5), 2),
    ("63864", "color", (3, 0, 7.5), 1),
    ("63864", "color", (3, 5, 7.5), 1),
    ("25269", "color", (3, 1, 7.5), 0),
    ("25269", "color", (3, 4, 7.5), 3),
)


def build(
    m,
    x,
    y,
    z,
    color="Dark Turquoise",
    lights="Trans Clear",
    trim="Black",
    frame="Dark Bluish Gray",
    base=True,
    title="Nose",
):
    """The base, axle plate, chin, lights, fenders, corners, and hood; returns the z of the hood's top."""
    # The car base and the axle pins keep the colors they're made in.
    colors = {
        "color": color,
        "lights": lights,
        "trim": trim,
        "frame": frame,
        "base": "Black",
        "pin": "Tan",
    }

    def put(parts):
        for part, role, (dx, dy, dz), turns in parts:
            m.add(part, colors[role], at=(x + dx, y + dy, z + dz), rot=turns)

    def raw(parts):
        # The nose's origin in LDraw's frame (LDU, -Y up): DSL (x, y, z) is (20 y, -8 z, -20 x).
        ox, oy, oz = 20 * y, -8 * z, -20 * x
        for part, role, t in parts:
            m.add_raw(
                part, colors[role], (t[0] + ox, t[1] + oy, t[2] + oz) + tuple(t[3:])
            )

    def place(parts):
        put([p for p in parts if len(p) == 4])
        raw([p for p in parts if len(p) == 3])

    if base:
        with m.step(f"{title}: car base"):
            put(BASE)
    for name, parts in (
        ("axle", AXLE),
        ("chin", CHIN),
        ("lights", LIGHTS),
        ("fenders", FENDERS),
        ("corners", CORNERS),
        ("hood deck", HOOD_DECK),
        ("hood", HOOD),
    ):
        with m.step(f"{title}: {name}"):
            place(parts)
    return z + 8.5


def example(m):
    """The nose in dark turquoise on its car base, with trans-yellow lights as 42639 has."""
    m.use("angled_light_nose", x=0, y=0, z=0, lights="Trans Yellow")
