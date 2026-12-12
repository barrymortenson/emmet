# SPDX-License-Identifier: Apache-2.0
"""Stepped chimney with pots: a Tudor or terrace chimney stack that steps in at a ledge near its top and is crowned
with a row of three chimney pots, packed tight or spread out.

m.use("stepped_chimney_with_pots", x, y, z, rows=5, upper=2, spacing="tight", ledge="tiled", pot="round",
color="Dark Orange", trim="Dark Bluish Gray", pots="Reddish Brown", title="Chimney") builds, on the studs at height
z, a stack 2 studs deep along y from (x, y): `rows` courses (2 to 12) of bricks, 5 studs along x for "tight" pots
or 7 for "spaced" ones; then the ledge course, plates in `trim`; then `upper` courses (1 to 4) 2 studs narrower,
stepped in a stud each side; then a cap course of tiles in `trim` with a jumper plate under each pot, and three pots
in a row along x, side by side ("tight") or a stud apart ("spaced"), centered in the stack's depth. ledge is "tiled"
(a plate as wide as the stack, with tiles on the steps either side) or "corbel" (a plate a stud out all round,
tiled over its rim, a drip course). pot is "round" (two round bricks 1 x 1) or "cone" (a round brick and a cone).
Returns the z of the pots' top.
"""

from emmet_dsl import Plate, Tile
from emmet_dsl.core import in_steps

JOB = "chimney"
FAMILY = "round parts"
SCALE = ("figure",)
STYLE = ("town", "medieval")

PROVENANCE = """Emmet's own (session E10), written from the method described in 10350: Tudor Corner [Rambling Review]
(docs/techniques/sources.json s005). Not derived from any model file."""

PARTS = [
    "3005",
    "3004",
    "3622",
    "3010",
    "3003",
    "3002",
    "3001",
    "3020",
    "3021",
    "3022",
    "3023b",
    "3069b",
    "3068b",
    "2431",
    "6636",
    "15573",
    "3062b",
    "59900",
]

WIDTH = {"tight": 5, "spaced": 7}


def build(
    m,
    x,
    y,
    z,
    rows=5,
    upper=2,
    spacing="tight",
    ledge="tiled",
    pot="round",
    color="Dark Orange",
    trim="Dark Bluish Gray",
    pots="Reddish Brown",
    title="Chimney",
):
    """The stack, its ledge, the stepped-in top, the cap, and the pots; returns the z of the pots' top."""
    if spacing not in WIDTH:
        raise ValueError(
            f'stepped_chimney_with_pots: spacing is "tight" or "spaced", not {spacing!r}'
        )
    if ledge not in ("tiled", "corbel"):
        raise ValueError(
            f'stepped_chimney_with_pots: ledge is "tiled" or "corbel", not {ledge!r}'
        )
    if pot not in ("round", "cone"):
        raise ValueError(
            f'stepped_chimney_with_pots: pot is "round" or "cone", not {pot!r}'
        )
    if not 2 <= rows <= 12 or not 1 <= upper <= 4:
        raise ValueError(
            f"stepped_chimney_with_pots takes 2 to 12 rows and 1 to 4 upper courses, not {rows} and {upper}"
        )
    w = WIDTH[spacing]
    u = w - 2
    for r in range(rows):
        with m.step(f"{title}, row {r + 1}"):
            m.wall(x, y, z + 3 * r, w, depth=2, color=color, sizes=(1, 2, 3, 4))
    zl = z + 3 * rows
    with m.step(f"{title}: ledge"):
        if ledge == "tiled":
            m.fill(Plate, trim, at=(x, y, zl), size=(w, 2))
            m.add("3069b", trim, at=(x, y, zl + 1))
            m.add("3069b", trim, at=(x + w - 1, y, zl + 1))
        else:
            m.fill(Plate, trim, at=(x - 1, y - 1, zl), size=(w + 2, 4))
    if ledge == "corbel":
        with m.step(f"{title}: ledge rim"):
            m.row(Tile, trim, at=(x - 1, y - 1, zl + 1), length=w + 2)
            m.row(Tile, trim, at=(x - 1, y + 2, zl + 1), length=w + 2)
            m.add("3068b", trim, at=(x - 1, y, zl + 1))
            m.add("3068b", trim, at=(x + w - 1, y, zl + 1))
    zu = zl + 1
    for r in range(upper):
        with m.step(f"{title}, upper row {r + 1}"):
            m.wall(x + 1, y, zu + 3 * r, u, depth=2, color=color, sizes=(1, 2, 3, 4))
    zc = zu + 3 * upper
    spots = [x + 1, x + 2, x + 3] if spacing == "tight" else [x + 1, x + 3, x + 5]
    actions = []
    for c in range(x + 1, x + 1 + u):
        part = "15573" if c in spots else "3069b"
        actions.append((1, lambda c=c, part=part: m.add(part, trim, at=(c, y, zc))))
    in_steps(m, f"{title}: cap", actions)
    tall = 3 + 3
    with m.step(f"{title}: pots"):
        for c in spots:
            m.add("3062b", pots, at=(c, y + 0.5, zc + 1))
            m.add("3062b" if pot == "round" else "59900", pots, at=(c, y + 0.5, zc + 4))
    return zc + 1 + tall


def example(m):
    """A chimney stack with a tiled ledge and three tight pots, on a plate."""
    with m.step("Base"):
        m.fill(Plate, "Dark Bluish Gray", at=(0, 0, 0), size=(5, 2))
    m.use("stepped_chimney_with_pots", x=0, y=0, z=1)
