# SPDX-License-Identifier: Apache-2.0
"""Sideways brick curved roof: a streamlined, studless roof edge, a sandwich of a brick, plates, and a curved slope built
on its side and hung on side studs, so the top of the wall rolls over in a smooth banded curve.

m.use("sideways_brick_curved_roof", x, y, z, length=8, profile="round", color="White", band="Medium Azure", title="Roof
edge") finishes a front wall (its face to -y) one stud thick and `length` studs long (4 to 32, a multiple of 4) from (x,
y), on the wall's top at z: a course of Brick 1 x 4 with Studs on Side, the studs facing out, and on each of them a
section built on its side: a Plate 2 x 4 whose one row of anti-studs takes the side studs, a Brick 2 x 4 (the sideways
brick), a Plate 2 x 4 in `band` (a stripe that shows along the top of the edge and at its ends), and the outer layer.
Each section stands 2 studs tall, from half a plate over the course's bottom to 2.5 plates over its top, and 6 plates
out from the wall's face (5 with a flat profile); its top is the edges of the layers, so no stud shows along it. profile is
the outer layer: "round" (Slope Brick Curved 2 x 4, its curve rolling the edge over at the top) or "flat" (a Tile 2 x 4,
a square streamline band). The sections butt end to end, one for each 4 studs. It brings its own steps and returns the z
of the edge's top.
"""

from emmet_dsl.core import in_steps

JOB = "roof"
FAMILY = "studs out"
SCALE = ("figure",)
STYLE = ("modern", "town")

PROVENANCE = """Emmet's own (session E10), written from the method described in Review: 10260 Downtown Diner
(docs/techniques/sources.json s010). Not derived from any model file."""

PARTS = ["30414", "3020", "3001", "88930", "87079"]

PROFILES = {"round": "88930", "flat": "87079"}


def _section(m, profile, color, band):
    """One section lying flat: the anchor plate, the sideways brick, the band, and the outer layer (turned so a
    curved slope's low end is at the edge's top once it stands up)."""
    with m.step("Plate and brick"):
        m.add("3020", color, at=(0, 0, 0), id="plate")
        m.add("3001", color, at=(0, 0, 1), id="brick")
    with m.step("Band and outer layer"):
        m.add("3020", band, at=(0, 0, 4), id="band")
        m.add(PROFILES[profile], color, at=(0, 0, 5), rot=2, id="outer")


def build(
    m,
    x,
    y,
    z,
    length=8,
    profile="round",
    color="White",
    band="Medium Azure",
    title="Roof edge",
):
    """The side-stud course and the sections on it; returns the z of the edge's top."""
    if length % 4 or not 4 <= length <= 32:
        raise ValueError(
            f"sideways_brick_curved_roof takes a length of 4 to 32 studs, a multiple of 4, not {length}"
        )
    if profile not in PROFILES:
        raise ValueError(
            f"profile={profile!r} isn't a profile: use {', '.join(PROFILES)}"
        )
    n = length // 4
    course = []
    in_steps(
        m,
        f"{title}: side-stud course",
        [
            (
                1,
                lambda k=k: course.append(
                    m.add("30414", color, at=(x + 4 * k, y, z), rot=3)
                ),
            )
            for k in range(n)
        ],
    )
    sub = m.submodel(
        "Curved edge section", _section, profile=profile, color=color, band=band
    )
    in_steps(
        m,
        f"{title}: sections",
        [
            (
                1,
                lambda b=b: m.mount(
                    sub,
                    onto=[b.connector(f"stud {i}") for i in (1, 2, 3, 4)],
                    using=[f"plate:anti-stud {i}" for i in (1, 4, 7, 10)],
                ),
            )
            for b in course
        ],
    )
    # The side studs' middle is 1.75 plates over the course's bottom; a section reaches 1.25 plates under it and
    # 3.75 over it.
    return z + 5.5


def example(m):
    """A front wall two bricks tall with its rolled roof edge, on a plate."""
    from emmet_dsl import Plate

    with m.step("Base"):
        m.fill(Plate, "Light Bluish Gray", at=(0, -3, 0), size=(8, 6))
    m.wall(0, 0, 1, 8, color="White", rows=2)
    m.use("sideways_brick_curved_roof", x=0, y=0, z=7)
