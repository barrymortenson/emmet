# SPDX-License-Identifier: Apache-2.0
"""Studs-out shop sign: a shop's name board across its fascia, a tiled panel built flat and mounted on side-stud
bricks in the wall, framed at its ends, with lettering tiles where a set's sticker would go.

m.use("studs_out_shop_sign", x, y, z, length=8, color="Tan", frame="Black", sign="White", text="Red", title="Sign")
builds one course of a front wall (its face to -y) `length` studs long from (x, y) at z, with 1 x 4 bricks with studs
on the side in it, and mounts a sign panel on their end studs: a 2 x `length` plate in `frame`, 2 x 2 tiles in `frame`
at its ends, and between them a row of tiles in `sign` over a row of 1 x 1 tiles alternating `text` and `sign`, the lettering
a printed tile or a sticker would carry. `length` is 8 or 12. The panel stands 2 studs (5 plates) tall, centered on the
side studs, and a plate's thickness out from the wall. Returns the z of the course's top.
"""

from emmet_dsl import Tile

JOB = "sign"
FAMILY = "studs out"
SCALE = ("figure",)
STYLE = ("town",)

PROVENANCE = """Emmet's own (session E4), written from general building knowledge: a shop's name board built flat as a
tiled panel and set studs-out on bricks with studs on the side across the fascia, as current City shops and modular
buildings carry it. Not derived from any model file."""

PARTS = ["30414", "3034", "2445", "3068b", "2431", "6636", "3070b"]
PLATES = {8: "3034", 12: "2445"}


def _panel(m, length, frame, sign, text):
    with m.step("Board"):
        m.add(PLATES[length], frame, at=(0, 0, 0), id="plate")
    with m.step("Frame"):
        m.add("3068b", frame, at=(0, 0, 1))
        m.add("3068b", frame, at=(0, length - 2, 1))
    with m.step("Face"):
        m.row(Tile, sign, at=(0, 2, 1), length=length - 4, axis="y")
        for i in range(length - 4):
            m.add("3070b", text if i % 2 == 0 else sign, at=(1, 2 + i, 1))


def build(
    m,
    x,
    y,
    z,
    length=8,
    color="Tan",
    frame="Black",
    sign="White",
    text="Red",
    title="Sign",
):
    """The course of side-stud bricks and the mounted panel; returns the course's top."""
    if length not in PLATES:
        raise ValueError(f"studs_out_shop_sign takes a length of 8 or 12, not {length}")
    with m.step(f"{title}: side-stud bricks"):
        bricks = [
            m.add("30414", color, at=(x + i, y, z), rot=3) for i in range(0, length, 4)
        ]
    first = bricks[0].connectors(kind="stud", facing="-y")
    last = bricks[-1].connectors(kind="stud", facing="-y")
    panel = m.submodel(
        f"{title} panel", _panel, length=length, frame=frame, sign=sign, text=text
    )
    with m.step(f"{title}: board"):
        m.mount(
            panel,
            onto=[first[0], last[-1]],
            using=["plate:anti-stud 1", f"plate:anti-stud {3 * (length - 1) + 1}"],
            id=f"{title.lower()}-panel",
        )
    return z + 3


def example(m):
    """A shop's fascia: a course of wall with its sign, on two courses of wall."""
    with m.step("Base"):
        m.add("3034", "Dark Bluish Gray", at=(0, 0, 0), rot=1)
    m.wall(0, 0, 1, 8, color="Tan", rows=2)
    top = m.use("studs_out_shop_sign", x=0, y=0, z=7)
    m.wall(0, 0, top, 8, color="Tan", rows=1)
