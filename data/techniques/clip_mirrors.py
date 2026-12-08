# SPDX-License-Identifier: Apache-2.0
"""Clip mirrors: a vehicle's side mirrors, a round plate held out sideways in a vertical clip on each A-pillar, its
face to the back.

m.use("clip_mirrors", x, y, z, width=6, color="Black", mirror=None, title="Mirrors") puts a mirror on the stud at the top of each
A-pillar of a vehicle `width` studs wide, the pillars at x in rows y and y + width - 1, their top at z: a 1 x 1 plate
with a vertical clip pointing out to the side, and in the clip a 1 x 1 round plate with a handle, standing on edge out
from the body with its face to the back, as a mirror does. `color` is the clip plates' (the body's, so they disappear
into the pillar), `mirror` the round plates' (`color` when None). Returns the z of the clip plates' top, where the windscreen or roof can still sit on them.
"""

JOB = "vehicle detail"
FAMILY = "bars and clips"
SCALE = ("figure",)
STYLE = ("modern",)

PROVENANCE = """Emmet's own (session E4), written from general building knowledge: current City cars clip their side
mirrors to the pillars beside the windscreen (sets 60487 and 60440 show the look). Not derived from any model file."""

# The view its render is taken from (scripts/render-techniques); iso shows a vehicle from behind.
VIEW = "left"

PARTS = ["4085c", "26047"]

# 4085c's clip reaches 0.7 studs past its 1 x 1 body; a quarter turn in it stands the mirror out from the side.
CLIP = 0.7
SPIN = {"left": 90, "right": 270}


def build(m, x, y, z, width=6, color="Black", mirror=None, title="Mirrors"):
    """A clip plate on each pillar and a mirror in each clip; returns the z of the clip plates' top."""
    if width < 2:
        raise ValueError(
            f"clip_mirrors needs a vehicle 2 or more studs wide, not {width}"
        )
    with m.step(title):
        clips = [
            m.add(
                "4085c",
                color,
                at=(x, y - CLIP, z),
                rot=3,
                id=f"{title.lower()}/left-clip",
            ),
            m.add(
                "4085c",
                color,
                at=(x, y + width - 1, z),
                rot=1,
                id=f"{title.lower()}/right-clip",
            ),
        ]
        for side, clip in zip(("left", "right"), clips, strict=True):
            m.attach(
                "26047",
                mirror or color,
                onto=clip.connector("clip 1"),
                spin=SPIN[side],
                id=f"{title.lower()}/{side}-mirror",
            )
    return z + 1


def example(m):
    """Mirrors halfway up the A-pillars of a 6-wide car's cab, either side of its windscreen, the clips in the body's
    color."""
    from emmet_dsl import Brick, Plate, Tile

    with m.step("Floor and hood"):
        m.fill(Plate, "Red", at=(-2, 0, 0), size=(8, 6))
        m.fill(Tile, "Red", at=(-2, 0, 1), size=(2, 6))
        m.add("3823", "Trans-Clear", at=(0, 1, 1))
    with m.step("Pillars and sides"):
        for row in (0, 5):
            m.add(Brick(1, 1), "Red", at=(1, row, 1))
            for k in range(2):
                m.add(Brick(1, 4), "Red", at=(2, row, 1 + 3 * k), rot=1)
    top = m.use("clip_mirrors", x=1, y=0, z=4, width=6, color="Red", mirror="Black")
    with m.step("Upper pillars"):
        for row in (0, 5):
            m.add(Brick(1, 1), "Red", at=(1, row, top))
            m.add(Plate(1, 4), "Red", at=(2, row, 7), rot=1)
    with m.step("Roof"):
        m.fill(Plate, "Red", at=(1, 0, 8), size=(5, 6))
        m.fill(Tile, "Red", at=(1, 0, 9), size=(5, 6))
