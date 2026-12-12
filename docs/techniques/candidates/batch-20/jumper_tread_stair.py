# SPDX-License-Identifier: Apache-2.0
"""Jumper tread stair: a light flight of bricks lapped one on the next like a sawtooth, open underneath so it can run
over a small room, each tread topped with a jumper plate so a figure stands on a stud in its middle.

m.use("jumper_tread_stair", x, y, z, steps=5, width=2, toward="+x", pattern="dots", color="Reddish Brown",
tread="Tan", title="Stair") builds `steps` steps (2 to 12) climbing toward ("+x", "-x", "+y", or "-y") over the
rectangle steps + 1 studs along the climb and `width` across (2, 3, or 4) from (x, y): bricks 2 studs deep and
`width` wide, each set a stud on and a brick up from the one under it, so each stands on the back row of studs of the
one below and the space under the flight stays open. The first stands on the studs at height z. Each brick's front
row is a tread, topped with jumper plates in `tread` (a 1 x 2 jumper on a 2-wide stair, a 1 x 3 jumper with two
studs on a 3-wide one, two 1 x 2 jumpers on a 4-wide one), so each tread is 4 plates over the brick's bottom and the
steps rise 3 plates. pattern "dots" tops every tread with jumpers; "alternate" tops every other one with a plain
tile instead. The last brick's back row is left studded for the upper floor: a plate on it is flush with the treads'
rise. It keeps clear the walk up every tread. Returns the z of the upper floor's studs (the last brick's top),
z + 3 × steps.
"""

from emmet_dsl.core import HEADROOM, in_steps

JOB = "stairs"
FAMILY = "half-stud offsets"
SCALE = ("figure",)
STYLE = ("town", "modern")

PROVENANCE = """Emmet's own (session E10), written from the method described in LEGO Icons 10312 Jazz Club [Review]
(docs/techniques/sources.json s014). Not derived from any model file."""

PARTS = ["3003", "3002", "3001", "15573", "34103", "3069b", "63864", "2431"]

BRICK = {2: "3003", 3: "3002", 4: "3001"}  # a brick 2 deep and `width` wide
JUMPERS = {
    2: [("15573", 0)],
    3: [("34103", 0)],
    4: [("15573", 0), ("15573", 2)],
}  # (part, offset across)
TILE = {2: "3069b", 3: "63864", 4: "2431"}


def build(
    m,
    x,
    y,
    z,
    steps=5,
    width=2,
    toward="+x",
    pattern="dots",
    color="Reddish Brown",
    tread="Tan",
    title="Stair",
):
    """The lapped bricks and their treads, a step at a time; returns the z of the last brick's top."""
    if toward not in ("+x", "-x", "+y", "-y"):
        raise ValueError(
            f'jumper_tread_stair: toward is "+x", "-x", "+y", or "-y", not {toward!r}'
        )
    if width not in BRICK:
        raise ValueError(f"jumper_tread_stair: width is 2, 3, or 4, not {width}")
    if not 2 <= steps <= 12:
        raise ValueError(f"jumper_tread_stair takes 2 to 12 steps, not {steps}")
    if pattern not in ("dots", "alternate"):
        raise ValueError(
            f'jumper_tread_stair: pattern is "dots" or "alternate", not {pattern!r}'
        )
    axis, up = toward[1], toward[0] == "+"
    run = steps + 1

    def rect(u0, u1, v0, v1):
        """The world min corner of the span u0..u1 along the climb and v0..v1 across."""
        a = u0 if up else run - u1
        return (x + a, y + v0) if axis == "x" else (x + v0, y + a)

    # A part's long side runs along y at rot=0: turn it when the climb runs along y.
    turn = 0 if axis == "x" else 1
    for k in range(steps):
        zb = z + 3 * k
        actions = [
            (
                1,
                lambda k=k, zb=zb: m.add(
                    BRICK[width], color, at=(*rect(k, k + 2, 0, width), zb), rot=turn
                ),
            )
        ]
        if pattern == "dots" or k % 2 == 0:
            for part, off in JUMPERS[width]:
                n = 3 if part == "34103" else 2
                actions.append(
                    (
                        1,
                        lambda k=k, zb=zb, part=part, off=off, n=n: m.add(
                            part,
                            tread,
                            at=(*rect(k, k + 1, off, off + n), zb + 3),
                            rot=turn,
                        ),
                    )
                )
        else:
            actions.append(
                (
                    1,
                    lambda k=k, zb=zb: m.add(
                        TILE[width],
                        tread,
                        at=(*rect(k, k + 1, 0, width), zb + 3),
                        rot=turn,
                    ),
                )
            )
        in_steps(m, f"{title}, step {k + 1}", actions)
    boxes = []
    for k in range(steps):
        (a, b) = rect(k, k + 1, 0, width)
        da, db = (1, width) if axis == "x" else (width, 1)
        floor = z + 3 * k + 4
        boxes.append(((a, b, floor), (a + da, b + db, floor + HEADROOM)))
    m.keep_clear(boxes, f"a figure climbing {title}")
    return z + 3 * steps


def example(m):
    """Five steps over an open space, up to a strip of upper floor on a pier."""
    from emmet_dsl import Plate

    with m.step("Ground"):
        m.fill(Plate, "Dark Bluish Gray", at=(0, 0, 0), size=(8, 2))
    top = m.use("jumper_tread_stair", x=0, y=0, z=1)
    for r in range(5):
        with m.step(f"Pier, row {r + 1}"):
            m.add("3003", "Tan", at=(6, 0, 1 + 3 * r))
    with m.step("Upper floor"):
        m.add("3021", "Medium Nougat", at=(5, 0, top), rot=1)
