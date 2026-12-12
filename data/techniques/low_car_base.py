# SPDX-License-Identifier: Apache-2.0
"""Low car base: a small car started on the one-piece 4 x 10 car base, its center well dropping the driver low between
the axles, with the wheels under its ends and curved mudguards over them.

m.use("low_car_base", x, y, z, color="Red", chassis="Black", rim="Light Bluish Gray", title="Car base") stands a
4-wide car 10 studs long (x to x + 10, its front to -x; y to y + 4) on the ground at z: a wheel-pin plate under each
end of a 4 x 10 car base (30029) with a small wheel on each pin (its tire inside the base's 2-stud end), a 4 x 2.5 mudguard over each wheel (overhanging the
base's ends by a stud), and in the well a steering wheel and a driver's seat (cab_seat, which keeps the driver's room
clear). Returns the z of the base's top (z + 4), where the body's sides go; the seat's top is at z + 3.
"""

JOB = "chassis"
FAMILY = "vehicle parts"
SCALE = ("figure",)
STYLE = ("town",)

PROVENANCE = """Emmet's own (session E4), written from general building knowledge: the one-piece car base with a center
well that seats a figure low in current small City cars (sets 60312 and 60453 show the look); the wheels and arches
as car_wheels mounts them. Not derived from any model file."""

PARTS = ["30029", "4600", "4624", "3641", "98282", "30640", "30663", "4079"]

OUT_LEFT = (0, 0, 1, 0, 1, 0, -1, 0, 0)
OUT_RIGHT = (0, 0, -1, 0, 1, 0, 1, 0, 0)
FLARE = 0.443  # how far the mudguard's flare stands out past the side


def _raw(m, part, color, c, turn):
    """A part placed by its LDraw origin at the DSL point c (studs, studs, plates)."""
    x, y, z = c
    return m.add_raw(part, color, (20 * y, -8 * z, -20 * x, *turn))


def build(
    m, x, y, z, color="Red", chassis="Black", rim="Light Bluish Gray", title="Car base"
):
    """The wheels, the base, the arches, and the driver; returns the z of the base's top."""
    top = z + 3  # the wheel plates' top, where the base's ends sit
    for name, ax in (("front", x), ("rear", x + 8)):
        with m.step(f"{title}: {name} wheels"):
            m.add("4600", "Light Bluish Gray", at=(ax, y + 1 - 0.7, top - 1.25))
            # Each rim's hole starts 0.4 stud in from its center, on the pin's start: the pins are at y + 0.9 and
            # y + 3.1, 0.63 of a plate under the plate's top.
            for cy, turn in ((y + 0.5, OUT_LEFT), (y + 3.5, OUT_RIGHT)):
                c = (ax + 1, cy, top - 0.63)
                _raw(m, "4624", rim, c, turn)
                _raw(m, "3641", "Black", c, turn)
    with m.step(f"{title}: base"):
        # The base's ends stand 1.25 plates over its well's underside, which hangs between the wheels.
        m.add("30029", chassis, at=(x, y, top - 1.25))
    for name, ax in (("front", x), ("rear", x + 8)):
        if name == "rear":
            # The driver goes in between: the steering wheel closes the way to the front mudguards' studs from above,
            # and the rear mudguards the way to the seat.
            m.use("cab_seat", x=x + 3, y=y + 1, z=top - 1, title=f"{title}: driver")
        with m.step(f"{title}: {name} mudguards"):
            m.add("98282", color, at=(ax - 1, y - FLARE, top + 1), rot=3)
            m.add("98282", color, at=(ax - 1, y + 2, top + 1), rot=1)
    return top + 1


def example(m):
    """The base of a small red car."""
    m.use("low_car_base", x=0, y=0, z=0)
