# SPDX-License-Identifier: Apache-2.0
"""Cone tessellated roof: a fish-scale roof of 1 x 1 cones in staggered rows, on two hinged panels.

m.use("cone_tessellated_roof", x, y, z, length, depth, pattern="mixed", color="Reddish Brown", cone="Red",
accent="Dark Bluish Gray", seed=1, clip_color="Black", title="Roof") roofs the length x depth rectangle whose
front-left corner is (x, y), on walls whose top is at z (length 4 or more, depth 8 or more), on plate_shingle_roof's
frame: clips on the front and back walls' top course, and two panels built flat and turned up about their handle
plates until they meet at the ridge. Each panel is a base of `color` plates, tiles along its eave, up its gable edges,
and at its top row, and between them rows of Cone 1 x 1 up the slope: every other row stands on a row of jumper plates
under a plate set half a stud over, so its cones sit between the cones of the rows below and above and their round
bases nest like scales. pattern colors the cones: "plain" (all `cone`), "bands" (rows of `cone` and `accent` in
turn), or "mixed" (each cone `cone` or, one in three, `accent`, picked by seed). It brings its own steps: the clips,
then each panel built apart, a row of cones a step; and returns the z of the ridge's top.
"""

import random

from emmet_dsl import Plate, Tile
from emmet_dsl.core import in_steps, row_actions
from emmet_dsl.techniques.plate_shingle_roof import _base, _gable

JOB = "roof"
FAMILY = "round parts"
SCALE = ("figure",)
STYLE = ("fantasy", "medieval")

PROVENANCE = """Emmet's own (session E10), written from the method described in 15 Ways to Build a LEGO Roof and LEGO
shingles & roofing techniques (docs/techniques/sources.json s033, s034). Not derived from any model file."""

PARTS = [
    "4081b",
    "2540",
    "4589",
    "15573",
    "3024",
    "3023b",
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

PATTERNS = ("plain", "bands", "mixed")


def _panel(m, length, rows, side, color, cone, accent, pattern, seed):
    """A panel lying flat: the base, eave tiles across its first two rows (they tie the base together), tiles up the
    gable edges, the cone rows, and a row of tiles at the top."""
    rng = random.Random(f"{seed}/{side}")
    inner = length - 2

    def pick(row):
        if pattern == "plain":
            return cone
        if pattern == "bands":
            return accent if row % 2 else cone
        return accent if rng.random() < 1 / 3 else cone

    _base(m, length, rows, color)
    in_steps(
        m,
        "Eave tiles",
        [
            (1, lambda ex=ex: m.add("3069b", color, at=(ex, 0, 1)))
            for ex in range(length)
        ],
    )
    in_steps(
        m,
        "Gable edges",
        [
            a
            for ex in (0, length - 1)
            for a in row_actions(m, Tile, color, (ex, 2, 1), rows - 2, axis="y")
        ],
    )
    for k, ry in enumerate(range(2, rows - 1)):
        if k % 2 == 0:
            actions = [
                (1, lambda cx=cx, c=pick(k): m.add("4589", c, at=(1 + cx, ry, 1)))
                for cx in range(inner)
            ]
            in_steps(m, f"Cones, row {k + 1}", actions)
            continue
        # The offset row: jumpers, a plate half a stud over on their center studs, and cones on the plate.
        jumpers = inner // 2
        bed = [
            (1, lambda j=j, ry=ry: m.add("15573", color, at=(1 + 2 * j, ry, 1), rot=1))
            for j in range(jumpers)
        ]
        if inner % 2:
            bed.append((1, lambda ry=ry: m.add("3070b", color, at=(length - 2, ry, 1))))
        bed += row_actions(m, Plate, color, (1.5, ry, 2), 2 * jumpers - 1)
        in_steps(m, f"Cones, row {k + 1}: offset plate", bed)
        in_steps(
            m,
            f"Cones, row {k + 1}",
            [
                (1, lambda cx=cx, c=pick(k): m.add("4589", c, at=(1.5 + cx, ry, 3)))
                for cx in range(2 * jumpers - 1)
            ],
        )
    in_steps(m, "Ridge tiles", row_actions(m, Tile, color, (1, rows - 1, 1), inner))


def build(
    m,
    x,
    y,
    z,
    length,
    depth,
    pattern="mixed",
    color="Reddish Brown",
    cone="Red",
    accent="Dark Bluish Gray",
    seed=1,
    clip_color="Black",
    title="Roof",
):
    """The clips and the two cone-scaled panels; returns the z of the ridge's top."""
    if pattern not in PATTERNS:
        raise ValueError(
            f"pattern={pattern!r} isn't a pattern: use {', '.join(PATTERNS)}"
        )
    if length < 4:
        raise ValueError(
            f"cone_tessellated_roof needs a length of 4 or more, not {length}"
        )
    return _gable(
        m,
        x,
        y,
        z,
        length,
        depth,
        _panel,
        lambda rows: 10,
        clip_color,
        title,
        color=color,
        cone=cone,
        accent=accent,
        pattern=pattern,
        seed=seed,
    )


def example(m):
    """A cone-scaled roof on four walls, 8 x 10 and two bricks tall."""
    for row in range(2):
        for side in ("back", "sides", "front"):
            with m.step(f"Walls, row {row + 1}: {side}"):
                m.wall(0, 0, 3 * row, length=8, depth=10, sides=side, color="Tan")
    m.use("cone_tessellated_roof", x=0, y=0, z=6, length=8, depth=10)
