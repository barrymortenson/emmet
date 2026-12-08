# SPDX-License-Identifier: Apache-2.0
"""Block signal mast: a trackside color-light signal, a narrow box head of headlight bricks with round lights, on a
thin round mast set in a gray brick base, with a black number plate and an optional second head below for a junction.

m.use("block_signal_mast", x, y, z, facing="-x", heads=1, aspects=("Trans-Red", "Trans-Yellow", "Trans-Green"),
mast=4, color="Black", pole="Light Bluish Gray", base="Light Bluish Gray", title="Signal") stands a signal on a 2 x 2
brick base in `base` whose min corner is (x, y), its bottom at z on studs, beside the ballast. The mast is `mast` 1 x
1 round bricks in `pole` (3 to 8), on the base's back stud; the head on top is a box 1 x 2 in `color`: a plate under
it, a column of headlight bricks at the front with a round light on each, a column of plain bricks behind, and a tile
on top. aspects gives the lights from the top down, 2 or 3 colors (red and green for a two-aspect signal; a single
color makes a searchlight head). facing is the way the lights face, along the track toward the trains they govern,
"-x" or "+x". heads=2 adds a second, two-light head partway down the mast for a junction. A brick with a side stud in
the mast, just under the top head, carries a black 1 x 1 tile as the number plate. Returns the z of the head's top.
"""

JOB = "track"
FAMILY = "studs out"
SCALE = ("figure",)
STYLE = ("town", "modern")

PROVENANCE = """Emmet's own (session E10), written from the method described in Track Detailing for Light Rail, Track
Detailing - UK Outline: Part One, and Lego Style Signals and Bridges (docs/techniques/sources.json s051, s053, s054).
Not derived from any model file."""

PARTS = ["3003", "3062b", "4070", "6141", "3005", "3023b", "3069b", "87087", "3070b"]


def _head(m, title, color, front, back, y, z, rot, lights, cap):
    """One head from z, in two steps: a plate and the lights at the front column, then plain bricks behind and a
    tile or plate on top."""
    facing = "-x" if rot == 2 else "+x"
    with m.step(f"{title}: lights"):
        m.add("3023b", color, at=(min(front, back), y, z), rot=1)
        for k, light in enumerate(reversed(lights)):
            lamp = m.add("4070", color, at=(front, y, z + 1 + 3 * k), rot=rot)
            m.attach("6141", light, onto=lamp.connectors(kind="stud", facing=facing)[0])
    top = z + 1 + 3 * len(lights)
    with m.step(f"{title}: back and top"):
        for k in range(len(lights)):
            m.add("3005", color, at=(back, y, z + 1 + 3 * k))
        m.add(cap, color, at=(min(front, back), y, top), rot=1)
    return top + 1


def build(
    m,
    x,
    y,
    z,
    facing="-x",
    heads=1,
    aspects=("Trans-Red", "Trans-Yellow", "Trans-Green"),
    mast=4,
    color="Black",
    pole="Light Bluish Gray",
    base="Light Bluish Gray",
    title="Signal",
):
    """The base, the mast with any lower head, the number plate, then the head; returns its top z."""
    if facing not in ("-x", "+x"):
        raise ValueError(f'block_signal_mast: facing is "-x" or "+x", not {facing!r}')
    if heads not in (1, 2):
        raise ValueError(f"block_signal_mast takes 1 or 2 heads, not {heads}")
    if not 1 <= len(aspects) <= 3:
        raise ValueError(
            f"block_signal_mast takes 1 to 3 light colors, not {len(aspects)}"
        )
    if not 3 <= mast <= 8:
        raise ValueError(
            f"block_signal_mast takes a mast of 3 to 8 round bricks, not {mast}"
        )
    rot = 2 if facing == "-x" else 0
    front, back = (x, x + 1) if facing == "-x" else (x + 1, x)
    my = y + 1
    with m.step(f"{title}: base"):
        m.add("3003", base, at=(x, y, z))
    level = z + 3
    with m.step(f"{title}: mast"):
        lower = mast // 2 if heads == 2 else mast - 1
        m.stack("3062b", pole, at=(back, my, level), count=lower)
        level += 3 * lower
    if heads == 2:
        pair = (aspects[0], aspects[-1])
        level = _head(
            m,
            f"{title}: junction head",
            color,
            front,
            back,
            my,
            level,
            rot,
            pair,
            "3023b",
        )
        with m.step(f"{title}: upper mast"):
            upper = mast - lower - 1
            if upper:
                m.stack("3062b", pole, at=(back, my, level), count=upper)
            level += 3 * upper
    with m.step(f"{title}: number plate"):
        plate = m.add("87087", pole, at=(back, my, level), rot=rot)
        m.attach("3070b", "Black", onto=plate.connectors(kind="stud", facing=facing)[0])
        level += 3
    return _head(
        m, f"{title}: head", color, front, back, my, level, rot, aspects, "3069b"
    )


def example(m):
    """A three-aspect signal and a junction signal with two heads, on a plate."""
    with m.step("Plate"):
        m.add("3034", "Dark Bluish Gray", at=(0, 0, 0), rot=1)
    m.use("block_signal_mast", x=0, y=0, z=1)
    m.use(
        "block_signal_mast",
        x=5,
        y=0,
        z=1,
        heads=2,
        aspects=("Trans-Red", "Trans-Green"),
        mast=6,
        title="Junction",
    )
