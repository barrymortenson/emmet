# SPDX-License-Identifier: Apache-2.0
"""Roof rack with cargo: two black crossbars standing on short legs over a smooth roof, carrying a surfboard laid along
them or a ladder clipped to the front bar.

m.use("roof_rack_cargo", x, y, z, width=6, cargo="board", color="Black", cargo_color=None, title="Roof rack")
stands two crossbars `width` studs across (along y from y) on round 1 x 1 legs on roof studs at z, at x and x + 3,
and on them `cargo`: "board" a surfboard laid along the car on the bars' middle studs, "ladder" a ladder clipped by its
end to a handle plate on the front bar and lying back along the roof, or None. `cargo_color` defaults to Orange for
the board and Light Gray for the ladder (a color each is made in). `width` is 4 or 6. Returns the z of the bars' top.
"""

JOB = "vehicle roof"
FAMILY = "bars and clips"
SCALE = ("figure",)
STYLE = ("modern",)

PROVENANCE = """Emmet's own (session E4), written from general building knowledge: the roof racks of current City vans
and campers, a pair of crossbars on short legs with a board or a ladder on them (sets 60283 and 60454 show the look).
Not derived from any model file."""

PARTS = ["6141", "3710", "3666", "90397", "48336", "6020"]


def build(
    m,
    x,
    y,
    z,
    width=6,
    cargo="board",
    color="Black",
    cargo_color=None,
    title="Roof rack",
):
    """The legs, the crossbars, and the cargo; returns the z of the bars' top."""
    if width not in (4, 6) or cargo not in ("board", "ladder", None):
        raise ValueError(
            f"roof_rack_cargo takes a width of 4 or 6 and cargo 'board', 'ladder', or None, not {width}, {cargo!r}"
        )
    if cargo_color is None:
        cargo_color = "Light Gray" if cargo == "ladder" else "Orange"
    bars = []
    with m.step(f"{title}: legs and bars"):
        for a in (x, x + 3):
            for side in (y, y + width - 1):
                m.add("6141", color, at=(a, side, z))
            bars.append(
                m.add("3710" if width == 4 else "3666", color, at=(a, y, z + 1))
            )
    mid = y + width // 2 - 1
    if cargo == "board":
        with m.step(f"{title}: surfboard"):
            front = min(
                bars[0].connectors(kind="stud"),
                key=lambda s: abs(s.at[1] - (mid + 0.5)),
            )
            back = min(
                bars[1].connectors(kind="stud"),
                key=lambda s: abs(s.at[1] - (mid + 0.5)),
            )
            m.attach("90397", cargo_color, onto=[front, back])
    elif cargo == "ladder":
        with m.step(f"{title}: ladder"):
            studs = [
                s for s in bars[0].connectors(kind="stud") if mid <= s.at[1] <= mid + 2
            ]
            holder = m.attach("48336", color, onto=studs, spin=0)
            m.attach("6020", cargo_color, onto=holder.connector("bar 1"), spin=0)
    return z + 2


def example(m):
    """A surfboard on a rack across a 6-wide roof."""
    from emmet_dsl import Plate

    with m.step("Roof"):
        m.fill(Plate, "White", at=(0, 0, 0), size=(6, 6))
    # The roof tiled smooth around the rack's four legs.
    for half in (range(3), range(3, 6)):
        with m.step("Roof tiles"):
            for a in half:
                for b in (1, 3) if a in (1, 4) else (0, 2, 4):
                    m.add("3069b", "White", at=(a, b, 1))
    m.use("roof_rack_cargo", x=1, y=0, z=1)
