# SPDX-License-Identifier: Apache-2.0
"""Hinge polygon plate ring: a faceted drum, nose, or tank of 4-stud facets, its outline set by a ring of 1 x 4 swivel
hinge plates, one at each corner, and made one piece by a ring of 1 x 3 plates laid over the facets, each tying the
two hinge halves that meet in the middle of its facet.

m.use("hinge_polygon_plate_ring", x, y, z, sides=6, rows=2, color="Light Bluish Gray", band="Dark Bluish Gray",
top="tiles", title="Drum") builds a hollow polygon of `sides` (6, 9, 12, or 18) facets centered on (x, y), on a
smooth floor whose top is at z (it is off the stud grid). At each corner a 1 x 4 hinge plate (2429 and 2430) turns
by 360/sides degrees, its pivot on the polygon's inside line, one half on the facet before and one on the facet
after, so each facet is the halves of two hinges end to end, 4 studs long; the facets lie outside the line, so the
polygon is 4 / (2 sin(180/sides)) studs to each pivot (8 across for 6 sides, 15.5 for 12). Over them, in `band`, a
ring of 1 x 3 plates, one a facet across the joint of its two halves, with a 1 x 1 plate on the facet's first stud:
without it each facet is two loose halves and the polygon folds anywhere; with it every facet is one stiff piece and
only the corners turn. Then `rows` (1 to 8) courses of 1 x 4 bricks, one a facet. top: "tiles" caps each facet with
a 1 x 4 tile, "crenels" puts a 1 x 2 brick and tile at the middle of every other facet, "studs" leaves the courses
open. Returns the z of the walls' top (under the crenels).
"""

import math

from emmet_dsl.core import in_steps

JOB = "angle and brace"
FAMILY = "hinges"
SCALE = ("figure", "any")
STYLE = ("space", "fantasy", "medieval")

PROVENANCE = """Emmet's own (session E10), written from the method described in Inside the The Ark: Adding Movement
and Stability to a LEGO Spaceship (docs/techniques/sources.json s129). Not derived from any model file."""

PARTS = ["2429", "2430", "3623", "3024", "3010", "2431", "3004", "3069b"]

FACET = 80.0  # LDU: a facet, two hinge halves end to end


def build(
    m,
    x,
    y,
    z,
    sides=6,
    rows=2,
    color="Light Bluish Gray",
    band="Dark Bluish Gray",
    top="tiles",
    title="Drum",
):
    """The hinge ring, the plate ring, the courses, and the top; returns the z of the walls' top."""
    if sides not in (6, 9, 12, 18):
        raise ValueError(
            f"hinge_polygon_plate_ring's sides is 6, 9, 12, or 18, not {sides}"
        )
    if not 1 <= rows <= 8:
        raise ValueError(f"hinge_polygon_plate_ring takes 1 to 8 rows, not {rows}")
    if top not in ("tiles", "crenels", "studs"):
        raise ValueError(
            f"hinge_polygon_plate_ring's top is 'tiles', 'crenels', or 'studs', not {top!r}"
        )
    radius = FACET / 2 / math.sin(math.pi / sides)
    cx, cz = 20.0 * y, -20.0 * x  # the center in LDraw's x and z

    def vertex(i):
        a = 2 * math.pi * (i % sides) / sides
        return cx + radius * math.sin(a), cz + radius * math.cos(a)

    def facet(i):
        """Facet i's start, its direction along, and its outward normal (LDraw x, z)."""
        (x0, z0), (x1, z1) = vertex(i), vertex(i + 1)
        tx, tz = (x1 - x0) / FACET, (z1 - z0) / FACET
        return (x0, z0), (tx, tz), (-tz, tx)

    def place(part, tint, origin, t, n, top_z):
        ox, oz = origin
        r = [round(v, 6) for v in (t[0], 0, n[0], 0, 1, 0, t[1], 0, n[1])]
        return m.add_raw(part, tint, [round(ox, 4), -8.0 * top_z, round(oz, 4), *r])

    def on_facet(i, part, tint, along, zt):
        """A 1-wide part centered `along` LDU down facet i, on its stud row, its top at zt."""
        (sx, sz), t, n = facet(i)
        place(
            part,
            tint,
            (sx + along * t[0] + 10 * n[0], sz + along * t[1] + 10 * n[1]),
            t,
            n,
            zt,
        )

    # The hinges: at corner k, the base half back along facet k - 1 and the top half on along facet k.
    acts = []
    for k in range(sides):

        def hinge(k=k):
            (_, t0, n0), (s1, t1, n1) = facet(k - 1), facet(k)
            place("2429", band, s1, t0, n0, z + 1)
            place("2430", band, s1, t1, n1, z + 1)

        acts.append((2, hinge))
    in_steps(m, f"{title}: hinge ring", acts)
    acts = []
    for i in range(sides):
        acts.append((1, lambda i=i: on_facet(i, "3623", band, 50, z + 2)))
        acts.append((1, lambda i=i: on_facet(i, "3024", band, 10, z + 2)))
    in_steps(m, f"{title}: locking ring", acts)
    zc = z + 2
    for r in range(rows):
        in_steps(
            m,
            f"{title}, course {r + 1}",
            [
                (1, lambda i=i, zc=zc: on_facet(i, "3010", color, 40, zc + 3))
                for i in range(sides)
            ],
        )
        zc += 3
    if top == "tiles":
        in_steps(
            m,
            f"{title}: top tiles",
            [
                (1, lambda i=i: on_facet(i, "2431", color, 40, zc + 1))
                for i in range(sides)
            ],
        )
    elif top == "crenels":
        in_steps(
            m,
            f"{title}: merlons",
            [
                (
                    2,
                    lambda i=i: (
                        on_facet(i, "3004", color, 40, zc + 3),
                        on_facet(i, "3069b", color, 40, zc + 4),
                    ),
                )
                for i in range(0, sides, 2)
            ],
        )
    return zc


def example(m):
    """A six-sided drum two courses tall."""
    m.use("hinge_polygon_plate_ring", x=6, y=6, z=0, sides=6, rows=2)
