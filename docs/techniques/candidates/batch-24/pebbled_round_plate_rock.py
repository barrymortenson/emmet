# SPDX-License-Identifier: Apache-2.0
"""Pebbled round plate rock: a ridge of rock built from slopes, its studs dotted with 1 x 1 round plates in a
contrasting color so it reads knobbly and speckled, with rocky claw plates along the top and tooth plates on side
studs for craggy edges.

m.use("pebbled_round_plate_rock", x, y, z, length=6, pebbles="dense", palette="tan and gray", seed=1, title="Rock")
builds a ridge of rock `length` studs (4 to 12, even) along x from (x, y), 6 studs deep (y to y + 6), on the studs at
height z: a core two studs deep (y + 2 to y + 4) two bricks tall, and on each side a row of slopes facing out, each a
45° (one brick tall) or a 65° (two bricks) at random. Every slope's top stud gets a 1 x 1 round plate. On the core's
top, plates with rocky claws stand along both edges with their claws reaching out over the slopes, and round plates
take some of the studs between; at each end of the core two bricks with a stud on the side carry tooth plates, their
teeth pointing up like broken edges. pebbles: "dense" (the default; a round plate on most studs of the top) or "sparse"
(about one in three, the rest of the studs left bare). palette: "tan and gray" (dark tan rock, dark bluish gray
pebbles), "gray" (light bluish gray rock, dark bluish gray pebbles), or "dark" (dark bluish gray rock, light bluish
gray pebbles). seed picks the slopes, the claws' places, and the pebbles. Returns the z of the core's top.
"""

import random

from emmet_dsl import Brick
from emmet_dsl.core import in_steps

JOB = "rock"
FAMILY = "round parts"
SCALE = ("figure",)
STYLE = ("any",)

PROVENANCE = """Emmet's own (session E10), written from the method described in Micro-Scale Landscaping
(docs/techniques/sources.json s074). Not derived from any model file."""

PARTS = ["3040b", "60481a", "3001", "3003", "3004", "87087", "6141", "27261", "49668"]

CLAW_REACH = 1.0537  # a claw plate's reach past the middle of the stud row it stands on
TOOTH_SPIN = {
    "-x": 0,
    "+x": 2,
}  # the tooth plate's turn on its side stud, so the tooth points up
PALETTES = {  # rock, pebbles
    "tan and gray": ("Dark Tan", "Dark Bluish Gray"),
    "gray": ("Light Bluish Gray", "Dark Bluish Gray"),
    "dark": ("Dark Bluish Gray", "Light Bluish Gray"),
}


def build(
    m,
    x,
    y,
    z,
    length=6,
    pebbles="dense",
    palette="tan and gray",
    seed=1,
    title="Rock",
):
    """The core, the slopes, the pebbles, and the claws; returns the z of the core's top."""
    if length % 2 or not 4 <= length <= 12:
        raise ValueError(
            f"pebbled_round_plate_rock takes an even length of 4 to 12, not {length}"
        )
    if pebbles not in ("dense", "sparse"):
        raise ValueError(
            f'pebbled_round_plate_rock: pebbles is "dense" or "sparse", not {pebbles!r}'
        )
    if palette not in PALETTES:
        raise ValueError(
            f"pebbled_round_plate_rock: palette is one of {', '.join(PALETTES)}, not {palette!r}"
        )
    rock, pebble = PALETTES[palette]
    rng = random.Random(seed)
    top = z + 6
    with m.step(f"{title}, core"):
        m.row(Brick, rock, at=(x, y + 2, z), length=length, width=2, sizes=(4, 2))
    with m.step(f"{title}, core, second course"):
        ends = [
            (m.add("87087", rock, at=(x, y + 2 + r, z + 3), rot=2), "-x")
            for r in (0, 1)
        ]
        m.row(
            Brick,
            rock,
            at=(x + 1, y + 2, z + 3),
            length=length - 2,
            width=2,
            sizes=(4, 2),
        )
        ends += [
            (m.add("87087", rock, at=(x + length - 1, y + 2 + r, z + 3), rot=0), "+x")
            for r in (0, 1)
        ]
    # Claw plates along the top's edges: one on the front row reaches out over the front slopes, one on the back row
    # over the back ones; each covers two studs along the ridge and both rows of the top, so none share a stud.
    claws, used, u = [], set(), rng.randrange(2)
    while u + 2 <= length:
        if rng.random() < 0.55:
            claws.append((u, rng.choice(("front", "back"))))
            u += 2 + rng.randrange(2)
        else:
            u += 1
    over = {
        (cu + k, side) for cu, side in claws for k in (0, 1)
    }  # the slope cells a claw hangs over
    # The slopes: front ones face -y (their high end against the core), back ones +y.
    pebbled = []
    for side, yy, rot in (("front", y, 3), ("back", y + 4, 1)):
        actions = []
        for u in range(length):
            part, h = rng.choice((("3040b", 3), ("3040b", 3), ("60481a", 6)))
            if (u, side) not in over:
                pebbled.append((x + u, yy + 1 if side == "front" else yy, z + h))
            actions.append(
                (
                    1,
                    lambda u=u, part=part, yy=yy, rot=rot: m.add(
                        part, rock, at=(x + u, yy, z), rot=rot
                    ),
                )
            )
        in_steps(m, f"{title}, {side} slopes", actions)
    in_steps(
        m,
        f"{title}, pebbles on the slopes",
        [(1, lambda at=at: m.add("6141", pebble, at=at)) for at in pebbled],
    )
    actions, taken = [], set()
    for cu, side in claws:
        taken |= {cu, cu + 1}
        if side == "front":
            actions.append(
                (
                    1,
                    lambda cu=cu: m.add(
                        "27261", rock, at=(x + cu, y + 2.5 - CLAW_REACH, top), rot=3
                    ),
                )
            )
        else:
            actions.append(
                (1, lambda cu=cu: m.add("27261", rock, at=(x + cu, y + 2, top), rot=1))
            )
    share = 0.75 if pebbles == "dense" else 0.35
    for u in range(length):
        for row in (0, 1):
            if u not in taken and rng.random() < share:
                actions.append(
                    (
                        1,
                        lambda u=u, row=row: m.add(
                            "6141", pebble, at=(x + u, y + 2 + row, top)
                        ),
                    )
                )
    in_steps(m, f"{title}, the top", actions)
    with m.step(f"{title}, teeth"):
        for brick, facing in ends:
            m.attach(
                "49668",
                rock,
                onto=brick.connectors(kind="stud", facing=facing)[0],
                spin=TOOTH_SPIN[facing],
            )
    return top


def example(m):
    """A ridge 6 studs long in dark tan, pebbled with dark bluish gray, on a plate."""
    with m.step("Ground"):
        m.add("3036", "Dark Tan", at=(-1, -1, 0), rot=1)
    m.use("pebbled_round_plate_rock", x=0, y=0, z=1, length=6)
