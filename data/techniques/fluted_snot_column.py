# SPDX-License-Identifier: Apache-2.0
"""Fluted SNOT column: a square classical column, long tiles hung studs-out on all four faces of a core of bricks with
studs on four sides, the open corners between them reading as flutes, on a tiled base and under a tiled capital.

m.use("fluted_snot_column", x, y, z, segments=1, color="White", title="Column") stands a 3 x 3 column on (x, y), z
being the top it stands on: a 3 x 3 plate for the base, tiled around the core; on a 1 x 1 plate, a core 1 x 1 at its center of bricks
with studs on four sides (4733) every 5 plates, 1 x 1 plates between; a 1 x 6 tile (6636) on each face of each
16-plate segment, held by three of the core's side studs; and a 3 x 3 plate capital, tiled. `segments` stacks the
core and its tiles (1 or more), each 16 plates tall. Returns the z of the capital's top.
"""

from emmet_dsl import Tile

JOB = "column"
FAMILY = "studs out"
SCALE = ("figure",)
STYLE = ("town",)

PROVENANCE = """Emmet's own (session E4), written from general building knowledge: a fluted column of long tiles hung
studs-out on a core of bricks with studs on four sides, five plates between studs so the tiles' studs line up, as
current modular buildings dress their porticoes and civic entrances. Not derived from any model file."""

PARTS = ["11212", "4733", "3024", "6636", "3069b", "3068b", "3070b"]

SEGMENT = 16  # plates: side-stud bricks at 0, 5, and 10, 1 x 1 plates between and 3 over the last


def build(m, x, y, z, segments=1, color="White", title="Column"):
    """The base, the core and its face tiles, and the capital; returns the z of the top."""
    if segments < 1:
        raise ValueError(f"fluted_snot_column takes 1 or more segments, not {segments}")
    cx, cy = x + 1, y + 1
    with m.step(f"{title}: base"):
        m.add("11212", color, at=(x, y, z))
        # Four 1 x 2 tiles around the core's stud, a pinwheel.
        m.add("3069b", color, at=(x, y, z + 1), rot=1)
        m.add("3069b", color, at=(x + 2, y, z + 1))
        m.add("3069b", color, at=(x + 1, y + 2, z + 1), rot=1)
        m.add("3069b", color, at=(x, y + 1, z + 1))
        # The core stands on a 1 x 1 plate, so its face tiles clear the base's tiles.
        m.add("3024", color, at=(cx, cy, z + 1))
    base = z + 2
    for s in range(segments):
        z0 = base + SEGMENT * s
        cores = []
        for k in range(3):
            with m.step(f"{title}: core {3 * s + k + 1}"):
                cores.append(m.add("4733", color, at=(cx, cy, z0 + 5 * k)))
                for p in range(2 if k < 2 else 3):
                    m.add("3024", color, at=(cx, cy, z0 + 5 * k + 3 + p))
        with m.step(f"{title}: fluting {s + 1}"):
            for face in ("-y", "-x", "+x", "+y"):
                m.attach(
                    "6636",
                    color,
                    onto=[c.connectors(kind="stud", facing=face)[0] for c in cores],
                )
    top = base + SEGMENT * segments
    with m.step(f"{title}: capital"):
        m.add("11212", color, at=(x, y, top))
        m.fill(Tile, color, at=(x, y, top + 1), size=(3, 3))
    return top + 2


def example(m):
    """One column on a plate."""
    from emmet_dsl import Plate

    with m.step("Ground"):
        m.fill(Plate, "Light Bluish Gray", at=(0, 0, 0), size=(5, 5))
    m.use("fluted_snot_column", x=1, y=1, z=1)
