# SPDX-License-Identifier: Apache-2.0
"""Pontoon curved brick fender: a 1940s-50s car's or pickup's freestanding front fenders, each a rounded pod of
curved-top bricks over its wheel, rolling down at the front, the back, and the outside, apart from a narrow hood
between them.

m.use("pontoon_curved_brick_fender", x, y, z, tail="round", color="Sand Green", chassis="Black",
rim="Light Bluish Gray", title="Fenders") stands one axle of a vehicle 6 studs wide (y to y + 6) on the ground at
height z, the axle 2 studs long from x (the front is -x): two wheel-pin plates under a 4 x 8 spine plate, a 14 mm rim
and 21 mm tire on each pin, and a 4 x 2.5 mudguard over each tire. Over each mudguard (the side's outer 2 rows) a
pod: a 2 x 4 curved-top brick rolling out to the side over the wheel, a 2 x 2 brick in front of it carrying a curved
corner-top brick that rolls down to the front and the side, and behind it the tail, with tiles along the pod's inner
row of studs so its crown is smooth. `tail` is the pod's shape:
"round" (a 2 x 2 brick and a second corner-top brick, so the pod rounds off at both ends) or "long" (a 2 x 2 brick
and a 2 x 2 curved slope, so it trails off behind the wheel). The middle 2 studs are left for the hood, which stands
apart from the pods. Returns the z of the spine's top, the deck the hood and the cab go on.
"""

JOB = "wheel"
FAMILY = "curved slopes"
SCALE = ("figure",)
STYLE = ("classic",)

PROVENANCE = """Emmet's own (session E10), written from the method described in LEGO Icons 10290 Pickup Truck
(docs/techniques/sources.json s108). Not derived from any model file."""

# The view its render is taken from (scripts/render-techniques); iso shows a vehicle from behind.
VIEW = "left"

PARTS = [
    "4488",
    "11208",
    "11209",
    "3035",
    "98282",
    "6081",
    "67810",
    "3003",
    "15068",
    "2431",
    "3069b",
    "3070b",
]

TIRE = 26.25 / 8  # the tire's radius in plates
OUT_LEFT = (0, 0, 1, 0, 1, 0, -1, 0, 0)
OUT_RIGHT = (0, 0, -1, 0, 1, 0, 1, 0, 0)
TAILS = ("round", "long")
TILES = {4: "2431", 2: "3069b", 1: "3070b"}  # Tile 1 x n
# A corner-top brick's turn that rolls it down to the front and the left; each quarter turn moves its round corner
# a quarter round counterclockwise.
CORNER = {
    ("front", "left"): 3,
    ("front", "right"): 2,
    ("back", "right"): 1,
    ("back", "left"): 0,
}


def _raw(m, part, color, c, turn):
    """A part placed by its LDraw origin at the DSL point c (studs, studs, plates)."""
    x, y, z = c
    return m.add_raw(part, color, (20 * y, -8 * z, -20 * x, *turn))


def build(
    m,
    x,
    y,
    z,
    tail="round",
    color="Sand Green",
    chassis="Black",
    rim="Light Bluish Gray",
    title="Fenders",
):
    """The axle, the spine, the mudguards, and a pod over each; returns the z of the spine's top."""
    if tail not in TAILS:
        raise ValueError(
            f"pontoon_curved_brick_fender's tail is 'round' or 'long', not {tail!r}"
        )
    top = z + 4  # the wheel-pin plates' top: the tires stand on z
    deck = top + 1
    with m.step(f"{title}: axle"):
        m.add("4488", "Light Bluish Gray", at=(x, y + 0.3, top - 2), rot=2)
        m.add("4488", "Light Bluish Gray", at=(x, y + 3, top - 2), rot=0)
        for cy, turn in ((y + 0.375, OUT_LEFT), (y + 6 - 0.375, OUT_RIGHT)):
            _raw(m, "11208", rim, (x + 1, cy, z + TIRE), turn)
            _raw(m, "11209", "Black", (x + 1, cy, z + TIRE), turn)
    with m.step(f"{title}: spine and mudguards"):
        m.add("3035", chassis, at=(x - 3, y + 1, top), rot=1)
        m.add("98282", chassis, at=(x - 1, y - 0.443, deck), rot=3)
        m.add("98282", chassis, at=(x - 1, y + 4, deck), rot=1)
    zf = deck + 3  # the mudguards' studs
    for side, sy in (("left", y), ("right", y + 4)):
        with m.step(f"{title}, {side}: pod"):
            pod = [
                m.add("3003", color, at=(x - 3, sy, deck)),
                m.add("3003", color, at=(x + 3, sy, deck)),
                m.add(
                    "6081", color, at=(x - 1, sy, zf), rot=3 if side == "left" else 1
                ),
                m.add("67810", color, at=(x - 3, sy, zf), rot=CORNER[("front", side)]),
            ]
            if tail == "round":
                pod.append(
                    m.add(
                        "67810", color, at=(x + 3, sy, zf), rot=CORNER[("back", side)]
                    )
                )
            else:
                pod.append(m.add("15068", color, at=(x + 3, sy, zf), rot=0))
        # The pod's crown: the studs along its inner row, tiled so the pod reads smooth.
        crown = sorted(
            (c for p in pod[2:] for c in p.connectors(kind="stud", facing="+z")),
            key=lambda c: c.at[0],
        )
        with m.step(f"{title}, {side}: crown"):
            k = 0
            while k < len(crown):
                n = 4 if len(crown) - k >= 4 else (2 if len(crown) - k >= 2 else 1)
                run = crown[k : k + n]
                m.attach(TILES[n], color, onto=run if n > 1 else run[0])
                k += n
    return deck


def example(m):
    """A classic pickup's front axle: two round pods and a narrow hood standing apart between them."""
    from emmet_dsl import Brick, Tile

    deck = m.use("pontoon_curved_brick_fender", x=0, y=0, z=0)
    with m.step("Hood"):
        m.add(Brick(2, 4), "Sand Green", at=(-3, 2, deck), rot=1)
        m.add(Brick(2, 4), "Sand Green", at=(1, 2, deck), rot=1)
        m.add("15068", "Sand Green", at=(-3, 2, deck + 3), rot=2)
        m.add(Tile(2, 4), "Sand Green", at=(-1, 2, deck + 3), rot=1)
        m.add(Tile(2, 2), "Sand Green", at=(3, 2, deck + 3))
