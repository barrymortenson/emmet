# SPDX-License-Identifier: Apache-2.0
"""Birch stud shooter: a slender birch, its white trunk a stack of stud shooters plugged end to end so it reads ringed
and knotted, a dark trigger at each joint for the birch's black marks, under a light crown of small leaf sprays.

m.use("birch_stud_shooter", x, y, z, height=4, crown="lime", seed=1, title="Birch") builds, on the stud at (x, y)
height z: a white 1 x 1 plate, then `height` white stud shooters (Minifig Gun Shooting Blaster, 15391; 3 to 7) each
plugged into the one below by its stud, turned a quarter or more from it at random so the grips stick out round the
trunk like the stubs of lost branches; from the second up each carries a dark bluish gray trigger (15392) on its
fingers, a dark mark at every joint. On the top stud stand three sprays of leaves (Plant Leaves 4 x 3), each on the
one below and turned a quarter more, an airy crown. crown: "lime" (lime and yellow), "gold" (yellow and bright light
yellow, autumn), or "summer" (green and lime). The tree needs about 3 x 3 studs of clear air round its stud. Returns
the z of the crown's top.
"""

import random

from emmet_dsl.core import in_steps

JOB = "tree"
FAMILY = "round parts"
SCALE = ("figure",)
STYLE = ("any",)

PROVENANCE = """Emmet's own (session E10), written from the method described in LEGO Tips & Bricks, Part 2: Tree
Techniques Handbook Review (docs/techniques/sources.json s077). Not derived from any model file."""

PARTS = ["3024", "15391", "15392", "2423"]

CROWNS = {
    "lime": ("Lime", "Lime", "Yellow"),
    "gold": ("Yellow", "Bright Light Yellow"),
    "summer": ("Green", "Lime"),
}


def build(
    m,
    x,
    y,
    z,
    height=4,
    crown="lime",
    seed=1,
    title="Birch",
):
    """The foot, the trunk of stud shooters, the marks, and the crown; returns the z of the crown's top."""
    if not 3 <= height <= 7:
        raise ValueError(
            f"birch_stud_shooter takes a height of 3 to 7 stud shooters, not {height}"
        )
    if crown not in CROWNS:
        raise ValueError(
            f"birch_stud_shooter: crown is one of {', '.join(CROWNS)}, not {crown!r}"
        )
    rng = random.Random(seed)
    leaves = CROWNS[crown]
    trunk = []

    def foot():
        trunk.append(m.add("3024", "White", at=(x, y, z)))

    def shooter(k, spin):
        below = trunk[-1].connector("stud 1")
        part = m.attach("15391", "White", onto=below, using="anti-stud 1", spin=spin)
        trunk.append(part)
        if k:
            m.attach("15392", "Dark Bluish Gray", onto=part.connector("fingers 1"))

    spins, spin = [], 0
    for _ in range(height):
        spins.append(spin)
        spin = (spin + rng.choice((1, 2, 3))) % 4
    in_steps(
        m,
        f"{title}, trunk",
        [(1, foot)]
        + [
            (2 if k else 1, lambda k=k, s=s: shooter(k, s)) for k, s in enumerate(spins)
        ],
    )
    tops = []
    with m.step(f"{title}, crown"):
        onto = trunk[-1].connector("stud 1")
        turn = rng.randrange(4)
        for k in range(3):
            spray = m.attach("2423", rng.choice(leaves), onto=onto, spin=(turn + k) % 4)
            tops.append(spray.max[2])
            onto = spray.connector("stud 3")
    return max(tops)


def example(m):
    """A birch four stud shooters tall on a small green plate."""
    with m.step("Ground"):
        m.add("3031", "Green", at=(0, 0, 0))
    m.use("birch_stud_shooter", x=1, y=1, z=1, height=4)
