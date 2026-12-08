# SPDX-License-Identifier: Apache-2.0
"""Claw bar grille: a classic truck's or luxury car's tall chrome grille, a row of silver claws clipped upright on
handle plates so their curves repeat as vertical grille bars, with a round silver shield on a clip at each side as a
headlight.

m.use("claw_bar_grille", x, y, z, width=6, color="Dark Green", chrome="Pearl Silver", bars="claw", title="Grille")
builds a vehicle's front 2 studs (x to x + 2, its front to -x) across `width` studs (6 or 8, y to y + width) on
chassis studs at z: a 2 x `width` plate, a wall of bricks 3 high along its back row, and on its front row a 1 x 1
round plate with a handle on each stud between the lamps, its handle to the front, carrying a claw in `chrome` clipped
upright, so the claws stand side by side a stud apart as the grille's bars. `bars` is the grille's pattern: "claw"
(a claw on every handle) or "alternate" (claws on every other handle, a plain handle between, a sparser grille). At
each front corner a 1 x 1 brick lifts a plate with a horizontal clip, and on the clip a round shield in `chrome`
faces forward as a headlight. Returns the z of the wall's top, where the hood goes.
"""

from emmet_dsl import Brick, Plate

JOB = "vehicle front"
FAMILY = "bars and clips"
SCALE = ("figure",)
STYLE = ("classic",)

PROVENANCE = """Emmet's own (session E10), written from the method described in LEGO Icons 10290 Pickup Truck and
Hitting the White Curved Slopes: How to Create a Luxury LEGO Car (docs/techniques/sources.json s108, s117). Not derived
from any model file."""

PARTS = ["26047", "16770", "61252", "91884", "3005", "3795", "3034", "3009", "3008"]

BARS = ("claw", "alternate")
UP = 270  # the claw's turn on its handle that stands it upright
FACE = 0  # the shield's turn on its clip that faces it forward


def build(
    m,
    x,
    y,
    z,
    width=6,
    color="Dark Green",
    chrome="Pearl Silver",
    bars="claw",
    title="Grille",
):
    """The plate, the wall, the handles and claws, and the lamps; returns the z of the wall's top."""
    if width not in (6, 8):
        raise ValueError(f"claw_bar_grille takes a width of 6 or 8, not {width}")
    if bars not in BARS:
        raise ValueError(
            f"claw_bar_grille's bars are 'claw' or 'alternate', not {bars!r}"
        )
    with m.step(f"{title}: plate and wall"):
        base = m.add(Plate(2, width), color, at=(x, y, z))
        for r in range(3):
            m.add(Brick(1, width), color, at=(x + 1, y, z + 1 + 3 * r), rot=0)
    front = sorted(
        (c for c in base.connectors(kind="stud", facing="+z") if c.at[0] < x + 1),
        key=lambda c: c.at[1],
    )
    with m.step(f"{title}: handles"):
        handles = [m.attach("26047", "Black", onto=s, spin=2) for s in front[1:-1]]
    with m.step(f"{title}: claws"):
        for k, h in enumerate(handles):
            if bars == "claw" or k % 2 == 0:
                m.attach("16770", chrome, onto=h.connector("bar 1"), spin=UP)
    with m.step(f"{title}: lamps"):
        for s in (front[0], front[-1]):
            post = m.attach("3005", color, onto=s)
            clip = m.attach("61252", "Black", onto=post.connector("stud 1"), spin=2)
            m.attach("91884", chrome, onto=clip.connector("clip 1"), spin=FACE)
    return z + 10


def example(m):
    """The front of a 6-wide classic pickup, a claw grille between round chrome lamps."""
    with m.step("Chassis"):
        m.add(Plate(4, 6), "Black", at=(0, 0, 0), rot=1)
    m.use("claw_bar_grille", x=0, y=0, z=1, width=6)
