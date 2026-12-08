# SPDX-License-Identifier: Apache-2.0
"""Brick cobble hump: a worn, lumpy cobbled path between edge plates, 1 x 2 tiles in a staggered bond in two colors,
some stones lifted a plate and some swapped for curved slopes and round tiles, so the surface rises and falls.

m.use("brick_cobble_hump", x, y, z, length=12, width=4, seed=1, lumps=0.25, colors=("Dark Bluish Gray", "Light Bluish
Gray"), mix="random", edge="Dark Tan", title="Cobbles") builds a path running along x, `length` studs long (4 to 32)
and `width` across (3 to 8), from (x, y), on the studs at height z (a baseplate or a layer of plates). Its two edge
rows are long plates in `edge`, studs up, marking the path's sides; between them the stones lie in rows along x, 1 x 2
tiles with each row's joints a stud along from the last (a row starts with a 1 x 1 every other time). About `lumps`
of the stones (0 to 0.6) are lumpy instead: a 1 x 2 tile lifted on a 1 x 2 plate, a 1 x 2 curved slope tipped one way
or the other, or a pair of 1 x 1 round tiles on round plates. mix picks each stone's color from `colors`: "alternate"
row by row, or "random". seed picks the lumps and the colors. The path keeps clear the space a figure walking along it
needs, above its highest lumps. Returns the z of the flat stones' top (the lumps stand a plate higher).
"""

import random

from emmet_dsl.core import in_steps

JOB = "path"
FAMILY = "curved slopes"
SCALE = ("figure",)
STYLE = ("medieval", "fantasy", "town")

PROVENANCE = """Emmet's own (session E10), written from the method described in Make some cobblestone with LEGO
(docs/techniques/sources.json s062). Not derived from any model file."""

PARTS = ["3069b", "3070b", "3023b", "11477", "6141", "98138", "3460", "3710"]

HEADROOM = (
    15  # plates of clear space over the path: a figure with a hat and a brick to spare
)
PLATE = {8: "3460", 6: "3666", 4: "3710", 3: "3623", 2: "3023b", 1: "3024"}


def build(
    m,
    x,
    y,
    z,
    length=12,
    width=4,
    seed=1,
    lumps=0.25,
    colors=("Dark Bluish Gray", "Light Bluish Gray"),
    mix="random",
    edge="Dark Tan",
    title="Cobbles",
):
    """The edge plates, then the stones row by row; returns the flat stones' top z."""
    if not 4 <= length <= 32 or not 3 <= width <= 8:
        raise ValueError(
            f"brick_cobble_hump takes a length of 4 to 32 and a width of 3 to 8, not {length}, {width}"
        )
    if not 0 <= lumps <= 0.6:
        raise ValueError(f"brick_cobble_hump takes lumps from 0 to 0.6, not {lumps}")
    if mix not in ("alternate", "random") or not colors:
        raise ValueError(
            'brick_cobble_hump takes colors and a mix of "alternate" or "random"'
        )
    rng = random.Random(seed)

    edges = []
    for row in (y, y + width - 1):
        at = 0
        while at < length:
            n = next(s for s in (8, 6, 4, 3, 2, 1) if s <= length - at)
            edges.append(
                (1, lambda a=(x + at, row, z), p=PLATE[n]: m.add(p, edge, at=a, rot=1))
            )
            at += n
    in_steps(m, f"{title}: edge plates", edges)

    stones = []
    for r, row in enumerate(range(y + 1, y + width - 1)):
        i = 1 if r % 2 else 0
        if i:
            color = (
                colors[r % len(colors)] if mix == "alternate" else rng.choice(colors)
            )
            stones.append((1, lambda a=(x, row, z), c=color: m.add("3070b", c, at=a)))
        while i < length:
            color = (
                colors[r % len(colors)] if mix == "alternate" else rng.choice(colors)
            )
            a = (x + i, row, z)
            if i + 1 == length:
                stones.append((1, lambda a=a, c=color: m.add("3070b", c, at=a)))
                break
            pick = rng.random()
            if pick < lumps / 3:
                stones.append(
                    (
                        2,
                        lambda a=a, c=color: [
                            m.add("3023b", c, at=a, rot=1),
                            m.add("3069b", c, at=(a[0], a[1], z + 1), rot=1),
                        ],
                    )
                )
            elif pick < 2 * lumps / 3:
                stones.append(
                    (
                        1,
                        lambda a=a, c=color, t=rng.choice((0, 2)): m.add(
                            "11477", c, at=a, rot=t
                        ),
                    )
                )
            elif pick < lumps:
                stones.append(
                    (
                        4,
                        lambda a=a, c=color: [
                            m.add(p, c, at=(a[0] + k, a[1], a[2] + lift))
                            for k in (0, 1)
                            for p, lift in (("6141", 0), ("98138", 1))
                        ],
                    )
                )
            else:
                stones.append((1, lambda a=a, c=color: m.add("3069b", c, at=a, rot=1)))
            i += 2
    in_steps(m, f"{title}: stones", stones)
    m.keep_clear(
        ((x, y + 1, z + 3), (x + length, y + width - 1, z + 2 + HEADROOM)),
        "a figure walking along the path",
    )
    return z + 1


def example(m):
    """A short lumpy cobbled path on a plate."""
    from emmet_dsl import Plate

    with m.step("Base"):
        m.fill(Plate, "Green", at=(0, 0, 0), size=(12, 6))
    m.use("brick_cobble_hump", x=0, y=0, z=1, length=12, width=5)
