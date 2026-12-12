# SPDX-License-Identifier: Apache-2.0
"""Vintage fenders: a 1930s car's flowing front fenders and running boards, as LEGO set 40448's Vintage Car builds them:
a 4 x 2.5 rounded-end mudguard over each front wheel, capped with plates and a curved slope in the running boards'
color, and a 2 x 6.5 surfboard on its side as each running board, sweeping back from the fender to the rear wheel
on a plate with two side studs.

m.use("vintage_fenders", x, y, z, color="Dark Turquoise", boards="White", frame="Dark Bluish Gray", base=True,
title="Fenders") builds them on a car 6 studs wide (y to y + 6), the fenders' front at x (the car's front is -x),
on the chassis whose deck sits at z: a 2 x 16 plate down the middle from x - 2, 2 x 4 wheel bricks with axle holes
for the front wheels at x + 1 and the rear at x + 11, and a 4 x 8 deck between them. `base=True` lays that chassis
too, its wheel bricks black; with `base=False` the car gives its own. The width is fixed by the mudguards and the surfboards. Returns the z of
the fender tops, z + 6.
"""

JOB = "vehicle side"
FAMILY = "vehicle parts"
SCALE = ("figure",)
STYLE = ("classic",)

PROVENANCE = """Mined from an official model (session E11, D-65): the chassis, front fenders, and running boards of LEGO
set 40448-1 Vintage Car, every part at its place in the model, the chassis's colors gathered into one. Based on LEGO
set 40448-1 Vintage Car ("40448-1.mpd"), an LDraw model from the Official Model Repository by Orion Pobursky [OrionP],
CC BY 2.0."""

VIEW = "front"

PARTS = [
    "4282",
    "3623",
    "3020",
    "3023b",
    "3022",
    "3035",
    "18892",
    "2420",
    "91988",
    "35789",
    "3024",
    "2357",
    "11477",
    "99206",
    "90397",
]

# Each part as 40448 places it, in the fenders' own frame: the fenders' front at x 0, the car's left side at y 0, the
# chassis deck's foot at z 0. (part, color, footprint corner (x, y, z), quarter turns) for m.add; (part, color,
# LDraw transform in LDU from the same origin) for m.add_raw, the surfboards on their side.
CHASSIS = (
    ("4282", "frame", (-2, 2, -1), 1),
    ("3623", "frame", (-2, 1, -1), 1),
    ("3623", "frame", (-2, 4, -1), 1),
    ("3020", "frame", (-1, 1, 0), 0),
    ("3023b", "frame", (-2, 1, 1), 1),
    ("3023b", "frame", (-2, 4, 1), 1),
    ("3022", "frame", (1, 2, 0), 2),
    ("3022", "frame", (11, 2, 0), 2),
)

DECK = (
    ("3035", "frame", (3, 1, 0), 3),
    ("18892", "wheels", (11, 0.3, -2), 2),
    ("18892", "wheels", (1, 0.3, -2), 2),
    ("2420", "frame", (13, 1, 0), 2),
    ("2420", "frame", (13, 3, 0), 3),
    ("91988", "frame", (0, 2, 1), 3),
)

FENDERS = (
    ("35789", "color", (0, 4, -1), 1),
    ("35789", "color", (0, -0.493, -1), 3),
    ("3024", "color", (0, 5, 4), 1),
    ("3024", "color", (0, 0, 4), 1),
    ("2357", "boards", (-1, 1, 2), 0),
    ("2357", "boards", (-1, 3, 2), 1),
)

FENDER_TOPS = (
    ("3623", "boards", (0, 0, 5), 3),
    ("3623", "boards", (0, 5, 5), 3),
    ("3024", "boards", (3, 0, 4), 3),
    ("3024", "boards", (3, 5, 4), 3),
    ("11477", "boards", (2, 5, 5), 0),
    ("11477", "boards", (2, 0, 5), 0),
)

RUNNING_BOARDS = (
    ("99206", "boards", (8, 4, 2), 1),
    ("99206", "boards", (8, 0, 2), 3),
    ("90397", "boards", (128, -26, -150, 0, -1, 0, -1, 0, 0, 0, 0, -1)),
    ("90397", "boards", (-8, -26, -150, 0, 1, 0, 1, 0, 0, 0, 0, -1)),
)


def build(
    m,
    x,
    y,
    z,
    color="Dark Turquoise",
    boards="White",
    frame="Dark Bluish Gray",
    base=True,
    title="Fenders",
):
    """The chassis, fenders, fender tops, and running boards; returns the z of the fender tops."""
    # The wheel bricks keep black, a color they're made in.
    colors = {"color": color, "boards": boards, "frame": frame, "wheels": "Black"}

    def put(parts):
        for part, role, (dx, dy, dz), turns in parts:
            m.add(part, colors[role], at=(x + dx, y + dy, z + dz), rot=turns)

    def raw(parts):
        # The fenders' origin in LDraw's frame (LDU, -Y up): DSL (x, y, z) is (20 y, -8 z, -20 x).
        ox, oy, oz = 20 * y, -8 * z, -20 * x
        for part, role, t in parts:
            m.add_raw(
                part, colors[role], (t[0] + ox, t[1] + oy, t[2] + oz) + tuple(t[3:])
            )

    if base:
        with m.step(f"{title}: chassis"):
            put(CHASSIS)
        with m.step(f"{title}: deck and wheel bricks"):
            put(DECK)
    with m.step(f"{title}: front fenders"):
        put(FENDERS)
    with m.step(f"{title}: fender tops"):
        put(FENDER_TOPS)
    with m.step(f"{title}: running boards"):
        put(RUNNING_BOARDS[:2])
        raw(RUNNING_BOARDS[2:])
    return z + 6


def example(m):
    """The fenders and running boards on their chassis, in 40448's dark turquoise and white."""
    m.use("vintage_fenders", x=2, y=0, z=2)
