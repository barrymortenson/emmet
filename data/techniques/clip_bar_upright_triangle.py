# SPDX-License-Identifier: Apache-2.0
"""Clip bar upright triangle: a triangle standing in the upright plane, a base and a post of bricks and plates closed
by a sloping panel of plates with a handle at each end, held at both corners by clip plates facing each other, on a
whole-number triangle so both handles land in their clips: a roof truss, a ramp brace, a wing strut.

m.use("clip_bar_upright_triangle", x, y, z, shape="3-4-5", count=1, spacing=4, color="Reddish Brown", panel="Medium
Nougat", finish="tiles", title="Truss") builds, on the studs at z, `count` (1 to 6) triangles in the x-z plane, the
first on the row y, each next `spacing` (2 to 8) studs further along y. Each is a 1-wide base plate from x; on its
left end a post 2 studs long topped by a plate 1 x 2 with a clip on its end (63868) facing +x; on its right end a
plate and another such clip plate facing -x, a plate up so its clip clears the base. shape: "3-4-5" puts the clips 3
studs apart across and 10 plates (4 studs) apart up, so the panel's handles are 5 studs apart; "6-8-10" 6 across and
20 plates up; "8-6-10" 8 across and 15 plates up, the panel 10 long. The panel is two plates 1 x 2 with a handle on
the end (60478), handles outward, with a 1 x 5 plate between them for the 10-long shapes, tied together by a layer
of tiles (finish "tiles") or plates (finish "studs", to build on), which faces into the triangle (the outer face
shows the handle plates' undersides; a roof goes over it); it hangs on the lower clip by one handle and is turned up
until its other handle snaps into the upper clip. Both clip plates' offsets (their clip 6 LDU above their plate's
bottom, half a stud past its end, like the handles) cancel because the two face each other at the same height above
their plates, so the triangle of clip centers is exactly the whole-number one. Returns the z of the post's top.
"""

import math

JOB = "angle and brace"
FAMILY = "bars and clips"
SCALE = ("figure",)
STYLE = ("town", "medieval", "modern")

PROVENANCE = """Emmet's own (session E10), written from the method described in Clip-based LEGO Pythagorean
triangles: Escaping the grid (docs/techniques/sources.json s128). Not derived from any model file."""

PARTS = [
    "63868",
    "60478",
    "78329",
    "2431",
    "6636",
    "63864",
    "3710",
    "3666",
    "3623",
    "3460",
    "4477",
    "60479",
    "3004",
    "3023b",
]

SHAPES = {
    "3-4-5": (3, 10, 5),
    "6-8-10": (6, 20, 10),
    "8-6-10": (8, 15, 10),
}  # across (studs), up (plates), panel
CLIP_DROP = 1.448 / 8  # plates the clip of a 63868 reaches below its plate
PLATES = {8: "3460", 10: "4477", 11: "60479", 13: "60479"}
TOPS = {
    "tiles": {4: "2431", 6: "6636", 3: "63864"},
    "studs": {4: "3710", 6: "3666", 3: "3623"},
}


def _panel(m, length, finish, tint):
    """The panel lying flat along +x: a handle plate at each end, its handle outward, the handles `length` studs
    apart, and the tie layer over them."""
    m.add("60478", tint, at=(0, 0, 0), rot=1, id="lo")
    if length == 5:
        m.add("60478", tint, at=(2.8, 0, 0), rot=3, id="hi")
        m.add(TOPS[finish][4], tint, at=(0.8, 0, 1), rot=1, id="tie")
    else:
        m.add("78329", tint, at=(2.8, 0, 0), rot=1, id="middle")
        m.add("60478", tint, at=(7.8, 0, 0), rot=3, id="hi")
        m.add(TOPS[finish][6], tint, at=(0.8, 0, 1), rot=1, id="tie")
        m.add(TOPS[finish][3], tint, at=(6.8, 0, 1), rot=1, id="tie-2")


def build(
    m,
    x,
    y,
    z,
    shape="3-4-5",
    count=1,
    spacing=4,
    color="Reddish Brown",
    panel="Medium Nougat",
    finish="tiles",
    title="Truss",
):
    """The bases, posts, and clip plates, then each panel; returns the z of the posts' top."""
    if shape not in SHAPES:
        raise ValueError(
            f"clip_bar_upright_triangle's shape is one of {', '.join(SHAPES)}, not {shape!r}"
        )
    if not 1 <= count <= 6 or not 2 <= spacing <= 8:
        raise ValueError(
            f"clip_bar_upright_triangle takes 1 to 6 triangles, 2 to 8 apart, not {count}, {spacing}"
        )
    if finish not in TOPS:
        raise ValueError(
            f"clip_bar_upright_triangle's finish is 'tiles' or 'studs', not {finish!r}"
        )
    across, up, length = SHAPES[shape]
    base = across + 5
    post = (
        up + 1
    )  # plates over the base: the right clip plate stands on one plate, the left on the post
    bricks, plates = divmod(post, 3)
    sub = m.submodel(
        f"{title}: panel", _panel, length=length, finish=finish, tint=panel
    )
    # The panel hangs on the lower clip by its first handle, turned up past upright by the triangle's angle.
    angle = -(180 - math.degrees(math.atan2(8 * up, 20 * across)))
    for i in range(count):
        yy = y + i * spacing
        with m.step(f"{title} {i + 1}: base and post"):
            m.add(PLATES[base], color, at=(x, yy, z), rot=1)
            for k in range(bricks):
                m.add("3004", color, at=(x, yy, z + 1 + 3 * k), rot=1)
            for k in range(plates):
                m.add("3023b", color, at=(x, yy, z + 1 + 3 * bricks + k), rot=1)
        with m.step(f"{title} {i + 1}: clips"):
            # A clip plate's footprint starts at its clip, which reaches past the plate's end and below its bottom.
            m.add("63868", color, at=(x, yy, z + 1 + post - CLIP_DROP), rot=3)
            m.add("3023b", color, at=(x + across + 3, yy, z + 1), rot=1)
            low = m.add(
                "63868", color, at=(x + across + 2.3, yy, z + 2 - CLIP_DROP), rot=1
            )
        with m.step(f"{title} {i + 1}: panel"):
            m.hinge(sub, onto=low.connector("clip 1"), using="lo:bar 1", angle=angle)
    return z + 2 + post


def example(m):
    """Two 3-4-5 trusses side by side."""
    m.use("clip_bar_upright_triangle", x=0, y=0, z=0, count=2, spacing=3)
