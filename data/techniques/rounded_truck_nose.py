# SPDX-License-Identifier: Apache-2.0
"""Rounded truck nose: a town truck's hood, grille, and front fenders, as LEGO set 10264's tow truck builds them: a 4
wide hood of curved slopes rolling down to a grille of three grille tiles stood on end between two 2 x 1 curved bricks,
round headlights on half pins at the corners, car mudguards over the front wheels, a bumper of two bars clipped across
the front, and a dashboard brick behind the hood with a mirror on each side.

m.use("rounded_truck_nose", x, y, z, color="Dark Blue", hood="Blue", fenders="Black", trim="Light Bluish Gray",
frame="Dark Bluish Gray", bumper=True, mirrors=True, title="Nose") builds the nose 6 studs wide (y to y + 6) and 4
long, its grille at x (the car's front is -x), standing on the chassis whose top is z: the frame under it needs studs
from x + 1 to x + 4 and y + 2 to y + 4. The bumper and the plate that clips it reach 0.7 of a stud ahead of x and hang
1.5 plates below z. The front wheels' axle is at x + 2, under the mudguards; the windscreen of `two_door_truck_cab` (or
your own 4 wide one) stands on the dashboard brick, whose top is z + 7, at x + 3 to x + 5. The width is fixed by its
parts: the mudguards and the hood's curved slopes. Returns the z of the hood's top, z + 9.
"""

from emmet_dsl import Plate

JOB = "vehicle front"
FAMILY = "vehicle parts"
SCALE = ("figure",)
STYLE = ("town",)

PROVENANCE = """Mined from an official model (session E11, D-65): the nose of LEGO set 10264-1 Corner Garage's tow
truck, every part at its place in the model. Based on LEGO set 10264-1 Corner Garage ("10264 - truck.ldr"), an LDraw
model from the Official Model Repository by Jaco van der Molen [Jaco van der Molen], CC BY 2.0."""

VIEW = "iso"

PARTS = [
    "11399",
    "3010",
    "3710",
    "3022",
    "98100",
    "98282",
    "30374",
    "30162",
    "11458",
    "2412b",
    "36841",
    "11477",
    "3070b",
    "3024",
    "2877",
    "4032a",
    "44728",
    "6091",
    "3023b",
    "4274",
    "98138",
    "26603",
    "4599b",
    "4081b",
]

# Each part as 10264 places it, in the nose's own frame: the grille at x 0, the right side at y 0, the chassis top at
# z 0. (part, color, footprint corner (x, y, z), quarter turns) for m.add; (part, color, LDraw transform in LDU from
# the same origin) for m.add_raw, the parts on their side.
FRAME = (
    ("11399", "frame", (-0.702, 1, -0.181), 2),
    ("3010", "color", (3, 1, 1), 0),
    ("3710", "color", (0, 1, 1), 0),
    ("3022", "White", (1, 2, 1), 0),
    ("3022", "White", (1, 2, 2), 0),
    ("98100", "trim", (1, 2, 3), 0),
)

FENDERS = (
    ("98282", "black", (0.012, -0.443, 1), 3),
    ("98282", "black", (0.012, 4, 1), 1),
)

BUMPER = (
    ("30162", "trim", (8, 0, 10, 0, 0, -1, -1, 0, 0, 0, 1, 0)),
    ("30374", "trim", (20, -6, 10, 0, 1, 0, -1, 0, 0, 0, 0, 1)),
    ("30374", "trim", (20, 6, 10, 0, 1, 0, -1, 0, 0, 0, 0, 1)),
    ("30162", "trim", (112, 0, 10, 0, 0, 1, 1, 0, 0, 0, 1, 0)),
)

GRILLE_SIDES = (
    ("11458", "color", (0, 0, 2), 2),
    ("11458", "color", (0, 4, 2), 0),
    ("2412b", "trim", (0, 2, 2), 0),
    ("36841", "color", (2, 0, 2.5), 0),
    ("11477", "color", (10, -20, -64, -1, 0, 0, 0, 0, 1, 0, 1, 0)),
    ("36841", "color", (2, 5, 2.5), 0),
    ("11477", "color", (110, -20, -64, -1, 0, 0, 0, 0, 1, 0, 1, 0)),
)

HOOD_SIDES = (
    ("11477", "color", (0, 1, 3), 2),
    ("11477", "color", (0, 4, 3), 2),
    ("3070b", "color", (1, 0, 4), 2),
    ("3070b", "color", (1, 5, 4), 2),
    ("3024", "hood", (2, 1, 4), 2),
    ("3024", "hood", (2, 4, 4), 2),
)

DASHBOARD = (
    ("3024", "hood", (2, 1, 5), 2),
    ("3070b", "hood", (2, 1, 6), 2),
    ("3024", "hood", (2, 4, 5), 2),
    ("3070b", "hood", (2, 4, 6), 2),
    ("2877", "frame", (3, 2, 4), 0),
)

GRILLE = (
    ("3710", "hood", (2, 1, 7), 2),
    ("4032a", "Dark Green", (1, 2, 6), 2),
    ("44728", "trim", (0.8, 2, 3), 2),
    ("3024", "hood", (90, -54, -32, 0, 0, -1, 1, 0, 0, 0, -1, 0)),
    ("6091", "hood", (70, -54, 0, 0, 0, -1, 1, 0, 0, 0, -1, 0)),
    ("3024", "hood", (30, -54, -32, 0, 0, 1, -1, 0, 0, 0, -1, 0)),
    ("6091", "hood", (50, -54, 0, 0, 0, 1, -1, 0, 0, 0, -1, 0)),
)

LIGHTS = (
    ("3023b", "trim", (60, -34, -8, 1, 0, 0, 0, 0, 1, 0, -1, 0)),
    ("2412b", "trim", (70, -44, 0, 0, 0, -1, 1, 0, 0, 0, -1, 0)),
    ("2412b", "trim", (50, -44, 0, 0, 0, -1, 1, 0, 0, 0, -1, 0)),
    ("4274", "trim", (0, 5.1, 2.75), 1),
    ("98138", "Trans Yellow", (110, -30, 8, 0, 0, 1, -1, 0, 0, 0, -1, 0)),
    ("4274", "trim", (0, 0.1, 2.75), 1),
    ("98138", "Trans Yellow", (10, -30, 8, 0, 0, 1, -1, 0, 0, 0, -1, 0)),
    ("26603", "hood", (0, 2, 8), 1),
)

MIRRORS = (
    ("4599b", "black", (3.1, 0.5, 4), 1),
    ("4599b", "black", (3.1, 4.1, 4), 3),
    ("4081b", "trim", (109, -72, -68, -1, 0, 0, 0, 0, -1, 0, -1, 0)),
    ("3070b", "trim", (109, -72, -60, -1, 0, 0, 0, 0, -1, 0, -1, 0)),
    ("4081b", "trim", (11, -72, -68, -1, 0, 0, 0, 0, -1, 0, -1, 0)),
    ("3070b", "trim", (11, -72, -60, -1, 0, 0, 0, 0, -1, 0, -1, 0)),
)


def build(
    m,
    x,
    y,
    z,
    color="Dark Blue",
    hood="Blue",
    fenders="Black",
    trim="Light Bluish Gray",
    frame="Dark Bluish Gray",
    bumper=True,
    mirrors=True,
    title="Nose",
):
    """The frame plate, fenders, bumper, grille, hood, dashboard, and mirrors; returns the z of the hood's top."""
    colors = {
        "color": color,
        "hood": hood,
        "black": fenders,
        "trim": trim,
        "frame": frame,
    }

    def put(parts):
        for part, role, at, *rest in parts:
            c = colors.get(role, role)
            if rest:
                m.add(part, c, at=(x + at[0], y + at[1], z + at[2]), rot=rest[0])
            else:
                # The nose's origin in LDraw's frame (LDU, -Y up): DSL (x, y, z) is (20 y, -8 z, -20 x).
                t = at
                m.add_raw(
                    part, c, (t[0] + 20 * y, t[1] - 8 * z, t[2] - 20 * x) + tuple(t[3:])
                )

    with m.step(f"{title}: frame and firewall"):
        put(FRAME)
    with m.step(f"{title}: fenders"):
        put(FENDERS)
        if bumper:
            put(BUMPER)
    with m.step(f"{title}: grille sides"):
        put(GRILLE_SIDES)
    with m.step(f"{title}: hood sides"):
        put(HOOD_SIDES)
    with m.step(f"{title}: dashboard"):
        put(DASHBOARD)
    with m.step(f"{title}: grille"):
        put(GRILLE)
    with m.step(f"{title}: lights and hood"):
        put(LIGHTS)
    if mirrors:
        with m.step(f"{title}: mirrors"):
            put(MIRRORS)
    return z + 9


def example(m):
    """The nose in 10264's blues on a 6 x 6 plate."""
    m.fill(Plate, "Dark Bluish Gray", at=(0, 0, 0), size=(6, 6))
    m.use("rounded_truck_nose", x=0, y=0, z=1)
