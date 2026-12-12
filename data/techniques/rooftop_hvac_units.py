# SPDX-License-Identifier: Apache-2.0
"""Rooftop HVAC units: the clutter on a modern flat roof, an air-conditioning unit with grille tiles on its front and a
round fan on top, a vent pipe, and a hatch with a handle, so a roof reads lived-in instead of a bare field of studs.

m.use("rooftop_hvac_units", x, y, z, color="Light Bluish Gray", trim="Dark Bluish Gray", title="Rooftop") sets, on a
roof whose top is z, in a strip 7 studs along x and 3 deep from (x, y): an air-conditioning unit 2 x 2 at (x, y), a
plate, a brick with two studs on the side whose studs face front (-y) carrying a 1 x 2 grille tile, a brick behind it,
and a plate with a round 2 x 2 tile on top (the fan); a vent pipe at (x + 3, y), two round 1 x 1 bricks under a cone;
and a hatch 2 x 3 at (x + 5, y), a plate under a 2 x 2 tile and a 1 x 2 tile with a handle. Returns the z of the
unit's top.
"""

JOB = "roof detail"
FAMILY = "studs out"
SCALE = ("figure",)
STYLE = ("modern",)

PROVENANCE = """Emmet's own (session E4), written from general building knowledge: air-conditioning units with grille
fronts and fans, vent pipes, and roof hatches, as current modular buildings and City sets put them on flat roofs. Not
derived from any model file."""

PARTS = [
    "3022",
    "11211",
    "2412b",
    "3004",
    "4150",
    "3062b",
    "4589",
    "3021",
    "3068b",
    "2432",
]


def build(
    m, x, y, z, color="Light Bluish Gray", trim="Dark Bluish Gray", title="Rooftop"
):
    """The unit, the pipe, and the hatch; returns the z of the unit's top."""
    with m.step(f"{title}: air conditioner"):
        m.add("3022", trim, at=(x, y, z))
        front = m.add("11211", color, at=(x, y, z + 1), rot=3)
        m.add("3004", color, at=(x, y + 1, z + 1), rot=1)
        m.attach("2412b", trim, onto=front.connectors(kind="stud", facing="-y"))
        m.add("3022", color, at=(x, y, z + 4))
        m.add("4150", trim, at=(x, y, z + 5))
    with m.step(f"{title}: vent and hatch"):
        m.add("3062b", trim, at=(x + 3, y, z))
        m.add("3062b", trim, at=(x + 3, y, z + 3))
        m.add("4589", trim, at=(x + 3, y, z + 6))
        m.add("3021", color, at=(x + 5, y, z))
        m.add("3068b", color, at=(x + 5, y, z + 1))
        m.add("2432", trim, at=(x + 5, y + 2, z + 1), rot=1)
    return z + 6


def example(m):
    """The set on a stretch of flat roof."""
    from emmet_dsl import Plate

    with m.step("Roof"):
        m.fill(Plate, "Dark Bluish Gray", at=(0, 0, 0), size=(8, 4))
    m.use("rooftop_hvac_units", x=0, y=0, z=1)
