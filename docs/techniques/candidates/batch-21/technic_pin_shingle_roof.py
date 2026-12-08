# SPDX-License-Identifier: Apache-2.0
"""Technic pin shingle roof: a stepped gable roof whose faces are Technic bricks with a pin pushed into every hole,
so the pins' round ends cover it like dark scales.

m.use("technic_pin_shingle_roof", x, y, z, length, depth, pattern="solid", seed=1, color="Black",
pin_color="Black", accent="Light Bluish Gray", ridge="Black", title="Roof") roofs the length x depth
rectangle whose front-left corner is (x, y), on the studs at z (a ceiling of plates over the walls, which the
technique doesn't lay). length is even, 4 to 24; depth is even, 4 to 12. It climbs in depth / 2 courses, each a brick
tall and a stud in from the one below on the front and the back: the front and back of each course are Technic bricks
1 x n (their joints staggered course to course), the inside between them plain bricks, and the top course is tiled
along the ridge. Every hole of the front and back bricks takes a Technic pin, half in, half standing out over the
tread below, so from the street the roof is rows of round pin ends. pattern picks the pins: "solid" (all friction
pins in pin_color), "banded" (every other course plain pins in accent), or "speckled" (about one in four plain pins in
accent, chosen by seed). It brings its own steps, a course at a time, and returns the z of the ridge's top.
"""

import random

from emmet_dsl import Brick, Tile
from emmet_dsl.core import in_steps, row_actions

JOB = "roof"
FAMILY = "Technic"
SCALE = ("figure",)
STYLE = ("medieval", "fantasy", "town")

PROVENANCE = """Emmet's own (session E10), written from the method described in 15 Ways to Build a LEGO Roof
(docs/techniques/sources.json s033). Not derived from any model file."""

PARTS = [
    "3700",
    "3701",
    "3894",
    "3702",
    "2730",
    "3895",
    "3703",
    "2780",
    "3673",
    "3004",
    "3010",
    "3009",
    "3008",
    "3003",
    "3001",
    "2456",
    "3007",
    "3069b",
    "63864",
    "2431",
    "6636",
    "4162",
]

TECHNIC = {
    16: "3703",
    12: "3895",
    10: "2730",
    8: "3702",
    6: "3894",
    4: "3701",
    2: "3700",
}
PATTERNS = ("solid", "banded", "speckled")


def _pieces(length, odd):
    """Technic brick lengths for a run, longest first; an odd course starts with a 2 so the joints stagger."""
    out, left = ([2], length - 2) if odd and length > 2 else ([], length)
    for n in sorted(TECHNIC, reverse=True):
        while left >= n:
            out.append(n)
            left -= n
    return out


def build(
    m,
    x,
    y,
    z,
    length,
    depth,
    pattern="solid",
    seed=1,
    color="Black",
    pin_color="Black",
    accent="Light Bluish Gray",
    ridge="Black",
    title="Roof",
):
    """The stepped courses, their pins, and the ridge tiles; returns the z of the ridge's top."""
    if length % 2 or not 4 <= length <= 24:
        raise ValueError(
            f"technic_pin_shingle_roof takes an even length of 4 to 24 studs, not {length}"
        )
    if depth % 2 or not 4 <= depth <= 12:
        raise ValueError(
            f"technic_pin_shingle_roof takes an even depth of 4 to 12 studs, not {depth}"
        )
    if pattern not in PATTERNS:
        raise ValueError(
            f"pattern={pattern!r} isn't a pattern: use {', '.join(PATTERNS)}"
        )
    rng = random.Random(seed)
    courses = depth // 2

    def pin(k):
        """The part and color of a pin in course k."""
        if pattern == "banded" and k % 2:
            return "3673", accent
        if pattern == "speckled" and rng.random() < 0.25:
            return "3673", accent
        return "2780", pin_color

    for k in range(courses):
        zc = z + 3 * k
        front, back = y + k, y + depth - 1 - k
        inside = back - front - 1
        bricks = []
        for row, out in ((front, "-y"), (back, "+y")):
            a = x
            for n in _pieces(length, k % 2):
                bricks.append((a, row, n, out))
                a += n
        placed = []
        actions = [
            (
                1,
                lambda a=a, row=row, n=n, out=out: placed.append(
                    (m.add(TECHNIC[n], color, at=(a, row, zc), rot=1), out)
                ),
            )
            for a, row, n, out in bricks
        ]
        for v in range(0, inside, 2):
            actions += row_actions(
                m, Brick, color, (x, front + 1 + v, zc), length, width=2
            )
        in_steps(m, f"{title}, course {k + 1}", actions)
        pins = []
        for brick, out in placed:
            for hole in brick.holes:
                part, c = pin(k)
                pins.append(
                    (
                        1,
                        lambda hole=hole, part=part, c=c, out=out: m.insert(
                            part, c, hole, out=out
                        ),
                    )
                )
        in_steps(m, f"{title}, course {k + 1} pins", pins)
    top = z + 3 * courses
    with m.step(f"{title}: ridge"):
        m.row(Tile, ridge, at=(x, y + courses - 1, top), length=length)
        m.row(Tile, ridge, at=(x, y + courses, top), length=length)
    return z + 3 * courses + 1


def example(m):
    """A small pin-shingled roof, speckled with gray pins, on a ceiling of plates."""
    from emmet_dsl import Plate

    with m.step("Ceiling"):
        m.fill(Plate, "Light Bluish Gray", at=(0, 0, 0), size=(8, 6))
    m.use(
        "technic_pin_shingle_roof", x=0, y=0, z=1, length=8, depth=6, pattern="speckled"
    )
