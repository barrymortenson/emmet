# SPDX-License-Identifier: Apache-2.0
"""Sideways brick road with a zebra crossing: a studless road surface of bricks and plates laid on their sides,
their smooth faces up and their fine seams running along the road, with the center line and a zebra crossing built
into the same courses in white.

m.use("sideways_brick_road_zebra", x, y, z, length=16, lanes="narrow", zebra=True, line_style="dashed",
road="Dark Bluish Gray", line="White", curb="Light Bluish Gray", title="Road") builds a road running along x, `length`
studs long (8 to 32), from (x, y) with its bottom at z on studs, between two curbs one stud wide. The surface is one
stack of courses built flat as a sub-assembly and stood on its side: each course is a row of 1-wide bricks (1.2 studs
across the road) or plates (0.4 studs) running the road's length, and the whole stack hangs from the side studs of a
row of bricks in the near curb, its smooth sides up, a quarter plate above the tiled bed. lanes: "narrow" is 6 studs
between the curbs (two brick courses each side of the line), "wide" 10 (three, and a plate). The center line is one
plate course in `line`: "solid" all along, "dashed" in 2-stud dashes with 2-stud gaps. zebra: across the middle 4
studs of the road, the brick courses are white and `road` in turn, so white bars run along the road the width of the
crossing, as a zebra crossing's stripes do; the line stops there. The road keeps clear the space above it that a
figure or a car needs. Returns the z of the curbs' top (the road's top is 1.25 plates lower).
"""

from emmet_dsl.core import in_steps

JOB = "road"
FAMILY = "studs out"
SCALE = ("figure",)
STYLE = ("town", "modern")

PROVENANCE = """Emmet's own (session E10), written from the method described in L-Gauge Reference Instructions Sheet
314: MILS MultiRoad Left Crosswalk 32 and Building curved roads with LEGO bricks (docs/techniques/sources.json s063,
s064). Not derived from any model file."""

PARTS = ["3008", "3009", "3010", "3460", "3666", "4162", "87087", "3005"]

HEADROOM = (
    15  # plates of clear space over the road: a figure with a hat and a brick to spare
)
BRICK = {8: "3008", 6: "3009", 4: "3010", 3: "3622", 2: "3004", 1: "3005"}
PLATE = {8: "3460", 6: "3666", 4: "3710", 3: "3623", 2: "3023b", 1: "3024"}
TILE = {8: "4162", 6: "6636", 4: "2431", 3: "63864", 2: "3069b", 1: "3070b"}
# The courses across the road from the near curb: B a brick, P a plate, L the line's plate course, T a tile last.
LAYOUTS = {"narrow": "BBLBBPT", "wide": "BBBPLBBBPPPPT"}
THICK = {
    "B": 3,
    "P": 1,
    "L": 1,
    "T": 1,
}  # in plates; the courses add up to a whole number of studs


def _split(n):
    """Piece lengths for a run of n studs, longest first."""
    out = []
    for size in (8, 6, 4, 3, 2, 1):
        while n >= size:
            out.append(size)
            n -= size
    return out


def _surface(courses, info):
    """The stack, flat in its own frame: course k at z = its plates so far; each a list of (length, color)."""

    def surface(m):
        level = 0
        for k, (kind, runs) in enumerate(courses):
            parts = {"B": BRICK, "T": TILE}.get(kind, PLATE)
            at = 0
            for length, color in runs:
                for size in _split(length):
                    h = m.add(
                        parts[size],
                        color,
                        at=(at, 0, level),
                        rot=1,
                        id=f"c{k + 1}-{at}",
                    )
                    if k == 0:
                        info.append(h)
                    at += size
            level += THICK[kind]

    return surface


def build(
    m,
    x,
    y,
    z,
    length=16,
    lanes="narrow",
    zebra=True,
    line_style="dashed",
    road="Dark Bluish Gray",
    line="White",
    curb="Light Bluish Gray",
    title="Road",
):
    """The curb plates and bed, the curb bricks, the surface stood on its side, then the curb tiles."""
    if not 8 <= length <= 32:
        raise ValueError(
            f"sideways_brick_road_zebra takes a length of 8 to 32, not {length}"
        )
    if lanes not in LAYOUTS:
        raise ValueError(
            f'sideways_brick_road_zebra: lanes is "narrow" or "wide", not {lanes!r}'
        )
    if line_style not in ("solid", "dashed"):
        raise ValueError(
            f'sideways_brick_road_zebra: line_style is "solid" or "dashed", not {line_style!r}'
        )
    layout = LAYOUTS[lanes]
    width = sum(THICK[c] for c in layout) // 5 * 2  # 5 plates make 2 studs
    near, far = y, y + 1 + width
    cross = (length - 4) // 2  # the crossing's start along the road

    courses, bricks_seen = [], 0
    for kind in layout:
        if kind == "B":
            stripe = "White" if bricks_seen % 2 == 0 else road
            bricks_seen += 1
            runs = (
                [(cross, road), (4, stripe), (length - cross - 4, road)]
                if zebra
                else [(length, road)]
            )
        elif kind == "L":
            if line_style == "solid":
                runs = [(length, line)]
            else:
                runs = [
                    (min(2, length - i), line if (i // 2) % 2 == 0 else road)
                    for i in range(0, length, 2)
                ]
            if zebra:
                runs = [
                    (n, road if cross <= sum(r[0] for r in runs[:k]) < cross + 4 else c)
                    for k, (n, c) in enumerate(runs)
                ]
        else:
            runs = [(length, road)]
        courses.append((kind, [r for r in runs if r[0] > 0]))

    bed = []
    for i, n in ((i, min(8, length - i)) for i in range(0, length, 8)):
        for row in (near, far):
            bed.append(
                (1, lambda at=(x + i, row, z), p=PLATE[n]: m.add(p, curb, at=at, rot=1))
            )
        for j in range(width):
            bed.append(
                (
                    1,
                    lambda at=(x + i, y + 1 + j, z), p=TILE[n]: m.add(
                        p, road, at=at, rot=1
                    ),
                )
            )
    in_steps(m, f"{title}: curb plates and bed", bed)

    holders, bricks = [], []
    for i in range(length):
        bricks.append(
            (
                1,
                lambda i=i: holders.append(
                    m.add("87087", curb, at=(x + i, near, z + 1), rot=1)
                ),
            )
        )
        bricks.append((1, lambda i=i: m.add("3005", curb, at=(x + i, far, z + 1))))
    in_steps(m, f"{title}: curb bricks", bricks)

    info = []
    surface = m.submodel(f"{title} surface", _surface(courses, info))
    first = sorted((h for h in info), key=lambda h: h.min[0])
    ends = []
    for h, want in ((first[0], 0.5), (first[-1], length - 0.5)):
        c = next(
            c
            for c in h.connectors(kind="anti-stud")
            if abs(c.at[0] - want) < 1e-6 and abs(c.at[1] - 0.5) < 1e-6
        )
        ends.append(f"{h.id}:{c.name}")
    with m.step(f"{title}: surface on its side"):
        m.mount(
            surface,
            onto=[
                holders[0].connectors(kind="stud", facing="+y")[0],
                holders[-1].connectors(kind="stud", facing="+y")[0],
            ],
            using=ends,
        )

    caps = []
    for row in (near, far):
        for i in range(0, length, 8):
            caps.append(
                (
                    1,
                    lambda at=(x + i, row, z + 4), p=TILE[min(8, length - i)]: m.add(
                        p, curb, at=at, rot=1
                    ),
                )
            )
    in_steps(m, f"{title}: curb tiles", caps)
    m.keep_clear(
        ((x, y + 1, z + 5), (x + length, y + 1 + width, z + 4 + HEADROOM)),
        "a figure or a car on the road",
    )
    return z + 5


def example(m):
    """A narrow road with a dashed line and a zebra crossing, on a plate ground."""
    from emmet_dsl import Plate

    for half in (0, 1):
        with m.step(f"Ground {half + 1}"):
            m.fill(Plate, "Dark Bluish Gray", at=(8 * half, 0, 0), size=(8, 8))
    m.use("sideways_brick_road_zebra", x=0, y=0, z=1, length=16)
