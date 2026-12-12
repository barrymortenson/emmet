# SPDX-License-Identifier: Apache-2.0
"""Smoking chimney plume: brick-built smoke rising from a chimney, a puffy cloud of domes or a thin drifting wisp, to
set on any stack's top stud.

m.use("smoking_chimney_plume", x, y, z, style="cloud", puffs=3, drift="+x", color="White", shade="Light Bluish Gray",
title="Smoke") builds smoke on one stud at height z, the stud of cell (x, y) (a pot's round brick, a jumper on a cap).
style "cloud" stacks `puffs` puffs (1 to 5), each a round plate 2 x 2 with one center stud under a Cylinder 2 x 2 with
Dome Top, each dome and each plate after the first set by a quarter anti-stud on the center stud under it, so the cloud
leans a stud a puff toward `drift` ("+x", "-x", "+y", or "-y") as it zigzags, and crowns it with a round plate carrying
two ice cream scoops, the billow at the top; colors run `color`, `shade` in turn. style "wisp" is a thin trail of round
plates 1 x 1 and jumper plates 1 x 2, `puffs` × 2 of them, each jumper half a stud further to `drift`, ending in a round
plate. Returns the z of the plume's top.
"""

JOB = "chimney"
FAMILY = "round parts"
SCALE = ("figure",)
STYLE = ("town", "fantasy")

PROVENANCE = """Emmet's own (session E10), written from the methods described in It's a Smokeshow! Ten LEGO Smoke
Techniques and How to Build a LEGO Cottage in the Most Illegal Way Possible (docs/techniques/sources.json s023,
s024). Not derived from any model file."""

PARTS = ["18674", "30367c", "4032a", "6254", "6141", "15573"]

DRIFT = {"+x": (1, 0), "-x": (-1, 0), "+y": (0, 1), "-y": (0, -1)}


def _shift(cx, cy, dx, dy, side):
    """A center moved half a stud along the drift (dx, dy) and `side` across it."""
    return (cx + 0.5 * dx, cy + side) if dx else (cx + side, cy + 0.5 * dy)


def build(
    m,
    x,
    y,
    z,
    style="cloud",
    puffs=3,
    drift="+x",
    color="White",
    shade="Light Bluish Gray",
    title="Smoke",
):
    """The plume, bottom up; returns the z of its top."""
    if style not in ("cloud", "wisp"):
        raise ValueError(
            f'smoking_chimney_plume: style is "cloud" or "wisp", not {style!r}'
        )
    if drift not in DRIFT:
        raise ValueError(
            f'smoking_chimney_plume: drift is "+x", "-x", "+y", or "-y", not {drift!r}'
        )
    if not 1 <= puffs <= 5:
        raise ValueError(f"smoking_chimney_plume takes 1 to 5 puffs, not {puffs}")
    dx, dy = DRIFT[drift]
    cx, cy = x + 0.5, y + 0.5  # the stud the plume stands on
    shades = (color, shade)
    if style == "cloud":
        for k in range(puffs):
            with m.step(f"{title}, puff {k + 1}"):
                tint = shades[k % 2]
                side = 0.5 if k % 2 == 0 else -0.5
                if k:
                    # The plate on the dome's stud by one of its quarter anti-studs: half a stud on along drift.
                    cx, cy = _shift(cx, cy, dx, dy, -side)
                m.add("18674", tint, at=(cx - 1, cy - 1, z))
                # The dome on the plate's center stud by a quarter anti-stud too: half a stud along drift, and
                # half a stud across it one way, then the other, so the cloud leans along drift as it zigzags.
                cx, cy = _shift(cx, cy, dx, dy, side)
                m.add("30367c", tint, at=(cx - 1, cy - 1, z + 1))
                z += 4
        with m.step(f"{title}: billow"):
            m.add("4032a", color, at=(cx - 1, cy - 1, z))
            for sx, sy in ((-0.5, -0.5), (0.5, 0.5)):
                m.add("6254", color, at=(cx + sx - 0.5, cy + sy - 0.567, z + 1))
        return z + 1 + 4.025
    for k in range(puffs):
        with m.step(f"{title}, wisp {k + 1}"):
            tint = shades[k % 2]
            m.add("6141", tint, at=(cx - 0.5, cy - 0.5, z))
            # The jumper's end on the round plate, its middle stud half a stud along drift.
            if dx:
                m.add(
                    "15573",
                    tint,
                    at=(cx - 0.5 if dx > 0 else cx - 1.5, cy - 0.5, z + 1),
                    rot=1,
                )
            else:
                m.add(
                    "15573",
                    tint,
                    at=(cx - 0.5, cy - 0.5 if dy > 0 else cy - 1.5, z + 1),
                )
            cx, cy = cx + 0.5 * dx, cy + 0.5 * dy
            z += 2
    with m.step(f"{title}: wisp top"):
        m.add("6141", color, at=(cx - 0.5, cy - 0.5, z))
    return z + 1


def example(m):
    """A chimney pot with a puffy cloud of smoke, and one with a thin wisp."""
    with m.step("Pots"):
        m.add("3020", "Dark Bluish Gray", at=(0, 0, 0))
        m.add("3062b", "Dark Orange", at=(0, 0, 1))
        m.add("3062b", "Dark Orange", at=(0, 3, 1))
    m.use("smoking_chimney_plume", x=0, y=0, z=4)
    m.use(
        "smoking_chimney_plume",
        x=0,
        y=3,
        z=4,
        style="wisp",
        puffs=4,
        drift="+y",
        title="Wisp",
    )
