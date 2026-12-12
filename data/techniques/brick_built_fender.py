# SPDX-License-Identifier: Apache-2.0
"""Brick-built fender: a classic pickup's or van's rounded fender, curved-top bricks on a vehicle's wheel arches so
each arch swells up and rolls outward over its wheel.

m.use("brick_built_fender", x, y, z, width=6, color="Dark Red", title="Fenders") caps the two mudguards of one axle
of a vehicle `width` studs wide (4 x 2.5 mudguards running 4 studs back from x, on its sides at rows y and
y + width - 2, as car_wheels and mudguard_wheel_arch put them; the front is -x) with a 2 x 4 curved-top brick (6081)
on each, its curve rolling down to the outside, from z, the mudguards' top. Returns the z of the caps' top.
"""

JOB = "wheel"
FAMILY = "curved slopes"
SCALE = ("figure",)
STYLE = ("classic",)

PROVENANCE = """Emmet's own (session E4), written from general building knowledge: classic pickups and vans in current
sets round their fenders with curved-top bricks (set 10290's front fenders show the look). Not derived from any model
file."""

# The view its render is taken from (scripts/render-techniques); iso shows a vehicle from behind.
VIEW = "left"

PARTS = ["6081"]


def build(m, x, y, z, width=6, color="Dark Red", title="Fenders"):
    """A curved-top brick on each mudguard; returns the z of their top."""
    if width < 4:
        raise ValueError(
            f"brick_built_fender needs a vehicle 4 or more studs wide, not {width}"
        )
    with m.step(title):
        # 6081 runs 4 studs along y and curves down to +x; a quarter turn either way lays it along the side,
        # curving out to -y (rot 3, the left) or +y (rot 1, the right).
        m.add("6081", color, at=(x, y, z), rot=3, id=f"{title.lower()}/left")
        m.add(
            "6081", color, at=(x, y + width - 2, z), rot=1, id=f"{title.lower()}/right"
        )
    return z + 4


def example(m):
    """The front end of a 6-wide classic pickup: car_wheels' arches, a fender swelling over each front wheel, and the
    hood between them."""
    from emmet_dsl import Brick, Plate, Tile

    body = "Medium Azure"
    deck = m.use(
        "car_wheels", x=0, y=0, z=0, width=6, wheelbase=6, overhang=2, color=body
    )
    top = m.use("brick_built_fender", x=-1, y=0, z=deck + 3, width=6, color=body)
    with m.step("Hood block"):
        m.add(Brick(2, 4), body, at=(-1, 2, deck), rot=1)
        m.fill(Plate, body, at=(-1, 2, deck + 3), size=(4, 2))
        m.fill(Plate, body, at=(-1, 2, deck + 4), size=(4, 2))
    with m.step("Hood top"):
        m.add("15068", body, at=(-1, 2, top - 2), rot=2)
        m.fill(Plate, body, at=(1, 2, top - 2), size=(2, 2))
        m.fill(Tile, body, at=(1, 2, top - 1), size=(2, 2))
