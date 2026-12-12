# SPDX-License-Identifier: Apache-2.0
"""Tow truck bed: a town truck's bed behind the cab, as LEGO set 10264's tow truck builds it: car mudguards over the
rear wheels on inverted slopes, side rails of plates and tiles with orange marker lights, a back panel of a tile and
two 2 x 2 corner plates on their side with round red taillights, and, with `boom=True`, a tow chain across the back
and a hand-cranked boom: a worm gear on a plate standing up behind the cab turns a 2 x 6 suspension arm that lifts a
hook with a towball.

m.use("tow_truck_bed", x, y, z, color="Dark Blue", fenders="Black", trim="Light Bluish Gray",
frame="Dark Bluish Gray", boom=False, title="Bed") builds the bed 6 studs wide (y to y + 6) and 7 long from x (the
car's front is -x), standing on the chassis whose top is z. It goes behind `two_door_truck_cab` at the cab's x + 5,
built before the cab: its first row, x - 1 to x, fits into the cab's back corners, and the boom's mount stands in the
gap of the cab's back wall. The rear wheels' axle is at x + 3, under the mudguards. Without the boom it is a pickup's
bed, open behind the cab. `boom=True` adds the tow boom and the chain, part for part and step for step as 10264 builds
them; validate then reports the hook as floating and colliding with the arm, and the worm gear as colliding with the
gear it drives, because Emmet doesn't yet know a towball's socket or a worm gear's mesh, and two step_order warnings
inside the boom. The width is fixed by its parts (the mudguards). Returns the z of the rails' top, z + 6.
"""

from emmet_dsl import Plate

JOB = "vehicle rear"
FAMILY = "vehicle parts"
SCALE = ("figure",)
STYLE = ("town",)

PROVENANCE = """Mined from an official model (session E11, D-65): the bed and tow boom of LEGO set 10264-1 Corner
Garage's tow truck, every part at its place in the model, with three swaps: 1 x 3 side plates for 1 x 4 ones (the cab's
back corners hold their own), a grooved grille tile for the old one without a groove, and 3023b for 3023. Based on LEGO
set 10264-1 Corner Garage ("10264 - truck.ldr"), an LDraw model from the Official Model Repository by Jaco van der
Molen [Jaco van der Molen], CC BY 2.0."""

VIEW = "iso"

PARTS = [
    "3031",
    "18980",
    "3023b",
    "48336",
    "3022",
    "99206",
    "4286",
    "3068b",
    "2412b",
    "98282",
    "6091",
    "3665b",
    "3623",
    "6141",
    "6636",
    "92280",
    "2420",
    "98138",
    "30104k01",
    "30104k02",
    "3020",
    "60470b",
    "92593",
    "30374",
    "3700",
    "15462",
    "4716",
    "32270",
    "85943",
    "32062",
    "41682",
    "24014",
    "32039",
    "30395",
    "57515",
    "87994",
    "11090",
    "23443",
]

# Each part as 10264 places it, in the bed's own frame: the cab's back at x 0, the right side at y 0, the chassis top
# at z 0. (part, color, footprint corner (x, y, z), quarter turns) for m.add; (part, color, LDraw transform in LDU from
# the same origin) for m.add_raw, the parts on their side or at an angle.
DECK = (
    ("92593", "frame", (-1, 1, 0), 0),
    ("3031", "Reddish Brown", (0, 1, 0), 0),
    ("18980", "trim", (4, 0, 0), 2),
    ("3023b", "trim", (-1, 0, 0), 1),
    ("3023b", "trim", (-1, 5, 0), 1),
)

FLOOR = (
    ("48336", "Tan", (-0.8, 2, 1), 2),
    ("3022", "White", (1, 2, 1), 2),
    ("99206", "trim", (4, 1, 1), 0),
    ("99206", "trim", (4, 3, 1), 0),
    ("3023b", "trim", (3, 2, 1), 0),
)

FRONT = (
    ("4286", "trim", (-1, 1, 1), 0),
    ("4286", "trim", (-1, 4, 1), 0),
    ("3068b", "trim", (0, 2, 2), 0),
    ("2412b", "trim", (4, 2, 2), 0),
    ("98282", "black", (1.012, -0.443, 1), 3),
    ("98282", "black", (1.012, 4, 1), 1),
)

SIDES = (
    ("3665b", "color", (0, 0, 1), 0),
    ("3665b", "color", (0, 5, 1), 0),
    ("3665b", "color", (4, 0, 1), 2),
    ("3665b", "color", (4, 5, 1), 2),
)

RAILS = (
    ("3623", "color", (0, 0, 4), 3),
    ("3623", "color", (0, 5, 4), 3),
    ("3023b", "color", (3, 0, 4), 3),
    ("3023b", "color", (3, 5, 4), 3),
    ("6141", "Trans Orange", (5, 5, 4), 3),
    ("6141", "Trans Orange", (5, 0, 4), 3),
    ("6141", "Trans Orange", (2, 4, 4), 3),
    ("6141", "Trans Orange", (2, 1, 4), 3),
)

TOP = (
    ("6091", "trim", (3, 1, 2), 0),
    ("6091", "trim", (3, 4, 2), 0),
    ("6636", "color", (0, 0, 5), 1),
    ("6636", "color", (0, 5, 5), 1),
    ("92280", "trim", (2, 4, 5), 3),
    ("92280", "trim", (2, 1, 5), 3),
)

TAIL = (
    ("6636", "trim", (60, -18, -136, 1, 0, 0, 0, 0, -1, 0, 1, 0)),
    ("2420", "color", (10, -18, -128, 1, 0, 0, 0, 0, -1, 0, 1, 0)),
    ("2420", "color", (110, -18, -128, 0, 0, -1, -1, 0, 0, 0, 1, 0)),
    ("3023b", "color", (60, -18, -128, 1, 0, 0, 0, 0, -1, 0, 1, 0)),
    ("98138", "Trans Red", (10, -38, -136, 1, 0, 0, 0, 0, -1, 0, 1, 0)),
    ("98138", "Trans Red", (110, -38, -136, 1, 0, 0, 0, 0, -1, 0, 1, 0)),
)

CHAIN = (
    ("30104k01", "frame", (5.1, 4.1, 3), 2),
    ("30104k01", "frame", (5.1, 1.1, 3), 2),
    (
        "30104k02",
        "frame",
        (81.342, -31, -134.575, 0, -0.754, -0.656, 1, 0, 0, 0, -0.656, 0.754),
    ),
    (
        "30104k02",
        "frame",
        (77.673, -31, -136.06, -0.174, 0.985, 0, 0, 0, 1, 0.985, 0.174, 0),
    ),
    ("30104k02", "frame", (54.918, -31, -138, 0, -1, 0.004, 1, 0, 0, 0, 0.004, 1)),
    (
        "30104k02",
        "frame",
        (50.514, -31, -137.533, 0.184, 0.983, 0, 0, 0, 1, 0.983, -0.184, 0),
    ),
    (
        "30104k02",
        "frame",
        (30.764, -31, -127.704, 0, -0.741, 0.672, 1, 0, 0, 0, 0.672, 0.741),
    ),
)

BOOM_MOUNT = (
    ("41682", "frame", (2, 2, 2), 0),
    ("3020", "frame", (60, -64, 16, 0, 0, -1, -1, 0, 0, 0, 1, 0)),
    ("60470b", "trim", (60, -34, 8, 1, 0, 0, 0, 0, -1, 0, 1, 0)),
    ("60470b", "trim", (60, -94, 8, -1, 0, 0, 0, 0, 1, 0, 1, 0)),
    ("3068b", "trim", (60, -64, 8, -1, 0, 0, 0, 0, 1, 0, 1, 0)),
    ("92593", "frame", (70, -64, 0, 0, 0, -1, -1, 0, 0, 0, 1, 0)),
    ("92593", "frame", (50, -64, 0, 0, 0, -1, -1, 0, 0, 0, 1, 0)),
    ("30374", "trim", (20, -114, 10, 0, 1, 0, -1, 0, 0, 0, 0, 1)),
)

BOOM_AXLE = (
    ("3700", "trim", (60, -34, -24, -1, 0, 0, 0, 0, 1, 0, 1, 0)),
    ("15462", "Reddish Brown", (60, -74, -14, 0, 0, 1, 1, 0, 0, 0, 1, 0)),
    ("4716", "trim", (60, -64, -14, -1, 0, 0, 0, 0, 1, 0, 1, 0)),
    ("3700", "trim", (60, -94, -24, -1, 0, 0, 0, 0, 1, 0, 1, 0)),
    ("32270", "black", (60, -114, -14, -1, 0, 0, 0, 0, 1, 0, 1, 0)),
    ("2412b", "black", (60, -94, -32, -1, 0, 0, 0, 0, 1, 0, 1, 0)),
    ("85943", "frame", (60, -34, -48, -1, 0, 0, 0, 0, 1, 0, 1, 0)),
    ("3023b", "trim", (60, -34, -56, -1, 0, 0, 0, 0, 1, 0, 1, 0)),
)

BOOM_ARM = (
    ("32062", "black", (60, -64, -38, -1, 0, 0, 0, 0, 1, 0, 1, 0)),
    ("24014", "trim", (60, -64, -38, 0, 0, -1, -0.5, -0.866, 0, -0.866, 0.5, 0)),
    ("32039", "trim", (60, -84, -72.669, -1, 0, 0, 0, -0.866, 0.5, 0, 0.5, 0.866)),
    ("30395", "frame", (6.486, 2.7, 8.55), 3),
    ("57515", "frame", (60, -74, -55.35, 1, 0, 0, 0, 0.866, 0.5, 0, -0.5, 0.866)),
    ("32062", "black", (60, -94, -90, -1, 0, 0, 0, 0.5, 0.866, 0, 0.866, -0.5)),
)

BOOM_BARS = (
    ("87994", "black", (30, -102, -6, -1, 0, 0, 0, 0.602, -0.799, 0, -0.799, -0.602)),
    ("11090", "black", (30, -114, 10, 0, 0, -1, 0.799, 0.602, 0, 0.602, -0.799, 0)),
    (
        "23443",
        "black",
        (30, -53.8, -69.929, 0, 0, -1, 0.799, 0.602, 0, 0.602, -0.799, 0),
    ),
    ("87994", "black", (90, -102, -6, -1, 0, 0, 0, 0.602, -0.799, 0, -0.799, -0.602)),
    ("11090", "black", (90, -114, 10, 0, 0, -1, 0.799, 0.602, 0, 0.602, -0.799, 0)),
    (
        "23443",
        "black",
        (90, -53.8, -69.928, 0, 0, -1, 0.799, 0.602, 0, 0.602, -0.799, 0),
    ),
)


def build(
    m,
    x,
    y,
    z,
    color="Dark Blue",
    fenders="Black",
    trim="Light Bluish Gray",
    frame="Dark Bluish Gray",
    boom=False,
    title="Bed",
):
    """The deck, floor, fenders, sides, rails, tail, and the chain and boom; returns the z of the rails' top."""
    colors = {"color": color, "black": fenders, "trim": trim, "frame": frame}

    def put(parts):
        for part, role, at, *rest in parts:
            c = colors.get(role, role)
            if rest:
                m.add(part, c, at=(x + at[0], y + at[1], z + at[2]), rot=rest[0])
            else:
                # The bed's origin in LDraw's frame (LDU, -Y up): DSL (x, y, z) is (20 y, -8 z, -20 x).
                m.add_raw(
                    part,
                    c,
                    (at[0] + 20 * y, at[1] - 8 * z, at[2] - 20 * x) + tuple(at[3:]),
                )

    for name, parts in (
        ("deck", DECK),
        ("floor", FLOOR),
        ("sides", SIDES),
        ("front and fenders", FRONT),
        ("rails", RAILS),
        ("side tiles", TOP),
        ("tail", TAIL),
    ):
        with m.step(f"{title}: {name}"):
            put(parts)
    if boom:
        for name, parts in (
            ("boom mount", BOOM_MOUNT),
            ("boom axle", BOOM_AXLE),
            ("boom arm", BOOM_ARM),
            ("boom bars", BOOM_BARS),
            ("chain", CHAIN),
        ):
            with m.step(f"{title}: {name}"):
                put(parts)
    return z + 6


def example(m):
    """The bed in 10264's colors on a 6 x 9 plate, as a pickup's, without the boom."""
    m.fill(Plate, "Dark Bluish Gray", at=(-1, 0, 0), size=(9, 6))
    m.use("tow_truck_bed", x=0, y=0, z=1)
