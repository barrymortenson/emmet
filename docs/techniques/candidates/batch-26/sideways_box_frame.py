# SPDX-License-Identifier: Apache-2.0
"""Sideways box frame: a stiff, light frame member built as a box, its two deep side walls wide plates stood on their
edges on the side studs of a hollow core, the whole wrapped top and bottom by plates, so it resists bending and
twisting with its material far from the middle.

m.use("sideways_box_frame", x, y, z, length=16, color="Light Bluish Gray", loop="Dark Bluish Gray", finish="tiles",
title="Box frame") lays, along x from (x, y, z), a core 2 studs wide: a bottom plate layer (the loop's underside),
two courses of bricks with studs on their outer sides (30414, ending in 11211) back to back, the second course's
joints 2 studs off the first's, each course capped by two plate layers with their joints staggered, so the core is
11 plates tall. On each side, 4-wide plates (4 x 4 to 4 x 12) stand on their long edges on both courses' side studs,
their joints away from the bricks', so each wall ties every joint behind it; then a top plate layer closes the loop.
The side walls and the top and bottom layers are in `loop`, the core in `color`. finish: "tiles" covers the side
walls' studs with 2-wide tiles in `loop`; "studs" leaves them bare. length is 8 to 24, a multiple of 4. Returns the
z of the top.
"""

from emmet_dsl import Plate, Rot
from emmet_dsl.core import in_steps

JOB = "strength"
FAMILY = "studs out"
SCALE = ("any",)
STYLE = ("any",)

PROVENANCE = """Emmet's own (session E10), written from the method described in Structural SHIPtember: Perfecting
LEGO Polygons for Frame and Glory (docs/techniques/sources.json s126). Not derived from any model file."""

PARTS = [
    "30414",
    "11211",
    "3031",
    "3032",
    "3035",
    "3030",
    "3029",
    "3034",
    "3795",
    "3020",
    "3022",
    "3832",
    "2445",
    "3068b",
    "87079",
    "69729",
]

SIDE = {
    "-y": Rot(x=180, y=90, z=90),
    "+y": Rot(x=180, y=90, z=270),
}  # a plate stood on its long edge, studs out
WALL = {4: "3031", 6: "3032", 8: "3035", 10: "3030", 12: "3029"}
TILE = {2: "3068b", 4: "87079", 6: "69729"}


def _split(n, sizes, first=None):
    out, left = (
        ([first] if first and first < n else []),
        n - (first if first and first < n else 0),
    )
    while left:
        # The longest that leaves nothing, or a rest the sizes can still make.
        k = max(s for s in sizes if s <= left and (s == left or left - s >= min(sizes)))
        out.append(k)
        left -= k
    return out


def build(
    m,
    x,
    y,
    z,
    length=16,
    color="Light Bluish Gray",
    loop="Dark Bluish Gray",
    finish="tiles",
    title="Box frame",
):
    """The core, the side walls, and the loop; returns the z of the top."""
    if length % 4 or not 8 <= length <= 24:
        raise ValueError(
            f"sideways_box_frame's length is 8 to 24, a multiple of 4, not {length}"
        )
    if finish not in ("tiles", "studs"):
        raise ValueError(
            f"sideways_box_frame's finish is 'tiles' or 'studs', not {finish!r}"
        )
    studs = {"-y": [], "+y": []}

    def plates(zl, tint, first):
        acts, a = [], x
        for n in _split(length, (2, 4, 6, 8, 10, 12), first):
            acts.append(
                (
                    1,
                    lambda a=a, n=n: m.add(
                        Plate(2, n), tint, at=(a, y, zl), rot=1 if n > 2 else 0
                    ),
                )
            )
            a += n
        return acts

    def course(zl, first):
        acts = []
        for face, yy, rot in (("-y", y, 3), ("+y", y + 1, 1)):
            a = x
            for n in _split(length, (2, 4), first):

                def lay(a=a, n=n, face=face, yy=yy, rot=rot):
                    b = m.add(
                        "30414" if n == 4 else "11211", color, at=(a, yy, zl), rot=rot
                    )
                    studs[face].extend(b.connectors(kind="stud", facing=face))

                acts.append((1, lay))
                a += n
        return acts

    in_steps(m, f"{title}: bottom of the loop", plates(z, loop, 6))
    in_steps(m, f"{title}: first course", course(z + 1, None))
    in_steps(m, f"{title}: plates", plates(z + 4, color, 2) + plates(z + 5, color, 6))
    in_steps(m, f"{title}: second course", course(z + 6, 2))
    in_steps(
        m, f"{title}: plates", plates(z + 9, color, 2) + plates(z + 10, color, None)
    )

    # The side walls: 4-wide plates stood on edge, bottom at z + 1.5, so their first and third rows of anti-studs
    # meet the two courses' side studs; their joints start 6 studs in, away from the bricks'.
    walls = {"-y": [], "+y": []}
    for face, yy in (("-y", y - 0.4), ("+y", y + 2)):
        acts, a = [], x
        for n in _split(length, (4, 6, 8, 10, 12), 6 if length >= 12 else None):

            def stand(a=a, n=n, face=face, yy=yy):
                walls[face].append(
                    m.add(WALL[n], loop, at=(a, yy, z + 1.5), rot=SIDE[face])
                )

            acts.append((1, stand))
            a += n
        in_steps(m, f"{title}: {'front' if face == '-y' else 'back'} wall", acts)
    if finish == "tiles":
        for face in ("-y", "+y"):
            acts = []
            for w in walls[face]:
                grid = sorted(
                    w.connectors(kind="stud", facing=face),
                    key=lambda c: (round(c.at[2], 2), c.at[0]),
                )
                rows = [
                    grid[i : i + len(grid) // 4]
                    for i in range(0, len(grid), len(grid) // 4)
                ]
                for r in (0, 2):
                    pair = rows[r] + rows[r + 1]
                    xs = sorted({round(c.at[0], 2) for c in pair})
                    k = 0
                    for n in _split(len(xs), (2, 4, 6)):
                        cols = set(xs[k : k + n])
                        onto = [c for c in pair if round(c.at[0], 2) in cols]
                        acts.append(
                            (
                                1,
                                lambda n=n, onto=onto: m.attach(
                                    TILE[n], loop, onto=onto
                                ),
                            )
                        )
                        k += n
            in_steps(m, f"{title}: {'front' if face == '-y' else 'back'} tiles", acts)
    in_steps(m, f"{title}: top of the loop", plates(z + 11, loop, 6))
    return z + 12


def example(m):
    """A box frame 16 studs long across two footings."""
    with m.step("Footings"):
        m.add("3003", "Black", at=(0, 0, 0))
        m.add("3003", "Black", at=(14, 0, 0))
    m.use("sideways_box_frame", x=0, y=0, z=3, length=16)
