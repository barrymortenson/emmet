# SPDX-License-Identifier: Apache-2.0
"""Faded shade mix: a body side or hull built of thin plates in two or three neighboring shades of one hue, mixed so no
plate matches the ones it touches, paler toward the top where the sun fades the paint.

m.use("faded_shade_mix", x, y, z, length=12, layers=9, shades="olive", sun="top", seed=1, title="Faded side") lays
`layers` (2 to 24) layers of 1-wide plates along x from (x, y, z), facing front (-y), in a running bond of 1 x 2 to
1 x 6 plates picked by seed with no joint over a joint below where one can be helped. shades, darkest first: "olive"
(Olive Green, Sand Green, Light Bluish Gray), "tan" (Dark Tan, Medium Nougat, Tan), "blue" (Dark Blue, Sand Blue,
Light Bluish Gray), or a tuple of two or three colors (each made in plates 1 x 2 to 1 x 6). Each plate takes a shade
that differs from the plate before it and from every plate under it, so there is never a flat patch of one color.
sun: "top" weights the paler shades up the side and the darker ones low down, "even" mixes them alike everywhere.
length is 4 to 24. Returns the z of the top.
"""

import random

from emmet_dsl.core import in_steps

JOB = "color texture"
FAMILY = "plates"
SCALE = ("figure",)
STYLE = ("town", "modern")

PROVENANCE = """Emmet's own (session E10), written from the method described in Brick-Built Patina: My Experience
Distressing LEGO Vehicles and Turning a fist full of bricks into an Old West layout (docs/techniques/sources.json
s131, s132). Not derived from any model file."""

PARTS = ["3023b", "3623", "3710", "3666"]

SHADES = {
    "olive": ("Olive Green", "Sand Green", "Light Bluish Gray"),
    "tan": ("Dark Tan", "Medium Nougat", "Tan"),
    "blue": ("Dark Blue", "Sand Blue", "Light Bluish Gray"),
}
PLATES = {2: "3023b", 3: "3623", 4: "3710", 6: "3666"}


def _layer(rng, length, below):
    """One layer's (start, size) pieces, 2 to 6 long by seed, missing the joints below where it can."""
    out, at = [], 0
    while at < length:
        sizes = [
            n for n in (2, 3, 4, 6) if at + n <= length and length - at - n != 1
        ] or [length - at]
        good = [n for n in sizes if at + n == length or at + n not in below] or sizes
        n = rng.choice(good)
        out.append((at, n))
        at += n
    return out


def build(
    m,
    x,
    y,
    z,
    length=12,
    layers=9,
    shades="olive",
    sun="top",
    seed=1,
    title="Faded side",
):
    """The plate layers; returns the z of the top."""
    colors = SHADES.get(shades) if isinstance(shades, str) else tuple(shades)
    if colors is None or not 2 <= len(colors) <= 3:
        raise ValueError(
            f"faded_shade_mix's shades is one of {', '.join(SHADES)} or two or three colors, "
            f"not {shades!r}"
        )
    if not 4 <= length <= 24 or not 2 <= layers <= 24:
        raise ValueError(
            f"faded_shade_mix's length is 4 to 24 and layers 2 to 24, not {length}, {layers}"
        )
    if sun not in ("top", "even"):
        raise ValueError(f"faded_shade_mix's sun is 'top' or 'even', not {sun!r}")
    rng = random.Random(seed)
    below, below_colors = set(), []
    for r in range(layers):
        pieces = _layer(rng, length, below)
        height = r / max(1, layers - 1)  # 0 at the bottom, 1 at the top
        tints, before = [], None
        for at, n in pieces:
            under = {c for (a, k), c in below_colors if a < at + n and at < a + k}
            if sun == "top":
                # Darkest weighted low, palest high, the middle shade always in play.
                weights = (
                    [1.5 - height, 1.0, 0.5 + height][: len(colors)]
                    if len(colors) == 3
                    else [1.5 - height, 0.5 + height]
                )
            else:
                weights = [1.0] * len(colors)
            pool = [
                i
                for i in range(len(colors))
                if colors[i] != before and colors[i] not in under
            ]
            pool = pool or [i for i in range(len(colors)) if colors[i] != before]
            tint = colors[rng.choices(pool, [weights[i] for i in pool])[0]]
            tints.append(tint)
            before = tint
        acts = [
            (
                1,
                lambda at=at, n=n, t=t, r=r: m.add(
                    PLATES[n], t, at=(x + at, y, z + r), rot=1
                ),
            )
            for (at, n), t in zip(pieces, tints)
        ]
        in_steps(m, f"{title}, layer {r + 1}", acts)
        below = {at + n for at, n in pieces}
        below_colors = list(zip(pieces, tints))
    return z + layers


def example(m):
    """An olive side, faded paler toward its top, on a plate."""
    with m.step("Footing"):
        m.add("3460", "Dark Bluish Gray", at=(0, 0, 0), rot=1)
        m.add("3710", "Dark Bluish Gray", at=(8, 0, 0), rot=1)
    m.use("faded_shade_mix", x=0, y=0, z=1, length=12, layers=9)
