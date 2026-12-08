# SPDX-License-Identifier: Apache-2.0
"""Stacked plate tail lights: a car's tall, striped tail lamps, a column of 1 x 2 plates at each back corner in light
gray and trans-red by turns, over a bumper course with an exhaust pinned on that pulls off to swap.

m.use("stacked_plate_tail_lights", x, y, z, width=6, bands=3, color="Dark Blue", bumper="Black", lens="Trans-Red",
spacer="Light Bluish Gray", exhaust="right", title="Tail") builds a vehicle's last 2 studs (x to x + 2, its back to
+x) across `width` studs (4 or 6, y to y + width) on chassis studs at z: a bumper course (a row of bricks in `bumper`
along the back, one row in `color` in front of it), then at each back corner a column of 1 x 2 plates running front to
back, `spacer` and `lens` by turns, starting and ending with `spacer`, so each lamp shows `bands` red stripes (1 to 4)
up its height, with bricks and plates in `color` filling between the lamps to their top and tiles over it. `exhaust`
("left", "right", "both", or "none") puts a Technic brick in the bumper on that side with a pin in its hole and a
round 2L pin connector in silver on the pin, a tailpipe that pulls off. Returns the z of the tiles' top.
"""

from emmet_dsl import Brick, Plate, Tile

JOB = "vehicle rear"
FAMILY = "plates"
SCALE = ("figure",)
STYLE = ("classic", "modern")

PROVENANCE = """Emmet's own (session E10), written from the method described in LEGO Creator Expert 10265 Ford Mustang
(docs/techniques/sources.json s107). Not derived from any model file."""

PARTS = [
    "3023b",
    "3700",
    "2780",
    "62462",
    "3009",
    "3010",
    "3622",
    "3005",
    "3001",
    "3003",
    "3020",
    "3022",
    "69729",
    "87079",
]

EXHAUSTS = ("left", "right", "both", "none")


def build(
    m,
    x,
    y,
    z,
    width=6,
    bands=3,
    color="Dark Blue",
    bumper="Black",
    lens="Trans-Red",
    spacer="Light Bluish Gray",
    exhaust="right",
    title="Tail",
):
    """The bumper course, the lamp columns, the fill between, and the tiles; returns the z of the tiles' top."""
    if width not in (4, 6):
        raise ValueError(
            f"stacked_plate_tail_lights takes a width of 4 or 6, not {width}"
        )
    if not 1 <= bands <= 4:
        raise ValueError(f"stacked_plate_tail_lights takes 1 to 4 bands, not {bands}")
    if exhaust not in EXHAUSTS:
        raise ValueError(
            f"stacked_plate_tail_lights' exhaust is 'left', 'right', 'both', or 'none', not {exhaust!r}"
        )
    # The pipes sit a stud in from each corner at 6 wide, at the corners at 4 wide.
    inset = (width - 4) // 2
    lo, hi = y + inset, y + width - 2 - inset
    pipes = {"left": [lo], "right": [hi], "both": [lo, hi], "none": []}[exhaust]
    with m.step(f"{title}: bumper course"):
        m.row(Brick, color, at=(x, y, z), length=width, axis="y")
        holders = []
        a = y
        for p in sorted(pipes) + [y + width]:
            if p > a:
                m.row(Brick, bumper, at=(x + 1, a, z), length=p - a, axis="y")
            if p < y + width:
                holders.append(m.add("3700", bumper, at=(x + 1, p, z)))
            a = p + 2
    if holders:
        with m.step(f"{title}: exhaust"):
            for h in holders:
                hole = h.hole("1")
                m.insert("2780", "Black", hole, out="+x")
                tip = (hole.at[0] + 1.5, hole.at[1], hole.at[2])
                m.add("62462", "Pearl Silver", at=tip, rot=1, hole="1")
    height = 2 * bands + 1
    zl = z + 3
    for k in range(height):
        with m.step(f"{title}: lamps, plate {k + 1}"):
            c = spacer if k % 2 == 0 else lens
            for ly in (y, y + width - 1):
                m.add("3023b", c, at=(x, ly, zl + k), rot=1)
    with m.step(f"{title}: between the lamps"):
        zf = zl
        for _ in range(height // 3):
            m.add(Brick(2, width - 2), color, at=(x, y + 1, zf))
            zf += 3
        for _ in range(height % 3):
            m.add(Plate(2, width - 2), color, at=(x, y + 1, zf))
            zf += 1
    zt = zl + height
    with m.step(f"{title}: tiles"):
        m.fill(Tile, color, at=(x, y, zt), size=(2, width))
    return zt + 1


def example(m):
    """The back of a 6-wide car on its chassis plate, three red stripes in each lamp and a pipe on the right."""
    with m.step("Chassis"):
        m.add(Plate(6, 6), "Black", at=(-2, 0, 0))
    m.use("stacked_plate_tail_lights", x=2, y=0, z=1, width=6, bands=3)
