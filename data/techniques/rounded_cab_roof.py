# SPDX-License-Identifier: Apache-2.0
"""Rounded cab roof: a vehicle's roof that lifts off as one piece, tiled in the middle and rolling down on curved
slopes at its front, back, and sides, so it reads as one rounded shell with no studs.

m.use("rounded_cab_roof", x, y, z, width=6, length=6, color="White", shape="rounded", title="Roof") lays a roof
`width` studs across (4 or 6, along y from y) and `length` studs long (4 or more, even, back along x from its front at
x; the car's front is -x) on a plate at z. `shape="rounded"`: 2 x 2 curved slopes along the front and back edges
rolling down to them, 2 x 1 curved slopes along each side between them rolling outward, and tiles on a plate down the
middle, all as high as the slopes. `shape="flat"`, a current pickup's or SUV's flat roof: the curved slopes only
along the front edge, rolling down to the windscreen, and tiles on a plate behind them to the back, square at the
sides and back. The plate's underside is the only thing that holds it, so it lifts off the cab's pillars or
windscreen as one. Returns the z of the roof's top.
"""

from emmet_dsl import Plate, Tile

JOB = "vehicle roof"
FAMILY = "curved slopes"
SCALE = ("figure",)
STYLE = ("modern",)

PROVENANCE = """Emmet's own (session E4), written from general building knowledge: current City cars and vans round their
roofs with curved slopes on a plate that lifts off for play (sets 60487 and 60440 show the look). Not derived from any
model file."""

PARTS = ["15068", "11477", "3068b", "87079", "3069b", "3020", "3032", "3036"]


def build(m, x, y, z, width=6, length=6, color="White", shape="rounded", title="Roof"):
    """The plate, the curved edges, and the tiles; returns the z of the roof's top."""
    if width not in (4, 6) or length < 4 or length % 2:
        raise ValueError(
            f"rounded_cab_roof takes a width of 4 or 6 and an even length of 4 or more, not {width} x {length}"
        )
    if shape not in ("rounded", "flat"):
        raise ValueError(
            f'rounded_cab_roof takes a shape of "rounded" or "flat", not {shape!r}'
        )
    with m.step(f"{title}: plate"):
        m.fill(Plate, color, at=(x, y, z), size=(length, width))
    if shape == "flat":
        with m.step(f"{title}: front edge"):
            for b in range(0, width, 2):
                m.add("15068", color, at=(x, y + b, z + 1), rot=2)
        with m.step(f"{title}: tiles"):
            m.fill(Plate, color, at=(x + 2, y, z + 1), size=(length - 2, width))
            m.fill(Tile, color, at=(x + 2, y, z + 2), size=(length - 2, width))
        return z + 3
    with m.step(f"{title}: front and back edges"):
        for b in range(0, width, 2):
            m.add("15068", color, at=(x, y + b, z + 1), rot=2)
            m.add("15068", color, at=(x + length - 2, y + b, z + 1), rot=0)
    if length > 4:
        mid = length - 4
        with m.step(f"{title}: sides and middle"):
            for a in range(mid):
                m.add("11477", color, at=(x + 2 + a, y, z + 1), rot=3)
                m.add("11477", color, at=(x + 2 + a, y + width - 2, z + 1), rot=1)
            if width == 6:
                m.fill(Plate, color, at=(x + 2, y + 2, z + 1), size=(mid, 2))
                m.fill(Tile, color, at=(x + 2, y + 2, z + 2), size=(mid, 2))
    return z + 3


def example(m):
    """A 6-wide rounded roof 6 long, and a flat one 8 long beside it."""
    m.use("rounded_cab_roof", x=0, y=0, z=0, width=6, length=6, color="White")
    m.use(
        "rounded_cab_roof",
        x=0,
        y=8,
        z=0,
        width=6,
        length=8,
        color="White",
        shape="flat",
    )
