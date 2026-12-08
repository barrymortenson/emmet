# SPDX-License-Identifier: Apache-2.0
"""Locked Technic beam: a deep, stiff beam of two rows of Technic bricks one over the other, two plates apart with
their joints offset, locked together by 3-long Technic beams pinned upright across their holes either side of every
joint, so a long model's frame can't sag at a seam.

m.use("locked_technic_beam", x, y, z, length=16, color="Light Bluish Gray", lock_color="Dark Bluish Gray",
pin_color="Black", faces="front", finish="tiles", title="Locked beam") lays, along x from (x, y, z), a row of
Technic bricks (1 x 8, with a 1 x 4, 1 x 6, or 1 x 2 to finish), two layers of 1-wide plates, and a second row of
Technic bricks starting with a 1 x 4, so no joint in one layer sits over a joint in another. The rows' holes are 2
studs apart, so a Technic beam 3 (32523) stood upright reaches from a hole in the lower row to the one over it in
the upper; one goes at each place both rows have a hole a stud from a joint, on friction pins (2780). faces: "front"
locks the front face (-y); "both" the back too. finish: "tiles" smooths the top with 1-wide tiles; "plates" lays a
run of the longest plates on it, the last stiffening layer; "studs" leaves the upper row bare. length is 8 to 32,
even. Returns the z of the top.
"""

from emmet_dsl.core import in_steps

JOB = "strength"
FAMILY = "Technic"
SCALE = ("any",)
STYLE = ("any",)

PROVENANCE = """Emmet's own (session E10), written from the method described in Prepping for SHIPtember: Design,
Stability and Parts and LEGO BrickLink 910059 Privateer Frigate Fortuna review (docs/techniques/sources.json s135,
s095). Not derived from any model file."""

PARTS = [
    "3702",
    "3894",
    "3701",
    "3700",
    "32523",
    "2780",
    "3460",
    "3666",
    "3710",
    "3023b",
    "4162",
    "6636",
    "2431",
    "3069b",
]

TECHNIC = {8: "3702", 6: "3894", 4: "3701", 2: "3700"}
PLATES = {2: "3023b", 4: "3710", 6: "3666", 8: "3460"}
TILES = {2: "3069b", 4: "2431", 6: "6636", 8: "4162"}


def _run(length, first=None):
    """Piece lengths: `first`, then 8s, then what's left (2, 4, or 6)."""
    out, left = ([first] if first else []), length - (first or 0)
    while left >= 8:
        out.append(8)
        left -= 8
    if left:
        out.append(left)
    return out


def _joints(x, sizes):
    out, a = set(), x
    for n in sizes[:-1]:
        a += n
        out.add(a)
    return out


def build(
    m,
    x,
    y,
    z,
    length=16,
    color="Light Bluish Gray",
    lock_color="Dark Bluish Gray",
    pin_color="Black",
    faces="front",
    finish="tiles",
    title="Locked beam",
):
    """The two rows, the plates between them, the locks, and the top; returns the z of the top."""
    if length % 2 or not 8 <= length <= 32:
        raise ValueError(
            f"locked_technic_beam's length is an even 8 to 32, not {length}"
        )
    if faces not in ("front", "both"):
        raise ValueError(
            f"locked_technic_beam's faces is 'front' or 'both', not {faces!r}"
        )
    if finish not in ("tiles", "plates", "studs"):
        raise ValueError(
            f"locked_technic_beam's finish is 'tiles', 'plates', or 'studs', not {finish!r}"
        )
    lower, upper = _run(length), _run(length, 4)
    plates_a, plates_b = _run(length, 2), _run(length, 6 if length > 8 else 2)
    holes = {}

    def row(sizes, zr, key):
        acts, a = [], x
        for n in sizes:

            def lay(a=a, n=n):
                b = m.add(TECHNIC[n], color, at=(a, y, zr), rot=1)
                for h in b.holes:
                    holes[(key, round(h.at[0], 3))] = h

            acts.append((1, lay))
            a += n
        return acts

    def plain(sizes, zr, parts, tint):
        acts, a = [], x
        for n in sizes:
            acts.append(
                (1, lambda a=a, n=n: m.add(parts[n], tint, at=(a, y, zr), rot=1))
            )
            a += n
        return acts

    in_steps(m, f"{title}: lower row", row(lower, z, "low"))
    in_steps(
        m,
        f"{title}: plates",
        plain(plates_a, z + 3, PLATES, color) + plain(plates_b, z + 4, PLATES, color),
    )
    in_steps(m, f"{title}: upper row", row(upper, z + 5, "high"))

    # A lock a stud either side of every joint of either row, where both rows have a hole.
    spots = set()
    for j in _joints(x, lower) | _joints(x, upper):
        for hx in (j - 1, j + 1):
            if ("low", hx) in holes and ("high", hx) in holes:
                spots.add(hx)
    sides = [("-y", y - 0.5)] + ([("+y", y + 1.5)] if faces == "both" else [])
    for out, ly in sides:
        acts = []
        for hx in sorted(spots):

            def lock(hx=hx, out=out, ly=ly):
                for key in ("low", "high"):
                    m.insert("2780", pin_color, holes[(key, hx)], out=out, out_by=1)
                m.beam(
                    "32523", lock_color, at=(hx, ly, z + 1.75), run=0, rise=2, axis="y"
                )

            acts.append((3, lock))
        in_steps(m, f"{title}: locks" + (", back" if out == "+y" else ""), acts)

    top = z + 8
    if finish == "tiles":
        in_steps(m, f"{title}: tiles", plain(_run(length, 2), top, TILES, color))
        return top + 1
    if finish == "plates":
        in_steps(
            m,
            f"{title}: top plates",
            plain(_run(length, 6 if length > 8 else 2), top, PLATES, color),
        )
        return top + 1
    return top


def example(m):
    """A locked beam 16 studs long on two footings."""
    with m.step("Footings"):
        m.add("3003", "Dark Bluish Gray", at=(0, 0, 0))
        m.add("3003", "Dark Bluish Gray", at=(14, 0, 0))
    m.use("locked_technic_beam", x=0, y=0, z=3, length=16)
