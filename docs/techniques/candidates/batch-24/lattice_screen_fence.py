# SPDX-License-Identifier: Apache-2.0
"""Lattice screen fence: a plain modern screen, open bar frames 3 x 6 hung flat on posts with studs on two sides, so the
fence reads as a light, even grid.

m.use("lattice_screen_fence", x, y, z, posts=4, axis="x", layout="woven", tiers=1, color="White", title="Screen")
builds, on the studs at height z, along the axis ("x" or "y") from (x, y): a row of 1-wide plates, and on it `posts`
posts (3 to 9) every 3 studs, each a stack of 1 x 1 bricks with studs on two opposite sides and plates, capped with a
tile. Each bay between two posts carries a bar frame 6 x 3 with 4 studs (23444), long side level, its four round
nodes on the posts' side studs. layout: "woven" (the default) hangs the frames on the front and the back in turn, so
they overlap at every post and the screen reads as one woven grid; "front" hangs one on every other bay, all on the
front, a row of separate open panels. tiers: 1 or 2 frames high (2 makes a privacy screen about 6 bricks tall). The
fence is 3 studs deep with the frames (y to y + 3 along x, the posts' row at y + 1). color: White, Black, Red, or
Flat Silver, the colors the frame was made in that suit a screen. Returns the z of the posts' tops, with .length (the
run in studs).
"""

from emmet_dsl import Plate
from emmet_dsl.core import fit, in_steps, row_actions

JOB = "fence"
FAMILY = "bars and clips"
SCALE = ("figure",)
STYLE = ("modern", "town")

PROVENANCE = """Emmet's own (session E10), written from the method described in The New Black: Fences (docs/techniques/
sources.json s057). Not derived from any model file."""

PARTS = ["23444", "47905", "3024", "3070b", "3460", "3666", "3710", "3623", "3023b"]

COLORS = ("White", "Black", "Red", "Flat Silver")
# The frame's node anti-studs: on the low left, low right, high left, high right of a frame on the front (-y side).
FRONT = ["anti-stud 6", "anti-stud 16", "anti-stud 5", "anti-stud 15"]
BACK = ["anti-stud 16", "anti-stud 6", "anti-stud 15", "anti-stud 5"]
TIER = 10  # plates from one tier's side studs to the next's


def build(
    m,
    x,
    y,
    z,
    posts=4,
    axis="x",
    layout="woven",
    tiers=1,
    color="White",
    title="Screen",
):
    """The base, the posts, and the frames; returns the z of the posts' tops, with .length."""
    if not 3 <= posts <= 9:
        raise ValueError(f"lattice_screen_fence takes 3 to 9 posts, not {posts}")
    if axis not in ("x", "y"):
        raise ValueError(f'lattice_screen_fence: axis must be "x" or "y", not {axis!r}')
    if layout not in ("woven", "front"):
        raise ValueError(
            f'lattice_screen_fence: layout is "woven" or "front", not {layout!r}'
        )
    if tiers not in (1, 2):
        raise ValueError(f"lattice_screen_fence takes 1 or 2 tiers, not {tiers}")
    if color not in COLORS:
        raise ValueError(
            f"lattice_screen_fence: color is one of {', '.join(COLORS)}, not {color!r}"
        )
    along_x = axis == "x"
    length = 3 * (posts - 1) + 1
    turn = 1 if along_x else 0  # studs on the sides across the run

    def at(u, h):
        return (x + u, y + 1, z + h) if along_x else (x + 1, y + u, z + h)

    in_steps(
        m,
        f"{title}, base",
        row_actions(
            m, Plate, color, at(0, 0), length, axis=axis, sizes=(8, 6, 4, 3, 2, 1)
        ),
    )
    nodes = [[] for _ in range(posts)]  # each post's side-stud bricks, bottom up

    def level(i, t):
        """One tier of post i: a side-stud brick, two plates, a side-stud brick, and two plates over it (or a cap)."""
        u, h = 3 * i, 1 + TIER * t
        nodes[i].append(m.add("47905", color, at=at(u, h), rot=turn))
        m.add("3024", color, at=at(u, h + 3))
        m.add("3024", color, at=at(u, h + 4))
        nodes[i].append(m.add("47905", color, at=at(u, h + 5), rot=turn))
        if t + 1 < tiers:
            m.add("3024", color, at=at(u, h + 8))
            m.add("3024", color, at=at(u, h + 9))
        else:
            m.add("3070b", color, at=at(u, h + 8))

    for t in range(tiers):
        in_steps(
            m,
            f"{title}, posts, tier {t + 1}",
            [(6, lambda i=i, t=t: level(i, t)) for i in range(posts)],
        )
    front = "-y" if along_x else "+x"
    back = "+y" if along_x else "-x"
    for t in range(tiers):
        actions = []
        for i in range(posts - 1):
            on_front = i % 2 == 0
            if not on_front and layout == "front":
                continue
            side = front if on_front else back

            def hang(i=i, t=t, side=side, on_front=on_front):
                a, b = nodes[i][2 * t : 2 * t + 2], nodes[i + 1][2 * t : 2 * t + 2]
                onto = [
                    a[0].connectors(kind="stud", facing=side)[0],
                    b[0].connectors(kind="stud", facing=side)[0],
                    a[1].connectors(kind="stud", facing=side)[0],
                    b[1].connectors(kind="stud", facing=side)[0],
                ]
                using = FRONT if on_front else BACK
                m.attach("23444", color, onto=onto, using=using)

            actions.append((1, hang))
        in_steps(m, f"{title}, frames, tier {t + 1}", actions)
    return fit(z + 1 + TIER * (tiers - 1) + 9, length=length)


def example(m):
    """A woven screen two frames high on four posts."""
    m.use("lattice_screen_fence", x=0, y=0, z=0, posts=4, tiers=2)
