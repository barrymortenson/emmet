# SPDX-License-Identifier: Apache-2.0
"""Curved slope minaret: a slim round shaft of double curved slopes clipped round a core with studs on four sides,
with a railed balcony, a short round lantern, and a dome or cone on top.

m.use("curved_slope_minaret", x, y, z, units=4, color="Tan", trim="White", roof="dome", roof_color="Pearl Gold",
title="Minaret") stands a minaret on the studs at height z, its core's front-left corner at (x, y). The shaft is a
core 4 x 4 studs: in each unit, a course of side-stud bricks (a 1 x 1 with studs on four sides at each corner and a
1 x 2 with studs on one side between) and two 4 x 4 plates, 5 plates in all, so each unit's side studs are two studs
over the last. On each face hangs a strip built flat, a plate 4 studs wide with a 4 x 1 double curved slope on every
row, its arc out; the four arcs make a round shaft about 6.4 studs across, rising in steps of 2 studs (one unit). A
round 4 x 4 plate caps the core, an 8 x 8 round plate in `trim` makes the balcony on it, ringed by 1 x 1 round bricks
(the rail), and a 4 x 4 round brick lantern in `color` stands at its center. roof: "dome" a shallow 4 x 4 dish dome,
"cone" a 4 x 4 cone, or "flat" a 4 x 4 round plate, in `roof_color`. units is 2 to 8. Returns the z of the lantern's
top (under the roof).
"""

from emmet_dsl import Plate, Rot

JOB = "tower"
FAMILY = "curved slopes"
SCALE = ("figure",)
STYLE = ("fantasy", "town")

PROVENANCE = """Emmet's own (session E10), written from the method described in Squaring the Circle: Building Round
Shapes Using LEGO (docs/techniques/sources.json s039). Not derived from any model file."""

PARTS = [
    "4733",
    "11211",
    "3031",
    "93273",
    "60474",
    "74611",
    "3062b",
    "87081",
    "3960",
    "3943b",
]

# A strip built flat, its plate's underside to the core: turned about x it faces front (-y), then about z round to the
# core's other faces.
FACES = {
    "front": Rot(x=90),
    "right": Rot(x=90, z=90),
    "back": Rot(x=90, z=180),
    "left": Rot(x=90, z=270),
}
THICK = 1.2  # a strip's plate and slope, 3 plates, in studs
LIFT = 0.5  # side studs are 1.75 plates up a brick, a strip's first anti-studs 1.25 plates up the strip
ROOFS = {"dome": "3960", "cone": "3943b", "flat": "60474"}


def _strip(m, rows, color, title):
    """One face strip in its own frame: the plate along y, a double curved slope on each row, its arc up."""
    with m.step(f"{title}, strip: plate"):
        m.fill(Plate, color, at=(0, 0, 0), size=(4, rows))
    for r0 in range(0, rows, 8):
        with m.step(f"{title}, strip: slopes {r0 // 8 + 1}"):
            for r in range(r0, min(rows, r0 + 8)):
                m.add("93273", color, at=(0, r, 1))


def build(
    m,
    x,
    y,
    z,
    units=4,
    color="Tan",
    trim="White",
    roof="dome",
    roof_color="Pearl Gold",
    title="Minaret",
):
    """The core, the face strips, the balcony, the lantern, and the roof; returns the z under the roof."""
    if not 2 <= units <= 8:
        raise ValueError(f"curved_slope_minaret takes 2 to 8 units, not {units}")
    if roof not in ROOFS:
        raise ValueError(
            f"curved_slope_minaret's roof is 'dome', 'cone', or 'flat', not {roof!r}"
        )
    for u in range(units):
        zu = z + 5 * u
        with m.step(f"{title}, core {u + 1}: bricks"):
            for cx, cy in ((0, 0), (3, 0), (0, 3), (3, 3)):
                m.add("4733", color, at=(x + cx, y + cy, zu))
            m.add("11211", color, at=(x + 1, y, zu), rot=3)
            m.add("11211", color, at=(x + 1, y + 3, zu), rot=1)
            m.add("11211", color, at=(x, y + 1, zu), rot=2)
            m.add("11211", color, at=(x + 3, y + 1, zu), rot=0)
        with m.step(f"{title}, core {u + 1}: plates"):
            m.add("3031", color, at=(x, y, zu + 3))
            m.add("3031", color, at=(x, y, zu + 4))
    top = z + 5 * units
    strip = m.submodel(
        "minaret strip", _strip, rows=2 * units, color=color, title=title
    )
    at = {
        "front": (x, y - THICK, z + LIFT),
        "right": (x + 4, y, z + LIFT),
        "back": (x, y + 4, z + LIFT),
        "left": (x - THICK, y, z + LIFT),
    }
    for pair in (("front", "right"), ("back", "left")):
        with m.step(f"{title}, strips: {' and '.join(pair)}"):
            for face in pair:
                m.place(
                    strip,
                    at=at[face],
                    rot=FACES[face],
                    id=f"{title.lower()}/strip-{face}",
                )
    with m.step(f"{title}, balcony"):
        m.add("60474", color, at=(x, y, top))
        floor = m.add("74611", trim, at=(x - 2, y - 2, top + 1))
    rim = []
    for s in floor.connectors(kind="stud", facing="+z"):
        dx, dy = s.at[0] - (x + 2), s.at[1] - (y + 2)
        if dx * dx + dy * dy > 3.0**2:
            rim.append(s)
    for k in range(0, len(rim), 8):
        with m.step(f"{title}, balcony rail ({k // 8 + 1} of {(len(rim) + 7) // 8})"):
            for s in rim[k : k + 8]:
                m.add("3062b", trim, at=(s.at[0] - 0.5, s.at[1] - 0.5, top + 2))
    with m.step(f"{title}, lantern and roof"):
        m.add("87081", color, at=(x, y, top + 2))
        m.add(ROOFS[roof], roof_color, at=(x, y, top + 5))
    return top + 5


def example(m):
    """A minaret four units tall on a plate."""
    with m.step("Base"):
        m.add("3958", "Dark Bluish Gray", at=(0, 0, 0))
    m.use("curved_slope_minaret", x=1, y=1, z=1, units=4)
