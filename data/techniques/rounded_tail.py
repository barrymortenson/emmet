# SPDX-License-Identifier: Apache-2.0
"""Rounded tail: a car's or van's rear, a black bumper, a course of trans-red tail lights and a license plate built
studs-back, and curved slopes rolling down over the top to it.

m.use("rounded_tail", x, y, z, width=6, color="Red", bumper="Black", lights="Trans-Red", plate="White", title="Tail")
builds a vehicle's last 2 studs (x to x + 2, its back to +x) across `width` studs (y to y + width) on chassis studs at
z: a bumper plate, then a course whose back face is studs-out (a headlight brick at each end with a round trans-red
tile, side-stud bricks between with a 1 x 2 license plate in `plate` in the middle and tiles in the body color beside
it), then 2 x 2 curved slopes over the top falling to the back. `width` is 4 or 6. Returns the z of the course's top,
where the curves start (the roof or a rear window goes on the front column, x).
"""

JOB = "vehicle rear"
FAMILY = "curved slopes"
SCALE = ("figure",)
STYLE = ("modern",)

PROVENANCE = """Emmet's own (session E4), written from general building knowledge: the rounded rear of current City
cars, tail lights and plate set into a smooth back face under a curved top (sets 60312 and 60487 show the look). Not
derived from any model file."""

PARTS = [
    "3623",
    "3710",
    "3666",
    "4070",
    "98138",
    "11211",
    "30414",
    "3069b",
    "3070b",
    "3010",
    "3009",
    "15068",
]


def build(
    m,
    x,
    y,
    z,
    width=6,
    color="Red",
    bumper="Black",
    lights="Trans-Red",
    plate="White",
    title="Tail",
):
    """The bumper, the light course, and the curves; returns the z of the course's top."""
    if width not in (4, 6):
        raise ValueError(f"rounded_tail takes a width of 4 or 6, not {width}")
    long_plate = "3710" if width == 4 else "3666"
    with m.step(f"{title}: bumper"):
        m.add(long_plate, color, at=(x, y, z))
        m.add(long_plate, bumper, at=(x + 1, y, z))
    with m.step(f"{title}: tail lights"):
        m.add("3010" if width == 4 else "3009", color, at=(x, y, z + 1))
        for side in (y, y + width - 1):
            light = m.add("4070", color, at=(x + 1, side, z + 1))
            m.attach("98138", lights, onto=light.connector("stud 1"))
    with m.step(f"{title}: plate"):
        mid = m.add("11211" if width == 4 else "30414", color, at=(x + 1, y + 1, z + 1))
        studs = mid.connectors(kind="stud", facing="+x")
        if width == 4:
            m.attach("3069b", plate, onto=studs)
        else:
            m.attach("3070b", color, onto=studs[0])
            m.attach("3069b", plate, onto=studs[1:3])
            m.attach("3070b", color, onto=studs[3])
    with m.step(f"{title}: curves"):
        for b in range(0, width, 2):
            m.add("15068", color, at=(x, y + b, z + 4))
    return z + 4


def example(m):
    """The tail of a 6-wide car on the end of its chassis plate."""
    from emmet_dsl import Plate

    with m.step("Chassis"):
        m.fill(Plate, "Black", at=(0, 0, 0), size=(4, 6))
    m.use("rounded_tail", x=2, y=0, z=1)
