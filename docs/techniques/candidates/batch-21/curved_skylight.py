# SPDX-License-Identifier: Apache-2.0
"""Curved skylight: a rounded glass rooflight on a flat roof, curved windscreens set back to back over a brick curb.

m.use("curved_skylight", x, y, z, length=8, rows=1, tint="clear", color="Light Bluish Gray", frame_color="Dark Bluish
Gray", title="Skylight") builds, on the studs of a flat roof at height z, a skylight 6 studs across (along x) and
`length` studs long (along y; 4, 8, 12, or 16) from its front-left corner (x, y): a curb of bricks `rows` tall (1 or 2)
around the opening, with interlocking corners; a frame of plates on it in frame_color, which ties the curb's corners;
and on the frame two rows of Windscreen 3 x 4 x 1.333 back to back, each held by its back edge on a long side and
curving up and over to meet the other in the middle, so the glass makes a low rounded hump with no bar down it. tint is the glass: "clear",
"blue" (Trans-Light Blue), or "smoked" (Trans-Black). The opening under it is where the roof's own plates are left out;
the technique doesn't cut it. It brings its own steps and returns the z of the glass's top.
"""

from emmet_dsl import Plate
from emmet_dsl.core import in_steps

JOB = "roof detail"
FAMILY = "frames and glass"
SCALE = ("figure",)
STYLE = ("modern", "town")

PROVENANCE = """Emmet's own (session E10), written from the method described in Review: 10297 Boutique Hotel
(docs/techniques/sources.json s013). Not derived from any model file."""

PARTS = ["2437", "3710", "3666", "3460", "4162", "3004", "3010", "3009", "3008", "3622"]

TINTS = {"clear": "Trans-Clear", "blue": "Trans-Light Blue", "smoked": "Trans-Black"}


def build(
    m,
    x,
    y,
    z,
    length=8,
    rows=1,
    tint="clear",
    color="Light Bluish Gray",
    frame_color="Dark Bluish Gray",
    title="Skylight",
):
    """The curb, its frame, and the glass; returns the z of the glass's top."""
    if length not in (4, 8, 12, 16):
        raise ValueError(
            f"curved_skylight takes a length of 4, 8, 12, or 16 studs, not {length}"
        )
    if rows not in (1, 2):
        raise ValueError(f"curved_skylight takes a curb 1 or 2 rows tall, not {rows}")
    if tint not in TINTS:
        raise ValueError(f"tint={tint!r} isn't a tint: use {', '.join(TINTS)}")
    for r in range(rows):
        with m.step(f"{title}: curb, row {r + 1}"):
            m.wall(x, y, z + 3 * r, 6, depth=length, color=color)
    zf = z + 3 * rows
    with m.step(f"{title}: frame"):
        for a in (0, 5):
            m.row(Plate, frame_color, at=(x + a, y, zf), length=length, axis="y")
        for b in (y, y + length - 1):
            m.add("3710", frame_color, at=(x + 1, b, zf), rot=1)
    zt = zf + 1
    glass = TINTS[tint]
    panes = []
    for k in range(length // 4):
        panes.append(
            (1, lambda k=k: m.add("2437", glass, at=(x, y + 4 * k, zt), rot=2))
        )
        panes.append(
            (1, lambda k=k: m.add("2437", glass, at=(x + 3, y + 4 * k, zt), rot=0))
        )
    in_steps(m, f"{title}: glass", panes)
    return zt + 4


def example(m):
    """A curved skylight on a patch of flat roof."""
    with m.step("Roof"):
        m.fill(Plate, "Dark Bluish Gray", at=(0, 0, 0), size=(10, 12))
    m.use("curved_skylight", x=2, y=2, z=1)
