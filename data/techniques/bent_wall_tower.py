# SPDX-License-Identifier: Apache-2.0
"""Bent wall tower: a big round brick tower whose courses are straight runs of 1 x 2 bricks in running bond, flexed
into a circle by the small play in every stud joint, so it reads truly round with no round bricks or hinges.

m.use("bent_wall_tower", x, y, z, rows=3, bricks=72, color="Tan", band="Dark Tan", band_every=0, top="crenels",
title="Tower") stands a hollow round tower centered on (x, y), standing at height z on a
smooth (tiled) floor, since its bricks are off the stud grid. Each course is a ring of
`bricks` 1 x 2 bricks end to end, each turned 360/bricks degrees from the last, their inside corners touching; each
course is set half a brick round from the one below, so every brick bridges a joint of the course under it, which
is what lets the joints flex. `bricks` is even, 64 to 96: the fewer, the smaller the tower and the more each joint
has to give (72 bricks make a tower about 46 studs across; under 64 the joints would bend further than the plastic
does). Every `band_every`-th course (0 for none) is in `band`, a stripe round the tower. top: "flat" a 1 x 2 tile on
every brick, "studs" leaves the last course open, "crenels" a brick and a tile on every other brick. rows is 1 to 12.
Returns the z of the wall's top (under the crenels).
"""

import math

JOB = "tower"
FAMILY = "bonded bricks"
SCALE = ("figure",)
STYLE = ("medieval", "fantasy")

PROVENANCE = """Emmet's own (session E10), written from the method described in Squaring the Circle: Building Round
Shapes Using LEGO (docs/techniques/sources.json s039). Not derived from any model file."""

PARTS = ["3004", "3069b"]


def build(
    m,
    x,
    y,
    z,
    rows=3,
    bricks=72,
    color="Tan",
    band="Dark Tan",
    band_every=0,
    top="crenels",
    title="Tower",
):
    """The courses and the top; returns the z of the wall's top."""
    if not 1 <= rows <= 12:
        raise ValueError(f"bent_wall_tower takes 1 to 12 rows, not {rows}")
    if not 64 <= bricks <= 96 or bricks % 2:
        raise ValueError(
            f"bent_wall_tower takes an even number of bricks a course, 64 to 96, not {bricks}"
        )
    if band_every < 0:
        raise ValueError(f"bent_wall_tower's band_every is 0 or more, not {band_every}")
    if top not in ("flat", "studs", "crenels"):
        raise ValueError(
            f"bent_wall_tower's top is 'flat', 'studs', or 'crenels', not {top!r}"
        )
    cx, cz = 20.0 * y, -20.0 * x  # the center in LDraw's x and z
    step = 2 * math.pi / bricks
    radius = 20.0 / math.sin(step / 2)  # LDU to each inside corner

    def ring(part, tint, top_z, shift, which, label):
        which = list(which)
        parts = math.ceil(len(which) / 8)
        for c0 in range(0, len(which), 8):
            with m.step(f"{title}, {label} ({c0 // 8 + 1} of {parts})"):
                for i in which[c0 : c0 + 8]:
                    a0, a1 = (i + shift) * step, (i + 1 + shift) * step
                    x0, z0 = cx + radius * math.sin(a0), cz + radius * math.cos(a0)
                    x1, z1 = cx + radius * math.sin(a1), cz + radius * math.cos(a1)
                    tx, tz = (x1 - x0) / 40, (z1 - z0) / 40
                    nx, nz = -tz, tx  # outward
                    ox, oz = x0 + 20 * tx + 10 * nx, z0 + 20 * tz + 10 * nz
                    r = [round(v, 6) for v in (tx, 0, nx, 0, 1, 0, tz, 0, nz)]
                    m.add_raw(
                        part, tint, [round(ox, 6), -8.0 * top_z, round(oz, 6), *r]
                    )

    zc = z
    for r in range(rows):
        tint = band if band_every and r % band_every == band_every - 1 else color
        ring("3004", tint, zc + 3, 0.5 * (r % 2), range(bricks), f"course {r + 1}")
        zc += 3
    shift = 0.5 * (rows % 2)
    if top == "flat":
        ring("3069b", color, zc + 1, 0.5 * ((rows - 1) % 2), range(bricks), "top tiles")
    elif top == "crenels":
        ring("3004", color, zc + 3, shift, range(0, bricks, 2), "merlons")
        ring("3069b", color, zc + 4, shift, range(0, bricks, 2), "merlon tiles")
    return zc


def example(m):
    """A ring of three courses."""
    m.use("bent_wall_tower", x=24, y=24, z=0, rows=3)
