# SPDX-License-Identifier: Apache-2.0
"""Striated sideways slope rock: a rock face in horizontal layers like shale or sandstone, curved slopes and cheese
slopes laid on their sides on studs-out bricks, course after course, each course a band of its own color.

m.use("striated_sideways_slope_rock", x, y, z, length=8, courses=4, side="front", strata="gray and tan", seed=1,
title="Strata") builds a rock face `length` studs (4 to 16, even) along x from (x, y), one stud deep (y to y + 1), on
the studs at height z: `courses` courses (2 to 6) of bricks with studs on one side (1 x 4 and 1 x 2, their joints
staggered course to course), the side studs facing out (side "front" faces -y, "back" +y). On each course's side
studs lie curved slopes 2 x 1 and 1 x 2 cheese slopes turned on their sides, each one's curve or slope running left or
right at random, with a 1 x 1 cheese slope where a single stud is left, so the course reads as one long ledge of
rock. Each course takes the next color of the strata in turn, now and then a piece in its neighbor's color, and the
half plate of brick showing between courses draws the bedding lines. strata: "gray and tan" (dark bluish gray, light
bluish gray, dark tan), "shale" (dark bluish gray, black, light bluish gray), or "sandstone" (dark tan, tan,
reddish brown). The top is closed with tiles and a few cheese slopes. seed picks the pieces, their turns, and the
odd colors. Returns the z of the top's tiles.
"""

import random

from emmet_dsl.core import in_steps

JOB = "rock"
FAMILY = "studs out"
SCALE = ("figure",)
STYLE = ("any",)

PROVENANCE = """Emmet's own (session E10), written from the method described in LEGO Rockwork Techniques: Let's Get
Rocking! (docs/techniques/sources.json s072). Not derived from any model file."""

PARTS = ["30414", "11211", "11477", "85984", "54200", "2431", "3069b", "3070b"]

STRATA = {  # the core's color, then the bands' colors in turn
    "gray and tan": (
        "Dark Bluish Gray",
        ("Dark Bluish Gray", "Light Bluish Gray", "Dark Tan"),
    ),
    "shale": ("Black", ("Dark Bluish Gray", "Black", "Light Bluish Gray")),
    "sandstone": ("Reddish Brown", ("Dark Tan", "Tan", "Reddish Brown")),
}


def build(
    m,
    x,
    y,
    z,
    length=8,
    courses=4,
    side="front",
    strata="gray and tan",
    seed=1,
    title="Strata",
):
    """The courses of side-stud bricks, the sideways slopes on them, and the top; returns the z of the top."""
    if length % 2 or not 4 <= length <= 16:
        raise ValueError(
            f"striated_sideways_slope_rock takes an even length of 4 to 16, not {length}"
        )
    if not 2 <= courses <= 6:
        raise ValueError(
            f"striated_sideways_slope_rock takes 2 to 6 courses, not {courses}"
        )
    if side not in ("front", "back"):
        raise ValueError(
            f'striated_sideways_slope_rock: side is "front" or "back", not {side!r}'
        )
    if strata not in STRATA:
        raise ValueError(
            f"striated_sideways_slope_rock: strata is one of {', '.join(STRATA)}, not {strata!r}"
        )
    core, bands = STRATA[strata]
    rng = random.Random(seed)
    out = "-y" if side == "front" else "+y"
    rot = 3 if side == "front" else 1
    for k in range(courses):
        h = z + 3 * k
        sizes, left = ([2] if k % 2 else []), length - (2 if k % 2 else 0)
        sizes += [4] * (left // 4) + ([2] if left % 4 else [])
        bricks, u = [], 0

        def lay(u, n, h=h):
            bricks.append(
                m.add("30414" if n == 4 else "11211", core, at=(x + u, y, h), rot=rot)
            )

        actions = []
        for n in sizes:
            actions.append((1, lambda u=u, n=n: lay(u, n)))
            u += n
        in_steps(m, f"{title}, course {k + 1}", actions)
        studs = sorted(
            (c for b in bricks for c in b.connectors(kind="stud", facing=out)),
            key=lambda c: c.at[0],
        )
        band = bands[k % len(bands)]
        pieces, i = [], 0
        while i < len(studs):
            color = band if rng.random() > 0.15 else rng.choice(bands)
            n = 1 if i == len(studs) - 1 else rng.choice((2, 2, 2, 1))
            if n == 1:
                pieces.append(
                    lambda s=studs[i], c=color: m.attach(
                        "54200", c, onto=s, spin=rng.randrange(4)
                    )
                )
            elif rng.random() < 0.6:
                # A curved slope by its first stud: turned one way it covers this stud and the next, the other way it
                # takes the next stud as its first.
                if rng.random() < 0.5:
                    pieces.append(
                        lambda s=studs[i], c=color: m.attach(
                            "11477", c, onto=s, using="anti-stud 1", spin=2
                        )
                    )
                else:
                    pieces.append(
                        lambda s=studs[i + 1], c=color: m.attach(
                            "11477", c, onto=s, using="anti-stud 1", spin=0
                        )
                    )
            else:
                pair = [studs[i], studs[i + 1]]
                if rng.random() < 0.5:
                    pair.reverse()
                pieces.append(lambda p=pair, c=color: m.attach("85984", c, onto=p))
            i += n
        in_steps(m, f"{title}, band {k + 1}", [(1, p) for p in pieces])
    top = z + 3 * courses
    actions, u = [], 0
    while u < length:
        if rng.random() < 0.3:
            c = rng.choice(bands)
            actions.append(
                (
                    1,
                    lambda u=u, c=c: m.add(
                        "54200", c, at=(x + u, y, top), rot=rng.randrange(4)
                    ),
                )
            )
            u += 1
        else:
            n = 4 if length - u >= 4 and rng.random() < 0.6 else min(2, length - u)
            part = {4: "2431", 2: "3069b", 1: "3070b"}[n]
            turn = 1 if n > 1 else 0
            actions.append(
                (
                    1,
                    lambda u=u, part=part, turn=turn: m.add(
                        part, core, at=(x + u, y, top), rot=turn
                    ),
                )
            )
            u += n
    in_steps(m, f"{title}, top", actions)
    return top + 1


def example(m):
    """A face 8 studs long and four courses high, in gray and tan bands, on a plate."""
    from emmet_dsl import Plate

    with m.step("Ground"):
        m.fill(Plate, "Dark Bluish Gray", at=(0, -2, 0), size=(8, 4))
    m.use("striated_sideways_slope_rock", x=0, y=1, z=1, length=8, courses=4)
