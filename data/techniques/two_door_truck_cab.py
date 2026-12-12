# SPDX-License-Identifier: Apache-2.0
"""Two-door truck cab: a town truck's one-seat cab 4 wide, as LEGO set 10264's tow truck builds it: 1 x 3 x 2 doors
with hollow hinges on grille-tile running boards, a seat and steering wheel on a 4 x 4 plate, 2 x 2 facet bricks and
curved slopes with a cutout at the back corners (each held by a 1 x 1 plate in its cutout), two 2 x 1 x 3 75 degree
slopes for the back pillars, a 2 x 4 x 2 windscreen, and a 4 x 4 curved wedge for the roof.

m.use("two_door_truck_cab", x, y, z, color="Dark Blue", cab="Blue", seat="Red", glass="Trans Clear",
running_boards="Black", title="Cab") builds the cab 6 studs wide at the running boards and the back corners (y to
y + 6), 4 between the doors, and 5 long from x (the car's front is -x), standing on the chassis whose top is z. It goes
behind `rounded_truck_nose` at the nose's x + 4 and after `tow_truck_bed` at x + 5, whose first row its back corners
close round. The windscreen leans forward to x - 1, onto the nose's dashboard brick; on its own the cab needs a stack
at x - 1 whose top is z + 7 to hold it (a 1 x 4 plate, a 1 x 4 brick, and a 1 x 2 grille brick, as the example has).
The back wall is open between the pillars, where the bed's boom mount stands. The width is fixed by its parts (the
doors, the roof wedge). Returns the z of the roof's top, z + 15.
"""

from emmet_dsl import Plate

JOB = "cab"
FAMILY = "vehicle parts"
SCALE = ("figure",)
STYLE = ("town",)

PROVENANCE = """Mined from an official model (session E11, D-65): the cab of LEGO set 10264-1 Corner Garage's tow truck,
every part at its place in the model. Based on LEGO set 10264-1 Corner Garage ("10264 - truck.ldr"), an LDraw model
from the Official Model Repository by Jaco van der Molen [Jaco van der Molen], CC BY 2.0."""

VIEW = "iso"

PARTS = [
    "3031",
    "2412b",
    "4079",
    "3829c01",
    "87620",
    "3024",
    "29120",
    "29119",
    "92262",
    "92263",
    "3823",
    "4460b",
    "45677",
]

# Each part as 10264 places it, in the cab's own frame: the front of the doors at x 0, the right side at y 0, the
# chassis top at z 0. (part, color, footprint corner (x, y, z), quarter turns) for m.add. One change: 10264 holds the
# curved slopes at the back corners on the last stud of the bed's 1 x 4 side plates; here a 1 x 1 plate in each
# slope's cutout holds it, so the cab stands alone (tow_truck_bed's side plates are 1 x 3 to match).
FLOOR = (
    ("3031", "Reddish Brown", (0, 1, 0), 0),
    ("2412b", "black", (0, 0, 0), 1),
    ("2412b", "black", (2, 0, 0), 1),
    ("2412b", "black", (0, 5, 0), 1),
    ("2412b", "black", (2, 5, 0), 1),
)

SEAT = (
    ("4079", "seat", (1, 2, 1), 2),
    ("3829c01", "seat", (-0.012, 2, 1), 2),
    ("87620", "color", (3, 0, 1), 2),
    ("87620", "color", (3, 4, 1), 1),
)

DOORS = (
    ("3024", "color", (4, 0, 4), 0),
    ("3024", "color", (4, 5, 4), 0),
    ("29120", "color", (3.15, 0, 4), 2),
    ("29119", "color", (3.15, 5, 4), 2),
    ("92262", "cab", (0, 0.75, 1), 2),
    ("92263", "cab", (0, 4, 1), 2),
)

TOP = (
    ("3823", "glass", (-1, 1, 7), 2),
    ("4460b", "cab", (3, 1, 4), 0),
    ("4460b", "cab", (3, 4, 4), 0),
    ("45677", "cab", (0, 1, 13), 2),
)


def build(
    m,
    x,
    y,
    z,
    color="Dark Blue",
    cab="Blue",
    seat="Red",
    glass="Trans Clear",
    running_boards="Black",
    title="Cab",
):
    """The floor, seat, doors, back corners, windscreen, and roof; returns the z of the roof's top."""
    colors = {
        "color": color,
        "cab": cab,
        "seat": seat,
        "glass": glass,
        "black": running_boards,
        "frame": "Dark Bluish Gray",
    }

    def put(parts):
        for part, role, at, turns in parts:
            m.add(
                part,
                colors.get(role, role),
                at=(x + at[0], y + at[1], z + at[2]),
                rot=turns,
            )

    with m.step(f"{title}: floor and running boards"):
        put(FLOOR)
    with m.step(f"{title}: seat and back corners"):
        put(SEAT)
    with m.step(f"{title}: doors"):
        put(DOORS)
    with m.step(f"{title}: windscreen and roof"):
        put(TOP)
    return z + 15


def example(m):
    """The cab in 10264's blues on a 6 x 6 plate, with a dashboard brick for its windscreen."""
    m.fill(Plate, "Dark Bluish Gray", at=(-1, 0, 0), size=(6, 6))
    m.add("3710", "Dark Blue", at=(-1, 1, 1))
    m.add("3010", "Dark Blue", at=(-1, 1, 2))
    m.add("2877", "Dark Bluish Gray", at=(-1, 2, 5))
    m.use("two_door_truck_cab", x=0, y=0, z=1)
