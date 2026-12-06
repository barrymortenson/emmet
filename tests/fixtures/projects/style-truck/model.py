# SPDX-License-Identifier: AGPL-3.0-or-later
"""A beginner's truck for the style warnings (session E5): 6 wide, plain plates and bricks stacked on car_wheels,
studs showing on top. `length` sets the body's length (26 is too long for 6 wide, 20 isn't); `studded` marks every
part's studs as shown on purpose; `base` stands it on a baseplate."""

from typing import Literal

from emmet_dsl import Model, Plate, model


@model
def style_truck(
    length: Literal[20, 26] = 26, studded: bool = False, base: bool = False
):
    """The truck."""
    m = Model()
    z = 0
    if base:
        with m.step("Base"):
            m.add("3811", "Green", at=(-6, -13, 0), id="base")
        z = 1
    # The spine runs x -3 to 13; the arches sit over x -1 to 3 and 7 to 11.
    deck = m.use(
        "car_wheels", x=0, y=0, z=z, width=6, wheelbase=8, overhang=3, color="Blue"
    )
    with m.step("Spacers between the arches"):
        for x0, n in ((-3, 2), (3, 4), (11, 2)):
            m.fill(Plate, "Blue", at=(x0, 1, deck), size=(n, 4))
            m.fill(Plate, "Blue", at=(x0, 1, deck + 1), size=(n, 4))
            m.fill(Plate, "Blue", at=(x0, 1, deck + 2), size=(n, 4))
    floor = deck + 3
    with m.step("Floor"):
        m.fill(Plate, "Blue", at=(-3, 0, floor), size=(16, 6))
        m.fill(Plate, "Blue", at=(13, 0, floor), size=(length - 16, 6))
    with m.step("Floor tie"):
        m.fill(Plate, "Blue", at=(5, 0, floor + 1), size=(length - 8, 6))
    for k in range(3):
        with m.step(f"Course {k + 1}"):
            for side in (0, 5):
                for a in range(k % 2, length - 1, 2):
                    m.add("3004", "Blue", at=(-3 + a, side, floor + 2 + 3 * k), rot=1)
    with m.step("Roof"):
        # 6-wide plates, so the middle rows rest on the walls with the rest.
        m.add("3027", "Blue", at=(-3, 0, floor + 11), rot=1)
        m.add("3033" if length == 26 else "3032", "Blue", at=(13, 0, floor + 11), rot=1)
    if studded:
        m.studded(*[i for i, p in m._ids.items() if p.sub is None])
    return m
