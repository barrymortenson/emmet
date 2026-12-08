# SPDX-License-Identifier: Apache-2.0
"""Modern street lamp: a slim City street lamp, a round post on a round foot, a short arm over the street, and the
lamp under the arm's end, looking down, capped with a curved slope.

m.use("modern_street_lamp", x, y, z, height=5, facing="front", color="Dark Bluish Gray", light="Trans-Clear",
title="Street lamp") stands a lamp on a 2 x 2 area from (x, y) (z its top): a 2 x 2 round tile with a center stud for
the foot (18674), a post of 1 x 1 round bricks `height` bricks tall (3 or more) on the foot's center, and at the top a 1
x 2 plate reaching a stud out toward `facing` ("front" is -y, "back" +y, "left" -x, "right" +x), with a round 1 x 1
plate (85861) in `light` under its far end and a curved 2 x 1 slope over it. The post's center is (x + 1, y + 1).
Returns the z of the lamp's top.
"""

JOB = "lamp"
FAMILY = "round parts"
SCALE = ("figure",)
STYLE = ("modern",)

PROVENANCE = """Emmet's own (session E4), written from general building knowledge: a slim street lamp of round parts with
the light hung under a short arm, as current City street scenes stand them along a sidewalk (the 2024 City square
sets show the look). Not derived from any model file."""

PARTS = ["18674", "3062b", "3023b", "85861", "11477"]

# Turns of the cap (a curved 2 x 1 slope, along x at rot 0), by facing, and the arm's cell offset from the post.
FACINGS = {
    "front": (3, (0, -1)),
    "back": (1, (0, 1)),
    "left": (0, (-1, 0)),
    "right": (2, (1, 0)),
}


def build(
    m,
    x,
    y,
    z,
    height=5,
    facing="front",
    color="Dark Bluish Gray",
    light="Trans-Clear",
    title="Street lamp",
):
    """The foot, the post, the arm, the lamp, and the cap; returns the z of the top."""
    if height < 3:
        raise ValueError(
            f"modern_street_lamp takes a height of 3 bricks or more, not {height}"
        )
    if facing not in FACINGS:
        raise ValueError(
            f"modern_street_lamp's facing is one of {', '.join(FACINGS)}, not {facing!r}"
        )
    turn, (dx, dy) = FACINGS[facing]
    with m.step(f"{title}: foot and post"):
        foot = m.add("18674", color, at=(x, y, z))
        post = foot.max[2]
        cx, cy = x + 0.5, y + 0.5
        for i in range(height):
            m.add("3062b", color, at=(cx, cy, post + 3 * i))
        top = post + 3 * height
    with m.step(f"{title}: arm and lamp"):
        # The arm covers the post's top and the cell a stud out: its lowest corner is whichever of the two is lower.
        ax, ay = min(cx, cx + dx), min(cy, cy + dy)
        arm = m.add("3023b", color, at=(ax, ay, top), rot=0 if dx == 0 else 1)
        under = [
            c
            for c in arm.connectors(kind="anti-stud")
            if abs(c.at[0] - (cx + dx + 0.5)) < 0.1
            and abs(c.at[1] - (cy + dy + 0.5)) < 0.1
        ]
        m.attach("85861", light, onto=under[0])
        m.add("11477", color, at=(ax, ay, top + 1), rot=turn)
    return top + 1 + 2


def example(m):
    """A lamp on a sidewalk slab, its arm over the street in front."""
    from emmet_dsl import Plate

    with m.step("Sidewalk"):
        m.fill(Plate, "Light Bluish Gray", at=(0, 0, 0), size=(4, 4))
    m.use("modern_street_lamp", x=1, y=1, z=1)
