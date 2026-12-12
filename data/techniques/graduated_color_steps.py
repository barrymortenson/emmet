# SPDX-License-Identifier: Apache-2.0
"""Graduated color steps: a wall whose courses change through a run of neighboring colors in narrow bands, with a mixed
course where two bands meet, so the color fades from bottom to top instead of changing in one hard line.

m.use("graduated_color_steps", x, y, z, length=12, rows=10, palette="sunset", kind="bricks", blend="feather",
title="Graded wall") lays `rows` courses along x from (x, y, z), facing front (-y), one stud thick, in running bond.
palette: "sunset" (Dark Red, Red, Orange, Bright Light Orange, Yellow), "earth" (Dark Brown, Reddish Brown, Dark
Orange, Medium Nougat, Tan), "stone" (Black, Dark Bluish Gray, Light Bluish Gray, White), "sea" (Dark Blue, Blue,
Dark Azure, Medium Azure), or a tuple of colors, first at the bottom. The courses are shared out among the colors in
order. blend: "feather" makes the first course of each band after the first a mix, its pieces alternating between
the band's color and the one below, so the step reads as a soft edge; "bands" changes each band cleanly. kind:
"bricks" (courses a brick tall) or "plates" (a plate tall, for steps three times finer). length is 4 to 24 and rows
2 to 30 (rows at least the number of colors). Returns the z of the top.
"""

from emmet_dsl.core import in_steps

JOB = "color texture"
FAMILY = "bonded bricks"
SCALE = ("any",)
STYLE = ("any",)

PROVENANCE = """Emmet's own (session E10), written from the method described in The Conversation Piece #9: The
Elements of LEGO Style and Castles and Color: Using Color In Fantasy and Castle LEGO Builds
(docs/techniques/sources.json s133, s134). Not derived from any model file."""

PARTS = ["3004", "3622", "3010", "3005", "3023b", "3623", "3710", "3024"]

PALETTES = {
    "sunset": ("Dark Red", "Red", "Orange", "Bright Light Orange", "Yellow"),
    "earth": ("Dark Brown", "Reddish Brown", "Dark Orange", "Medium Nougat", "Tan"),
    "stone": ("Black", "Dark Bluish Gray", "Light Bluish Gray", "White"),
    "sea": ("Dark Blue", "Blue", "Dark Azure", "Medium Azure"),
}
PIECES = {
    "bricks": ({1: "3005", 2: "3004", 3: "3622", 4: "3010"}, 3),
    "plates": ({1: "3024", 2: "3023b", 3: "3623", 4: "3710"}, 1),
}


def _course(length, odd):
    """A course's piece lengths: 4s, the odd courses starting with a 2 so no joint is over a joint."""
    out, left = ([2] if odd else []), length - (2 if odd else 0)
    while left >= 4:
        out.append(4)
        left -= 4
    if left:
        out.append(left)
    return out


def build(
    m,
    x,
    y,
    z,
    length=12,
    rows=10,
    palette="sunset",
    kind="bricks",
    blend="feather",
    title="Graded wall",
):
    """The courses; returns the z of the top."""
    colors = (
        PALETTES.get(palette, palette) if isinstance(palette, str) else tuple(palette)
    )
    if isinstance(colors, str):
        raise ValueError(
            f"graduated_color_steps' palette is one of {', '.join(PALETTES)} or a tuple of colors, "
            f"not {palette!r}"
        )
    if not 4 <= length <= 24:
        raise ValueError(f"graduated_color_steps' length is 4 to 24, not {length}")
    if not (2 <= rows <= 30 and rows >= len(colors) >= 2):
        raise ValueError(
            f"graduated_color_steps takes 2 to 30 rows and at least as many rows as colors (2 or more), "
            f"not {rows} rows and {len(colors)} colors"
        )
    if kind not in PIECES or blend not in ("feather", "bands"):
        raise ValueError(
            f"graduated_color_steps' kind is 'bricks' or 'plates' and blend 'feather' or 'bands', "
            f"not {kind!r}, {blend!r}"
        )
    parts, h = PIECES[kind]
    # Course r's band: the courses shared out evenly, the lower bands taking any extra.
    band = [min(len(colors) - 1, r * len(colors) // rows) for r in range(rows)]
    for r in range(rows):
        sizes = _course(length, r % 2)
        mixed = blend == "feather" and r and band[r] != band[r - 1]
        acts, at = [], 0
        for k, n in enumerate(sizes):
            tint = colors[band[r] - 1] if mixed and k % 2 else colors[band[r]]
            acts.append(
                (
                    1,
                    lambda at=at, n=n, tint=tint, r=r: m.add(
                        parts[n], tint, at=(x + at, y, z + h * r), rot=1
                    ),
                )
            )
            at += n
        in_steps(m, f"{title}, course {r + 1}", acts)
    return z + h * rows


def example(m):
    """A wall fading from dark red to yellow, and a stone wall graded in plates beside it."""
    with m.step("Footing"):
        m.add("3460", "Dark Bluish Gray", at=(0, 0, 0), rot=1)
        m.add("3460", "Dark Bluish Gray", at=(8, 0, 0), rot=1)
        m.add("3460", "Dark Bluish Gray", at=(16, 0, 0), rot=1)
    m.use("graduated_color_steps", x=0, y=0, z=1, length=12, rows=10)
    m.use(
        "graduated_color_steps",
        x=14,
        y=0,
        z=1,
        length=8,
        rows=12,
        palette="stone",
        kind="plates",
        title="Graded stone",
    )
