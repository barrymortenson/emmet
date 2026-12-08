# SPDX-License-Identifier: Apache-2.0
"""Bumper subassembly: a vehicle's front bumper built flat on its own, a plate faced with tiles and a license plate,
then stood up on brackets at the chassis's front edge.

m.use("bumper_subassembly", x, y, z, width=6, color="Black", plate="White", title="Bumper") puts 1 x 2 - 1 x 2 brackets
along the chassis's front row (x, from y to y + width) on its studs at z, their upright faces to the front (-x), and
mounts on their side studs a bumper built as a submodel: a 1 x `width` plate with tiles in `color` and a 1 x 2 license
plate in `plate` in the middle. `width` is 4 or 6. Returns the z of the bracket plates' top, where the grille and lights
course goes.
"""

JOB = "vehicle front"
FAMILY = "tiles"
SCALE = ("figure",)
STYLE = ("any",)

PROVENANCE = """Emmet's own (session E4), written from general building knowledge: current City cars build the bumper as a
small separate unit and stand it on brackets at the chassis's end, so its face is smooth tiles (sets 60312 and 60439
show the look). Not derived from any model file."""

# The view its render is taken from (scripts/render-techniques); iso shows a vehicle from behind.
VIEW = "left"

PARTS = ["99780", "3710", "3666", "3069b", "3070b"]


def build(m, x, y, z, width=6, color="Black", plate="White", title="Bumper"):
    """The brackets and the bumper on them; returns the z of the bracket plates' top."""
    if width not in (4, 6):
        raise ValueError(f"bumper_subassembly takes a width of 4 or 6, not {width}")
    with m.step(f"{title}: brackets"):
        # Turned to face the front, the bracket's upright is 0.2 stud ahead of its plate.
        brackets = [
            m.add("99780", color, at=(x - 0.2, y + b, z), rot=2)
            for b in range(0, width, 2)
        ]
    studs = sorted(
        (s for b in brackets for s in b.connectors(kind="stud", facing="-x")),
        key=lambda s: s.at[1],
    )

    def bumper(s):
        s.add("3710" if width == 4 else "3666", color, at=(0, 0, 0), id="plate")
        if width == 4:
            s.add("3070b", color, at=(0, 0, 1), id="left")
            s.add("3069b", plate, at=(0, 1, 1), id="license")
            s.add("3070b", color, at=(0, 3, 1), id="right")
        else:
            s.add("3069b", color, at=(0, 0, 1), id="left")
            s.add("3069b", plate, at=(0, 2, 1), id="license")
            s.add("3069b", color, at=(0, 4, 1), id="right")

    with m.step(title):
        m.mount(
            m.submodel("bumper", bumper),
            onto=studs[:2],
            using=["plate:anti-stud 1", "plate:anti-stud 2"],
        )
    return z + 1


def example(m):
    """A 6-wide bumper on the front of a chassis plate."""
    from emmet_dsl import Plate

    with m.step("Chassis"):
        m.fill(Plate, "Black", at=(0, 0, 0), size=(4, 6))
    m.use("bumper_subassembly", x=0, y=0, z=1)
