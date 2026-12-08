# SPDX-License-Identifier: Apache-2.0
"""Tow hitch and exhaust: the small details at a vehicle's back, a towball standing out under the tail and an exhaust,
a chrome pipe out of the back corner or an upright stack clipped beside a truck's cab.

m.use("tow_hitch_exhaust", x, y, z, width=6, exhaust="pipe", color="Black", chrome="Flat Silver", title="Hitch") works
on the chassis's last 2 studs (x to x + 2, its back to +x) across `width` studs from y, on its studs at z: a 2 x 2
towball plate on the middle two rows, the ball standing out past the back, and an `exhaust`: "pipe" a 3-long bar held in
a side clip at the left back corner, poking 1 stud out the back; "stack" a 3-long bar standing upright in a clip on two
round bricks at the front left corner (x), out past the side, a truck's exhaust stack beside its cab; or None. The pipe
needs a width of 6 or more. Returns the z of the towball plate's top, where the tail goes.
"""

JOB = "vehicle detail"
FAMILY = "round parts"
SCALE = ("figure",)
STYLE = ("any",)

PROVENANCE = """Emmet's own (session E4), written from general building knowledge: the towball plate under the tail and
the clipped bar exhausts of current City pickups and trucks (sets 60439 and 60284 show the look). Not derived from any
model file."""

PARTS = ["15456", "11476", "4085c", "87994", "3062b"]


def build(
    m,
    x,
    y,
    z,
    width=6,
    exhaust="pipe",
    color="Black",
    chrome="Flat Silver",
    title="Hitch",
):
    """The towball plate and the exhaust; returns the z of the plate's top."""
    if width == 4 and exhaust == "pipe":
        raise ValueError(
            "tow_hitch_exhaust's pipe needs a width of 6 or more: at 4 it meets the towball"
        )
    if width < 4 or width % 2 or exhaust not in ("pipe", "stack", None):
        raise ValueError(
            f"tow_hitch_exhaust takes an even width of 4 or more and exhaust 'pipe', 'stack', or None, not {width}, {exhaust!r}"
        )
    with m.step(f"{title}: towball"):
        # The ball hangs half a plate below the plate's underside, so the part's lowest point is under z.
        m.add("15456", color, at=(x, y + width // 2 - 1, z - 0.5))
    if exhaust == "pipe":
        with m.step(f"{title}: exhaust pipe"):
            clip = m.add("11476", color, at=(x + 1, y, z - 0.18), rot=1)
            m.attach("87994", chrome, onto=clip.connector("clip 1"))
    elif exhaust == "stack":
        with m.step(f"{title}: exhaust stack"):
            # Two round bricks lift the clip so the bar, held at its middle, stands clear of the chassis; the clip
            # reaches 0.7 stud out past the side.
            m.add("3062b", color, at=(x, y, z))
            m.add("3062b", color, at=(x, y, z + 3))
            clip = m.add("4085c", color, at=(x, y - 0.7, z + 6), rot=3)
            m.attach("87994", chrome, onto=clip.connector("clip 1"))
    return z + 1


def example(m):
    """A towball and an exhaust pipe on the end of a 6-wide chassis."""
    from emmet_dsl import Plate

    with m.step("Chassis"):
        m.fill(Plate, "Black", at=(0, 0, 0), size=(4, 6))
    m.use("tow_hitch_exhaust", x=2, y=0, z=1)
