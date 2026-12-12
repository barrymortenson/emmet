# SPDX-License-Identifier: Apache-2.0
"""Sideways curved slope hull: a small boat's round-bilged hull, curved slopes hung sideways on brackets along its
sides and ends so their round makes the turn of the bilge, with no studs on the flanks, low panels along the side tops,
and a tiled deck between.

m.use("sideways_curved_slope_hull", x, y, z, length=8, width=4, color="White", deck="Tan", keel="Dark Blue",
rail="panel", title="Hull") builds a small hull `length` studs long (x to x + length, its bow toward +x) and `width`
studs wide (4 or 6, y to y + width) whose bottom plate is at z. Under the plate, a keel of bricks 2 wide down the
middle. On the plate's outer rows, 1 x 2 - 1 x 2 brackets with their faces out, and on each of their side studs a 2 x 1
curved slope stood sideways, its thin end on the stud and its thick end up, so the flanks round out from the bottom
like a bilge and stand 4 plates above the bracket tops as the boat's sides; the same across the stern and the bow
between the side rows, their bracket tops tiled. `rail` is what caps the side tops:
"panel" (1 x 3 and 1 x 2 panels standing on the brackets inside the flanks, a lining) or "tile" (tiles, a low
side bench). Between
the sides, the deck is tiled in `deck`. `length` is even, 4 to 12. Returns the z of the deck tiles' top.
"""

from emmet_dsl import Brick, Plate, Tile

JOB = "hull"
FAMILY = "curved slopes"
SCALE = ("figure",)
STYLE = ("town", "modern")

PROVENANCE = """Emmet's own (session E10), written from the method described in LEGO Ideas 21313 Ship in a Bottle
(docs/techniques/sources.json s098). Not derived from any model file."""

PARTS = [
    "99780",
    "11477",
    "23950",
    "4865b",
    "3069b",
    "3031",
    "3032",
    "3035",
    "3030",
    "3029",
    "3958",
    "3036",
    "3033",
    "3028",
    "3003",
    "3001",
    "2456",
    "3068b",
    "87079",
    "69729",
    "3022",
    "3020",
    "3795",
]

RAILS = ("panel", "tile")
# The slope's turn on its stud that stands it up from a bracket turned `rot`: its thin end on the stud, its thick
# end up, so its round is at the bottom, the turn of the bilge.
RISE = {3: 3, 2: 2, 0: 0, 1: 1}


def _runs(length):
    """The side cap's pieces along x: 3s, and 2s to finish."""
    out, a = [], 0
    while a < length:
        n = 3 if length - a in (3, 5) or length - a >= 6 else 2
        out.append((a, n))
        a += n
    return out


def build(
    m,
    x,
    y,
    z,
    length=8,
    width=4,
    color="White",
    deck="Tan",
    keel="Dark Blue",
    rail="panel",
    title="Hull",
):
    """The plate and keel, the brackets, the slopes, the side caps, and the deck; returns the z of the deck's top."""
    if length % 2 or not 4 <= length <= 12:
        raise ValueError(
            f"sideways_curved_slope_hull takes an even length of 4 to 12, not {length}"
        )
    if width not in (4, 6):
        raise ValueError(
            f"sideways_curved_slope_hull takes a width of 4 or 6, not {width}"
        )
    if rail not in RAILS:
        raise ValueError(
            f"sideways_curved_slope_hull's rail is 'panel' or 'tile', not {rail!r}"
        )
    mid = y + width // 2 - 1
    with m.step(f"{title}: deck plate"):
        m.add(Plate(width, length), color, at=(x, y, z), rot=1)
    with m.step(f"{title}: keel"):
        m.row(
            Brick,
            keel,
            at=(x + 1, mid, z - 3),
            length=length - 2,
            width=2,
            sizes=(2, 4, 6),
        )
    # (bracket footprint corner, its turn, which way its face looks): sides along x, ends across y.
    spots = []
    for a in range(0, length, 2):
        spots.append(((x + a, y - 0.2, z + 1), 3, "-y"))
        spots.append(((x + a, y + width - 1, z + 1), 1, "+y"))
    for b in range(y + 1, y + width - 1, 2):
        spots.append(((x - 0.2, b, z + 1), 2, "-x"))
        spots.append(((x + length - 1, b, z + 1), 0, "+x"))
    brackets = []
    for k in range(0, len(spots), 8):
        with m.step(f"{title}: brackets ({k // 8 + 1})"):
            for at, rot, face in spots[k : k + 8]:
                brackets.append((m.add("99780", color, at=at, rot=rot), rot, face))
    studs = [
        (s, RISE[rot])
        for b, rot, face in brackets
        for s in b.connectors(kind="stud", facing=face)
    ]
    for k in range(0, len(studs), 8):
        with m.step(f"{title}: bilge slopes ({k // 8 + 1})"):
            for s, spin in studs[k : k + 8]:
                m.attach("11477", color, onto=s, spin=spin)
    with m.step(f"{title}: side tops"):
        for row in (y, y + width - 1):
            for a, n in _runs(length):
                if rail == "panel":
                    m.add(
                        "23950" if n == 3 else "4865b",
                        color,
                        at=(x + a, row, z + 2),
                        rot=1 if row == y else 3,
                    )
                else:
                    m.add(Tile(1, n), color, at=(x + a, row, z + 2), rot=1)
    with m.step(f"{title}: deck"):
        m.fill(Tile, deck, at=(x + 1, y + 1, z + 1), size=(length - 2, width - 2))
    with m.step(f"{title}: bow and stern caps"):
        for b, rot, face in brackets:
            if face in ("-x", "+x"):
                m.attach("3069b", color, onto=b.connectors(kind="stud", facing="+z"))
    return z + 2


def example(m):
    """A small white boat 8 long with a low bulwark along each side."""
    m.use("sideways_curved_slope_hull", x=0, y=0, z=3)
