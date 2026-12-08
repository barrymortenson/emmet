# SPDX-License-Identifier: Apache-2.0
"""Tubes-out plate roof: an A-frame of big plates turned upside down, so the tube side faces out, bare as a grid of
holes or thatched with minifig hands pushed into the tubes.

m.use("tubes_out_plate_roof", x, y, z, length, depth, thatch="dense", color="Tan", straw="Tan", straw2="Yellow",
seed=1, clip_color="Black", title="Roof") roofs the length x depth rectangle whose front-left corner is (x, y), on
walls whose top is at z (length 4 or more, depth 8 or more), on plate_shingle_roof's frame: clips on the front and
back walls' top course, and two panels built flat and turned up about their handle plates until they meet at the
ridge. Each panel is built upside down: its eave row is Plate 1 x 2 with Handle on Side turned over, their bars where
the frame's handles go; over them a layer of the biggest plates that fit (6 wide, then 4, 2, and 1), turned over so
their tubes face out of the roof; and under that, on the attic side, a second layer of plates turned over with its
seams a stud off the outer layer's, which ties it together. thatch picks the outside: "bare" (the plates' tubes, a
ribbed grid), "dense" (a Minifig Hand in every tube, their wrists pushed in, each turned a random way and `straw` or,
one in three, `straw2`, picked by seed), or "rows" (hands in every other row of tubes). The front panel's top two rows
of tubes stay bare, where the back panel laps over them. It brings its own steps: the clips, then each panel built
apart; and returns the z of the ridge's top.
"""

import random

from emmet_dsl import Plate, Rot
from emmet_dsl.core import in_steps
from emmet_dsl.techniques.plate_shingle_roof import _gable

JOB = "roof"
FAMILY = "plates"
SCALE = ("figure",)
STYLE = ("medieval", "fantasy")

PROVENANCE = """Emmet's own (session E10), written from the method described in LEGO shingles & roofing techniques and
15 Ways to Build a LEGO Roof (docs/techniques/sources.json s034, s033). Not derived from any model file."""

PARTS = [
    "4081b",
    "2540",
    "3820",
    "3024",
    "3023b",
    "3623",
    "3710",
    "3666",
    "3460",
    "3022",
    "3021",
    "3020",
    "3795",
    "3034",
    "3031",
    "3032",
    "3035",
    "3958",
    "3036",
    "3033",
]

THATCHES = ("bare", "dense", "rows")
OVER = Rot(x=180)  # a plate turned over, its tubes up
HANDLE_OVER = Rot(
    y=180, z=90
)  # the handle plate turned over about the panel's slope, its bar where it was
# Where a Minifig Hand's wrist post stands in its footprint, turned down by Rot(y=-90) and spun k quarter turns.
POST = {0: (0.3825, 0.3), 1: (0.3, 0.3825), 2: (0.2305, 0.3), 3: (0.3, 0.2305)}


def _split(total, sizes):
    """`total` studs as pieces from `sizes`, longest first."""
    out, left = [], total
    for n in sorted(sizes, reverse=True):
        while left >= n:
            out.append(n)
            left -= n
    return out


def _layer(m, color, x0, y0, width, rows, widths, z):
    """A layer of plates turned over, covering `width` x `rows` from (x0, y0) at z, in strips `widths` across, each
    split up the slope into the longest plates there are. Returns the actions, each (its y, 1, the action), and each
    plate's (x, y, w, l)."""
    actions, plates, cx = [], [], x0
    for w in widths:
        cy = y0
        for n in _split(rows, Plate.lengths(w)):
            part = Plate(min(w, n), max(w, n))
            turn = Rot(x=180, z=90) if w > n else OVER
            actions.append(
                (
                    1,
                    lambda part=part, cx=cx, cy=cy, turn=turn: m.add(
                        part, color, at=(cx, cy, z), rot=turn
                    ),
                )
            )
            plates.append((cx, cy, w, n))
            actions[-1] = (cy,) + actions[-1]
            cy += n
        cx += w
    return actions, plates


def _panel(m, length, rows, side, color, thatch, straw, straw2, seed):
    """A panel lying flat, built upside down: the handles, the outer layer with its tubes up, the attic layer, and
    the thatch."""
    rng = random.Random(f"{seed}/{side}")
    handles = list(range(1, length - 2, 2))
    rest = length - (handles[-1] + 2)
    in_steps(
        m,
        "Hinge row",
        [(1, lambda: m.add("3024", color, at=(0, 0, 0.5), rot=OVER))]
        + [
            (1, lambda hx=hx: m.add("2540", color, at=(hx, -0.8, 0), rot=HANDLE_OVER))
            for hx in handles
        ]
        + [
            (
                1,
                lambda: m.add(
                    Plate(1, rest),
                    color,
                    at=(length - rest, 0, 0.5),
                    rot=Rot(x=180, z=90),
                ),
            )
        ],
    )
    # Built as it goes together upside down: the outer plates on the handles, the attic layer under them, then the
    # outer plates up the slope that only the attic layer holds.
    outer, plates = _layer(
        m, color, 0, 0, length, rows, _split(length, (6, 4, 2, 1)), 1.5
    )
    in_steps(m, "Outer plates", [a[1:] for a in outer if a[0] == 0])
    inner, _ = _layer(
        m, color, 0, 1, length, rows - 1, [1] + _split(length - 1, (6, 4, 2, 1)), 0.5
    )
    in_steps(m, "Attic plates", [a[1:] for a in inner])
    in_steps(m, "Outer plates, up the slope", [a[1:] for a in outer if a[0] != 0])
    if thatch == "bare":
        return
    tubes = sorted(
        (py + j, px + i)
        for px, py, w, n in plates
        for i in range(1, w)
        for j in range(1, n)
    )
    top = rows - 3 if side == "front" else rows
    hands = []
    for ty, tx in tubes:
        if ty > top or (thatch == "rows" and ty % 2 == 0):
            continue
        k = rng.randrange(4)
        c = straw2 if rng.random() < 1 / 3 else straw
        ox, oy = POST[k]
        hands.append(
            (
                1,
                lambda tx=tx, ty=ty, k=k, c=c, ox=ox, oy=oy: m.add(
                    "3820", c, at=(tx - ox, ty - oy, 2), rot=Rot(y=-90, z=90 * k)
                ),
            )
        )
    in_steps(m, "Thatch", hands)


def build(
    m,
    x,
    y,
    z,
    length,
    depth,
    thatch="dense",
    color="Tan",
    straw="Tan",
    straw2="Yellow",
    seed=1,
    clip_color="Black",
    title="Roof",
):
    """The clips and the two tubes-out panels; returns the z of the ridge's top."""
    if thatch not in THATCHES:
        raise ValueError(f"thatch={thatch!r} isn't a thatch: use {', '.join(THATCHES)}")
    return _gable(
        m,
        x,
        y,
        z,
        length,
        depth,
        _panel,
        lambda rows: 14,
        clip_color,
        title,
        color=color,
        thatch=thatch,
        straw=straw,
        straw2=straw2,
        seed=seed,
    )


def example(m):
    """A hand-thatched roof on four walls, 8 x 10 and two bricks tall."""
    for row in range(2):
        for side in ("back", "sides", "front"):
            with m.step(f"Walls, row {row + 1}: {side}"):
                m.wall(0, 0, 3 * row, length=8, depth=10, sides=side, color="White")
    m.use("tubes_out_plate_roof", x=0, y=0, z=6, length=8, depth=10)
