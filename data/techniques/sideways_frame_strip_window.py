# SPDX-License-Identifier: Apache-2.0
"""Sideways frame strip window: a long, low ribbon window, 1 x 4 x 6 frames with their glass laid on their sides end to
end in a wall.

m.use("sideways_frame_strip_window", x, y, z, count=1, sill=1, above=1, color="White", frame_color="Black",
mullion="Black", glass="Trans-Clear", title="Strip window") builds a front wall (its face to -y) one stud thick from
(x, y), standing on the studs at z, around a strip of `count` frames (1 to 3), each a Door 1 x 4 x 6 Frame with the
Glass for Window 1 x 4 x 6 in it, turned on its side so it runs 7.2 studs along x and 10 plates up. The strip is a
sub-assembly built upright, frame, glass, two plates 1 x 4 (the mullion between two frames, in the mullion color),
frame, and so on, ending in one plate whose studs meet the right jamb, so each frame takes 8 studs; then it's mounted
by its first frame's four anti-studs on the side studs of two brackets 1 x 1 - 2 x 1 up in the left jamb, one over
the other. Under it are `sill` rows of bricks (1 to 4), beside it one stud of wall at each end, 3 bricks and a plate
tall, and over it `above` rows (1 to 4), the first of which bridges it (2 or more over 2 or 3 frames, whose two lintel
courses break joint). The wall is 8 x count + 2 studs long. Returns the z of the wall's top.
"""

from emmet_dsl import Brick, Plate

JOB = "window"
FAMILY = "frames and glass"
SCALE = ("figure",)
STYLE = ("modern",)

PROVENANCE = """Emmet's own (session E10), written from the method described in Getting Started: MOC'ing the LEGO
Modular Building Standard and Review: 10312 Jazz Club (docs/techniques/sources.json s008, s019). Not derived from any
model file."""

PARTS = [
    "60596",
    "57895",
    "3710",
    "73825",
    "3024",
    "3005",
    "3004",
    "3622",
    "3010",
    "3009",
    "3008",
    "3023b",
    "3623",
    "3666",
    "3460",
]

# The glass's corner in its frame, the frame at rot=0 (modern_shop_window's measure).
GLASS_AT = (0.15, 0.2125, 0.9375)


def _strip(m, count, frame_color, mullion, glass):
    """The strip built upright: each frame with its glass, then two plates 1 x 4 on its studs (a plate and a tile on
    the last), so each frame and its cap come to 20 plates."""
    for i in range(count):
        z0 = 20 * i
        with m.step(f"Frame {i + 1}"):
            m.add("60596", frame_color, at=(0, 0, z0), id=f"frame{i + 1}")
            m.add(
                "57895",
                glass,
                at=(GLASS_AT[0], GLASS_AT[1], z0 + GLASS_AT[2]),
                id=f"glass{i + 1}",
            )
        with m.step(f"Cap {i + 1}"):
            m.add("3710", mullion, at=(0, 0, z0 + 18), rot=0, id=f"cap{i + 1}a")
            if i < count - 1:
                m.add("3710", mullion, at=(0, 0, z0 + 19), id=f"cap{i + 1}b")


def build(
    m,
    x,
    y,
    z,
    count=1,
    sill=1,
    above=1,
    color="White",
    frame_color="Black",
    mullion="Black",
    glass="Trans-Clear",
    title="Strip window",
):
    """The wall and its strip window on its side; returns the z of the wall's top."""
    if not 1 <= count <= 3:
        raise ValueError(
            f"sideways_frame_strip_window takes 1 to 3 frames, not {count}"
        )
    if not 1 <= sill <= 4 or not 1 <= above <= 4:
        raise ValueError(
            f"sideways_frame_strip_window takes 1 to 4 rows under the strip and 1 to 4 over it, not {sill} and {above}"
        )
    if count > 1 and above < 2:
        raise ValueError(
            "sideways_frame_strip_window needs 2 rows or more over a strip of 2 or 3 frames: no one brick spans it"
        )
    run = 8 * count
    length = run + 2
    m.wall(x, y, z, length, color=color, rows=sill)
    zw = z + 3 * sill
    with m.step(f"{title}: left jamb"):
        low = m.add("73825", color, at=(x, y, zw))
        m.add("3005", color, at=(x, y, zw + 1))
        m.add("3024", color, at=(x, y, zw + 4))
        high = m.add("73825", color, at=(x, y, zw + 5))
        m.add("3005", color, at=(x, y, zw + 6))
        m.add("3024", color, at=(x, y, zw + 9))
    strip = m.submodel(
        f"Strip window {count}",
        _strip,
        count=count,
        frame_color=frame_color,
        mullion=mullion,
        glass=glass,
    )
    with m.step(f"{title}: strip"):
        m.mount(
            strip,
            onto=[
                *low.connectors(kind="stud", facing="+x"),
                *high.connectors(kind="stud", facing="+x"),
            ],
            using=[f"frame1:anti-stud {k}" for k in (1, 2, 3, 4)],
        )
    with m.step(f"{title}: right jamb"):
        m.stack("3005", color, at=(x + length - 1, y, zw), count=3)
        m.add("3024", color, at=(x + length - 1, y, zw + 9))
    zl = zw + 10
    # One brick spans a single frame; a longer strip gets two lintel courses whose joints miss each other.
    courses = (None,) if count == 1 else (8, 10)
    for i, first in enumerate(courses):
        with m.step(f"{title}: lintel, course {i + 1}"):
            m.row(Brick, color, at=(x, y, zl + 3 * i), length=length, first=first)
    if above > len(courses):
        m.wall(
            x, y, zl + 3 * len(courses), length, color=color, rows=above - len(courses)
        )
    return zl + 3 * above


def example(m):
    """A strip of two frames on their sides in a white wall, on a plate."""
    with m.step("Floor"):
        m.fill(Plate, "Dark Bluish Gray", at=(0, 0, 0), size=(18, 2))
    m.use("sideways_frame_strip_window", x=0, y=0, z=1, count=2, above=2)
