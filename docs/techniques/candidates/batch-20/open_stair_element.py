# SPDX-License-Identifier: Apache-2.0
"""Open stair element: a whole flight in one piece, the open-riser Staircase 7 x 4 x 6, set against a wall to climb a
floor, with an optional row of posts along its open side.

m.use("open_stair_element", x, y, z, toward="+x", rail="posts", side="left", color="Reddish Brown",
rail_color="White", title="Open stair") stands one Staircase 7 x 4 x 6 Open (30134) on the studs at height z, its
footprint 7 studs along the way up and 4 across from (x, y). toward ("+x", "-x", "+y", or "-y") is the way up. It
climbs six steps of 3 plates, each a stud deep, to its top tread 18 plates (6 bricks, a floor) over z; past its top
tread a lip a stud deep, a plate under that, carries the upper floor's plates (lay them on its studs, flush with the
top tread). rail "posts" stands two round bricks 1 x 1 on the edge stud of every step on its open `side` ("left" or
"right", looking up the stair), "spindles" stands one round brick and a cone on each, and "none" leaves it open (put
that side against a wall). It keeps clear the walk up its treads, inside the posts. Returns the z of the top tread,
z + 18.
"""

from emmet_dsl.core import HEADROOM, in_steps

JOB = "stairs"
FAMILY = "game blocks"
SCALE = ("figure",)
STYLE = ("town", "modern")

PROVENANCE = """Emmet's own (session E10), written from the method described in Getting Started: MOC'ing the LEGO
Modular Building Standard and Review: #10255 Assembly Square (docs/techniques/sources.json s008, s009). Not derived
from any model file."""

PARTS = ["30134", "3062b", "59900"]

# The element climbs toward -x at rot=0; the quarter turn that makes it climb each way.
TURN = {"-x": 0, "-y": 1, "+x": 2, "+y": 3}
SIZE = (7, 4)  # its footprint at rot=0: along the climb, across
STEPS = 6


def _world(x, y, k, u, v):
    """The world (x, y) of the point (u, v) of the element's footprint at rot=0, turned k quarter turns."""
    w, d = SIZE
    return {
        0: (x + u, y + v),
        1: (x + d - v, y + u),
        2: (x + w - u, y + d - v),
        3: (x + v, y + w - u),
    }[k]


def _box(x, y, k, u0, v0, u1, v1, z0, z1):
    (a0, b0), (a1, b1) = _world(x, y, k, u0, v0), _world(x, y, k, u1, v1)
    return ((min(a0, a1), min(b0, b1), z0), (max(a0, a1), max(b0, b1), z1))


def build(
    m,
    x,
    y,
    z,
    toward="+x",
    rail="posts",
    side="left",
    color="Reddish Brown",
    rail_color="White",
    title="Open stair",
):
    """The element and its posts; returns the z of the top tread."""
    if toward not in TURN:
        raise ValueError(
            f'open_stair_element: toward is "+x", "-x", "+y", or "-y", not {toward!r}'
        )
    if rail not in ("posts", "spindles", "none"):
        raise ValueError(
            f'open_stair_element: rail is "posts", "spindles", or "none", not {rail!r}'
        )
    if side not in ("left", "right"):
        raise ValueError(f'open_stair_element: side is "left" or "right", not {side!r}')
    k = TURN[toward]
    with m.step(f"{title}: flight"):
        m.add("30134", color, at=(x, y, z), rot=k)
    # At rot=0 the climber faces -x, so their left is -y: the edge studs at v = 0.5, and v = 3.5 on the right.
    v = 0.5 if side == "left" else SIZE[1] - 0.5
    if rail != "none":
        top = "3062b" if rail == "posts" else "59900"

        def post(s):
            u = SIZE[0] - s + 0.5  # the step's middle along the climb
            px, py = _world(x, y, k, u, v)
            m.add("3062b", rail_color, at=(px - 0.5, py - 0.5, z + 3 * s))
            m.add(top, rail_color, at=(px - 0.5, py - 0.5, z + 3 * s + 3))

        in_steps(
            m,
            f"{title}: {rail}",
            [(2, lambda s=s: post(s)) for s in range(1, STEPS + 1)],
        )
    boxes = [
        _box(
            x, y, k, SIZE[0] - s, 1, SIZE[0] - s + 1, 3, z + 3 * s, z + 3 * s + HEADROOM
        )
        for s in range(1, STEPS + 1)
    ]
    m.keep_clear(boxes, f"a figure climbing {title}")
    return z + 3 * STEPS


def example(m):
    """A flight against a low back wall, up to a small upper floor on a pier, its posts on the open side."""
    from emmet_dsl import Brick, Plate

    with m.step("Ground"):
        m.fill(Plate, "Dark Bluish Gray", at=(0, 0, 0), size=(10, 6))
    with m.step("Back wall"):
        m.row(Brick, "Tan", at=(0, 5, 1), length=10, sizes=(2, 4, 6))
    top = m.use("open_stair_element", x=0, y=1, z=1, toward="+x", side="right")
    for r in range(5):
        with m.step(f"Pier, row {r + 1}"):
            m.add("3001", "Tan", at=(8, 1, 1 + 3 * r))
    with m.step("Upper floor"):
        m.add("3020", "Tan", at=(8, 1, 16))
        m.add("3031", "Medium Nougat", at=(6, 1, top - 1))
