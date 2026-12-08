# SPDX-License-Identifier: Apache-2.0
"""Clear over color depth water: see-through water whose depth shows, a bed laid as a color map (dark in the deep
channel, blue in the middle, pale toward the shore) under one even layer of clear tiles or plates.

m.use("clear_over_color_depth_water", x, y, z, length=10, width=6, axis="x", course="meander", palette="tropical",
cover="tiles", seed=1, title="Water") builds water flowing along the axis ("x" or "y") from (x, y), `length` studs (4
to 16) along it and `width` (4 to 10) across, on the studs at height z. The bed is 1-wide plates along the flow, each
stud colored by its distance from the channel's middle: the deepest color within about a third of the half-width, the
middle color to two thirds, the shallow color beyond, and a stud of shore color at each edge. course: "straight"
keeps the channel in the middle; "meander" (the default) lets it wander a stud to either side every few studs, so the
dark band snakes. palette: "tropical" (dark blue, blue, light aqua, tan), "lake" (black, dark blue, medium blue, dark
tan), or "harbor" (dark blue, blue, medium blue, light bluish gray). cover: "tiles" (the default; smooth, glassy) or
"plates" (clear plates whose studs ripple the surface). The cover runs along the flow with its joints staggered row to
row, so it ties the bed's rows together. seed picks the meander. Returns the z of the cover's top.
"""

import random

from emmet_dsl import Plate, Tile
from emmet_dsl.core import in_steps

JOB = "water"
FAMILY = "tiles"
SCALE = ("figure",)
STYLE = ("any",)

PROVENANCE = """Emmet's own (session E10), written from the method described in LEGO Building Technique: LEGO Water
(docs/techniques/sources.json s070). Not derived from any model file."""

PARTS = ["3024", "3023b", "3623", "3710", "3666", "3460", "3070b", "3069b", "2431"]

PALETTES = {  # deep, middle, shallow, shore
    "tropical": ("Dark Blue", "Blue", "Light Aqua", "Tan"),
    "lake": ("Black", "Dark Blue", "Medium Blue", "Dark Tan"),
    "harbor": ("Dark Blue", "Blue", "Medium Blue", "Light Bluish Gray"),
}
BED_SIZES = (8, 6, 4, 3, 2, 1)
CLEAR = "Trans-Clear"
COVER = {"tiles": (Tile, (4, 2, 1)), "plates": (Plate, (6, 4, 2, 1))}


def _middles(rng, length, width, course):
    """The channel's middle across the flow at each stud along it."""
    mid = width / 2
    if course == "straight":
        return [mid] * length
    out, shift = [], 0
    while len(out) < length:
        run = rng.choice((3, 4))
        out += [mid + shift] * run
        shift = max(-1, min(1, shift + rng.choice((-1, 1))))
    return out[:length]


def _runs(colors):
    """[(start, n, color)] for a row of per-stud colors."""
    runs, s = [], 0
    for i in range(1, len(colors) + 1):
        if i == len(colors) or colors[i] != colors[s]:
            runs.append((s, i - s, colors[s]))
            s = i
    return runs


def build(
    m,
    x,
    y,
    z,
    length=10,
    width=6,
    axis="x",
    course="meander",
    palette="tropical",
    cover="tiles",
    seed=1,
    title="Water",
):
    """The color-map bed and its clear cover; returns the z of the cover's top."""
    if not 4 <= length <= 16 or not 4 <= width <= 10:
        raise ValueError(
            f"clear_over_color_depth_water takes a length of 4 to 16 and a width of 4 to 10, not {length}, {width}"
        )
    if axis not in ("x", "y"):
        raise ValueError(
            f'clear_over_color_depth_water: axis must be "x" or "y", not {axis!r}'
        )
    if course not in ("straight", "meander"):
        raise ValueError(
            f'clear_over_color_depth_water: course is "straight" or "meander", not {course!r}'
        )
    if palette not in PALETTES:
        raise ValueError(
            f"clear_over_color_depth_water: palette is one of {', '.join(PALETTES)}, not {palette!r}"
        )
    if cover not in COVER:
        raise ValueError(
            f'clear_over_color_depth_water: cover is "tiles" or "plates", not {cover!r}'
        )
    rng = random.Random(seed)
    deep, middle, shallow, shore = PALETTES[palette]
    half = width / 2
    middles = _middles(rng, length, width, course)

    def color(u, v):
        if v in (0, width - 1):
            return shore
        d = abs(v + 0.5 - middles[u]) / half
        return deep if d < 0.34 else middle if d < 0.67 else shallow

    def at(u, v, h):
        return (x + u, y + v, z + h) if axis == "x" else (x + v, y + u, z + h)

    for v in range(width):
        actions = []
        for s, n, c in _runs([color(u, v) for u in range(length)]):
            for k, piece in _pieces(n, BED_SIZES):
                actions.append(
                    (
                        1,
                        lambda s=s + k, p=piece, c=c: m.row(
                            Plate, c, at=at(s, v, 0), length=p, axis=axis, sizes=(p,)
                        ),
                    )
                )
        in_steps(m, f"{title}, bed, row {v + 1}", actions)
    kind, sizes = COVER[cover]
    for v in range(0, width, 2):
        actions = []
        for w in range(v, min(v + 2, width)):
            first = 1 if (w + v // 2) % 2 else 0
            pieces = ([(0, 1)] if first else []) + [
                (first + k, p) for k, p in _pieces(length - first, sizes)
            ]
            for k, p in pieces:
                actions.append(
                    (
                        1,
                        lambda k=k, p=p, w=w: m.row(
                            kind, CLEAR, at=at(k, w, 1), length=p, axis=axis, sizes=(p,)
                        ),
                    )
                )
        in_steps(
            m, f"{title}, clear cover, rows {v + 1} and {min(v + 2, width)}", actions
        )
    return z + 2


def _pieces(n, sizes):
    """[(offset, length)] covering n studs, the longest first."""
    out, k = [], 0
    while k < n:
        p = next(s for s in sizes if s <= n - k)
        out.append((k, p))
        k += p
    return out


def example(m):
    """A meandering channel 10 studs long and 6 wide, its depth showing through clear tiles."""
    m.use("clear_over_color_depth_water", x=0, y=0, z=0, length=10, width=6)
