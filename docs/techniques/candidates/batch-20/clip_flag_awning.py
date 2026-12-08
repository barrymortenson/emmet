# SPDX-License-Identifier: Apache-2.0
"""Clip flag awning: a thin, fabric-like shop awning, a row of 2 x 2 flags clipped side by side on handle bars over a
window and tipped out from the wall.

m.use("clip_flag_awning", x, y, z, flags=3, angle=50, edge="square", pattern="alternate", color="Red",
second="White", plate="Dark Bluish Gray", ground=None, title="Flag awning") lays a course of Plates 1 x 2 with Handle
(48336) on top of a front wall (its face to -y, its row of studs at y) at height z, flags + 1 of them from x, their bars
along the wall half a stud in front of its face. `flags` flags 2 x 2 (2 to 8) clip on, each with one clip on one bar
and its other clip on the next, so they hang edge to edge across the wall, 2 studs each, from x + 1.2, and tip out
from the wall by `angle` degrees (0 hangs straight down, 90 sticks straight out; 30 to 80). edge picks the flag:
"square" for a straight front edge, or "trapezoid" for a cut, pennant-like one. pattern colors them: "plain" (all
`color`), "alternate" (`color` and `second` in turn, a stripe a flag), or "ends" (`second` at both ends, `color`
between). With ground (the z of the floor under it) it refuses a front edge lower than 5 bricks over it
(docs/spec/building-rules.md, rule 1). It takes 2 x (flags + 1) studs of the wall's top and returns the z of the
course's top, for the wall to go on above, with .underside (the z of the flags' lowest edge).
"""

import math

from emmet_dsl import Rot, frame
from emmet_dsl.core import HEADROOM, fit, in_steps

JOB = "awning"
FAMILY = "bars and clips"
SCALE = ("figure",)
STYLE = ("town",)

PROVENANCE = """Emmet's own (session E10), written from the method described in LEGO Icons Winter Village Collection
10308: Holiday Main Street [Review] (docs/techniques/sources.json s027). Not derived from any model file."""

PARTS = ["48336", "80326", "80324"]

FLAGS = {"square": "80326", "trapezoid": "80324"}
FLAG = (2.7, 0.746, 5.0)  # a flag's footprint at rot=0, in studs, studs, plates
CLIP = (
    2.5,
    0.373,
    0.0,
)  # its first clip's start, from that footprint's corner; the second is 4 plates up
REACH = 2.5  # how far the flag reaches from its clips' axis, in studs
BAR_OUT = 0.5  # the handle's bar, in front of the wall's face, in studs
BAR_UP = 0.75  # and over the plate's bottom, in plates


def _corner(size, point, rot, target):
    """The footprint corner that puts `point` (from the part's corner at rot=0, in studs and plates) on `target`, with
    the part turned by `rot`."""
    r = frame.rotation(rot.x, rot.y, rot.z)
    scale = (1.0, 1.0, 0.4)  # plates to studs, so the turn works in one unit

    def turn(p):
        q = [p[i] * scale[i] for i in range(3)]
        return [sum(r[i][k] * q[k] for k in range(3)) for i in range(3)]

    corners = [
        turn((a, b, c))
        for a in (0, size[0])
        for b in (0, size[1])
        for c in (0, size[2])
    ]
    lo = [min(c[i] for c in corners) for i in range(3)]
    p = turn(point)
    return tuple(target[i] - (p[i] - lo[i]) / scale[i] for i in range(3))


def _colors(pattern, flags, color, second):
    if pattern == "plain":
        return [color] * flags
    if pattern == "alternate":
        return [color if k % 2 == 0 else second for k in range(flags)]
    return [second if k in (0, flags - 1) else color for k in range(flags)]


def build(
    m,
    x,
    y,
    z,
    flags=3,
    angle=50,
    edge="square",
    pattern="alternate",
    color="Red",
    second="White",
    plate="Dark Bluish Gray",
    ground=None,
    title="Flag awning",
):
    """The handle course and the flags; returns the z of the course's top."""
    if not 2 <= flags <= 8:
        raise ValueError(f"clip_flag_awning takes 2 to 8 flags, not {flags}")
    if not 30 <= angle <= 80:
        raise ValueError(
            f"clip_flag_awning's angle is 30 to 80 degrees out from the wall, not {angle}"
        )
    if edge not in FLAGS:
        raise ValueError(
            f'clip_flag_awning: edge is "square" or "trapezoid", not {edge!r}'
        )
    if pattern not in ("plain", "alternate", "ends"):
        raise ValueError(
            f'clip_flag_awning: pattern is "plain", "alternate", or "ends", not {pattern!r}'
        )
    bar_z = z + BAR_UP
    underside = bar_z - REACH * math.cos(math.radians(angle)) / 0.4 - 0.5
    if ground is not None and underside < ground + HEADROOM - 1e-6:
        raise ValueError(
            f"clip_flag_awning's flags come down to z={underside:g}, under {ground + HEADROOM:g} "
            f"(5 bricks over the ground, the least a figure walks under): hang it at "
            f"z={z + math.ceil(ground + HEADROOM - underside):g} or more, or tip it out further"
        )
    in_steps(
        m,
        f"{title}: handle plates",
        [
            (1, lambda k=k: m.add("48336", plate, at=(x + 2 * k, y - 0.8, z), rot=3))
            for k in range(flags + 1)
        ],
    )
    # Turned so the clips run along x and the flag hangs from them down and out to -y, `angle` from straight down.
    turn = Rot(x=90, y=angle - 90, z=90)
    part = FLAGS[edge]
    shades = _colors(pattern, flags, color, second)
    in_steps(
        m,
        f"{title}: flags",
        [
            (
                1,
                lambda k=k: m.add(
                    part,
                    shades[k],
                    at=_corner(FLAG, CLIP, turn, (x + 2 * k + 1.2, y - BAR_OUT, bar_z)),
                    rot=turn,
                ),
            )
            for k in range(flags)
        ],
    )
    return fit(z + 1, underside=underside)


def example(m):
    """A shop wall seven bricks tall with a window, a red and white flag awning over it, and the wall going on above."""
    from emmet_dsl import Brick, Plate

    with m.step("Ground"):
        m.fill(Plate, "Dark Bluish Gray", at=(0, -4, 0), size=(8, 5))
    for r in range(7):
        with m.step(f"Wall, row {r + 1}"):
            if 1 <= r <= 5:
                m.row(Brick, "Tan", at=(0, 0, 1 + 3 * r), length=2)
                m.row(Brick, "Tan", at=(6, 0, 1 + 3 * r), length=2)
            else:
                m.row(
                    Brick,
                    "Tan",
                    at=(0, 0, 1 + 3 * r),
                    length=8,
                    first=None if r % 2 == 0 else 2,
                )
    top = m.use("clip_flag_awning", x=0, y=0, z=22, ground=1)
    with m.step("Wall, row 8"):
        m.row(Brick, "Tan", at=(0, 0, top), length=8)
