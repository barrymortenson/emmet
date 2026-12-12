# SPDX-License-Identifier: Apache-2.0
"""Window surround frame: a window set in a wall with a raised surround, tiles hung studs-out on bricks with studs on
the side for a sill below, a lintel above, and jamb blocks up both sides, so the window reads framed and deep, not a
flush hole in the wall.

m.use("window_surround_frame", x, y, z, length=6, wall="Dark Red", trim="White", frame="White",
glass="Trans-Clear", title="Window") builds a wall 1 stud thick and `length` studs long (even, 6 or more) along x from
(x, y), 4 bricks tall from z, facing front (-y), with a 1 x 2 x 2 window (60592 and its glass) at its middle, one
course up. The course under the window and the one over it carry a 1 x 4 tile across the window and a stud beyond
each side (the sill and the lintel); the bricks beside the window carry a 1 x 1 tile each (the jambs), all in `trim`,
standing a plate out from the wall. Returns the z of the wall's top.
"""

from emmet_dsl import Brick

JOB = "window"
FAMILY = "studs out"
SCALE = ("figure",)
STYLE = ("town",)

PROVENANCE = """Emmet's own (session E4), written from general building knowledge: a raised window surround of tiles hung
studs-out around a window, sill, lintel, and jambs, as current modular buildings frame their windows. Not derived from
any model file."""

PARTS = ["60592", "60601", "30414", "87087", "2431", "3070b", "3005", "3004", "3010"]


def _window(m, frame, glass):
    with m.step("Frame"):
        m.add("60592", frame, at=(0, 0, 0), id="frame")
    with m.step("Glass"):
        # The glass's footprint corner from the frame's, in a frame placed at rot 0 (as window_frame places it).
        m.add("60601", glass, at=(0.65, 0.175, 0.875), id="glass")


def build(
    m,
    x,
    y,
    z,
    length=6,
    wall="Dark Red",
    trim="White",
    frame="White",
    glass="Trans-Clear",
    title="Window",
):
    """The four courses, the window, and the surround's tiles; returns the z of the top."""
    if length < 6 or length % 2:
        raise ValueError(
            f"window_surround_frame takes an even length of 6 or more, not {length}"
        )
    o = (length - 2) // 2  # the window's offset along the wall
    unit = m.submodel("window_1x2x2", _window, frame=frame, glass=glass)

    def plain(a, n, zr):
        if n > 0:
            m.row(Brick, wall, at=(x + a, y, zr), length=n, axis="x")

    for r, kind in enumerate(("sill", "window", "window", "lintel")):
        zr = z + 3 * r
        with m.step(f"{title}: course {r + 1}"):
            if kind == "window":
                plain(0, o - 1, zr)
                jambs = [
                    m.add("87087", wall, at=(x + o - 1, y, zr), rot=3),
                    m.add("87087", wall, at=(x + o + 2, y, zr), rot=3),
                ]
                if r == 1:
                    m.place(unit, at=(x + o, y, zr), rot=3)
                plain(o + 3, length - o - 3, zr)
                for j in jambs:
                    m.attach("3070b", trim, onto=j.connector("stud 1"))
            else:
                plain(0, o - 1, zr)
                band = m.add("30414", wall, at=(x + o - 1, y, zr), rot=3)
                plain(o + 3, length - o - 3, zr)
                m.attach("2431", trim, onto=band.connectors(kind="stud", facing="-y"))
    return z + 12


def example(m):
    """A window in a wall 6 long, on a plate."""
    from emmet_dsl import Plate

    with m.step("Ground"):
        m.fill(Plate, "Dark Bluish Gray", at=(0, 0, 0), size=(6, 2))
    m.use("window_surround_frame", x=0, y=1, z=1)
