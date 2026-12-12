# SPDX-License-Identifier: Apache-2.0
"""Layered plate taper hull: a low, open longship hull 4 studs wide, built up from layers of plates each a stud longer
at both ends than the one under it, so the hull tapers to a point at the bow and the stern and its ends climb in steps
to a raised post, with a rail of round shields along each side.

m.use("layered_plate_taper_hull", x, y, z, length=10, layers=4, color="Reddish Brown", shields="alternate",
shield_colors=("Red", "White"), title="Longship") builds a hull from (x, y, z), its middle `length` studs long (x to
x + length, even, 6 to 14) and 4 wide (y to y + 4). Each of its `layers` layers (3 to 5) is a plate course: a straight
part a stud longer at each end than the course under it, and at each end a pair of 2 x 3 wing plates meeting on the
center line, so the point of each course stands a stud further out and a plate higher than the one below. The lowest
two courses are solid, the bottom; the rest are only the sides and the points, an open hull. On the top course's
sides, a rail course of 1 x 1 bricks, every other one with a stud on its side, and on each side stud a 2 x 2 round tile
as a shield. `shields` is their pattern: "alternate" (the two `shield_colors` by turns) or "plain" (the first). At
each point, a post of two 1 x 2 bricks under a 1 x 2 brick with a curved top. Returns the z of the rail's top.
"""

from emmet_dsl import Plate
from emmet_dsl.core import in_steps

JOB = "hull"
FAMILY = "plates"
SCALE = ("figure",)
STYLE = ("medieval", "fantasy")

PROVENANCE = """Emmet's own (session E10), written from the method described in LEGO Creator 31132 Viking Ship and the
Midgard Serpent (docs/techniques/sources.json s104). Not derived from any model file."""

PARTS = [
    "43722a",
    "43723a",
    "3832",
    "2445",
    "3034",
    "3795",
    "3020",
    "3022",
    "3021",
    "4282",
    "60479",
    "4477",
    "3460",
    "3666",
    "3710",
    "3023b",
    "87087",
    "3005",
    "14769",
    "3004",
    "37352",
]

PATTERNS = ("alternate", "plain")


def build(
    m,
    x,
    y,
    z,
    length=10,
    layers=4,
    color="Reddish Brown",
    shields="alternate",
    shield_colors=("Red", "White"),
    title="Longship",
):
    """The courses, the rail and its shields, and the posts; returns the z of the rail's top."""
    if length % 2 or not 6 <= length <= 14:
        raise ValueError(
            f"layered_plate_taper_hull takes an even length of 6 to 14, not {length}"
        )
    if not 3 <= layers <= 5:
        raise ValueError(f"layered_plate_taper_hull takes 3 to 5 layers, not {layers}")
    if shields not in PATTERNS:
        raise ValueError(
            f"layered_plate_taper_hull's shields are 'alternate' or 'plain', not {shields!r}"
        )
    for k in range(layers):
        zk = z + k
        a, n = x - k, length + 2 * k  # the straight part
        with m.step(f"{title}, layer {k + 1}: straight part"):
            if k < 2:
                m.fill(Plate, color, at=(a, y, zk), size=(n, 4))
            else:
                for row in (y, y + 3):
                    m.row(Plate, color, at=(a, row, zk), length=n)
        with m.step(f"{title}, layer {k + 1}: points"):
            # The bow pair narrows to +x, the stern pair (turned half round) to -x.
            m.add("43723a", color, at=(a - 3, y, zk), rot=2)
            m.add("43722a", color, at=(a - 3, y + 2, zk), rot=2)
            m.add("43722a", color, at=(a + n, y, zk))
            m.add("43723a", color, at=(a + n, y + 2, zk))
    zt = z + layers
    top = layers - 1
    a, n = x - top, length + 2 * top
    shield_at = []
    for side, row, rot, face in (("left", y, 3, "-y"), ("right", y + 3, 1, "+y")):
        acts = []
        for i in range(n):
            if i % 2 == 1 and i < n - 1:
                acts.append(
                    (
                        1,
                        lambda i=i: shield_at.append(
                            (m.add("87087", color, at=(a + i, row, zt), rot=rot), face)
                        ),
                    )
                )
            else:
                acts.append((1, lambda i=i: m.add("3005", color, at=(a + i, row, zt))))
        in_steps(m, f"{title}: shield rail, {side}", acts)
    acts = []
    for i, (b, face) in enumerate(shield_at):
        c = shield_colors[i % 2] if shields == "alternate" else shield_colors[0]
        stud = b.connectors(kind="stud", facing=face)[0]
        acts.append((1, lambda stud=stud, c=c: m.attach("14769", c, onto=stud)))
    in_steps(m, f"{title}: shields", acts)
    with m.step(f"{title}: posts"):
        for px in (a - 3, a + n + 2):
            m.add("3004", color, at=(px, y + 1, zt))
            m.add("3004", color, at=(px, y + 1, zt + 3))
            m.add("37352", color, at=(px, y + 1, zt + 6))
    return zt + 3


def example(m):
    """A longship's hull 10 long, four courses deep, with red and white shields along its rail."""
    m.use("layered_plate_taper_hull", x=0, y=0, z=0)
