# SPDX-License-Identifier: Apache-2.0
"""Staggered curved slope roof: a softly wavy roof of curved slopes in courses, each course set half a piece over
from the one below so no joint runs straight up the roof, on two hinged panels.

m.use("staggered_curved_slope_roof", x, y, z, length, depth, pattern="mottled", color="Dark Bluish Gray",
slope="Dark Bluish Gray", accent="Sand Blue", seed=1, clip_color="Black", title="Roof") roofs the length x depth
rectangle whose front-left corner is (x, y), on walls whose top is at z (length 4 or more, depth 8 or more), on
plate_shingle_roof's frame: clips on the front and back walls' top course, and two panels built flat and turned up
about their handle plates until they meet at the ridge. Each panel is a base of `color` plates covered in courses
two studs deep up the slope, each a row of plates 2 deep (a curve holds only by its back studs, so the plates tie the
panel) and on them a row of Slope Brick Curved 2 x 2 x 0.667 with its low edge toward the eave; every
other course starts with a Slope Brick Curved 2 x 1, so its joints fall at the middle of the pieces below and the
curves ripple across the roof like a zinc or slate roof in Paris. An odd stud at a course's end is a 2 x 1 too, and an
odd row at the top is a row of tiles. pattern colors the slopes: "plain" (all `slope`), "bands" (courses of `slope`
and `accent` in turn), or "mottled" (each piece `slope` or, one in four, `accent`, picked by seed). It brings its own
steps: the clips, then each panel built apart, a course a step; and returns the z of the ridge's top.
"""

import random

from emmet_dsl import Plate, Tile
from emmet_dsl.core import in_steps, row_actions
from emmet_dsl.techniques.plate_shingle_roof import _base, _gable

JOB = "roof"
FAMILY = "curved slopes"
SCALE = ("figure",)
STYLE = ("town",)

PROVENANCE = """Emmet's own (session E10), written from the method described in LEGO shingles & roofing techniques
(docs/techniques/sources.json s034). Not derived from any model file."""

PARTS = [
    "4081b",
    "2540",
    "15068",
    "11477",
    "3024",
    "3023b",
    "3022",
    "3021",
    "3020",
    "3795",
    "3034",
    "3832",
    "3623",
    "3710",
    "3666",
    "3460",
    "4477",
    "3070b",
    "3069b",
    "63864",
    "2431",
]

PATTERNS = ("plain", "bands", "mottled")


def _course(length, odd):
    """A course's pieces as (x, width): 2-wide curves, starting with a 2 x 1 on odd courses, and a 2 x 1 for an odd
    stud at the end."""
    out, cx = [], 0
    if odd:
        out.append((0, 1))
        cx = 1
    while cx + 2 <= length:
        out.append((cx, 2))
        cx += 2
    if cx < length:
        out.append((cx, 1))
    return out


def _panel(m, length, rows, side, color, slope, accent, pattern, seed):
    """A panel lying flat: the base, the courses of curved slopes from the eave up (the first ties the base
    together), and a row of tiles at the top when the rows are odd."""
    rng = random.Random(f"{seed}/{side}")
    _base(m, length, rows, color)
    for k, cy in enumerate(range(0, rows - 1, 2)):
        # A curve holds only by its back row of studs, so each course lies on a row of plates 2 deep that ties the
        # base together (the first spans the hinge row and the base's columns).
        in_steps(
            m,
            f"Course {k + 1}: plates",
            row_actions(m, Plate, color, (0, cy, 1), length, axis="x", width=2),
        )
        actions = []
        for cx, w in _course(length, k % 2):
            if pattern == "plain":
                c = slope
            elif pattern == "bands":
                c = accent if k % 2 else slope
            else:
                c = accent if rng.random() < 1 / 4 else slope
            part = "15068" if w == 2 else "11477"
            actions.append(
                (
                    1,
                    lambda part=part, c=c, cx=cx, cy=cy: m.add(
                        part, c, at=(cx, cy, 2), rot=1
                    ),
                )
            )
        in_steps(m, f"Course {k + 1}", actions)
    if rows % 2:
        in_steps(m, "Top tiles", row_actions(m, Tile, color, (0, rows - 1, 1), length))


def build(
    m,
    x,
    y,
    z,
    length,
    depth,
    pattern="mottled",
    color="Dark Bluish Gray",
    slope="Dark Bluish Gray",
    accent="Sand Blue",
    seed=1,
    clip_color="Black",
    title="Roof",
):
    """The clips and the two panels of staggered curves; returns the z of the ridge's top."""
    if pattern not in PATTERNS:
        raise ValueError(
            f"pattern={pattern!r} isn't a pattern: use {', '.join(PATTERNS)}"
        )
    # The front panel's top edge: a row of tiles (an odd row count), or the high end of a course of curves.
    return _gable(
        m,
        x,
        y,
        z,
        length,
        depth,
        _panel,
        lambda rows: 10 if rows % 2 else 26,
        clip_color,
        title,
        color=color,
        slope=slope,
        accent=accent,
        pattern=pattern,
        seed=seed,
    )


def example(m):
    """A wavy slate roof on four walls, 8 x 10 and two bricks tall."""
    for row in range(2):
        for side in ("back", "sides", "front"):
            with m.step(f"Walls, row {row + 1}: {side}"):
                m.wall(0, 0, 3 * row, length=8, depth=10, sides=side, color="Tan")
    m.use("staggered_curved_slope_roof", x=0, y=0, z=6, length=8, depth=10)
