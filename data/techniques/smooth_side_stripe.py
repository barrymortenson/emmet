# SPDX-License-Identifier: Apache-2.0
"""Smooth side stripe: a vehicle's side built studs-out, bricks with studs on the side in the body wall and long tiles
on them in an accent color, so the side reads smooth with a livery stripe along it.

m.use("smooth_side_stripe", x, y, z, length=8, side="left", color="Blue", stripe="White", title="Side stripe") lays a
course of side-stud bricks `length` studs along x from (x, y, z) in the side wall of a vehicle (y its outer row; "left"
faces -y, "right" faces +y) and covers their side studs with 1 x 4 and 1 x 2 tiles in `stripe`. `length` is even, 2 or
more. Returns the z of the course's top.
"""

JOB = "vehicle side"
FAMILY = "studs out"
SCALE = ("figure",)
STYLE = ("modern",)

PROVENANCE = """Emmet's own (session E4), written from general building knowledge: studs-out side panels covered in tiles
for a smooth side and a livery stripe, as current City cars and service vehicles carry them (sets 60487 and 60440 show
the look). Not derived from any model file."""

PARTS = ["30414", "11211", "2431", "3069b"]


def build(
    m, x, y, z, length=8, side="left", color="Blue", stripe="White", title="Side stripe"
):
    """The side-stud course and its tiles; returns the z of its top."""
    if length < 2 or length % 2:
        raise ValueError(
            f"smooth_side_stripe takes an even length of 2 or more, not {length}"
        )
    if side not in ("left", "right"):
        raise ValueError(
            f"smooth_side_stripe's side is 'left' or 'right', not {side!r}"
        )
    out = "-y" if side == "left" else "+y"
    # The bricks run along x with their studs out to the side: 1 x 4s, and a 1 x 2 with two side studs for the rest.
    rot = 3 if side == "left" else 1
    with m.step(f"{title}: side-stud bricks"):
        bricks, a = [], 0
        while a < length:
            part, n = ("30414", 4) if length - a >= 4 else ("11211", 2)
            bricks.append((m.add(part, color, at=(x + a, y, z), rot=rot), n))
            a += n
    with m.step(f"{title}: tiles"):
        for brick, n in bricks:
            studs = brick.connectors(kind="stud", facing=out)
            m.attach("2431" if n == 4 else "3069b", stripe, onto=studs)
    return z + 3


def example(m):
    """A stripe along both sides of a 6-wide body, 8 long, on a plate."""
    from emmet_dsl import Plate

    with m.step("Base"):
        m.fill(Plate, "Blue", at=(0, 0, 0), size=(8, 6))
    m.use("smooth_side_stripe", x=0, y=0, z=1, length=8, side="left")
    m.use("smooth_side_stripe", x=0, y=5, z=1, length=8, side="right")
