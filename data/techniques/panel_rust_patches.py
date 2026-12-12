# SPDX-License-Identifier: Apache-2.0
"""Panel rust patches: a tiled body surface treated as separate sheets, a few of them rusted in browns and dark orange
while the rest keep a faded base color, the rust kept to a few panels near the ends rather than scattered.

m.use("panel_rust_patches", x, y, z, length=8, depth=4, color="Sand Blue", rust=("Dark Orange", "Reddish Brown",
"Dark Brown"), patches=2, style="creep", seed=1, title="Body panels") covers the length x depth rectangle whose
corner is (x, y), on a stud surface whose top is at z (a hood, a roof, a truck bed's sides laid flat, a hull deck),
with 2 x 2 tiles (3068b) in panels two studs wide running along y, one panel every two studs of length. `patches` of
the panels (0 to half of them) rust, picked by seed and three times as likely at the two ends (where wheels, doors,
and corners take the weather) as in the middle. style: "creep" rusts a chosen panel from its front edge (-y) back, a
tile or more deep, its last rusted tile a lighter brown, the way rust climbs from a sill; "whole" turns the whole
panel to rust, like a replaced door from a scrapyard. Each rusted tile takes one of `rust` in turn. length is 4 to
24 and depth 2 to 12, both even. Returns the z of the top.
"""

import random

from emmet_dsl.core import in_steps

JOB = "color texture"
FAMILY = "tiles"
SCALE = ("figure",)
STYLE = ("town", "modern")

PROVENANCE = """Emmet's own (session E10), written from the method described in Brick-Built Patina: My Experience
Distressing LEGO Vehicles (docs/techniques/sources.json s131). Not derived from any model file."""

PARTS = ["3068b"]


def build(
    m,
    x,
    y,
    z,
    length=8,
    depth=4,
    color="Sand Blue",
    rust=("Dark Orange", "Reddish Brown", "Dark Brown"),
    patches=2,
    style="creep",
    seed=1,
    title="Body panels",
):
    """The panels' tiles; returns the z of the top."""
    if length % 2 or depth % 2 or not (4 <= length <= 24 and 2 <= depth <= 12):
        raise ValueError(
            f"panel_rust_patches' length is an even 4 to 24 and depth an even 2 to 12, not "
            f"{length} x {depth}"
        )
    panels = length // 2
    if not 0 <= patches <= panels // 2:
        raise ValueError(
            f"panel_rust_patches' patches is 0 to {panels // 2} for a length of {length}, not {patches}"
        )
    if style not in ("creep", "whole"):
        raise ValueError(
            f"panel_rust_patches' style is 'creep' or 'whole', not {style!r}"
        )
    if not rust:
        raise ValueError("panel_rust_patches needs at least one rust color")
    rng = random.Random(seed)
    weights = {p: (3 if p in (0, panels - 1) else 1) for p in range(panels)}
    chosen = set()
    while len(chosen) < patches:
        pool = [p for p in range(panels) if p not in chosen]
        chosen.add(rng.choices(pool, [weights[p] for p in pool])[0])
    tiles = depth // 2
    k = 0
    for p in range(panels):
        if p in chosen:
            reach = (
                tiles if style == "whole" else rng.randint(1, max(1, (tiles + 1) // 2))
            )
        else:
            reach = 0
        acts = []
        for t in range(tiles):
            if t < reach:
                # The rust colors in turn; a creeping patch's last tile is the lightest of them, its edge.
                tint = (
                    rust[k % len(rust)]
                    if not (style == "creep" and t == reach - 1)
                    else rust[0]
                )
                k += 1
            else:
                tint = color
            acts.append(
                (
                    1,
                    lambda p=p, t=t, tint=tint: m.add(
                        "3068b", tint, at=(x + 2 * p, y + 2 * t, z)
                    ),
                )
            )
        in_steps(m, f"{title}, panel {p + 1}", acts)
    return z + 1


def example(m):
    """A truck bonnet's worth of faded panels, two of them rusting."""
    with m.step("Base"):
        m.add("3832", "Black", at=(0, 0, 0), rot=1)
        m.add("3832", "Black", at=(0, 2, 0), rot=1)
        m.add("3832", "Black", at=(0, 4, 0), rot=1)
    m.use("panel_rust_patches", x=0, y=0, z=1, length=10, depth=6, patches=2)
