# SPDX-License-Identifier: Apache-2.0
"""Curved slope crown crossing: a road over one or two ballasted tracks whose approaches are rows of curved slopes, so
the road rises in a smooth hump to the railheads and falls away, with plain ballast and sleepers either side of it.

m.use("curved_slope_crown_crossing", x, y, z, tracks=1, deck="concrete", road="Dark Bluish Gray",
ballast="Light Bluish Gray", track="Dark Bluish Gray", title="Crossing") lays one straight (53401) along +x from (x,
y), the track's center line where it starts, or two side by side (tracks=2, the second's center line at y + 8), on a
ballast bed of plates whose bottom is at z (on studs), every gap between the sleepers filled level with their tops
and a one-stud shoulder a plate lower along each side. A road 8 studs wide crosses the middle of the straights, from
x + 4 to x + 12, running along y: between each pair of rails two rows of 1 x 8 tiles sit on a plate level with the
railheads, a stud-wide flangeway left low inside each rail, and outside the rails the road is tiled at the same level;
beyond the outer rails a row of 4 x 2 curved slopes on each side, standing on the bed, carries the road down from the
railheads, so the whole road is one rounded crown. deck picks the tiles between the rails: "concrete" (Light Bluish
Gray), "timber" (Reddish Brown), or "rubber" (Black); road colors the tiles outside them and the slopes. The road keeps
clear the space a figure or a car crossing needs. Returns the pose where the first track ends, (x, y, z, heading).
"""

from emmet_dsl.core import in_steps

JOB = "track"
FAMILY = "curved slopes"
SCALE = ("figure",)
STYLE = ("town", "modern")

PROVENANCE = """Emmet's own (session E10), written from the method described in L-Gauge Reference Instructions Sheet
203: MILS Level Crossing Single Track and the L-Gauge Reference Instructions (docs/techniques/sources.json s048, s049).
Not derived from any model file."""

PARTS = ["53401", "93606", "4162", "3034", "3460", "3020", "3023b", "3710"]

STRAIGHT = 16
GAPS = (
    1,
    5,
    9,
    13,
)  # where each 2-stud gap between a straight's sleepers starts, along x from its end
DECKS = {"concrete": "Light Bluish Gray", "timber": "Reddish Brown", "rubber": "Black"}
PLATE = {(2, 8): "3034", (2, 4): "3020", (1, 8): "3460", (1, 4): "3710"}
HEADROOM = (
    15  # plates of clear space over the road: a figure with a hat and a brick to spare
)


def build(
    m,
    x,
    y,
    z,
    tracks=1,
    deck="concrete",
    road="Dark Bluish Gray",
    ballast="Light Bluish Gray",
    track="Dark Bluish Gray",
    title="Crossing",
):
    """The bed, the fill, the tracks, the deck, then the curved approaches; returns the first track's end pose."""
    if tracks not in (1, 2):
        raise ValueError(
            f"curved_slope_crown_crossing takes 1 or 2 tracks, not {tracks}"
        )
    if deck not in DECKS:
        raise ValueError(
            f"curved_slope_crown_crossing: deck is one of {', '.join(DECKS)}, not {deck!r}"
        )
    x0, lo, hi = (
        x + 4,
        y - 4,
        y + 4 + 8 * (tracks - 1),
    )  # the road's left edge; the outer track edges
    centers = [y + 8 * t for t in range(tracks)]

    bed = []
    for i, band in enumerate(range(lo - 2, hi + 2, 2)):
        first = 8 if i % 2 == 0 else 4
        at, left, n = x, STRAIGHT, first
        while left > 0:
            part = PLATE[(2, n)]
            bed.append(
                (
                    1,
                    lambda part=part, at=at, band=band: m.add(
                        part, ballast, at=(at, band, z), rot=1
                    ),
                )
            )
            at, left, n = at + n, left - n, min(8, left - n)
    # Under the slopes the bed runs out 2 studs further.
    for band in (lo - 4, hi + 2):
        bed.append(
            (1, lambda band=band: m.add("3034", ballast, at=(x0, band, z), rot=1))
        )
    in_steps(m, f"{title}: ballast bed", bed)

    fill = []
    for c in centers:
        for g in GAPS:
            under_road = x0 <= x + g < x0 + 8
            for part, dy, rot in (("3020", -2, 0), ("3023b", -4, 1), ("3023b", 3, 1)):
                outer = (dy == -4 and c == centers[0]) or (dy == 3 and c == centers[-1])
                color = road if under_road and dy != -2 and not outer else ballast
                if under_road and dy == -2:
                    color = DECKS[deck]
                fill.append(
                    (
                        1,
                        lambda part=part, g=g, at=(x + g, c + dy, z + 1), rot=rot, color=color: (
                            m.add(part, color, at=at, rot=rot)
                        ),
                    )
                )
    # The shoulder rows beside the outer track edges, left out where the slopes stand.
    for side in (lo - 1, hi):
        for start in (x, x0 + 8):
            fill.append(
                (
                    1,
                    lambda side=side, start=start: m.add(
                        "3710", ballast, at=(start, side, z + 1), rot=1
                    ),
                )
            )
    in_steps(m, f"{title}: fill between the sleepers", fill)

    end = None
    for k, c in enumerate(centers):
        pose = m.use(
            "track_straight_run",
            at=(x, c, z + 1),
            heading=0,
            count=1,
            color=track,
            title=title,
        )
        end = end or pose

    decking = []
    for k, c in enumerate(centers):
        decking.append(
            (1, lambda c=c: m.add("3034", DECKS[deck], at=(x0, c - 1, z + 2), rot=1))
        )
        for dy in (-1, 0):
            decking.append(
                (
                    1,
                    lambda c=c, dy=dy: m.add(
                        "4162", DECKS[deck], at=(x0, c + dy, z + 3), rot=1
                    ),
                )
            )
        for dy in (-4, 3):
            decking.append(
                (
                    1,
                    lambda c=c, dy=dy: m.add(
                        "3460", road, at=(x0, c + dy, z + 2), rot=1
                    ),
                )
            )
            decking.append(
                (
                    1,
                    lambda c=c, dy=dy: m.add(
                        "4162", road, at=(x0, c + dy, z + 3), rot=1
                    ),
                )
            )
    in_steps(m, f"{title}: deck", decking)

    slopes = []
    for i in range(0, 8, 2):
        slopes.append(
            (1, lambda i=i: m.add("93606", road, at=(x0 + i, lo - 4, z + 1), rot=1))
        )
        slopes.append(
            (1, lambda i=i: m.add("93606", road, at=(x0 + i, hi, z + 1), rot=3))
        )
    in_steps(m, f"{title}: curved approaches", slopes)
    m.keep_clear(
        ((x0, lo - 4, z + 5), (x0 + 8, hi + 4, z + 4 + HEADROOM)),
        "a figure or a car crossing the track",
    )
    return end


def example(m):
    """A crossing over two tracks."""
    m.use("curved_slope_crown_crossing", x=0, y=8, z=0, tracks=2)
