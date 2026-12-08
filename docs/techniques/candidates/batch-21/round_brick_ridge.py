# SPDX-License-Identifier: Apache-2.0
"""Round brick ridge: a beaded ridge line, a row of 1 x 1 round bricks along a roof's peak with a round tile capping
each end.

m.use("round_brick_ridge", x, y, z, length, bead="round", pattern="plain", caps=True, color="Dark Red",
bead_color="Dark Bluish Gray", accent="Light Bluish Gray", title="Ridge") finishes a roof whose two top courses of
45° slopes meet `length` studs long (2 to 32) along x at y (the front slopes' top row ends at y, the back slopes'
starts at y + 1), as ridge_cap does: a row of 1-wide plates fills the gap between them at z, and on it stands a bead
on every stud, a plate proud of the slopes' tops, so the ridge reads as a string of round beads rather than one smooth
roll. bead is "round" (Brick 1 x 1 Round, a short drum with its hollow stud) or "cone" (Cone 1 x 1, a row of points). pattern is "plain" (every bead
bead_color) or "alternate" (every other one accent). With caps, each end bead gets a Plate 1 x 1 Round and a Tile 2 x 2
Round on it, a flat disc that overhangs the ridge's end and stops the row. It brings its own steps and returns the z
of the beads' top (the caps' top with caps).
"""

from emmet_dsl import Plate
from emmet_dsl.core import in_steps

JOB = "roof detail"
FAMILY = "round parts"
SCALE = ("figure",)
STYLE = ("town", "medieval")

PROVENANCE = """Emmet's own (session E10), written from the method described in How to Build a LEGO Cottage in the
Most Illegal Way Possible and LEGO Winter Village Collection 10293: Santa's Visit [Review] (docs/techniques/sources.json
s024, s018). Not derived from any model file."""

PARTS = [
    "3062b",
    "59900",
    "6141",
    "14769",
    "3024",
    "3023",
    "3623",
    "3710",
    "3666",
    "3460",
]

BEADS = {"round": "3062b", "cone": "59900"}
PATTERNS = ("plain", "alternate")


def build(
    m,
    x,
    y,
    z,
    length,
    bead="round",
    pattern="plain",
    caps=True,
    color="Dark Red",
    bead_color="Dark Bluish Gray",
    accent="Light Bluish Gray",
    title="Ridge",
):
    """The ridge bricks, the beads, and the end caps; returns the z of the top."""
    if not 2 <= length <= 32:
        raise ValueError(
            f"round_brick_ridge takes a length of 2 to 32 studs, not {length}"
        )
    if bead not in BEADS:
        raise ValueError(f"bead={bead!r} isn't a bead: use {', '.join(BEADS)}")
    if pattern not in PATTERNS:
        raise ValueError(
            f"pattern={pattern!r} isn't a pattern: use {', '.join(PATTERNS)}"
        )
    if caps and bead == "cone":
        raise ValueError(
            'a cone has no stud on its point for a cap: use bead="round", or caps=False'
        )
    with m.step(f"{title}: plates"):
        m.row(Plate, color, at=(x, y, z), length=length)
    zb = z + 1
    actions = []
    for a in range(length):
        c = accent if pattern == "alternate" and a % 2 else bead_color
        actions.append((1, lambda a=a, c=c: m.add(BEADS[bead], c, at=(x + a, y, zb))))
    in_steps(m, f"{title}: beads", actions)
    if not caps:
        return zb + 3
    with m.step(f"{title}: end caps"):
        for a in (0, length - 1):
            c = accent if pattern == "alternate" and a % 2 else bead_color
            m.add("6141", c, at=(x + a, y, zb + 3))
            m.add("14769", c, at=(x + a - 0.5, y - 0.5, zb + 4))
    return zb + 5


def example(m):
    """A short gable roof of four slopes with a beaded ridge."""
    with m.step("Base"):
        m.fill(Plate, "Light Bluish Gray", at=(0, 0, 0), size=(8, 5))
    with m.step("Slopes"):
        for a in (0, 4):
            m.add("3037", "Dark Red", at=(a, 0, 1), rot=3)
            m.add("3037", "Dark Red", at=(a, 3, 1), rot=1)
    m.use("round_brick_ridge", x=0, y=2, z=1, length=8, pattern="alternate")
