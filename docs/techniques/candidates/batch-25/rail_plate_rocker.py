# SPDX-License-Identifier: Apache-2.0
"""Rail plate rocker: a car's sill with a bright metal trim line, a row of rail plates whose rails stand out along the
bottom of the side and sideways cheese slopes on brackets over them, so a thin silver strip shows under the slopes.

m.use("rail_plate_rocker", x, y, z, length=8, side="left", color="Red", rail="Pearl Silver", trim="cheese",
title="Rocker") lays 1 x 2 plates with a door rail `length` studs along x from (x, y) on the chassis studs at z, along
the outer row y, their rails standing out to the side ("left" faces -y, "right" faces +y), and on them 1 x 2 - 1 x 2
brackets whose upright faces look out the same way. `trim` is what covers the brackets' side studs over the rail:
"cheese" (a 1 x 1 cheese slope on each stud, falling inward toward the rail, so the sill tucks in), or "tile" (a 1 x 2
tile on each bracket, a flat panel standing straight over the rail). `rail` is the rails' color, `color` the body's.
`length` is even, 2 to 16. The bracket plates take the side wall or the doors on their studs. Returns the z of the
bracket plates' top.
"""

JOB = "vehicle side"
FAMILY = "studs out"
SCALE = ("figure",)
STYLE = ("modern", "classic")

PROVENANCE = """Emmet's own (session E10), written from the method described in Six-Wide: How to Fit a Minifig in a
Custom Car (docs/techniques/sources.json s112). Not derived from any model file."""

PARTS = ["32028", "99780", "54200", "3069b"]

TRIMS = ("cheese", "tile")
RAIL = 0.45  # how far a door rail stands out past its plate


def build(
    m,
    x,
    y,
    z,
    length=8,
    side="left",
    color="Red",
    rail="Pearl Silver",
    trim="cheese",
    title="Rocker",
):
    """The rail plates, the brackets on them, and the slopes or tiles; returns the z of the bracket plates' top."""
    if length < 2 or length > 16 or length % 2:
        raise ValueError(
            f"rail_plate_rocker takes an even length of 2 to 16, not {length}"
        )
    if side not in ("left", "right"):
        raise ValueError(f"rail_plate_rocker's side is 'left' or 'right', not {side!r}")
    if trim not in TRIMS:
        raise ValueError(
            f"rail_plate_rocker's trim is 'cheese' or 'tile', not {trim!r}"
        )
    out = "-y" if side == "left" else "+y"
    # Both parts face +x at rot 0; rot 3 turns them to -y, rot 1 to +y. What stands past the row on the left moves
    # the footprint's corner out by as much.
    rot, spin = (3, 3) if side == "left" else (1, 1)
    rail_y = y - RAIL if side == "left" else y
    bracket_y = y - 0.2 if side == "left" else y
    with m.step(f"{title}: rail plates"):
        for a in range(0, length, 2):
            m.add("32028", rail, at=(x + a, rail_y, z), rot=rot)
    with m.step(f"{title}: brackets"):
        brackets = [
            m.add("99780", color, at=(x + a, bracket_y, z + 1), rot=rot)
            for a in range(0, length, 2)
        ]
    with m.step(f"{title}: {'slopes' if trim == 'cheese' else 'tiles'}"):
        for b in brackets:
            studs = b.connectors(kind="stud", facing=out)
            if trim == "tile":
                m.attach("3069b", color, onto=studs)
            else:
                for s in studs:
                    m.attach("54200", color, onto=s, spin=spin)
    return z + 2


def example(m):
    """Both sills of a 6-wide car, 8 long, on its chassis plate."""
    from emmet_dsl import Plate

    with m.step("Chassis"):
        m.fill(Plate, "Black", at=(0, 0, 0), size=(8, 6))
    m.use("rail_plate_rocker", x=0, y=0, z=1, side="left")
    m.use("rail_plate_rocker", x=0, y=5, z=1, side="right")
