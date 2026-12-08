# SPDX-License-Identifier: Apache-2.0
"""Mudguard wheel arch: one axle of a 6-wide City vehicle with a current mudguard over each wheel and the body's
lower edge sweeping down from the arch's top on curved slopes, so the fender follows the wheel.

m.use("mudguard_wheel_arch", x, y, z, kind="low", color="Red", chassis="Black", rim="Light Bluish Gray",
title="Arch") stands one axle of a vehicle 6 studs wide (y to y + 6) on the ground at height z, the axle 2 studs long
from x (the front is -x): two wheel-pin plates under a 4 x 8 spine plate, a 14 mm rim and 21 mm tire on each pin, a
mudguard over each tire (`kind` "low" the 4 x 2.5 x 1, "tall" the 4 x 2.5 x 2, "rounded" the 4 x 2.5 x 2 with rounded
ends), and on each side a curved slope in front of and behind it whose high end meets the arch's top. Call it once
for each axle. Returns the z of the spine's top, the deck the body's floor goes on.
"""

from emmet_dsl import Plate

JOB = "wheel"
FAMILY = "vehicle parts"
SCALE = ("figure",)
STYLE = ("modern",)

PROVENANCE = """Emmet's own (session E4), written from general building knowledge: current City cars and vans set a
mudguard over each wheel and run the body's lower edge down from it in curves (sets 60487 and 60440 show the look).
The axle is built as car_wheels builds its 6-wide one. Not derived from any model file."""

PARTS = ["4488", "11208", "11209", "98282", "50745", "35789", "3035", "3023b", "11477"]

TIRE = 26.25 / 8  # the tire's radius in plates
OUT_LEFT = (0, 0, 1, 0, 1, 0, -1, 0, 0)
OUT_RIGHT = (0, 0, -1, 0, 1, 0, 1, 0, 0)
# kind: the mudguard, how far its flare stands past the body's side, and its bottom below the spine's top.
KINDS = {
    "low": ("98282", 0.443, 0),
    "tall": ("50745", 0.4, 2),
    "rounded": ("35789", 0.49, 2),
}


def _raw(m, part, color, c, turn):
    """A part placed by its LDraw origin at the DSL point c (studs, studs, plates)."""
    x, y, z = c
    return m.add_raw(part, color, (20 * y, -8 * z, -20 * x, *turn))


def build(
    m,
    x,
    y,
    z,
    kind="low",
    color="Red",
    chassis="Black",
    rim="Light Bluish Gray",
    title="Arch",
):
    """The axle, the spine, the mudguards, and the slopes either side; returns the z of the spine's top."""
    if kind not in KINDS:
        raise ValueError(
            f"mudguard_wheel_arch's kind is 'low', 'tall', or 'rounded', not {kind!r}"
        )
    part, flare, drop = KINDS[kind]
    top = z + 4  # the wheel-pin plates' top: the tires stand on z
    with m.step(f"{title}: axle"):
        m.add("4488", "Light Bluish Gray", at=(x, y + 0.3, top - 2), rot=2)
        m.add("4488", "Light Bluish Gray", at=(x, y + 3, top - 2), rot=0)
        for cy, turn in ((y + 0.375, OUT_LEFT), (y + 6 - 0.375, OUT_RIGHT)):
            _raw(m, "11208", rim, (x + 1, cy, z + TIRE), turn)
            _raw(m, "11209", "Black", (x + 1, cy, z + TIRE), turn)
    with m.step(f"{title}: spine"):
        m.add(Plate(4, 8), chassis, at=(x - 3, y + 1, top), rot=1)
    with m.step(f"{title}: fender plates"):
        for ax in (x - 3, x + 3):
            for side in (y, y + 4):
                for a in (ax, ax + 1):
                    m.add("3023b", color, at=(a, side, top + 1))
    with m.step(f"{title}: fender slopes"):
        for ax, rot in ((x - 3, 2), (x + 3, 0)):
            for edge in (y, y + 5):
                m.add("11477", color, at=(ax, edge, top + 2), rot=rot)
    with m.step(f"{title}: mudguards"):
        m.add(part, color, at=(x - 1, y - flare, top + 1 - drop), rot=3)
        m.add(part, color, at=(x - 1, y + 4, top + 1 - drop), rot=1)
    return top + 1


def example(m):
    """A front axle with low mudguards, on a 6-wide vehicle's side."""
    m.use("mudguard_wheel_arch", x=0, y=0, z=0, kind="low", color="Red")
