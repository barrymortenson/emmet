# SPDX-License-Identifier: Apache-2.0
"""Ladder plate blinds: an office wall of windows with venetian blinds behind the glass, ladder plates whose rungs
read as slats.

m.use("ladder_plate_blinds", x, y, z, count=3, gap=1, sill=1, above=1, pattern="all", color="Light Bluish Gray",
frame_color="Black", slats="White", title="Office windows") builds a front wall (its face to -y) one stud thick from
(x, y), standing on the studs at z: `count` windows 1 x 2 x 2 with their glass (1 to 8), `gap` studs of wall between
them and at each end (1 to 4), over `sill` rows of bricks (1 to 4) and under `above` rows (1 to 4). Behind each window
that has blinds a Plate 1 x 2 with Ladder hangs from the lintel, its ladder dropping the window's full height just
inside the glass, so through the glass the rungs read as the slats of a shut blind. The lintel (the first row over the
windows) is 2 studs deep, bricks 2 x n, so its back half holds the blinds; the rows over it are one stud thick.
pattern picks which windows have them: "all", "alternate" (the first, third, ...), or "ends" (the first and the last).
It brings its own steps and returns the z of the wall's top.
"""

from emmet_dsl import Brick
from emmet_dsl.core import in_steps

JOB = "window"
FAMILY = "plates"
SCALE = ("figure",)
STYLE = ("modern", "town")

PROVENANCE = """Emmet's own (session E10), written from the method described in Review: 10278 Police Station
(docs/techniques/sources.json s001). Not derived from any model file."""

PARTS = [
    "60592",
    "60601",
    "4175",
    "3005",
    "3004",
    "3622",
    "3010",
    "3009",
    "3008",
    "6111",
    "6112",
    "2465",
    "3003",
    "3002",
    "3001",
    "2456",
    "3007",
    "3006",
]

PATTERNS = ("all", "alternate", "ends")


def _window(m, frame_color):
    with m.step("Frame"):
        m.add("60592", frame_color, at=(0, 0, 0), id="frame")
    with m.step("Glass"):
        m.add("60601", "Trans-Clear", at=(0.65, 0.175, 0.875), id="glass")


def build(
    m,
    x,
    y,
    z,
    count=3,
    gap=1,
    sill=1,
    above=1,
    pattern="all",
    color="Light Bluish Gray",
    frame_color="Black",
    slats="White",
    title="Office windows",
):
    """The wall, its windows, and the blinds behind them; returns the z of the wall's top."""
    if not 1 <= count <= 8:
        raise ValueError(f"ladder_plate_blinds takes 1 to 8 windows, not {count}")
    if not 1 <= gap <= 4:
        raise ValueError(f"ladder_plate_blinds takes a gap of 1 to 4 studs, not {gap}")
    if not 1 <= sill <= 4 or not 1 <= above <= 4:
        raise ValueError(
            f"ladder_plate_blinds takes 1 to 4 rows under the windows and 1 to 4 over them, not {sill} and {above}"
        )
    if pattern not in PATTERNS:
        raise ValueError(
            f"pattern={pattern!r} isn't a pattern: use {', '.join(PATTERNS)}"
        )
    length = count * 2 + (count + 1) * gap
    starts = [x + gap + i * (2 + gap) for i in range(count)]
    drawn = [
        i
        for i in range(count)
        if pattern == "all"
        or (pattern == "alternate" and i % 2 == 0)
        or (pattern == "ends" and i in (0, count - 1))
    ]
    m.wall(x, y, z, length, color=color, rows=sill)
    zw = z + 3 * sill
    unit = m.submodel("Window 1x2x2 blinds", _window, frame_color=frame_color)
    with m.step(f"{title}: windows"):
        for a in starts:
            m.place(unit, at=(a, y, zw), rot=3)
    holes = [(a + k, y) for a in starts for k in range(2)]
    m.wall(x, y, zw, length, color=color, rows=2, openings=holes)
    zl = zw + 6
    actions = []
    for i in drawn:
        a = starts[i]
        actions.append(
            (1, lambda a=a: m.add("4175", slats, at=(a, y + 1, zl - 6), rot=1))
        )
    # The blinds go in first: once the lintel is on, there's no way to press them up into it.
    in_steps(m, f"{title}: blinds", actions)
    with m.step(f"{title}: lintel"):
        m.row(Brick, color, at=(x, y, zl), length=length, width=2)
    if above > 1:
        m.wall(x, y, zl + 3, length, color=color, rows=above - 1)
    return zl + 3 * above


def example(m):
    """Three office windows with their blinds, on a plate floor."""
    from emmet_dsl import Plate

    with m.step("Floor"):
        m.fill(Plate, "Dark Bluish Gray", at=(0, 0, 0), size=(10, 4))
    m.use("ladder_plate_blinds", x=0, y=0, z=1)
