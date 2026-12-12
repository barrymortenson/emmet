# SPDX-License-Identifier: Apache-2.0
"""Rippled round stud stream: a gently moving stream, a plate bed covered in a dense, uneven scatter of clear 1 x 1
round plates among a few flat tiles, so the surface catches the light at many small points.

m.use("rippled_round_stud_stream", x, y, z, length=8, width=4, axis="x", ripple="middle", palette="clear", seed=1,
title="Stream") builds a stream flowing along the axis ("x" or "y") from (x, y), `length` studs (4 to 16) along it
and `width` studs (3 to 8) across it, on the studs at height z: a bed of plates, and on every stud of it either a
1 x 1 round plate (6141) or a flat 1 x 1 or 1 x 2 tile (3070b, 3069b), the tiles laid along the flow. ripple:
"middle" (the default) puts the round plates thickest along the middle of the flow and thins them toward the calm,
tiled edges; "even" scatters them evenly across. palette: "clear" (clear and light blue rounds and light blue tiles
on a blue bed), "deep" (clear and medium blue rounds and dark blue tiles on a dark blue bed), or "glacial" (clear
rounds and light blue tiles on a medium blue bed). seed picks the scatter and the rounds' colors. Returns the z of
the surface's top (the tiles' top; the rounds are the same height).
"""

import random

from emmet_dsl import Plate
from emmet_dsl.core import in_steps

JOB = "water"
FAMILY = "round parts"
SCALE = ("figure",)
STYLE = ("any",)

PROVENANCE = """Emmet's own (session E10), written from the method described in LEGO Building Technique: LEGO Water
(docs/techniques/sources.json s070). Not derived from any model file."""

PARTS = [
    "6141",
    "3070b",
    "3069b",
    "3034",
    "3795",
    "3020",
    "3021",
    "3022",
    "3460",
    "3666",
    "3710",
    "3623",
    "3023b",
    "3024",
]

SIZES = (8, 6, 4, 3, 2, 1)  # the bed's plate lengths, made in every bed color
PALETTES = {
    # bed, round plate colors (the first the most common), tile color
    "clear": (
        "Blue",
        ("Trans-Clear", "Trans-Clear", "Trans-Light Blue"),
        "Trans-Light Blue",
    ),
    "deep": (
        "Dark Blue",
        ("Trans-Clear", "Trans-Medium Blue", "Trans-Medium Blue"),
        "Trans-Dark Blue",
    ),
    "glacial": ("Medium Blue", ("Trans-Clear",), "Trans-Light Blue"),
}


def build(
    m,
    x,
    y,
    z,
    length=8,
    width=4,
    axis="x",
    ripple="middle",
    palette="clear",
    seed=1,
    title="Stream",
):
    """The bed and its scatter of rounds and tiles; returns the z of the surface's top."""
    if not 4 <= length <= 16 or not 3 <= width <= 8:
        raise ValueError(
            f"rippled_round_stud_stream takes a length of 4 to 16 and a width of 3 to 8, not {length}, {width}"
        )
    if axis not in ("x", "y"):
        raise ValueError(
            f'rippled_round_stud_stream: axis must be "x" or "y", not {axis!r}'
        )
    if ripple not in ("middle", "even"):
        raise ValueError(
            f'rippled_round_stud_stream: ripple is "middle" or "even", not {ripple!r}'
        )
    if palette not in PALETTES:
        raise ValueError(
            f"rippled_round_stud_stream: palette is one of {', '.join(PALETTES)}, not {palette!r}"
        )
    bed, rounds, tile = PALETTES[palette]
    rng = random.Random(seed)
    along_x = axis == "x"

    def at(u, v, h):
        """u studs along the flow, v across it, h plates up."""
        return (x + u, y + v, z + h) if along_x else (x + v, y + u, z + h)

    with m.step(f"{title}, bed"):
        for v in range(0, width, 2):
            m.row(
                Plate,
                bed,
                at=at(0, v, 0),
                length=length,
                axis=axis,
                width=min(2, width - v),
                sizes=SIZES,
            )
    half = (width - 1) / 2
    for v in range(width):
        off = abs(v - half) / half
        chance = 0.85 - 0.65 * off if ripple == "middle" else 0.55
        cells = ["round" if rng.random() < chance else "tile" for _ in range(length)]
        actions, u = [], 0
        while u < length:
            if cells[u] == "round":
                color = rng.choice(rounds)
                actions.append(
                    (1, lambda u=u, c=color: m.add("6141", c, at=at(u, v, 1)))
                )
                u += 1
            elif u + 1 < length and cells[u + 1] == "tile" and rng.random() < 0.6:
                actions.append(
                    (
                        1,
                        lambda u=u: m.add(
                            "3069b", tile, at=at(u, v, 1), rot=1 if along_x else 0
                        ),
                    )
                )
                u += 2
            else:
                actions.append((1, lambda u=u: m.add("3070b", tile, at=at(u, v, 1))))
                u += 1
        in_steps(m, f"{title}, surface, row {v + 1}", actions)
    return z + 2


def example(m):
    """A stream 8 studs long and 4 wide, its ripples thickest along the middle."""
    m.use("rippled_round_stud_stream", x=0, y=0, z=0, length=8, width=4)
