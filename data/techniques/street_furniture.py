# SPDX-License-Identifier: Apache-2.0
"""Street furniture: the small things a City sidewalk carries, a bollard, a fire hydrant, a trash can, a bike rack,
or a bench, each a few current parts standing on one or two studs.

m.use("street_furniture", kind, x, y, z, facing="front", color=None, title=None) stands one `kind` ("bollard",
"hydrant", "bin", "bike_rack", "bench") on studs whose top is z: a bollard or a hydrant on the one stud of the cell (x,
y) (give x + 0.5 for a jumper plate's center stud), the others on that stud and the next one along x (facing "front" or
"back") or along y ("left" or "right"). A bollard is a round brick with a round tile cap; a hydrant a round brick, a
round plate, and a cap, in red; a bin the 2 x 2 trash can (92926); a bike rack a 1 x 4 x 2 bar hoop (6187) across the
two studs; a bench an Up bracket on two round legs, its seat and back tiled, the seated figure facing `facing` (front is
-y), with the figure's room kept clear. color overrides each kind's own. Returns the Handle of its top part.
"""

JOB = "street prop"
FAMILY = "round parts"
SCALE = ("figure",)
STYLE = ("modern",)

PROVENANCE = """Emmet's own (session E4), written from general building knowledge: small street furniture from a few
current parts, as current City street scenes set them along a sidewalk (bollards, hydrants, bins, bike racks, and
benches; the 2024 City square sets show the look). Not derived from any model file."""

PARTS = ["3062b", "98138", "85861", "92926", "6187", "99780", "3069b"]

KINDS = {
    "bollard": "Black",
    "hydrant": "Red",
    "bin": "Green",
    "bike_rack": "Light Bluish Gray",
    "bench": "Reddish Brown",
}
# The way the second stud lies from the first, and the back of a bench (the way its backrest stands), by facing.
FACINGS = {
    "front": ((1, 0), (0, 1)),
    "back": ((1, 0), (0, -1)),
    "left": ((0, 1), (1, 0)),
    "right": ((0, 1), (-1, 0)),
}


def build(m, kind, x, y, z, facing="front", color=None, title=None):
    """The piece; returns the Handle of its top part."""
    if kind not in KINDS:
        raise ValueError(
            f"street_furniture's kind is one of {', '.join(KINDS)}, not {kind!r}"
        )
    if facing not in FACINGS:
        raise ValueError(
            f"street_furniture's facing is one of {', '.join(FACINGS)}, not {facing!r}"
        )
    color = color or KINDS[kind]
    (ax, ay), (bx, by) = FACINGS[facing]
    with m.step(title or kind.replace("_", " ").capitalize()):
        if kind in ("bollard", "hydrant"):
            post = m.add("3062b", color, at=(x, y, z))
            if kind == "hydrant":
                post = m.add("85861", color, at=(x, y, z + 3))
            return m.add(
                "98138", "Black" if kind == "bollard" else color, at=(x, y, post.max[2])
            )
        if kind == "bin":
            # Its feet are two anti-studs 1.2 studs in from its front, along its width.
            return m.add(
                "92926",
                color,
                at=(x, y - 0.7, z) if ax else (x - 0.7, y, z),
                rot=0 if ax else 1,
            )
        if kind == "bike_rack":
            # The hoop's middle sits on the two studs, its legs a stud beyond each.
            return m.add(
                "6187",
                color,
                at=(x - 1, y, z) if ax else (x, y - 1, z),
                rot=1 if ax else 0,
            )
        # The bench: two round legs, the bracket's plate on them as the seat, its upright as the back.
        legs = [
            m.add("3062b", color, at=(x, y, z)),
            m.add("3062b", color, at=(x + ax, y + ay, z)),
        ]
        # The bracket's anti-studs run along its y and its upright stands to its +x: name the leg each anti-stud goes
        # on so the upright lands at the bench's back. Turning +x to the back turns +y to the back turned a quarter
        # counterclockwise; when that's the way the second leg lies, anti-stud 1 goes on the first leg.
        first = (-by, bx) == (ax, ay)
        onto = [legs[0].connector("stud 1"), legs[1].connector("stud 1")]
        seat = m.attach(
            "99780",
            color,
            onto=onto if first else onto[::-1],
            using=["anti-stud 1", "anti-stud 2"],
        )
        m.attach("3069b", color, onto=seat.connectors(kind="stud", facing="+z"))
        back = {(0, 1): "+y", (0, -1): "-y", (1, 0): "+x", (-1, 0): "-x"}[(bx, by)]
        top = m.attach("3069b", color, onto=seat.connectors(kind="stud", facing=back))
        # A seated figure's room: 3 bricks over the seat, and 2 studs in front of it for the legs, down to the ground.
        x0, y0 = min(x, x + ax), min(y, y + ay)
        x1, y1 = x0 + 1 + ax, y0 + 1 + ay
        lift = seat.min[2] + 2
        legs_room = {
            (0, 1): (x0, y0 - 2, x1, y0),
            (0, -1): (x0, y1, x1, y1 + 2),
            (1, 0): (x0 - 2, y0, x0, y1),
            (-1, 0): (x1, y0, x1 + 2, y1),
        }[(bx, by)]
        m.keep_clear(
            [
                ((x0, y0, lift), (x1, y1, lift + 9)),
                ((legs_room[0], legs_room[1], z), (legs_room[2], legs_room[3], lift)),
            ],
            why="a figure sitting on the bench",
        )
        return top


def example(m):
    """A stretch of sidewalk with one of each."""
    from emmet_dsl import Plate

    with m.step("Sidewalk"):
        m.fill(Plate, "Light Bluish Gray", at=(0, 0, 0), size=(12, 6))
    m.use("street_furniture", kind="bollard", x=0, y=1, z=1)
    m.use("street_furniture", kind="hydrant", x=2, y=1, z=1)
    m.use("street_furniture", kind="bin", x=4, y=4, z=1)
    m.use("street_furniture", kind="bike_rack", x=8, y=1, z=1)
    m.use("street_furniture", kind="bench", x=8, y=4, z=1)
