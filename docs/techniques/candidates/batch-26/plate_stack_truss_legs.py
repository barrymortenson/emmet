# SPDX-License-Identifier: Apache-2.0
"""Plate stack truss legs: an open tower tier on four corner legs of stacked plates, its front and back faces braced by
a zigzag of clipped struts, each a 3-4-5 triangle on the grid, between 8 x 8 plates top and bottom.

m.use("plate_stack_truss_legs", x, y, z, bays=2, legs="plates", color="Dark Bluish Gray", strut="Light Bluish Gray",
deck="Dark Bluish Gray", title="Truss tier") builds an 8 x 8 tier with its corner at (x, y), on studs at z: a Plate
8 x 8 (41539), four legs 2 x 2 at its corners, and another Plate 8 x 8 on top. Each leg is a 2 x 2 plate, then
`bays` + 1 handle layers 10 plates apart, each two plates 1 x 2 with handles on opposite ends (18649) side by side
across the leg, their handles half a stud past its sides; between them 9 plates, as 2 x 2 plates (legs "plates") or
three 2 x 2 bricks (legs "bricks"). The legs of a face are 4 studs apart, so a handle on one and the next handle up
on the other are 3 studs across and 10 plates up: a strut of two bar holders with clips (11090) and a bar 3L (87994)
spans them exactly, 100 LDU. On each face the struts zigzag, one a bay, the first on the legs' outer row and the
next on their inner row, so no handle holds two. bays is 1 to 4. then a 2 x 2 plate under the top. Returns the z of
the top plate's top.
"""

import math

from emmet_dsl.core import in_steps

JOB = "strength"
FAMILY = "bars and clips"
SCALE = ("figure",)
STYLE = ("town", "modern")

PROVENANCE = """Emmet's own (session E10), written from the method described in LEGO Icons review: 10307 Eiffel
Tower (docs/techniques/sources.json s127). Not derived from any model file."""

PARTS = ["41539", "18649", "3022", "3003", "11090", "87994"]


def _cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def _raw(origin, ydir, zdir):
    """An LDraw line's 12 numbers: the part's origin, its local Y along `ydir`, its local Z along `zdir`."""
    xdir = _cross(ydir, zdir)
    rows = [(xdir[i], ydir[i], zdir[i]) for i in range(3)]
    return [round(v, 4) for v in origin] + [round(v, 6) for row in rows for v in row]


def _strut(m, a, b, color):
    """A holder with a clip on the handle through `a`, a bar, and a holder on the handle through `b` (DSL points)."""
    pa, pb = (20 * a[1], -8 * a[2], -20 * a[0]), (20 * b[1], -8 * b[2], -20 * b[0])
    d = [pb[i] - pa[i] for i in range(3)]
    length = math.sqrt(sum(v * v for v in d))
    u = [v / length for v in d]
    across = (1, 0, 0)  # the handles run along DSL y, LDraw's X
    m.add_raw("11090", color, _raw(pa, u, across))
    m.add_raw("87994", color, _raw([pa[i] + 20 * u[i] for i in range(3)], u, across))
    m.add_raw("11090", color, _raw(pb, [-v for v in u], [-v for v in across]))


def build(
    m,
    x,
    y,
    z,
    bays=2,
    legs="plates",
    color="Dark Bluish Gray",
    strut="Light Bluish Gray",
    deck="Dark Bluish Gray",
    title="Truss tier",
):
    """The bottom plate, the legs a bay at a time with their struts, and the top plate; returns the z of its top."""
    if not 1 <= bays <= 4:
        raise ValueError(f"plate_stack_truss_legs takes 1 to 4 bays, not {bays}")
    if legs not in ("plates", "bricks"):
        raise ValueError(
            f"plate_stack_truss_legs' legs is 'plates' or 'bricks', not {legs!r}"
        )
    corners = [(x, y), (x + 6, y), (x, y + 6), (x + 6, y + 6)]
    with m.step(f"{title}: bottom plate"):
        m.add("41539", deck, at=(x, y, z))

    def handles(zl):
        acts = []
        for lx, ly in corners:
            for row in (ly, ly + 1):
                acts.append(
                    (
                        1,
                        lambda lx=lx, row=row: m.add(
                            "18649", color, at=(lx - 0.8, row, zl), rot=1
                        ),
                    )
                )
        in_steps(m, f"{title}: handle plates", acts)

    def filler(zl):
        acts = []
        for lx, ly in corners:
            if legs == "bricks":
                acts += [
                    (
                        1,
                        lambda lx=lx, ly=ly, k=k: m.add(
                            "3003", color, at=(lx, ly, zl + 3 * k)
                        ),
                    )
                    for k in range(3)
                ]
            else:
                acts += [
                    (
                        1,
                        lambda lx=lx, ly=ly, k=k: m.add(
                            "3022", color, at=(lx, ly, zl + k)
                        ),
                    )
                    for k in range(9)
                ]
        in_steps(m, f"{title}: legs", acts)

    # A 2 x 2 plate under each leg first, so the lowest clips clear the bottom plate.
    with m.step(f"{title}: feet"):
        for lx, ly in corners:
            m.add("3022", color, at=(lx, ly, z + 1))
    zl = z + 2
    handles(zl)
    for k in range(bays):
        filler(zl + 1)
        handles(zl + 10)
        # The front face's struts on rows y (outer) and y + 1 (inner) in turn; the back face's on y + 7 and y + 6.
        lo, hi = (x + 2.5, x + 5.5) if k % 2 == 0 else (x + 5.5, x + 2.5)
        with m.step(f"{title}: struts, bay {k + 1}"):
            for row in (y + 0.5, y + 7.5) if k % 2 == 0 else (y + 1.5, y + 6.5):
                _strut(m, (lo, row, zl + 0.75), (hi, row, zl + 10.75), strut)
        zl += 10
    with m.step(f"{title}: top plate"):
        for lx, ly in corners:
            m.add("3022", color, at=(lx, ly, zl + 1))
        m.add("41539", deck, at=(x, y, zl + 2))
    return zl + 3


def example(m):
    """A truss tier two bays tall."""
    m.use("plate_stack_truss_legs", x=0, y=0, z=0, bays=2)
