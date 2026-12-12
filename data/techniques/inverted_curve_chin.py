# SPDX-License-Identifier: Apache-2.0
"""Inverted curve chin: the underside of a vehicle's nose or bumper tucked in on inverted curved slopes, so the front
curves under instead of standing as a square block.

m.use("inverted_curve_chin", x, y, z, width=6, length=4, color="Red", title="Chin") hangs a row of inverted curved
slopes `width` studs across (along y from y) at the car's front edge x (the front is -x), their bellies curving up to
the front from z: a 2 x 2 inverted curve for each pair of studs (a 2 x 1 for an odd one), its back step leveled with a
plate, each under a plate `length` studs long (2 to 4) that carries the nose above and reaches back to the chassis.
Returns the z of the plate's top, where the grille and lights go.
"""

from emmet_dsl import Plate

JOB = "vehicle front"
FAMILY = "curved slopes"
SCALE = ("figure",)
STYLE = ("modern",)

PROVENANCE = """Emmet's own (session E4), written from general building knowledge: current City cars round the underside
of the nose and the bumpers with inverted curved slopes (sets 60487 and 60440 show the look). Not derived from any
model file."""

# The view its render is taken from (scripts/render-techniques); iso shows a vehicle from behind.
VIEW = "front"

PARTS = ["32803", "24201", "3023b", "3024", "3020", "3710", "3795", "3666"]


def build(m, x, y, z, width=6, length=4, color="Red", title="Chin"):
    """The inverted curves and the plates over them; returns the z of their top."""
    if width < 1 or not 2 <= length <= 4:
        raise ValueError(
            f"inverted_curve_chin takes a width of 1 or more and a length of 2 to 4, not {width} x {length}"
        )
    groups, c = [], 0
    while c < width:
        n = 2 if width - c >= 2 else 1
        groups.append((y + c, n))
        c += n
    with m.step(f"{title}: inverted curves"):
        for gy, n in groups:
            # Turned so the tall end is at the front, its underside curving up to the nose; the plate-high step at its
            # back takes a plate that brings it level with the tall end.
            curve = m.add("32803" if n == 2 else "24201", color, at=(x, gy, z), rot=2)
            low = [c for c in curve.connectors(kind="stud") if c.at[2] < z + 1.5]
            m.attach("3023b" if n == 2 else "3024", color, onto=low)
    with m.step(f"{title}: plates over them"):
        # One plate per curve, running back along x, so each holds its curve and reaches the chassis.
        for gy, n in groups:
            m.fill(Plate, color, at=(x, gy, z + 2), size=(length, n))
    return z + 3


def example(m):
    """A 6-wide car's nose: the chin under it, headlights across its front, and a tiled hood level with them."""
    from emmet_dsl import Plate, Tile

    top = m.use("inverted_curve_chin", x=0, y=0, z=0, width=6, length=4, color="Red")
    m.use("headlights", x=0, y=0, z=top, width=6, color="Red")
    with m.step("Hood"):
        for k in range(3):
            m.fill(Plate, "Red", at=(1, 0, top + k), size=(4, 6))
    with m.step("Hood tiles"):
        m.fill(Tile, "Red", at=(0, 0, top + 3), size=(5, 6))
