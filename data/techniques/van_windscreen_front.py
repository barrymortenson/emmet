# SPDX-License-Identifier: Apache-2.0
"""Van windscreen front: a van's or ice cream van's short front, a course of lights and a grille, a curved cowl rolling
up to the big 3 x 6 x 2 windscreen, and the roof plate joining over its top.

m.use("van_windscreen_front", x, y, z, roof=4, color="White", lights="Trans-Clear", grille="Light Bluish Gray",
glass="Trans-Black", title="Van front") builds a 6-wide van's front 5 studs (x to x + 5, its face to -x; y to y + 6) on
the floor's studs at z: a course whose face is studs-out (a headlight brick at each end with a round clear lens, grille
tiles on a side-stud brick between) and a brick behind it, 2 x 2 curved slopes falling to the face, a dash of two 1 x 6
plates and side rails, and the 3 x 6 x 2 windscreen (92583) on them, then a 6 x `roof` plate (`roof` 2, 4, or 6) from
the windscreen's top back over the cab, which the cab's walls or pillars hold behind it. Returns the z of the roof's
top.
"""

from emmet_dsl import Plate

JOB = "cab"
FAMILY = "slopes and wedges"
SCALE = ("figure",)
STYLE = ("town",)

PROVENANCE = """Emmet's own (session E4), written from general building knowledge: the short rounded front and big raked
windscreen of current City vans and food trucks (sets 60283 and 60253 show the look). Not derived from any model
file."""

# The view its render is taken from (scripts/render-techniques); iso shows a vehicle from behind.
VIEW = "left"

PARTS = [
    "4070",
    "98138",
    "30414",
    "2412b",
    "3009",
    "15068",
    "3666",
    "3623",
    "3622",
    "92583",
    "3032",
    "3036",
]


def build(
    m,
    x,
    y,
    z,
    roof=4,
    color="White",
    lights="Trans-Clear",
    grille="Light Bluish Gray",
    glass="Trans-Black",
    title="Van front",
):
    """The face, the cowl, the dash, the windscreen, and the roof; returns the z of the roof's top."""
    if roof not in (2, 4, 6):
        raise ValueError(
            f"van_windscreen_front's roof is 2, 4, or 6 studs behind the windscreen (the 6-wide plates), not {roof}"
        )
    with m.step(f"{title}: lights and grille"):
        for side in (y, y + 5):
            lamp = m.add("4070", color, at=(x, side, z), rot=2)
            m.attach("98138", lights, onto=lamp.connector("stud 1"))
        face = m.add("30414", color, at=(x, y + 1, z), rot=2)
        studs = sorted(face.connectors(kind="stud", facing="-x"), key=lambda s: s.at[1])
        for k in (0, 2):
            m.attach("2412b", grille, onto=studs[k : k + 2])
        m.add("3009", color, at=(x + 1, y, z))
    with m.step(f"{title}: cowl and side walls"):
        for b in (0, 2, 4):
            m.add("15068", color, at=(x, y + b, z + 3), rot=2)
        for side in (y, y + 5):
            m.add("3622", color, at=(x + 2, side, z), rot=1)
    with m.step(f"{title}: dash"):
        m.add("3666", color, at=(x + 2, y, z + 3))
        m.add("3666", color, at=(x + 2, y, z + 4))
        for side in (y, y + 5):
            m.add("3623", color, at=(x + 3, side, z + 3), rot=1)
            m.add("3623", color, at=(x + 3, side, z + 4), rot=1)
    with m.step(f"{title}: windscreen"):
        # Turned to face the front, the glass falls to its low front edge at x + 2 and stands upright at x + 5.
        m.add("92583", glass, at=(x + 2, y, z + 5), rot=2)
    with m.step(f"{title}: roof"):
        m.add(Plate(6, roof), color, at=(x + 4, y, z + 11))
    return z + 12


def example(m):
    """A white van's front on its floor, the roof held at the back by two pillars."""
    with m.step("Floor"):
        m.fill(Plate, "Light Bluish Gray", at=(0, 0, 0), size=(8, 6))
    for side in (0, 5):
        with m.step("Pillar"):
            for k in range(3):
                m.add("3005", "White", at=(7, side, 1 + 3 * k))
            m.add("3024", "White", at=(7, side, 10))
            m.add("3024", "White", at=(7, side, 11))
    m.use("van_windscreen_front", x=0, y=0, z=1, roof=4)
