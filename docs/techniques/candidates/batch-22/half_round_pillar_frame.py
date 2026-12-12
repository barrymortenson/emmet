# SPDX-License-Identifier: Apache-2.0
"""Half-round pillar frame: shallow half-round pillars up both sides of a shop door or window, stacked from small
1 x 1 half-round pieces set in the wall line, so each reads as a half column engaged with the wall; the same pieces
make a beaded sill under a window.

m.use("half_round_pillar_frame", x, y, z, width=4, height=18, opening="door", sill=6, pattern="plain",
color="White", color2="Tan", title="Shopfront") frames an opening `width` studs wide (2 to 10) in a wall 1 stud thick
running along x, its front at y, standing on the studs at height z. A pillar of 1 x 1 x 2/3 half-round plates (3386)
stands on each side of the opening (at x and at x + width + 1), its round face to the front (-y) and its side stud to
the inside, `height` plates tall (even, 12 to 30; 18 clears a figure door 1 x 4 x 6). Plates 1 wide and
tiles across the pillar tops make the lintel. opening: "door" leaves the opening clear to the ground and keeps the way
through clear for a figure, 3 studs out in front and behind; "window" fills it with brick courses up to `sill` plates
(3 to 12, a whole number of bricks) and lays a row of the same half-round pieces on them as a sill, the glass left to
the caller. pattern: "plain" (all `color`) or "banded" (every other piece in the pillars and sill in color2, like
rusticated stone). Returns the z of the lintel's top, with `.opening` (the z range of the clear opening, bottom and
top).
"""

from emmet_dsl import Brick, Plate, Tile

JOB = "column"
FAMILY = "round parts"
SCALE = ("figure",)
STYLE = ("town", "classic")

PROVENANCE = """Emmet's own (session E10), written from the method described in Review: 10270 Bookshop
(docs/techniques/sources.json s004). Not derived from any model file."""

PARTS = [
    "3386",
    "3666",
    "3460",
    "4477",
    "60479",
    "3710",
    "3623",
    "3004",
    "3622",
    "3010",
    "3009",
    "3008",
    "6111",
    "6112",
    "3069b",
    "63864",
    "2431",
    "6636",
    "4162",
]


class _Top(float):
    """The z of the lintel's top, carrying the opening's z range as .opening."""


def build(
    m,
    x,
    y,
    z,
    width=4,
    height=18,
    opening="door",
    sill=6,
    pattern="plain",
    color="White",
    color2="Tan",
    title="Shopfront",
):
    """The two pillars, the sill or the door's way through, and the lintel; returns the z of the lintel's top."""
    if not 2 <= width <= 10:
        raise ValueError(
            f"half_round_pillar_frame takes a width of 2 to 10, not {width}"
        )
    if height % 2 or not 12 <= height <= 30:
        raise ValueError(
            f"half_round_pillar_frame takes an even height of 12 to 30 plates, not {height}"
        )
    if opening not in ("door", "window"):
        raise ValueError(
            f"half_round_pillar_frame's opening is 'door' or 'window', not {opening!r}"
        )
    if opening == "window" and (
        sill % 3 or not 3 <= sill <= 12 or sill + 2 > height - 6
    ):
        raise ValueError(
            f"half_round_pillar_frame's sill is 3 to 12 plates, a whole number of bricks, with 6 plates of opening "
            f"over it, not {sill}"
        )
    if pattern not in ("plain", "banded"):
        raise ValueError(
            f"half_round_pillar_frame's pattern is 'plain' or 'banded', not {pattern!r}"
        )

    def tint(k):
        return color2 if pattern == "banded" and k % 2 else color

    pieces = height // 2
    for side, px in (("left", x), ("right", x + width + 1)):
        for k0 in range(0, pieces, 8):
            with m.step(f"{title}: {side} pillar {k0 // 8 + 1}"):
                for k in range(k0, min(pieces, k0 + 8)):
                    # rot 1: the round face to the front, the flat face and its side stud to the inside.
                    m.add("3386", tint(k), at=(px, y, z + 2 * k), rot=1)
    bottom = z
    if opening == "window":
        with m.step(f"{title}: wall under the sill"):
            for c in range(sill // 3):
                m.row(Brick, color, at=(x + 1, y, z + 3 * c), length=width)
        with m.step(f"{title}: sill"):
            for i in range(width):
                m.add("3386", tint(i), at=(x + 1 + i, y, z + sill), rot=1)
        bottom = z + sill + 2
    else:
        m.keep_clear(
            ((x + 1, y - 3, z + 1), (x + 1 + width, y + 4, z + height)),
            f"a figure walking through the door of {title}",
        )
    top = z + height
    with m.step(f"{title}: lintel"):
        m.row(Plate, color, at=(x, y, top), length=width + 2)
        m.row(Tile, color, at=(x, y, top + 1), length=width + 2)
    out = _Top(top + 2)
    out.opening = (bottom, top)
    return out


def example(m):
    """A door 4 studs wide between two half-round pillars, on a plate."""
    with m.step("Ground"):
        m.fill(Plate, "Light Bluish Gray", at=(0, -4, 0), size=(6, 12))
    m.use("half_round_pillar_frame", x=0, y=0, z=1)
