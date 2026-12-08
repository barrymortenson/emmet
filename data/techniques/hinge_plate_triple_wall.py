# SPDX-License-Identifier: Apache-2.0
"""Hinge plate triple wall: a building corner cut off by an angled wall set along the whole-stud hypotenuse of a 3-4-5
(or 6-8-10) triangle, joined to the two straight walls by 1 x 4 swivel hinge plates.

m.use("hinge_plate_triple_wall", x, y, z, triangle="3-4-5", run=4, rows=3, turn=0, color="Tan", hinge_color="Dark
Bluish Gray", pattern="plain", accent="Dark Tan", top="tiles", title="Angled corner") builds, on a stud floor whose
top is at z, a corner whose two straight walls' inner faces would meet at (x, y). At turn 0 the front wall runs
along +x on y - 1 to y and the side wall along +y on x - 1 to x; turn (0 to 3) turns the whole corner that many
quarter turns counterclockwise about (x, y), so any corner of a building can be cut (turn 1 is a front-right
corner). The corner between them is cut by a diagonal wall. triangle: "3-4-5" cuts it 4 studs along the front wall
and 3 along the side (the diagonal turns 36.9 degrees off the front wall), "4-3-5" 3 and 4, "6-8-10" and "8-6-10"
the same shapes doubled, the diagonal 10 long. Each end of the diagonal is a 1 x 4 swivel hinge plate (2429 and
2430), its pivot on the triangle's corner, one half on the straight wall's footing and the other on the diagonal's,
so the diagonal's studs stay on a clean grid of their own and the footings brace it. The footing is three plates:
the straight walls' plates and, under the diagonal, a patch of tiles it slides on; then the diagonal plate; then the
hinges. `run` (2 to 12) is how far each straight wall runs past its hinge, `rows` (1 to 12) the brick courses on all
three walls, in running bond. pattern: "plain", or "banded" for every other course in `accent`. top: "tiles" caps
every wall smooth, "studs" leaves them open to build on. Returns the z of the walls' top.
"""

from emmet_dsl.core import in_steps

JOB = "angle and brace"
FAMILY = "hinges"
SCALE = ("figure",)
STYLE = ("town", "modern")

PROVENANCE = """Emmet's own (session E10), written from the method described in LEGO Pythagorean triangles: Escaping
the grid and Hidden Math: The Numbers That Make LEGO Work (docs/techniques/sources.json s123, s124). Not derived
from any model file."""

PARTS = [
    "2429",
    "2430",
    "78329",
    "4477",
    "3024",
    "3666",
    "3004",
    "3622",
    "3010",
    "3009",
    "3069b",
    "63864",
    "2431",
    "6636",
    "3070b",
    "3623",
    "3710",
    "3460",
    "3023b",
    "3008",
    "3005",
]

TRIANGLES = {
    "3-4-5": (4, 3, 5),
    "4-3-5": (3, 4, 5),
    "6-8-10": (8, 6, 10),
    "8-6-10": (6, 8, 10),
}
PLATES = {
    1: "3024",
    2: "3023b",
    3: "3623",
    4: "3710",
    5: "78329",
    6: "3666",
    8: "3460",
    10: "4477",
}
BRICKS = {1: "3005", 2: "3004", 3: "3622", 4: "3010", 6: "3009", 8: "3008"}
TILES = {1: "3070b", 2: "3069b", 3: "63864", 4: "2431", 6: "6636"}
COURSES = {
    5: ([2, 3], [3, 2]),
    10: ([4, 4, 2], [2, 4, 4]),
}  # the diagonal's bricks, odd and even courses
CAPS = {5: [2, 3], 10: [4, 6]}
MIDDLE = {5: [1], 10: [6]}  # plates between the two hinge halves on the diagonal


def _ld(v):
    """A DSL direction (x, y) as LDraw's (X, Z)."""
    return v[1], -v[0]


def _put(m, part, color, center, top, along):
    """A plate, tile, or brick whose long side is along LDraw x, its body's middle at `center` (DSL x, y), its top at
    z `top`, turned so its length runs along the DSL direction `along`."""
    ux, uz = _ld(along)
    X, Z = 20 * center[1], -20 * center[0]
    return m.add_raw(
        part,
        color,
        [
            round(X, 4),
            -8.0 * top,
            round(Z, 4),
            round(ux, 6),
            0,
            round(-uz, 6),
            0,
            1,
            0,
            round(uz, 6),
            0,
            round(ux, 6),
        ],
    )


def _half(m, color, pivot, along, side, top):
    """One half of a swivel hinge plate: its pivot at `pivot` (DSL x, y), lying along `along` from it, on the `side`
    of that line. Returns the part used and its Handle (2430 extends along its own +x, 2429 along its -x)."""
    ux, uz = _ld(along)
    wx, wz = _ld(side)
    det = ux * wz - wx * uz
    part = "2430" if det > 0 else "2429"
    if part == "2429":
        ux, uz = -ux, -uz
    h = m.add_raw(
        part,
        color,
        [
            round(20 * pivot[1], 4),
            -8.0 * top,
            round(-20 * pivot[0], 4),
            round(ux, 6),
            0,
            round(wx, 6),
            0,
            1,
            0,
            round(uz, 6),
            0,
            round(wz, 6),
        ],
    )
    return part, h


def _split(n, sizes):
    out = []
    while n:
        k = max(s for s in sizes if s <= n)
        out.append(k)
        n -= k
    return out


def build(
    m,
    x,
    y,
    z,
    triangle="3-4-5",
    run=4,
    rows=3,
    turn=0,
    color="Tan",
    hinge_color="Dark Bluish Gray",
    pattern="plain",
    accent="Dark Tan",
    top="tiles",
    title="Angled corner",
):
    """The footing, the hinges, and the three walls; returns the z of their top."""
    if triangle not in TRIANGLES:
        raise ValueError(
            f"hinge_plate_triple_wall's triangle is one of {', '.join(TRIANGLES)}, not {triangle!r}"
        )
    if not 2 <= run <= 12:
        raise ValueError(f"hinge_plate_triple_wall's run is 2 to 12, not {run}")
    if not 1 <= rows <= 12:
        raise ValueError(f"hinge_plate_triple_wall takes 1 to 12 rows, not {rows}")
    if turn not in (0, 1, 2, 3):
        raise ValueError(
            f"hinge_plate_triple_wall's turn is 0 to 3 quarter turns, not {turn}"
        )
    if pattern not in ("plain", "banded"):
        raise ValueError(
            f"hinge_plate_triple_wall's pattern is 'plain' or 'banded', not {pattern!r}"
        )
    if top not in ("tiles", "studs"):
        raise ValueError(
            f"hinge_plate_triple_wall's top is 'tiles' or 'studs', not {top!r}"
        )
    a, b, h = TRIANGLES[triangle]
    c, s_ = [(1, 0), (0, 1), (-1, 0), (0, -1)][turn]

    # Everything is laid out in the corner's own frame (p along the front wall, q along the side wall, from the
    # corner), then turned `turn` quarter turns about (x, y).
    def vec(p, q):
        return (c * p - s_ * q, s_ * p + c * q)

    def pt(p, q):
        v = vec(p, q)
        return (x + v[0], y + v[1])

    d = (-a / h, b / h)  # along the diagonal, from B to C
    n = (
        -b / h,
        -a / h,
    )  # across it, to the side its plates lie on (toward the cut-off corner)

    def piece(part, tint, p0, q0, along, length, zt):
        """A 1-wide piece from (p0, q0) along `along` (a frame direction), on the side `n_of(along)`."""
        return lambda: _put(
            m,
            part,
            tint,
            pt(p0 + along[0] * length / 2, q0 + along[1] * length / 2),
            zt,
            vec(*along),
        )

    def front(start, sizes, zt, parts, tint):
        acts, k = [], start
        for n_ in sizes:
            acts.append((1, piece(parts[n_], tint, a + k, -0.5, (1, 0), n_, zt)))
            k += n_
        return acts

    def side(start, sizes, zt, parts, tint):
        acts, k = [], start
        for n_ in sizes:
            acts.append((1, piece(parts[n_], tint, -0.5, b + k, (0, 1), n_, zt)))
            k += n_
        return acts

    def diag(start, sizes, zt, parts, tint):
        acts, k = [], start
        for n_ in sizes:
            acts.append(
                (
                    1,
                    piece(
                        parts[n_],
                        tint,
                        a + k * d[0] + 0.5 * n[0],
                        k * d[1] + 0.5 * n[1],
                        d,
                        n_,
                        zt,
                    ),
                )
            )
            k += n_
        return acts

    plates = _split(run, (1, 2, 3, 4, 6, 8))
    # Footing: the straight walls' plates, and tiles where the diagonal will slide.
    in_steps(
        m,
        f"{title}: footing",
        front(0, plates, z + 1, PLATES, color) + side(0, plates, z + 1, PLATES, color),
    )
    tiles = []
    for j in range(b + 1):
        k = -1
        for n_ in _split(a + 1, (1, 2, 3, 4, 6)):
            tiles.append((1, piece(TILES[n_], color, k, j - 0.5, (1, 0), n_, z + 1)))
            k += n_
    in_steps(m, f"{title}: floor under the diagonal", tiles)
    in_steps(
        m,
        f"{title}: footing, second plate and the diagonal",
        front(0, plates, z + 2, PLATES, color)
        + side(0, plates, z + 2, PLATES, color)
        + diag(0, [h], z + 2, PLATES, color),
    )

    # The hinges: at B, one half on the front wall's footing (along +p, on -q) and one on the diagonal; at C, one on
    # the side wall's (along +q, on -p) and one on the diagonal.
    def hinge(pivot, leg_along, leg_side, diag_along):
        a_part, ha = _half(
            m, hinge_color, pt(*pivot), vec(*leg_along), vec(*leg_side), z + 3
        )
        b_part, hb = _half(m, hinge_color, pt(*pivot), vec(*diag_along), vec(*n), z + 3)
        if {a_part, b_part} != {"2429", "2430"}:
            raise ValueError(
                "hinge_plate_triple_wall: the two halves of a hinge came out the same"
            )
        # The two halves of one swivel hinge, on one pivot: the collision rule reads such a pair as overlapping when
        # the base half (2429) is the one turned off the grid at these angles, though the same pair passes the other
        # way round.
        m.allow(
            "collision",
            [ha, hb],
            "the two halves of one swivel hinge plate, joined on its pivot",
        )

    with m.step(f"{title}: hinges"):
        hinge((a, 0), (1, 0), (0, -1), d)
        hinge((0, b), (0, 1), (-1, 0), (-d[0], -d[1]))
    rest = _split(run - 2, (1, 2, 3, 4, 6, 8)) if run > 2 else []
    in_steps(
        m,
        f"{title}: plates between the hinges",
        front(2, rest, z + 3, PLATES, color)
        + side(2, rest, z + 3, PLATES, color)
        + diag(2, MIDDLE[h], z + 3, PLATES, color),
    )

    # The courses, in running bond: each straight wall starts with a 1 x 3 or a 1 x 2 brick in turn.
    zc = z + 3
    for r in range(rows):
        tint = accent if pattern == "banded" and r % 2 else color
        first = 2 if r % 2 else 3
        sizes = (
            ([first] + _split(run - first, (1, 2, 3, 4, 6, 8)))
            if run > first
            else _split(run, (1, 2, 3))
        )
        in_steps(
            m,
            f"{title}, course {r + 1}",
            front(0, sizes, zc + 3, BRICKS, tint)
            + side(0, sizes, zc + 3, BRICKS, tint)
            + diag(0, COURSES[h][r % 2], zc + 3, BRICKS, tint),
        )
        zc += 3
    if top == "tiles":
        caps = _split(run, (1, 2, 3, 4, 6))
        in_steps(
            m,
            f"{title}: top tiles",
            front(0, caps, zc + 1, TILES, color)
            + side(0, caps, zc + 1, TILES, color)
            + diag(0, CAPS[h], zc + 1, TILES, color),
        )
        return zc + 1
    return zc


def example(m):
    """A cut-off corner on a 3-4-5 triangle, three courses tall, on a plate."""
    with m.step("Floor"):
        m.add("3958", "Dark Bluish Gray", at=(0, 0, 0))
        m.add("3958", "Dark Bluish Gray", at=(6, 0, 0))
        m.add("3958", "Dark Bluish Gray", at=(0, 6, 0))
        m.add("3958", "Dark Bluish Gray", at=(6, 6, 0))
    m.use(
        "hinge_plate_triple_wall",
        x=11,
        y=1,
        z=1,
        triangle="3-4-5",
        run=6,
        rows=3,
        turn=1,
    )
