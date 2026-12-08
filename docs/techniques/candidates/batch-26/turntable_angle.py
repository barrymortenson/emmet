# SPDX-License-Identifier: Apache-2.0
"""Turntable angle: a walkway, bridge, or platform section swung off the grid onto two 2 x 2 turntables whose centers
are the ends of the whole-stud hypotenuse of a 3-4-5 (or 6-8-10) triangle.

m.use("turntable_angle", x, y, z, triangle="3-4-5", finish="planks", color="Light Bluish Gray", deck="Reddish
Brown", plank="Medium Nougat", title="Angled walkway") stands two turntables (2 x 2 base 3680 and top 3679) on a
stud surface whose top is at z: the first with its corner at (x, y), the second `triangle` away, "3-4-5" 4 studs
along x and 3 along y, "4-3-5" 3 and 4, "6-8-10" and "8-6-10" the same shapes doubled. Both tops turn to the
triangle's angle (36.9 or 53.1 degrees off x), so a deck laid along the hypotenuse lands on the studs of both, 5 (or
10) studs apart, with no hinge: two layers of 2-wide plates with their joints apart, one stud past the first
turntable's center and one or two past the second's. finish: "planks" lays 1 x 2 tiles across the deck, alternating
`deck` and `plank`; "plain" two staggered rows of long tiles in `deck`. Returns the z of the deck's top.
"""

from emmet_dsl.core import in_steps

JOB = "angle and brace"
FAMILY = "round parts"
SCALE = ("figure",)
STYLE = ("town", "modern")

PROVENANCE = """Emmet's own (session E10), written from the method described in Hidden Math: The Numbers That Make
LEGO Work and LEGO Icons review: 10307 Eiffel Tower (docs/techniques/sources.json s124, s127). Not derived from any
model file."""

PARTS = [
    "3680",
    "3679",
    "3034",
    "3795",
    "3020",
    "3021",
    "2445",
    "3832",
    "3069b",
    "2431",
    "63864",
    "6636",
    "3666",
]

TRIANGLES = {
    "3-4-5": (4, 3, 5),
    "4-3-5": (3, 4, 5),
    "6-8-10": (8, 6, 10),
    "8-6-10": (6, 8, 10),
}
# The deck: its length, where the first turntable's center is along it, and each plate layer's pieces.
DECKS = {5: (8, 1, [4, 4], [6, 2]), 10: (12, 1, [6, 6], [8, 4])}
PLATES2 = {
    2: "3022",
    3: "3021",
    4: "3020",
    6: "3795",
    8: "3034",
    10: "3832",
    12: "2445",
}
TILES1 = {2: "3069b", 3: "63864", 4: "2431", 6: "6636"}
TILE_ROWS = {8: ([4, 4], [6, 2]), 12: ([6, 6], [4, 4, 4])}


def _put(m, part, color, center, top, along):
    """A part whose long side is along its LDraw x: its body's middle at `center` (DSL x, y), its top at z `top`,
    its length along the DSL direction `along`."""
    ux, uz = along[1], -along[0]
    return m.add_raw(
        part,
        color,
        [
            round(20 * center[1], 4),
            -8.0 * top,
            round(-20 * center[0], 4),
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


def build(
    m,
    x,
    y,
    z,
    triangle="3-4-5",
    finish="planks",
    color="Light Bluish Gray",
    deck="Reddish Brown",
    plank="Medium Nougat",
    title="Angled walkway",
):
    """The turntables and the deck; returns the z of its top."""
    if triangle not in TRIANGLES:
        raise ValueError(
            f"turntable_angle's triangle is one of {', '.join(TRIANGLES)}, not {triangle!r}"
        )
    if finish not in ("planks", "plain"):
        raise ValueError(
            f"turntable_angle's finish is 'planks' or 'plain', not {finish!r}"
        )
    a, b, h = TRIANGLES[triangle]
    u = (a / h, b / h)
    n = (-u[1], u[0])
    c1 = (x + 1, y + 1)
    length, s1, lower, upper = DECKS[h]
    start = (c1[0] - s1 * u[0], c1[1] - s1 * u[1])

    def at(s, t=0.0):
        return (start[0] + s * u[0] + t * n[0], start[1] + s * u[1] + t * n[1])

    with m.step(f"{title}: turntables"):
        for cx, cy in (c1, (c1[0] + a, c1[1] + b)):
            m.add("3680", color, at=(cx - 1, cy - 1, z))
            # The top turns about the base's center to the triangle's angle.
            m.add_raw(
                "3679",
                color,
                [
                    round(20 * cy, 4),
                    -8.0 * (z + 1),
                    round(-20 * cx, 4),
                    round(u[1], 6),
                    0,
                    round(u[0], 6),
                    0,
                    1,
                    0,
                    round(-u[0], 6),
                    0,
                    round(u[1], 6),
                ],
            )

    def layer(sizes, zt, parts, label):
        acts, s = [], 0
        for k in sizes:
            acts.append(
                (1, lambda s=s, k=k: _put(m, parts[k], deck, at(s + k / 2), zt, u))
            )
            s += k
        in_steps(m, f"{title}: {label}", acts)

    layer(lower, z + 2, PLATES2, "deck, first plates")
    layer(upper, z + 3, PLATES2, "deck, second plates")
    acts = []
    if finish == "planks":
        for i in range(length):
            tint = deck if i % 2 else plank
            acts.append(
                (
                    1,
                    lambda i=i, tint=tint: _put(
                        m, "3069b", tint, at(i + 0.5), z + 4, n
                    ),
                )
            )
    else:
        for row, sizes in zip((-0.5, 0.5), TILE_ROWS[length]):
            s = 0
            for k in sizes:
                acts.append(
                    (
                        1,
                        lambda s=s, k=k, row=row: _put(
                            m, TILES1[k], deck, at(s + k / 2, row), z + 4, u
                        ),
                    )
                )
                s += k
    in_steps(m, f"{title}: deck top", acts)
    return z + 4


def example(m):
    """A walkway swung to 36.9 degrees on two turntables, on a plate."""
    with m.step("Base"):
        m.add("3958", "Dark Bluish Gray", at=(0, 0, 0))
        m.add("3958", "Dark Bluish Gray", at=(6, 0, 0))
    m.use("turntable_angle", x=1, y=1, z=1, triangle="3-4-5")
