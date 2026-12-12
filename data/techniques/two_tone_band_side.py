# SPDX-License-Identifier: Apache-2.0
"""Two-tone band side: a vehicle's side split in two colors along the belt line, the lower body in one color and the
upper body in another, both smooth with tiles on studs-out bricks and rounded off along the top.

m.use("two_tone_band_side", x, y, z, length=8, side="left", lower="Medium Azure", upper="White", rows=2,
pinstripe=None, top="curve", title="Two-tone side") builds a side wall `length` studs along x from (x, y, z) (y its
row; "left" faces -y, "right" faces +y): `rows` courses (1 or 2) of bricks with studs on the side in `lower`, then one
course in `upper`, each course's side studs covered with 1 x 4 and 1 x 2 tiles in its own color, so the colors meet
in a straight line at the belt. `pinstripe` gives the upper course's bricks a third color: the half plate of brick a
tile leaves bare under it shows as a thin line between the two colors (None: the upper color, no line). `top` is the
wall's top edge: "curve" (1-wide curved-top bricks in `upper`, so the side rolls over into the roof line) or "tile"
(flat tiles). `length` is even, 2 to 16. Returns the z of the wall's top.
"""

JOB = "vehicle side"
FAMILY = "studs out"
SCALE = ("figure",)
STYLE = ("classic", "town")

PROVENANCE = """Emmet's own (session E10), written from the method described in LEGO Icons 10279 Volkswagen T2 Camper
Van (docs/techniques/sources.json s120). Not derived from any model file."""

PARTS = ["30414", "11211", "2431", "3069b", "79756", "3563", "3710", "3023b"]

TOPS = ("curve", "tile")


def _pieces(length):
    """The run's lengths, 4s then a 2."""
    out, a = [], 0
    while a < length:
        n = 4 if length - a >= 4 else 2
        out.append((a, n))
        a += n
    return out


def _course(m, x, y, zc, length, side, brick_color, tile_color, title):
    """One course of side-stud bricks with tiles on their side studs."""
    out = "-y" if side == "left" else "+y"
    rot = 3 if side == "left" else 1
    with m.step(f"{title}: bricks"):
        bricks = [
            (
                m.add(
                    "30414" if n == 4 else "11211",
                    brick_color,
                    at=(x + a, y, zc),
                    rot=rot,
                ),
                n,
            )
            for a, n in _pieces(length)
        ]
    with m.step(f"{title}: tiles"):
        for b, n in bricks:
            m.attach(
                "2431" if n == 4 else "3069b",
                tile_color,
                onto=b.connectors(kind="stud", facing=out),
            )


def build(
    m,
    x,
    y,
    z,
    length=8,
    side="left",
    lower="Medium Azure",
    upper="White",
    rows=2,
    pinstripe=None,
    top="curve",
    title="Two-tone side",
):
    """The lower courses, the upper course, and the top edge; returns the z of the wall's top."""
    if length < 2 or length > 16 or length % 2:
        raise ValueError(
            f"two_tone_band_side takes an even length of 2 to 16, not {length}"
        )
    if side not in ("left", "right"):
        raise ValueError(
            f"two_tone_band_side's side is 'left' or 'right', not {side!r}"
        )
    if rows not in (1, 2):
        raise ValueError(f"two_tone_band_side takes 1 or 2 lower rows, not {rows}")
    if top not in TOPS:
        raise ValueError(f"two_tone_band_side's top is 'curve' or 'tile', not {top!r}")
    for r in range(rows):
        _course(
            m,
            x,
            y,
            z + 3 * r,
            length,
            side,
            lower,
            lower,
            f"{title}, lower row {r + 1}",
        )
    zu = z + 3 * rows
    _course(m, x, y, zu, length, side, pinstripe or upper, upper, f"{title}, upper row")
    zt = zu + 3
    with m.step(f"{title}: top edge"):
        for a, n in _pieces(length):
            if top == "curve":
                m.add("79756" if n == 4 else "3563", upper, at=(x + a, y, zt), rot=1)
            else:
                m.add("3710" if n == 4 else "3023b", upper, at=(x + a, y, zt), rot=1)
    if top == "tile":
        with m.step(f"{title}: top tiles"):
            for a, n in _pieces(length):
                m.add(
                    "2431" if n == 4 else "3069b", upper, at=(x + a, y, zt + 1), rot=1
                )
        return zt + 2
    return zt + 2


def example(m):
    """Both sides of a 6-wide van body, 8 long, on a plate: a pale blue lower body under a white band."""
    from emmet_dsl import Plate

    with m.step("Base"):
        m.fill(Plate, "Medium Azure", at=(0, 0, 0), size=(8, 6))
    m.use("two_tone_band_side", x=0, y=0, z=1, side="left")
    m.use("two_tone_band_side", x=0, y=5, z=1, side="right")
