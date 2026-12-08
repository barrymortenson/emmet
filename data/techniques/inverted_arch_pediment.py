# SPDX-License-Identifier: Apache-2.0
"""Inverted arch pediment: a curved hood at the center of a facade, a car's wheel arch hung upside down on studs
that point down, so its curve reads as a deep swag with its two ends sweeping up.

m.use("inverted_arch_pediment", x, y, z, length=8, arch="tall", emblem="plaque", wall="Tan", hood="White",
accent="Dark Red", title="Pediment") lays one course of a wall 1 stud thick and `length` studs long (even, 6 to 16)
along x from (x, y, z), facing front (-y): plain bricks, with two 1 x 1 bricks with a stud on their side at its
center. The hood is a section built on its own (a submodel), the way the method builds it studs-down: two more of
those bricks side by side, a wheel arch 4 x 2.5 upside down on their side studs, and the emblem on their tops. It goes
on the course's two side studs by the bricks' bottoms, so their side studs point down and the arch hangs from them in
front of the wall, centered on it, its curve dipping below the course and its ends sweeping up. arch picks it: "tall"
(4 x 2.5 x 2, a deep U reaching 3.5 plates below the course) or "shallow" (4 x 2.5 x 1, a flatter one). emblem dresses
the section's front, inside the curve: "plaque" (a 1 x 2 tile), "rosettes" (two 1 x 1 round tiles), or
"none". hood is the arch's color, one both arches were made in (White, Black, Light Bluish Gray, Dark Bluish Gray,
Dark Red, Dark Blue, Red, Yellow, Blue, Orange, Lime, Medium Blue, Dark Azure, Medium Azure); accent is the emblem's.
Returns the z of the course's top, z + 3, where the wall goes on.
"""

from emmet_dsl import Brick

JOB = "facade trim"
FAMILY = "vehicle parts"
SCALE = ("figure",)
STYLE = ("town",)

PROVENANCE = """Emmet's own (session E10), written from the method described in Review: 10312 Jazz Club and LEGO Icons
10312 Jazz Club [Review] (docs/techniques/sources.json s019, s014). Not derived from any model file."""

PARTS = [
    "87087",
    "50745",
    "98282",
    "3069b",
    "98138",
    "3001",
    "3010",
    "3009",
    "3008",
    "3622",
    "3004",
    "3005",
]

ARCHES = {"tall": "50745", "shallow": "98282"}
EMBLEMS = ("plaque", "rosettes", "none")
# The colors both arches were made in.
HOODS = (
    "White",
    "Black",
    "Light Bluish Gray",
    "Dark Bluish Gray",
    "Dark Red",
    "Dark Blue",
    "Red",
    "Yellow",
    "Blue",
    "Orange",
    "Lime",
    "Medium Blue",
    "Dark Azure",
    "Medium Azure",
)


def _hood(m, arch, emblem, wall, hood, accent):
    """The studs-down section, built on its own: two side-stud bricks, the arch on their side studs, the emblem on
    their tops (the front, once it's mounted)."""
    with m.step("Bricks"):
        left = m.add("87087", wall, at=(0, 0, 0), rot=3, id="left")
        right = m.add("87087", wall, at=(1, 0, 0), rot=3, id="right")
    with m.step("Arch"):
        studs = [b.connectors(kind="stud", facing="-y")[0] for b in (right, left)]
        m.attach(ARCHES[arch], hood, onto=studs)
    if emblem != "none":
        with m.step("Emblem"):
            tops = [b.connectors(kind="stud", facing="+z")[0] for b in (left, right)]
            if emblem == "plaque":
                m.attach("3069b", accent, onto=tops)
            else:
                for t in tops:
                    m.attach("98138", accent, onto=t)


def build(
    m,
    x,
    y,
    z,
    length=8,
    arch="tall",
    emblem="plaque",
    wall="Tan",
    hood="White",
    accent="Dark Red",
    title="Pediment",
):
    """The course, the studs-down section, the hanging arch, and its emblem; returns the z of the course's top."""
    if length % 2 or not 6 <= length <= 16:
        raise ValueError(
            f"inverted_arch_pediment takes an even length of 6 to 16, not {length}"
        )
    if arch not in ARCHES:
        raise ValueError(
            f"inverted_arch_pediment's arch is 'tall' or 'shallow', not {arch!r}"
        )
    if emblem not in EMBLEMS:
        raise ValueError(
            f"inverted_arch_pediment's emblem is one of {', '.join(EMBLEMS)}, not {emblem!r}"
        )
    if hood not in HOODS:
        raise ValueError(
            f"inverted_arch_pediment's hood is one of {', '.join(HOODS)}, not {hood!r}"
        )
    c = x + length // 2 - 1
    with m.step(f"{title}: course"):
        m.row(Brick, wall, at=(x, y, z), length=c - x)
        side = [m.add("87087", wall, at=(a, y, z), rot=3) for a in (c, c + 1)]
        m.row(Brick, wall, at=(c + 2, y, z), length=x + length - c - 2)
    sub = m.submodel(
        f"{title} hood",
        _hood,
        arch=arch,
        emblem=emblem,
        wall=wall,
        hood=hood,
        accent=accent,
    )
    with m.step(f"{title}: hood"):
        # The section's two bricks go on by their bottoms: their side studs then point down, the arch under them.
        m.mount(
            sub,
            onto=[s.connectors(kind="stud", facing="-y")[0] for s in side],
            using=["left:anti-stud 1", "right:anti-stud 1"],
        )
    return z + 3


def example(m):
    """The pediment at the top of a short facade."""
    from emmet_dsl import Plate

    with m.step("Ground"):
        m.fill(Plate, "Dark Bluish Gray", at=(0, 0, 0), size=(8, 4))
    for r in range(3):
        with m.step(f"Wall, row {r + 1}"):
            m.wall(x=0, y=3, z=1 + 3 * r, length=8, color="Tan")
    m.use("inverted_arch_pediment", x=0, y=3, z=10, length=8)
