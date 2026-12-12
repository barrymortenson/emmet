# SPDX-License-Identifier: AGPL-3.0-or-later
"""A truck for vehicle_facing (session E11): style-truck's 6-wide body with a windscreen on its roof toward the front
(-x), a 2 x 2 curved slope ahead of it as a hood, and a trans-red round plate at the back. `hood` turns the slope to
fall to the front ("front") or back toward the cab ("cab"); `lamp` lays the plate on top of the back ("up") or leaves
it off ("none")."""

from typing import Literal

from emmet_dsl import Model, Plate, model


@model
def facing_truck(
    hood: Literal["front", "cab"] = "front", lamp: Literal["none", "up"] = "none"
):
    """The truck."""
    m = Model()
    length = 26
    deck = m.use(
        "car_wheels", x=0, y=0, z=0, width=6, wheelbase=8, overhang=3, color="Blue"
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
    roof = floor + 11
    with m.step("Roof"):
        m.add("3027", "Blue", at=(-3, 0, roof), rot=1)
        m.add("3033", "Blue", at=(13, 0, roof), rot=1)
    with m.step("Windscreen and hood"):
        m.add("4176", "Trans Clear", at=(1, 0, roof + 1), rot=0, id="windscreen")
        m.add("15068", "Blue", at=(-3, 2, roof + 1), rot=HOOD[hood], id="hood")
    if lamp == "up":
        with m.step("Tail light"):
            m.add("6141", "Trans Red", at=(length - 4, 0, roof + 1), id="lamp")
    return m


# The quarter turns that make the hood fall each way (front is -x).
HOOD = {"front": 2, "cab": 0}
