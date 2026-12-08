# SPDX-License-Identifier: Apache-2.0
"""Grille light cluster: a vehicle's front face built studs-forward, a course of side-stud bricks across the nose with
round clear headlights at its ends, grille tiles between them, and a bumper of tiles below.

m.use("grille_light_cluster", x, y, z, width=6, color="Red", grille="Dark Bluish Gray", lens="Trans-Clear",
bumper="Black", title="Front") builds a vehicle's front `width` studs across (4 or 6, along y from y) at its front
edge x (the front is -x) from z: a 2-deep plate, a row of tiles on its front half as the bumper, a plate behind it,
and on that a course of bricks with studs on the side facing forward (1 x 4 and 1 x 2), a 1 x 1 round tile in `lens`
on the first and last of their studs and 1 x 2 grille tiles on the rest. Returns the z of the course's top.
"""

from emmet_dsl import Plate, Tile

JOB = "vehicle front"
FAMILY = "studs out"
SCALE = ("figure",)
STYLE = ("modern",)

PROVENANCE = """Emmet's own (session E4), written from general building knowledge: current City cars build their front
studs-forward, headlights and a grille on side-stud bricks over a bumper (sets 60487 and 60440 show the look). Not
derived from any model file."""

# The view its render is taken from (scripts/render-techniques); iso shows a vehicle from behind.
VIEW = "left"

PARTS = [
    "30414",
    "11211",
    "98138",
    "2412b",
    "3710",
    "3666",
    "2431",
    "3069b",
    "3020",
    "3795",
]


def build(
    m,
    x,
    y,
    z,
    width=6,
    color="Red",
    grille="Dark Bluish Gray",
    lens="Trans-Clear",
    bumper="Black",
    title="Front",
):
    """The plates, the bumper, the side-stud course, and its tiles; returns the z of the course's top."""
    if width not in (4, 6):
        raise ValueError(f"grille_light_cluster takes a width of 4 or 6, not {width}")
    with m.step(f"{title}: plates and bumper"):
        m.fill(Plate, color, at=(x, y, z), size=(2, width))
        m.fill(Tile, bumper, at=(x, y, z + 1), size=(1, width))
        m.fill(Plate, color, at=(x + 1, y, z + 1), size=(1, width))
    with m.step(f"{title}: side-stud course"):
        bricks = [m.add("30414", color, at=(x + 1, y, z + 2), rot=2)]
        if width == 6:
            bricks.append(m.add("11211", color, at=(x + 1, y + 4, z + 2), rot=2))
    studs = sorted(
        (c for b in bricks for c in b.connectors(kind="stud", facing="-x")),
        key=lambda c: c.at[1],
    )
    with m.step(f"{title}: lights and grille"):
        m.attach("98138", lens, onto=studs[0])
        m.attach("98138", lens, onto=studs[-1])
        for k in range(1, width - 1, 2):
            m.attach("2412b", grille, onto=studs[k : k + 2])
    return z + 5


def example(m):
    """The front of a 6-wide car."""
    m.use("grille_light_cluster", x=0, y=0, z=0, width=6, color="Red")
