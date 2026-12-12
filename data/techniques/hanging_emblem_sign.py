# SPDX-License-Identifier: Apache-2.0
"""Hanging emblem sign: an inn's or a shop's pictorial sign, a small board with an emblem hung by clips from a bar
bracket that stands straight out from the wall.

m.use("hanging_emblem_sign", x, y, z, emblem="roundel", ground=None, color="Tan", bracket="Black", board="Reddish
Brown", emblem_color="Pearl Gold", title="Hanging sign") lays one cell of a wall one stud thick along x, its face to -y,
at (x, y, z): a Brick 1 x 1 with Stud on 1 Side (87087), and pushes a Bar 4L into its hollow side stud, so the bar
stands 3.6 studs straight out from the face, 1.75 plates over z. The sign is a sub-assembly built flat and hung under
the bar on a Plate 1 x 2 with 2 Clips Horizontal in `bracket`, edge-on to the wall so it reads from up and down the
street: a board 2 studs wide and 3 tall, two plates thick, in `board`, from 0.8 to 2.8 studs out, with the emblem on its
face (to +x). emblem picks it: "roundel" (a round 2 x 2 tile in `emblem_color` over a tile), "stripes" (three tiles,
`emblem_color` between two in `board`), or "plain" (tiles in `board`, where a printed tile or a sticker would go). The
board hangs about 8.5 plates under the bar; with ground (the z of the street under it) it refuses a board lower than 5
bricks over it (docs/spec/building-rules.md, rule 1). Set it beside a door, not over its approach. Returns the z of the
cell's top, z + 3, with .underside (the z of the board's bottom).
"""

import math

from emmet_dsl import Rot, frame
from emmet_dsl.core import HEADROOM, fit

JOB = "sign"
FAMILY = "bars and clips"
SCALE = ("figure",)
STYLE = ("town", "medieval")

PROVENANCE = """Emmet's own (session E10), written from the method described in Review: #10350 Tudor Corner and Review:
10325 Alpine Lodge (docs/techniques/sources.json s007, s017). Not derived from any model file."""

PARTS = ["87087", "30374", "60470b", "3022", "3023b", "14769", "3069b"]

CLIP_LOW = (
    0.181  # how far a clip plate's clips reach under its plate's bottom, in plates
)
BAR_UP = 1.75  # the side stud's axis over the brick's bottom, in plates
HANG = (
    -2.8,
    -0.8,
)  # the board's span out from the wall's face (y), as offsets from it


def _sign(m, board, emblem, emblem_color, clips):
    """The board lying flat, its face up and its clips along its +x edge (axis along y)."""
    with m.step("Clips and board"):
        m.add("60470b", clips, at=(0, 0, -CLIP_LOW), id="clips")
        m.add("3022", board, at=(-2, 0, 0))
    with m.step("Face"):
        m.add("3022", board, at=(-1, 0, 1))
        m.add("3023b", board, at=(-2, 0, 1))
    with m.step("Emblem"):
        if emblem == "roundel":
            m.add("14769", emblem_color, at=(-1, 0, 2))
            m.add("3069b", board, at=(-2, 0, 2))
        else:
            middle = emblem_color if emblem == "stripes" else board
            for k, shade in enumerate((board, middle, board)):
                m.add("3069b", shade, at=(-2 + k, 0, 2))


def _corner(lo, hi, point, rot, target):
    """The corner `at` that puts `point` of a submodel whose box is (lo, hi) on `target`, turned by `rot`."""
    r = frame.rotation(rot.x, rot.y, rot.z)
    scale = (1.0, 1.0, 0.4)  # plates to studs, so the turn works in one unit

    def turn(p):
        q = [p[i] * scale[i] for i in range(3)]
        return [sum(r[i][k] * q[k] for k in range(3)) for i in range(3)]

    corners = [
        turn((a, b, c))
        for a in (lo[0], hi[0])
        for b in (lo[1], hi[1])
        for c in (lo[2], hi[2])
    ]
    low = [min(c[i] for c in corners) for i in range(3)]
    p = turn(point)
    return tuple(target[i] - (p[i] - low[i]) / scale[i] for i in range(3))


def build(
    m,
    x,
    y,
    z,
    emblem="roundel",
    ground=None,
    color="Tan",
    bracket="Black",
    board="Reddish Brown",
    emblem_color="Pearl Gold",
    title="Hanging sign",
):
    """The bracket brick, its bar, and the sign on it; returns the z of the brick's top."""
    if emblem not in ("roundel", "stripes", "plain"):
        raise ValueError(
            f'hanging_emblem_sign: emblem is "roundel", "stripes", or "plain", not {emblem!r}'
        )
    sign = m.submodel(
        f"{title}: board",
        _sign,
        board=board,
        emblem=emblem,
        emblem_color=emblem_color,
        clips=bracket,
    )
    lo, hi = sign.box
    turn = Rot(y=-90, z=180)  # its clip edge up, its face to +x
    bar_z = z + BAR_UP
    # The clips' axis in the board's own frame: over the clip plate's middle, along y.
    clip = (1.5, 0.0, 0.931 - CLIP_LOW)
    mid = (lo[1] + hi[1]) / 2
    at = _corner(
        lo, hi, (clip[0], mid, clip[2]), turn, (x + 0.5, y + sum(HANG) / 2, bar_z)
    )
    underside = at[2]
    if ground is not None and underside < ground + HEADROOM - 1e-6:
        raise ValueError(
            f"hanging_emblem_sign's board comes down to z={underside:g}, under {ground + HEADROOM:g} "
            f"(5 bricks over the street, the least a figure walks under): set it at "
            f"z={z + math.ceil(ground + HEADROOM - underside):g} or more"
        )
    with m.step(f"{title}: bracket"):
        m.add("87087", color, at=(x, y, z), rot=3)
        # The bar lies along -y, pushed 0.2 studs into the side stud's hollow.
        m.add("30374", bracket, at=(x + 0.3, y - 3.8, bar_z - 0.5), rot=Rot(x=90))
    with m.step(f"{title}: sign"):
        m.place(sign, at=at, rot=turn)
    return fit(z + 3, underside=underside)


def example(m):
    """A short wall with an inn's sign hung from it, over a strip of street."""
    from emmet_dsl import Brick, Plate

    with m.step("Street"):
        m.fill(Plate, "Dark Bluish Gray", at=(0, -4, 0), size=(6, 5))
    for r in range(8):
        with m.step(f"Wall, row {r + 1}"):
            m.row(
                Brick,
                "Tan",
                at=(0, 0, 1 + 3 * r),
                length=6,
                first=None if r % 2 == 0 else 2,
            )
    with m.step("Wall, row 9"):
        m.row(Brick, "Tan", at=(0, 0, 25), length=3)
        m.row(Brick, "Tan", at=(4, 0, 25), length=2)
    top = m.use("hanging_emblem_sign", x=3, y=0, z=25, ground=1)
    with m.step("Wall, row 10"):
        m.row(Brick, "Tan", at=(0, 0, top), length=6, first=2)
