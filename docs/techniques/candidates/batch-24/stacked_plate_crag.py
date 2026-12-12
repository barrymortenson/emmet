# SPDX-License-Identifier: Apache-2.0
"""Stacked plate crag: a jagged rock of nothing but plates, each layer pulled in or pushed out a stud from the one
below, so its sides step like terraces with a fine line at every plate, its colors shading from the foot to the top.

m.use("stacked_plate_crag", x, y, z, width=6, depth=4, layers=12, profile="crag", palette="gray", seed=1,
title="Crag") builds a rock on the studs at height z, inside the rectangle `width` (4 to 10) along x by `depth` (3 to
8) along y from (x, y), `layers` plates tall (6 to 24). Each layer is a rectangle of plates whose sides each move a
stud in, a stud out (overhanging the layer below by a stud), or stay put, with now and then a 1 x 1 plate pushed out a
stud past the layer's edge (over the layer below) to break the line. profile: "crag" (the default) draws the sides in
as it rises, so the rock narrows to a ragged top about a quarter of its foot; "mesa" draws them in only a little, so
it keeps a broad, flat top.
palette picks the colors from the foot up, in bands, the boundary of each band ragged by a plate: "gray" (dark bluish
gray, light bluish gray), "desert" (reddish brown, dark orange, dark tan, tan), or "volcanic" (black, dark bluish gray,
dark brown). No slopes. seed picks the moves, the nubs, and the bands' edges. Returns the z of the top layer's top.
"""

import random

from emmet_dsl import Plate
from emmet_dsl.core import in_steps

JOB = "rock"
FAMILY = "plates"
SCALE = ("figure",)
STYLE = ("any",)

PROVENANCE = """Emmet's own (session E10), written from the method described in LEGO Rockwork Techniques: Let's Get
Rocking! and Terrain Building for LEGO Star Wars Dioramas (docs/techniques/sources.json s072, s073). Not derived from
any model file."""

PARTS = [
    "3024",
    "3023b",
    "3623",
    "3710",
    "3666",
    "3460",
    "3022",
    "3021",
    "3020",
    "3795",
    "3034",
]

PALETTES = {
    "gray": ("Dark Bluish Gray", "Light Bluish Gray"),
    "desert": ("Reddish Brown", "Dark Orange", "Dark Tan", "Tan"),
    "volcanic": ("Black", "Dark Bluish Gray", "Dark Brown"),
}
SIZES = (6, 4, 3, 2, 1)  # plate lengths, made in every palette color


def _rects(rng, width, depth, layers, profile):
    """Each layer's rectangle (x0, y0, x1, y1), studs from the corner. Each side moves at most a stud from the layer
    below, in or out (out overhangs that layer by a stud), drifting toward an inset that grows with height."""
    narrow = (
        0.75 if profile == "crag" else 0.3
    )  # how much of each half the top gives up
    insets = [0, 0, 0, 0]  # left, front, right, back
    halves = [width / 2 - 1, depth / 2 - 1, width / 2 - 1, depth / 2 - 1]
    rects = []
    for k in range(layers):
        for i in range(4):
            target = narrow * halves[i] * k / max(1, layers - 1)
            step = rng.choice((-1, 0, 0, 1))
            if insets[i] < target - 0.5:
                step = rng.choice((0, 1, 1))
            elif insets[i] > target + 0.5:
                step = rng.choice((-1, -1, 0))
            insets[i] = max(0, insets[i] + step)
        left, front, right, back = insets
        while width - left - right < 2:
            left, right = max(0, left - 1), max(0, right - 1)
        while depth - front - back < 2:
            front, back = max(0, front - 1), max(0, back - 1)
        insets = [left, front, right, back]
        rects.append((left, front, width - right, depth - back))
    return rects


def build(
    m,
    x,
    y,
    z,
    width=6,
    depth=4,
    layers=12,
    profile="crag",
    palette="gray",
    seed=1,
    title="Crag",
):
    """The layers of plates; returns the z of the top layer's top."""
    if not 4 <= width <= 10 or not 3 <= depth <= 8:
        raise ValueError(
            f"stacked_plate_crag takes a width of 4 to 10 and a depth of 3 to 8, not {width}, {depth}"
        )
    if not 6 <= layers <= 24:
        raise ValueError(f"stacked_plate_crag takes 6 to 24 layers, not {layers}")
    if profile not in ("crag", "mesa"):
        raise ValueError(
            f'stacked_plate_crag: profile is "crag" or "mesa", not {profile!r}'
        )
    if palette not in PALETTES:
        raise ValueError(
            f"stacked_plate_crag: palette is one of {', '.join(PALETTES)}, not {palette!r}"
        )
    colors = PALETTES[palette]
    rng = random.Random(seed)
    rects = _rects(rng, width, depth, layers, profile)
    for k, (x0, y0, x1, y1) in enumerate(rects):
        band = min(
            len(colors) - 1, int((k + rng.choice((-1, 0, 0, 1))) * len(colors) / layers)
        )
        color = colors[max(0, band)]
        actions = []
        # The layer in strips along its longer side, two studs wide where it can be.
        along_x = x1 - x0 >= y1 - y0
        across = (y0, y1) if along_x else (x0, x1)
        for a in range(across[0], across[1], 2):
            w = min(2, across[1] - a)
            if along_x:
                start, n = (x + x0, y + a, z + k), x1 - x0
            else:
                start, n = (x + a, y + y0, z + k), y1 - y0
            k_off, left = 0, n
            while left:
                p = next(s for s in SIZES if s <= left)
                at = (
                    (start[0] + k_off, start[1], start[2])
                    if along_x
                    else (start[0], start[1] + k_off, start[2])
                )
                actions.append(
                    (
                        1,
                        lambda at=at, p=p, w=w, ax="x" if along_x else "y": m.row(
                            Plate, color, at=at, length=p, axis=ax, width=w, sizes=(p,)
                        ),
                    )
                )
                k_off += p
                left -= p
        # Nubs: a plate pushed a stud out past this layer's edge, over the layer below.
        if k:
            bx0, by0, bx1, by1 = rects[k - 1]
            spots = [(cx, y0 - 1) for cx in range(x0, x1)] + [
                (cx, y1) for cx in range(x0, x1)
            ]
            spots += [(x0 - 1, cy) for cy in range(y0, y1)] + [
                (x1, cy) for cy in range(y0, y1)
            ]
            spots = [
                (cx, cy) for cx, cy in spots if bx0 <= cx < bx1 and by0 <= cy < by1
            ]
            for cx, cy in rng.sample(spots, min(len(spots), rng.choice((0, 1, 1, 2)))):
                actions.append(
                    (
                        1,
                        lambda cx=cx, cy=cy: m.add(
                            "3024", color, at=(x + cx, y + cy, z + k)
                        ),
                    )
                )
        in_steps(m, f"{title}, layer {k + 1}", actions)
    return z + layers


def example(m):
    """A crag twelve plates tall on a 6 x 4 footprint."""
    m.use("stacked_plate_crag", x=0, y=0, z=0, width=6, depth=4, layers=12)
