# SPDX-License-Identifier: Apache-2.0
"""Hinge polygon tower: a big round tower wall of 28 flat facets, set out by a ring of fourteen 1 x 4 hinge plates
each bent about 12.9 degrees, with 1 x 2 bricks standing on every facet.

m.use("hinge_polygon_tower", x, y, z, rows=3, ring_every=3, color="Light Bluish Gray", ring="Dark Bluish Gray",
top="crenels", title="Tower") stands a hollow round tower centered on (x, y), its lowest ring of hinge plates at
height z on a smooth (tiled) floor, since its facets are off the stud grid. A
ring is two layers of fourteen 1 x 4 hinge plates (2429 and 2430, the plate's two halves on their swivel), each turned
360/28 degrees at its swivel, so their 28 halves make a closed polygon 18 studs across inside; the second layer is
set one facet round from the first, so each of its swivels bridges a joint of the layer below and the ring can't
spread. A course of 28 bricks 1 x 2 stands on the facets, one a facet, `rows` courses in all, with another ring
after every `ring_every` courses to tie the facets again (they're the tower's string courses, in `ring`). top:
"flat" a 1 x 2 tile on every facet, "studs" leaves the last course open to build on, "crenels" a brick and a tile on
every other facet, the gaps between them the crenels. rows is 1 to 24, ring_every 1 to rows. Returns the z of the
top of the wall (under the crenels).
"""

import math

JOB = "tower"
FAMILY = "hinges"
SCALE = ("figure",)
STYLE = ("medieval", "fantasy", "town")

PROVENANCE = """Emmet's own (session E10), written from the method described in Squaring the Circle: Building Round
Shapes Using LEGO (docs/techniques/sources.json s039). Not derived from any model file."""

PARTS = ["2429", "2430", "3004", "3069b"]

FACETS = 28
HALF = 40.0  # LDU: one half of a 1 x 4 hinge plate, a facet
RADIUS = (
    HALF / 2 / math.sin(math.pi / FACETS)
)  # LDU from the center to each swivel, on the polygon's inside


def build(
    m,
    x,
    y,
    z,
    rows=3,
    ring_every=3,
    color="Light Bluish Gray",
    ring="Dark Bluish Gray",
    top="crenels",
    title="Tower",
):
    """The rings and the courses; returns the z of the wall's top."""
    if not 1 <= rows <= 24:
        raise ValueError(f"hinge_polygon_tower takes 1 to 24 rows, not {rows}")
    if not 1 <= ring_every <= rows:
        raise ValueError(
            f"hinge_polygon_tower's ring_every is 1 to rows ({rows}), not {ring_every}"
        )
    if top not in ("flat", "studs", "crenels"):
        raise ValueError(
            f"hinge_polygon_tower's top is 'flat', 'studs', or 'crenels', not {top!r}"
        )
    cx, cz = 20.0 * y, -20.0 * x  # the center in LDraw's x and z

    def vertex(i):
        a = 2 * math.pi * (i % FACETS) / FACETS
        return cx + RADIUS * math.sin(a), cz + RADIUS * math.cos(a)

    def facet(i):
        """Facet i's start, its direction along, and its outward normal (LDraw x, z)."""
        (x0, z0), (x1, z1) = vertex(i), vertex(i + 1)
        tx, tz = (x1 - x0) / HALF, (z1 - z0) / HALF
        return (x0, z0), (tx, tz), (-tz, tx)

    def place(part, tint, origin, t, n, top_z, id=None):
        ox, oz = origin
        r = [round(v, 6) for v in (t[0], 0, n[0], 0, 1, 0, t[1], 0, n[1])]
        return m.add_raw(
            part, tint, [round(ox, 6), -8.0 * top_z, round(oz, 6), *r], id=id
        )

    def hinge_layer(zl, shift, label):
        # Plate j's swivel is at vertex 2j + 1 + shift: its base half on the facet before, its top half on the next.
        for j0 in range(0, FACETS // 2, 4):
            with m.step(f"{title}, {label} ({j0 // 4 + 1} of 4)"):
                for j in range(j0, min(j0 + 4, FACETS // 2)):
                    k = 2 * j + shift
                    (s0, t0, n0), (s1, t1, n1) = facet(k), facet(k + 1)
                    pivot = vertex(k + 1)
                    place("2429", ring, pivot, t0, n0, zl + 1)
                    place("2430", ring, pivot, t1, n1, zl + 1)

    def on_facets(part, tint, zt, h, which, label):
        """A part h plates tall centered on each facet in `which`, its top at zt + h."""
        which = list(which)
        for c0 in range(0, len(which), 8):
            n = math.ceil(len(which) / 8)
            with m.step(
                f"{title}, {label}" + (f" ({c0 // 8 + 1} of {n})" if n > 1 else "")
            ):
                for i in which[c0 : c0 + 8]:
                    (sx, sz), t, n = facet(i)
                    center = (sx + 20 * t[0] + 10 * n[0], sz + 20 * t[1] + 10 * n[1])
                    place(part, tint, center, t, n, zt + h)

    zc = z
    rings = 0
    for r in range(rows):
        if r % ring_every == 0:
            rings += 1
            hinge_layer(zc, 0, f"ring {rings}, first layer")
            hinge_layer(zc + 1, 1, f"ring {rings}, second layer")
            zc += 2
        on_facets("3004", color, zc, 3, range(FACETS), f"course {r + 1}")
        zc += 3
    if top == "flat":
        on_facets("3069b", color, zc, 1, range(FACETS), "top tiles")
    elif top == "crenels":
        on_facets("3004", color, zc, 3, range(0, FACETS, 2), "merlons")
        on_facets("3069b", color, zc + 3, 1, range(0, FACETS, 2), "merlon tiles")
    return zc


def example(m):
    """A tower three courses tall on its rings."""
    m.use("hinge_polygon_tower", x=10, y=10, z=0, rows=3)
