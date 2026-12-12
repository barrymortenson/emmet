# SPDX-License-Identifier: Apache-2.0
"""Bent plate arch span: a footbridge whose deck is one smooth arch, a staggered wall of 1 x 2 plates laid on its side
and bent a few degrees at every stud, sprung between two pillars on side studs.

m.use("bent_plate_arch_span", x, y, z, span=16, layers=8, height=2, color="Tan", pier="Light Bluish Gray",
pattern="striped", accent="Dark Tan", title="Arch bridge") stands two pillars 2 x 2 on the studs at z, the first
with its corner at (x, y), `height` (1 to 6) courses of 2 x 2 bricks and a spring course whose inner back brick is a
1 x 1 brick with a stud on its side (87087) facing back (+y), its stud `span` (an even 22 to 32) studs from the
other pillar's. Between them, behind the pillars' back faces, an arch of `layers` (4 to 12) layers of 1 x 2 plates
(3023b) stood on their sides, studs facing +y: each layer a run of plates end to end, every other layer offset a
stud, so each plate grips two in the layer under it; the first layer's end plates press onto the two side studs.
Each plate lies a few degrees (2.6 at a span of 22, 1.5 at 32) turned from the one a stud before, the give a real
stud joint has, which bends the whole wall into a circular arch whose ends land exactly on the side studs; the top
of the arch, the plates' edges, is the smooth walking surface, `layers` plates wide (8 layers make 3.2 studs). The
last layer's studs take 1 x 2 tiles. pattern: "striped" alternates the layers' color with `accent`, so the deck
shows stripes along its length; "plain" is all `color`. Returns the z of the arch's crown.
"""

import math

from emmet_dsl.core import in_steps

JOB = "bridge"
FAMILY = "plates"
SCALE = ("figure",)
STYLE = ("town", "fantasy", "modern")

PROVENANCE = """Emmet's own (session E10), written from the method described in A Brick-Built LEGO Bridge Bonanza
(docs/techniques/sources.json s092). Not derived from any model file."""

PARTS = ["3023b", "3069b", "87087", "3003", "3004", "3005", "3068b"]

MAX_BEND = math.radians(
    2.7
)  # per stud: two plates meeting end to end at this turn stay within a stud joint's give


def _chain_span(n, bend):
    """The straight distance (studs) across a chain of n one-stud links, each turned `bend` from the last."""
    if bend == 0:
        return float(n)
    return math.sin(n * bend / 2) / math.sin(bend / 2)


def _bend_for(n, span):
    lo, hi = 0.0, 2 * math.pi / n
    for _ in range(80):
        mid = (lo + hi) / 2
        if _chain_span(n, mid) > span:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def build(
    m,
    x,
    y,
    z,
    span=16,
    layers=8,
    height=2,
    color="Tan",
    pier="Light Bluish Gray",
    pattern="striped",
    accent="Dark Tan",
    title="Arch bridge",
):
    """The pillars, the arch's layers, and its tiles; returns the z of the crown."""
    if span % 2 or not 22 <= span <= 32:
        raise ValueError(f"bent_plate_arch_span's span is an even 22 to 32, not {span}")
    if not 4 <= layers <= 12 or not 1 <= height <= 6:
        raise ValueError(
            f"bent_plate_arch_span takes 4 to 12 layers and a height of 1 to 6, not {layers}, {height}"
        )
    if pattern not in ("striped", "plain"):
        raise ValueError(
            f"bent_plate_arch_span's pattern is 'striped' or 'plain', not {pattern!r}"
        )
    # One link more than the span (an odd number, so the first layer has a plate at both ends): the arch's whole
    # rise comes from that one stud of extra length. Shorter spans would need more than the bend a joint can give.
    n = span + 1
    bend = _bend_for(n, span)
    if bend > MAX_BEND:
        raise ValueError(
            f"bent_plate_arch_span: a span of {span} bends {math.degrees(bend):.1f} degrees a stud, "
            f"more than a stud joint gives"
        )
    zc = z + 3 * height
    p0 = (x + 1.5, zc + 1.75)  # the first side stud's middle: x in studs, z in plates
    pts = [p0]
    for i in range(n):
        a = (
            n * bend / 2 - (i + 0.5) * bend
        )  # each link's rise angle, from up at the start to down at the end
        px, pz = pts[-1]
        pts.append((px + math.cos(a), pz + 2.5 * math.sin(a)))
    yf = y + 2  # the pillars' back face, where the arch's first layer lies

    with m.step(f"{title}: pillars"):
        for k, px in enumerate((x, x + 1 + span)):
            m.repeat(lambda i, px=px: m.add("3003", pier, at=(px, y, z)), height, dz=3)
    with m.step(f"{title}: spring courses"):
        for k, px in enumerate((x, x + 1 + span)):
            inner = px + 1 if k == 0 else px
            outer = px if k == 0 else px + 1
            m.add("3004", pier, at=(px, y, zc), rot=1)
            m.add("87087", pier, at=(inner, y + 1, zc), rot=1)
            m.add("3005", pier, at=(outer, y + 1, zc))
            m.add("3068b", pier, at=(px, y, zc + 3))

    def put(part, tint, i, top_y):
        """A 1 x 2 plate or tile on its side over link i (from point i to i + 1), studs to +y, top face at top_y."""
        (ax, az), (bx, bz) = pts[i], pts[i + 1]
        cx, cz = (ax + bx) / 2, (az + bz) / 2
        a = math.atan2((bz - az) / 2.5, bx - ax)
        s, c = math.sin(a), math.cos(a)
        return m.add_raw(
            part,
            tint,
            [
                round(20 * top_y, 4),
                round(-8 * cz, 4),
                round(-20 * cx, 4),
                0,
                -1,
                0,
                round(-s, 6),
                0,
                round(c, 6),
                round(-c, 6),
                0,
                round(-s, 6),
            ],
        )

    for k in range(layers):
        tint = accent if pattern == "striped" and k % 2 else color
        acts = [
            (1, lambda i=i, tint=tint, k=k: put("3023b", tint, i, yf + 0.4 * (k + 1)))
            for i in range(k % 2, n, 2)
        ]
        in_steps(m, f"{title}, layer {k + 1}", acts)
    acts = [
        (1, lambda i=i: put("3069b", color, i, yf + 0.4 * (layers + 1)))
        for i in range((layers - 1) % 2, n, 2)
    ]
    in_steps(m, f"{title}: tiles", acts)
    return max(p[1] for p in pts) + 1.25


def example(m):
    """A 22-stud arch footbridge on two pillars."""
    with m.step("Ground"):
        for gx in (0, 6, 12, 18):
            m.add("3958", "Green", at=(gx, 0, 0))
    m.use("bent_plate_arch_span", x=0, y=0, z=1, span=22)
