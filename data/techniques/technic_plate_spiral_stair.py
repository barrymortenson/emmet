# SPDX-License-Identifier: Apache-2.0
"""Technic plate spiral stair: a light, open spiral stair of thin fanned treads, 1 x 5 rotor plates stacked on round
plates and each turned a little further round the stud they share.

m.use("technic_plate_spiral_stair", x, y, z, steps=10, turn=36, hand="left", start="+x", rise=2, pattern="plain",
color="Reddish Brown", second="Dark Tan", spacer="Black", title="Spiral stair") builds a spiral round the stud of cell
(x, y) at height z (a floor's stud): `steps` treads (2 to 24), each a Technic Rotor 2 Blade with 4 Studs (32124, a
plate 1 x 5 with rounded ends) held by its second stud on that axis, so 3.5 studs of it reach out from the axis and
a stud's stub back past it. The first lies on the floor pointing `start` ("+x", "-x", "+y", or "-y"); each next one
stands on round plates 1 x 1 (1 for a rise of 2 plates, 2 for 3) on the axis and is turned `turn` degrees (30 to 45)
further round, counterclockwise from above for hand "left", clockwise for "right". pattern colors the treads: "plain"
(all `color`) or "alternate" (`color` and `second` in turn). Lean the outer ends against a wall, or tie the top tread
to the floor above. It keeps clear the walk over each tread's outer end. Returns the z of the top tread's top, with
.angle (the top tread's heading, degrees counterclockwise from +x).
"""

import math

from emmet_dsl import Rot, frame
from emmet_dsl.core import HEADROOM, fit, in_steps

JOB = "stairs"
FAMILY = "Technic"
SCALE = ("figure",)
STYLE = ("town", "fantasy")

PROVENANCE = """Emmet's own (session E10), written from the method described in LEGO Creator Expert review: 10270
Bookshop - The techniques and Review: 10270 Bookshop (docs/techniques/sources.json s003, s004). Not derived from any
model file."""

PARTS = ["32124", "6141"]

TREAD = (1.0, 5.0, 1.0)  # the tread's footprint at rot=0: along y
PIVOT = (0.5, 1.5, 0.0)  # its second stud, from that corner: the axis it turns on
HEADING = {"+x": 0, "+y": 90, "-x": 180, "-y": 270}


def _corner(size, point, rot, target):
    """The footprint corner that puts `point` (from the part's corner at rot=0) on `target`, turned by `rot`."""
    r = frame.rotation(rot.x, rot.y, rot.z)
    scale = (1.0, 1.0, 0.4)  # plates to studs, so the turn works in one unit

    def turn(p):
        q = [p[i] * scale[i] for i in range(3)]
        return [sum(r[i][k] * q[k] for k in range(3)) for i in range(3)]

    corners = [
        turn((a, b, c))
        for a in (0, size[0])
        for b in (0, size[1])
        for c in (0, size[2])
    ]
    low = [min(c[i] for c in corners) for i in range(3)]
    p = turn(point)
    return tuple(target[i] - (p[i] - low[i]) / scale[i] for i in range(3))


def build(
    m,
    x,
    y,
    z,
    steps=10,
    turn=36,
    hand="left",
    start="+x",
    rise=2,
    pattern="plain",
    color="Reddish Brown",
    second="Dark Tan",
    spacer="Black",
    title="Spiral stair",
):
    """The treads and spacers, bottom up; returns the z of the top tread's top."""
    if not 2 <= steps <= 24:
        raise ValueError(f"technic_plate_spiral_stair takes 2 to 24 steps, not {steps}")
    if not 30 <= turn <= 45:
        raise ValueError(
            f"technic_plate_spiral_stair: turn is 30 to 45 degrees a step, not {turn}"
        )
    if hand not in ("left", "right") or start not in HEADING:
        raise ValueError(
            'technic_plate_spiral_stair: hand is "left" or "right", start "+x", "-x", "+y", or "-y"'
        )
    if rise not in (2, 3):
        raise ValueError(
            f"technic_plate_spiral_stair: rise is 2 or 3 plates, not {rise}"
        )
    if pattern not in ("plain", "alternate"):
        raise ValueError(
            f'technic_plate_spiral_stair: pattern is "plain" or "alternate", not {pattern!r}'
        )
    px, py = x + 0.5, y + 0.5
    sign = 1 if hand == "left" else -1
    boxes, treads = [], []
    heading = HEADING[start]
    for k in range(steps):
        heading = HEADING[start] + sign * turn * k
        zk = z + rise * k
        # The tread lies along +y at rot=0, so a heading of h degrees from +x is a turn of h - 90.
        rot = Rot(z=heading - 90)
        tint = color if pattern == "plain" or k % 2 == 0 else second
        actions = []
        if k:
            actions += [
                (1, lambda zs=zs: m.add("6141", spacer, at=(px - 0.5, py - 0.5, zs)))
                for zs in range(zk - rise + 1, zk)
            ]
        actions.append(
            (
                1,
                lambda rot=rot, zk=zk, tint=tint: treads.append(
                    m.add(
                        "32124",
                        tint,
                        at=_corner(TREAD, PIVOT, rot, (px, py, zk)),
                        rot=rot,
                    )
                ),
            )
        )
        in_steps(m, f"{title}, step {k + 1}", actions)
        # Where a foot goes: small squares over the tread's outer studs, 2 and 3 studs out along its heading.
        a = math.radians(heading)
        for r in (2.0, 3.0):
            cx, cy = px + r * math.cos(a), py + r * math.sin(a)
            boxes.append(
                ((cx - 0.3, cy - 0.3, zk + 1), (cx + 0.3, cy + 0.3, zk + 1 + HEADROOM))
            )
    m.keep_clear(boxes, f"a figure climbing {title}")
    # figure_clearance judges a part turned off the quarter turns by the axis-aligned box round each of its proxy
    # boxes, which for a tread at 36 degrees covers the tread below's outer end; the treads themselves stand clear.
    m.allow(
        "figure_clearance",
        treads,
        "each tread is turned off the stud grid, and the check measures it by the square box around it; "
        "the tread itself stands clear of the walk over the tread below",
    )
    return fit(z + rise * (steps - 1) + 1, angle=heading % 360)


def example(m):
    """Ten treads turning a full circle round a stud of a small floor."""
    from emmet_dsl import Plate

    with m.step("Floor"):
        m.fill(Plate, "Dark Bluish Gray", at=(0, 0, 0), size=(8, 8))
    m.use("technic_plate_spiral_stair", x=4, y=4, z=1)
