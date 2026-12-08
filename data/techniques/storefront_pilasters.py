# SPDX-License-Identifier: Apache-2.0
"""Storefront pilasters: flat pilasters standing a plate proud of a shop's wall, tiled strips built flat and mounted
studs-out on brackets in the wall's plinth, so the front has depth and its bays read.

m.use("storefront_pilasters", x, y, z, length=13, rows=7, every=4, color="Sand Green", trim="White",
title="Pilasters") builds a plinth course of plates at z along a front wall (its face to -y) `length` studs long from
(x, y), with a bracket 1 x 2 - 1 x 2 up in it every `every` studs from x+1 on, its side studs out in front, and a wall
`rows` bricks tall on the plinth; on each bracket it mounts a pilaster, a 2 x 8 plate covered in tiles, in `trim`,
standing up the face 20 plates. `every` is 3 or more. Returns the z of the wall's top.
"""

from emmet_dsl import Plate, Tile

JOB = "facade trim"
FAMILY = "studs out"
SCALE = ("figure",)
STYLE = ("town",)

PROVENANCE = """Emmet's own (session E4), written from general building knowledge: pilasters built as tiled strips
and set studs-out on brackets so they stand proud of the wall, giving a flat shopfront depth and rhythm, as current
modular buildings and City shops show it. Not derived from any model file."""

PARTS = [
    "99780",
    "3034",
    "87079",
    "3068b",
    "3023b",
    "3710",
    "3666",
    "3460",
    "3004",
    "3010",
    "3009",
    "3008",
]


def _pilaster(m, trim):
    with m.step("Plate"):
        m.add("3034", trim, at=(0, 0, 0), id="plate")
    with m.step("Tiles"):
        m.fill(Tile, trim, at=(0, 0, 1), size=(2, 8))


def build(
    m,
    x,
    y,
    z,
    length=13,
    rows=7,
    every=4,
    color="Sand Green",
    trim="White",
    title="Pilasters",
):
    """The plinth and its brackets, the wall, and the pilasters; returns the wall's top."""
    if every < 3:
        raise ValueError(f"storefront_pilasters needs every of 3 or more, not {every}")
    at = list(range(1, length - 1, every))
    with m.step(f"{title}: plinth"):
        a = 0
        for s in at + [length]:
            if s > a:
                m.row(Plate, color, at=(x + a, y, z), length=s - a)
            a = s + 2
    with m.step(f"{title}: brackets"):
        brackets = [m.add("99780", color, at=(x + s, y - 0.2, z), rot=3) for s in at]
    m.wall(x, y, z + 1, length, color=color, rows=rows)
    unit = m.submodel(f"{title} strip", _pilaster, trim=trim)
    for n, b in enumerate(brackets):
        with m.step(f"{title}: pilaster {n + 1}"):
            m.mount(
                unit,
                onto=b.connectors(kind="stud", facing="-y"),
                using=["plate:anti-stud 1", "plate:anti-stud 2"],
                id=f"{title.lower()}-{n + 1}",
            )
    return z + 1 + 3 * rows


def example(m):
    """A shop's front wall with three pilasters, on a plate."""
    with m.step("Base"):
        m.fill(Plate, "Dark Bluish Gray", at=(0, -3, 0), size=(13, 6))
    m.use("storefront_pilasters", x=0, y=0, z=1)
