# SPDX-License-Identifier: Apache-2.0
"""Log bow wall: a log-cabin wall of round logs, each course a row of bow bricks (bricks with a curved top) laid on
their backs on side studs, so every course reads as a round horizontal log; the logs run past the wall's ends on
alternate pairs, like notched log corners.

m.use("log_bow_wall", x, y, z, length=8, units=2, color="Dark Orange", core="Reddish Brown", corners="notched",
finish="even", aged="Tan", seed=1, title="Log wall") builds a wall `length` studs long along x from (x, y, z), facing
front (-y), `units` units tall. Each unit is 5 plates of core (a course of bricks with studs on one side, 30414 and
11211, facing front, and two courses of 1 x n plates) with a 2 x n plate hung on its side studs, studs out, and two
logs on that plate: rows of 1 x 4 and 1 x 2 bow bricks (79756, 3563) on their backs, their joints staggered row to
row. length is even, 4 to 12; units is 1 to 6. corners: "notched" runs every other unit's logs a stud past both ends
of the wall (the first unit's do), as log ends cross at a cabin's corners; "flush" stops every log at the wall's ends.
finish: "even" lays every log piece in `color`; "weathered" swaps about one piece in four (picked by seed) for `aged`,
the way sun and rain bleach some logs. The logs stand out 1.2 studs from the core's face (y - 1.2). Returns the z of
the wall's top.
"""

import random

from emmet_dsl import Plate, Rot

JOB = "wall"
FAMILY = "curved slopes"
SCALE = ("figure",)
STYLE = ("town", "medieval")

PROVENANCE = """Emmet's own (session E10), written from the method described in Review: 10325 Alpine Lodge
(docs/techniques/sources.json s017). Not derived from any model file."""

PARTS = [
    "30414",
    "11211",
    "79756",
    "3563",
    "3023b",
    "3710",
    "3666",
    "3460",
    "4477",
    "60479",
    "3795",
    "3832",
    "2445",
    "91988",
]

FACE = Rot(
    y=-90, z=90
)  # a plate on its back, its studs to -y, long along x, its width up
LOG = Rot(y=90, z=270)  # a bow brick on its back, its round top to -y, long along x
BOWS = {4: "79756", 2: "3563"}
UNIT = 5  # plates: side-stud bricks, then two plates


def _row(n, lead):
    """A row of bows n studs long: a 1 x 2 first when `lead`, then 1 x 4s, then a 1 x 2 for what's left."""
    sizes, left = ([2] if lead and n > 4 else []), n - (2 if lead and n > 4 else 0)
    while left >= 4:
        sizes.append(4)
        left -= 4
    if left:
        sizes.append(left)
    return sizes


def build(
    m,
    x,
    y,
    z,
    length=8,
    units=2,
    color="Dark Orange",
    core="Reddish Brown",
    corners="notched",
    finish="even",
    aged="Tan",
    seed=1,
    title="Log wall",
):
    """The core, the plates on its side studs, and the logs; returns the z of the top."""
    if length < 4 or length > 12 or length % 2:
        raise ValueError(
            f"log_bow_wall takes an even length from 4 to 12, not {length}"
        )
    if not 1 <= units <= 6:
        raise ValueError(f"log_bow_wall takes 1 to 6 units, not {units}")
    if corners not in ("notched", "flush"):
        raise ValueError(
            f"log_bow_wall's corners are 'notched' or 'flush', not {corners!r}"
        )
    if finish not in ("even", "weathered"):
        raise ValueError(
            f"log_bow_wall's finish is 'even' or 'weathered', not {finish!r}"
        )
    rng = random.Random(seed)
    for u in range(units):
        zu = z + UNIT * u
        with m.step(f"{title}, unit {u + 1}: core"):
            a = 0
            while a < length:
                n = 4 if length - a >= 4 else 2
                m.add("30414" if n == 4 else "11211", core, at=(x + a, y, zu), rot=3)
                a += n
            m.row(Plate, core, at=(x, y, zu + 3), length=length)
            m.row(Plate, core, at=(x, y, zu + 4), length=length)
        long = corners == "notched" and u % 2 == 0
        x0, n = (x - 1, length + 2) if long else (x, length)
        for r in range(2):
            with m.step(f"{title}, unit {u + 1}: {('lower', 'upper')[r]} log"):
                if r == 0:
                    m.add(Plate(2, n), core, at=(x0, y - 0.4, zu + 0.5), rot=FACE)
                at = x0
                for k in _row(n, lead=r == 1):
                    tint = (
                        aged if finish == "weathered" and rng.random() < 0.25 else color
                    )
                    m.add(BOWS[k], tint, at=(at, y - 1.2, zu + 0.5 + 2.5 * r), rot=LOG)
                    at += k
    return z + UNIT * units


def example(m):
    """A log wall 8 studs long and three units tall on a plate, a few logs bleached."""
    with m.step("Base"):
        m.fill(Plate, "Dark Bluish Gray", at=(-1, -2, 0), size=(10, 4))
    m.use("log_bow_wall", x=0, y=1, z=1, length=8, units=3, finish="weathered")
