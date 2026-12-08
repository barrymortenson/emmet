# SPDX-License-Identifier: Apache-2.0
"""Fur collar topiary: a shaggy, tiered, rounded shrub of green minifigure fur collars threaded on a column of round
plates, each collar turned from the one below, capped with a green bubble-hair ball.

m.use("fur_collar_topiary", x, y, z, layers=4, base="pot", cap="ball", seed=1, title="Topiary") builds a topiary
whose stem stands over the stud at (x, y) (its 1 x 1 cell), on the studs at height z. base: "pot" (the default) sets
it in a pot first, a reddish brown 2 x 2 round brick over the 2 x 2 from (x, y) with a dark orange 2 x 2 jumper plate
of soil on it, the stem on the jumper's middle stud (half a stud over, so the pot's middle); "ground" stands the stem
straight on the stud. The stem is a reddish brown 1 x 1 round brick; on it `layers` (2 to 6) green fur collars
(Minifig Collar Fur, 26066), each round the stud of a pair of green 1 x 1 round plates and clamped by the next, each
turned a quarter, a half, or three quarters from the one below (seed picks), so the tiers bristle every way. cap:
"ball" (the default) tops it with a green afro hair piece (87995), a clipped round head; "lime" the same in lime; "bare"
ends with the last pair of plates. Keep a stud of clear air round it on every side for the collars. Returns the z of
its top.
"""

import random

from emmet_dsl.core import in_steps

JOB = "plant"
FAMILY = "plant parts"
SCALE = ("figure",)
STYLE = ("town", "fantasy")

PROVENANCE = """Emmet's own (session E10), written from the method described in Lush Landscaping: A Builder's Part Guide
to LEGO Foliage (docs/techniques/sources.json s081). Not derived from any model file."""

PARTS = ["3941", "87580", "3062b", "6141", "26066", "87995"]

# Where a fur collar's neck (its LDraw origin) is from the corner of its box at rot 0, in studs, studs, and plates; its
# box is 2.195 x 2.611 studs.
NECK = (1.2885, 1.315, 1.459)
BOX = (2.195, 2.611)
HAIR_NECK = (1.159, 1.095, 2.428)  # the afro's stud socket from its box's corner


def _collar_at(cx, cy, h, turn):
    """The corner for a collar whose neck goes at (cx, cy, h), turned `turn` quarter turns."""
    ox, oy, oz = NECK
    w, d = BOX
    ox, oy = [(ox, oy), (d - oy, ox), (w - ox, d - oy), (oy, w - ox)][turn]
    return (cx - ox, cy - oy, h - oz)


def build(
    m,
    x,
    y,
    z,
    layers=4,
    base="pot",
    cap="ball",
    seed=1,
    title="Topiary",
):
    """The pot, the stem, the collars, and the cap; returns the z of the top."""
    if not 2 <= layers <= 6:
        raise ValueError(f"fur_collar_topiary takes 2 to 6 layers, not {layers}")
    if base not in ("pot", "ground"):
        raise ValueError(f'fur_collar_topiary: base is "pot" or "ground", not {base!r}')
    if cap not in ("ball", "lime", "bare"):
        raise ValueError(
            f'fur_collar_topiary: cap is "ball", "lime", or "bare", not {cap!r}'
        )
    rng = random.Random(seed)
    h = z
    cx, cy = x + 0.5, y + 0.5
    if base == "pot":
        with m.step(f"{title}, pot"):
            m.add("3941", "Reddish Brown", at=(x, y, z))
            m.add("87580", "Dark Orange", at=(x, y, z + 3))
        h, cx, cy = z + 4, x + 1, y + 1
    with m.step(f"{title}, stem"):
        m.add("3062b", "Reddish Brown", at=(cx - 0.5, cy - 0.5, h))
    h += 3
    turn = rng.randrange(4)

    def layer(h, turn):
        m.add("26066", "Green", at=_collar_at(cx, cy, h, turn), rot=turn)
        m.add("6141", "Green", at=(cx - 0.5, cy - 0.5, h))
        m.add("6141", "Green", at=(cx - 0.5, cy - 0.5, h + 1))

    actions = []
    for k in range(layers):
        actions.append((3, lambda h=h, turn=turn: layer(h, turn)))
        h += 2
        turn = (turn + rng.choice((1, 2, 3))) % 4
    in_steps(m, f"{title}, collars", actions)
    top = h
    if cap != "bare":
        with m.step(f"{title}, cap"):
            hx, hy, hz = HAIR_NECK
            hair = m.add(
                "87995",
                "Green" if cap == "ball" else "Lime",
                at=(cx - hx, cy - hy, h - hz),
            )
            top = hair.max[2]
    return top


def example(m):
    """A four-tier topiary in a pot."""
    m.use("fur_collar_topiary", x=0, y=0, z=0, layers=4)
