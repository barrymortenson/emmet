# SPDX-License-Identifier: Apache-2.0
"""Curved curb corner: the rounded outside corner of a sidewalk where two streets meet, a round-cornered plate under a
round-cornered tile, so the curb sweeps around the corner instead of turning square.

m.use("curved_curb_corner", x, y, z, corner="front-left", paving="Light Bluish Gray", title="Corner") covers a 4 x 4
square from (x, y), z being the road's top: a plate 4 x 4 with a corner round (30565) under a tile 4 x 4 with a corner
round (3477) along the curve and tiles inside it (a 2 x 2, two 1 x 1s, a 1 x 1 corner round,
and a 1 x 1 round where the curve cuts the cell), two plates above the road like a tiled sidewalk, the round
at `corner` ("front-left", "front-right", "back-left", "back-right"; front is -y, left -x), where the two streets
meet. Sidewalks 4 deep run on from its two flat sides. Returns the z of its top.
"""

JOB = "road"
FAMILY = "round parts"
SCALE = ("figure",)
STYLE = ("town",)

PROVENANCE = """Emmet's own (session E4), written from general building knowledge: a sidewalk corner that rounds where
two streets meet, from corner-round plates and tiles, as current City road plates and street corners show it. Not
derived from any model file."""

PARTS = ["30565", "3477", "3068b", "3070b", "25269", "98138"]

# Quarter turns that bring the round corner (back-right at rot 0) to `corner`.
TURNS = {"back-right": 0, "back-left": 1, "front-left": 2, "front-right": 3}
# The tiles inside the curve at rot 0, as (part, (x0, y0, x1, y1) in the square): the curve leaves the front-left open.
# The corner round's own round goes to the curve (back-right at its rot 0); a round 1 x 1 fills the cell the curve cuts.
INSIDE = [
    ("3068b", (0, 0, 2, 2)),
    ("3070b", (2, 0, 3, 1)),
    ("3070b", (0, 2, 1, 3)),
    ("25269", (2, 1, 3, 2)),
    ("98138", (1, 2, 2, 3)),
]


def _turned(box, k):
    """A box in the 4 x 4 square, turned k quarter turns counterclockwise about the square's center."""
    x0, y0, x1, y1 = box
    for _ in range(k):
        x0, y0, x1, y1 = 4 - y1, x0, 4 - y0, x1
    return x0, y0, x1, y1


def build(m, x, y, z, corner="front-left", paving="Light Bluish Gray", title="Corner"):
    """The plate, the curved tile, and the tiles inside it; returns the z of the top."""
    if corner not in TURNS:
        raise ValueError(
            f"curved_curb_corner's corner is one of {', '.join(TURNS)}, not {corner!r}"
        )
    k = TURNS[corner]
    with m.step(title):
        m.add("30565", paving, at=(x, y, z), rot=k)
        m.add("3477", paving, at=(x, y, z + 1), rot=k)
        for part, box in INSIDE:
            x0, y0, _, _ = _turned(box, k)
            # Square tiles turn with the corner, so the corner round's round stays on the curve.
            m.add(part, paving, at=(x + x0, y + y0, z + 1), rot=k)
    return z + 2


def example(m):
    """A street corner on a road plate: a corner rounded to the front-left."""
    from emmet_dsl import Plate

    with m.step("Road"):
        m.fill(Plate, "Dark Bluish Gray", at=(0, 0, 0), size=(8, 8))
    m.use("curved_curb_corner", x=2, y=2, z=1, corner="front-left")
