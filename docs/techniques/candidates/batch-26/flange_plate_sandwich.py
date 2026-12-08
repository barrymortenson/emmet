# SPDX-License-Identifier: Apache-2.0
"""Flange plate sandwich: a thin, stiff beam of stacked plates, their joints staggered so no two layers part at the
same place, the full width only at the top and bottom like an I-beam's flanges, a narrow web between.

m.use("flange_plate_sandwich", x, y, z, length=16, width=4, layers=5, section="flanged", color="Dark Bluish Gray",
flange="Light Bluish Gray", title="Sandwich beam") stacks `layers` (3 to 8) plate layers along x from (x, y, z),
`width` (2, 4, or 6) studs across. Each layer starts with a piece of its own length (none, 4, 2, 6 in turn) and runs
on in the longest plates, so its joints miss the ones in the layers next to it. section: "flanged" makes the outer
layers (two at each face when there are five or more, else one) full width, in `flange`, and the layers between them
a web 2 studs wide down the middle, in `color`: most of the plates where they stiffen most, for a floor, deck, or
wing spar that must stay thin; "solid" makes every layer full width, all in `color` but the outer ones in `flange`.
A width of 2 is always solid. length is 8 to 32, even. Returns the z of the top.
"""

from emmet_dsl import Plate
from emmet_dsl.core import in_steps

JOB = "strength"
FAMILY = "plates"
SCALE = ("any",)
STYLE = ("any",)

PROVENANCE = """Emmet's own (session E10), written from the method described in Beam Me Up! Flexing With LEGO
Technic Beams (docs/techniques/sources.json s136). Not derived from any model file."""

PARTS = [
    "3034",
    "3020",
    "3795",
    "3832",
    "2445",
    "3035",
    "3031",
    "3032",
    "3030",
    "3029",
    "3036",
    "3958",
    "3033",
    "3028",
    "3027",
    "3022",
    "3021",
]

FIRSTS = [None, 4, 2, 6]
SIZES = {2: (2, 3, 4, 6, 8, 10, 12), 4: (2, 4, 6, 8, 10, 12), 6: (2, 4, 6, 8, 10, 12)}


def _pieces(length, first, sizes):
    out, left = ([first] if first else []), length - (first or 0)
    while left:
        k = max(s for s in sizes if s <= left and s <= 8)
        out.append(k)
        left -= k
    return out


def build(
    m,
    x,
    y,
    z,
    length=16,
    width=4,
    layers=5,
    section="flanged",
    color="Dark Bluish Gray",
    flange="Light Bluish Gray",
    title="Sandwich beam",
):
    """The layers, bottom up; returns the z of the top."""
    if length % 2 or not 8 <= length <= 32:
        raise ValueError(
            f"flange_plate_sandwich's length is an even 8 to 32, not {length}"
        )
    if width not in (2, 4, 6):
        raise ValueError(f"flange_plate_sandwich's width is 2, 4, or 6, not {width}")
    if not 3 <= layers <= 8:
        raise ValueError(f"flange_plate_sandwich takes 3 to 8 layers, not {layers}")
    if section not in ("flanged", "solid"):
        raise ValueError(
            f"flange_plate_sandwich's section is 'flanged' or 'solid', not {section!r}"
        )
    face = 2 if layers >= 5 else 1
    for k in range(layers):
        outer = k < face or k >= layers - face
        wide = outer or section == "solid" or width == 2
        w = width if wide else 2
        yy = y if wide else y + (width - 2) / 2
        tint = flange if outer else color
        acts, a = [], x
        for n in _pieces(length, FIRSTS[k % 4], SIZES[w]):
            # Plate(w, n) is w across and n along: its long side along y at rot 0, so a quarter turn lays it along x
            # (a square one needs none).
            acts.append(
                (
                    1,
                    lambda a=a, n=n, w=w, yy=yy, tint=tint, k=k: m.add(
                        Plate(min(w, n), max(w, n)),
                        tint,
                        at=(a, yy, z + k),
                        rot=1 if n > w else 0,
                    ),
                )
            )
            a += n
        in_steps(
            m,
            f"{title}, layer {k + 1}"
            + (" (flange)" if outer else " (web)" if not wide else ""),
            acts,
        )
    return z + layers


def example(m):
    """A five-plate flanged beam 16 studs long, resting on two footings."""
    with m.step("Footings"):
        m.add("3001", "Black", at=(0, 0, 0))
        m.add("3001", "Black", at=(14, 0, 0))
    m.use("flange_plate_sandwich", x=0, y=0, z=3, length=16)
