# SPDX-License-Identifier: Apache-2.0
"""Pinned Technic brick hull: a tug's or work boat's riveted steel hull, its walls two Technic bricks thick, the two
rows pinned together through their holes, the outer row a course lower so its top studs run along the side as a line
of rivets, with round fenders on pins.

m.use("pinned_technic_brick_hull", x, y, z, length=12, rows=3, color="Dark Blue", gunwale="Red", fenders="Black",
fender_every=4, bottom="Black", title="Hull") builds a hull `length` studs long (x to x + length, even, 6 to 16) and 8
wide (y to y + 8) on a bottom of plates in `bottom` at z. Each side is two rows of 1 x n Technic bricks with holes: the
inner row `rows` courses high (2 to 4), the outer row one course lower, its top studs left bare as a rivet line along
the hull. The outer row's joints fall between the inner row's, and a 2L friction pin through the outer brick into the
inner one ties them at every other hole where both have one. At least `fender_every` studs apart (2 to 8; 0 for none)
along the bottom course, at holes the two rows share, a 3L pin goes through both rows and stands a stud out, with a
round 1L Technic beam on its end as a fender. The stern and the bow are 4-stud Technic bricks across between the sides.
`gunwale` is the top course of the inner rows and the ends, a contrasting band. Returns the z of the top course's top.
"""

from emmet_dsl import Plate, Rot
from emmet_dsl.core import in_steps

JOB = "hull"
FAMILY = "Technic"
SCALE = ("figure",)
STYLE = ("town", "modern")

PROVENANCE = """Emmet's own (session E10), written from the method described in LEGO The LEGO Ninjago Movie 70618
Destiny's Bounty (docs/techniques/sources.json s096). Not derived from any model file."""

PARTS = [
    "3700",
    "3701",
    "3894",
    "3702",
    "2780",
    "6558",
    "18654",
    "3034",
    "3832",
    "2445",
    "3795",
    "4282",
    "3020",
]

TECHNIC = {2: "3700", 4: "3701", 6: "3894", 8: "3702"}  # Technic Brick 1 x n with holes
FENDER_TURN = Rot(x=90)  # a round 1L beam with its hole along y


def _pieces(length, first):
    """A run of Technic bricks along x: `first` long, then the longest that fit."""
    out, a = [], 0
    n = first
    while a < length:
        n = min(n, length - a)
        out.append((a, n))
        a += n
        n = 8
    return out


def build(
    m,
    x,
    y,
    z,
    length=12,
    rows=3,
    color="Dark Blue",
    gunwale="Red",
    fenders="Black",
    fender_every=4,
    bottom="Black",
    title="Hull",
):
    """The bottom, the walls course by course with their pins, the ends, and the fenders; returns the top's z."""
    if length % 2 or not 6 <= length <= 16:
        raise ValueError(
            f"pinned_technic_brick_hull takes an even length of 6 to 16, not {length}"
        )
    if not 2 <= rows <= 4:
        raise ValueError(f"pinned_technic_brick_hull takes 2 to 4 rows, not {rows}")
    if fender_every and not 2 <= fender_every <= 8:
        raise ValueError(
            f"pinned_technic_brick_hull's fender_every is 0 or 2 to 8, not {fender_every}"
        )
    with m.step(f"{title}: bottom"):
        m.fill(Plate, bottom, at=(x, y, z), size=(length, 8))
    # Each side: (outer row, inner row, the way out).
    sides = (("left", y, y + 1, "-y"), ("right", y + 7, y + 6, "+y"))
    for r in range(rows):
        zr = z + 1 + 3 * r
        c = gunwale if r == rows - 1 else color
        for side, outer, inner, out in sides:
            acts, placed = [], {"outer": [], "inner": []}
            # The inner row starts with a 4 on even courses and a 2 on odd; the outer row the other way.
            inner_first, outer_first = (4, 2) if r % 2 == 0 else (2, 4)
            for a, n in _pieces(length, inner_first):
                acts.append(
                    (
                        1,
                        lambda a=a, n=n: placed["inner"].append(
                            m.add(TECHNIC[n], c, at=(x + a, inner, zr), rot=1)
                        ),
                    )
                )
            if r < rows - 1:
                for a, n in _pieces(length, outer_first):
                    acts.append(
                        (
                            1,
                            lambda a=a, n=n: placed["outer"].append(
                                m.add(TECHNIC[n], color, at=(x + a, outer, zr), rot=1)
                            ),
                        )
                    )
            in_steps(m, f"{title}, course {r + 1}, {side}: bricks", acts)
            if r == rows - 1:
                m.studded(*placed["inner"])
                continue
            if r == rows - 2:
                m.studded(*placed["outer"])
            inner_x = {round(h.at[0], 3) for b in placed["inner"] for h in b.holes}
            holes = sorted(
                (h for b in placed["outer"] for h in b.holes), key=lambda h: h.at[0]
            )
            joined = [h for h in holes if round(h.at[0], 3) in inner_x]
            # Fenders on the bottom course: the shared holes at least `fender_every` apart, from the first.
            fend, last = set(), None
            if r == 0 and fender_every:
                for h in joined:
                    hx = round(h.at[0], 3)
                    if last is None or hx - last >= fender_every:
                        fend.add(hx)
                        last = hx
            acts = []
            for k, h in enumerate(joined):
                hx = round(h.at[0], 3)
                if hx in fend:
                    acts.append(
                        (1, lambda h=h: m.insert("6558", "Black", h, out=out, out_by=1))
                    )
                    tip = (h.at[0], h.at[1] + (-1 if out == "-y" else 1), h.at[2])
                    acts.append(
                        (
                            1,
                            lambda tip=tip: m.add(
                                "18654", fenders, at=tip, rot=FENDER_TURN, hole="1"
                            ),
                        )
                    )
                elif k % 2 == 0:
                    inward = "+y" if out == "-y" else "-y"
                    acts.append(
                        (
                            1,
                            lambda h=h, inward=inward: m.insert(
                                "2780", "Black", h, out=inward, out_by=1
                            ),
                        )
                    )
            in_steps(m, f"{title}, course {r + 1}, {side}: pins", acts)
        with m.step(f"{title}, course {r + 1}: ends"):
            m.add("3701", c, at=(x, y + 2, zr))
            m.add("3701", c, at=(x + length - 1, y + 2, zr))
    return z + 1 + 3 * rows


def example(m):
    """A tug's hull 12 long, three courses deep, with fenders along its sides."""
    m.use("pinned_technic_brick_hull", x=0, y=0, z=0)
