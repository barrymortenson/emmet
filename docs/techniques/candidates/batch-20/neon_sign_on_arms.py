# SPDX-License-Identifier: Apache-2.0
"""Neon sign on arms: a neon-style sign held up off the top of an entrance on two mechanical arms, so it stands proud of
the facade like tubing on a frame.

m.use("neon_sign_on_arms", x, y, z, lean=0, pattern="word", backing="Black", neon="Trans-Light Blue",
glow="Trans-Orange", arms="Black", title="Neon sign") lays a course on top of an entrance or a vestibule roof at height
z, along x from x on its front row of studs at y (its face to -y): two Plates 1 x 2 with Handle (48336), at x and x + 4,
their bars along x half a stud in front of the row, and a Plate 1 x 2 between them. A Minifig Mechanical Arm with Clips
Parallel (30377) clips onto each bar and stands up, leaning `lean` degrees out over the street (-10 to 30; 0 already
sets the sign 0.6 studs forward of the bars), and the sign clips on the arms' top clips by the same kind of handle
plates along its bottom edge. The sign is a sub-assembly built flat and stood up, its face to -y: a panel 6 studs wide
and 3 tall in `backing`, with an outline of tiles in `neon` round its edge. pattern fills its middle row: "word" (a 1 x
4 tile in `glow`, where a word would light up), "outline" (a tile in `backing`, the outline alone), or "dashes" (1 x 2
tiles in `glow` and `neon`, a broken line). The sign's bottom edge stands about 7 plates over z. It takes the 6 studs
from x along that row, and returns the z of the sign's top, with .course (the z of the handle course's top, where the
roof's next layer goes).
"""

from emmet_dsl import Rot, frame
from emmet_dsl.core import fit

JOB = "sign"
FAMILY = "bars and clips"
SCALE = ("figure",)
STYLE = ("town", "modern")

PROVENANCE = """Emmet's own (session E10), written from the method described in LEGO Icons 10312 Jazz Club [Review]
(docs/techniques/sources.json s014). Not derived from any model file."""

PARTS = ["48336", "3023b", "30377", "3795", "2431", "3069b", "3070b"]

ARM = (1.257, 0.4, 6.213)  # the arm's footprint at rot=0, in studs, studs, plates
ARM_CLIPS = (
    (0.932, 0.0, 0.813),
    (0.33, 0.0, 5.588),
)  # its clips' starts from that corner (both along +y)
HANDLE_BAR = (
    1.5,
    -0.5,
    0.75,
)  # a point on the bar of a handle plate at (0, -0.8, z) rot=3, from (0, 0, z)


def _turned(size, rot):
    """A function giving where a point of a part (from its corner at rot=0) lands from its turned footprint corner."""
    r = frame.rotation(rot.x, rot.y, rot.z)
    scale = (1.0, 1.0, 0.4)  # plates to studs, so the turn works in one unit

    def turn(p):
        q = [p[i] * scale[i] for i in range(3)]
        return [sum(r[i][k] * q[k] for k in range(3)) for i in range(3)]

    corners = [
        turn((a, b, c))
        for a in (0, size[0])
        for b in (0, size[1])
        for c in (0, size[2])
    ]
    low = [min(c[i] for c in corners) for i in range(3)]
    return lambda p: tuple((turn(p)[i] - low[i]) / scale[i] for i in range(3))


def _sign(m, pattern, backing, neon, glow):
    """The sign lying on its back, its handles' bars along its bottom edge (toward -y here)."""
    with m.step("Handles and panel"):
        m.add("48336", backing, at=(0, -0.8, 0), rot=3, id="handle/left")
        m.add("3023b", backing, at=(2, 0, 0), rot=1)
        m.add("48336", backing, at=(4, -0.8, 0), rot=3, id="handle/right")
        m.add("3795", backing, at=(0, 1, 0), rot=1)
    with m.step("Outline"):
        for cx in (0, 5):
            m.add("3069b", neon, at=(cx, 0, 1))
            m.add("3070b", neon, at=(cx, 2, 1))
        m.add("2431", neon, at=(1, 0, 1), rot=1)
        m.add("2431", neon, at=(1, 2, 1), rot=1)
    with m.step("Middle"):
        if pattern == "dashes":
            m.add("3069b", glow, at=(1, 1, 1), rot=1)
            m.add("3069b", neon, at=(3, 1, 1), rot=1)
        else:
            m.add("2431", glow if pattern == "word" else backing, at=(1, 1, 1), rot=1)


def build(
    m,
    x,
    y,
    z,
    lean=0,
    pattern="word",
    backing="Black",
    neon="Trans-Light Blue",
    glow="Trans-Orange",
    arms="Black",
    title="Neon sign",
):
    """The handle course, the arms, and the sign; returns the z of the sign's top."""
    if not -10 <= lean <= 30:
        raise ValueError(f"neon_sign_on_arms: lean is -10 to 30 degrees, not {lean}")
    if pattern not in ("word", "outline", "dashes"):
        raise ValueError(
            f'neon_sign_on_arms: pattern is "word", "outline", or "dashes", not {pattern!r}'
        )
    with m.step(f"{title}: handle plates"):
        m.add("48336", backing, at=(x, y - 0.8, z), rot=3)
        m.add("3023b", backing, at=(x + 2, y, z), rot=1)
        m.add("48336", backing, at=(x + 4, y - 0.8, z), rot=3)
    # Each arm stands on its bar with its clips' axis along x (turned a quarter), tipped about that axis by `lean`.
    turn = Rot(y=lean, z=90)
    where = _turned(ARM, turn)
    low, high = where(ARM_CLIPS[0]), where(ARM_CLIPS[1])
    bar = (x + HANDLE_BAR[0], y + HANDLE_BAR[1], z + HANDLE_BAR[2])
    corner = tuple(bar[i] - low[i] for i in range(3))
    top = tuple(
        corner[i] + high[i] for i in range(3)
    )  # where the arms' top clips are, on the sign's bar
    with m.step(f"{title}: arms"):
        for dx in (0, 4):
            m.add("30377", arms, at=(corner[0] + dx, corner[1], corner[2]), rot=turn)
    sign = m.submodel(
        f"{title}: sign", _sign, pattern=pattern, backing=backing, neon=neon, glow=glow
    )
    lo, hi = sign.box
    stand = Rot(x=90)  # its face to -y, its handles along the bottom
    size = tuple(hi[i] - lo[i] for i in range(3))
    point = tuple(HANDLE_BAR[i] - lo[i] for i in range(3))
    landed = _turned(size, stand)(point)
    at = tuple(top[i] - landed[i] for i in range(3))
    with m.step(f"{title}: sign"):
        placed = m.place(sign, at=at, rot=stand)
    return fit(placed.max[2], course=z + 1)


def example(m):
    """A small entrance vestibule with a neon sign on arms over its roof."""
    from emmet_dsl import Brick, Plate

    with m.step("Ground"):
        m.fill(Plate, "Dark Bluish Gray", at=(0, -2, 0), size=(6, 4))
    for r in range(2):
        with m.step(f"Vestibule, row {r + 1}"):
            m.wall(0, 0, 1 + 3 * r, 6, depth=2, color="Dark Red", sizes=(1, 2, 4, 6))
    with m.step("Vestibule roof"):
        m.fill(Plate, "Black", at=(0, 0, 7), size=(6, 2))
    m.use("neon_sign_on_arms", x=0, y=0, z=8)
