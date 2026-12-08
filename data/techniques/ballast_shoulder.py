# SPDX-License-Identifier: Apache-2.0
"""Ballast shoulder: straight plastic track raised on a bed of plate ballast, the gaps between its sleepers filled
flush and the bed's edge stepped down in a shoulder.

m.use("ballast_shoulder", x, y, z, count=1, color="Light Bluish Gray", shoulder="stepped", track="Dark Bluish Gray",
title="Ballast") lays `count` straights (53401, 16 studs each, 1 to 8) along +x from (x, y), the track's center line
where the run starts, on a bed of plates whose bottom is at z (on studs: a baseplate or a layer of plates). A layer of
plates 12 studs across goes under the track, the joints of each band staggered from the next; the track sits on it, and
the gaps between its sleepers are filled with plates level with the sleeper tops: a 2 x 4 between the rails and a
1 x 2 outside each rail, so the sleepers sink into one flat ballast surface with only the rails standing. shoulder:
"stepped" (a 1-wide row level with the fill along each side, then the bottom layer one plate lower beyond it, a
two-step shoulder) or "flush" (the fill level runs out to the bed's edge in a 2-wide row, one tall step). color is
the ballast (Light Bluish Gray for a main line, Tan, Dark Tan, or Black elsewhere); track the rails' color. Returns
the pose where the track ends, (x, y, z, heading), which track_straight_run, track_curve, or another ballast_shoulder
takes as its start (a ballasted run continues with ballast_shoulder at x + 16 * count).
"""

from emmet_dsl.core import in_steps

JOB = "track"
FAMILY = "plates"
SCALE = ("figure",)
STYLE = ("town", "modern")

PROVENANCE = """Emmet's own (session E10), written from the method described in "Ballasting Track: The "X" Factor for
Your Train Layout" and L-Gauge Reference Instructions Sheet 001: Ballasted Straight Track (docs/techniques/sources.json
s042, s043). Not derived from any model file."""

PARTS = ["53401", "3034", "3020", "3023b", "3460", "3710"]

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
    color="Light Bluish Gray",
    shoulder="stepped",
    track="Dark Bluish Gray",
    title="Ballast",
):
    """The bed, the fill, then the track on it; returns the pose where the track ends."""
    if not 1 <= count <= 8:
        raise ValueError(f"ballast_shoulder lays 1 to 8 straights, not {count}")
    if shoulder not in ("stepped", "flush"):
        raise ValueError(
            f'ballast_shoulder: shoulder is "stepped" or "flush", not {shoulder!r}'
        )
    length = STRAIGHT * count
    bed = []
    for i, band in enumerate(range(-6, 6, 2)):
        bed += _band(m, color, x, y + band, z, length, 2, 8 if i % 2 == 0 else 4)
    in_steps(m, f"{title}: bed", bed)
    fill = []
    for s in range(count):
        for g in GAPS:
            gx = x + STRAIGHT * s + g
            fill.append((1, lambda gx=gx: m.add("3020", color, at=(gx, y - 2, z + 1))))
            fill.append(
                (1, lambda gx=gx: m.add("3023b", color, at=(gx, y - 4, z + 1), rot=1))
            )
            fill.append(
                (1, lambda gx=gx: m.add("3023b", color, at=(gx, y + 3, z + 1), rot=1))
            )
    in_steps(m, f"{title}: fill between the sleepers", fill)
    edge = []
    if shoulder == "stepped":
        for i, side in enumerate((y - 5, y + 4)):
            edge += _band(m, color, x, side, z + 1, length, 1, 4 if i else 8)
    else:
        for i, side in enumerate((y - 6, y + 4)):
            edge += _band(m, color, x, side, z + 1, length, 2, 4 if i else 8)
    in_steps(m, f"{title}: shoulder", edge)
    return m.use(
        "track_straight_run",
        at=(x, y, z + 1),
        heading=0,
        count=count,
        color=track,
        title=title,
    )


def example(m):
    """Two ballasted straights."""
    m.use("ballast_shoulder", x=0, y=6, z=0, count=2)
