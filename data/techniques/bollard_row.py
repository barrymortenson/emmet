# SPDX-License-Identifier: Apache-2.0
"""Bollard row: a line of small posts along a curb or round a plaza, each 1 x 1 post centered on a 2 x 2 jumper plate
so it stands in the middle of a paving square, in three kinds: short traffic bollards, tall striped cordon posts,
and sturdy round ones.

m.use("bollard_row", x, y, z, count=4, spacing=4, axis="x", kind="short", color="Dark Bluish Gray", cap="Pearl
Gold", title="Bollards") stands `count` (1 to 12) bollards on the studs at z, the first's 2 x 2 square with its
corner at (x, y), each next `spacing` (3 to 8) studs further along `axis` ("x" or "y"), so the posts are `spacing` -
1 studs apart. kind: "short" is a 1 x 1 round brick and a 1 x 1 round plate on a jumper (87580), topped with a round
tile in `cap` (Pearl Gold for a brass stud, or the post's own color); "cordon" is three 1 x 1 round bricks
alternating Red and White on a jumper, a round tile on top in White, a tall barrier post; "sturdy" is a 2 x 2 round
post, two round bricks on a round plate, a domed cylinder (3262) on top, standing on the 2 x 2 square itself. The
jumper's groove leaves the paving smooth round each 1 x 1 post. Returns the z of the posts' tops.
"""

from emmet_dsl.core import in_steps

JOB = "street prop"
FAMILY = "round parts"
SCALE = ("figure",)
STYLE = ("town", "modern")

PROVENANCE = """Emmet's own (session E10), written from the method described in Street furniture (LEGO adults
welcome) (docs/techniques/sources.json s091). Not derived from any model file."""

PARTS = ["87580", "3062b", "6141", "98138", "4032a", "3941", "3262"]

HEIGHTS = {"short": 1 + 3 + 1 + 1, "cordon": 1 + 9 + 1, "sturdy": 1 + 6 + 3}


def build(
    m,
    x,
    y,
    z,
    count=4,
    spacing=4,
    axis="x",
    kind="short",
    color="Dark Bluish Gray",
    cap="Pearl Gold",
    title="Bollards",
):
    """The bollards; returns the z of their tops."""
    if not 1 <= count <= 12:
        raise ValueError(f"bollard_row takes 1 to 12 bollards, not {count}")
    if not 3 <= spacing <= 8:
        raise ValueError(f"bollard_row's spacing is 3 to 8, not {spacing}")
    if axis not in ("x", "y"):
        raise ValueError(f"bollard_row's axis is 'x' or 'y', not {axis!r}")
    if kind not in HEIGHTS:
        raise ValueError(
            f"bollard_row's kind is 'short', 'cordon', or 'sturdy', not {kind!r}"
        )

    def bollard(i):
        bx, by = (x + i * spacing, y) if axis == "x" else (x, y + i * spacing)
        cx, cy = bx + 0.5, by + 0.5  # a 1 x 1 post on the jumper's middle stud
        if kind == "short":
            return [
                lambda: m.add("87580", color, at=(bx, by, z)),
                lambda: m.add("3062b", color, at=(cx, cy, z + 1)),
                lambda: m.add("6141", color, at=(cx, cy, z + 4)),
                lambda: m.add("98138", cap, at=(cx, cy, z + 5)),
            ]
        if kind == "cordon":
            return (
                [lambda: m.add("87580", color, at=(bx, by, z))]
                + [
                    lambda k=k: m.add(
                        "3062b",
                        "Red" if k % 2 == 0 else "White",
                        at=(cx, cy, z + 1 + 3 * k),
                    )
                    for k in range(3)
                ]
                + [lambda: m.add("98138", "White", at=(cx, cy, z + 10))]
            )
        return [
            lambda: m.add("4032a", color, at=(bx, by, z)),
            lambda: m.add("3941", color, at=(bx, by, z + 1)),
            lambda: m.add("3941", color, at=(bx, by, z + 4)),
            lambda: m.add("3262", color, at=(bx, by, z + 7)),
        ]

    acts = []
    for i in range(count):
        parts = bollard(i)
        # One bollard's parts stay in one step.
        acts.append((len(parts), lambda parts=parts: [p() for p in parts]))
    in_steps(m, title, acts)
    return z + HEIGHTS[kind]


def example(m):
    """Short brass-capped bollards along a curb, and a pair of cordon posts behind them."""
    with m.step("Paving"):
        m.add("3832", "Light Bluish Gray", at=(0, 0, 0), rot=1)
        m.add("3832", "Light Bluish Gray", at=(0, 2, 0), rot=1)
        m.add("3832", "Light Bluish Gray", at=(0, 4, 0), rot=1)
    m.use("bollard_row", x=0, y=0, z=1, count=3, spacing=4)
    m.use(
        "bollard_row",
        x=1,
        y=3,
        z=1,
        count=2,
        spacing=5,
        kind="cordon",
        title="Cordon posts",
    )
    m.use("bollard_row", x=8, y=3, z=1, count=1, kind="sturdy", title="Round bollard")
