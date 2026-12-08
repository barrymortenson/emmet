# SPDX-License-Identifier: Apache-2.0
"""Hollow drop chimney: a wide stone chimney with an open shaft down its middle, its face speckled with round stones,
and a snowy cap that lifts off.

m.use("hollow_drop_chimney", x, y, z, rows=5, width=4, depth=4, stones=0.3, seed=1, color="Dark Bluish Gray",
stone="Light Bluish Gray", cap="Dark Bluish Gray", snow="White", title="Chimney") builds, on the studs at height z,
a hollow chimney `width` along x and `depth` along y (3 to 6 each) from (x, y): `rows` courses (2 to 12) of bricks
round an open shaft (width - 2) x (depth - 2) that runs from the top down to z, each course bonded over the one below.
On its four faces, about `stones` (0 to 0.6) of the cells away from the corners are Bricks 1 x 1 with Stud on 1 Side
instead, each with a round plate 1 x 1 in `stone` on its stud, picked by `seed`: a rough stone face. The cap is a
sub-assembly set on the top course, so it lifts off for a look down the shaft: a ring of plates in `cap`, a ring of
plates in `snow` over it with their joints turned the other way, and round plates 1 x 1 in `snow` heaped on about
half its studs (also by `seed`). Returns the z of the cap's top.
"""

import random

from emmet_dsl import Plate
from emmet_dsl.core import in_steps, row_actions

JOB = "chimney"
FAMILY = "round parts"
SCALE = ("figure",)
STYLE = ("town", "fantasy")

PROVENANCE = """Emmet's own (session E10), written from the method described in LEGO Winter Village Collection 10293:
Santa's Visit [Review] (docs/techniques/sources.json s018). Not derived from any model file."""

PARTS = [
    "3005",
    "3004",
    "3622",
    "3010",
    "3009",
    "87087",
    "6141",
    "3024",
    "3023b",
    "3623",
    "3710",
    "3666",
]


def _face_cells(x, y, width, depth):
    """The cells of the walls' faces away from the corners, each with the way its face looks out."""
    cells = [((x + i, y), "-y") for i in range(1, width - 1)]
    cells += [((x + i, y + depth - 1), "+y") for i in range(1, width - 1)]
    cells += [((x, y + j), "-x") for j in range(1, depth - 1)]
    cells += [((x + width - 1, y + j), "+x") for j in range(1, depth - 1)]
    return cells


TURN = {
    "+x": 0,
    "+y": 1,
    "-x": 2,
    "-y": 3,
}  # the quarter turn that puts a side stud out that way


def _cap(m, width, depth, cap, snow, seed):
    """The lift-off cap: two rings of plates, their corners lapped, and heaped snow."""
    rng = random.Random(seed)

    def ring(color, long_x, z):
        """A ring one stud wide round the shaft: the front and back rows whole when long_x, else the sides."""
        acts = []
        if long_x:
            acts += row_actions(m, Plate, color, (0, 0, z), width)
            acts += row_actions(m, Plate, color, (0, depth - 1, z), width)
            acts += row_actions(m, Plate, color, (0, 1, z), depth - 2, axis="y")
            acts += row_actions(m, Plate, color, (width - 1, 1, z), depth - 2, axis="y")
        else:
            acts += row_actions(m, Plate, color, (0, 0, z), depth, axis="y")
            acts += row_actions(m, Plate, color, (width - 1, 0, z), depth, axis="y")
            acts += row_actions(m, Plate, color, (1, 0, z), width - 2)
            acts += row_actions(m, Plate, color, (1, depth - 1, z), width - 2)
        return acts

    in_steps(m, "Cap ring", ring(cap, True, 0))
    in_steps(m, "Snow ring", ring(snow, False, 1))
    spots = [(i, 0) for i in range(width)] + [(i, depth - 1) for i in range(width)]
    spots += [(0, j) for j in range(1, depth - 1)] + [
        (width - 1, j) for j in range(1, depth - 1)
    ]
    heaps = [s for s in spots if rng.random() < 0.5] or spots[:1]
    in_steps(
        m,
        "Snow",
        [(1, lambda s=s: m.add("6141", snow, at=(s[0], s[1], 2))) for s in heaps],
    )


def build(
    m,
    x,
    y,
    z,
    rows=5,
    width=4,
    depth=4,
    stones=0.3,
    seed=1,
    color="Dark Bluish Gray",
    stone="Light Bluish Gray",
    cap="Dark Bluish Gray",
    snow="White",
    title="Chimney",
):
    """The hollow shaft a course at a time, its stones, and the cap; returns the z of the cap's top."""
    if not (3 <= width <= 6 and 3 <= depth <= 6):
        raise ValueError(
            f"hollow_drop_chimney: width and depth are 3 to 6 studs, not {width} x {depth}"
        )
    if not 2 <= rows <= 12:
        raise ValueError(f"hollow_drop_chimney takes 2 to 12 rows, not {rows}")
    if not 0 <= stones <= 0.6:
        raise ValueError(f"hollow_drop_chimney: stones is 0 to 0.6, not {stones}")
    rng = random.Random(seed)
    faces = _face_cells(x, y, width, depth)
    for r in range(rows):
        zc = z + 3 * r
        picked = [(c, f) for c, f in faces if rng.random() < stones]
        with m.step(f"{title}, row {r + 1}"):
            m.wall(
                x,
                y,
                zc,
                width,
                depth=depth,
                color=color,
                openings=[c for c, _ in picked],
                sizes=(1, 2, 3, 4),
            )
        if picked:

            def stone_at(c=None, f=None, zc=zc):
                brick = m.add("87087", color, at=(c[0], c[1], zc), rot=TURN[f])
                m.attach("6141", stone, onto=brick.connector("stud 1"))

            in_steps(
                m,
                f"{title}, row {r + 1}: stones",
                [(2, lambda c=c, f=f: stone_at(c, f)) for c, f in picked],
            )
    top = z + 3 * rows
    sub = m.submodel(
        f"{title}: cap", _cap, width=width, depth=depth, cap=cap, snow=snow, seed=seed
    )
    with m.step(f"{title}: cap"):
        m.place(sub, at=(x, y, top))
    return top + 3


def example(m):
    """A wide hollow chimney, five courses tall, on a plate."""
    with m.step("Base"):
        m.fill(Plate, "Dark Bluish Gray", at=(0, 0, 0), size=(4, 4))
    m.use("hollow_drop_chimney", x=0, y=0, z=1)
