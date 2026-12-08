# SPDX-License-Identifier: Apache-2.0
"""Bar clip rail fence: a rustic rail fence, thin bar posts standing in open studs and bar rails between them, each
rail end held in a bar tube whose clip grips the post at whatever height the rail is.

m.use("bar_clip_rail_fence", x, y, z, bays=3, axis="x", rails=2, pattern="rustic", seed=1, wood="reddish brown",
title="Rail fence") builds a fence of `bays` bays (1 to 8) running along the axis ("x" or "y") from (x, y), on the
studs at height z, one stud deep. Each post is a 1 x 1 round plate with an open stud and a 4L bar standing in it (10
plates tall); each rail is a bar whose two ends sit in bar tubes with clips (11090), the clips gripping the posts, so a
rail can sit at any height on a post. rails: 1 or 2 rails a bay. pattern: "rustic" (the default) makes each bay 4 or 5
studs long, with a 3L or 4L rail, and sets each bay's rails a plate or two higher or lower than its neighbors', so it
looks hand-built; "even" makes every bay 4 studs with its rails at the same heights. seed picks the bays and heights
for "rustic". wood: "reddish brown", "weathered" (gray posts and rails), or "tan". Returns the z of the posts' tops,
with .length (the run's length in studs).
"""

import random

from emmet_dsl import Rot
from emmet_dsl.core import fit, in_steps

JOB = "fence"
FAMILY = "bars and clips"
SCALE = ("figure",)
STYLE = ("town", "medieval")

PROVENANCE = """Emmet's own (session E10), written from the method described in Beyond the Fences: Original Ideas for
Building Custom LEGO Barriers (docs/techniques/sources.json s056). Not derived from any model file."""

PARTS = ["85861", "30374", "11090", "87994"]

WOODS = {
    "reddish brown": ("Reddish Brown", "Reddish Brown"),
    "weathered": ("Dark Bluish Gray", "Light Bluish Gray"),
    "tan": ("Tan", "Tan"),
}
RAILS = {4: "87994", 5: "30374"}  # a bay's length in studs: its rail (3L or 4L)
TUBE_IN = (
    0.2015  # a bar tube's box from the post's middle, toward the post and away from it
)
TUBE_OUT = 1.5
TUBE_HALF = 0.3724  # half the tube's width across the run
TUBE_DOWN = 0.78125  # the tube's box below the rail's middle, in plates
LOWS, HIGHS = (
    (3, 4, 5),
    (7, 8, 9),
)  # where a rail's middle may sit, plates above the posts' plates


def _heights(rng, n, rails, rustic):
    """Each bay's rail heights (plates above the post plates), no two on a post closer than 2 plates."""
    if not rustic:
        return [(4, 8)[:rails] if rails == 2 else (4,)] * n
    out = []
    for _ in range(n):
        for _try in range(50):
            pick = (
                (rng.choice(LOWS), rng.choice(HIGHS))[:rails]
                if rails == 2
                else (rng.choice(LOWS + (6,)),)
            )
            if not out or all(abs(a - b) >= 2 for a in pick for b in out[-1]):
                break
        out.append(pick)
    return out


def build(
    m,
    x,
    y,
    z,
    bays=3,
    axis="x",
    rails=2,
    pattern="rustic",
    seed=1,
    wood="reddish brown",
    title="Rail fence",
):
    """The posts, the tubes, and the rails; returns the z of the posts' tops, with .length."""
    if not 1 <= bays <= 8:
        raise ValueError(f"bar_clip_rail_fence takes 1 to 8 bays, not {bays}")
    if axis not in ("x", "y"):
        raise ValueError(f'bar_clip_rail_fence: axis must be "x" or "y", not {axis!r}')
    if rails not in (1, 2):
        raise ValueError(f"bar_clip_rail_fence takes 1 or 2 rails a bay, not {rails}")
    if pattern not in ("rustic", "even"):
        raise ValueError(
            f'bar_clip_rail_fence: pattern is "rustic" or "even", not {pattern!r}'
        )
    if wood not in WOODS:
        raise ValueError(
            f"bar_clip_rail_fence: wood is one of {', '.join(WOODS)}, not {wood!r}"
        )
    post_color, rail_color = WOODS[wood]
    rng = random.Random(seed)
    rustic = pattern == "rustic"
    spans = [rng.choice((4, 5)) if rustic else 4 for _ in range(bays)]
    heights = _heights(rng, bays, rails, rustic)
    posts = [0]
    for s in spans:
        posts.append(posts[-1] + s)

    def cell(u):
        """A post's cell corner, u studs along the run."""
        return (x + u, y) if axis == "x" else (x, y + u)

    def mid(u):
        cx, cy = cell(u)
        return cx + 0.5, cy + 0.5

    def post(u):
        cx, cy = cell(u)
        m.add("85861", post_color, at=(cx, cy, z))
        m.add("30374", post_color, at=(cx + 0.3, cy + 0.3, z + 0.75))

    in_steps(m, f"{title}, posts", [(2, lambda u=u: post(u)) for u in posts])

    def tube(u, h, toward):
        """A bar tube clipped on the post at u, its rail's middle h plates up, the tube pointing +1 or -1 along the
        run."""
        px, py = mid(u)
        zt = z + 1 + h - TUBE_DOWN
        if axis == "x":
            at = (px - TUBE_IN if toward > 0 else px - TUBE_OUT, py - TUBE_HALF, zt)
            turn = 0 if toward > 0 else 180
        else:
            at = (px - TUBE_HALF, py - TUBE_IN if toward > 0 else py - TUBE_OUT, zt)
            turn = 90 if toward > 0 else 270
        m.add("11090", rail_color, at=at, rot=Rot(y=-90, z=turn))

    def rail(u, span, h):
        px, py = mid(u)
        zr = z + 1 + h - 0.5
        if axis == "x":
            m.add(RAILS[span], rail_color, at=(px + 0.5, py - 0.2, zr), rot=Rot(y=90))
        else:
            m.add(RAILS[span], rail_color, at=(px - 0.2, py + 0.5, zr), rot=Rot(x=-90))

    for k, (u, span, hs) in enumerate(zip(posts, spans, heights)):
        actions = []
        for h in hs:

            def add(u=u, span=span, h=h):
                tube(u, h, 1)
                tube(u + span, h, -1)
                rail(u, span, h)

            actions.append((3, add))
        in_steps(m, f"{title}, rails of bay {k + 1}", actions)
    return fit(z + 10.75, length=posts[-1] + 1)


def example(m):
    """Three bays of rustic rail fence along x on a green plate."""
    with m.step("Ground"):
        m.add("41539", "Green", at=(0, 0, 0))
        m.add("41539", "Green", at=(8, 0, 0))
    m.use("bar_clip_rail_fence", x=0, y=3, z=1, bays=3)
