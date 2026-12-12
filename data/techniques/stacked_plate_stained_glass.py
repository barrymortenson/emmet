# SPDX-License-Identifier: Apache-2.0
"""Stacked plate stained glass: a church or chapel window whose glass is a mosaic of transparent 1 x 1 plates and
bricks in mixed colors, stacked column by column in the opening, between a stone sill and hood with rounded corners.

m.use("stacked_plate_stained_glass", x, y, z, width=3, rows=4, sill=1, above=1, palette="cathedral",
pattern="mosaic", color="Light Bluish Gray", stone="White", seed=1, title="Stained glass") builds a front wall (its face
to -y) one stud thick from (x - 2, y), width + 4 studs long, standing on the studs at z, with an opening `width` studs
wide (1 to 6) from x and `rows` bricks tall (2 to 6) over `sill` rows (1 to 4), and `above` rows (1 to 4) over it.
At the opening's bottom a sill, Plate 2 x (width + 2), runs a stud past the opening each side with its back row in the
wall and its front row a stud out; at its top a hood the same. Each has Tile 1 x 1 Corner Round on its two front
corners and tiles between, so they read as dressed stone. Between them each column of the opening is a stack of
transparent Plate 1 x 1 and Brick 1 x 1 (3 x rows - 2 plates tall), every piece's color picked at random from the
palette: "cathedral" (red, dark blue, yellow, purple), "garden" (green, bright green, yellow, orange), or "sea" (dark
blue, light blue, clear, green). pattern "mosaic" mixes them all; "border" leads with the palette's first color on
the outer columns and the bottom and top piece of every column, a ring around the mosaic. seed varies the mosaic.
It brings its own steps and returns the z of the wall's top.
"""

import random

from emmet_dsl.core import in_steps

JOB = "window"
FAMILY = "plates"
SCALE = ("figure",)
STYLE = ("medieval", "fantasy", "town")

PROVENANCE = """Emmet's own (session E10), written from the method described in LEGO Icons 10312 Jazz Club [Review]
and Window Shopping: A Showcase of Brick-Built LEGO Windows (docs/techniques/sources.json s014, s035). Not derived
from any model file."""

PARTS = [
    "3024",
    "3005",
    "3795",
    "3034",
    "3832",
    "25269",
    "3070b",
    "3069b",
    "3004",
    "3622",
    "3010",
    "3009",
    "3008",
    "3023b",
    "3623",
    "3710",
    "3666",
    "3460",
]

PALETTES = {
    "cathedral": ("Trans-Red", "Trans-Dark Blue", "Trans-Yellow", "Trans-Purple"),
    "garden": ("Trans-Green", "Trans-Bright Green", "Trans-Yellow", "Trans-Orange"),
    "sea": ("Trans-Dark Blue", "Trans-Light Blue", "Trans-Clear", "Trans-Green"),
}
PATTERNS = ("mosaic", "border")


def _ledge(m, x, y, z, width, stone, color, ends, name):
    """A sill or hood: a plate 2 deep from (x - 1, y - 1) and a plate 1 x 1 at each end of the wall, then the
    round-cornered tiles on its front row."""
    with m.step(name):
        m.row(_plate(), color, at=(x - 1, y - 1, z), length=width + 2, width=2)
        for cx in ends:
            m.add("3024", color, at=(cx, y, z))
    with m.step(f"{name} tiles"):
        m.add("25269", stone, at=(x - 1, y - 1, z + 1), rot=2)
        for a in range(width):
            m.add("3070b", stone, at=(x + a, y - 1, z + 1))
        m.add("25269", stone, at=(x + width, y - 1, z + 1), rot=3)


def _plate():
    from emmet_dsl import Plate

    return Plate


def build(
    m,
    x,
    y,
    z,
    width=3,
    rows=4,
    sill=1,
    above=1,
    palette="cathedral",
    pattern="mosaic",
    color="Light Bluish Gray",
    stone="White",
    seed=1,
    title="Stained glass",
):
    """The wall, its sill and hood, and the stacked glass; returns the z of the wall's top."""
    if not 1 <= width <= 6 or not 2 <= rows <= 6:
        raise ValueError(
            f"stacked_plate_stained_glass takes a width of 1 to 6 and 2 to 6 rows, not {width} and {rows}"
        )
    if not 1 <= sill <= 4 or not 1 <= above <= 4:
        raise ValueError(
            f"stacked_plate_stained_glass takes 1 to 4 rows under and 1 to 4 over the window, not {sill} and {above}"
        )
    if palette not in PALETTES:
        raise ValueError(
            f"palette={palette!r} isn't a palette: use {', '.join(PALETTES)}"
        )
    if pattern not in PATTERNS:
        raise ValueError(
            f"pattern={pattern!r} isn't a pattern: use {', '.join(PATTERNS)}"
        )
    rng = random.Random(seed)
    colors = PALETTES[palette]
    length = width + 4
    x0 = x - 2
    m.wall(x0, y, z, length, color=color, rows=sill)
    zs = z + 3 * sill
    tall = 3 * rows - 2
    _ledge(m, x, y, zs, width, stone, color, (x0, x + width + 1), f"{title}: sill")
    # Each column of glass: bricks and plates at random, to `tall` plates.
    actions = []
    for a in range(width):
        h = 0
        pieces = []
        while h < tall:
            brick = tall - h >= 3 and rng.random() < 0.5
            pieces.append(("3005" if brick else "3024", h))
            h += 3 if brick else 1
        for i, (part, h) in enumerate(pieces):
            edge = a in (0, width - 1) or i in (0, len(pieces) - 1)
            c = colors[0] if pattern == "border" and edge else rng.choice(colors)
            actions.append(
                (
                    1,
                    lambda part=part, a=a, h=h, c=c: m.add(
                        part, c, at=(x + a, y, zs + 1 + h)
                    ),
                )
            )
    in_steps(m, f"{title}: glass", actions)
    # Beside the glass: the jambs on the sill's back row, and the wall's ends, to the hood's height.
    jambs = []
    for cx, zb in (
        (x - 1, zs + 1),
        (x + width, zs + 1),
        (x0, zs + 1),
        (x + width + 1, zs + 1),
    ):
        jambs.append(
            (
                rows - 1,
                lambda cx=cx, zb=zb: m.stack(
                    "3005", color, at=(cx, y, zb), count=rows - 1
                ),
            )
        )
        jambs.append(
            (
                1,
                lambda cx=cx, zb=zb: m.add(
                    "3024", color, at=(cx, y, zb + 3 * (rows - 1))
                ),
            )
        )
    in_steps(m, f"{title}: jambs", jambs)
    zh = zs + 1 + tall
    _ledge(m, x, y, zh, width, stone, color, (x0, x + width + 1), f"{title}: hood")
    m.wall(x0, y, zh + 1, length, color=color, rows=above)
    return zh + 1 + 3 * above


def example(m):
    """A three-stud stained glass window in a gray wall, on a plate."""
    with m.step("Floor"):
        m.fill(_plate(), "Dark Bluish Gray", at=(0, -1, 0), size=(7, 2))
    m.use("stacked_plate_stained_glass", x=2, y=0, z=1)
