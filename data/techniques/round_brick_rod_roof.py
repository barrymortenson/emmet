# SPDX-License-Identifier: Apache-2.0
"""Round brick rod roof: a barrel-tile roof, rows of 1 x 1 round bricks lying down the slope on rods, on two hinged
panels.

m.use("round_brick_rod_roof", x, y, z, length, depth, pattern="alternate", color="Reddish Brown", tile="Dark Orange",
accent="Orange", seed=1, clip_color="Black", rod_color="Black", title="Roof") roofs the length x depth rectangle whose
front-left corner is (x, y), on walls whose top is at z (length 4 or more, depth 16 or more), on plate_shingle_roof's
frame: clips on the front and back walls' top course, and two panels built flat and turned up about their handle
plates until they meet at the ridge. Each panel is a base of `color` plates, 2 x 2 plates along its eave, tiles up its
gable edges and along its top row, a bed of plates between them, and a row of Bracket 1 x 1 - 1 x 1 Up on the eave
plates, their side studs pointing up the slope; on each a run of Brick 1 x 1 Round lies down the slope, stud into stud, with a bar pushed
through their hollow studs to stiffen it (Bar 4L, or Bar 3L for a short run), so the runs read as the round ridged
rows of barrel tiles. pattern colors the runs: "plain" (all `tile`), "alternate" (runs of `tile` and `accent` in turn),
or "weathered" (each brick `tile` or, one in four, `accent`, picked by seed). It brings its own steps: the clips, then
each panel built apart; and returns the z of the ridge's top.
"""

import random

from emmet_dsl import Plate, Rot, Tile
from emmet_dsl.core import in_steps, row_actions
from emmet_dsl.techniques.plate_shingle_roof import _base, _gable

JOB = "roof"
FAMILY = "round parts"
SCALE = ("figure",)
STYLE = ("town", "fantasy")

PROVENANCE = """Emmet's own (session E10), written from the method described in LEGO shingles & roofing techniques
(docs/techniques/sources.json s034). Not derived from any model file."""

PARTS = [
    "4081b",
    "2540",
    "36840",
    "3062b",
    "30374",
    "87994",
    "3022",
    "3023b",
    "3024",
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

PATTERNS = ("plain", "alternate", "weathered")
BRICK = 1.2  # a round brick's length lying down, in studs
RODS = ((4, "30374"), (3, "87994"))  # bar length in studs, part


def _bricks(rows):
    """How many round bricks fit in a run, from the brackets' side studs (y 2.2) to the top row (y rows - 1)."""
    return int((rows - 1 - 2.2) // BRICK + 1e-9)


def _panel(m, length, rows, side, color, tile, accent, pattern, seed, rod_color):
    """A panel lying flat: the base, 2 x 2 plates along the eave (they tie the base together), tiles up the gable
    edges and along the top, the brackets, and the runs of round bricks on their rods."""
    rng = random.Random(f"{seed}/{side}")
    n = _bricks(rows)
    if n < 3:
        raise ValueError(
            f"round_brick_rod_roof's {side} panel is {rows} rows up the slope, room for {n} round bricks a run: "
            "it needs 3 for a rod, so give it a depth of 16 or more"
        )
    _base(m, length, rows, color)
    in_steps(
        m,
        "Eave plates",
        [
            (
                1,
                lambda ex=ex: m.add(
                    "3022" if ex + 1 < length else "3023b", color, at=(ex, 0, 1)
                ),
            )
            for ex in range(0, length, 2)
        ],
    )
    in_steps(
        m,
        "Gable edges and top",
        [
            a
            for ex in (0, length - 1)
            for a in row_actions(m, Tile, color, (ex, 2, 1), rows - 2, axis="y")
        ]
        + row_actions(m, Tile, color, (1, rows - 1, 1), length - 2),
    )
    in_steps(
        m,
        "Bed",
        [
            a
            for ry in range(2, rows - 1)
            for a in row_actions(m, Plate, color, (1, ry, 1), length - 2)
        ],
    )
    brackets = []
    in_steps(
        m,
        "Brackets",
        [
            (
                1,
                lambda cx=cx: brackets.append(
                    m.add("36840", color, at=(cx, 1, 2), rot=1)
                ),
            )
            for cx in range(1, length - 1)
        ],
    )
    rod = next((p, s) for s, p in RODS if s * 20 <= (n * BRICK - 0.25) * 20)
    for k, b in enumerate(brackets):

        def run(b=b, k=k):
            cx = b.min[0]
            for i in range(n):
                if pattern == "plain":
                    c = tile
                elif pattern == "alternate":
                    c = accent if k % 2 else tile
                else:
                    c = accent if rng.random() < 1 / 4 else tile
                # Lying down the slope, its open end toward the eave: the first on the bracket's side stud.
                m.add("3062b", c, at=(cx, 2.2 + BRICK * i, 2), rot=Rot(x=-90))
            m.add(rod[0], rod_color, at=(cx + 0.3, 2.45, 2.75), rot=Rot(x=90))

        in_steps(m, f"Run {k + 1}", [(n + 1, run)])


def build(
    m,
    x,
    y,
    z,
    length,
    depth,
    pattern="alternate",
    color="Reddish Brown",
    tile="Dark Orange",
    accent="Orange",
    seed=1,
    clip_color="Black",
    rod_color="Black",
    title="Roof",
):
    """The clips and the two barrel-tiled panels; returns the z of the ridge's top."""
    if pattern not in PATTERNS:
        raise ValueError(
            f"pattern={pattern!r} isn't a pattern: use {', '.join(PATTERNS)}"
        )
    if depth < 16:
        raise ValueError(
            f"round_brick_rod_roof needs a depth of 16 or more, for runs of 3 bricks on a rod, not {depth}"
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
        tile=tile,
        accent=accent,
        pattern=pattern,
        seed=seed,
        rod_color=rod_color,
    )


def example(m):
    """A weathered barrel-tiled roof on four walls, 8 x 16 and two bricks tall."""
    for row in range(2):
        for side in ("back", "sides", "front"):
            with m.step(f"Walls, row {row + 1}: {side}"):
                m.wall(0, 0, 3 * row, length=8, depth=16, sides=side, color="White")
    m.use(
        "round_brick_rod_roof", x=0, y=0, z=6, length=8, depth=16, pattern="weathered"
    )
