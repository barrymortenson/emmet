# SPDX-License-Identifier: Apache-2.0
"""Overgrown siding: an abandoned siding of straight plastic track in a ballast bed that grass is taking over, green
patches spreading across the rails toward the dead end and the sleepers rotting from black to reddish brown.

m.use("overgrown_siding", x, y, z, count=1, seed=1, weeds=0.5, toward="+x", tufts=True, ballast="Dark Bluish Gray",
grass="Green", track="Dark Bluish Gray", title="Siding") lays `count` straights (53401, 16 studs each, 1 to 4) along +x
from (x, y), the track's center line where the run starts, on a ballast bed 10 studs across whose bottom is at z (on
studs). The gaps between the sleepers are filled level with their tops in 1 x 2 plates, and each is ballast or `grass`
at random, the chance of grass rising from a little at one end to about `weeds` (0 to 1) at the other: toward "+x" puts
the overgrown dead end at the run's far end, "-x" at its start. The bed's edge rows grow over the same way. Each stock
sleeper is covered with tiles (a 1 x 4 between the rails, a 1 x 1 outside each), black where the line is still sound and
reddish brown more often toward the dead end, as the timber rots. tufts: grass stems along the bed's edges and clumps of
round plates on the grass between the rails, kept below the railheads, thicker toward the dead end. seed picks the
patches, the sleepers, and the tufts. Returns the pose where the track ends, (x, y, z, heading).
"""

import random

from emmet_dsl.core import in_steps

JOB = "track"
FAMILY = "plates"
SCALE = ("figure",)
STYLE = ("town",)

PROVENANCE = """Emmet's own (session E10), written from the method described in "Ballasting Track: The "X" Factor for
Your Train Layout" (docs/techniques/sources.json s042). Not derived from any model file."""

PARTS = [
    "53401",
    "3023b",
    "3024",
    "2431",
    "3070b",
    "15279",
    "6141",
    "3020",
    "3034",
    "3460",
    "3710",
]

STRAIGHT = 16
GAPS = (
    1,
    5,
    9,
    13,
)  # where each 2-stud gap between a straight's sleepers starts, along x from its end
SLEEPERS = (
    0,
    3,
    4,
    7,
    8,
    11,
    12,
    15,
)  # the stud columns of a straight's stock sleepers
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
    weeds=0.5,
    toward="+x",
    tufts=True,
    ballast="Dark Bluish Gray",
    grass="Green",
    track="Dark Bluish Gray",
    title="Siding",
):
    """The bed, the patchy fill, the track, its rotting sleepers, then the tufts; returns the track's end pose."""
    if not 1 <= count <= 4:
        raise ValueError(f"overgrown_siding lays 1 to 4 straights, not {count}")
    if not 0 <= weeds <= 1:
        raise ValueError(f"overgrown_siding takes weeds from 0 to 1, not {weeds}")
    if toward not in ("+x", "-x"):
        raise ValueError(f'overgrown_siding: toward is "+x" or "-x", not {toward!r}')
    rng = random.Random(seed)
    length = STRAIGHT * count

    def growth(i):
        """How far along toward the dead end stud column i is, 0 to 1."""
        t = (i + 0.5) / length
        return t if toward == "+x" else 1 - t

    def green(i):
        return rng.random() < weeds * (0.15 + 0.85 * growth(i))

    bed = []
    for k, band in enumerate(range(-4, 4, 2)):
        bed += _band(m, ballast, x, y + band, z, length, 2, 8 if k % 2 == 0 else 4)
    for k, side in enumerate((y - 5, y + 4)):
        bed += _band(m, ballast, x, side, z, length, 1, 4 if k else 8)
    in_steps(m, f"{title}: ballast bed", bed)

    fill, grassy, placed = [], [], {}
    for s in range(count):
        for g in GAPS:
            i = STRAIGHT * s + g
            for dy in (-4, -2, -1, 0, 1, 3):
                color = grass if green(i) else ballast
                if color == grass and dy == 0:
                    grassy.append(i)

                def lay(i=i, dy=dy, c=color):
                    placed[(i, dy)] = m.add(
                        "3023b", c, at=(x + i, y + dy, z + 1), rot=1
                    )

                fill.append((1, lay))
    for side in (-5, 4):
        for i in range(0, length, 2):
            color = grass if green(i) else ballast
            fill.append(
                (
                    1,
                    lambda i=i, side=side, c=color: m.add(
                        "3023b", c, at=(x + i, y + side, z + 1), rot=1
                    ),
                )
            )
    in_steps(m, f"{title}: ballast and grass between the sleepers", fill)

    end = m.use(
        "track_straight_run",
        at=(x, y, z + 1),
        heading=0,
        count=count,
        color=track,
        title=title,
    )

    ties = []
    for s in range(count):
        for c in SLEEPERS:
            i = STRAIGHT * s + c
            color = (
                "Reddish Brown" if rng.random() < 0.15 + 0.7 * growth(i) else "Black"
            )
            ties.append(
                (
                    3,
                    lambda i=i, color=color: [
                        m.add("2431", color, at=(x + i, y - 2, z + 2)),
                        m.add("3070b", color, at=(x + i, y - 4, z + 2)),
                        m.add("3070b", color, at=(x + i, y + 3, z + 2)),
                    ],
                )
            )
    in_steps(m, f"{title}: worn sleepers", ties)

    if tufts:
        plants = []
        for side in (-5, 4):
            last = -2
            for i in range(length):
                if i - last > 1 and rng.random() < 0.35 * weeds * growth(i):
                    last = i
                    at, spin = (x + i, y + side, z + 2), rng.randrange(4)

                    def tuft(at=at, spin=spin):
                        foot = m.add("3024", grass, at=at)
                        m.attach(
                            "15279", "Bright Green", foot.connector("stud 1"), spin=spin
                        )

                    plants.append((2, tuft))
        # Clumps on the grass between the rails: a round plate on a stud of the middle row, well below the railheads.
        for i in grassy:
            if rng.random() < growth(i):
                plants.append(
                    (
                        1,
                        lambda i=i: m.attach(
                            "6141", "Bright Green", placed[(i, 0)].connector("stud 1")
                        ),
                    )
                )
        in_steps(m, f"{title}: weeds", plants)
    return end


def example(m):
    """One overgrown straight, its dead end at +x."""
    m.use("overgrown_siding", x=0, y=5, z=0, weeds=0.7)
