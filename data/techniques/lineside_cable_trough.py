# SPDX-License-Identifier: Apache-2.0
"""Lineside cable trough: the fine clutter beside and between the rails that makes plain track read as a working
railway: a concrete cable trough along the line that sinks under the ground in places, small equipment cabinets beside
it, a track magnet between the rails with a slope guarding it, and a pair of loops.

m.use("lineside_cable_trough", x, y, z, count=1, seed=1, side="-y", buried=0.25, cabinets=1, magnet=True, loops=True,
trough="Light Bluish Gray", cover="Dark Tan", cabinet="Light Bluish Gray", track="Dark Bluish Gray", title="Lineside")
lays `count` straights (53401, 16 studs each, 1 to 4) along +x from (x, y), the track's center line where the run
starts, its bottom at z on the ground's studs (8 studs clear of the center line on the trough's side), and dresses them.
The trough runs the run's length one stud out from the track's edge on `side` ("-y", "+y", or "both"): a row of plates
in `trough` with 1 x 2 and 1 x 4 tiles on top as its lids, except along about `buried` of its length (0 to 0.6), where
the lids give way to plates in `cover`, as if earth or ballast has washed over it. cabinets (0 to 2 a straight) stand
behind the trough: a 2 x 2 plate, a course of bricks whose front is a brick with a grille as the door, a course of plain
bricks, and a 2 x 2 tile on top, in `cabinet`. magnet puts a black tile between the rails in the third gap between the
sleepers of the first straight, on a fill plate, with a gray 1 x 2 slope in front of it facing the oncoming train (from
-x); loops puts two yellow 1 x 2 tiles end to end along the track beside it, one in each of the last two gaps. Both stay
below the railheads. seed picks where the trough is buried. Returns the pose where the track ends, (x, y, z, heading).
"""

import random

from emmet_dsl.core import in_steps

JOB = "track"
FAMILY = "tiles"
SCALE = ("figure",)
STYLE = ("town", "modern")

PROVENANCE = """Emmet's own (session E10), written from the method described in Track Detailing - UK Outline: Part One
(docs/techniques/sources.json s053). Not derived from any model file."""

PARTS = [
    "53401",
    "3710",
    "3069b",
    "2431",
    "3070b",
    "3024",
    "3022",
    "2877",
    "3004",
    "3003",
    "3068b",
    "3020",
    "85984",
]

STRAIGHT = 16
GAPS = (
    1,
    5,
    9,
    13,
)  # where each 2-stud gap between a straight's sleepers starts, along x from its end


def build(
    m,
    x,
    y,
    z,
    count=1,
    seed=1,
    side="-y",
    buried=0.25,
    cabinets=1,
    magnet=True,
    loops=True,
    trough="Light Bluish Gray",
    cover="Dark Tan",
    cabinet="Light Bluish Gray",
    track="Dark Bluish Gray",
    title="Lineside",
):
    """The fill plates, the track, the trough, the cabinets, then the magnet and loops; returns the track's end pose."""
    if not 1 <= count <= 4:
        raise ValueError(f"lineside_cable_trough lays 1 to 4 straights, not {count}")
    if side not in ("-y", "+y", "both"):
        raise ValueError(
            f'lineside_cable_trough: side is "-y", "+y", or "both", not {side!r}'
        )
    if not 0 <= buried <= 0.6 or not 0 <= cabinets <= 2:
        raise ValueError(
            "lineside_cable_trough takes buried from 0 to 0.6 and 0 to 2 cabinets a straight"
        )
    rng = random.Random(seed)
    length = STRAIGHT * count
    sides = {"-y": [-1], "+y": [1], "both": [-1, 1]}[side]

    # The fill plates under the magnet and the loops go in before the track closes the gaps over them.
    gaps = [g for g in GAPS[2:]] if (magnet or loops) else []
    with m.step(f"{title}: fill for the magnet and loops"):
        for g in gaps:
            m.add("3020", track, at=(x + g, y - 2, z))
    end = m.use(
        "track_straight_run",
        at=(x, y, z),
        heading=0,
        count=count,
        color=track,
        title=title,
    )

    for s in sides:
        row = y + 5 if s > 0 else y - 6  # one stud out from the track's edge
        with m.step(
            f"{title}: cable trough{'' if len(sides) == 1 else (' left' if s < 0 else ' right')}"
        ):
            for i in range(0, length, 4):
                m.add("3710", trough, at=(x + i, row, z), rot=1)
        lids, i = [], 0
        while i < length:
            if rng.random() < buried:
                n = rng.choice((2, 3, 4))
                n = min(n, length - i)
                for k in range(n):
                    lids.append(
                        (
                            1,
                            lambda at=(x + i + k, row, z + 1): m.add(
                                "3024", cover, at=at
                            ),
                        )
                    )
            else:
                n = min(rng.choice((2, 4, 4)), length - i)
                part = {1: "3070b", 2: "3069b", 3: "63864", 4: "2431"}[n]
                lids.append(
                    (
                        1,
                        lambda at=(x + i, row, z + 1), part=part: m.add(
                            part, trough, at=at, rot=1
                        ),
                    )
                )
            i += n
        in_steps(m, f"{title}: trough lids", lids)

        back = row + 1 if s > 0 else row - 2
        spots = sorted(rng.sample(range(1, length - 2, 3), cabinets * count))
        for k, cx in enumerate(spots):
            with m.step(f"{title}: cabinet {k + 1}"):
                face = 3 if s > 0 else 1  # the grille door looks toward the track
                front = row + 1 if s > 0 else row - 1
                rear = row + 2 if s > 0 else row - 2
                m.add("3022", cabinet, at=(x + cx, back, z))
                m.add("2877", cabinet, at=(x + cx, front, z + 1), rot=face)
                m.add("3004", cabinet, at=(x + cx, rear, z + 1), rot=1)
                m.add("3003", cabinet, at=(x + cx, back, z + 4))
                m.add("3068b", cabinet, at=(x + cx, back, z + 7))

    if magnet or loops:
        with m.step(f"{title}: track magnet and loops"):
            if magnet:
                g = x + GAPS[2]
                m.add("85984", "Light Bluish Gray", at=(g, y - 1, z + 1), rot=2)
                m.add("3069b", "Black", at=(g + 1, y - 1, z + 1))
            if loops:
                for g in (GAPS[2], GAPS[3]):
                    m.add("3069b", "Yellow", at=(x + g, y + 1, z + 1), rot=1)
    return end


def example(m):
    """One straight dressed on the near side, on a patch of ground."""
    from emmet_dsl import Plate

    for half in (0, 1):
        with m.step(f"Ground {half + 1}"):
            m.fill(Plate, "Green", at=(0, 8 * half, 0), size=(16, 8))
    m.use("lineside_cable_trough", x=0, y=10, z=1)
