# SPDX-License-Identifier: Apache-2.0
"""Grout gap tile floor: 2 x 2 floor tiles set half a stud apart, so a narrow dark joint runs between every tile and
round the edge, sunk a plate below them like real grout.

m.use("grout_gap_tile_floor", x, y, z, tiles_x=3, tiles_y=3, pattern="plain", color="White", color2="Black",
grout="Dark Bluish Gray", title="Tiled floor") lays `tiles_x` by `tiles_y` 2 x 2 tiles (3068b), each odd, 1 to 9, on a
floor 2.5 x tiles + 0.5 studs on each side (8 studs for 3 tiles, 13 for 5, 18 for 7, 23 for 9) whose front-left corner
is (x, y), on the studs at height z. A layer of plates in `grout` carries a smooth bed: smooth tiles in `grout`, with a
stud under the middle of each floor tile, from a plain 1 x 1 plate, a 1 x 2 jumper either way, or a 2 x 2 jumper
(87580, 15573), as the half-stud spacing needs. The floor tiles go on those studs, each 2.5 studs from the next, so a
joint half a stud wide shows the bed between them. pattern: "plain" (all tiles `color`), "checker" (`color` and color2
in turn), or "border" (the outer ring of tiles in color2). Returns the z of the floor's top, z + 3.
"""

from emmet_dsl import Plate
from emmet_dsl.core import in_steps

JOB = "floor"
FAMILY = "half-stud offsets"
SCALE = ("figure",)
STYLE = ("town", "medieval", "modern")

PROVENANCE = """Emmet's own (session E10), written from the method described in BrickNerd Technique Tuesday archive
(docs/techniques/sources.json s029): 2 x 2 tiles spaced apart so the gaps read as grout. Not derived from any model
file."""

PARTS = [
    "3068b",
    "87580",
    "15573",
    "3024",
    "3069b",
    "3070b",
    "3034",
    "3795",
    "3020",
    "3022",
    "3832",
    "3460",
    "3666",
    "3710",
    "3023b",
]

PATTERNS = ("plain", "checker", "border")


def build(
    m,
    x,
    y,
    z,
    tiles_x=3,
    tiles_y=3,
    pattern="plain",
    color="White",
    color2="Black",
    grout="Dark Bluish Gray",
    title="Tiled floor",
):
    """The plates, the bed with its studs, and the spaced tiles; returns the z of the floor's top."""
    for n in (tiles_x, tiles_y):
        if n % 2 == 0 or not 1 <= n <= 9:
            raise ValueError(
                f"grout_gap_tile_floor takes an odd number of tiles each way, 1 to 9, not {tiles_x}, {tiles_y}"
            )
    if pattern not in PATTERNS:
        raise ValueError(
            f"grout_gap_tile_floor's pattern is one of {', '.join(PATTERNS)}, not {pattern!r}"
        )
    length, depth = (5 * tiles_x + 1) // 2, (5 * tiles_y + 1) // 2

    plates = []
    for j in range(0, depth, 2):
        w = min(2, depth - j)
        i = 0
        while i < length:
            n = min(8, length - i)
            if n in (5, 7):
                n -= 1
            part = Plate(w, n) if w <= n else Plate(n, w)

            def add(part=part, i=i, j=j, w=w, n=n):
                m.add(part, grout, at=(x + i, y + j, z), rot=1 if n > w else 0)

            plates.append((1, add))
            i += n
    in_steps(m, f"{title}: plates", plates)

    # Each floor tile's middle, from the front-left corner: 1.5, 4, 6.5, … studs, a half and a whole in turn.
    def mid(k):
        return 1.5 + 2.5 * k

    used = set()
    holders = []
    for tj in range(tiles_y):
        for ti in range(tiles_x):
            cx, cy = mid(ti), mid(tj)
            whole_x, whole_y = cx == int(cx), cy == int(cy)
            if whole_x and whole_y:
                cells = [(cx - 1, cy - 1), (cx, cy - 1), (cx - 1, cy), (cx, cy)]
                part, at, rot = "87580", (cx - 1, cy - 1), 0
            elif whole_x:
                part, at, rot, cells = (
                    "15573",
                    (cx - 1, cy - 0.5),
                    1,
                    [(cx - 1, cy - 0.5), (cx, cy - 0.5)],
                )
            elif whole_y:
                part, at, rot, cells = (
                    "15573",
                    (cx - 0.5, cy - 1),
                    0,
                    [(cx - 0.5, cy - 1), (cx - 0.5, cy)],
                )
            else:
                part, at, rot, cells = (
                    "3024",
                    (cx - 0.5, cy - 0.5),
                    0,
                    [(cx - 0.5, cy - 0.5)],
                )
            used.update((int(a), int(b)) for a, b in cells)
            holders.append(
                (
                    1,
                    lambda part=part, at=at, rot=rot: m.add(
                        part, grout, at=(x + at[0], y + at[1], z + 1), rot=rot
                    ),
                )
            )
    # The rest of the bed: smooth tiles, the biggest that fit first.
    for j in range(depth):
        for i in range(length):
            if (i, j) in used:
                continue
            for w, d, part, rot in (
                (2, 2, "3068b", 0),
                (2, 1, "3069b", 1),
                (1, 2, "3069b", 0),
                (1, 1, "3070b", 0),
            ):
                cells = [(i + a, j + b) for a in range(w) for b in range(d)]
                if all(
                    0 <= a < length and 0 <= b < depth and (a, b) not in used
                    for a, b in cells
                ):
                    used.update(cells)
                    holders.append(
                        (
                            1,
                            lambda part=part, i=i, j=j, rot=rot: m.add(
                                part, grout, at=(x + i, y + j, z + 1), rot=rot
                            ),
                        )
                    )
                    break
    in_steps(m, f"{title}: bed", holders)

    tiles = []
    for tj in range(tiles_y):
        for ti in range(tiles_x):
            if pattern == "checker":
                tint = color if (ti + tj) % 2 == 0 else color2
            elif pattern == "border":
                edge = ti in (0, tiles_x - 1) or tj in (0, tiles_y - 1)
                tint = color2 if edge else color
            else:
                tint = color
            tiles.append(
                (
                    1,
                    lambda ti=ti, tj=tj, tint=tint: m.add(
                        "3068b", tint, at=(x + mid(ti) - 1, y + mid(tj) - 1, z + 2)
                    ),
                )
            )
    in_steps(m, f"{title}: tiles", tiles)
    return z + 3


def example(m):
    """A floor of 3 x 3 white tiles, 8 studs square, with dark joints."""
    m.use("grout_gap_tile_floor", x=0, y=0, z=0, tiles_x=3, tiles_y=3)
