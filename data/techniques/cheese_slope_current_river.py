# SPDX-License-Identifier: Apache-2.0
"""Cheese slope current river: a river whose surface shows which way it flows, clear tiles over a dark bed broken by
staggered streaks of clear and white 1 x 1 cheese slopes, all pointing downstream, wandering a stud aside now and then.

m.use("cheese_slope_current_river", x, y, z, length=10, width=4, axis="x", downstream="+", froth="flecked",
palette="blue", seed=1, title="River") builds a river flowing along the axis ("x" or "y") from (x, y), `length` studs
(6 to 16) along it and `width` (3 to 8) across, on the studs at height z: a bed of plates, then the surface a plate
up. Across it run streaks of the current: lanes about two studs apart, each a run of two to four 1 x 1 cheese slopes
(54200) with their low edge downstream, then a stretch of flat water, the lane drifting a stud across now and then so
the streaks bend. Each slope stands on a clear 1 x 1 plate, or now and then on a jumper plate laid along the flow, so
it sits half a stud off the others. Everything else is flat tiles. downstream: "+" (toward +x or +y) or "-". froth:
"clear" (all clear slopes), "flecked" (the default; about one in three white), or "white water" (mostly white).
palette: "blue" (trans dark blue tiles on a dark blue bed) or "light" (trans light blue tiles on a blue bed). seed
picks the lanes, their runs, and the colors. Returns the z of the tiles' top (the slopes stand 2/3 of a plate over
it).
"""

import random

from emmet_dsl import Plate
from emmet_dsl.core import in_steps

JOB = "water"
FAMILY = "slopes and wedges"
SCALE = ("figure",)
STYLE = ("any",)

PROVENANCE = """Emmet's own (session E10), written from the method described in LEGO Building Technique: LEGO Water
(docs/techniques/sources.json s070). Not derived from any model file."""

PARTS = [
    "54200",
    "3024",
    "15573",
    "3070b",
    "3069b",
    "2431",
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
]

PALETTES = {  # bed (and jumpers), tiles, the plates under the slopes
    "blue": ("Dark Blue", "Trans-Dark Blue", "Trans-Clear"),
    "light": ("Blue", "Trans-Light Blue", "Trans-Clear"),
}
FROTH = {
    "clear": 0.0,
    "flecked": 0.33,
    "white water": 0.75,
}  # the share of white slopes
SIZES = (8, 6, 4, 3, 2, 1)
TILES = {4: "2431", 2: "3069b", 1: "3070b"}


def _lanes(rng, length, width):
    """The current's cells: {(u, v): "plate" or "jumper" or "jumper-end"}, lanes about two studs apart that drift."""
    cells = {}
    for v0 in range(rng.randrange(2), width, 2):
        v, u = v0, rng.randrange(3)
        while u < length:
            run = rng.choice((2, 3, 4))
            for _ in range(run):
                if u >= length:
                    break
                if (u, v) in cells:
                    u += 1
                elif u + 1 < length and rng.random() < 0.25 and (u + 1, v) not in cells:
                    cells[(u, v)], cells[(u + 1, v)] = "jumper", "jumper-end"
                    u += 2
                else:
                    cells[(u, v)] = "plate"
                    u += 1
            u += rng.choice((1, 2))
            if rng.random() < 0.5:
                v = min(width - 1, max(0, v + rng.choice((-1, 1))))
    return cells


def build(
    m,
    x,
    y,
    z,
    length=10,
    width=4,
    axis="x",
    downstream="+",
    froth="flecked",
    palette="blue",
    seed=1,
    title="River",
):
    """The bed, the tiles, and the streaks of the current; returns the z of the tiles' top."""
    if not 6 <= length <= 16 or not 3 <= width <= 8:
        raise ValueError(
            f"cheese_slope_current_river takes a length of 6 to 16 and a width of 3 to 8, not {length}, {width}"
        )
    if axis not in ("x", "y"):
        raise ValueError(
            f'cheese_slope_current_river: axis must be "x" or "y", not {axis!r}'
        )
    if downstream not in ("+", "-"):
        raise ValueError(
            f'cheese_slope_current_river: downstream is "+" or "-", not {downstream!r}'
        )
    if froth not in FROTH:
        raise ValueError(
            f"cheese_slope_current_river: froth is one of {', '.join(FROTH)}, not {froth!r}"
        )
    if palette not in PALETTES:
        raise ValueError(
            f"cheese_slope_current_river: palette is one of {', '.join(PALETTES)}, not {palette!r}"
        )
    bed, tile, under = PALETTES[palette]
    rng = random.Random(seed)
    along_x = axis == "x"
    # A 1 x 1 slope's low edge faces its front: +x at rot 0, +y at rot 1, -x at 2, -y at 3.
    slope_rot = {("x", "+"): 0, ("y", "+"): 1, ("x", "-"): 2, ("y", "-"): 3}[
        (axis, downstream)
    ]
    long_rot = 1 if along_x else 0  # a 1 x n part along the flow

    def at(u, v, h):
        """u studs along the flow, v across it, h plates up."""
        return (x + u, y + v, z + h) if along_x else (x + v, y + u, z + h)

    def slope_color():
        return "White" if rng.random() < FROTH[froth] else "Trans-Clear"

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
    cells = _lanes(rng, length, width)
    for v in range(width):
        actions, u = [], 0
        while u < length:
            kind = cells.get((u, v))
            if kind == "plate":
                c = slope_color()

                def add(u=u, c=c):
                    m.add("3024", under, at=at(u, v, 1))
                    m.add("54200", c, at=at(u, v, 2), rot=slope_rot)

                actions.append((2, add))
                u += 1
            elif kind == "jumper":
                c = slope_color()

                def add(u=u, c=c):
                    m.add("15573", bed, at=at(u, v, 1), rot=long_rot)
                    m.add("54200", c, at=at(u + 0.5, v, 2), rot=slope_rot)

                actions.append((2, add))
                u += 2
            else:
                n = 0
                while u + n < length and (u + n, v) not in cells and n < 4:
                    n += 1
                n = 4 if n == 4 else (2 if n >= 2 else 1)
                turn = long_rot if n > 1 else 0
                actions.append(
                    (
                        1,
                        lambda u=u, n=n, turn=turn: m.add(
                            TILES[n], tile, at=at(u, v, 1), rot=turn
                        ),
                    )
                )
                u += n
        in_steps(m, f"{title}, surface, row {v + 1}", actions)
    return z + 2


def example(m):
    """A river 10 studs long and 4 wide, flowing toward +x."""
    m.use("cheese_slope_current_river", x=0, y=0, z=0, length=10, width=4)
