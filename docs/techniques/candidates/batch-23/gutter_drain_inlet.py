# SPDX-License-Identifier: Apache-2.0
"""Gutter drain inlet: the curb edge of a brick-built road, a one-stud gutter in a slightly different gray along the
curb with grille tiles set into it at intervals as drain inlets, flush or sunk a plate into the gutter.

m.use("gutter_drain_inlet", x, y, z, length=16, width=4, pavement=2, spacing=8, inlet="recessed", both=False,
road="Dark Bluish Gray", gutter="Dark Gray", grille="Black", curb="Light Bluish Gray", title="Gutter") builds a strip
of road running along x, `length` studs long (4 to 32), from (x, y) with its bottom at z on studs: a layer of plates
under it all, the carriageway `width` studs across (2 to 16) of plates and tiles in `road`, then along its far edge
(and its near edge too when both) a gutter one stud wide of plates and 1 x 2 to 1 x 4 tiles in `gutter`, then a
pavement `pavement` studs wide (1 to 4) of plates standing 2 plates higher than the road, tiled in `curb`. Every
`spacing` studs (4 to 16) along each gutter, starting halfway into the first spacing, a 1 x 2 grille tile in `grille`
is a drain inlet: "flush" lays it level with the gutter tiles; "recessed" leaves the gutter's plate out under it so
the grille sits a plate down, framed by the road, the gutter, and the curb. The road keeps clear the space a figure or
a car needs above the carriageway. Returns the z of the road's surface.
"""

from emmet_dsl import Plate
from emmet_dsl.core import in_steps

JOB = "road"
FAMILY = "tiles"
SCALE = ("figure",)
STYLE = ("town", "modern")

PROVENANCE = """Emmet's own (session E10), written from the method described in Building curved roads with LEGO
bricks, LEGO City review and MOCs: 60304 Road Plates, and MILS Part 3: Brickcan Presentation
(docs/techniques/sources.json s064, s067, s069). Not derived from any model file."""

PARTS = ["2412b", "3069b", "2431", "4162", "3460", "3710", "3023b", "3034"]

HEADROOM = (
    15  # plates of clear space over the road: a figure with a hat and a brick to spare
)
TILE = {8: "4162", 6: "6636", 4: "2431", 3: "63864", 2: "3069b", 1: "3070b"}
PLATE = {8: "3460", 6: "3666", 4: "3710", 3: "3623", 2: "3023b", 1: "3024"}


def _runs(start, end, sizes=(8, 6, 4, 3, 2, 1)):
    """(position, length) pieces covering start to end, longest first."""
    out, at = [], start
    while at < end:
        n = next(s for s in sizes if s <= end - at)
        out.append((at, n))
        at += n
    return out


def build(
    m,
    x,
    y,
    z,
    length=16,
    width=4,
    pavement=2,
    spacing=8,
    inlet="recessed",
    both=False,
    road="Dark Bluish Gray",
    gutter="Dark Gray",
    grille="Black",
    curb="Light Bluish Gray",
    title="Gutter",
):
    """The base, the road, the gutters with their inlets, then the pavements; returns the road's surface z."""
    if not 4 <= length <= 32 or not 2 <= width <= 16:
        raise ValueError(
            f"gutter_drain_inlet takes a length of 4 to 32 and a width of 2 to 16, not {length}, {width}"
        )
    if not 1 <= pavement <= 4 or not 4 <= spacing <= 16:
        raise ValueError(
            "gutter_drain_inlet takes a pavement 1 to 4 wide and inlets 4 to 16 studs apart"
        )
    if inlet not in ("flush", "recessed"):
        raise ValueError(
            f'gutter_drain_inlet: inlet is "flush" or "recessed", not {inlet!r}'
        )
    near = pavement + 1 if both else 0  # the road's first row, from y
    span = near + width + 1 + pavement
    road_rows = range(y + near, y + near + width)
    gutters = [y + near + width] + ([y + near - 1] if both else [])
    inlets = [i for i in range(spacing // 2 - 1, length - 1, spacing)]

    base = []
    for j in range(0, span, 2):
        for i in range(0, length, 8):
            size = (min(8, length - i), min(2, span - j))
            base.append(
                (
                    1,
                    lambda at=(x + i, y + j, z), size=size: m.fill(
                        Plate, road, at=at, size=size
                    ),
                )
            )
    in_steps(m, f"{title}: base", base)

    surface = []
    for row in road_rows:
        for at, n in _runs(0, length):
            surface.append(
                (
                    1,
                    lambda at=(x + at, row, z + 1), p=PLATE[n]: m.add(
                        p, road, at=at, rot=1
                    ),
                )
            )
            surface.append(
                (
                    1,
                    lambda at=(x + at, row, z + 2), p=TILE[n]: m.add(
                        p, road, at=at, rot=1
                    ),
                )
            )
    in_steps(m, f"{title}: carriageway", surface)

    drains = []
    for row in gutters:
        holes = set()
        for i in inlets:
            holes.update((i, i + 1))
        cells = [i for i in range(length) if inlet == "flush" or i not in holes]
        # Plates under the gutter, broken at recessed inlets.
        k = 0
        while k < len(cells):
            j = k
            while j + 1 < len(cells) and cells[j + 1] == cells[j] + 1:
                j += 1
            for at, n in _runs(cells[k], cells[j] + 1):
                drains.append(
                    (
                        1,
                        lambda at=(x + at, row, z + 1), p=PLATE[n]: m.add(
                            p, gutter, at=at, rot=1
                        ),
                    )
                )
            k = j + 1
        # Tiles along the gutter, with a grille at each inlet.
        open_cells = [i for i in range(length) if i not in holes]
        k = 0
        while k < len(open_cells):
            j = k
            while j + 1 < len(open_cells) and open_cells[j + 1] == open_cells[j] + 1:
                j += 1
            for at, n in _runs(open_cells[k], open_cells[j] + 1, (4, 3, 2, 1)):
                drains.append(
                    (
                        1,
                        lambda at=(x + at, row, z + 2), p=TILE[n]: m.add(
                            p, gutter, at=at, rot=1
                        ),
                    )
                )
            k = j + 1
        for i in inlets:
            level = z + 2 if inlet == "flush" else z + 1
            drains.append(
                (1, lambda at=(x + i, row, level): m.add("2412b", grille, at=at, rot=1))
            )
    in_steps(m, f"{title}: gutter and drains", drains)

    walks = []
    sides = [(y + near + width + 1)] + ([y] if both else [])
    for side in sides:
        for level in (1, 2, 3):
            for j in range(0, pavement, 2):
                d = min(2, pavement - j)
                for i in range(0, length, 8):
                    size = (min(8, length - i), d)
                    walks.append(
                        (
                            1,
                            lambda at=(x + i, side + j, z + level), size=size: m.fill(
                                Plate, curb, at=at, size=size
                            ),
                        )
                    )
        for j in range(pavement):
            for at, n in _runs(0, length):
                walks.append(
                    (
                        1,
                        lambda at=(x + at, side + j, z + 4), p=TILE[n]: m.add(
                            p, curb, at=at, rot=1
                        ),
                    )
                )
    in_steps(m, f"{title}: pavement", walks)
    m.keep_clear(
        ((x, y + near, z + 4), (x + length, y + near + width, z + 3 + HEADROOM)),
        "a figure or a car on the road",
    )
    return z + 3


def example(m):
    """A strip of road with a recessed drain in its gutter."""
    m.use("gutter_drain_inlet", x=0, y=0, z=0, length=12, width=4, spacing=6)
