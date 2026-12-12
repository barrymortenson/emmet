# SPDX-License-Identifier: Apache-2.0
"""Clip and tile headlights: a car's small inset or slit headlights along the top of its nose, trans-clear horizontal
clips poking forward as lenses, or round-ended plates whose ends are capped with clear half-round tiles.

m.use("clip_and_tile_headlights", x, y, z, width=6, lights="clip", color="Red", lens="Trans-Clear",
grille="Dark Bluish Gray", title="Nose") builds a car's front 2 studs (x to x + 2, its front to -x) across `width`
studs (4 or 6, y to y + width) on chassis studs at z: a 2 x `width` plate, and on its front row the lights and a
grille between them, with tiles behind. `lights` is the style: "clip" (a trans-clear plate with a horizontal clip at
each front corner, its clip standing a little past the nose like a small lens, grille tiles between), or "half_round"
(6 wide only: a 1 x 3 plate with round ends at each corner, in `color`, carrying a 1 x 2 half-round tile in `lens` on
its outer two studs so the lamp's round end follows the plate's, and a grille tile on its inner stud). Returns the z of
the front's top, where the hood's tiles go behind it.
"""

from emmet_dsl import Plate, Tile

JOB = "vehicle front"
FAMILY = "tiles"
SCALE = ("figure",)
STYLE = ("modern",)

PROVENANCE = """Emmet's own (session E10), written from the method described in LEGO Speed Champions 77237 Dodge
Challenger SRT Hellcat, 76916 Porsche 963, and the 2019 Speed Champions sets (docs/techniques/sources.json s109, s110,
s114). Not derived from any model file."""

PARTS = ["61252", "77850", "1748", "2412b", "3070b", "3795", "3020", "2431", "3069b"]

LIGHTS = ("clip", "half_round")
SPIN = 2  # the turn on its stud that points a 1 x 1 plate's clip to the front, -x


def build(
    m,
    x,
    y,
    z,
    width=6,
    lights="clip",
    color="Red",
    lens="Trans-Clear",
    grille="Dark Bluish Gray",
    title="Nose",
):
    """The plate, the lights and grille on its front row, and tiles behind; returns the z of the top."""
    if width not in (4, 6):
        raise ValueError(
            f"clip_and_tile_headlights takes a width of 4 or 6, not {width}"
        )
    if lights not in LIGHTS:
        raise ValueError(
            f"clip_and_tile_headlights' lights are 'clip' or 'half_round', not {lights!r}"
        )
    if lights == "half_round" and width != 6:
        raise ValueError(
            "clip_and_tile_headlights' half_round lights need a width of 6 (two 1 x 3 plates)"
        )
    with m.step(f"{title}: plate"):
        base = m.add(Plate(2, width), color, at=(x, y, z))
    front = sorted(
        (c for c in base.connectors(kind="stud", facing="+z") if c.at[0] < x + 1),
        key=lambda c: c.at[1],
    )
    with m.step(f"{title}: lights"):
        if lights == "clip":
            for s in (front[0], front[-1]):
                m.attach("61252", lens, onto=s, spin=SPIN)
        else:
            frames = [m.add("77850", color, at=(x, ly, z + 1)) for ly in (y, y + 3)]
    with m.step(f"{title}: lenses and grille"):
        if lights == "clip":
            for gy in range(y + 1, y + width - 1, 2):
                m.add("2412b", grille, at=(x, gy, z + 1))
        else:
            for f, outer in zip(frames, (0, 2)):
                studs = sorted(
                    f.connectors(kind="stud", facing="+z"), key=lambda s: s.at[1]
                )
                inner = 2 - outer
                pair = studs[:2] if outer == 0 else studs[1:]
                # The half-round tile's round end runs to +y at rot 0 (its stud 2); turn it so it meets the corner.
                m.attach("1748", lens, onto=pair if outer == 2 else pair[::-1])
                m.attach("3070b", grille, onto=studs[inner])
        m.fill(Tile, color, at=(x + 1, y, z + 1), size=(1, width))
    return z + 2


def example(m):
    """The nose of a 6-wide car with clip headlights, on its chassis plate."""
    with m.step("Chassis"):
        m.add(Plate(4, 6), "Black", at=(0, 0, 0), rot=1)
    m.use("clip_and_tile_headlights", x=0, y=0, z=1, width=6, lights="clip")
