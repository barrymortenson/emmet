# SPDX-License-Identifier: Apache-2.0
"""Pinwheel tile paving: a formal paving of 2 x 2 tiles each with a 1 x 1 tile tucked at one corner, the small tiles
stepping round the large ones so the pattern turns like a pinwheel (the hopscotch bond), for plazas, courtyards, and
conservatory floors.

m.use("pinwheel_tile_paving", x, y, z, length=8, depth=8, hand="right", colors=("Light Bluish Gray", "Dark Bluish
Gray"), title="Paving") covers the rectangle `length` studs along x and `depth` along y (2 to 32 each) from (x, y), on
the studs at height z (a baseplate or a layer of plates). The 2 x 2 tiles sit on a lattice that steps 2 along and 1
across for each next tile, so every 2 x 2 has a 1 x 1 tile at the foot of one side and the joints never run straight
for more than 3 studs; hand="right" turns the pinwheel one way, "left" mirrors it. The large tiles are in the first of
`colors` and the small ones in the last (pass one color for a plain floor, two close ones for a quiet pattern). Where
a 2 x 2 would cross the edge, 1 x 2 and 1 x 1 tiles in its color fill the part inside. The paving keeps clear the
space a figure walking on it needs. Returns the z of the paving's top.
"""

from emmet_dsl.core import in_steps

JOB = "path"
FAMILY = "tiles"
SCALE = ("figure",)
STYLE = ("town", "modern", "classic")

PROVENANCE = """Emmet's own (session E10), written from the method described in Review: #21353 The Botanical Garden
(LEGO Ideas) (docs/techniques/sources.json s061). Not derived from any model file."""

PARTS = ["3068b", "3070b", "3069b"]

HEADROOM = 15  # plates of clear space over the paving: a figure with a hat and a brick to spare


def build(
    m,
    x,
    y,
    z,
    length=8,
    depth=8,
    hand="right",
    colors=("Light Bluish Gray", "Dark Bluish Gray"),
    title="Paving",
):
    """The large tiles, then the small ones and the cut edges; returns the paving's top z."""
    if not 2 <= length <= 32 or not 2 <= depth <= 32:
        raise ValueError(
            f"pinwheel_tile_paving takes a length and depth of 2 to 32, not {length}, {depth}"
        )
    if hand not in ("right", "left"):
        raise ValueError(
            f'pinwheel_tile_paving: hand is "right" or "left", not {hand!r}'
        )
    if not colors:
        raise ValueError("pinwheel_tile_paving needs at least one color")
    big, small = colors[0], colors[-1]

    def flip(j, d=1):
        """A cell or a piece's row in the paving, mirrored across it for the left hand."""
        return j if hand == "right" else depth - j - d

    def inside(i, j):
        return 0 <= i < length and 0 <= j < depth

    larges, cut, smalls = [], [], []
    reach = length + depth
    for a in range(-reach, reach):
        for b in range(-reach, reach):
            bi, bj = (
                2 * a - b,
                a + 2 * b,
            )  # a large tile's corner, in the right-hand lattice
            cells = [(bi + p, bj + q) for p in (0, 1) for q in (0, 1)]
            if all(inside(i, j) for i, j in cells):
                larges.append(
                    (
                        1,
                        lambda at=(x + bi, y + flip(bj, 2), z): m.add(
                            "3068b", big, at=at
                        ),
                    )
                )
            elif any(inside(i, j) for i, j in cells):
                # The part inside the edge: a 1 x 2 when both cells of a row or a column are in, else 1 x 1s.
                ins = [c for c in cells if inside(*c)]
                if len(ins) == 2 and ins[0][1] == ins[1][1]:
                    i, j = min(ins)
                    cut.append(
                        (
                            1,
                            lambda at=(x + i, y + flip(j), z): m.add(
                                "3069b", big, at=at, rot=1
                            ),
                        )
                    )
                elif len(ins) == 2:
                    i, j = min(ins)
                    cut.append(
                        (
                            1,
                            lambda at=(x + i, y + min(flip(j), flip(j + 1)), z): m.add(
                                "3069b", big, at=at
                            ),
                        )
                    )
                else:
                    for i, j in ins:
                        cut.append(
                            (
                                1,
                                lambda at=(x + i, y + flip(j), z): m.add(
                                    "3070b", big, at=at
                                ),
                            )
                        )
            si, sj = bi + 2, bj  # its small tile, at the foot of its +x side
            if inside(si, sj):
                smalls.append(
                    (
                        1,
                        lambda at=(x + si, y + flip(sj), z): m.add(
                            "3070b", small, at=at
                        ),
                    )
                )
    in_steps(m, f"{title}: large tiles", larges)
    in_steps(m, f"{title}: small tiles and edges", smalls + cut)
    m.keep_clear(
        ((x, y, z + 2), (x + length, y + depth, z + 1 + HEADROOM)),
        "a figure walking on the paving",
    )
    return z + 1


def example(m):
    """A square of pinwheel paving on a plate."""
    from emmet_dsl import Plate

    with m.step("Base"):
        m.fill(Plate, "Dark Bluish Gray", at=(0, 0, 0), size=(8, 8))
    m.use(
        "pinwheel_tile_paving",
        x=0,
        y=0,
        z=1,
        length=8,
        depth=8,
        colors=("Light Bluish Gray", "Dark Bluish Gray"),
    )
