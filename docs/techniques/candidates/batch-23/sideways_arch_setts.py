# SPDX-License-Identifier: Apache-2.0
"""Sideways arch setts: a cobbled street with no studs showing, made of stacks of 1 x 2 inverted arches laid on their
sides across the road, each stack's studs turned the other way from the next, between curbs of side-stud bricks.

m.use("sideways_arch_setts", x, y, z, length=8, courses=4, seed=1, pattern="alternate", setts=("Light Bluish Gray",
"Dark Bluish Gray"), curb="Dark Bluish Gray", bed="Dark Bluish Gray", title="Setts") builds a street running along x,
`length` studs long (an even number, 2 to 32), from (x, y) with its bottom at z on studs. Along each side runs a curb
one stud wide: a 1 x 8 plate, then bricks, capped with tiles. Between the curbs the bed is 1 x 8 tiles, and on it lie
the setts: for every 2 studs along x, a stack of `courses` (4 or 9) 1 x 2 inverted arches (78666) laid on their sides,
studs pointing across the road, so each arch's smooth side faces up and its curved end shows as the rounded edge of a
sett. The stack is held by its first arch on the side studs of two bricks in one curb; the next stack starts from the
other curb, its studs pointing back, so the rounded ends of neighboring stacks face each other and the rows nest. The
arches sit a quarter plate over the tiles, clear of any studs. The road between the curbs is 5 studs wide for 4
courses, 11 for 9. pattern colors the setts from `setts`: "plain" all the first; "alternate" stack by stack; "random"
arch by arch (seed picks them). The street keeps clear the space above it that a figure or a car needs. Returns the z
of the curbs' top (the setts' top is 1.25 plates lower).
"""

import random

from emmet_dsl.core import in_steps

JOB = "road"
FAMILY = "studs out"
SCALE = ("figure",)
STYLE = ("town", "medieval")

PROVENANCE = """Emmet's own (session E10), written from the method described in Review: 10362 French Cafe from LEGO
Icons (docs/techniques/sources.json s066). Not derived from any model file."""

PARTS = ["78666", "87087", "3005", "3460", "4162"]

HEADROOM = (
    15  # plates of clear space over the road: a figure with a hat and a brick to spare
)
PLATES = {
    8: ("3460", "4162"),
    6: ("3666", "6636"),
    4: ("3710", "2431"),
    2: ("3023b", "3069b"),
}


def _stack(colors):
    def stack(m):
        for i, color in enumerate(colors):
            m.add("78666", color, at=(0, 0, 3 * i), id=f"arch-{i + 1}")

    return stack


def build(
    m,
    x,
    y,
    z,
    length=8,
    courses=4,
    seed=1,
    pattern="alternate",
    setts=("Light Bluish Gray", "Dark Bluish Gray"),
    curb="Dark Bluish Gray",
    bed="Dark Bluish Gray",
    title="Setts",
):
    """The curb plates and bed, the curb bricks, the stacks, then the curb tiles; returns the curbs' top z."""
    if length % 2 or not 2 <= length <= 32:
        raise ValueError(
            f"sideways_arch_setts takes an even length of 2 to 32, not {length}"
        )
    if courses not in (4, 9):
        raise ValueError(f"sideways_arch_setts takes 4 or 9 courses, not {courses}")
    if pattern not in ("plain", "alternate", "random"):
        raise ValueError(
            f'sideways_arch_setts: pattern is "plain", "alternate", or "random", not {pattern!r}'
        )
    rng = random.Random(seed)
    width = round(
        1.2 * courses + 0.2
    )  # the stack plus its last studs, which touch the far curb
    near, far = y, y + 1 + width  # the curbs' rows
    pieces = [(i, min(8, length - i)) for i in range(0, length, 8)]

    bed_parts = []
    for i, n in pieces:
        plate, tile = PLATES[n]
        for row in (near, far):
            bed_parts.append(
                (1, lambda at=(x + i, row, z), p=plate: m.add(p, curb, at=at, rot=1))
            )
        for j in range(width):
            bed_parts.append(
                (
                    1,
                    lambda at=(x + i, y + 1 + j, z), p=tile: m.add(
                        p, bed, at=at, rot=1
                    ),
                )
            )
    in_steps(m, f"{title}: curb plates and bed", bed_parts)

    # Each 2-stud column's stack hangs from the near curb (even columns) or the far one (odd), on side-stud bricks.
    holders, bricks = {}, []
    for c in range(length // 2):
        hold_near = c % 2 == 0
        for row, holding, face in ((near, hold_near, 1), (far, not hold_near, 3)):
            for k in (0, 1):
                at = (x + 2 * c + k, row, z + 1)
                if holding:

                    def put(at=at, face=face, c=c):
                        holders.setdefault(c, []).append(
                            m.add("87087", curb, at=at, rot=face)
                        )

                    bricks.append((1, put))
                else:
                    bricks.append((1, lambda at=at: m.add("3005", curb, at=at)))
    in_steps(m, f"{title}: curb bricks", bricks)

    stacks = []
    for c in range(length // 2):
        if pattern == "plain":
            colors = [setts[0]] * courses
        elif pattern == "alternate":
            colors = [setts[c % len(setts)]] * courses
        else:
            colors = [rng.choice(setts) for _ in range(courses)]
        out = "+y" if c % 2 == 0 else "-y"

        def lay(c=c, colors=tuple(colors), out=out):
            sub = m.submodel(f"{title} stack", _stack(colors))
            studs = [b.connectors(kind="stud", facing=out)[0] for b in holders[c]]
            m.mount(sub, onto=studs, using=["arch-1:anti-stud 3", "arch-1:anti-stud 1"])

        stacks.append((courses, lay))
    in_steps(m, f"{title}: arch stacks", stacks)

    caps = []
    for row in (near, far):
        for i, n in pieces:
            caps.append(
                (
                    1,
                    lambda at=(x + i, row, z + 4), p=PLATES[n][1]: m.add(
                        p, curb, at=at, rot=1
                    ),
                )
            )
    in_steps(m, f"{title}: curb tiles", caps)
    m.keep_clear(
        ((x, y + 1, z + 5), (x + length, y + 1 + width, z + 4 + HEADROOM)),
        "a figure or a car on the street",
    )
    return z + 5


def example(m):
    """A short street of setts on a plate, the stacks in two grays."""
    from emmet_dsl import Plate

    with m.step("Ground"):
        m.fill(Plate, "Dark Bluish Gray", at=(0, 0, 0), size=(8, 8))
    m.use("sideways_arch_setts", x=0, y=0, z=1, length=8)
