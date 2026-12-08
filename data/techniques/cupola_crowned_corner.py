# SPDX-License-Identifier: Apache-2.0
"""Cupola crowned corner: a city building's corner turned into a round bay that rises past the roofline and ends in
a dome or an open cupola, the look of a grand corner building rather than a castle turret.

m.use("cupola_crowned_corner", x, y, z, length=8, depth=8, rows=4, rise=1, color="Tan", trim="White",
crown="dome", crown_color="Pearl Gold", title="Corner") builds, on the studs at height z, two walls one stud thick
`rows` bricks tall: the front (its face to -y) along x and the left side (its face to -x) along y, their outside
corner at (x, y), `length` and `depth` studs long. The corner itself is a drum of 4 x 4 round bricks centered on that
corner point, so it stands a stud out from both faces, a three-quarter round bay. At the walls' top a 6 x 6 round
plate in `trim` rings the drum and grips the ends of both walls, and a band of plates and tiles in `trim` runs along
both walls from it: the cornice. Over it the drum rises `rise` bricks more (0 to 3), capped by a round plate, and
then the crown in `crown_color`: "dome" a shallow round dome with a cone finial; "cupola" four round posts in a
pinwheel holding a round plate in `trim`, the dome, and the finial over them, an open lantern. length and depth are
5 to 32, rows 1 to 12. Returns the z of the cornice's top.
"""

from emmet_dsl import Brick, Plate, Tile

JOB = "tower"
FAMILY = "round parts"
SCALE = ("figure",)
STYLE = ("town",)

PROVENANCE = """Emmet's own (session E10), written from the method described in Review: 10297 Boutique Hotel and
Review: 11371 Shopping Street (docs/techniques/sources.json s013, s011). Not derived from any model file."""

PARTS = [
    "87081",
    "11213",
    "60474",
    "3062b",
    "3960",
    "4589",
    "3010",
    "3009",
    "3004",
    "3005",
    "3710",
    "3666",
    "2431",
    "3069b",
    "3070b",
]

POSTS = (
    (1, 0),
    (3, 1),
    (2, 3),
    (0, 2),
)  # a pinwheel of studs on a 4 x 4 round plate, from its corner


def build(
    m,
    x,
    y,
    z,
    length=8,
    depth=8,
    rows=4,
    rise=1,
    color="Tan",
    trim="White",
    crown="dome",
    crown_color="Pearl Gold",
    title="Corner",
):
    """The walls, the drum, the cornice, and the crown; returns the z of the cornice's top."""
    if not 5 <= length <= 32 or not 5 <= depth <= 32:
        raise ValueError(
            f"cupola_crowned_corner takes a length and depth of 5 to 32, not {length}, {depth}"
        )
    if not 1 <= rows <= 12 or not 0 <= rise <= 3:
        raise ValueError(
            f"cupola_crowned_corner takes 1 to 12 rows and a rise of 0 to 3, not {rows}, {rise}"
        )
    if crown not in ("dome", "cupola"):
        raise ValueError(
            f"cupola_crowned_corner's crown is 'dome' or 'cupola', not {crown!r}"
        )
    dx, dy = (
        x - 1,
        y - 1,
    )  # the drum's front-left corner: centered on the walls' outside corner
    for k in range(rows):
        zk = z + 3 * k
        first = 2 if k % 2 else None
        with m.step(f"{title}, row {k + 1}"):
            m.add("87081", color, at=(dx, dy, zk))
            m.row(Brick, color, at=(x + 3, y, zk), length=length - 3, first=first)
            m.row(
                Brick, color, at=(x, y + 3, zk), length=depth - 3, axis="y", first=first
            )
    top = z + 3 * rows
    with m.step(f"{title}, cornice"):
        m.add("11213", trim, at=(dx - 1, dy - 1, top))
        if length > 4:
            m.row(Plate, trim, at=(x + 4, y, top), length=length - 4)
        if depth > 4:
            m.row(Plate, trim, at=(x, y + 4, top), length=depth - 4, axis="y")
    with m.step(f"{title}, cornice tiles"):
        if length > 4:
            m.row(Tile, trim, at=(x + 4, y, top + 1), length=length - 4)
        if depth > 4:
            m.row(Tile, trim, at=(x, y + 4, top + 1), length=depth - 4, axis="y")
    zd = top + 1
    with m.step(f"{title}, drum"):
        for k in range(rise):
            m.add("87081", color, at=(dx, dy, zd + 3 * k))
        zd += 3 * rise
        m.add("60474", trim, at=(dx, dy, zd))
    zd += 1
    if crown == "cupola":
        with m.step(f"{title}, cupola posts"):
            for px, py in POSTS:
                m.stack("3062b", crown_color, at=(dx + px, dy + py, zd), count=2)
        zd += 6
    with m.step(f"{title}, dome"):
        if crown == "cupola":
            m.add("60474", trim, at=(dx, dy, zd))
            zd += 1
        m.add("3960", crown_color, at=(dx, dy, zd))
        m.add("4589", crown_color, at=(dx + 1.5, dy + 1.5, zd + 2))
    return top + 1


def example(m):
    """A corner 8 x 8, four bricks tall, with a gold dome, on a plate."""
    with m.step("Base"):
        m.fill(Plate, "Dark Bluish Gray", at=(0, 0, 0), size=(10, 10))
    m.use("cupola_crowned_corner", x=2, y=2, z=1)
