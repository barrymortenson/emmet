# SPDX-License-Identifier: Apache-2.0
"""Wrought-iron railing: a black railing on a low stone plinth, its uprights long skeleton legs standing on the
plinth's studs, a bar through the clips at their tops, and scrolled finials on bar tubes clipped to that bar.

m.use("wrought_iron_railing", x, y, z, length=8, axis="x", plinth=1, finial="scroll", stone="Light Bluish Gray",
title="Railing") builds, on the studs at height z, along the axis ("x" or "y") from (x, y), one stud deep: a plinth of
1-wide bricks `plinth` courses tall (1 or 2, joints staggered), then an upright on every stud of it (Minifig Skeleton
Leg Long, 23769, black), with a 4L bar through the clips at their tops, one bar each 4 studs. length: 4 to 16, a
multiple of 4. finial picks the ornament on top: "scroll" (the default) stands a bar tube with clip (11090) on the bar
a stud in from each end of every 4-stud run and puts an elaborate horn ornament (11437) in each, turned in the plane of
the railing so the pairs either side of a joint face each other like scrollwork; "crest" stands one tube with
a horn ornament in the middle of each run; "plain" leaves the bar bare. stone: the
plinth's color. Returns the z of the bar's top, with .finial_top (the top of the finials, or the bar's top when
plain).
"""

from emmet_dsl import Rot
from emmet_dsl.core import fit, in_steps

JOB = "fence"
FAMILY = "bars and clips"
SCALE = ("figure",)
STYLE = ("town", "medieval", "fantasy")

PROVENANCE = """Emmet's own (session E10), written from the method described in The New Black: Fences and Fence Designs
(docs/techniques/sources.json s057, s058). Not derived from any model file."""

PARTS = ["3010", "3008", "3009", "3004", "3622", "23769", "30374", "11090", "11437"]

IRON = "Black"
FINIALS = {
    "scroll": [
        (1, "11437", 1),
        (3, "11437", 3),
    ],  # (studs into the run, ornament, its turn in the tube)
    "crest": [(2, "11437", 1)],
    "plain": [],
}
BRICKS = {8: "3008", 6: "3009", 4: "3010", 3: "3622", 2: "3004"}


def _course(length, first):
    """Brick lengths for one plinth course: `first` long to start (a running bond), then the longest that fit."""
    out, left = ([first] if first else []), length - (first or 0)
    while left:
        n = next(n for n in (8, 6, 4, 3, 2) if n <= left and left - n != 1)
        out.append(n)
        left -= n
    return out


def build(
    m,
    x,
    y,
    z,
    length=8,
    axis="x",
    plinth=1,
    finial="scroll",
    stone="Light Bluish Gray",
    title="Railing",
):
    """The plinth, the uprights, the bars, and the finials; returns the z of the bar's top, with .finial_top."""
    if length % 4 or not 4 <= length <= 16:
        raise ValueError(
            f"wrought_iron_railing takes a length of 4 to 16, a multiple of 4, not {length}"
        )
    if axis not in ("x", "y"):
        raise ValueError(f'wrought_iron_railing: axis must be "x" or "y", not {axis!r}')
    if plinth not in (1, 2):
        raise ValueError(
            f"wrought_iron_railing takes a plinth of 1 or 2 courses, not {plinth}"
        )
    if finial not in FINIALS:
        raise ValueError(
            f"wrought_iron_railing: finial is one of {', '.join(FINIALS)}, not {finial!r}"
        )
    along_x = axis == "x"
    turn = 1 if along_x else 0  # a 1-wide brick or an upright, along the run

    def at(u, v=0.0, h=0.0):
        """u studs along the run, v across it, h plates up."""
        return (x + u, y + v, z + h) if along_x else (x + v, y + u, z + h)

    for k in range(plinth):
        actions, u = [], 0
        for n in _course(length, 2 if k % 2 else None):
            actions.append(
                (
                    1,
                    lambda u=u, n=n, k=k: m.add(
                        BRICKS[n], stone, at=at(u, 0, 3 * k), rot=turn
                    ),
                )
            )
            u += n
        in_steps(m, f"{title}, plinth course {k + 1}", actions)
    base = 3 * plinth
    in_steps(
        m,
        f"{title}, uprights",
        [
            (1, lambda u=u: m.add("23769", IRON, at=at(u + 0.1, 0.1, base), rot=turn))
            for u in range(length)
        ],
    )
    rail = (
        base + 6.25
    )  # the bar's bottom: the clips' middle is 6.75 plates over the plinth
    with m.step(f"{title}, bars"):
        for s in range(0, length, 4):
            if along_x:
                m.add("30374", IRON, at=at(s, 0.3, rail), rot=Rot(y=90))
            else:
                m.add("30374", IRON, at=at(s, 0.3, rail), rot=Rot(x=-90))
    top = z + rail + 1
    finial_top = top
    actions = []
    for s in range(0, length, 4):
        for u, part, twist in FINIALS[finial]:

            def add(u=s + u, part=part, twist=twist):
                tube_at = at(u - 0.3125, 0.1276, rail - 0.00375)
                if not along_x:
                    tube_at = (x + 0.1276, y + u - 0.3125, z + rail - 0.00375)
                tube = m.add(
                    "11090",
                    IRON,
                    at=tube_at,
                    rot=Rot(x=180) if along_x else Rot(x=180, z=90),
                )
                spin = twist if along_x else (twist + 1) % 4
                return m.attach(
                    part, IRON, onto=tube.connector("bar-holder 1"), spin=spin
                )

            actions.append((2, add))
    tops = []
    if actions:
        in_steps(
            m,
            f"{title}, finials",
            [(n, lambda a=a: tops.append(a().max[2])) for n, a in actions],
        )
        finial_top = max(tops)
    return fit(top, finial_top=finial_top)


def example(m):
    """An 8-stud railing with scrolled finials on a one-course plinth."""
    m.use("wrought_iron_railing", x=0, y=0, z=0, length=8)
