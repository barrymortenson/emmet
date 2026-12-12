# SPDX-License-Identifier: Apache-2.0
"""Printed tile plaque: a small name plaque over a door, a 2 x 4 or 2 x 6 tile on side-stud bricks set into the wall's
course, with brass studs or lamps either side.

m.use("printed_tile_plaque", x, y, z, width=4, trim="studs", color="Tan", board="Black", brass="Pearl Gold",
tile=None, title="Plaque") lays one course of a wall one stud thick along x, its face to -y, at height z: `width`
Bricks 1 x 1 with Stud on 1 Side (87087) from x, their studs out of the face, and the plaque on them, a Tile 2 x
`width` (4 or 6) in `board`, its lower row on the studs, so it covers that course and most of the one above it,
standing a tile's thickness proud of the face. trim dresses its ends, on one more side-stud brick at each end (from
x - 1 to x + width): "studs" (a round plate in `brass` each side, like a plaque's fixing rosettes), "lamps" (two round
plates, `brass` then Trans-Yellow, a small lamp each side), or "none" (no end bricks). tile is a printed tile's part id
to use for the board (a name in gold on black, as a set prints it), else the plain tile. Over a door, z is the door's
top (door_frame's .door_top) or higher, so the plaque stays out of the doorway. Returns the z of the course's top,
z + 3; the wall's next course goes on above as usual, behind the plaque.
"""

from emmet_dsl import Rot

JOB = "sign"
FAMILY = "studs out"
SCALE = ("figure",)
STYLE = ("town", "medieval")

PROVENANCE = """Emmet's own (session E10), written from the method described in LEGO Icons 10350 Tudor Corner modular
building [Review] and the Brickset member review of 10270 Bookshop (docs/techniques/sources.json s006, s022). Not
derived from any model file."""

PARTS = ["87087", "87079", "69729", "6141"]

TILES = {4: "87079", 6: "69729"}


def build(
    m,
    x,
    y,
    z,
    width=4,
    trim="studs",
    color="Tan",
    board="Black",
    brass="Pearl Gold",
    tile=None,
    title="Plaque",
):
    """The side-stud course, the plaque, and its trim; returns the z of the course's top."""
    if width not in TILES:
        raise ValueError(f"printed_tile_plaque: width is 4 or 6, not {width}")
    if trim not in ("studs", "lamps", "none"):
        raise ValueError(
            f'printed_tile_plaque: trim is "studs", "lamps", or "none", not {trim!r}'
        )
    ends = trim != "none"
    cells = range(x - 1, x + width + 1) if ends else range(x, x + width)
    with m.step(f"{title}: side-stud bricks"):
        bricks = {c: m.add("87087", color, at=(c, y, z), rot=3) for c in cells}
    with m.step(f"{title}: plaque"):
        # Stood up with its face to -y, its lower row of anti-studs on the side studs (1.75 plates up the course).
        m.add(
            tile or TILES[width], board, at=(x, y - 0.4, z + 0.5), rot=Rot(x=90, y=90)
        )
        if ends:
            for c in (x - 1, x + width):
                rosette = m.attach("6141", brass, onto=bricks[c].connector("stud 1"))
                if trim == "lamps":
                    # A second round plate on the first's stud, face out to -y like it.
                    lo = rosette.min
                    m.add(
                        "6141",
                        "Trans-Yellow",
                        at=(lo[0], lo[1] - 0.4, lo[2]),
                        rot=Rot(x=90),
                    )
    return z + 3


def example(m):
    """A door with a plaque over it, in a short wall."""
    from emmet_dsl import Brick, Plate

    with m.step("Ground"):
        m.fill(Plate, "Dark Bluish Gray", at=(0, -3, 0), size=(8, 4))
    top = m.use("door_frame", x=0, y=0, z=1, length=8, rows=6, offset=2, color="Tan")
    z = m.use("printed_tile_plaque", x=2, y=0, z=top, title="Plaque")
    with m.step("Wall beside the plaque"):
        m.row(Brick, "Tan", at=(0, 0, top), length=1)
        m.row(Brick, "Tan", at=(7, 0, top), length=1)
    with m.step("Wall over the plaque"):
        m.row(Brick, "Tan", at=(0, 0, z), length=8, sizes=(2, 4))
