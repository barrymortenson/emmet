# SPDX-License-Identifier: Apache-2.0
"""Stacked traffic signal: a slim three-light signal on a pole, its head three 1 x 1 bricks with a stud on the side, a
red, a yellow, and a green round plate on those studs, under a curved hood, and a push button at hand height.

m.use("stacked_traffic_signal", x, y, z, height=4, faces=1, button=True, scheme="modern", title="Traffic signal")
stands a signal on the studs at z, its 2 x 2 base (a jumper, 87580) with its corner at (x, y): a pole of `height` (3
to 6) 1 x 1 round bricks on the jumper's middle stud, and on it the head, three 1 x 1 bricks with a stud on one side
(87087), lights facing front (-y): Trans-Red at the top, Trans-Yellow, Trans-Green at the bottom (1 x 1 round
plates, 6141), and a 2 x 1 curved slope on top whose curve hoods the red light. faces 2 uses bricks with studs on
two opposite sides (47905) and lights both ways, under a round cap instead of a hood, for a signal on an island in
the middle of a crossing, and no button. With button (and one face), the pole's second brick has a side stud facing
back (+y), the pedestrians' side, with a Yellow round plate on it. scheme: "modern" (Black head, Light Bluish Gray
pole), "heritage" (Black head, Dark Green pole), or "yellow" (Yellow head, Dark Bluish Gray pole). Returns the z of
the hood's top.
"""

JOB = "street prop"
FAMILY = "studs out"
SCALE = ("figure",)
STYLE = ("town", "modern")

PROVENANCE = """Emmet's own (session E10), written from the method described in the instruction book of set 40311,
Traffic Lights (docs/techniques/sources.json s088). Not derived from any model file."""

PARTS = ["87580", "3062b", "87087", "47905", "6141", "11477", "98138"]

SCHEMES = {
    "modern": ("Black", "Light Bluish Gray"),
    "heritage": ("Black", "Dark Green"),
    "yellow": ("Yellow", "Dark Bluish Gray"),
}
LIGHTS = ("Trans-Green", "Trans-Yellow", "Trans-Red")  # bottom to top


def build(
    m, x, y, z, height=4, faces=1, button=True, scheme="modern", title="Traffic signal"
):
    """The base and pole, the head and its lights, and the hood; returns the z of the hood's top."""
    if not 3 <= height <= 6:
        raise ValueError(f"stacked_traffic_signal's height is 3 to 6, not {height}")
    if faces not in (1, 2):
        raise ValueError(f"stacked_traffic_signal's faces is 1 or 2, not {faces}")
    if scheme not in SCHEMES:
        raise ValueError(
            f"stacked_traffic_signal's scheme is 'modern', 'heritage', or 'yellow', not {scheme!r}"
        )
    head, pole = SCHEMES[scheme]
    cx, cy = x + 0.5, y + 0.5  # the pole on the jumper's middle stud
    with m.step(f"{title}: base and pole"):
        m.add("87580", pole, at=(x, y, z))
        for k in range(height):
            if button and k == 1 and faces == 1:
                b = m.add(
                    "87087", pole, at=(cx, cy, z + 1 + 3 * k), rot=1
                )  # its stud to +y
                m.attach(
                    "6141", "Yellow", onto=b.connectors(kind="stud", facing="+y")[0]
                )
            else:
                m.add("3062b", pole, at=(cx, cy, z + 1 + 3 * k))
    zh = z + 1 + 3 * height
    for lo, hi in ((0, 2), (2, 3)):
        with m.step(f"{title}: head" + (" (top)" if lo else "")):
            for k in range(lo, hi):
                b = m.add(
                    "47905" if faces == 2 else "87087",
                    head,
                    at=(cx, cy, zh + 3 * k),
                    rot=3,
                )
                for face in ("-y", "+y")[:faces]:
                    m.attach(
                        "6141",
                        LIGHTS[k],
                        onto=b.connectors(kind="stud", facing=face)[0],
                    )
    with m.step(f"{title}: hood"):
        if faces == 1:
            # A curved slope's stud is under its back cell: turned 1, its curve reaches out over the red light.
            m.add("11477", head, at=(cx, cy - 1, zh + 9), rot=1)
            return zh + 11
        # Lights both ways: a round cap instead, no hood.
        m.add("6141", head, at=(cx, cy, zh + 9))
        m.add("98138", head, at=(cx, cy, zh + 10))
    return zh + 11


def example(m):
    """A signal on a sidewalk corner, and a two-way one beside it."""
    with m.step("Sidewalk"):
        m.add("3958", "Light Bluish Gray", at=(0, 0, 0))
    m.use("stacked_traffic_signal", x=0, y=2, z=1)
    m.use(
        "stacked_traffic_signal",
        x=3,
        y=2,
        z=1,
        faces=2,
        scheme="heritage",
        title="Two-way signal",
    )
