# SPDX-License-Identifier: Apache-2.0
"""Two-tone waterline hull: a modern ship's hull 6 studs wide with a dark red underwater body and topsides in the
livery color above a clean split at the waterline, the bottom tucked in on inverted slopes and a V-shaped forefoot under
a pointed bow, and round boat studs under the keel so it slides on a table.

m.use("two_tone_waterline_hull", x, y, z, length=10, rows=2, color="Blue", bottom="Dark Red", boot=None,
deck="Light Bluish Gray", title="Hull") builds a hull from (x, y, z), its stern at x and its bow toward +x, 6 studs
wide (y to y + 6). Under it, a 4-wide bottom plate in `bottom` with a 2 x 2 dish (a boat stud) under it every 4 studs.
On that, the underwater course in `bottom`: inverted 45 slopes along both sides, so the hull widens from 4 at the keel
to 6 at the waterline, bricks between them, and at the bow a pair of double inverted wedges 2 x 6, a V forefoot that
runs 6 studs past `length`. Over it, `rows` courses of topsides in `color` (1 to 3): a 1-wide side along each edge, a
transom across the stern, and at the bow 4 x 2 wedge bricks that close the hull in to the 2-wide stem. `boot` gives the
first topside course a third color, a boot-top band along the waterline (None: no band). On top, a deck of plates in
`deck`, with wing plates over the bow. `length` (the straight part, 4 to 14) is even. Returns the z of the deck's top.
"""

from emmet_dsl import Brick, Plate
from emmet_dsl.core import in_steps

JOB = "hull"
FAMILY = "slopes and wedges"
SCALE = ("figure",)
STYLE = ("modern", "town")

PROVENANCE = """Emmet's own (session E10), written from the method described in LEGO 40955 Maersk Dual-Fuel Container
Vessel and LEGO Ideas 21356 River Steamboat (docs/techniques/sources.json s105, s106). Not derived from any model
file."""

PARTS = [
    "2654a",
    "3660b",
    "41764",
    "41765",
    "41767",
    "41768",
    "41769a",
    "41770a",
    "2456",
    "3006",
    "3007",
    "3001",
    "3003",
    "3008",
    "3009",
    "3010",
    "3622",
    "3004",
    "3005",
    "4282",
    "2445",
    "3832",
    "3034",
    "3795",
    "3020",
    "3021",
    "3022",
]

SIDES = [1, 2, 3, 4, 6, 8]  # the side bricks' lengths


def _put(acts, m, part, color, at, rot=0):
    """One part as an in_steps action."""
    acts.append((1, lambda: m.add(part, color, at=at, rot=rot)))


def _row(acts, m, kind, color, at, length, axis="x", width=1, sizes=None):
    """Model.row as in_steps actions, one a piece."""
    have = sizes or kind.lengths(width)
    a = 0
    while a < length:
        n = max(s for s in have if s <= length - a)
        p = (at[0] + a, at[1], at[2]) if axis == "x" else (at[0], at[1] + a, at[2])
        part = kind(width, n)
        _put(acts, m, part, color, p, rot=1 if axis == "x" else 0)
        a += n


def build(
    m,
    x,
    y,
    z,
    length=10,
    rows=2,
    color="Blue",
    bottom="Dark Red",
    boot=None,
    deck="Light Bluish Gray",
    title="Hull",
):
    """The bottom and its boat studs, the underwater course, the topsides, and the deck; returns the deck's top."""
    if length % 2 or not 4 <= length <= 14:
        raise ValueError(
            f"two_tone_waterline_hull takes an even length of 4 to 14, not {length}"
        )
    if not 1 <= rows <= 3:
        raise ValueError(
            f"two_tone_waterline_hull takes 1 to 3 topside rows, not {rows}"
        )
    b = x + length  # where the bow starts
    acts = []
    for k in range(0, length + 2, 4):
        _put(acts, m, "2654a", bottom, (x + min(k, length), y + 2, z - 1))
    in_steps(m, f"{title}: boat studs", acts)
    with m.step(f"{title}: bottom"):
        m.fill(Plate, bottom, at=(x, y + 1, z), size=(length + 2, 4))
    zw = z + 1
    acts = []
    for a in range(0, length, 2):
        # rot 3 turns the slope's overhang to -y, rot 1 to +y; its foot sits on the bottom's outer row.
        _put(acts, m, "3660b", bottom, (x + a, y, zw), rot=3)
        _put(acts, m, "3660b", bottom, (x + a, y + 4, zw), rot=1)
    in_steps(m, f"{title}: bilge slopes", acts)
    acts = []
    _row(acts, m, Brick, bottom, (x, y + 2, zw), length, width=2)
    # The forefoot: the pair meets on the center line, their feet on the bottom's last 2 studs.
    _put(acts, m, "41764", bottom, (b, y + 1, zw))
    _put(acts, m, "41765", bottom, (b, y + 3, zw))
    in_steps(m, f"{title}: keel and forefoot", acts)
    for r in range(rows):
        zr = zw + 3 * (r + 1)
        c = boot if (r == 0 and boot) else color
        own = r % 2 == 0  # the transom and the sides take the stern's corners in turn
        acts = []
        for row in (y, y + 5):
            _row(acts, m, Brick, c, (x + own, row, zr), length - own, sizes=SIDES)
        _row(acts, m, Brick, c, (x, y + 1 - own, zr), 4 + 2 * own, axis="y")
        _put(acts, m, "41767", c, (b, y, zr))
        _put(acts, m, "41768", c, (b, y + 4, zr))
        _put(acts, m, "2456", c, (b, y + 2, zr), rot=1)
        in_steps(m, f"{title}, topsides row {r + 1}", acts)
    zd = zw + 3 * (rows + 1)
    acts = []
    _row(acts, m, Plate, deck, (x, y, zd), length, width=2)
    _row(acts, m, Plate, deck, (x, y + 4, zd), length, width=2)
    _row(acts, m, Plate, deck, (x, y + 2, zd), length + 6, width=2)
    _put(acts, m, "41769a", deck, (b, y, zd))
    _put(acts, m, "41770a", deck, (b, y + 4, zd))
    in_steps(m, f"{title}: deck", acts)
    return zd + 1


def example(m):
    """A small ship's hull, dark red below blue topsides, with a white band along the waterline."""
    m.use("two_tone_waterline_hull", x=0, y=0, z=1, length=10, rows=2, boot="White")
