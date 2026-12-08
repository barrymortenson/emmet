# SPDX-License-Identifier: Apache-2.0
"""Current car doors: a City car's two 1 x 3 x 1 doors hung the right way round, hinged at their front edge and opening
outward, each on a sill with a pillar in front of it.

m.use("current_car_doors", x, y, z, width=6, color="Red", open=False, title="Doors") hangs a door on each side of a
car `width` studs wide (rows y and y + width - 1) on the floor whose top is z, its front at x (the car's front is
-x): a 1 x 4 sill plate along each side, a 1 x 1 brick as the A-pillar on its front stud, and the door (3822 on the
left, -y; 3821 on the right) on the next stud with its hinge at the front, so it opens outward and forward-hinged as a
real car's does. A 1 x 2 plate ties each door's top stud to its pillar, where the windscreen goes. `open=True` swings
both doors a quarter turn out; "left" or "right" opens that one only. Returns the z of the plates' top.
"""

JOB = "vehicle side"
FAMILY = "vehicle parts"
SCALE = ("figure",)
STYLE = ("modern",)

PROVENANCE = """Emmet's own (session E4), written from general building knowledge: current City cars hang the 1 x 3 x 1
doors from their front edge with a pillar ahead of them (sets 60487 and 60440 show the look). Not derived from any
model file."""

# The view its render is taken from (scripts/render-techniques); iso shows a vehicle from behind.
VIEW = "top"

PARTS = ["3821", "3822", "3710", "3005", "3023b"]

SIDES = (
    ("left", "3822", 1),
    ("right", "3821", 3),
)  # (side, door part, the spin that swings it out)


def build(m, x, y, z, width=6, color="Red", open=False, title="Doors"):
    """The sills, pillars, doors, and the plates over them; returns the z of the plates' top."""
    if open not in (False, True, "left", "right"):
        raise ValueError(
            f"current_car_doors' open is False, True, 'left', or 'right', not {open!r}"
        )
    if width < 4:
        raise ValueError(
            f"current_car_doors needs a car 4 or more studs wide, not {width}"
        )
    with m.step(f"{title}: sills and pillars"):
        sills = {}
        for side, _, _ in SIDES:
            row = y if side == "left" else y + width - 1
            sills[side] = m.add(
                "3710", color, at=(x, row, z), rot=1, id=f"{title.lower()}/{side}-sill"
            )
            m.add(
                "3005", color, at=(x, row, z + 1), id=f"{title.lower()}/{side}-pillar"
            )
    with m.step(f"{title}: doors"):
        for side, part, out in SIDES:
            # The sill's studs by x; the door goes on the second, hinged at its front, its body running back.
            stud = sorted(sills[side].connectors(kind="stud"), key=lambda c: c.at[0])[1]
            swung = open is True or open == side
            m.attach(
                part,
                color,
                onto=stud,
                spin=out if swung else 2,
                id=f"{title.lower()}/{side}-door",
            )
    with m.step(f"{title}: plates over the hinges"):
        for side, _, _ in SIDES:
            row = y if side == "left" else y + width - 1
            m.add(
                "3023b",
                color,
                at=(x, row, z + 4),
                rot=1,
                id=f"{title.lower()}/{side}-hinge-plate",
            )
    return z + 5


def example(m):
    """The doors of a 6-wide car, the right one shut and the left one open on its front hinge, the windscreen and the
    hood in front of them."""
    from emmet_dsl import Plate, Tile

    with m.step("Floor"):
        m.fill(Plate, "Black", at=(-3, 0, 0), size=(9, 6))
    with m.step("Hood"):
        m.fill(Plate, "Red", at=(-3, 0, 1), size=(3, 6))
        m.fill(Tile, "Red", at=(-3, 0, 2), size=(3, 6))
    m.use("current_car_doors", x=0, y=0, z=1, width=6, color="Red", open="left")
    with m.step("Windscreen"):
        m.add("3823", "Trans-Clear", at=(0, 1, 1))
