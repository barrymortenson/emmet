# SPDX-License-Identifier: Apache-2.0
"""Tile sleeper retie: straight plastic track with its stock sleepers buried in plate ballast and new sleepers of tiles
laid over it every other stud, in a color for the sleepers' material.

m.use("tile_sleeper_retie", x, y, z, count=1, material="timber", pattern="monoblock", ballast="Dark Bluish Gray",
track="Dark Bluish Gray", title="Retied track") lays `count` straights (53401, 16 studs each, 1 to 8) along +x from
(x, y), the track's center line where the run starts, on a layer of plates 10 studs across whose bottom is at z (on
studs). The gaps between the stock sleepers are filled with plates level with their tops, and a 1-wide row runs along
each side at the same level, so the track stands in a flat bed of `ballast`. Then a new sleeper goes across every
other stud: pattern "monoblock" is a 1 x 4 tile between the rails and a 1 x 1 tile just outside each rail, read as one
long sleeper; "twin_block" is two concrete blocks, a 1 x 1 tile each side of each rail, with ballast studs showing
between them. material picks the sleepers' color: "timber" (Reddish Brown), "weathered" (Black), "hardwood" (Dark Tan),
"synthetic" (Medium Nougat), "concrete" (Light Bluish Gray), or "steel" (Dark Brown). Returns the pose where the track
ends, (x, y, z, heading), for the next piece of track.
"""

from emmet_dsl.core import in_steps

JOB = "track"
FAMILY = "tiles"
SCALE = ("figure",)
STYLE = ("town", "modern")

PROVENANCE = """Emmet's own (session E10), written from the method described in "Ballasting Track: The "X" Factor for
Your Train Layout", Track Detailing - USA: Part 2, and L-Gauge Reference Instructions Sheet 410: ViaTrack Ballasted
Concrete Tie Track Section (docs/techniques/sources.json s042, s044, s045). Not derived from any model file."""

PARTS = ["53401", "2431", "3070b", "3034", "3020", "3460", "3710", "3023b"]

STRAIGHT = 16
GAPS = (
    1,
    5,
    9,
    13,
)  # where each 2-stud gap between a straight's sleepers starts, along x from its end
MATERIALS = {
    "timber": "Reddish Brown",
    "weathered": "Black",
    "hardwood": "Dark Tan",
    "synthetic": "Medium Nougat",
    "concrete": "Light Bluish Gray",
    "steel": "Dark Brown",
}
PLATE = {(2, 8): "3034", (2, 4): "3020", (1, 8): "3460", (1, 4): "3710"}


def _band(m, color, x, y, z, length, width, first):
    """Actions laying a band `width` studs across along +x: plates of 8, the first one `first` long."""
    actions, at, left = [], x, length
    n = min(first, left)
    while left > 0:
        part = PLATE[(width, n)]
        actions.append(
            (1, lambda part=part, at=at: m.add(part, color, at=(at, y, z), rot=1))
        )
        at, left = at + n, left - n
        n = min(8, left)
    return actions


def build(
    m,
    x,
    y,
    z,
    count=1,
    material="timber",
    pattern="monoblock",
    ballast="Dark Bluish Gray",
    track="Dark Bluish Gray",
    title="Retied track",
):
    """The bed and fill, the track, then the tile sleepers; returns the pose where the track ends."""
    if not 1 <= count <= 8:
        raise ValueError(f"tile_sleeper_retie lays 1 to 8 straights, not {count}")
    if material not in MATERIALS:
        raise ValueError(
            f"tile_sleeper_retie: material is one of {', '.join(MATERIALS)}, not {material!r}"
        )
    if pattern not in ("monoblock", "twin_block"):
        raise ValueError(
            f'tile_sleeper_retie: pattern is "monoblock" or "twin_block", not {pattern!r}'
        )
    length, color = STRAIGHT * count, MATERIALS[material]
    bed = []
    for i, band in enumerate(range(-4, 4, 2)):
        bed += _band(m, ballast, x, y + band, z, length, 2, 8 if i % 2 == 0 else 4)
    for i, side in enumerate((y - 5, y + 4)):
        bed += _band(m, ballast, x, side, z, length, 1, 4 if i else 8)
    in_steps(m, f"{title}: ballast bed", bed)
    fill = []
    for s in range(count):
        for g in GAPS:
            gx = x + STRAIGHT * s + g
            fill.append(
                (1, lambda gx=gx: m.add("3020", ballast, at=(gx, y - 2, z + 1)))
            )
            fill.append(
                (1, lambda gx=gx: m.add("3023b", ballast, at=(gx, y - 4, z + 1), rot=1))
            )
            fill.append(
                (1, lambda gx=gx: m.add("3023b", ballast, at=(gx, y + 3, z + 1), rot=1))
            )
    for i, side in enumerate((y - 5, y + 4)):
        fill += _band(m, ballast, x, side, z + 1, length, 1, 4 if i else 8)
    in_steps(m, f"{title}: fill between the sleepers", fill)
    end = m.use(
        "track_straight_run",
        at=(x, y, z + 1),
        heading=0,
        count=count,
        color=track,
        title=title,
    )
    ties = []
    for c in range(0, length, 2):
        cx = x + c
        if pattern == "monoblock":
            cells = [("2431", y - 2), ("3070b", y - 4), ("3070b", y + 3)]
        else:
            cells = [("3070b", y + dy) for dy in (-4, -2, 1, 3)]
        ties.append(
            (
                len(cells),
                lambda cx=cx, cells=cells: [
                    m.add(p, color, at=(cx, cy, z + 2)) for p, cy in cells
                ],
            )
        )
    in_steps(m, f"{title}: new sleepers", ties)
    return end


def example(m):
    """One straight retied with timber sleepers."""
    m.use("tile_sleeper_retie", x=0, y=5, z=0)
