# SPDX-License-Identifier: Apache-2.0
"""Modern shop window: a shopfront's display windows, tall glass panes in slim frames between round pilasters, over a
low bulkhead with a tiled sill in front, under a lintel band in a trim color.

m.use("modern_shop_window", x, y, z, panes=2, color="Dark Bluish Gray", frame="Black", glass="Trans-Clear",
trim="White", title="Shop window") builds a front (its face to -y) from (x, y), 5 * panes + 1 studs along x: a
bulkhead course of bricks at z; a sill course of plates 2 deep (1 out in front) tiled along its front; then panes
1 x 4 x 6 frames with their glass, each between pilasters of 1 x 1 round bricks 6 tall; and a lintel band (a plate
and a course of bricks, in `trim`) across the top. Returns the z of the band's top.
"""

from emmet_dsl import Brick, Plate, Tile

JOB = "window"
FAMILY = "frames and glass"
SCALE = ("figure",)
STYLE = ("modern",)

PROVENANCE = """Emmet's own (session E4), written from general building knowledge: a shopfront of tall display glass
between slim pilasters, on a low bulkhead with a sill and under a lintel band, as current City shops and the modular
buildings' ground floors show it. Not derived from any model file."""

PARTS = [
    "60596",
    "57895",
    "3062b",
    "3004",
    "3010",
    "3009",
    "3008",
    "3023b",
    "3710",
    "3666",
    "3460",
    "2431",
    "6636",
]

GLASS_AT = (
    0.15,
    0.2125,
    0.9375,
)  # the glass's corner in its frame, the frame at rot=0: its pins on the frame's


def _pane(m, frame, glass):
    with m.step("Frame"):
        m.add("60596", frame, at=(0, 0, 0), id="frame")
    with m.step("Glass"):
        m.add("57895", glass, at=GLASS_AT, id="glass")


def build(
    m,
    x,
    y,
    z,
    panes=2,
    color="Dark Bluish Gray",
    frame="Black",
    glass="Trans-Clear",
    trim="White",
    title="Shop window",
):
    """The bulkhead, the sill, the panes and pilasters, and the lintel band; returns the band's top."""
    if panes < 1:
        raise ValueError(f"modern_shop_window needs a pane or more, not {panes}")
    length = 5 * panes + 1
    with m.step(f"{title}: bulkhead"):
        m.row(Brick, color, at=(x, y, z), length=length)
    with m.step(f"{title}: sill"):
        m.fill(Plate, trim, at=(x, y - 1, z + 3), size=(length, 2))
    with m.step(f"{title}: sill tiles"):
        m.row(Tile, trim, at=(x, y - 1, z + 4), length=length)
    unit = m.submodel(f"{title} pane", _pane, frame=frame, glass=glass)
    for p in range(panes):
        with m.step(f"{title}: pane {p + 1}"):
            m.place(unit, at=(x + 1 + 5 * p, y, z + 4), rot=3)
    for p in range(panes + 1):
        with m.step(f"{title}: pilaster {p + 1}"):
            for k in range(6):
                m.add("3062b", color, at=(x + 5 * p, y, z + 4 + 3 * k))
    with m.step(f"{title}: lintel"):
        m.fill(Plate, trim, at=(x, y, z + 22), size=(length, 1))
    with m.step(f"{title}: band"):
        m.row(Brick, trim, at=(x, y, z + 23), length=length)
    return z + 26


def example(m):
    """A shopfront of two display windows, on a plate."""
    with m.step("Base"):
        m.fill(Plate, "Dark Bluish Gray", at=(0, -3, 0), size=(12, 6))
    m.use("modern_shop_window", x=0, y=0, z=1)
