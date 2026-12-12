# SPDX-License-Identifier: Apache-2.0
"""Ironwork roof railing: a light wrought-iron railing along a flat roof's edge, panels of open ornamental fence between
slim round posts with finials, instead of a solid parapet.

m.use("ironwork_roof_railing", x, y, z, segments=2, pattern="scroll", finial="cone", color="Black", title="Railing")
stands on a roof's edge row, the studs along x at row y and height z (a wall top or a coping): a post at (x, y) and
after each of `segments` panels (1 to 8), each post two 1 x 1 round bricks, and between them a 1 x 4 x 2 fence panel,
so the railing is 5 x segments + 1 studs long and 2 bricks tall, with a 1 x 4 tile on each panel for its handrail.
pattern picks the panels: "scroll" (fences with curled scrollwork), "lattice" (square lattice), or "spindles" (plain
turned bars). finial tops each post: "cone" (a 1 x 1 cone on a round plate) or "knob" (a round plate under a round
tile). color is the iron, Black or Pearl Gold (the colors
all its parts were made in). Returns the z of the handrail's top, z + 7.
"""

from emmet_dsl.core import in_steps

JOB = "facade trim"
FAMILY = "bars and clips"
SCALE = ("figure",)
STYLE = ("town",)

PROVENANCE = """Emmet's own (session E10), written from the method described in Review: 10297 Boutique Hotel and
10350: Tudor Corner [Rambling Review] (docs/techniques/sources.json s013, s005). Not derived from any model file."""

PARTS = ["19121", "32932", "15332", "3062b", "2431", "6141", "4589", "98138"]

PANELS = {"scroll": "19121", "lattice": "32932", "spindles": "15332"}


def build(
    m,
    x,
    y,
    z,
    segments=2,
    pattern="scroll",
    finial="cone",
    color="Black",
    title="Railing",
):
    """The posts, the panels, and the finials; returns the z of the handrail's top."""
    if not 1 <= segments <= 8:
        raise ValueError(f"ironwork_roof_railing takes 1 to 8 segments, not {segments}")
    if pattern not in PANELS:
        raise ValueError(
            f"ironwork_roof_railing's pattern is one of {', '.join(PANELS)}, not {pattern!r}"
        )
    if finial not in ("cone", "knob"):
        raise ValueError(
            f"ironwork_roof_railing's finial is 'cone' or 'knob', not {finial!r}"
        )
    if color not in ("Black", "Pearl Gold"):
        raise ValueError(
            f"ironwork_roof_railing's color is 'Black' or 'Pearl Gold', not {color!r}"
        )
    posts = [x + 5 * k for k in range(segments + 1)]
    for k0 in range(0, segments, 2):
        with m.step(f"{title}: posts and panels {k0 // 2 + 1}"):
            for k in range(k0, min(segments, k0 + 2)):
                if k == 0:
                    m.stack("3062b", color, at=(posts[k], y, z), count=2)
                m.add(PANELS[pattern], color, at=(posts[k] + 1, y, z), rot=1)
                m.stack("3062b", color, at=(posts[k + 1], y, z), count=2)
    with m.step(f"{title}: handrail"):
        for px in posts[:-1]:
            m.add("2431", color, at=(px + 1, y, z + 6), rot=1)
    top = "4589" if finial == "cone" else "98138"
    in_steps(
        m,
        f"{title}: finials",
        [
            (
                2,
                lambda px=px: (
                    m.add("6141", color, at=(px, y, z + 6)),
                    m.add(top, color, at=(px, y, z + 7)),
                ),
            )
            for px in posts
        ],
    )
    return z + 7


def example(m):
    """A railing on the edge of a small flat roof."""
    from emmet_dsl import Plate, Tile

    with m.step("Roof"):
        m.fill(Plate, "Dark Bluish Gray", at=(0, 0, 0), size=(11, 4))
    with m.step("Roof tiles"):
        m.fill(Tile, "Dark Bluish Gray", at=(0, 1, 1), size=(11, 3))
    m.use("ironwork_roof_railing", x=0, y=0, z=1, segments=2)
