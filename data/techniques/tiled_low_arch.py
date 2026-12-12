# SPDX-License-Identifier: Apache-2.0
"""Tiled low arch: one axle of a 6-wide car under the low, round-ended 4 x 2.5 x 2 mudguard, tiled straight over so the
fender's top is smooth and runs on into the bodywork, with no studs showing.

m.use("tiled_low_arch", x, y, z, top="smooth", color="Red", stripe="White", chassis="Black", rim="Light Bluish Gray",
title="Arch") stands one axle of a vehicle 6 studs wide (y to y + 6) on the ground at height z, the axle 2 studs long
from x (the front is -x): two wheel-pin plates under a 4 x 8 spine plate, a 14 mm rim and 21 mm tire on each pin, and
over each tire the 4 x 2.5 x 2 mudguard with rounded ends (35789). Every stud on each mudguard gets a tile, raised on a
plate or a brick where the stud sits low, so the whole arch is flush a plate over its crown (1 x 2 pieces where two
studs side by side sit at one height, else 1 x 1). `top` is the tiling's pattern: "smooth" (every tile in `color`) or
"stripe" (the outer row's tiles in `stripe`, a thin line along the fender's crest). Call it once for each axle. Returns
the z of the spine's top, the deck the body's floor goes on; the tiled crowns are 6 plates above it.
"""

from emmet_dsl import Plate

JOB = "wheel"
FAMILY = "vehicle parts"
SCALE = ("figure",)
STYLE = ("modern",)

PROVENANCE = """Emmet's own (session E10), written from the method described in LEGO Speed Champions 76916 Porsche 963,
77241 Honda S2000, and Six-Wide: How to Fit a Minifig in a Custom Car (docs/techniques/sources.json s110, s111, s112).
Not derived from any model file."""

PARTS = [
    "4488",
    "11208",
    "11209",
    "35789",
    "3035",
    "3024",
    "3023b",
    "3005",
    "3070b",
    "3069b",
]

TIRE = 26.25 / 8  # the tire's radius in plates
OUT_LEFT = (0, 0, 1, 0, 1, 0, -1, 0, 0)
OUT_RIGHT = (0, 0, -1, 0, 1, 0, 1, 0, 0)
FLARE = 0.492  # how far the mudguard's lip stands past the body's side
TOPS = ("smooth", "stripe")


def _raw(m, part, color, c, turn):
    """A part placed by its LDraw origin at the DSL point c (studs, studs, plates)."""
    x, y, z = c
    return m.add_raw(part, color, (20 * y, -8 * z, -20 * x, *turn))


# By how many plates a stack must rise, the part under its tile: 1 x 1 and 1 x 2 (None: the tile alone).
FILLERS = {1: (None, None), 2: ("3024", "3023b"), 4: ("3005", "3004")}


def _runs(studs):
    """The mudguard's studs as runs of one or two side by side along x, in the same row at the same height."""
    groups = {}
    for s in studs:
        groups.setdefault((round(s.at[1], 2), round(s.at[2], 2)), []).append(s)
    out = []
    for (_, zz), row in sorted(groups.items()):
        row.sort(key=lambda s: s.at[0])
        k = 0
        while k < len(row):
            if k + 1 < len(row) and abs(row[k + 1].at[0] - row[k].at[0] - 1) < 0.01:
                out.append((zz, row[k : k + 2]))
                k += 2
            else:
                out.append((zz, row[k : k + 1]))
                k += 1
    return out


def _tile_over(m, guard, color, crest, outward, title):
    """Fillers and tiles on one mudguard's studs, all flush a plate over its crown."""
    studs = guard.connectors(kind="stud")
    top = max(s.at[2] for s in studs) + 1
    # The outer row, along the flare: the studs farthest out to the side.
    outer = (min if outward < 0 else max)(s.at[1] for s in studs)
    runs = _runs(studs)
    stacks = []
    with m.step(f"{title}: fillers on the arch"):
        for zz, run in runs:
            filler = FILLERS[round(top - zz)][len(run) - 1]
            on = run
            if filler:
                h = m.attach(filler, color, onto=run if len(run) > 1 else run[0])
                on = h.connectors(kind="stud", facing="+z")
            stacks.append((run, on))
    with m.step(f"{title}: tiles on the arch"):
        for run, on in stacks:
            edge = abs(run[0].at[1] - outer) < 0.01
            m.attach(
                "3069b" if len(on) > 1 else "3070b",
                crest if edge else color,
                onto=on if len(on) > 1 else on[0],
            )


def build(
    m,
    x,
    y,
    z,
    top="smooth",
    color="Red",
    stripe="White",
    chassis="Black",
    rim="Light Bluish Gray",
    title="Arch",
):
    """The axle, the spine, the mudguards, and their tiles; returns the z of the spine's top."""
    if top not in TOPS:
        raise ValueError(f"tiled_low_arch's top is 'smooth' or 'stripe', not {top!r}")
    crest = stripe if top == "stripe" else color
    deck = z + 4  # the wheel-pin plates' top: the tires stand on z
    with m.step(f"{title}: axle"):
        m.add("4488", "Light Bluish Gray", at=(x, y + 0.3, deck - 2), rot=2)
        m.add("4488", "Light Bluish Gray", at=(x, y + 3, deck - 2), rot=0)
        for cy, turn in ((y + 0.375, OUT_LEFT), (y + 6 - 0.375, OUT_RIGHT)):
            _raw(m, "11208", rim, (x + 1, cy, z + TIRE), turn)
            _raw(m, "11209", "Black", (x + 1, cy, z + TIRE), turn)
    with m.step(f"{title}: spine"):
        m.add(Plate(4, 8), chassis, at=(x - 3, y + 1, deck), rot=1)
    with m.step(f"{title}: mudguards"):
        left = m.add("35789", color, at=(x - 1, y - FLARE, deck - 1), rot=3)
        right = m.add("35789", color, at=(x - 1, y + 4, deck - 1), rot=1)
    for side, guard, outward in (("left", left, -1), ("right", right, 1)):
        _tile_over(m, guard, color, crest, outward, f"{title}, {side}")
    return deck + 1


def example(m):
    """A front axle with its arches tiled over and a white stripe along their crests."""
    m.use("tiled_low_arch", x=0, y=0, z=0, top="stripe", color="Red", stripe="White")
