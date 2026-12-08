# SPDX-License-Identifier: Apache-2.0
"""Ragged ballast spill: straight plastic track in a plate ballast bed whose edge breaks up, with ballast spilled
onto a dark tan border in small square, round, and cut-corner plates and a few speckles of a second gray between the
sleepers.

m.use("ragged_ballast_spill", x, y, z, count=1, seed=1, ballast="Light Bluish Gray", speckle="Dark Bluish Gray",
border="Dark Tan", spill=0.5, speckles=5, track="Dark Bluish Gray", title="Ballast") lays `count` straights (53401, 16
studs each, 1 to 8) along +x from (x, y), the track's center line where the run starts, on a ballast bed 10 studs
across whose bottom is at z (on studs: a baseplate or ground of plates at least 14 studs across). The gaps between
the sleepers are filled level with their tops; the bed's top edge row along each side is broken, about one stud in
four left a plate lower. Along each side a 2-wide band of plates in `border` frames the bed (None leaves it out, and
the spill lies on the ground's studs), and on it lie 1 x 1 square and round plates, 1 x 2 plates, and 2 x 2 plates
with a corner cut off, in the ballast color: about `spill` of the studs next to the bed (0 to 1) and half as many in
the outer row, so the edge line wanders. speckles (0 to 12) is how many 1 x 1 round plates in `speckle` lie on the
fill of each straight, below the railheads. seed picks the spill and the speckles. Returns the pose where the track
ends, (x, y, z, heading), for the next piece of track.
"""

import random

from emmet_dsl.core import in_steps

JOB = "track"
FAMILY = "plates"
SCALE = ("figure",)
STYLE = ("town",)

PROVENANCE = """Emmet's own (session E10), written from the method described in "Ballasting Track: The "X" Factor for
Your Train Layout" (docs/techniques/sources.json s042). Not derived from any model file."""

PARTS = ["53401", "3024", "6141", "3023b", "26601", "3020", "3034", "3460", "3710"]

STRAIGHT = 16
GAPS = (
    1,
    5,
    9,
    13,
)  # where each 2-stud gap between a straight's sleepers starts, along x from its end
PLATE = {(2, 8): "3034", (2, 4): "3020", (1, 8): "3460", (1, 4): "3710"}


def _band(m, color, x, y, z, length, width, first):
    """Actions laying a band `width` studs across along +x: plates of 8, the first one `first` long."""
    actions, at, left = [], x, length
    n = min(first, left)
    while left > 0:
        part = PLATE[(width, n)]
        actions.append(
            (1, lambda part=part, at=at: m.add(part, color, at=(at, y, z), rot=1))
        )
        at, left = at + n, left - n
        n = min(8, left)
    return actions


def build(
    m,
    x,
    y,
    z,
    count=1,
    seed=1,
    ballast="Light Bluish Gray",
    speckle="Dark Bluish Gray",
    border="Dark Tan",
    spill=0.5,
    speckles=5,
    track="Dark Bluish Gray",
    title="Ballast",
):
    """The bed, its ragged edge, the border and spill, the track, then the speckles; returns the track's end pose."""
    if not 1 <= count <= 8:
        raise ValueError(f"ragged_ballast_spill lays 1 to 8 straights, not {count}")
    if not 0 <= spill <= 1 or not 0 <= speckles <= 12:
        raise ValueError(
            "ragged_ballast_spill takes spill from 0 to 1 and speckles from 0 to 12"
        )
    rng = random.Random(seed)
    length = STRAIGHT * count
    bed = []
    for i, band in enumerate(range(-4, 4, 2)):
        bed += _band(m, ballast, x, y + band, z, length, 2, 8 if i % 2 == 0 else 4)
    for i, side in enumerate((y - 5, y + 4)):
        bed += _band(m, ballast, x, side, z, length, 1, 4 if i else 8)
    in_steps(m, f"{title}: bed", bed)

    fill = []
    for s in range(count):
        for g in GAPS:
            gx = x + STRAIGHT * s + g
            fill.append(
                (1, lambda gx=gx: m.add("3020", ballast, at=(gx, y - 2, z + 1)))
            )
            fill.append(
                (1, lambda gx=gx: m.add("3023b", ballast, at=(gx, y - 4, z + 1), rot=1))
            )
            fill.append(
                (1, lambda gx=gx: m.add("3023b", ballast, at=(gx, y + 3, z + 1), rot=1))
            )
    in_steps(m, f"{title}: fill between the sleepers", fill)

    # The edge row, a plate over the bed along each side: 1 x 2 and 1 x 1 plates, about a stud in four left out.
    edge = []
    for side in (y - 5, y + 4):
        i = 0
        while i < length:
            if rng.random() < 0.25:
                i += 1
                continue
            if i + 2 <= length and rng.random() < 0.6:
                edge.append(
                    (
                        1,
                        lambda i=i, side=side: m.add(
                            "3023b", ballast, at=(x + i, side, z + 1), rot=1
                        ),
                    )
                )
                i += 2
            else:
                edge.append(
                    (
                        1,
                        lambda i=i, side=side: m.add(
                            "3024", ballast, at=(x + i, side, z + 1)
                        ),
                    )
                )
                i += 1
    in_steps(m, f"{title}: ragged edge", edge)

    # The border bands, then the spill on them: (row 0 next to the bed, row 1 beyond), cells taken as they fill.
    floor = z
    if border:
        bands = []
        for i, side in enumerate((y - 7, y + 5)):
            bands += _band(m, border, x, side, z, length, 2, 4 if i else 8)
        in_steps(m, f"{title}: border", bands)
        floor = z + 1
    spilled = []
    for near, far in ((y - 6, y - 7), (y + 5, y + 6)):
        used = set()
        for i in range(length):
            for row, chance in ((near, spill), (far, spill / 2)):
                if (i, row) in used or rng.random() >= chance:
                    continue
                lo = min(near, far)
                wedge_fits = i + 2 <= length and all(
                    (i + a, r) not in used for a in (0, 1) for r in (near, far)
                )
                pick = rng.random()
                if wedge_fits and pick < 0.2:
                    # A 2 x 2 plate with a corner cut off across both rows, turned any way.
                    turn = rng.randrange(4)
                    used.update((i + a, r) for a in (0, 1) for r in (near, far))
                    spilled.append(
                        (
                            1,
                            lambda i=i, lo=lo, turn=turn: m.add(
                                "26601", ballast, at=(x + i, lo, floor), rot=turn
                            ),
                        )
                    )
                elif i + 2 <= length and (i + 1, row) not in used and pick < 0.45:
                    used.update({(i, row), (i + 1, row)})
                    spilled.append(
                        (
                            1,
                            lambda i=i, row=row: m.add(
                                "3023b", ballast, at=(x + i, row, floor), rot=1
                            ),
                        )
                    )
                else:
                    used.add((i, row))
                    part = "6141" if rng.random() < 0.5 else "3024"
                    spilled.append(
                        (
                            1,
                            lambda i=i, row=row, part=part: m.add(
                                part, ballast, at=(x + i, row, floor)
                            ),
                        )
                    )
    in_steps(m, f"{title}: spilled ballast", spilled)

    end = m.use(
        "track_straight_run",
        at=(x, y, z + 1),
        heading=0,
        count=count,
        color=track,
        title=title,
    )

    # Speckles on the fill: any stud of a gap but the rails' (y + 2 and y - 3).
    cells = [(g + a, dy) for g in GAPS for a in (0, 1) for dy in (-4, -2, -1, 0, 1, 3)]
    dots = []
    for s in range(count):
        for cx, dy in rng.sample(cells, speckles):
            at = (x + STRAIGHT * s + cx, y + dy, z + 2)
            dots.append((1, lambda at=at: m.add("6141", speckle, at=at)))
    in_steps(m, f"{title}: speckles", dots)
    return end


def example(m):
    """One straight with a ragged, spilled edge on a patch of green."""
    from emmet_dsl import Plate

    with m.step("Ground"):
        m.fill(Plate, "Green", at=(0, 0, 0), size=(16, 16))
    m.use("ragged_ballast_spill", x=0, y=8, z=1)
