# SPDX-License-Identifier: Apache-2.0
"""Road plate lane dressing: current City road plates with each 2 x 4 cutout filled for a job, so a plain road reads
as a busy street: center-line dashes or a planted median, speed bumps across the lanes, drains at the curb, and curved
ramps down to the table at the ends.

m.use("road_plate_lane_dressing", x, y, z, plates=1, center="dashes", bumps=True, drains=True, ramps=True,
road="Dark Bluish Gray", line="White", bump="Yellow", planting="Green", title="Street") lays `plates` road plates
(69958, 16 x 16 studs and 2 plates tall, 1 to 3) end to end along x from (x, y), their bottom at z on studs, and fills
their recessed cutouts. The two cutouts on the center line of each plate take `center`: "dashes" a 2 x 4 tile in
`line`, a dash of the center line; "median" two 2 x 4 plates in `road` and a 2 x 4 plate in `planting` on top, a
raised planted island. The cutouts across each lane take a yellow 2 x 4 double slope as a speed bump (bumps=True) or a
plain tile. The half cutouts at the curb edges take a 1 x 2 grille tile and a 1 x 2 tile, a drain (drains=True), or a
1 x 4 tile; where two plates meet, the two half cutouts make one, filled by a 2 x 4 tile that joins the plates. ramps
puts two 5 x 8 curved ramps (71771) at each end, sloping from the road's surface down to the table, so cars can drive
on. The street keeps clear the space a figure or a car needs above its lanes. Returns the z of the road's surface.
"""

from emmet_dsl.core import in_steps

JOB = "road"
FAMILY = "plates"
SCALE = ("figure",)
STYLE = ("town", "modern")

PROVENANCE = """Emmet's own (session E10), written from the method described in LEGO City review and MOCs: 60304 Road
Plates and How to Make Curbs for Your Modular City (docs/techniques/sources.json s067, s068). Not derived from any model
file."""

PARTS = ["69958", "71771", "87079", "3299", "3020", "2412b", "3069b", "2431"]

SIZE = 16
HEADROOM = (
    15  # plates of clear space over the road: a figure with a hat and a brick to spare
)


def build(
    m,
    x,
    y,
    z,
    plates=1,
    center="dashes",
    bumps=True,
    drains=True,
    ramps=True,
    road="Dark Bluish Gray",
    line="White",
    bump="Yellow",
    planting="Green",
    title="Street",
):
    """The road plates, the cutouts' fills, then the ramps; returns the surface's z."""
    if not 1 <= plates <= 3:
        raise ValueError(
            f"road_plate_lane_dressing lays 1 to 3 road plates, not {plates}"
        )
    if center not in ("dashes", "median"):
        raise ValueError(
            f'road_plate_lane_dressing: center is "dashes" or "median", not {center!r}'
        )
    floor = z + 1  # the cutouts' recessed studs
    with m.step(f"{title}: road plates"):
        for k in range(plates):
            m.add("69958", road, at=(x + SIZE * k, y, z))

    fills = []
    for k in range(plates):
        px = x + SIZE * k
        for cx in (2, 10):
            at = (px + cx, y + 7, floor)
            if center == "dashes":
                fills.append((1, lambda at=at: m.add("87079", line, at=at, rot=1)))
            else:
                fills.append(
                    (
                        3,
                        lambda at=at: [
                            m.add("3020", road, at=at, rot=1),
                            m.add("3020", road, at=(at[0], at[1], at[2] + 1), rot=1),
                            m.add(
                                "3020", planting, at=(at[0], at[1], at[2] + 2), rot=1
                            ),
                        ],
                    )
                )
        for cy in (2, 10):
            at = (px + 7, y + cy, floor)
            if bumps:
                fills.append((1, lambda at=at: m.add("3299", bump, at=at)))
            else:
                fills.append((1, lambda at=at: m.add("87079", road, at=at)))
        for cx in (2, 10):
            for cy in (0, 15):
                at = (px + cx, y + cy, floor)
                if drains and cx == 2:
                    fills.append(
                        (
                            2,
                            lambda at=at: [
                                m.add("2412b", road, at=at, rot=1),
                                m.add(
                                    "3069b", road, at=(at[0] + 2, at[1], at[2]), rot=1
                                ),
                            ],
                        )
                    )
                else:
                    fills.append((1, lambda at=at: m.add("2431", road, at=at, rot=1)))
    # The half cutouts at the plates' ends: a 1 x 4 tile at the road's two ends, a 2 x 4 tile where plates meet.
    for k in range(plates + 1):
        ex = x + SIZE * k
        for cy in (2, 10):
            if k in (0, plates):
                at = (ex if k == 0 else ex - 1, y + cy, floor)
                fills.append((1, lambda at=at: m.add("2431", road, at=at)))
            else:
                fills.append(
                    (1, lambda at=(ex - 1, y + cy, floor): m.add("87079", road, at=at))
                )
    in_steps(m, f"{title}: cutouts", fills)

    if ramps:
        with m.step(f"{title}: ramps"):
            for cy in (0, 8):
                m.add("71771", road, at=(x - 5, y + cy, z), rot=2)
                m.add("71771", road, at=(x + SIZE * plates, y + cy, z), rot=0)
    m.keep_clear(
        ((x, y + 1, z + 3), (x + SIZE * plates, y + 7, z + 2 + HEADROOM)),
        "a figure or a car in the near lane",
    )
    m.keep_clear(
        ((x, y + 9, z + 3), (x + SIZE * plates, y + 15, z + 2 + HEADROOM)),
        "a figure or a car in the far lane",
    )
    return z + 2


def example(m):
    """One dressed road plate with ramps at both ends, on a baseplate."""
    with m.step("Baseplate"):
        m.add("3811", "Green", at=(-8, -8, 0))
    m.use("road_plate_lane_dressing", x=0, y=0, z=0.5)
