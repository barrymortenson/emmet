# SPDX-License-Identifier: Apache-2.0
"""Roof light bar: a police or service vehicle's light bar, a black bar of round lenses standing a plate proud of a
smooth roof on a short riser.

m.use("roof_light_bar", x, y, z, length=4, colors=("Trans-Red", "Trans-Dark-Blue"), base="Black", title="Light bar")
stands a light bar `length` studs across the roof (along y from (x, y)), on roof studs at z: a 1 x 2 riser plate on the
two middle studs, a 1 x `length` plate on it, a 1 x 1 round lens at each end in the two `colors` (one color for both:
an amber service beacon, colors=("Trans-Orange",)) and a 1 x 2 tile between them on a 4-long bar, 1 x 2 grille tiles
on a 6-long one. `length` is 4 or 6. Returns the z of the bar's top.
"""

JOB = "vehicle roof"
FAMILY = "studs out"
SCALE = ("figure",)
STYLE = ("modern",)

PROVENANCE = """Emmet's own (session E4), written from general building knowledge: the raised light bar of current City
police and service vehicles (sets 60312 and 60415 show the look). Not derived from any model file."""

PARTS = ["3023b", "3710", "3666", "98138", "3069b", "2412b"]


def build(
    m,
    x,
    y,
    z,
    length=4,
    colors=("Trans-Red", "Trans-Dark-Blue"),
    base="Black",
    title="Light bar",
):
    """The riser, the bar, and its lenses; returns the z of the bar's top."""
    if length not in (4, 6):
        raise ValueError(f"roof_light_bar takes a length of 4 or 6, not {length}")
    if not 1 <= len(colors) <= 2:
        raise ValueError(
            f"roof_light_bar's colors are one or two lens colors, not {colors!r}"
        )
    colors = tuple(colors) * (2 if len(colors) == 1 else 1)
    mid = y + length // 2 - 1
    with m.step(f"{title}: riser and bar"):
        m.add("3023b", base, at=(x, mid, z))
        bar = m.add("3710" if length == 4 else "3666", base, at=(x, y, z + 1))
    with m.step(f"{title}: lenses"):
        m.add("98138", colors[0], at=(x, y, z + 2))
        m.add("98138", colors[1], at=(x, y + length - 1, z + 2))
        for b in range(1, length - 1, 2):
            m.add("3069b" if length == 4 else "2412b", base, at=(x, y + b, z + 2))
    return bar.max[2] + 1


def example(m):
    """A light bar across a tiled 4 x 6 roof."""
    from emmet_dsl import Plate

    with m.step("Roof"):
        m.fill(Plate, "White", at=(0, 0, 0), size=(4, 6))
    for a in range(4):
        with m.step(f"Roof tiles {a + 1}"):
            for b in (0, 2, 4):
                if (a, b) != (1, 2):
                    m.add("3069b", "White", at=(a, b, 1))
    m.use("roof_light_bar", x=1, y=1, z=1, length=4)
