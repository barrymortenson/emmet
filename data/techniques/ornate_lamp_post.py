# SPDX-License-Identifier: Apache-2.0
"""Ornate lamp post: a Victorian street lamp, the one-piece fluted 2 x 2 x 7 lamp post capped with a lantern under a
dish shade, with green street-name signs on the studs of the brick at its top; or a short garden lamp of the same
kind.

m.use("ornate_lamp_post", at=(x, y, z), rot=0, kind="street", flutes=6, signs=2, color="Black", light="Trans-Clear",
sign="Green", id=None) places one lamp on studs with the min corner of its 2 x 2 footprint at `at`. kind "street": the
lamp post support (2039 with 6 base flutes, or 11062 with 4: flutes picks the older or the newer look), then on its top
stud a brick with studs on four sides, a 1 x 1 round brick in `light` as the lantern, and a 3 x 3 inverted dish over
it as the shade, 8 bricks and a plate tall in all; signs (0 to 2) puts that many 1 x 2 tiles in `sign` on the brick's
side studs, toward +x and +y at rot=0, as the names of the two streets at a corner. kind "garden": a short lamp for a
path or a park, a 2 x 2 round plate with a center stud on a round plate, a stem of two round bricks, a lantern in
`light` (Trans-Yellow suits it), and a 2 x 2 dish as the shade, 3 bricks tall. Every lamp with the same settings is
one sub-assembly, built once and placed "x n", so place them inside your own step (m.repeat spaces them out). rot turns
it like any part. It returns the placed copy's Handle.
"""

JOB = "lamp"
FAMILY = "round parts"
SCALE = ("figure",)
STYLE = ("town", "classic")

PROVENANCE = """Emmet's own (session E10), written from the method described in set 40312 Streetlamps and LEGO designer
tips: how to build street-lamps (docs/techniques/sources.json s086, s087). Not derived from any model file."""

PARTS = ["2039", "11062", "4733", "3062b", "43898", "3069b", "4032b", "18674", "4740"]


def _street(m, post, color, light, signs, sign):
    with m.step("Post"):
        m.add(post, color, at=(0, 0, 0), id="post")
        cap = m.add("4733", color, at=(0.5, 0.5, 21), id="cap")
    with m.step("Lantern and signs"):
        m.add("3062b", light, at=(0.5, 0.5, 24), id="lantern")
        m.add("43898", color, at=(-0.5, -0.5, 26), id="shade")
        for k, facing in enumerate(("+x", "+y")[:signs]):
            m.attach(
                "3069b",
                sign,
                onto=cap.connectors(kind="stud", facing=facing)[0],
                id=f"sign-{k + 1}",
            )


def _garden(m, color, light):
    with m.step("Garden lamp"):
        m.add("4032b", color, at=(0, 0, 0), id="foot")
        m.add("18674", color, at=(0, 0, 1), id="base")
        m.stack("3062b", color, at=(0.5, 0.5, 2), count=2, id="stem")
        m.add("3062b", light, at=(0.5, 0.5, 8), id="lantern")
        m.add("4740", color, at=(0, 0, 11), id="shade")


def build(
    m,
    at,
    rot=0,
    kind="street",
    flutes=6,
    signs=2,
    color="Black",
    light="Trans-Clear",
    sign="Green",
    id=None,
):
    if kind not in ("street", "garden"):
        raise ValueError(
            f'ornate_lamp_post: kind is "street" or "garden", not {kind!r}'
        )
    if flutes not in (4, 6):
        raise ValueError(f"ornate_lamp_post takes 4 or 6 flutes, not {flutes}")
    if not 0 <= signs <= 2:
        raise ValueError(f"ornate_lamp_post takes 0 to 2 signs, not {signs}")
    if kind == "street":
        post = "2039" if flutes == 6 else "11062"
        lamp = m.submodel(
            "Ornate lamp post",
            _street,
            post=post,
            color=color,
            light=light,
            signs=signs,
            sign=sign,
        )
    else:
        lamp = m.submodel("Garden lamp", _garden, color=color, light=light)
    # place() sets the min corner of the copy's whole box (shade and signs too); shift it so the 2 x 2 foot is at `at`.
    (bx0, by0, _), (bx1, by1, _) = lamp.box

    def low(xs, ys):
        pts = [(px, py) for px in xs for py in ys]
        for _ in range(rot % 4):
            pts = [(-py, px) for px, py in pts]
        return min(p[0] for p in pts), min(p[1] for p in pts)

    (fx, fy), (wx, wy) = low((0, 2), (0, 2)), low((bx0, bx1), (by0, by1))
    return m.place(lamp, at=(at[0] + wx - fx, at[1] + wy - fy, at[2]), rot=rot, id=id)


def example(m):
    """A street lamp with two signs and a garden lamp beside it, on a plate."""
    with m.step("Plate"):
        m.add("3020", "Light Bluish Gray", at=(0, 0, 0), rot=1)
    with m.step("Lamps"):
        m.use("ornate_lamp_post", at=(0, 0, 1))
        m.use("ornate_lamp_post", at=(2, 0, 1), kind="garden", light="Trans-Yellow")
