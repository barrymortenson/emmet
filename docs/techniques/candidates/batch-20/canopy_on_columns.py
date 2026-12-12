# SPDX-License-Identifier: Apache-2.0
"""Canopy on columns: a big flat forecourt canopy, as over a filling station's pumps, held up on round columns along
its open edge and tied back into the building's wall, with a deep smooth fascia in the building's colors.

m.use("canopy_on_columns", x, y, z, length=12, depth=6, height=6, spacing=8, fascia=1, scheme="band", color="White",
columns="White", trim="Red", accent="White", title="Forecourt canopy") covers the rectangle `length` studs along x by
`depth` out from a building's front wall: the wall runs along x at cells y to y + 1, its face to -y, and stands at
least `height` bricks over z there, so the canopy's back row lies on its top course and ties into it (the wall goes on
above on that row's studs). Columns of round bricks 2 x 2 stand on the studs at height z along the front edge, one at
each end and one every `spacing` studs (5 or more, so 3 studs stay clear between them; a short last bay drops a
column), `height` bricks tall (5 to 12; 6 clears a 1 x 4 x 6 door beside it). On them goes a deck of plates, and
round its front and ends a fascia `fascia` courses (1 or 2) of bricks with studs on the side, their faces tiled:
scheme "band" (every tile in `trim`), "blocks" (`trim` and `accent` tiles in turn along it), or "stripe" (each course
its own color, `trim` under `accent`; with 2 courses). Tiles cover its top and the roof inside the fascia. length
and depth are even, length 6 to 24 and depth 4 to 10. It keeps clear the gaps between the columns. Returns the z of
its top, with .underside (the deck's bottom) and .columns (each column's (x, y)).
"""

from emmet_dsl import Plate, Tile
from emmet_dsl.core import fit, in_steps, row_actions

JOB = "awning"
FAMILY = "studs out"
SCALE = ("figure",)
STYLE = ("town", "modern")

PROVENANCE = """Emmet's own (session E10), written from the method described in Review: #10264 Corner Garage
(docs/techniques/sources.json s028). Not derived from any model file."""

PARTS = [
    "3941",
    "30414",
    "11211",
    "2431",
    "3069b",
    "3710",
    "3666",
    "3460",
    "60479",
    "3020",
    "3034",
    "3832",
    "2445",
    "3795",
    "3022",
    "3021",
    "3023b",
    "3623",
    "3070b",
    "87079",
    "3068b",
    "6636",
    "4162",
]

TURN = {
    "-y": 3,
    "-x": 2,
    "+x": 0,
}  # the quarter turn that puts a side-stud brick's studs out that way


def _columns(x, length, spacing):
    """The x of each column along the front: each end, and every `spacing` between, no bay under 3 studs clear."""
    xs = list(range(x, x + length - 2, spacing)) + [x + length - 2]
    while len(xs) > 2 and xs[-1] - xs[-2] < 5:
        xs.pop(-2)
    return xs


def _run(start, n):
    """A side-stud run n studs long (even) from start, as (offset, part, length): 1 x 4s, then a 1 x 2."""
    out, a = [], 0
    while a < n:
        part, k = ("30414", 4) if n - a >= 4 else ("11211", 2)
        out.append((start + a, part, k))
        a += k
    return out


def build(
    m,
    x,
    y,
    z,
    length=12,
    depth=6,
    height=6,
    spacing=8,
    fascia=1,
    scheme="band",
    color="White",
    columns="White",
    trim="Red",
    accent="White",
    title="Forecourt canopy",
):
    """Columns, deck, fascia, and roof; returns the z of its top."""
    if length % 2 or depth % 2 or not (6 <= length <= 24 and 4 <= depth <= 10):
        raise ValueError(
            f"canopy_on_columns: length is even, 6 to 24, and depth even, 4 to 10, not {length} x {depth}"
        )
    if not 5 <= height <= 12:
        raise ValueError(
            f"canopy_on_columns: height is 5 to 12 bricks (under 5 a figure can't walk under it), not {height}"
        )
    if spacing < 5:
        raise ValueError(
            f"canopy_on_columns: spacing is 5 or more (3 studs clear between columns), not {spacing}"
        )
    if fascia not in (1, 2):
        raise ValueError(f"canopy_on_columns: fascia is 1 or 2 courses, not {fascia}")
    if scheme not in ("band", "blocks", "stripe"):
        raise ValueError(
            f'canopy_on_columns: scheme is "band", "blocks", or "stripe", not {scheme!r}'
        )
    if scheme == "stripe" and fascia != 2:
        raise ValueError("canopy_on_columns: the stripe scheme takes fascia=2")
    front = y - depth  # the front row's y
    xs = _columns(x, length, spacing)
    for r in range(height):
        with m.step(f"{title}: columns, row {r + 1}"):
            for cx in xs:
                m.add("3941", columns, at=(cx, front, z + 3 * r))
    deck = z + 3 * height
    with m.step(f"{title}: deck"):
        m.fill(Plate, color, at=(x, front, deck), size=(length, depth + 1))
    # The fascia: the front run between the ends, studs to -y; each end's run from the front corner to the wall.
    runs = [("-y", (c, front), part, k) for c, part, k in _run(x + 1, length - 2)]
    for side, cx in (("-x", x), ("+x", x + length - 1)):
        runs += [(side, (cx, c), part, k) for c, part, k in _run(front, depth)]
    count = 0
    for course in range(fascia):
        zc = deck + 1 + 3 * course
        bricks = []

        def lay(side, cell, part, k, zc=zc, bricks=bricks):
            # A side-stud brick's long side runs along y at rot=0, its studs to +x; turned, its studs face `side`.
            brick = m.add(part, color, at=(cell[0], cell[1], zc), rot=TURN[side])
            bricks.append((side, brick, k))

        in_steps(
            m,
            f"{title}: fascia, course {course + 1}",
            [(1, lambda r=r: lay(*r)) for r in runs],
        )
        tiles = []
        for side, brick, k in bricks:
            if scheme == "band":
                tint = trim
            elif scheme == "stripe":
                tint = trim if course == 0 else accent
            else:
                tint = trim if count % 2 == 0 else accent
                count += 1
            studs = brick.connectors(kind="stud", facing=side)
            tiles.append(
                (
                    1,
                    lambda studs=studs, k=k, tint=tint: m.attach(
                        "2431" if k == 4 else "3069b", tint, onto=studs
                    ),
                )
            )
        in_steps(m, f"{title}: fascia tiles, course {course + 1}", tiles)
    top = deck + 1 + 3 * fascia
    cap = row_actions(m, Tile, color, (x, front, top), length)
    cap += row_actions(m, Tile, color, (x, front + 1, top), depth - 1, axis="y")
    cap += row_actions(
        m, Tile, color, (x + length - 1, front + 1, top), depth - 1, axis="y"
    )
    in_steps(m, f"{title}: fascia top", cap)
    roof = []
    for ry in range(front + 1, y):
        roof += row_actions(m, Tile, color, (x + 1, ry, deck + 1), length - 2)
    in_steps(m, f"{title}: roof", roof)
    for a, b in zip(xs, xs[1:]):
        m.keep_clear(
            ((a + 2, front, z + 1), (b, front + 2, deck)),
            f"a figure walking between the columns of {title}",
        )
    return fit(top + 1, underside=deck, columns=[(cx, front) for cx in xs])


def example(m):
    """A forecourt canopy on the front of a small building, with a red band fascia."""
    from emmet_dsl import Brick

    with m.step("Forecourt"):
        m.fill(Plate, "Light Bluish Gray", at=(0, -6, 0), size=(12, 8))
    for r in range(6):
        with m.step(f"Wall, row {r + 1}"):
            m.row(
                Brick,
                "White",
                at=(0, 0, 1 + 3 * r),
                length=12,
                first=None if r % 2 == 0 else 2,
                sizes=(2, 4, 6),
            )
    top = m.use("canopy_on_columns", x=0, y=0, z=1)
    with m.step("Wall over the canopy"):
        m.row(Brick, "White", at=(0, 0, top.underside + 1), length=12, sizes=(2, 4, 6))
