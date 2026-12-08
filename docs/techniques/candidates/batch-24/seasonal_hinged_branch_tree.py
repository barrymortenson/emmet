# SPDX-License-Identifier: Apache-2.0
"""Seasonal hinged branch tree: a tree on a round base whose branches ride on click hinges, each tilted up at its own
angle for an irregular outline, its leaves in the colors of a season.

m.use("seasonal_hinged_branch_tree", x, y, z, tiers=2, season="summer", seed=1, title="Tree") builds, over the 8 x 8
square from (x, y), on the studs at height z: a round 8 x 8 plate, a trunk of 2 x 2 round bricks in its middle, and
`tiers` tiers of branches (1 to 3), each tier two branches pointing opposite ways, the next tier turned a quarter. Each
branch is built apart: a locking hinge plate with a single finger on its end, a 1 x 4 plate along it, and a bunch of
leaves (Plant Leaves 4 x 3) on its tip; it clicks into a dual-finger hinge plate on the trunk and tilts up 20 to 45
degrees (seed picks each), so no two branches sit alike. Two bricks more of trunk and a crown of two bunches of
leaves top it. season sets the leaves:
"summer" (green and dark green), "autumn" (orange, red, yellow, and dark orange, mixed), "winter" (white, the snow on
bare branches), or "spring" (lime, with now and then a bunch of bright pink blossom). Returns the z of the crown's top.
"""

import random

from emmet_dsl.core import in_steps

JOB = "tree"
FAMILY = "hinges"
SCALE = ("figure",)
STYLE = ("any",)

PROVENANCE = """Emmet's own (session E10), written from the method described in Build a LEGO Tree (docs/techniques/
sources.json s080). Not derived from any model file."""

PARTS = ["74611", "6143", "3022", "54657", "44301a", "3710", "2423"]

WOOD = "Reddish Brown"
SEASONS = {
    "summer": ("Green", "Green", "Dark Green"),
    "autumn": ("Orange", "Red", "Yellow", "Dark Orange"),
    "winter": ("White",),
    "spring": ("Lime", "Lime", "Bright Pink"),
}


def _branch(m, leaves):
    """One branch in its own frame: the hinge plate (its finger at +y), a 1 x 4 plate along it to -y, leaves on the
    tip."""
    with m.step("Branch"):
        m.add("44301a", WOOD, at=(0, 0, 0), id="hinge")
        arm = m.add("3710", WOOD, at=(0, -2, 1))
        tip = sorted(arm.connectors(kind="stud"), key=lambda c: c.at[1])[0]
        m.attach("2423", leaves, onto=tip)


def build(
    m,
    x,
    y,
    z,
    tiers=2,
    season="summer",
    seed=1,
    title="Tree",
):
    """The base, the trunk, the hinged branches, and the crown; returns the z of the crown's top."""
    if tiers not in (1, 2, 3):
        raise ValueError(f"seasonal_hinged_branch_tree takes 1 to 3 tiers, not {tiers}")
    if season not in SEASONS:
        raise ValueError(
            f"seasonal_hinged_branch_tree: season is one of {', '.join(SEASONS)}, not {season!r}"
        )
    rng = random.Random(seed)
    colors = SEASONS[season]
    tx, ty = x + 3, y + 3  # the trunk's corner
    with m.step(f"{title}, base and trunk"):
        m.add("74611", "Green" if season != "winter" else "White", at=(x, y, z))
        m.add("6143", WOOD, at=(tx, ty, z + 1))
        m.add("6143", WOOD, at=(tx, ty, z + 4))
    h = z + 7
    for t in range(tiers):
        hinges = []
        with m.step(f"{title}, tier {t + 1}, trunk"):
            if t % 2 == 0:
                # Two hinge plates side by side, fingers out to -y and +y.
                hinges.append(m.add("54657", WOOD, at=(tx, ty - 0.8, h), rot=2))
                hinges.append(m.add("54657", WOOD, at=(tx + 1, ty, h), rot=0))
            else:
                hinges.append(m.add("54657", WOOD, at=(tx - 0.8, ty, h), rot=1))
                hinges.append(m.add("54657", WOOD, at=(tx, ty + 1, h), rot=3))
            trunk = m.add("6143", WOOD, at=(tx, ty, h + 1))
        with m.step(f"{title}, tier {t + 1}, branches"):
            for hp in hinges:
                sub = m.submodel("Branch", _branch, leaves=rng.choice(colors))
                tilt = -rng.choice((20, 30, 35, 45))  # negative tilts the branch up
                m.hinge(
                    sub,
                    onto=hp.connector("fingers 1"),
                    using="hinge:fingers 1",
                    angle=tilt,
                )
        h += 4
    with m.step(f"{title}, crown"):
        m.add("6143", WOOD, at=(tx, ty, h))
        trunk = m.add("6143", WOOD, at=(tx, ty, h + 3))
        studs = trunk.connectors(kind="stud")
        low = m.attach("2423", rng.choice(colors), onto=studs[0], spin=0)
        high = m.attach("2423", rng.choice(colors), onto=studs[-1], spin=1)
    return max(low.max[2], high.max[2])


def example(m):
    """A two-tier tree in summer."""
    m.use("seasonal_hinged_branch_tree", x=0, y=0, z=0, tiers=2)
