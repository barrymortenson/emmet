# SPDX-License-Identifier: Apache-2.0
"""Plate girder span: a railway or road bridge span of a plate deck between two deep, flat-sided steel girders, each
girder a wall of side-stud bricks clad in dark panels with a proud stiffener rib every third stud, a rounded top
flange, and a striped edge tile at its foot.

m.use("plate_girder_span", x, y, z, length=16, width=8, color="Dark Bluish Gray", panel="Black", flange="Dark Red",
trim="stripes", title="Girder span") builds the span with its corner at (x, y), resting on supports whose top is at
z: a deck of two plate layers, length x width, its joints staggered; on the deck's second and second-last rows the
two girders, facing out (-y and +y), each two courses of bricks with studs on one side (30414, 11211, 87087) with
two plates over each, on a plate, 12 plates tall; on their side studs, 2 x 2 tiles (3068b) in `panel` as the web
plates, and at every third stud from the first a rib, a 1 x 4 plate stood on two side studs with a 1 x 4 tile on it,
a plate prouder than the panels; on top, a 2 x 1 curved slope (11477) on every stud in `flange`, its curve out over
the cladding, the girder's rounded top flange. trim: "stripes" lays a 1 x 4 tile with black danger stripes (2431p04,
yellow) along each girder's foot on the deck's outer rows, "plain" plain 1-wide tiles in `panel`. The rows between
the girders are left as studs for track or a road. length is 10 to 25, one more than a multiple of 3 (10, 13, 16,
19, 22, 25), so there is a rib at each end; width is 6 to 10, even. Returns the z of the deck's top.
"""

from emmet_dsl import Plate
from emmet_dsl.core import in_steps

JOB = "bridge"
FAMILY = "studs out"
SCALE = ("figure",)
STYLE = ("town", "modern")

PROVENANCE = """Emmet's own (session E10), written from the method described in L-Gauge Reference Instructions
(docs/techniques/sources.json s049). Not derived from any model file."""

PARTS = [
    "30414",
    "11211",
    "87087",
    "3068b",
    "3710",
    "2431",
    "2431p04",
    "11477",
    "3023b",
    "3024",
    "3623",
    "3666",
    "3460",
    "3070b",
    "3069b",
    "63864",
    "3034",
    "3832",
    "2445",
    "3795",
    "3020",
    "3021",
    "3022",
    "3710",
]

SNOT = {4: "30414", 2: "11211", 1: "87087"}
PLATES1 = {1: "3024", 2: "3023b", 3: "3623", 4: "3710", 6: "3666", 8: "3460"}
TILES1 = {1: "3070b", 2: "3069b", 3: "63864", 4: "2431"}


def _split(n, sizes, first=None):
    out, left = (
        ([first] if first and first < n else []),
        n - (first if first and first < n else 0),
    )
    while left:
        k = max(s for s in sizes if s <= left)
        out.append(k)
        left -= k
    return out


def build(
    m,
    x,
    y,
    z,
    length=16,
    width=8,
    color="Dark Bluish Gray",
    panel="Black",
    flange="Dark Red",
    trim="stripes",
    title="Girder span",
):
    """The deck, the two girders and their cladding, and the trim; returns the z of the deck's top."""
    if (length - 1) % 3 or not 10 <= length <= 25:
        raise ValueError(
            f"plate_girder_span's length is 10 to 25, one more than a multiple of 3, not {length}"
        )
    if width % 2 or not 6 <= width <= 10:
        raise ValueError(f"plate_girder_span's width is an even 6 to 10, not {width}")
    if trim not in ("stripes", "plain"):
        raise ValueError(
            f"plate_girder_span's trim is 'stripes' or 'plain', not {trim!r}"
        )

    # The deck: two layers of 2-wide plates across the span's width, joints staggered.
    for layer in (0, 1):
        acts = []
        for row in range(0, width, 2):
            a = x
            for n in _split(
                length,
                (1, 2, 3, 4, 6, 8, 10, 12),
                3 if (row // 2 + layer) % 2 else None,
            ):
                acts.append(
                    (
                        1,
                        lambda a=a, n=n, row=row, layer=layer: m.add(
                            Plate(min(2, n), max(2, n)),
                            color,
                            at=(a, y + row, z + layer),
                            rot=1 if n > 2 else 0,
                        ),
                    )
                )
                a += n
        in_steps(m, f"{title}: deck, layer {layer + 1}", acts)
    zd = z + 2
    acts = []
    for row in (y, y + width - 1):
        a = x
        for n in _split(length, (1, 2, 3, 4)):
            part = "2431p04" if trim == "stripes" and n == 4 else TILES1[n]
            tint = "Yellow" if part == "2431p04" else panel
            acts.append(
                (
                    1,
                    lambda a=a, n=n, row=row, part=part, tint=tint: m.add(
                        part, tint, at=(a, row, zd), rot=1
                    ),
                )
            )
            a += n
    in_steps(m, f"{title}: edge tiles", acts)

    for side, gy, rot, face, up in (
        ("front", y + 1, 3, "-y", ["anti-stud 1", "anti-stud 2"]),
        ("back", y + width - 2, 1, "+y", ["anti-stud 2", "anti-stud 1"]),
    ):
        studs = {}

        def course(zc, first, key, gy=gy, rot=rot, face=face, studs=studs):
            acts, a = [], x
            for n in _split(length, (1, 2, 4), first):

                def lay(a=a, n=n):
                    b = m.add(SNOT[n], color, at=(a, gy, zc), rot=rot)
                    for c in b.connectors(kind="stud", facing=face):
                        studs[(key, round(c.at[0] - 0.5 - x))] = c

                acts.append((1, lay))
                a += n
            return acts

        def plates(zc, first, gy=gy):
            acts, a = [], x
            for n in _split(length, (1, 2, 3, 4, 6, 8), first):
                acts.append(
                    (
                        1,
                        lambda a=a, n=n, zc=zc: m.add(
                            PLATES1[n], color, at=(a, gy, zc), rot=1
                        ),
                    )
                )
                a += n
            return acts

        # A plate under the girder lifts its cladding clear of the edge tiles.
        in_steps(
            m,
            f"{title}: {side} girder, sill and first course",
            plates(zd, 3) + course(zd + 1, None, 0),
        )
        in_steps(
            m, f"{title}: {side} girder, plates", plates(zd + 4, 2) + plates(zd + 5, 3)
        )
        in_steps(m, f"{title}: {side} girder, second course", course(zd + 6, 2, 1))
        in_steps(
            m,
            f"{title}: {side} girder, plates",
            plates(zd + 9, 3) + plates(zd + 10, None) + plates(zd + 11, 2),
        )
        acts = []
        for c0 in range(0, length - 1, 3):

            def rib(c0=c0, studs=studs, face=face):
                p = m.attach("3710", panel, onto=[studs[(0, c0)], studs[(1, c0)]])
                m.attach("2431", panel, onto=p.connectors(kind="stud", facing=face))

            acts.append((2, rib))
            for r in (0, 1):
                acts.append(
                    (
                        1,
                        lambda c0=c0, r=r, studs=studs, up=up: m.attach(
                            "3068b",
                            panel,
                            onto=[studs[(r, c0 + 1)], studs[(r, c0 + 2)]],
                            using=up,
                        ),
                    )
                )
        acts.append(
            (
                2,
                lambda studs=studs, face=face: m.attach(
                    "2431",
                    panel,
                    onto=m.attach(
                        "3710",
                        panel,
                        onto=[studs[(0, length - 1)], studs[(1, length - 1)]],
                    ).connectors(kind="stud", facing=face),
                ),
            )
        )
        in_steps(m, f"{title}: {side} girder, panels and ribs", acts)
        # The flange: a curved slope on every stud, its curve over the cladding, half a stud past the ribs.
        fy = gy - 1 if face == "-y" else gy
        # (Its stud is under its back cell: turned 1 faces its curve to -y, 3 to +y.)
        acts = [
            (
                1,
                lambda a=a, fy=fy, fr=4 - rot: m.add(
                    "11477", flange, at=(a, fy, zd + 12), rot=fr
                ),
            )
            for a in range(x, x + length)
        ]
        in_steps(m, f"{title}: {side} girder, top flange", acts)

    return zd


def example(m):
    """A 16-stud girder span on two brick piers."""
    with m.step("Piers"):
        for px in (0, 14):
            for py in (0, 4):
                m.add("3003", "Light Bluish Gray", at=(px, py, 0))
                m.add("3003", "Light Bluish Gray", at=(px, py + 2, 0))
    m.use("plate_girder_span", x=0, y=0, z=3, length=16, width=8)
