# SPDX-License-Identifier: Apache-2.0
"""Tiled bed with rails: a pickup's or stake-bed truck's load bed, a smooth tiled floor between low side walls, with a
tailgate on click hinges that stands closed or drops open.

m.use("tiled_bed_with_rails", x, y, z, length=6, width=6, color="Blue", floor="Dark Bluish Gray", sides="panel",
studded=False, open=0, title="Bed") builds on a bed's floor plates, whose studs are at z: side walls `length` studs
along x from (x, y) on the outer rows y and y + width - 1 (sides "panel": 1 x 4 and 1 x 2 panels with rounded corners, a
pickup's; "fence": 1 x 4 x 2 lattice fences, a stake bed's, `length` a multiple of 4), the floor between them tiled in
`floor` (studded=True leaves the floor plates' studs bare for cargo to clip on: mark them with m.studded), and at the
back (x + length) a tailgate as wide as the floor, its bottom edge two bars in clips, `open` degrees down from closed (0
closed, 90 flat). `length` is even, 4 or more; `width` is 6 or 8 (the tailgate comes in those). Returns the z of the
side walls' top.
"""

JOB = "vehicle rear"
FAMILY = "tiles"
SCALE = ("figure",)
STYLE = ("any",)

PROVENANCE = """Emmet's own (session E4), written from general building knowledge: the tiled bed, low rounded side
walls, and hinged tailgate of current City pickups and the stake rails of their work trucks (sets 60439 and 60284
show the look). Not derived from any model file."""

PARTS = [
    "30413",
    "4865b",
    "3185",
    "3069b",
    "11476",
    "48336",
    "3710",
    "3666",
    "2431",
    "6636",
]


def build(
    m,
    x,
    y,
    z,
    length=6,
    width=6,
    color="Blue",
    floor="Dark Bluish Gray",
    sides="panel",
    studded=False,
    open=0,
    title="Bed",
):
    """The side walls, the floor, and the tailgate; returns the z of the walls' top."""
    if length < 4 or length % 2 or width not in (6, 8):
        raise ValueError(
            f"tiled_bed_with_rails takes an even length of 4 or more and a width of 6 or 8, not {length} x {width}"
        )
    if sides not in ("panel", "fence") or (sides == "fence" and length % 4):
        raise ValueError(
            f"tiled_bed_with_rails' sides are 'panel', or 'fence' with a length a multiple of 4, not {sides!r}"
        )
    if not 0 <= open <= 90:
        raise ValueError(f"tiled_bed_with_rails opens 0 to 90 degrees, not {open}")
    inner = width - 2
    with m.step(f"{title}: sides"):
        for row in (y, y + width - 1):
            a = 0
            while a < length:
                n = 4 if length - a >= 4 or sides == "fence" else 2
                part = "3185" if sides == "fence" else ("30413" if n == 4 else "4865b")
                m.add(part, color, at=(x + a, row, z), rot=1)
                a += n
    back = x + length - 1
    pairs = list(range(y + 1, y + width - 1, 2))
    with m.step(f"{title}: tailgate clips"):
        # The clip hangs below the plate, so the plate's underside is 0.18 of a plate over the part's lowest point.
        clips = [
            m.add("11476", color, at=(back, row, z - 0.18))
            for row in (pairs[0], pairs[-1])
        ]
    with m.step(f"{title}: floor at the back"):
        for c in clips:
            m.attach("3069b", floor, onto=c.connectors(kind="stud"))
        for pair in pairs[1:-1]:
            m.add("3069b", floor, at=(back, pair, z))
    for n, pair in enumerate(pairs if not studded else []):
        with m.step(f"{title}: floor {n + 1}"):
            for a in range(length - 1):
                m.add("3069b", floor, at=(x + a, pair, z))

    def gate(g):
        for b in range(0, inner, 2):
            g.add("48336", color, at=(0, b, 0), id=f"edge{b // 2 + 1}")
        g.add(
            "3710" if inner == 4 else "3666" if inner == 6 else "3460",
            color,
            at=(0, 0, 1),
            id="gate",
        )
        g.add(
            "2431" if inner == 4 else "6636" if inner == 6 else "4162",
            color,
            at=(0, 0, 2),
            id="face",
        )

    with m.step(f"{title}: tailgate"):
        m.hinge(
            m.submodel("tailgate", gate),
            onto=clips[0].connector("clip 1"),
            using="edge1:bar 1",
            angle=-90 - open,
        )
    return z + (6 if sides == "fence" else 3)


def example(m):
    """A 6 x 6 pickup bed on its floor plates, the tailgate closed."""
    from emmet_dsl import Plate

    with m.step("Floor plates"):
        m.fill(Plate, "Blue", at=(0, 0, 0), size=(6, 6))
    m.use("tiled_bed_with_rails", x=0, y=0, z=1)
