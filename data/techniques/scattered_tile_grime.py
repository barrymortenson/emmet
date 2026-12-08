# SPDX-License-Identifier: Apache-2.0
"""Scattered tile grime: a wall or housing clad in 2 x 2 tiles on side studs, mostly in its base color, with a few
tiles in paler shades scattered over it, thicker low down and at the ends, so it reads as dirty, patched sheeting.

m.use("scattered_tile_grime", x, y, z, length=8, rows=3, color="Dark Bluish Gray", grime=("Light Bluish Gray",
"Tan"), amount=0.2, spread="low", seed=1, title="Clad wall") builds a wall one stud thick along x from (x, y, z),
its face to the front (-y), `rows` (1 to 8) rows of cladding tall: each row is a course of bricks with four studs on
one side (30414, and 11211 for the last 2 studs of a length that isn't a multiple of 4) and two layers of plates, 5
plates in all, so a 2 x 2 tile (3068b) on each pair of side studs meets the row above edge to edge. A row of plates
and 1-wide tiles caps it. Each tile is `color`, or one of `grime` (paler shades: white, tan, light gray) about
`amount` of the time (0 to 0.6), picked by seed; spread "low" doubles the chance at the bottom row and at each end
and halves it at the top, like splashed dirt and run-off; "even" scatters it evenly. length is 4 to 16, even.
Returns the z of the top.
"""

import random

from emmet_dsl.core import in_steps

JOB = "color texture"
FAMILY = "studs out"
SCALE = ("figure",)
STYLE = ("modern", "space", "town")

PROVENANCE = """Emmet's own (session E10), written from the method described in Review: 21356 River Steamboat from
LEGO Ideas (docs/techniques/sources.json s106). Not derived from any model file."""

PARTS = [
    "30414",
    "11211",
    "3068b",
    "3710",
    "3023b",
    "3460",
    "3666",
    "2431",
    "3069b",
    "4162",
    "6636",
]

PLATES = {2: "3023b", 4: "3710", 6: "3666", 8: "3460"}
TILES = {2: "3069b", 4: "2431", 6: "6636", 8: "4162"}


def _split(n, odd):
    """Plate lengths for a run of n: the odd layers start with a 2 so their joints miss the layer below."""
    out, left = ([2] if odd and n > 2 else []), n - (2 if odd and n > 2 else 0)
    while left:
        k = max(s for s in (2, 4, 6, 8) if s <= left)
        out.append(k)
        left -= k
    return out


def build(
    m,
    x,
    y,
    z,
    length=8,
    rows=3,
    color="Dark Bluish Gray",
    grime=("Light Bluish Gray", "Tan"),
    amount=0.2,
    spread="low",
    seed=1,
    title="Clad wall",
):
    """The rows of side-stud bricks, plates, and tiles, and the cap; returns the z of the top."""
    if length % 2 or not 4 <= length <= 16:
        raise ValueError(
            f"scattered_tile_grime's length is an even 4 to 16, not {length}"
        )
    if not 1 <= rows <= 8:
        raise ValueError(f"scattered_tile_grime takes 1 to 8 rows, not {rows}")
    if not 0 <= amount <= 0.6:
        raise ValueError(f"scattered_tile_grime's amount is 0 to 0.6, not {amount}")
    if spread not in ("low", "even"):
        raise ValueError(
            f"scattered_tile_grime's spread is 'low' or 'even', not {spread!r}"
        )
    if not grime:
        raise ValueError("scattered_tile_grime needs at least one grime color")
    rng = random.Random(seed)
    cols = length // 2
    for r in range(rows):
        zr = z + 5 * r
        studs = []
        acts = []
        at = 0
        while at < length:
            n = 4 if length - at >= 4 else 2
            part = "30414" if n == 4 else "11211"

            def lay(at=at, part=part):
                b = m.add(part, color, at=(x + at, y, zr), rot=3)
                studs.extend(
                    sorted(
                        b.connectors(kind="stud", facing="-y"), key=lambda c: c.at[0]
                    )
                )

            acts.append((1, lay))
            at += n
        for layer in (0, 1):
            p = 0
            for k in _split(length, (r + layer) % 2):
                acts.append(
                    (
                        1,
                        lambda p=p, k=k, layer=layer: m.add(
                            PLATES[k], color, at=(x + p, y, zr + 3 + layer), rot=1
                        ),
                    )
                )
                p += k
        in_steps(m, f"{title}, row {r + 1}: bricks and plates", acts)
        acts = []
        for c in range(cols):
            weight = 1.0
            if spread == "low":
                weight = (
                    2.0
                    if r == 0 or c in (0, cols - 1)
                    else (0.5 if r == rows - 1 and rows > 1 else 1.0)
                )
            tint = rng.choice(grime) if rng.random() < amount * weight else color
            acts.append(
                (
                    1,
                    lambda c=c, tint=tint: m.attach(
                        "3068b",
                        tint,
                        onto=[studs[2 * c], studs[2 * c + 1]],
                        using=["anti-stud 1", "anti-stud 2"],
                    ),
                )
            )
        in_steps(m, f"{title}, row {r + 1}: tiles", acts)
    zt = z + 5 * rows
    acts, p = [], 0
    for k in _split(length, rows % 2):
        acts.append(
            (1, lambda p=p, k=k: m.add(TILES[k], color, at=(x + p, y, zt), rot=1))
        )
        p += k
    in_steps(m, f"{title}: cap", acts)
    return zt + 1


def example(m):
    """A clad wall 8 studs long and three rows tall, grimy low down."""
    with m.step("Footing"):
        m.add("3460", "Black", at=(0, 0, 0), rot=1)
    m.use("scattered_tile_grime", x=0, y=0, z=1, length=8, rows=3)
