# SPDX-License-Identifier: Apache-2.0
"""Striped awning: a cafe's or a grocer's awning over its shopfront, a panel of curved slopes in two alternating
colors, built flat and hinged down from the wall on click hinges.

m.use("striped_awning", x, y, z, length=8, angle=25, stripes=("Red", "White"), color="Tan", title="Awning") sets click
hinge plates on the top of a front wall (its face to -y) `length` studs long from (x, y), whose top is z, their fingers
out over its face, and hinges an awning on them, 4 studs deep: a plate, tiles over the hinges, and 2 x 2 curved slopes
along its front edge, the stripes 2 studs wide in turn, each tile and slope in its stripe's color, and the curve rolling
down at the front. `angle` tilts it down from level, in degrees (0 to 40; steeper, its edge drops into the doorway
beside it). A plate inside the wall top holds the hinges' back ends. `length` is even, 4 or more. Returns the z of the
hinge plates' top.
"""

from emmet_dsl import Plate

JOB = "awning"
FAMILY = "hinges"
SCALE = ("figure",)
STYLE = ("town",)

PROVENANCE = """Emmet's own (session E4), written from general building knowledge: an awning angled down from a shop's
wall on click hinges, striped by curved slopes in alternating colors, as current City cafes and market stalls show it.
Not derived from any model file."""

PARTS = [
    "44301b",
    "44302b",
    "15068",
    "3068b",
    "3023b",
    "3031",
    "3032",
    "3035",
    "3030",
    "3029",
]

DEEP = 4  # the awning's depth in studs
DEEP_PLATES = {4: "3031", 6: "3032", 8: "3035", 10: "3030", 12: "3029"}  # 4 x n plates


def _awning(m, length, stripes):
    with m.step("Hinges"):
        for i in range(length):
            if i in (1, length - 2):
                m.add(
                    "44302b",
                    "Light Bluish Gray",
                    at=(i, 0, 0),
                    id="top" if i == 1 else "top2",
                )
            else:
                m.add("3023b", "Light Bluish Gray", at=(i, 0, 0))
    with m.step("Plate"):
        # Plates the awning's whole depth, so each rests on the hinge row.
        a = 0
        while a < length:
            n = next(
                k
                for k in (12, 10, 8, 6, 4)
                if k <= length - a and (length - a - k) != 2
            )
            m.add(DEEP_PLATES[n], stripes[0], at=(a, -2, 1), rot=1)
            a += n
    with m.step("Stripes"):
        for n, i in enumerate(range(0, length, 2)):
            color = stripes[n % 2]
            m.add("3068b", color, at=(i, 0, 2))
            m.add("15068", color, at=(i, -2, 2), rot=3)


def build(
    m,
    x,
    y,
    z,
    length=8,
    angle=25,
    stripes=("Red", "White"),
    color="Tan",
    title="Awning",
):
    """The hinge bases, their backing plate, and the hinged awning; returns the hinge plates' top."""
    if length < 4 or length % 2:
        raise ValueError(
            f"striped_awning takes an even length of 4 or more, not {length}"
        )
    if len(stripes) != 2:
        raise ValueError(f"striped_awning's stripes are two colors, not {stripes!r}")
    if not 0 <= angle <= 40:
        raise ValueError(f"striped_awning tilts 0 to 40 degrees, not {angle}")
    with m.step(f"{title}: hinge plates"):
        bases = [
            m.add("44301b", "Light Bluish Gray", at=(x + i, y - 0.7675, z), rot=2)
            for i in (1, length - 2)
        ]
        for i in range(length):
            if i not in (1, length - 2):
                m.add("3023b", color, at=(x + i, y, z))
    awning = m.submodel(
        f"{title} panel", _awning, length=length, stripes=tuple(stripes)
    )
    with m.step(f"{title}: awning"):
        m.hinge(
            awning,
            onto=bases[0].connector("fingers 1"),
            using="top:fingers 1",
            angle=angle,
            id=title.lower(),
        )
    return z + 1


def example(m):
    """A shop's front wall with a door and its awning, on a plate."""
    with m.step("Base"):
        m.fill(Plate, "Dark Bluish Gray", at=(0, -6, 0), size=(8, 10))
    top = m.use("door_frame", x=0, y=0, z=1, length=8, rows=8, offset=2, color="Tan")
    m.use("striped_awning", x=0, y=0, z=top)
