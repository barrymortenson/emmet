# SPDX-License-Identifier: Apache-2.0
"""Checker dither: an area of 1 x 1 pieces in two colors mixed in an ordered pattern, so from a distance it reads as a
shade between them, or as a smooth fade from one to the other.

m.use("checker_dither", x, y, z, length=8, depth=4, colors=("Dark Bluish Gray", "Light Bluish Gray"), ratio=0.5,
fade="none", piece="tiles", title="Dither") covers the length x depth rectangle whose corner is (x, y), on a stud
surface (a roof, a deck, a floor, a panel's face) whose top is at z, with one 1 x 1 piece a stud. Each cell takes
the second color when its place in a 4 x 4 ordered (Bayer) pattern is under the ratio, so the second color spreads
evenly, never in clumps: 0.25 is one cell in four, 0.5 a checkerboard, 0.75 three in four. fade: "none" keeps the
ratio everywhere; "along" steps it from 0 at x to 1 at the far end, a fade along the length; "across" the same along
y. piece: "tiles" (1 x 1 tiles, smooth), "round" (1 x 1 round tiles, a mosaic's dots), or "plates" (1 x 1 plates,
studs left to build on). length and depth are 1 to 24, ratio 0 to 1. Returns the z of the top.
"""

from emmet_dsl.core import in_steps

JOB = "color texture"
FAMILY = "tiles"
SCALE = ("any",)
STYLE = ("any",)

PROVENANCE = """Emmet's own (session E10), written from the method described in Everything You Want to Know About
LEGO Mosaics (docs/techniques/sources.json s130). Not derived from any model file."""

PARTS = ["3070b", "98138", "3024"]

PIECES = {"tiles": "3070b", "round": "98138", "plates": "3024"}
BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]


def build(
    m,
    x,
    y,
    z,
    length=8,
    depth=4,
    colors=("Dark Bluish Gray", "Light Bluish Gray"),
    ratio=0.5,
    fade="none",
    piece="tiles",
    title="Dither",
):
    """The pieces, a row at a time; returns the z of the top."""
    if not (1 <= length <= 24 and 1 <= depth <= 24):
        raise ValueError(
            f"checker_dither's length and depth are 1 to 24, not {length} x {depth}"
        )
    if not 0 <= ratio <= 1:
        raise ValueError(f"checker_dither's ratio is 0 to 1, not {ratio}")
    if fade not in ("none", "along", "across"):
        raise ValueError(
            f"checker_dither's fade is 'none', 'along', or 'across', not {fade!r}"
        )
    if piece not in PIECES:
        raise ValueError(
            f"checker_dither's piece is 'tiles', 'round', or 'plates', not {piece!r}"
        )
    if len(colors) != 2:
        raise ValueError(f"checker_dither takes two colors, not {len(colors)}")
    part = PIECES[piece]

    def level(i, j):
        if fade == "along":
            return (i + 0.5) / length
        if fade == "across":
            return (j + 0.5) / depth
        return ratio

    for j in range(depth):
        acts = []
        for i in range(length):
            # The cell's threshold, from 1/32 to 31/32: the second color where it's under the level.
            second = (BAYER[j % 4][i % 4] + 0.5) / 16 < level(i, j)
            tint = colors[1] if second else colors[0]
            acts.append(
                (1, lambda i=i, tint=tint: m.add(part, tint, at=(x + i, y + j, z)))
            )
        in_steps(m, f"{title}, row {j + 1}", acts)
    return z + 1


def example(m):
    """A fade from dark to light gray along a plate, and a half-and-half blend beside it."""
    with m.step("Plates"):
        m.add("3832", "Black", at=(0, 0, 0), rot=1)
        m.add("3832", "Black", at=(0, 2, 0), rot=1)
        m.add("3795", "Black", at=(0, 5, 0), rot=1)
    m.use("checker_dither", x=0, y=0, z=1, length=10, depth=4, fade="along")
    m.use(
        "checker_dither",
        x=0,
        y=5,
        z=1,
        length=6,
        depth=2,
        colors=("Red", "Yellow"),
        ratio=0.5,
        piece="round",
        title="Blend",
    )
