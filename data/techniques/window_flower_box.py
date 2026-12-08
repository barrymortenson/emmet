# SPDX-License-Identifier: Apache-2.0
"""Window flower box: a planter hung under a window on brackets, the brackets' plates on the wall's side studs and
their uprights turned out as a shelf a stud from the wall, a brick box on the shelf, and flowers in it.

m.use("window_flower_box", x, y, z, length=4, box="Reddish Brown", flowers=("Red", "Yellow", "Bright Pink"),
leaves="Bright Green", wall="White", title="Flower box") lays, in a wall 1 stud thick along x facing front (-y), a
course of bricks with studs on the side `length` studs long (even, 2 or more) from (x, y, z) and hangs a 1 x 2 - 1 x 2
Up bracket (99780) on each pair of its side studs, turned so its upright stands out from the wall as a shelf, studs
up; tiles in `wall` cover the brackets' plates. On the shelf goes a 1 x `length` brick in `box`, and on its studs
round flower plates (33291) in turn in `flowers`, with a round 1 x 1 tile in `leaves` between. The window goes on the
wall above. Returns the z of the course's top.
"""

JOB = "plant"
FAMILY = "bars and clips"
SCALE = ("figure",)
STYLE = ("town",)

PROVENANCE = """Emmet's own (session E4), written from general building knowledge: a flower box hung under a window on
brackets turned out from studs on the side, as current modular buildings dress their windows. Not derived from any
model file."""

PARTS = ["30414", "11211", "99780", "3069b", "3010", "3009", "3004", "33291", "98138"]

BRICKS = {4: "30414", 2: "11211"}
BOXES = {2: "3004", 4: "3010", 6: "3009"}


def build(
    m,
    x,
    y,
    z,
    length=4,
    box="Reddish Brown",
    flowers=("Red", "Yellow", "Bright Pink"),
    leaves="Bright Green",
    wall="White",
    title="Flower box",
):
    """The side-stud course, the brackets, the box, and the flowers; returns the z of the course's top."""
    if not flowers:
        raise ValueError("window_flower_box needs at least one flower color")
    if length not in BOXES:
        raise ValueError(
            f"window_flower_box takes a length of 2, 4, or 6, not {length}"
        )
    with m.step(f"{title}: course"):
        studs, a = [], 0
        for n in (4,) * (length // 4) + ((2,) if length % 4 else ()):
            studs += m.add(BRICKS[n], wall, at=(x + a, y, z), rot=3).connectors(
                kind="stud", facing="-y"
            )
            a += n
        studs.sort(key=lambda c: c.at[0])
    with m.step(f"{title}: brackets"):
        shelf = []
        for i in range(0, length, 2):
            # Anti-stud 1 on the right-hand stud turns the bracket's upright up, out from the wall as a shelf.
            b = m.attach(
                "99780",
                wall,
                onto=[studs[i + 1], studs[i]],
                using=["anti-stud 1", "anti-stud 2"],
            )
            m.attach("3069b", wall, onto=b.connectors(kind="stud", facing="-y"))
            shelf += b.connectors(kind="stud", facing="+z")
    with m.step(f"{title}: box"):
        shelf.sort(key=lambda c: c.at[0])
        planter = m.attach(BOXES[length], box, onto=shelf)
    with m.step(f"{title}: flowers"):
        tops = sorted(
            planter.connectors(kind="stud", facing="+z"), key=lambda c: c.at[0]
        )
        for i, s in enumerate(tops):
            if i % 2 == 0:
                m.attach("33291", flowers[(i // 2) % len(flowers)], onto=s)
            else:
                m.attach("98138", leaves, onto=s)
    return z + 3


def example(m):
    """A flower box under where a window goes, on a wall 4 long."""
    from emmet_dsl import Brick, Plate

    with m.step("Wall"):
        m.fill(Plate, "Dark Bluish Gray", at=(0, 0, 0), size=(4, 3))
        m.row(Brick, "White", at=(0, 2, 1), length=4, axis="x")
    m.use("window_flower_box", x=0, y=2, z=4)
