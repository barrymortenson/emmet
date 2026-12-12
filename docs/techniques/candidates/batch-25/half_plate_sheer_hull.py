# SPDX-License-Identifier: Apache-2.0
"""Half-plate sheer hull: a ship's hull sides clad sideways in six-stud runs, each run hung half a plate higher than the
one before it from a low waist, so the top edge sweeps up toward the bow and the stern.

m.use("half_plate_sheer_hull", x, y, z, sections=3, width=6, rise="both", color="Reddish Brown", band="gunwale",
trim="Black", title="Hull sides") builds the two sides of a hull `sections` x 6 studs long (x to x + 6 x sections) and
`width` studs wide (6 or 8, y to y + width) on a deck of plates at z. Each side is a row of six-stud sections: a
section's core is either a 1 x 4 and a 1 x 2 brick with studs on the side (its side studs 1.75 plates up) or a 2 x 6 x
2/3 plate with four studs on its side (1.25 plates up), on plates that lift it, so every section's side studs sit half
a plate higher than its neighbor's toward the end it rises to. On each section's side studs hangs a 2 x 6 plate on its
side, faced with two 1 x 6 tiles. `rise` is where the sheer climbs: "both" (from a waist in the middle toward both
ends; `sections` odd, 3 to 7) or "bow" (from the stern at x toward the bow at the far end; 2 to 7). `band` is the
pattern of the facing: "gunwale" (the top tile in `trim`, a dark line that follows the sheer), "waterline" (the bottom
tile in `trim`), or "plain". Returns the z of the deck's top, where the deck between the sides is laid.
"""

from emmet_dsl import Plate, Rot

JOB = "hull"
FAMILY = "studs out"
SCALE = ("figure",)
STYLE = ("pirate",)

PROVENANCE = """Emmet's own (session E10), written from the method described in LEGO BrickLink 910059 Privateer Frigate
Fortuna (docs/techniques/sources.json s095). Not derived from any model file."""

PARTS = [
    "30414",
    "11211",
    "87609",
    "3795",
    "6636",
    "3666",
    "3460",
    "3958",
    "3036",
    "3033",
]

# A plate or tile on its side, long along x, its face to -y (the left) or +y (the right).
SIDE = {"left": Rot(y=-90, z=90), "right": Rot(y=-90, z=-90)}
RISES = ("both", "bow")
BANDS = ("gunwale", "waterline", "plain")
THICK = 0.4  # a plate's or tile's thickness, in studs


def _lifts(sections, rise):
    """How many half plates each section stands above the lowest."""
    if rise == "bow":
        return list(range(sections))
    mid = sections // 2
    return [abs(i - mid) for i in range(sections)]


def _side(m, x, y, z, side, lifts, color, faces, title):
    """One side, its face at y (to -y on the left, +y on the right): each section's lift plates, core, panel, and
    tiles."""
    rot = 3 if side == "left" else 1
    # Where a core 1 or 2 deep, and the panel and tiles, start across, from the face at y.
    if side == "left":
        core1, core2, panel, tile = y, y, y - THICK, y - 2 * THICK
    else:
        core1, core2, panel, tile = y - 1, y - 2, y, y + THICK
    for i, k in enumerate(lifts):
        sx = x + 6 * i
        with m.step(f"{title}, section {i + 1}: core"):
            zc = z
            # An even lift is a brick core on k/2 plates; an odd one a 2/3 plate core on (k + 1)/2 plates.
            shims = k // 2 if k % 2 == 0 else (k + 1) // 2
            for _ in range(shims):
                m.add("3666", color, at=(sx, core1, zc), rot=1)
                zc += 1
            if k % 2 == 0:
                m.add("30414", color, at=(sx, core1, zc), rot=rot)
                m.add("11211", color, at=(sx + 4, core1, zc), rot=rot)
                stud = zc + 1.75
            else:
                m.add("87609", color, at=(sx, core2, zc), rot=rot)
                stud = zc + 1.25
        with m.step(f"{title}, section {i + 1}: panel"):
            # The panel's lower row of anti-studs, half a stud up from its bottom edge, goes on the side studs.
            bottom = stud - 1.25
            m.add("3795", color, at=(sx, panel, bottom), rot=SIDE[side])
            for row, c in enumerate(faces):
                m.add("6636", c, at=(sx, tile, bottom + 2.5 * row), rot=SIDE[side])


def build(
    m,
    x,
    y,
    z,
    sections=3,
    width=6,
    rise="both",
    color="Reddish Brown",
    band="gunwale",
    trim="Black",
    title="Hull sides",
):
    """Both sides, section by section; returns the z of the deck's top."""
    if rise not in RISES:
        raise ValueError(
            f"half_plate_sheer_hull's rise is 'both' or 'bow', not {rise!r}"
        )
    if band not in BANDS:
        raise ValueError(
            f"half_plate_sheer_hull's band is 'gunwale', 'waterline', or 'plain', not {band!r}"
        )
    if width not in (6, 8):
        raise ValueError(f"half_plate_sheer_hull takes a width of 6 or 8, not {width}")
    low = 3 if rise == "both" else 2
    if not low <= sections <= 7 or (rise == "both" and sections % 2 == 0):
        raise ValueError(
            f"half_plate_sheer_hull takes {'an odd number of sections, 3' if rise == 'both' else '2'} to 7, "
            f"not {sections}"
        )
    faces = {
        "gunwale": (color, trim),
        "waterline": (trim, color),
        "plain": (color, color),
    }[band]
    lifts = _lifts(sections, rise)
    _side(m, x, y, z, "left", lifts, color, faces, f"{title}, left")
    _side(m, x, y + width, z, "right", lifts, color, faces, f"{title}, right")
    return z


def example(m):
    """A hull's sides five sections long on a deck, the gunwale sweeping up to both ends."""
    with m.step("Deck"):
        m.fill(Plate, "Reddish Brown", at=(0, 0, 0), size=(30, 6))
    m.use("half_plate_sheer_hull", x=0, y=0, z=1, sections=5)
