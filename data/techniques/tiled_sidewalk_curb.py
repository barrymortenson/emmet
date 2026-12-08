# SPDX-License-Identifier: Apache-2.0
"""Tiled sidewalk curb: a City sidewalk along a street, smooth tiles on plates with a sloped curb lip on the road side,
and jumper plates left where a lamp, a bench, or a hydrant will stand.

m.use("tiled_sidewalk_curb", x, y, z, length=16, depth=4, paving="Light Bluish Gray", curb="Light Bluish Gray",
spots=(), title="Sidewalk") covers `length` studs along x from (x, y), z being the road's top, `depth` studs deep
(3 or more) back from the road, which is in front (-y). Row y is the curb: 1 x 2 slopes (85984) on the road, their low
edge to the street. Behind it the paving is plates under tiles, two plates above the road, its front row in 1-wide
tiles and the rest in 2 x 4 and 2 x 2 tiles. `spots` are x offsets (even, from 0) along the front paving row where a
1 x 2 jumper plate stands in place of a tile, its center stud ready for a lamp or street furniture. `length` is even.
Returns the z of the sidewalk's top.
"""

from emmet_dsl import Plate, Tile

JOB = "road"
FAMILY = "tiles"
SCALE = ("figure",)
STYLE = ("town",)

PROVENANCE = """Emmet's own (session E4), written from general building knowledge: a tiled sidewalk raised over the road
with a sloped curb lip, and jumper plates left for street furniture, as current City road plates and modular
buildings show their streets (the 2024 City square and modular sets show the look). Not derived from any model file."""

PARTS = ["85984", "3460", "3666", "3023", "87079", "3068b", "2431", "3069b", "15573"]


def build(
    m,
    x,
    y,
    z,
    length=16,
    depth=4,
    paving="Light Bluish Gray",
    curb="Light Bluish Gray",
    spots=(),
    title="Sidewalk",
):
    """The curb, the plates, and the tiles; returns the z of the top."""
    if length < 2 or length % 2:
        raise ValueError(
            f"tiled_sidewalk_curb takes an even length of 2 or more, not {length}"
        )
    if depth < 3:
        raise ValueError(f"tiled_sidewalk_curb takes a depth of 3 or more, not {depth}")
    spots = sorted(set(spots))
    for s in spots:
        if s % 2 or not 0 <= s <= length - 2:
            raise ValueError(
                f"tiled_sidewalk_curb's spots are even x offsets from 0 to {length - 2}, not {s}"
            )
    with m.step(f"{title}: curb"):
        for a in range(0, length, 2):
            m.add("85984", curb, at=(x + a, y, z), rot=1)
    with m.step(f"{title}: plates"):
        m.fill(Plate, paving, at=(x, y + 1, z), size=(length, depth - 1))
    with m.step(f"{title}: tiles"):
        a = 0
        for s in spots + [length]:
            if s > a:
                m.row(Tile, paving, at=(x + a, y + 1, z + 1), length=s - a, axis="x")
            if s < length:
                m.add("15573", paving, at=(x + s, y + 1, z + 1), rot=1)
            a = s + 2
        m.fill(Tile, paving, at=(x, y + 2, z + 1), size=(length, depth - 2))
    return z + 2


def example(m):
    """A sidewalk 12 long beside a strip of road, two spots left for a lamp and a bench."""
    with m.step("Road"):
        m.fill(Plate, "Dark Bluish Gray", at=(0, 0, 0), size=(12, 8))
    m.use("tiled_sidewalk_curb", x=0, y=4, z=1, length=12, depth=4, spots=(2, 8))
