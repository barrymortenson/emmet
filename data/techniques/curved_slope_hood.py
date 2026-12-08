# SPDX-License-Identifier: Apache-2.0
"""Curved slope hood: a vehicle's hood smooth with tiles and rolling down into the grille on curved slopes at its front
edge, with an optional racing stripe down its middle.

m.use("curved_slope_hood", x, y, z, width=6, length=4, color="Red", stripe=None, title="Hood") covers a hood `width`
studs across (4 or 6, along y from y) and `length` studs long (3 or more, back along x from its front at x; the car's
front is -x) on a plate at z: curved slopes along the front edge (2 x 2 where two columns share a color, 2 x 1 where
one stands alone) and, behind them, a plate and tiles to the slopes' height, so the hood has no studs and its front
rolls down. `stripe` puts the middle 2 columns in that color, nose to cowl. Returns the z of the hood's top at its
back, where the windscreen or the cowl starts.
"""

from emmet_dsl import Plate, Tile

JOB = "vehicle front"
FAMILY = "curved slopes"
SCALE = ("figure",)
STYLE = ("modern",)

PROVENANCE = """Emmet's own (session E4), written from general building knowledge: current City cars and pickups tile the
hood and roll its front edge down on curved slopes, often with a stripe in a second color (sets 60487 and 60440 show
the look). Not derived from any model file."""

PARTS = ["15068", "11477", "3068b", "87079", "3069b", "2431", "3020", "3710"]


def _groups(y, width, color, stripe):
    """(y, columns, color) runs of the hood's columns: 2 wide where two side by side share a color, else 1."""
    mid = y + width // 2 - 1
    cols = [
        stripe if stripe and c in (mid, mid + 1) else color for c in range(y, y + width)
    ]
    out, c = [], 0
    while c < width:
        n = 2 if c + 1 < width and cols[c + 1] == cols[c] else 1
        out.append((y + c, n, cols[c]))
        c += n
    return out


def build(m, x, y, z, width=6, length=4, color="Red", stripe=None, title="Hood"):
    """The plates, the curved front edge, and the tiles; returns the z of the hood's top."""
    if width not in (4, 6) or length < 3:
        raise ValueError(
            f"curved_slope_hood takes a width of 4 or 6 and a length of 3 or more, not {width} x {length}"
        )
    groups = _groups(y, width, color, stripe)
    with m.step(f"{title}: plates"):
        m.fill(Plate, color, at=(x, y, z), size=(length, width))
        m.fill(Plate, color, at=(x + 2, y, z + 1), size=(length - 2, width))
    with m.step(f"{title}: curved front edge"):
        for gy, n, c in groups:
            m.add("15068" if n == 2 else "11477", c, at=(x, gy, z + 1), rot=2)
    with m.step(f"{title}: tiles"):
        for gy, n, c in groups:
            m.fill(Tile, c, at=(x + 2, gy, z + 2), size=(length - 2, n))
    return z + 3


def example(m):
    """A 6-wide hood 4 long with a white racing stripe."""
    m.use(
        "curved_slope_hood",
        x=0,
        y=0,
        z=0,
        width=6,
        length=4,
        color="Red",
        stripe="White",
    )
