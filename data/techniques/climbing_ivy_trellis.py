# SPDX-License-Identifier: Apache-2.0
"""Climbing ivy trellis: a climbing plant up a facade beside a door or in a recess, a woody stem with leaves turned out
flat against the wall, left and right in turn, over a lattice trellis, with leafy shrubs at its foot.

m.use("climbing_ivy_trellis", x, y, z, leaves=4, trellis="lattice", bloom=None, stem="Reddish Brown",
leaf="Green", shrub="Green", frame="Tan", title="Ivy") stands on the ground's studs at height z, its stem a 1 x 1
column at (x + 2, y): two plain 1 x 1 bricks of bare stem, then `leaves` (2 to 10) segments, each a 1 x 1 brick with
a stud on its front (-y) side and a 1 x 1 plate, every side stud carrying a 4 x 3 leaf plate that stands out flat in
front of the wall, spreading right, then left. trellis is "lattice", a panel of square-lattice fences 4 studs wide
(x to x + 4) stacked on row y + 1 behind the stem as high as the plant, in `frame` (Tan, Reddish Brown, Black, Light
Bluish Gray, or Pearl Gold), the wall's face then at y + 2; or "none", the stem alone against a wall whose face is at
y + 1. bloom is None or a color: then every other leaf carries a five-petal flower on its studs. Two leafy clumps
2 x 2 in `shrub` (Green: the clump was made in no other green) stand at the foot either side of the stem, on rows
y - 1 and y; `leaf` may be any green the leaf plate was made in (Green, Dark Green, Lime, Olive Green). Returns the z
of the plant's top, z + 6 + 4 x leaves.
"""

JOB = "facade trim"
FAMILY = "plant parts"
SCALE = ("figure",)
STYLE = ("town", "medieval")

PROVENANCE = """Emmet's own (session E10), written from the method described in LEGO Modular Buildings Collection 10278
Police Station [Review] and Review: 10312 Jazz Club (docs/techniques/sources.json s002, s019). Not derived from any
model file."""

PARTS = ["87087", "3005", "3024", "2423", "32932", "4727", "24866"]

FRAMES = ("Tan", "Reddish Brown", "Black", "Light Bluish Gray", "Pearl Gold")


def build(
    m,
    x,
    y,
    z,
    leaves=4,
    trellis="lattice",
    bloom=None,
    stem="Reddish Brown",
    leaf="Green",
    shrub="Green",
    frame="Tan",
    title="Ivy",
):
    """The trellis, the stem and its leaves, and the shrubs at the foot; returns the z of the plant's top."""
    if not 2 <= leaves <= 10:
        raise ValueError(f"climbing_ivy_trellis takes 2 to 10 leaves, not {leaves}")
    if trellis not in ("lattice", "none"):
        raise ValueError(
            f"climbing_ivy_trellis's trellis is 'lattice' or 'none', not {trellis!r}"
        )
    if trellis == "lattice" and frame not in FRAMES:
        raise ValueError(
            f"climbing_ivy_trellis's frame is one of {', '.join(FRAMES)}, not {frame!r}"
        )
    sx = x + 2
    top = z + 6 + 4 * leaves
    if trellis == "lattice":
        tiers = (top - z + 5) // 6  # fences 6 plates tall, up past the top leaf's stud
        for t0 in range(0, tiers, 4):
            with m.step(f"{title}: trellis {t0 // 4 + 1}"):
                for t in range(t0, min(tiers, t0 + 4)):
                    m.add("32932", frame, at=(x, y + 1, z + 6 * t), rot=1)
    with m.step(f"{title}: foot"):
        m.stack("3005", stem, at=(sx, y, z), count=2)
        m.add("4727", shrub, at=(sx - 2, y - 1, z))
        m.add("4727", shrub, at=(sx + 1, y - 1, z))
    segs = []
    for k0 in range(0, leaves, 2):
        with m.step(f"{title}: stem {k0 // 2 + 1}"):
            for k in range(k0, min(leaves, k0 + 2)):
                zk = z + 6 + 4 * k
                segs.append(m.add("87087", stem, at=(sx, y, zk), rot=3))
                m.add("3024", stem, at=(sx, y, zk + 3))
    for k0 in range(0, leaves, 4):
        with m.step(f"{title}: leaves {k0 // 4 + 1}"):
            for k in range(k0, min(leaves, k0 + 4)):
                stud = segs[k].connectors(kind="stud", facing="-y")[0]
                # Right, then left: a half turn about the side stud flips the leaf to the stem's other side.
                lf = m.attach("2423", leaf, onto=stud, spin=0 if k % 2 == 0 else 2)
                if bloom and k % 2 == 1:
                    m.attach("24866", bloom, onto=lf.connectors(kind="stud")[0])
    return top


def example(m):
    """Ivy on a lattice against a wall, on a ground plate."""
    from emmet_dsl import Plate

    with m.step("Ground"):
        m.fill(Plate, "Dark Bluish Gray", at=(0, 0, 0), size=(8, 4))
    for r in range(8):
        with m.step(f"Wall, row {r + 1}"):
            m.wall(x=0, y=3, z=1 + 3 * r, length=8, color="White")
    m.use("climbing_ivy_trellis", x=2, y=1, z=1, leaves=4)
