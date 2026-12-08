# SPDX-License-Identifier: Apache-2.0
"""Concrete slab track: modern track with no sleepers or ballast showing, the rails standing in a smooth gray slab of
tiles between low brick side walls with a raised edge, on a base of plates that can sit on a viaduct or in a cutting.

m.use("concrete_slab_track", x, y, z, count=1, sides="smooth", slab="Light Bluish Gray", edge="Light Bluish Gray",
base="Dark Bluish Gray", track="Dark Bluish Gray", title="Slab track") lays `count` straights (53401, 16 studs each, 1
to 4) along +x from (x, y), the track's center line where the run starts, on a base layer of plates 10 studs across
whose bottom is at z (on studs: the deck of a viaduct, a cutting's floor, or a baseplate). The gaps between the sleepers
are filled level with their tops, and 1 x 8 tiles in `slab` cover the sleepers and the fill from wall to wall, so the
slab is smooth concrete a plate below the railheads and only the rails stand out of it. Along each side a wall one stud
wide and a brick tall, capped with 1 x 8 tiles in `edge`, stands two plates over the slab (one over the railheads) as
its raised edge. sides: "smooth" builds the walls of bricks with a stud on one side and covers their outer faces with 1
x 4 tiles on those studs, for the seamless face of cast concrete; "brick" builds them of plain 1 x 4 bricks, the courses
showing. Returns the pose where the track ends, (x, y, z, heading), for the next piece of track.
"""

from emmet_dsl.core import in_steps

JOB = "track"
FAMILY = "studs out"
SCALE = ("figure",)
STYLE = ("modern",)

PROVENANCE = """Emmet's own (session E10), written from the method described in L-Gauge Reference Instructions Sheet
411: ViaTrack Concrete Flat Slab Track Section and "Ballasting Track: The "X" Factor for Your Train Layout"
(docs/techniques/sources.json s050, s042). Not derived from any model file."""

PARTS = ["53401", "4162", "87087", "2431", "3010", "3034", "3460", "3020", "3023b"]

STRAIGHT = 16
GAPS = (
    1,
    5,
    9,
    13,
)  # where each 2-stud gap between a straight's sleepers starts, along x from its end


def build(
    m,
    x,
    y,
    z,
    count=1,
    sides="smooth",
    slab="Light Bluish Gray",
    edge="Light Bluish Gray",
    base="Dark Bluish Gray",
    track="Dark Bluish Gray",
    title="Slab track",
):
    """The base, the fill, the walls, the track, the slab tiles, then the wall faces and caps; returns the end pose."""
    if not 1 <= count <= 4:
        raise ValueError(f"concrete_slab_track lays 1 to 4 straights, not {count}")
    if sides not in ("smooth", "brick"):
        raise ValueError(
            f'concrete_slab_track: sides is "smooth" or "brick", not {sides!r}'
        )
    length = STRAIGHT * count

    bed = []
    for k, band in enumerate(range(-4, 4, 2)):
        for i in range(0, length, 8):
            at = (x + i + (4 if k % 2 else 0), y + band, z)
            if at[0] + 8 <= x + length:
                bed.append((1, lambda at=at: m.add("3034", base, at=at, rot=1)))
        if k % 2:
            bed.append(
                (1, lambda band=band: m.add("3020", base, at=(x, y + band, z), rot=1))
            )
            bed.append(
                (
                    1,
                    lambda band=band: m.add(
                        "3020", base, at=(x + length - 4, y + band, z), rot=1
                    ),
                )
            )
    for side in (-5, 4):
        for i in range(0, length, 8):
            bed.append(
                (
                    1,
                    lambda side=side, i=i: m.add(
                        "3460", base, at=(x + i, y + side, z), rot=1
                    ),
                )
            )
    in_steps(m, f"{title}: base", bed)

    fill = []
    for s in range(count):
        for g in GAPS:
            gx = x + STRAIGHT * s + g
            fill.append((1, lambda gx=gx: m.add("3020", slab, at=(gx, y - 2, z + 1))))
            fill.append(
                (1, lambda gx=gx: m.add("3023b", slab, at=(gx, y - 4, z + 1), rot=1))
            )
            fill.append(
                (1, lambda gx=gx: m.add("3023b", slab, at=(gx, y + 3, z + 1), rot=1))
            )
    in_steps(m, f"{title}: fill between the sleepers", fill)

    walls, faces = [], []
    for side, out in ((-5, "-y"), (4, "+y")):
        if sides == "brick":
            for i in range(0, length, 4):
                walls.append(
                    (
                        1,
                        lambda side=side, i=i: m.add(
                            "3010", edge, at=(x + i, y + side, z + 1), rot=1
                        ),
                    )
                )
        else:
            for i in range(0, length, 4):

                def run(side=side, i=i, out=out):
                    turn = 3 if out == "-y" else 1
                    bricks = [
                        m.add("87087", edge, at=(x + i + k, y + side, z + 1), rot=turn)
                        for k in range(4)
                    ]
                    studs = [b.connectors(kind="stud", facing=out)[0] for b in bricks]
                    faces.append(
                        (1, lambda studs=studs: m.attach("2431", edge, onto=studs))
                    )

                walls.append((4, run))
    in_steps(m, f"{title}: side walls", walls)
    in_steps(m, f"{title}: wall faces", faces)

    end = m.use(
        "track_straight_run",
        at=(x, y, z + 1),
        heading=0,
        count=count,
        color=track,
        title=title,
    )

    tiles = []
    for dy in (-4, -2, -1, 0, 1, 3):
        for i in range(0, length, 8):
            tiles.append(
                (
                    1,
                    lambda dy=dy, i=i: m.add(
                        "4162", slab, at=(x + i, y + dy, z + 2), rot=1
                    ),
                )
            )
    in_steps(m, f"{title}: slab", tiles)

    caps = []
    for side in (-5, 4):
        for i in range(0, length, 8):
            caps.append(
                (
                    1,
                    lambda side=side, i=i: m.add(
                        "4162", edge, at=(x + i, y + side, z + 4), rot=1
                    ),
                )
            )
    in_steps(m, f"{title}: raised edges", caps)
    return end


def example(m):
    """One straight of slab track on a plate."""
    m.use("concrete_slab_track", x=0, y=5, z=0)
