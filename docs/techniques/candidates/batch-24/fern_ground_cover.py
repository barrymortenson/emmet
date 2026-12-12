# SPDX-License-Identifier: Apache-2.0
"""Fern ground cover: a low, jungle-like understory of mixed leaf shapes, fern fronds and three-leaf round plates
carpeting a patch of forest floor, with a big three-leaf plant or two stacked two high for height.

m.use("fern_ground_cover", x, y, z, width=8, depth=6, big=1, mood="jungle", seed=1, title="Ferns") builds, on the
studs at height z, a patch `width` (6 to 16) along x by `depth` (5 to 12) along y from (x, y): a floor of plates, and
on it: `big` (0 to 2) large plants, each two 1 x 1 plants with three large leaves (6255) stacked on one stud and
turned apart, their outer leaves arching over the low plants round them; fern fronds (Plant Serrated Leaf, 2682a)
leaning every way, kept 2 studs from a big plant's stem; and 1 x 1 round plates with 3 leaves (32607) filling the
gaps. No two plants reach over the same stud; the floor shows between them.
mood picks the colors: "jungle" (dark green and green leaves with lime, on a dark brown floor), "temperate" (green and
lime on dark tan), or "shade" (dark green and sand green on reddish brown). seed picks the places, the turns, and the
colors. Returns the z of the floor's top, with .canopy (the tallest plant's top).
"""

import math
import random

from emmet_dsl import Plate
from emmet_dsl.core import fit, in_steps

JOB = "plant"
FAMILY = "plant parts"
SCALE = ("figure",)
STYLE = ("any",)

PROVENANCE = """Emmet's own (session E10), written from the method described in Lush Landscaping: A Builder's Part Guide
to LEGO Foliage (docs/techniques/sources.json s081). Not derived from any model file."""

PARTS = [
    "6255",
    "2682a",
    "32607",
    "3795",
    "3020",
    "3021",
    "3022",
    "3666",
    "3710",
    "3623",
    "3023b",
    "3024",
]

MOODS = {  # floor, fern colors, round leaf colors, big plant color
    "jungle": (
        "Dark Brown",
        ("Dark Green", "Green"),
        ("Green", "Dark Green", "Lime"),
        "Green",
    ),
    "temperate": (
        "Dark Tan",
        ("Green", "Lime"),
        ("Green", "Lime", "Green"),
        "Bright Green",
    ),
    "shade": (
        "Reddish Brown",
        ("Dark Green", "Sand Green"),
        ("Dark Green", "Sand Green"),
        "Green",
    ),
}
# Each plant's reach from the middle of its stud at rot 0, in studs: (x from, x to, y from, y to), and its stud socket
# from its box's corner.
PLANTS = {
    "6255": ((-2.748, 1.659, -2.303, 2.299), (2.748, 2.303)),
    "2682a": ((-2.454, 0.5, -0.885, 0.885), (2.454, 0.885)),
    "32607": ((-0.5, 1.29, -0.5, 1.38), (0.5, 0.5)),
}
SIZES = (6, 4, 3, 2, 1)


def _reach(part, turn):
    """The plant's reach (x0, x1, y0, y1) turned `turn` quarter turns counterclockwise."""
    x0, x1, y0, y1 = PLANTS[part][0]
    for _ in range(turn):
        x0, x1, y0, y1 = -y1, -y0, x0, x1
    return x0, x1, y0, y1


def build(
    m,
    x,
    y,
    z,
    width=8,
    depth=6,
    big=1,
    mood="jungle",
    seed=1,
    title="Ferns",
):
    """The floor and the plants; returns the z of the floor's top, with .canopy."""
    if not 6 <= width <= 16 or not 5 <= depth <= 12:
        raise ValueError(
            f"fern_ground_cover takes a width of 6 to 16 and a depth of 5 to 12, not {width}, {depth}"
        )
    if not 0 <= big <= 2:
        raise ValueError(f"fern_ground_cover takes 0 to 2 big plants, not {big}")
    if mood not in MOODS:
        raise ValueError(
            f"fern_ground_cover: mood is one of {', '.join(MOODS)}, not {mood!r}"
        )
    floor, ferns, rounds, big_color = MOODS[mood]
    rng = random.Random(seed)
    actions = []
    for v in range(0, depth, 2):
        k = 0
        while k < width:
            n = next(s for s in SIZES if s <= width - k)
            w = min(2, depth - v)
            actions.append(
                (
                    1,
                    lambda v=v, k=k, n=n, w=w: m.row(
                        Plate,
                        floor,
                        at=(x + k, y + v, z),
                        length=n,
                        width=w,
                        sizes=(n,),
                    ),
                )
            )
            k += n
    in_steps(m, f"{title}, floor", actions)
    top = z + 1
    taken = set()  # cells no plant may reach over
    near = set()  # cells within 2 of a big plant's stem: its leaves come down low there, so no fern

    def cells(part, u, v, turn):
        """The floor cells a plant on cell (u, v) reaches over, or None when it leaves the patch."""
        x0, x1, y0, y1 = _reach(part, turn)
        cx, cy = u + 0.5, v + 0.5
        out = set()
        for a in range(math.floor(cx + x0 + 0.05), math.ceil(cx + x1 - 0.05)):
            for b in range(math.floor(cy + y0 + 0.05), math.ceil(cy + y1 - 0.05)):
                if not (0 <= a < width and 0 <= b < depth):
                    return None
                out.add((a, b))
        return out

    def corner(part, u, v, turn):
        x0, _, y0, _ = _reach(part, turn)
        return (x + u + 0.5 + x0, y + v + 0.5 + y0)

    placed = []  # (part, u, v, turn, color, the upper one's turn when stacked)

    def try_place(part, color, tries, stacked=False):
        for _ in range(tries):
            u, v, turn = rng.randrange(width), rng.randrange(depth), rng.randrange(4)
            up = (turn + rng.choice((1, 2))) % 4 if stacked else None
            got = cells(part, u, v, turn)
            if got is not None and stacked:
                more = cells(part, u, v, up)
                got = None if more is None else got | more
            if (
                got is not None
                and not (got & taken)
                and not (part == "2682a" and got & near)
            ):
                if stacked:
                    # The stem and the leaves next to it are the plant's own; its outer leaves arch over low plants.
                    taken.update(
                        (a, b) for a, b in got if abs(a - u) <= 1 and abs(b - v) <= 1
                    )
                    near.update(
                        (a, b) for a, b in got if abs(a - u) <= 2 and abs(b - v) <= 2
                    )
                else:
                    taken.update(got)
                placed.append((part, u, v, turn, color, up))
                return True
        return False

    for _ in range(big):
        try_place("6255", big_color, 60, stacked=True)
    for _ in range(width * depth // 6):
        try_place("2682a", rng.choice(ferns), 40)
    bare = width * depth // 6
    misses = 0
    while width * depth - len(taken) > bare and misses < 6:
        misses = 0 if try_place("32607", rng.choice(rounds), 40) else misses + 1
    actions = []
    order = {
        "32607": 0,
        "2682a": 1,
        "6255": 2,
    }  # low plants first, so the big leaves go on over them
    for part, u, v, turn, color, up in sorted(placed, key=lambda p: order[p[0]]):

        def add(part=part, u=u, v=v, turn=turn, color=color, up=up):
            a = corner(part, u, v, turn)
            low = m.add(part, color, at=(a[0], a[1], top), rot=turn)
            if up is None:
                return low
            b = corner(part, u, v, up)
            return m.add(part, color, at=(b[0], b[1], top + 2), rot=up)

        actions.append((1 if up is None else 2, add))
    tops = []
    in_steps(
        m,
        f"{title}, plants",
        [(n, lambda a=a: tops.append(a().max[2])) for n, a in actions],
    )
    canopy = max([top] + tops)
    return fit(top, canopy=canopy)


def example(m):
    """A patch 10 by 8 with one big plant."""
    m.use("fern_ground_cover", x=0, y=0, z=0, width=10, depth=8)
