# SPDX-License-Identifier: Apache-2.0
"""Grand portico entrance: a bank's or a hotel's front door raised on three steps between two round columns, under an
entablature and a low pediment.

m.use("grand_portico_entrance", x, y, z, length=12, rows=8, color="Tan", stone="White", door_color="Reddish Brown",
title="Portico") builds a front wall (its face to -y) `length` studs long from (x, y) with a door 1 x 4 x 6 in its
middle (door_frame), standing on three steps of plates that reach 4 studs out in front; the door's bottom is z + 3.
Two columns of 2 x 2 round bricks stand on the top step either side of the door, 6 bricks tall, carrying a two-plate
entablature 2 studs deep and a stepped pediment of 45-degree slopes, all in `stone`. `length` is even, 10 or more;
`rows` (8 or more) is the wall's height in bricks over the steps. The door keeps clear the way through it (door_frame),
columns and all. Returns the z of the wall's top, with .door_top and .door from door_frame.
"""

from emmet_dsl import Brick, Plate, Tile

JOB = "door"
FAMILY = "round parts"
SCALE = ("figure",)
STYLE = ("town",)

PROVENANCE = """Emmet's own (session E4), written from general building knowledge: a classical entrance (steps,
columns either side, an entablature and a pediment over the door) as civic buildings, banks, and the grander modular
buildings carry it. Not derived from any model file."""

PARTS = [
    "3941",
    "3040b",
    "60596",
    "60623",
    "3022",
    "3020",
    "3021",
    "3795",
    "3068b",
    "3069b",
    "2431",
    "3004",
    "3010",
]


def build(
    m,
    x,
    y,
    z,
    length=12,
    rows=8,
    color="Tan",
    stone="White",
    door_color="Reddish Brown",
    title="Portico",
):
    """Steps, the wall and its door, the columns, the entablature, and the pediment; returns the wall's top."""
    if length < 10 or length % 2 or rows < 8:
        raise ValueError(
            f"grand_portico_entrance takes an even length of 10 or more and 8 rows or more, not {length}, {rows}"
        )
    for k in range(3):
        with m.step(f"{title}: step {k + 1}"):
            m.fill(Plate, stone, at=(x, y - 4 + k, z + k), size=(length, 5 - k))
    with m.step(f"{title}: treads"):
        m.row(Tile, stone, at=(x, y - 4, z + 1), length=length)
        m.row(Tile, stone, at=(x, y - 3, z + 2), length=length)
    offset = (length - 4) // 2
    top = m.use(
        "door_frame",
        x=x,
        y=y,
        z=z + 3,
        length=length,
        rows=rows,
        offset=offset,
        color=color,
        frame_color=stone,
        door_color=door_color,
        title=f"{title} wall",
    )
    with m.step(f"{title}: porch"):
        m.fill(Tile, stone, at=(x + 2, y - 2, z + 3), size=(length - 4, 2))
    for n, a in enumerate((0, length - 2)):
        with m.step(f"{title}: column {n + 1}"):
            for k in range(6):
                m.add("3941", stone, at=(x + a, y - 2, z + 3 + 3 * k))
    beam = z + 21
    with m.step(f"{title}: entablature"):
        m.fill(Plate, stone, at=(x, y - 2, beam), size=(length, 2))
        m.fill(Plate, stone, at=(x, y - 2, beam + 1), size=(length, 2))
    # A pediment one stud deep against the wall: each course steps in a stud at both ends, a 45-degree slope at each
    # end (low side out), bricks between, and tiles on the last course.
    for k in range(2):
        zk = beam + 2 + 3 * k
        with m.step(f"{title}: pediment {k + 1}"):
            m.add("3040b", stone, at=(x + k, y - 1, zk), rot=2)
            m.add("3040b", stone, at=(x + length - 2 - k, y - 1, zk), rot=0)
            m.row(Brick, stone, at=(x + 2 + k, y - 1, zk), length=length - 4 - 2 * k)
    with m.step(f"{title}: pediment top"):
        m.row(Tile, stone, at=(x + 3, y - 1, beam + 8), length=length - 6)
        m.row(Tile, stone, at=(x, y - 2, beam + 2), length=length)
    return top


def example(m):
    """A bank's front wall with its portico, on a plate."""
    with m.step("Base"):
        m.fill(Plate, "Dark Bluish Gray", at=(0, -6, 0), size=(12, 10))
    m.use("grand_portico_entrance", x=0, y=0, z=1)
