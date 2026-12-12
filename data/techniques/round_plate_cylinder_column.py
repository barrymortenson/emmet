# SPDX-License-Identifier: Apache-2.0
"""Round plate cylinder column: a column of 1 x 1 round plates set sideways on every side stud of a core of bricks with
side studs, so the rounded plates together read as a beaded, fluted cylinder.

m.use("round_plate_cylinder_column", x, y, z, levels=6, core="large", color="White", band="Tan", band_every=0,
title="Column") stands a column on (x, y), z being the top it stands on. core: "large" is a core 2 x 2 of 1 x 1 bricks
with studs on two adjacent sides (26604), two round plates (6141) on each face a course, 4 x 4 at the base and
capital; "small" is a single 1 x 1 brick with studs on four sides (4733), one round plate a face, 3 x 3 at the base and
capital. The base is a plate with tiles round a plinth brick; then `levels` (2 to 12) courses of core bricks, 3 plates
each, a round plate on every side stud, every `band_every`-th course's plates (0 for none) in `band`; then a plate over
the core and a tiled capital plate. Returns the z of the capital's top.
"""

JOB = "column"
FAMILY = "round parts"
SCALE = ("figure",)
STYLE = ("town", "classic")

PROVENANCE = """Emmet's own (session E10), written from the method described in LEGO designer tips: how to build
columns (set 10224, docs/techniques/sources.json s030). Not derived from any model file."""

PARTS = [
    "26604",
    "4733",
    "6141",
    "3031",
    "11212",
    "3003",
    "3005",
    "63864",
    "3069b",
    "3022",
    "3024",
    "3068b",
    "3070b",
]

CORES = {
    # the core's size, the base and capital plate, the plinth brick, the plate over the core
    "large": (2, "3031", "3003", "3022"),
    "small": (1, "11212", "3005", "3024"),
}
# The turn that sets a 1 x 1 brick with studs on two adjacent sides (26604) at each corner of the large core with its
# studs facing out.
CORNER = {(0, 0): 2, (1, 0): 3, (0, 1): 1, (1, 1): 0}


def build(
    m,
    x,
    y,
    z,
    levels=6,
    core="large",
    color="White",
    band="Tan",
    band_every=0,
    title="Column",
):
    """The base, the core and its round plates, and the capital; returns the z of the top."""
    if not 2 <= levels <= 12:
        raise ValueError(
            f"round_plate_cylinder_column takes 2 to 12 levels, not {levels}"
        )
    if core not in CORES:
        raise ValueError(
            f"round_plate_cylinder_column's core is 'large' or 'small', not {core!r}"
        )
    if band_every < 0:
        raise ValueError(
            f"round_plate_cylinder_column's band_every is 0 or more, not {band_every}"
        )
    n, plate, plinth, spacer = CORES[core]
    cx, cy = x + 1, y + 1
    with m.step(f"{title}: base"):
        m.add(plate, color, at=(x, y, z))
        m.add(plinth, color, at=(cx, cy, z + 1))
        if core == "large":
            # A pinwheel of 1 x 3 tiles round the 2 x 2 plinth.
            m.add("63864", color, at=(x, y, z + 1), rot=1)
            m.add("63864", color, at=(x + 3, y, z + 1))
            m.add("63864", color, at=(x + 1, y + 3, z + 1), rot=1)
            m.add("63864", color, at=(x, y + 1, z + 1))
        else:
            m.add("3069b", color, at=(x, y, z + 1), rot=1)
            m.add("3069b", color, at=(x + 2, y, z + 1))
            m.add("3069b", color, at=(x + 1, y + 2, z + 1), rot=1)
            m.add("3069b", color, at=(x, y + 1, z + 1))
    base = z + 4
    for k in range(levels):
        zk = base + 3 * k
        tint = band if band_every and k % band_every == band_every - 1 else color
        with m.step(f"{title}: course {k + 1}, core"):
            if core == "large":
                bricks = [
                    m.add("26604", color, at=(cx + i, cy + j, zk), rot=CORNER[(i, j)])
                    for j in range(2)
                    for i in range(2)
                ]
            else:
                bricks = [m.add("4733", color, at=(cx, cy, zk))]
        with m.step(f"{title}: course {k + 1}, round plates"):
            for face in ("-y", "+x", "+y", "-x"):
                for b in bricks:
                    studs = b.connectors(kind="stud", facing=face)
                    if not studs:
                        continue
                    m.attach("6141", tint, onto=studs[0])
    top = base + 3 * levels
    with m.step(f"{title}: capital"):
        m.add(spacer, color, at=(cx, cy, top))
        m.add(plate, color, at=(x, y, top + 1))
        if core == "large":
            m.grid("3068b", color, at=(x, y, top + 2), nx=2, ny=2)
        else:
            m.add("3068b", color, at=(x, y, top + 2))
            m.add("3069b", color, at=(x + 2, y, top + 2))
            m.add("3069b", color, at=(x, y + 2, top + 2), rot=1)
            m.add("3070b", color, at=(x + 2, y + 2, top + 2))
    return top + 3


def example(m):
    """One column on a plate."""
    from emmet_dsl import Plate

    with m.step("Ground"):
        m.fill(Plate, "Light Bluish Gray", at=(0, 0, 0), size=(6, 6))
    m.use("round_plate_cylinder_column", x=1, y=1, z=1)
