# SPDX-License-Identifier: Apache-2.0
"""Rectangle trick diagonal: a wall that jogs back (or forward) through an angled section with no hinges, its diagonal
footing plate gripped at each end by a stud of the straight walls' footings, set on a 3-4-5 triangle so both ends
land on the grid.

m.use("rectangle_trick_diagonal", x, y, z, triangle="3-4-5", run=6, jog="back", axis="x", rows=3, color="White",
pattern="plain", accent="Light Bluish Gray", top="tiles", title="Jogged wall") builds, on a stud floor whose top is
at z, a 1-stud wall that runs `run` studs along `axis` from (x, y), turns through a diagonal, and runs `run` studs
more on a line 3 studs further back (+y for axis "x", +x for axis "y"; jog "front" goes the other way). triangle:
"3-4-5" gives a diagonal footing plate 1 x 6 whose end anti-studs are 5 studs apart, 4 along and 3 across, "6-8-10"
a 1 x 12 whose first and eleventh are 10 apart, 8 along and 6 across. Each end anti-stud sits on a 1 x 1 plate in
the straight wall's footing: with the tiles beside it, the small rectangle (tile, plate, tile) that lets a stud meet
the diagonal's anti-stud exactly, so the diagonal is gripped at two points and needs no hinge. Every other cell the
diagonal crosses is tiled, so it lies flat. Over the footing, a second plate layer and `rows` (1 to 12) courses of
bricks on all three sections, in running bond; the straight walls stop where the diagonal's footprint begins.
pattern: "plain", or "banded" for every other course in `accent`. top: "tiles" caps the walls smooth, "studs" leaves
them open. run is 4 to 12. Returns the z of the walls' top.
"""

from emmet_dsl.core import in_steps

JOB = "angle and brace"
FAMILY = "tiles"
SCALE = ("figure",)
STYLE = ("town", "modern")

PROVENANCE = """Emmet's own (session E10), written from the method described in LEGO Pythagorean triangles: Escaping
the grid (docs/techniques/sources.json s123). Not derived from any model file."""

PARTS = [
    "3024",
    "3070b",
    "3069b",
    "63864",
    "2431",
    "6636",
    "3023b",
    "3623",
    "3710",
    "3666",
    "3460",
    "60479",
    "3005",
    "3004",
    "3622",
    "3010",
    "3009",
    "3008",
    "4162",
]

TRIANGLES = {
    "3-4-5": (4, 3, 5, 6),
    "6-8-10": (8, 6, 10, 12),
}  # along, across, the span, the diagonal plate
PLATES = {
    1: "3024",
    2: "3023b",
    3: "3623",
    4: "3710",
    6: "3666",
    8: "3460",
    12: "60479",
}
BRICKS = {1: "3005", 2: "3004", 3: "3622", 4: "3010", 6: "3009", 8: "3008"}
TILES = {1: "3070b", 2: "3069b", 3: "63864", 4: "2431", 6: "6636", 8: "4162"}
COURSES = {6: ([4, 2], [2, 4]), 12: ([6, 6], [4, 8])}


def _split(n, sizes=(1, 2, 3, 4, 6, 8)):
    out = []
    while n > 0:
        k = max(s for s in sizes if s <= n)
        out.append(k)
        n -= k
    return out


def _cell_hits(cx, cy, corners, axes):
    """Whether the unit cell with its corner at (cx, cy) overlaps the convex polygon `corners` by more than a hair."""
    cell = [(cx, cy), (cx + 1, cy), (cx + 1, cy + 1), (cx, cy + 1)]
    for ax in axes + [(1, 0), (0, 1)]:
        a = [p[0] * ax[0] + p[1] * ax[1] for p in cell]
        b = [p[0] * ax[0] + p[1] * ax[1] for p in corners]
        if min(a) >= max(b) - 0.02 or min(b) >= max(a) - 0.02:
            return False
    return True


def build(
    m,
    x,
    y,
    z,
    triangle="3-4-5",
    run=6,
    jog="back",
    axis="x",
    rows=3,
    color="White",
    pattern="plain",
    accent="Light Bluish Gray",
    top="tiles",
    title="Jogged wall",
):
    """The footing, the diagonal, and the courses; returns the z of the walls' top."""
    if triangle not in TRIANGLES:
        raise ValueError(
            f"rectangle_trick_diagonal's triangle is '3-4-5' or '6-8-10', not {triangle!r}"
        )
    if not 4 <= run <= 12:
        raise ValueError(f"rectangle_trick_diagonal's run is 4 to 12, not {run}")
    if jog not in ("back", "front") or axis not in ("x", "y"):
        raise ValueError(
            f"rectangle_trick_diagonal's jog is 'back' or 'front' and axis 'x' or 'y', not {jog!r}, {axis!r}"
        )
    if not 1 <= rows <= 12:
        raise ValueError(f"rectangle_trick_diagonal takes 1 to 12 rows, not {rows}")
    if pattern not in ("plain", "banded") or top not in ("tiles", "studs"):
        raise ValueError(
            f"rectangle_trick_diagonal's pattern is 'plain' or 'banded' and top 'tiles' or 'studs', "
            f"not {pattern!r}, {top!r}"
        )
    a, b, h, plate = TRIANGLES[triangle]
    j = 1 if jog == "back" else -1
    # The wall's own frame: p along the run, q across (to the back). Wall A is the row q 0 to 1 from p 0 to run;
    # wall B the row q 3j (or 6j) to 3j + 1, from the cell the diagonal lands on, run studs on.
    s1 = (run - 0.5, 0.5)
    s2 = (s1[0] + a, s1[1] + j * b)
    u = (a / h, j * b / h)
    nrm = (-u[1], u[0])
    lo = (s1[0] - 0.5 * u[0], s1[1] - 0.5 * u[1])
    corners = [
        (lo[0] + s * u[0] + t * nrm[0], lo[1] + s * u[1] + t * nrm[1])
        for s in (0, plate)
        for t in (-0.5, 0.5)
    ]
    corners = [corners[0], corners[2], corners[3], corners[1]]
    hits = set()
    for ci in range(
        int(min(p[0] for p in corners)) - 1, int(max(p[0] for p in corners)) + 2
    ):
        for cj in range(
            int(min(p[1] for p in corners)) - 1, int(max(p[1] for p in corners)) + 2
        ):
            if _cell_hits(ci, cj, corners, [u, nrm]):
                hits.add((ci, cj))
    risers = {(int(s1[0]), 0), (int(s2[0]), int(s2[1] - 0.5))}
    b_row, b_start = int(s2[1] - 0.5), int(s2[0])
    a_cells = list(range(0, run))
    b_cells = list(range(b_start, b_start + run))
    a_end = min(
        [c for c in a_cells if (c, 0) in hits]
    )  # wall A stands on cells before this
    b_from = (
        max([c for c in b_cells if (c, b_row) in hits]) + 1
    )  # wall B from this cell on

    def world(p, q):
        return (x + p, y + q) if axis == "x" else (x + q, y + p)

    def wdir(v):
        return v if axis == "x" else (v[1], v[0])

    def put(part, tint, center, zt, along):
        cx, cy = world(*center)
        ux, uy = wdir(along)
        lx, lz = uy, -ux
        return m.add_raw(
            part,
            tint,
            [
                round(20 * cy, 4),
                -8.0 * zt,
                round(-20 * cx, 4),
                round(lx, 6),
                0,
                round(-lz, 6),
                0,
                1,
                0,
                round(lz, 6),
                0,
                round(lx, 6),
            ],
        )

    def straight(p0, q, sizes, zt, parts, tint):
        acts, p = [], p0
        for k in sizes:
            acts.append(
                (
                    1,
                    lambda p=p, k=k: put(
                        parts[k], tint, (p + k / 2, q + 0.5), zt, (1, 0)
                    ),
                )
            )
            p += k
        return acts

    def diag(sizes, zt, parts, tint):
        acts, s = [], 0
        for k in sizes:
            c = (lo[0] + (s + k / 2) * u[0], lo[1] + (s + k / 2) * u[1])
            acts.append((1, lambda c=c, k=k: put(parts[k], tint, c, zt, u)))
            s += k
        return acts

    # Footing, first layer: plates along both walls, a 1 x 1 plate under each end of the diagonal, and tiles on
    # every other cell it crosses.
    acts = straight(
        0, 0, _split(min(c for c in a_cells if (c, 0) in hits)), z + 1, PLATES, color
    )
    tail = b_start + run - b_from
    acts += straight(b_from, b_row, _split(tail), z + 1, PLATES, color)
    for c in sorted(hits):
        part = "3024" if c in risers else "3070b"
        acts.append(
            (
                1,
                lambda c=c, part=part: put(
                    part, color, (c[0] + 0.5, c[1] + 0.5), z + 1, (1, 0)
                ),
            )
        )
    in_steps(m, f"{title}: footing", acts)
    acts = straight(0, 0, _split(a_end), z + 2, PLATES, color) + straight(
        b_from, b_row, _split(tail), z + 2, PLATES, color
    )
    acts += diag([plate], z + 2, PLATES, color)
    in_steps(m, f"{title}: second plate and the diagonal", acts)

    zc = z + 2
    for r in range(rows):
        tint = accent if pattern == "banded" and r % 2 else color
        first = 3 if r % 2 else 2
        sa = ([first] + _split(a_end - first)) if a_end > first else _split(a_end)
        sb = ([first] + _split(tail - first)) if tail > first else _split(tail)
        acts = straight(0, 0, sa, zc + 3, BRICKS, tint) + straight(
            b_from, b_row, sb, zc + 3, BRICKS, tint
        )
        acts += diag(COURSES[plate][r % 2], zc + 3, BRICKS, tint)
        in_steps(m, f"{title}, course {r + 1}", acts)
        zc += 3
    if top == "tiles":
        caps = (1, 2, 3, 4, 6, 8)
        acts = straight(0, 0, _split(a_end, caps), zc + 1, TILES, color)
        acts += straight(b_from, b_row, _split(tail, caps), zc + 1, TILES, color)
        acts += diag(COURSES[plate][0], zc + 1, TILES, color)
        in_steps(m, f"{title}: top tiles", acts)
        return zc + 1
    return zc


def example(m):
    """A wall that jogs 3 studs back through a 3-4-5 diagonal, three courses tall, on plates."""
    with m.step("Floor"):
        m.add("3958", "Dark Bluish Gray", at=(0, 0, 0))
        m.add("3958", "Dark Bluish Gray", at=(6, 0, 0))
        m.add("3958", "Dark Bluish Gray", at=(12, 0, 0))
    m.use("rectangle_trick_diagonal", x=0, y=1, z=1, triangle="3-4-5", run=6)
