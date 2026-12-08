# SPDX-License-Identifier: Apache-2.0
"""Pole street sign: a one-sided road sign clipped to a thin bar pole standing at the curb.

m.use("pole_street_sign", x, y, z, shape="square", signs=1, facing="-y", color="White", pole="Dark Bluish Gray",
foot="Light Bluish Gray", height=5, title="Street sign") stands a sign post on the studs at height z (a sidewalk, a
baseplate's ground): a 2 x 2 jumper plate with one center stud as its foot, its front-left corner at (x, y), a Bar 6L
with a thick stop pushed into that stud as the pole, and `signs` clip-on road signs (1 or 2) clipped round the pole one
above the other, their faces turned toward `facing` ("-y", "+y", "-x", or "+x": the street). shape picks the sign:
"square", "round", or "triangle" (a warning sign); with two signs (height 4 or more) the lower one is always square, a
plate under the main sign. height is where the top sign's clip goes, in bricks over z (3 to 5). It takes the 2 x 2 at
(x, y) and the pole's 6 bricks over it, and returns the z of the pole's top.
"""

JOB = "sign"
FAMILY = "bars and clips"
SCALE = ("figure",)
STYLE = ("town", "modern")

PROVENANCE = """Emmet's own (session E10), written from the method described in LEGO Icons Winter Village Collection
10308: Holiday Main Street [Review] (docs/techniques/sources.json s027). Not derived from any model file."""

PARTS = ["87580", "63965a", "15210", "30261", "65676a"]

# Each sign's clip, from its footprint corner at rot=0: (x, y) of the clip's axis and the z where its clip starts.
SIGNS = {
    "square": ("15210", (0.2, 1.0), 2),
    "round": ("30261", (0.198, 1.0), 2),
    "triangle": ("65676a", (0.2, 1.099), 1),
}
SIGNS_BY_PART = {part: clip for part, clip, _ in SIGNS.values()}
# The sign's footprint at rot=0 (x across its face's thickness, y across its face).
SIZE = {"15210": (0.85, 2.0), "30261": (0.6476, 2.0), "65676a": (0.85, 2.1975)}
# The quarter turn that turns a sign's face toward each side (an LDraw part's front faces +x at rot=0).
TURN = {"+x": 0, "+y": 1, "-x": 2, "-y": 3}
POLE = 15  # the bar's length, in plates


def _corner(part, turn, bx, by):
    """The footprint corner that puts `part`'s clip, turned `turn` quarter turns, on the pole's axis at (bx, by)."""
    (u, v), (w, ln) = SIGNS_BY_PART[part], SIZE[part]
    for _ in range(turn):
        u, v, w, ln = ln - v, u, ln, w
    return bx - u, by - v


def build(
    m,
    x,
    y,
    z,
    shape="square",
    signs=1,
    facing="-y",
    color="White",
    pole="Dark Bluish Gray",
    foot="Light Bluish Gray",
    height=5,
    title="Street sign",
):
    """The foot, the pole, and the signs; returns the z of the pole's top."""
    if shape not in SIGNS:
        raise ValueError(
            f'pole_street_sign: shape is "square", "round", or "triangle", not {shape!r}'
        )
    if facing not in TURN:
        raise ValueError(
            f'pole_street_sign: facing is "-y", "+y", "-x", or "+x", not {facing!r}'
        )
    if signs not in (1, 2):
        raise ValueError(f"pole_street_sign takes 1 or 2 signs, not {signs}")
    if not 3 <= height <= 5:
        raise ValueError(
            f"pole_street_sign: height is 3 to 5 bricks (where the top sign clips on), not {height}"
        )
    if signs == 2 and height < 4:
        raise ValueError(
            f"pole_street_sign: two signs need a height of 4 or 5 bricks, not {height}"
        )
    bx, by = x + 1, y + 1  # the pole's axis, over the foot's center stud
    bottom = z + 1  # the pole stands in the stud's hollow, on the foot's top
    with m.step(f"{title}: foot and pole"):
        m.add("87580", foot, at=(x, y, z))
        m.add("63965a", pole, at=(bx - 0.3, by - 0.3, bottom))
    turn = TURN[facing]
    main, _, drop = SIGNS[shape]
    plan = [(main, z + 3 * height - drop)]
    if signs == 2:
        # A square plate under the main sign, its top a plate under the main sign's bottom.
        plan.append(("15210", plan[0][1] - 6))
    with m.step(f"{title}: signs"):
        for part, zc in plan:
            cx, cy = _corner(part, turn, bx, by)
            m.add(part, color, at=(cx, cy, zc), rot=turn)
    return bottom + POLE


def example(m):
    """Two street signs on a strip of sidewalk: a square one, and a warning triangle over a plate."""
    with m.step("Sidewalk"):
        m.add("3034", "Light Bluish Gray", at=(0, 0, 0), rot=1)
    m.use("pole_street_sign", x=0, y=0, z=1)
    m.use(
        "pole_street_sign",
        x=4,
        y=0,
        z=1,
        shape="triangle",
        signs=2,
        title="Warning sign",
    )
