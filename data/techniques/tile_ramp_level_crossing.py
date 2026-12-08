# SPDX-License-Identifier: Apache-2.0
"""Tile ramp level crossing: a road across a straight of plastic track, long tiles between the rails level with the
railheads, a road panel each side whose outer edge ramps down in curved slopes, and a barrier on a hinged arm at each
approach.

m.use("tile_ramp_level_crossing", x, y, z, arms="up", road="Dark Bluish Gray", infill="Light Bluish Gray",
stripes=("Red", "White"), footing="Green", track="Dark Bluish Gray", title="Level crossing") lays one straight (53401)
along +x from (x, y), the track's center line where it starts, its bottom at z on the ground's studs (a baseplate or
plates at least 16 x 26), and carries a road 8 studs wide across its middle, from x + 4 to x + 12, running along y.
Between the rails two rows of 1 x 8 tiles in `infill` sit on plates over the sleepers, level with the railheads (3
plates up), with a stud-wide flangeway left low inside each rail for the wheels. Outside each rail a panel of plates
and 1 x 8 tiles in `road` comes level with them, 3 studs wide, and its outer edge drops to the ground in 4 x 2 curved
slopes, so the road climbs onto the crossing and off again (it spans y - 10 to y + 10). At each approach, beside the
road, a barrier post stands on a small plate in `footing`: two round bricks, a headlight brick with a red light facing
the road, and a click hinge carrying an 8-long arm striped in `stripes`; arms "up" stands the arms upright, "down"
lowers them across the road. The crossing's deck keeps clear the space a figure or a car crossing needs. Returns the
pose where the track ends, (x, y, z, heading), for the next piece of track.
"""

from emmet_dsl.core import in_steps

JOB = "track"
FAMILY = "tiles"
SCALE = ("figure",)
STYLE = ("town",)

PROVENANCE = """Emmet's own (session E10), written from the method described in set 7936 Level Crossing and its reviews
(docs/techniques/sources.json s046, s047). Not derived from any model file."""

PARTS = [
    "53401",
    "4162",
    "93606",
    "3034",
    "3460",
    "3020",
    "3023b",
    "44301b",
    "44302b",
    "4070",
    "3062b",
    "3022",
    "3024",
    "3069b",
    "6141",
]

HEADROOM = (
    15  # plates of clear space over the deck: a figure with a hat and a brick to spare
)


def _arm(stripes):
    def arm(m):
        bar = m.add("3460", stripes[1], at=(0, 0, 1), rot=1, id="bar")
        under = sorted(bar.connectors(kind="anti-stud"), key=lambda c: c.at[0])
        m.attach(
            "44302b",
            "Light Bluish Gray",
            onto=under[0],
            using="stud 1",
            spin=1,
            id="hinge",
        )
        for k in (2, 6):
            m.add("3069b", stripes[0], at=(k, 0, 2), rot=1, id=f"stripe-{k // 4 + 1}")

    return arm


def build(
    m,
    x,
    y,
    z,
    arms="up",
    road="Dark Bluish Gray",
    infill="Light Bluish Gray",
    stripes=("Red", "White"),
    footing="Green",
    track="Dark Bluish Gray",
    title="Level crossing",
):
    """The fill under the deck, the track, the deck, the ramps, then the barriers; returns the track's end pose."""
    if arms not in ("up", "down"):
        raise ValueError(
            f'tile_ramp_level_crossing: arms is "up" or "down", not {arms!r}'
        )
    if len(stripes) != 2:
        raise ValueError(
            "tile_ramp_level_crossing takes two stripe colors, the stripes and the arm"
        )
    x0 = x + 4
    with m.step(f"{title}: fill between the sleepers"):
        for g in (5, 9):
            m.add("3020", infill, at=(x + g, y - 2, z))
            m.add("3023b", road, at=(x + g, y - 4, z), rot=1)
            m.add("3023b", road, at=(x + g, y + 3, z), rot=1)
    end = m.use(
        "track_straight_run", at=(x, y, z), heading=0, count=1, color=track, title=title
    )
    with m.step(f"{title}: deck between the rails"):
        m.add("3034", infill, at=(x0, y - 1, z + 1), rot=1)
        for dy in (-1, 0):
            m.add("4162", infill, at=(x0, y + dy, z + 2), rot=1)
    panels = []
    for side, edge in ((-6, -4), (4, 3)):
        panels.append(
            (1, lambda side=side: m.add("3034", road, at=(x0, y + side, z), rot=1))
        )
        panels.append(
            (1, lambda side=side: m.add("3034", road, at=(x0, y + side, z + 1), rot=1))
        )
        panels.append(
            (1, lambda edge=edge: m.add("3460", road, at=(x0, y + edge, z + 1), rot=1))
        )
        for dy in (edge, side, side + 1):
            panels.append(
                (1, lambda dy=dy: m.add("4162", road, at=(x0, y + dy, z + 2), rot=1))
            )
    in_steps(m, f"{title}: road panels", panels)
    ramps = []
    for i in range(0, 8, 2):
        ramps.append(
            (1, lambda i=i: m.add("93606", road, at=(x0 + i, y - 10, z), rot=1))
        )
        ramps.append(
            (1, lambda i=i: m.add("93606", road, at=(x0 + i, y + 6, z), rot=3))
        )
    in_steps(m, f"{title}: ramps", ramps)
    m.keep_clear(
        ((x0, y - 10, z + 4), (x0 + 8, y + 10, z + 3 + HEADROOM)),
        "a figure or a car crossing the track",
    )
    arm = m.submodel("Crossing barrier arm", _arm(tuple(stripes)))
    # Each post: (its stud, the way the light faces as a quarter turn, the hinge base's spin, the angle that stands
    # the arm up). The near post stands right of the road with its arm reaching back across it, the far one left.
    posts = (((x0 + 8, y - 12), 2, 1, -90), ((x0 - 1, y + 11), 0, 3, -90))
    for k, ((px, py), face, spin, up) in enumerate(posts):
        with m.step(f"{title}: barrier {k + 1}"):
            m.add("3022", footing, at=(px, py, z) if k == 0 else (px - 1, py, z))
            m.stack("3062b", "White", at=(px, py, z + 1), count=2)
            lamp = m.add("4070", "White", at=(px, py, z + 7), rot=face)
            m.attach(
                "6141",
                "Trans-Red",
                onto=lamp.connectors(kind="stud", facing="+x" if face == 0 else "-x")[
                    0
                ],
            )
            top = m.add("3024", "White", at=(px, py, z + 10))
            base = m.attach(
                "44301b", "Light Bluish Gray", onto=top.connector("stud 1"), spin=spin
            )
        with m.step(f"{title}: barrier {k + 1} arm"):
            m.hinge(
                arm,
                onto=base.connector("fingers 1"),
                using="hinge:fingers 1",
                angle=up if arms == "up" else 0,
            )
    return end


def example(m):
    """A crossing on a patch of grass, its barriers up."""
    from emmet_dsl import Plate

    for half in (0, 1):
        with m.step(f"Ground {half + 1}"):
            m.fill(Plate, "Green", at=(0, 14 * half, 0), size=(16, 14))
    m.use("tile_ramp_level_crossing", x=0, y=14, z=1)
