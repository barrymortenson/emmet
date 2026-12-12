# SPDX-License-Identifier: Apache-2.0
"""Inset motif cornice: an Art Deco cornice band along a wall top, a squared block repeated at even spacing and set
into the band, under a tiled cap that stands out over them.

m.use("inset_motif_cornice", x, y, z, length=10, spacing=4, band="curved", color="Sand Green", trim="White",
title="Cornice") runs along a wall 1 stud thick and `length` studs long along x from (x, y), facing front (-y), whose
top is z. The motifs are unprinted cuboid animal heads (20308, light bluish gray, the only color it was made in) turned
to face out, so only their squared snouts and ears show: each stands on two of the wall's studs and hangs 2.5 plates
down its face, one every `spacing` studs (3 to 8), centered along the run. Between them the band is `band`: "curved",
an inverted curved slope 2 x 1 at every stud, its underside sweeping out to a stud in front like a bracket course, a
1 x 1 plate on its back step and a 1 x 2 plate over it; or "plated", three 1 x 2 plates stacked, a stud out in front,
a band of crisp plate edges. Over all of it a cap of plates 3
studs deep (2 out in front of the wall) in `trim`, tiled. `length` is 4 to 32 and leaves at least one stud of band
at each end. Returns the z of the cap's top, z + 5.
"""

from emmet_dsl import Plate, Tile
from emmet_dsl.core import in_steps

JOB = "facade trim"
FAMILY = "brick texture"
SCALE = ("figure",)
STYLE = ("town", "modern")

PROVENANCE = """Emmet's own (session E10), written from the method described in Review: 10278 Police Station and LEGO
Modular Buildings Collection 10278 Police Station [Review] (docs/techniques/sources.json s001, s002). Not derived from
any model file."""

PARTS = [
    "20308",
    "24201",
    "3024",
    "3023b",
    "3460",
    "3666",
    "3710",
    "4282",
    "3832",
    "3034",
    "3795",
    "3021",
    "2431",
    "3069b",
    "3070b",
    "6636",
    "4162",
    "63864",
]

HEAD = "20308"


def build(
    m,
    x,
    y,
    z,
    length=10,
    spacing=4,
    band="curved",
    color="Sand Green",
    trim="White",
    title="Cornice",
):
    """The motifs, the band between them, and the cap; returns the z of the cap's top."""
    if not 4 <= length <= 32:
        raise ValueError(f"inset_motif_cornice takes a length of 4 to 32, not {length}")
    if not 3 <= spacing <= 8:
        raise ValueError(
            f"inset_motif_cornice takes a spacing of 3 to 8, not {spacing}"
        )
    if band not in ("curved", "plated"):
        raise ValueError(
            f"inset_motif_cornice's band is 'curved' or 'plated', not {band!r}"
        )
    count = (
        length - 4
    ) // spacing + 1  # each motif is 2 wide with a stud of band at both ends
    first = x + (length - (2 + spacing * (count - 1))) // 2
    heads = [first + spacing * k for k in range(count)]
    taken = {h + d for h in heads for d in (0, 1)}
    with m.step(f"{title}: motifs"):
        for hx in heads:
            # Its socket on the wall's two studs, its squared face hanging 2.5 plates down in front.
            m.add(HEAD, "Light Bluish Gray", at=(hx, y - 1.55, z - 2.5), rot=3)
    free = [a for a in range(x, x + length) if a not in taken]
    if band == "curved":
        actions = []
        for a in free:

            def add(a=a):
                # Its tall end a stud out with the underside curving up to it, its plate-high step on the wall's row
                # taking a 1 x 1 plate, and a 1 x 2 plate over both.
                curve = m.add("24201", color, at=(a, y - 1, z), rot=3)
                low = [c for c in curve.connectors(kind="stud") if c.at[2] < z + 1.5]
                m.attach("3024", color, onto=low)
                m.add("3023b", color, at=(a, y - 1, z + 2))

            actions.append((3, add))
        in_steps(m, f"{title}: band curves", actions)
    else:
        runs, start = [], None
        for a in range(x, x + length + 1):
            if a < x + length and a not in taken:
                start = a if start is None else start
            elif start is not None:
                runs.append((start, a - start))
                start = None
        for layer in range(3):
            with m.step(f"{title}: band plates, layer {layer + 1}"):
                for a0, n in runs:
                    for a in range(a0, a0 + n):
                        m.add("3023b", color, at=(a, y - 1, z + layer))
    with m.step(f"{title}: cap"):
        m.fill(Plate, trim, at=(x, y - 2, z + 3), size=(length, 3))
    with m.step(f"{title}: cap tiles"):
        m.fill(Tile, trim, at=(x, y - 2, z + 4), size=(length, 3))
    return z + 5


def example(m):
    """A cornice on a wall 10 studs long."""
    from emmet_dsl import Brick

    with m.step("Wall"):
        m.row(Plate, "Dark Bluish Gray", at=(0, 0, 0), length=10)
        m.row(Brick, "Sand Green", at=(0, 0, 1), length=10)
        m.row(Brick, "Sand Green", at=(0, 0, 4), length=10, first=2)
    m.use("inset_motif_cornice", x=0, y=0, z=7, length=10)
