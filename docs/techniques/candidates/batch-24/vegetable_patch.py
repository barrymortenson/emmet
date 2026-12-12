# SPDX-License-Identifier: Apache-2.0
"""Vegetable patch: a kitchen garden of food crops in tidy rows on brown soil, lettuces of green hair pieces, red
cabbages of lavender three-leaf plates, and cauliflowers of green leaf plates around a white swirl.

m.use("vegetable_patch", x, y, z, length=8, rows=3, crops=("lettuce", "red cabbage", "cauliflower"), edging="boards",
soil="Reddish Brown", title="Vegetable patch") builds, on the studs at height z, a patch `length` studs along x (6 to
16, even) by 3 x `rows` + 2 along y (rows 1 to 5) from (x, y): a bed of plates in `soil`, and on it `rows` rows of
crops running along x, 3 studs apart, each row one crop from `crops` in turn. "lettuce": a minifigure hair piece
(Bubble Style, 87995) in green or lime, sat on two 1 x 1 plates so its rim rests on the soil. "red cabbage": two
1 x 1 round plates with 3 leaves (32607) in medium lavender, the top one turned. "cauliflower": a 32607 in green with
a white 1 x 1 round plate with a swirled top (15470) in its middle. Plants stand 3 studs apart along a row, centered
in it. edging: "boards" (the default) frames the patch with a reddish brown border of 1-wide plates two high, like the
boards of a raised bed; "none" leaves the bed's edge bare. Returns the z of the soil's top, with .crop_top.
"""

from emmet_dsl import Plate
from emmet_dsl.core import fit, in_steps, row_actions

JOB = "plant"
FAMILY = "plant parts"
SCALE = ("figure",)
STYLE = ("town", "medieval")

PROVENANCE = """Emmet's own (session E10), written from the method described in Small autumn garden, or maybe not so
small at all (docs/techniques/sources.json s082). Not derived from any model file."""

PARTS = [
    "87995",
    "3024",
    "32607",
    "15470",
    "3795",
    "3020",
    "3021",
    "3022",
    "3666",
    "3710",
    "3623",
    "3023b",
]

CROPS = ("lettuce", "red cabbage", "cauliflower")
PITCH = 3  # studs between plants along a row; the leaves and the hair reach over a stud each way
BOARDS = "Reddish Brown"
SIZES = (6, 4, 3, 2, 1)  # plate lengths made in every soil color


def build(
    m,
    x,
    y,
    z,
    length=8,
    rows=3,
    crops=("lettuce", "red cabbage", "cauliflower"),
    edging="boards",
    soil="Reddish Brown",
    title="Vegetable patch",
):
    """The bed, the edging, and the rows of crops; returns the z of the soil's top, with .crop_top."""
    if length % 2 or not 6 <= length <= 16:
        raise ValueError(
            f"vegetable_patch takes an even length of 6 to 16, not {length}"
        )
    if not 1 <= rows <= 5:
        raise ValueError(f"vegetable_patch takes 1 to 5 rows, not {rows}")
    if isinstance(crops, str):
        crops = (crops,)
    bad = [c for c in crops if c not in CROPS]
    if not crops or bad:
        raise ValueError(
            f"vegetable_patch: crops are some of {', '.join(CROPS)}, not {bad or crops}"
        )
    if edging not in ("boards", "none"):
        raise ValueError(
            f'vegetable_patch: edging is "boards" or "none", not {edging!r}'
        )
    depth = 3 * rows + 2
    bed = []
    actions = []
    for v in range(0, depth, 2):
        for k, n in _pieces(length):
            actions.append(
                (
                    1,
                    lambda v=v, k=k, n=n: bed.extend(
                        m.row(
                            Plate,
                            soil,
                            at=(x + k, y + v, z),
                            length=n,
                            width=min(2, depth - v),
                            sizes=(n,),
                        )
                    ),
                )
            )
    in_steps(m, f"{title}, bed", actions)
    studs = {
        (round(c.at[0] - 0.5), round(c.at[1] - 0.5)): c
        for h in bed
        for c in h.connectors(kind="stud")
    }
    if edging == "boards":
        for level in (1, 2):
            actions = row_actions(
                m, Plate, BOARDS, (x, y, z + level), length, sizes=SIZES
            )
            actions += row_actions(
                m, Plate, BOARDS, (x, y + depth - 1, z + level), length, sizes=SIZES
            )
            actions += row_actions(
                m,
                Plate,
                BOARDS,
                (x, y + 1, z + level),
                depth - 2,
                axis="y",
                sizes=SIZES,
            )
            far = (x + length - 1, y + 1, z + level)
            actions += row_actions(
                m, Plate, BOARDS, far, depth - 2, axis="y", sizes=SIZES
            )
            in_steps(m, f"{title}, boards, course {level}", actions)
    top = z + 1
    crop_top = top
    inner = (
        list(range(x + 2, x + length - 2))
        if edging == "boards"
        else list(range(x + 1, x + length - 1))
    )
    for r in range(rows):
        crop = crops[r % len(crops)]
        pitch = PITCH
        v = y + 3 * r + 2
        n = (len(inner) - 1) // pitch + 1
        start = inner[0] + (len(inner) - ((n - 1) * pitch + 1)) // 2
        actions = []
        for k in range(n):
            u = start + k * pitch
            stud = studs[(u, v)]
            if crop == "lettuce":
                color = "Green" if k % 2 == 0 else "Lime"

                def add(u=u, color=color):
                    m.add("3024", "Green", at=(u, v, top))
                    riser = m.add("3024", "Green", at=(u, v, top + 1))
                    return m.attach("87995", color, onto=riser.connector("stud 1"))

                actions.append((3, add))
            elif crop == "red cabbage":

                def add(stud=stud, k=k):
                    low = m.attach(
                        "32607",
                        "Medium Lavender",
                        onto=stud,
                        using="anti-stud 3",
                        spin=k % 4,
                    )
                    on_top = low.connector("stud 1")
                    return m.attach(
                        "32607",
                        "Medium Lavender",
                        onto=on_top,
                        using="anti-stud 3",
                        spin=(k + 2) % 4,
                    )

                actions.append((2, add))
            else:

                def add(stud=stud, k=k):
                    leaf = m.attach(
                        "32607", "Green", onto=stud, using="anti-stud 3", spin=k % 4
                    )
                    return m.attach(
                        "15470",
                        "White",
                        onto=leaf.connector("stud 1"),
                        using="anti-stud 3",
                    )

                actions.append((2, add))
        handles = []
        in_steps(
            m,
            f"{title}, row {r + 1}: {crop}",
            [(c, lambda a=a: handles.append(a())) for c, a in actions],
        )
        crop_top = max([crop_top] + [h.max[2] for h in handles])
    return fit(top, crop_top=crop_top)


def _pieces(n):
    """[(offset, length)] covering n studs in plate lengths, the longest first."""
    out, k = [], 0
    while k < n:
        p = next(s for s in SIZES if s <= n - k)
        out.append((k, p))
        k += p
    return out


def example(m):
    """Three rows, a crop each, in a boarded bed 12 studs long."""
    m.use("vegetable_patch", x=0, y=0, z=0, length=12, rows=3)
