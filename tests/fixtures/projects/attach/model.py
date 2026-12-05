# SPDX-License-Identifier: AGPL-3.0-or-later
from typing import Literal

from emmet_dsl import Model, model


def lid(m):
    m.add("44302b", "Light Bluish Gray", at=(0, 0, 0), id="top")
    m.add("3023b", "Trans-Clear", at=(0, 0, 1), id="glass")


def panel(m):
    m.add("3020", "Red", at=(0, 0, 0), id="plate")


@model
def attach(
    case: Literal[
        "tile", "light", "clip", "clip45", "panel", "hinge", "mismatch"
    ] = "tile",
):
    """Placement by connection (tests/it/tests/dsl_attach.rs, session E3): each case builds on a 4 x 6 plate, every
    piece put on by its connectors, and validates clean."""
    m = Model()
    base = m.add("3032", "Light Bluish Gray", at=(0, 0, 0), id="base")
    if case == "tile":
        bracket = m.attach("99780", "Blue", onto=base.connector("stud 1"), id="bracket")
        m.attach(
            "3069b", "Red", onto=bracket.connectors(kind="stud", facing="+x"), id="tile"
        )
    elif case == "light":
        side = m.attach("87087", "Blue", onto=base.connector("stud 1"), id="side")
        m.attach("6141", "Trans-Clear", onto=side.connector("stud 1"), id="light")
    elif case in ("clip", "clip45"):
        clip = m.attach("11476", "Black", onto=base.connector("stud 1"), id="clip")
        m.attach(
            "87994",
            "Black",
            onto=clip.connector("clip 1"),
            spin=45 if case == "clip45" else 0,
            id="bar",
        )
    elif case == "panel":
        side = m.attach("30414", "Blue", onto=base.connector("stud 1"), id="side")
        studs = side.connectors(kind="stud", facing="+x")
        m.mount(
            m.submodel("panel", panel),
            onto=studs[:2],
            using=["plate:anti-stud 1", "plate:anti-stud 2"],
            id="panel",
        )
    elif case == "hinge":
        hinge = m.attach(
            "44301b", "Light Bluish Gray", onto=base.connector("stud 1"), id="hinge"
        )
        m.hinge(
            m.submodel("lid", lid),
            onto=hinge.connector("fingers 1"),
            using="top:fingers 1",
            angle=-30,
            id="lid",
        )
    else:
        clip = m.attach("11476", "Black", onto=base.connector("stud 1"), id="clip")
        m.attach("3069b", "Red", onto=clip.connector("clip 1"), id="tile")
    return m
