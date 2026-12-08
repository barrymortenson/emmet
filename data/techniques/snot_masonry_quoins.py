# SPDX-License-Identifier: Apache-2.0
"""SNOT masonry quoins: a stone-clad wall front, tiles hung studs-out on bricks with studs on the side so each stone
stands proud of the wall with a mortar line between courses, laid in running bond, with quoins at both ends, long and
short in turn in a second shade.

m.use("snot_masonry_quoins", x, y, z, length=8, rows=3, wall="Dark Bluish Gray", stone="Light Bluish Gray", quoin="Dark
Tan", title="Masonry") builds a wall 1 stud thick and `length` studs long (5 or more) along x from (x, y), `rows` bricks
tall from z, of bricks with studs on the side facing front (-y), and covers each course's side studs with tiles: stones
in `stone`, 4, 2, and 1 studs long, their joints staggered course to course; and at each end a quoin in `quoin`, 2 studs
long on one course and 1 on the next, the ends swapping. The tiles stand a plate out from the wall, and the half plate
between courses reads as mortar. Returns the z of the wall's top.
"""

JOB = "facade trim"
FAMILY = "studs out"
SCALE = ("figure",)
STYLE = ("town",)

PROVENANCE = """Emmet's own (session E4), written from general building knowledge: stone cladding and corner quoins of
tiles hung studs-out on bricks with studs on the side, standing proud of the wall, in two shades, as current modular
buildings texture their ground floors and corners. Not derived from any model file."""

PARTS = ["30414", "11211", "87087", "2431", "3069b", "3070b"]

BRICKS = {4: "30414", 2: "11211", 1: "87087"}
TILES = {4: "2431", 2: "3069b", 1: "3070b"}


def _run(total, first):
    """Lengths of 4, 2, and 1 that make `total`, starting with `first` when it fits."""
    out = [first] if first and first <= total else []
    left = total - sum(out)
    for n in (4, 2, 1):
        while left >= n:
            out.append(n)
            left -= n
    return out


def build(
    m,
    x,
    y,
    z,
    length=8,
    rows=3,
    wall="Dark Bluish Gray",
    stone="Light Bluish Gray",
    quoin="Dark Tan",
    title="Masonry",
):
    """The courses of side-stud bricks and their stones; returns the z of the top."""
    if length < 5:
        raise ValueError(
            f"snot_masonry_quoins takes a length of 5 or more, not {length}"
        )
    if rows < 1:
        raise ValueError(f"snot_masonry_quoins takes 1 or more rows, not {rows}")
    for r in range(rows):
        zr = z + 3 * r
        with m.step(f"{title}: course {r + 1}"):
            studs, a = [], 0
            # The bricks' joints stagger: every other course starts with a 2.
            for n in _run(length, 2 if r % 2 else 4):
                brick = m.add(BRICKS[n], wall, at=(x + a, y, zr), rot=3)
                studs += brick.connectors(kind="stud", facing="-y")
                a += n
            studs.sort(key=lambda c: c.at[0])
        with m.step(f"{title}: stones {r + 1}"):
            left, right = (2, 1) if r % 2 == 0 else (1, 2)
            middle = _run(length - left - right, 2 if r % 2 else 4)
            a = 0
            for i, n in enumerate([left, *middle, right]):
                color = quoin if i in (0, len(middle) + 1) else stone
                m.attach(TILES[n], color, onto=studs[a : a + n] if n > 1 else studs[a])
                a += n
    return z + 3 * rows


def example(m):
    """A stone-clad wall 8 long and 3 bricks tall, on a plate."""
    from emmet_dsl import Plate

    with m.step("Ground"):
        m.fill(Plate, "Dark Bluish Gray", at=(0, 0, 0), size=(8, 2))
    m.use("snot_masonry_quoins", x=0, y=1, z=1, length=8, rows=3)
