# SPDX-License-Identifier: Apache-2.0
"""Candle mullion arch: a round-headed window divided into three lights by two slender candle mullions, standing in
the opening in front of glass set a stud back.

m.use("candle_mullion_arch", x, y, z, rows=4, sill=1, above=1, arch="thin", color="Tan", candle="White",
glass="Trans-Clear", title="Arched window") builds a front wall (its face to -y) one stud thick and 10 studs long from
(x - 3, y), standing on the studs at z, with a window 4 studs wide from x: `sill` rows of bricks (1 to 4), then a sill
course of plates (a Plate 2 x 6 under the window and its jambs, its back row under the glass), `rows` rows of jambs
(3 to 6), an Arch 1 x 6 x 2 across the jambs ("thin", the Thin Top, flush with the course over it, or "curved", the
Curved Top, which leaves its spandrels open), and `above` rows (1 to 4) over it, the first a course 2 studs deep over the arch and the glass. In the opening's front row two jumper
plates put a round plate 1 x 1 on each of the window's quarter lines (x + 1 and x + 3), and on each round plate a
column of candles (Cylinder 1 x 1.333 with Bar and Bar Hole), each candle's bar in the stud or bar hole under it, as
many as fit under the arch. The candles divide the opening into a wide center light and two narrow side lights.
Behind them, a stud back, rows of glass bricks 1 x 4 fill the opening up to the arch's top. It brings its own steps
and returns the z of the wall's top.
"""

from emmet_dsl import Brick, Plate

JOB = "window"
FAMILY = "round parts"
SCALE = ("figure",)
STYLE = ("medieval", "town")

PROVENANCE = """Emmet's own (session E10), written from the method described in 10350: Tudor Corner [Rambling Review]
(docs/techniques/sources.json s005). Not derived from any model file."""

PARTS = [
    "37762",
    "6141",
    "15573",
    "6183",
    "15254",
    "3066",
    "3795",
    "3023b",
    "3024",
    "3005",
    "3004",
    "3622",
    "3010",
    "3009",
    "3008",
    "3001",
    "3002",
    "3003",
    "2456",
    "3007",
]

ARCHES = {"curved": "6183", "thin": "15254"}
# The candle's bar hangs 7.5 LDU under its body, which sits on the stud under it (4 LDU tall): its footprint, bar
# included, starts 3.5 LDU over the top of the part under it, and its body is 4 plates tall.
BAR_IN = 3.5 / 8
CANDLE = 4


def build(
    m,
    x,
    y,
    z,
    rows=4,
    sill=1,
    above=1,
    arch="thin",
    color="Tan",
    candle="White",
    glass="Trans-Clear",
    title="Arched window",
):
    """The wall, its sill, candle mullions, glass, and arch; returns the z of the wall's top."""
    if not 3 <= rows <= 6:
        raise ValueError(f"candle_mullion_arch takes 3 to 6 rows of jambs, not {rows}")
    if not 1 <= sill <= 4 or not 1 <= above <= 4:
        raise ValueError(
            f"candle_mullion_arch takes 1 to 4 rows under and 1 to 4 over the window, not {sill} and {above}"
        )
    if arch not in ARCHES:
        raise ValueError(f"arch={arch!r} isn't an arch: use {', '.join(ARCHES)}")
    x0, length = x - 3, 10
    m.wall(x0, y, z, length, color=color, rows=sill)
    zs = z + 3 * sill
    with m.step(f"{title}: sill"):
        m.add("3795", color, at=(x - 1, y, zs), rot=1)
        m.add("3023b", color, at=(x0, y, zs), rot=1)
        m.add("3023b", color, at=(x + 5, y, zs), rot=1)
    zj = zs + 1
    with m.step(f"{title}: candle bases"):
        for a in (0, 2):
            m.add("15573", color, at=(x + a, y, zj), rot=1)
        for a in (1, 3):
            m.add("6141", candle, at=(x + a - 0.5, y, zj + 1))
    # As many candles as fit under the arch, each on the one below.
    count = int((3 * rows - 2.5 + 3) // CANDLE)
    candles = []
    with m.step(f"{title}: candles"):
        for a in (1, 3):
            for k in range(count):
                c = m.add(
                    "37762",
                    candle,
                    at=(x + a - 0.3625, y + 0.1375, zj + 2 + BAR_IN + CANDLE * k),
                )
                candles.append(c)
    m.allow(
        "floating",
        candles,
        "each candle's bar sits in the hollow stud of the round plate, or the bar hole of the candle, under it: a joint "
        "the validator doesn't read",
    )
    za = zj + 3 * rows
    for r in range(rows + 2):
        with m.step(f"{title}: glass, row {r + 1}"):
            m.add("3066", glass, at=(x, y + 1, zj + 3 * r), rot=1)
    opening = [(x + a, y) for a in range(4)]
    m.wall(x0, y, zj, length, color=color, rows=rows, openings=opening)
    with m.step(f"{title}: arch"):
        m.add(ARCHES[arch], color, at=(x - 1, y, za), rot=1)
    m.wall(
        x0,
        y,
        za,
        length,
        color=color,
        rows=2,
        openings=[(x - 1 + a, y) for a in range(6)],
    )
    zl = za + 6
    with m.step(f"{title}: lintel"):
        m.row(Brick, color, at=(x - 1, y, zl), length=6, width=2)
        m.row(Brick, color, at=(x0, y, zl), length=2)
        m.row(Brick, color, at=(x + 5, y, zl), length=2)
    if above > 1:
        m.wall(x0, y, zl + 3, length, color=color, rows=above - 1)
    return zl + 3 * above


def example(m):
    """A candle-divided arched window in a wall, on a plate."""
    with m.step("Floor"):
        m.fill(Plate, "Dark Bluish Gray", at=(0, 0, 0), size=(10, 2))
    m.use("candle_mullion_arch", x=3, y=0, z=1)
