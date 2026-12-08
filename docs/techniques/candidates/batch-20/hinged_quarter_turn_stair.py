# SPDX-License-Identifier: Apache-2.0
"""Hinged quarter turn stair: a dog-leg stair, a straight lower flight up to a square landing and an upper flight
turned 45 degrees on a pivot in the landing, so the stair changes direction partway up.

m.use("hinged_quarter_turn_stair", x, y, z, lower=4, upper=4, turn="left", color="Light Bluish Gray",
tread="Dark Bluish Gray", landing="Dark Bluish Gray", title="Stair") builds, on the studs at height z, a lower flight of
`lower` steps (2 to 8) 2 studs wide climbing toward +x from (x, y) (the library's stairs), then a landing 4 x 4 from
(x + lower, y - 1): a pier of bricks under a plate, then a ring of plates round a 2 x 2 jumper in its middle, a step
up from the lower flight's top tread. A round plate 2 x 2 sits on the jumper's stud in the 2 x 2 well the ring leaves,
flush with the ring's tiles, and turns on it: the upper flight of `upper` steps (2 to 8, the library's stairs again)
is built on that round plate as a sub-assembly and set turned 45 degrees to the left (toward +y) or right (toward
-y) of the lower flight, `turn`. tread colors both flights' treads and the landing's tiles. Every rise is 3 plates.
It keeps clear the walk up the lower flight and onto the landing; the turned flight's own walk isn't declared (the
check would judge its turned bricks by the square boxes round them). Returns the z of the upper flight's top tread.
"""

from emmet_dsl import Plate, Rot, Tile, frame
from emmet_dsl.core import HEADROOM, in_steps, row_actions

JOB = "stairs"
FAMILY = "half-stud offsets"
SCALE = ("figure",)
STYLE = ("town",)

PROVENANCE = """Emmet's own (session E10), written from the method described in LEGO Creator Expert review: 10270
Bookshop - The techniques (docs/techniques/sources.json s003). Not derived from any model file."""

PARTS = [
    "3001",
    "3031",
    "3023b",
    "3623",
    "3710",
    "87580",
    "4032a",
    "3069b",
    "2431",
    "3004",
    "3003",
    "3002",
    "3022",
    "3021",
    "3020",
]


def _corner(size, point, rot, target):
    """The footprint corner that puts `point` (from the submodel's corner) on `target`, turned by `rot`."""
    r = frame.rotation(rot.x, rot.y, rot.z)
    scale = (1.0, 1.0, 0.4)  # plates to studs, so the turn works in one unit

    def turn(p):
        q = [p[i] * scale[i] for i in range(3)]
        return [sum(r[i][k] * q[k] for k in range(3)) for i in range(3)]

    corners = [
        turn((a, b, c))
        for a in (0, size[0])
        for b in (0, size[1])
        for c in (0, size[2])
    ]
    low = [min(c[i] for c in corners) for i in range(3)]
    p = turn(point)
    return tuple(target[i] - (p[i] - low[i]) / scale[i] for i in range(3))


def _upper(m, steps, color, tread):
    """The upper flight on its pivot plate: the round plate's center at (1, 1), the flight climbing +x from x = 0."""
    with m.step("Pivot plate"):
        m.add("4032a", tread, at=(0, 0, 0))
    m.use(
        "stairs",
        x=0,
        y=0,
        z=1,
        steps=steps,
        width=2,
        color=color,
        tread_color=tread,
        title="Upper flight",
    )


def build(
    m,
    x,
    y,
    z,
    lower=4,
    upper=4,
    turn="left",
    color="Light Bluish Gray",
    tread="Dark Bluish Gray",
    landing="Dark Bluish Gray",
    title="Stair",
):
    """The lower flight, the landing with its pivot, and the turned upper flight; returns the z of the top tread."""
    if not (2 <= lower <= 8 and 2 <= upper <= 8):
        raise ValueError(
            f"hinged_quarter_turn_stair: lower and upper are 2 to 8 steps, not {lower} and {upper}"
        )
    if turn not in ("left", "right"):
        raise ValueError(
            f'hinged_quarter_turn_stair: turn is "left" or "right", not {turn!r}'
        )
    m.use(
        "stairs",
        x=x,
        y=y,
        z=z,
        steps=lower,
        width=2,
        color=color,
        tread_color=tread,
        title=f"{title}, lower flight",
    )
    lx, ly = x + lower, y - 1  # the landing's corner
    for r in range(lower):
        with m.step(f"{title}, landing pier, row {r + 1}"):
            m.add("3001", color, at=(lx, ly, z + 3 * r), rot=r % 2)
            m.add(
                "3001",
                color,
                at=(lx + 2, ly, z + 3 * r) if r % 2 == 0 else (lx, ly + 2, z + 3 * r),
                rot=r % 2,
            )
    zl = z + 3 * lower
    with m.step(f"{title}, landing plate"):
        m.add("3031", color, at=(lx, ly, zl))
    ring = [
        (1, lambda: m.add("87580", landing, at=(lx + 1, ly + 1, zl + 1))),
    ]
    ring += row_actions(m, Plate, color, (lx, ly, zl + 1), 4)
    ring += row_actions(m, Plate, color, (lx, ly + 3, zl + 1), 4)
    ring += row_actions(m, Plate, color, (lx, ly + 1, zl + 1), 2, axis="y")
    ring += row_actions(m, Plate, color, (lx + 3, ly + 1, zl + 1), 2, axis="y")
    in_steps(m, f"{title}, landing ring", ring)
    tiles = row_actions(m, Tile, landing, (lx, ly, zl + 2), 4)
    tiles += row_actions(m, Tile, landing, (lx, ly + 3, zl + 2), 4)
    tiles += row_actions(m, Tile, landing, (lx, ly + 1, zl + 2), 2, axis="y")
    tiles += row_actions(m, Tile, landing, (lx + 3, ly + 1, zl + 2), 2, axis="y")
    in_steps(m, f"{title}, landing tiles", tiles)
    sub = m.submodel(
        f"{title}: upper flight", _upper, steps=upper, color=color, tread=tread
    )
    lo, hi = sub.box
    size = tuple(hi[i] - lo[i] for i in range(3))
    turned = Rot(z=45 if turn == "left" else -45)
    pivot = (
        1 - lo[0],
        1 - lo[1],
        -lo[2],
    )  # the round plate's center and bottom, from the box's corner
    with m.step(f"{title}, upper flight"):
        m.place(
            sub, at=_corner(size, pivot, turned, (lx + 2, ly + 2, zl + 2)), rot=turned
        )
    boxes = [
        ((x + k, y, z + 3 * (k + 1)), (x + k + 1, y + 2, z + 3 * (k + 1) + HEADROOM))
        for k in range(lower)
    ]
    m.keep_clear(boxes, f"a figure climbing {title}")
    return zl + 3 + 3 * upper


def example(m):
    """A lower flight of four steps, a landing, and an upper flight turned to the left, on a floor."""
    with m.step("Floor"):
        m.fill(Plate, "Dark Bluish Gray", at=(0, -1, 0), size=(8, 4))
    m.use("hinged_quarter_turn_stair", x=0, y=0, z=1)
