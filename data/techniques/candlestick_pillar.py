# SPDX-License-Identifier: Apache-2.0
"""Candlestick pillar: very slim turned colonnettes for a bay window or a loggia front, each a stack of candlestick
pieces standing in the hole of a round tile, between two brick piers that carry the beam.

m.use("candlestick_pillar", x, y, z, posts=2, tiers=2, gap=2, pattern="single", color="White", candle="White",
trim="Tan", title="Colonnettes") builds along x from (x, y), 2 studs deep, on the studs at height z: a sill of 2-wide
plates; a brick pier 1 x 2 at each end; between them `posts` (1 to 4) posts with `gap` studs (1 to 4) clear between
each other and the piers, each a 2 x 2 round tile with a hole (15535) in `trim` and on it `tiers` (1 to 3) candlestick
pieces (37762, 4 plates each) in `candle`, each one's short bar in the hole below it; and over the piers and the
candles' tops a beam of 2-wide plates with tiles. pattern: "single" (one colonnette a post) or "paired" (two side by
side, a classical twin column). The piers and the beam are `color`. The sill's top between posts is tiled. The whole
is 2 + posts x (2 or 4) + (posts + 1) x gap studs long, at most 16. Returns the z of the beam's top, z + 4 + 4 x
tiers.
"""

from emmet_dsl import Brick, Plate, Tile

JOB = "column"
FAMILY = "round parts"
SCALE = ("figure",)
STYLE = ("town", "classic")

PROVENANCE = """Emmet's own (session E10), written from the method described in Review: 10297 Boutique Hotel and
Creator Expert review: 10270 Bookshop - The techniques (docs/techniques/sources.json s013, s003). Not derived from
any model file."""

PARTS = [
    "37762",
    "15535",
    "3004",
    "3023b",
    "3022",
    "3021",
    "3020",
    "3795",
    "3034",
    "3832",
    "91988",
    "3068b",
    "3069b",
    "87079",
    "3070b",
]

CANDLE = 0.725  # the candlestick piece's width, in studs
BAR = 0.9375  # its bar under the body, in plates


def build(
    m,
    x,
    y,
    z,
    posts=2,
    tiers=2,
    gap=2,
    pattern="single",
    color="White",
    candle="White",
    trim="Tan",
    title="Colonnettes",
):
    """The sill, the piers, the colonnettes, and the beam; returns the z of the beam's top."""
    if not 1 <= posts <= 4 or not 1 <= tiers <= 3 or not 1 <= gap <= 4:
        raise ValueError(
            f"candlestick_pillar takes 1 to 4 posts, 1 to 3 tiers, and a gap of 1 to 4, not {posts}, {tiers}, {gap}"
        )
    if pattern not in ("single", "paired"):
        raise ValueError(
            f"candlestick_pillar's pattern is 'single' or 'paired', not {pattern!r}"
        )
    w = 2 if pattern == "single" else 4
    length = 2 + posts * w + (posts + 1) * gap
    if length > 16:
        raise ValueError(
            f"candlestick_pillar is {length} studs long with these posts, gap, and pattern; it takes 16 at most"
        )
    with m.step(f"{title}: sill"):
        m.row(Plate, trim, at=(x, y, z), length=length, width=2)
    starts = [x + 1 + gap + k * (w + gap) for k in range(posts)]
    with m.step(f"{title}: sill tiles"):
        for k in range(posts + 1):
            gx = x + 1 + k * (w + gap)
            m.fill(Tile, trim, at=(gx, y, z + 1), size=(gap, 2))
    # The piers: 1 + 4 x tiers plates tall, from the sill's top to the candles' tops, bricks then plates.
    rise = 1 + 4 * tiers
    for side, px in (("left", x), ("right", x + length - 1)):
        with m.step(f"{title}: {side} pier"):
            h = z + 1
            for _ in range(rise // 3):
                m.add(Brick(1, 2), color, at=(px, y, h))
                h += 3
            for _ in range(rise % 3):
                m.add(Plate(1, 2), color, at=(px, y, h))
                h += 1
    seat = z + 2
    for k, sx in enumerate(starts):
        with m.step(f"{title}: post {k + 1}"):
            for j in range(w // 2):
                cx, cy = sx + 2 * j + 1, y + 1
                m.add("15535", trim, at=(cx - 1, y, z + 1))
                for t in range(tiers):
                    # Each candlestick's bar goes into the hole below it: the round tile's, then the last piece's.
                    m.add(
                        "37762",
                        candle,
                        at=(cx - CANDLE / 2, cy - CANDLE / 2, seat + 4 * t - BAR),
                    )
    top = seat + 4 * tiers
    with m.step(f"{title}: beam"):
        m.row(Plate, color, at=(x, y, top), length=length, width=2)
        m.fill(Tile, color, at=(x, y, top + 1), size=(length, 2))
    return top + 2


def example(m):
    """Two candlestick colonnettes, two pieces tall, between piers."""
    m.use("candlestick_pillar", x=0, y=0, z=0)
