# SPDX-License-Identifier: Apache-2.0
"""Hinged windscreen: a vehicle's windscreen raked back on click hinges at the front of the cab, a clear panel on a
sill that the hinges tilt to any angle.

m.use("hinged_windscreen", x, y, z, rake=30, color="Red", glass="Trans-Clear", title="Windscreen") stands a 4-wide
windscreen (along y from y) at the front edge x of a cowl whose top is z (the car's front is -x): two 1 x 1 plates on
the cowl carry two click hinges whose fingers sit at x, and the screen, a 1 x 4 x 3 clear panel on a 1 x 4 sill hung
from two hinges of its own, is set on them `rake` degrees back from upright (0 to 40). The screen's foot sits just ahead of x,
above the cowl. Center it on a 6-wide cab, its pillars beside it. Returns the id of the screen's copy.
"""

JOB = "cab"
FAMILY = "hinges"
SCALE = ("figure",)
STYLE = ("modern",)

PROVENANCE = """Emmet's own (session E4), written from general building knowledge: vans and sports cars in current sets
rake a clear panel or screen back on click hinges at the cowl (sets 60440 and 76918 show the look). Not derived from
any model file."""

# The view its render is taken from (scripts/render-techniques); iso shows a vehicle from behind.
VIEW = "left"

PARTS = ["44301b", "44302b", "3024", "3710", "60581"]


def _screen(color, glass):
    def screen(m):
        sill = m.add("3710", color, at=(0, 0, 1), id="sill")
        under = sorted(sill.connectors(kind="anti-stud"), key=lambda c: c.at[1])
        for k, a in enumerate((under[0], under[-1])):
            m.attach(
                "44302b", "Black", onto=a, using="stud 1", spin=1, id=f"hinge-{k + 1}"
            )
        m.attach("60581", glass, onto=sill.connectors(kind="stud"), id="glass")

    return screen


def build(m, x, y, z, rake=30, color="Red", glass="Trans-Clear", title="Windscreen"):
    """The hinge bases and the screen on them; returns the screen copy's id."""
    if not 0 <= rake <= 40:
        raise ValueError(
            f"hinged_windscreen takes a rake of 0 to 40 degrees, not {rake}"
        )
    name = title.lower().replace(" ", "-")
    with m.step(f"{title}: hinges"):
        bases = []
        for k, row in enumerate((y, y + 3)):
            pad = m.add("3024", color, at=(x + 2, row, z), id=f"{name}/pad-{k + 1}")
            bases.append(
                m.attach(
                    "44301b",
                    "Black",
                    onto=pad.connector("stud 1"),
                    spin=1,
                    id=f"{name}/hinge-{k + 1}",
                )
            )
    with m.step(f"{title}: screen"):
        # The fingers meet running opposite ways, so the screen comes in turned end for end: its second hinge goes on
        # the first base. A negative angle lifts its foot and leans the panel back.
        screen = m.submodel(f"{name}-screen", _screen(color, glass))
        copy = m.hinge(
            screen,
            onto=bases[0].connector("fingers 1"),
            using="hinge-2:fingers 1",
            angle=-rake,
            id=name,
        )
    return copy.id


def example(m):
    """A windscreen raked 30 degrees across the front of a 6-wide cab: pillars and sides beside it, its top under the
    roof's front edge."""
    from emmet_dsl import Brick, Plate, Tile

    with m.step("Floor and hood"):
        m.fill(Plate, "Red", at=(-3, 0, 0), size=(10, 6))
        m.fill(Tile, "Red", at=(-3, 0, 1), size=(3, 6))
    m.use("hinged_windscreen", x=0, y=1, z=1, rake=30, color="Red")
    with m.step("Cab sides"):
        for row in (0, 5):
            for k in range(4):
                m.add(Brick(1, 4), "Red", at=(2, row, 1 + 3 * k), rot=1)
    with m.step("Roof"):
        for row in (0, 5):
            m.add(Plate(1, 4), "Red", at=(2, row, 13), rot=1)
        m.fill(Plate, "Red", at=(1, 0, 14), size=(5, 6))
        m.fill(Tile, "Red", at=(1, 0, 15), size=(5, 6))
