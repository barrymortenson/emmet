# SPDX-License-Identifier: Apache-2.0
"""Jumper rail buffer stop: a low, blocky end-of-track stop past the last straight, on plate rails between plate ties,
capped with jumper plates that overhang its face and faced with grille tiles as the rubber pads a train meets.

m.use("jumper_rail_buffer_stop", at, color="Yellow", pads="Black", bed="Dark Bluish Gray", cap="jumpers", title="Buffer
stop") builds the stop where a run of plastic track ends: at is the pose a track technique returns, (x, y, z, heading)
with heading 0 (the run along +x), or (x, y, z); z is the track's bottom, on studs. A stud past the end, 4 studs along x
and 8 across, a layer of plates in `bed` continues the line, two 1 x 4 plates where the rails would run and plates
between and beside them as ballast. On them stands the stop in `color`: a plate course, a course of two 1 x 8 bricks,
and a plate on top, 3 studs deep from x + 2 and 6 plates tall; on its front, over each rail, a bracket holds a 1 x 2
grille tile in `pads` facing the track, as a buffer pad. cap: "jumpers" lays 1 x 2 jumper plates along the top's front
edge, overhanging the face by a stud; "tiles" finishes the top flat with tiles. It returns the stop's top z.
"""

JOB = "track"
FAMILY = "half-stud offsets"
SCALE = ("figure",)
STYLE = ("town", "modern")

PROVENANCE = """Emmet's own (session E10), written from the method described in Track Detailing for Light Rail and
Review: 60198 Cargo Train (docs/techniques/sources.json s051, s052). Not derived from any model file."""

PARTS = [
    "3710",
    "3020",
    "3460",
    "3008",
    "3034",
    "99780",
    "2412b",
    "3794b",
    "4162",
    "3023b",
    "3024",
]


def build(
    m,
    at,
    color="Yellow",
    pads="Black",
    bed="Dark Bluish Gray",
    cap="jumpers",
    title="Buffer stop",
):
    """The plate rails and ties, the stop's body, its pads, then its cap; returns the top z."""
    if len(at) == 4 and round(at[3]) % 360 != 0:
        raise ValueError(
            f"jumper_rail_buffer_stop stands at the end of a run along +x (heading 0), not {at[3]}"
        )
    if cap not in ("jumpers", "tiles"):
        raise ValueError(
            f'jumper_rail_buffer_stop: cap is "jumpers" or "tiles", not {cap!r}'
        )
    x, y, z = (float(v) for v in at[:3])
    x += 1  # clear of the last straight's end tab
    with m.step(f"{title}: plate rails"):
        for dy in (-3, 2):
            m.add("3710", bed, at=(x, y + dy, z), rot=1)
        for dy in (-2, 0):
            m.add("3020", bed, at=(x, y + dy, z), rot=1)
        for dy in (-4, 3):
            m.add("3710", bed, at=(x, y + dy, z), rot=1)
    with m.step(f"{title}: body"):
        for dx in (1, 2, 3):
            m.add("3460", color, at=(x + dx, y - 4, z + 1))
        for dx in (2, 3):
            m.add("3008", color, at=(x + dx, y - 4, z + 2))
    with m.step(f"{title}: pads"):
        for dy in (-3, 1):
            bracket = m.add("99780", color, at=(x + 0.8, y + dy, z + 2), rot=2)
            m.attach("2412b", pads, onto=bracket.connectors(kind="stud", facing="-x"))
        for dy, part in ((-4, "3024"), (-1, "3023b"), (3, "3024")):
            m.add(part, color, at=(x + 1, y + dy, z + 2), rot=0)
    with m.step(f"{title}: top"):
        m.add("3034", color, at=(x + 2, y - 4, z + 5))
        if cap == "jumpers":
            for dy in (-4, -2, 0, 2):
                m.add("3794b", color, at=(x + 1, y + dy, z + 6), rot=1)
            top = z + 7
        else:
            for dx in (2, 3):
                m.add("4162", color, at=(x + dx, y - 4, z + 6))
            top = z + 7
    return top


def example(m):
    """A straight ending at a buffer stop, on a plate ground."""
    from emmet_dsl import Plate

    with m.step("Ground"):
        m.fill(Plate, "Dark Bluish Gray", at=(0, 0, 0), size=(20, 8))
    end = m.use("track_straight_run", at=(0, 4, 1), heading=0, count=1)
    m.use("jumper_rail_buffer_stop", at=end)
