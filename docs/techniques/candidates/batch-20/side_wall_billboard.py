# SPDX-License-Identifier: Apache-2.0
"""Side wall billboard: a painted advert high on a blank side wall, big 6 x 6 tiles butted together on side-stud bricks
set into the wall.

m.use("side_wall_billboard", x, y, z, length=14, offset=1, panels=2, scheme="split", color="Dark Red", board="White",
accent="Yellow", title="Billboard") builds six bricks of a wall one stud thick along x, its face to -y, `length` studs
long from (x, y) at height z, with a billboard on its face `offset` studs in from x: three courses of side-stud bricks
(Bricks 1 x 4 and 1 x 2 with studs on one side) under the billboard, two plate courses between each, so their studs
stand 5 plates (2 studs) apart, the pitch of a tile's underside, then two more plate courses and a plain brick course on
top. `panels` Tiles 6 x 6 (1 or 2) go on those studs side by side, 6 studs tall from half a plate over z. scheme colors
the tiles: "solid" (all `board`), "split" (the left `board`, the right `accent`, a two-part advert), or "framed" (the
tiles in `board`, the wall's side-stud bricks either side of them carrying 1 x 1 round plates in `accent` as lamps along
its edges, so `offset` and the wall past the billboard are 1 or more). length is at least offset + 6 × panels. Returns
the z of the section's top, z + 18, for the wall to go on above.
"""

from emmet_dsl import Brick, Plate
from emmet_dsl.core import in_steps, row_actions

JOB = "sign"
FAMILY = "studs out"
SCALE = ("figure",)
STYLE = ("town", "modern")

PROVENANCE = """Emmet's own (session E10), written from the method described in Review: 10278 Police Station
(docs/techniques/sources.json s001). Not derived from any model file."""

PARTS = [
    "30414",
    "11211",
    "87087",
    "10202",
    "6141",
    "3005",
    "3004",
    "3622",
    "3010",
    "3009",
    "3008",
    "3024",
    "3023b",
    "3623",
    "3710",
    "3666",
    "3460",
]

# The section's courses, bottom up: "studs" (side-stud bricks under the billboard), "plate", "brick".
COURSES = [
    "studs",
    "plate",
    "plate",
    "studs",
    "plate",
    "plate",
    "studs",
    "plate",
    "plate",
    "brick",
]
SIZES = (1, 2, 3, 4, 6, 8)  # the wall's piece lengths, common in every wall color
HEIGHT = {"studs": 3, "plate": 1, "brick": 3}


def build(
    m,
    x,
    y,
    z,
    length=14,
    offset=1,
    panels=2,
    scheme="split",
    color="Dark Red",
    board="White",
    accent="Yellow",
    title="Billboard",
):
    """The wall section and its tiles; returns the z of its top."""
    if panels not in (1, 2):
        raise ValueError(f"side_wall_billboard takes 1 or 2 panels, not {panels}")
    if scheme not in ("solid", "split", "framed"):
        raise ValueError(
            f'side_wall_billboard: scheme is "solid", "split", or "framed", not {scheme!r}'
        )
    width = 6 * panels
    rest = length - offset - width
    if offset < 0 or rest < 0:
        raise ValueError(
            f"side_wall_billboard needs length >= offset + {width}, not length {length} and offset {offset}"
        )
    if scheme == "framed" and (offset < 1 or rest < 1):
        raise ValueError(
            "side_wall_billboard's framed scheme needs a stud of wall either side of the billboard"
        )
    lamps = scheme == "framed"
    b0, b1 = x + offset, x + offset + width  # the billboard's span along x
    zc = z
    studs = []  # the side studs under the billboard, a course's row at a time
    lamp_studs = []
    for k, kind in enumerate(COURSES):
        actions = []
        if kind == "plate":
            # Each plate course starts on a different stud, so its joints fall away from the ones under it.
            first = 1 + k % 3
            actions += _bonded(m, Plate, color, (x, y, zc), length, first)
        elif kind == "brick":
            actions += _bonded(m, Brick, color, (x, y, zc), length, 2)
        else:
            row = []
            side = [(x, b0), (b1, x + length)]
            for a, b in side:
                if b - a <= 0:
                    continue
                if lamps:
                    # The stud next to the billboard is a side-stud brick for a lamp.
                    near = b - 1 if a == x else a
                    actions.append(
                        (
                            1,
                            lambda near=near, zc=zc: lamp_studs.append(
                                m.add("87087", color, at=(near, y, zc), rot=3)
                            ),
                        )
                    )
                    a, b = (a, b - 1) if a == x else (a + 1, b)
                if b > a:
                    actions += row_actions(
                        m, Brick, color, (a, y, zc), b - a, sizes=SIZES
                    )
            c = b0
            while c < b1:
                part, n = ("30414", 4) if b1 - c >= 4 else ("11211", 2)
                actions.append(
                    (
                        1,
                        lambda c=c, zc=zc, part=part: row.append(
                            m.add(part, color, at=(c, y, zc), rot=3)
                        ),
                    )
                )
                c += n
            studs.append(row)
        in_steps(m, f"{title}, course {k + 1}", actions)
        zc += HEIGHT[kind]
    with m.step(f"{title}: panels"):
        for p in range(panels):
            shade = accent if scheme == "split" and p == 1 else board
            span = (b0 + 6 * p, b0 + 6 * p + 6)
            onto = [
                s
                for row in studs
                for brick in row
                for s in brick.connectors(kind="stud", facing="-y")
                if span[0] <= s.at[0] <= span[1]
            ]
            m.attach("10202", shade, onto=onto)
    if lamps:
        with m.step(f"{title}: lamps"):
            for brick in lamp_studs:
                m.attach("6141", accent, onto=brick.connector("stud 1"))
    return z + sum(HEIGHT[k] for k in COURSES)


def _bonded(m, kind, color, at, length, first):
    """A course `length` studs along x whose first piece is `first` long, as in_steps actions."""
    x, y, z = at
    if first >= length:
        return row_actions(m, kind, color, at, length, sizes=SIZES)
    return row_actions(m, kind, color, at, first, sizes=SIZES) + row_actions(
        m, kind, color, (x + first, y, z), length - first, sizes=SIZES
    )


def example(m):
    """A blank side wall with a two-panel billboard high on it."""
    from emmet_dsl import Brick

    for r in range(3):
        with m.step(f"Wall, row {r + 1}"):
            m.row(
                Brick,
                "Dark Red",
                at=(0, 0, 3 * r),
                length=14,
                first=None if r % 2 == 0 else 2,
                sizes=(2, 4, 6, 8),
            )
    top = m.use("side_wall_billboard", x=0, y=0, z=9)
    with m.step("Wall, top row"):
        m.row(Brick, "Dark Red", at=(0, 0, top), length=14, sizes=(2, 4, 6, 8))
