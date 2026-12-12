# SPDX-License-Identifier: Apache-2.0
"""Ball joint compound angle: a panel held out past an edge on one ball joint, tilted two ways at once (up or down, and
rolled about its own length, then swung sideways), the kind of angle a single hinge can't give.

m.use("ball_joint_compound_angle", x, y, z, pitch=20, roll=25, swing=0, color="Light Bluish Gray", accent="Dark
Bluish Gray", joint_color="Dark Bluish Gray", finish="tiles", title="Angled panel") puts a plate 1 x 2 with a ball
on its end (22890) on the studs at (x, y, z), lying along x with its ball past its right end, at x + 2.5 (the
surface must end at x + 2: the ball reaches half a plate below z). On the ball goes a plate 1 x 2 with a socket
(14418) carrying a 4 x 4 plate (3031), the panel, which reaches 4 studs out from the joint and sits half a stud to
one side of the socket plate (its anti-studs fall on whole studs). roll turns the panel about its own length (-60 to
60 degrees), pitch then tips it up (negative down, -45 to 45), and swing turns it about the upright (-45 to 45):
with roll and pitch together the panel leans two ways, like a wing's dihedral and sweep, a hull plate raked in two
planes, or an armor flap. finish: "tiles" covers the panel with four 2 x 2 tiles in `color`; "two-tone" the two
outer tiles in `accent`, a stripe across its tip; "studs" leaves it bare. Returns the (x, y, z) of the ball's
center.
"""

from emmet_dsl import frame

JOB = "angle and brace"
FAMILY = "ball joints"
SCALE = ("any",)
STYLE = ("space", "sculpture", "modern")

PROVENANCE = """Emmet's own (session E10), written from the method described in Structural SHIPtember: Perfecting
LEGO Polygons for Frame and Glory and LEGO Ideas set review: 21322 Pirates of Barracuda Bay
(docs/techniques/sources.json s126, s097). Not derived from any model file."""

PARTS = ["22890", "14418", "3031", "3068b"]

SOCKET = (30, 4, 0)  # the socket's center on a 14418, in its own frame (LDU)


def _mul(a, b):
    return tuple(
        tuple(sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3))
        for i in range(3)
    )


def _put(m, part, color, point, local, r_dsl):
    """Places a part turned by r_dsl (DSL axes) so the point `local` of its own frame (LDU) lands on `point` (DSL)."""
    r = frame.to_ldraw_rotation(r_dsl)
    p = frame.to_ldraw_point(point)
    pos = [round(p[i] - sum(r[i][k] * local[k] for k in range(3)), 4) for i in range(3)]
    rr = [round(v, 6) for row in r for v in row]
    return m.add_raw(part, color, [*pos, *rr])


def build(
    m,
    x,
    y,
    z,
    pitch=20,
    roll=25,
    swing=0,
    color="Light Bluish Gray",
    accent="Dark Bluish Gray",
    joint_color="Dark Bluish Gray",
    finish="tiles",
    title="Angled panel",
):
    """The ball plate, the socket plate, and the panel; returns the ball's center."""
    if not (-45 <= pitch <= 45 and -60 <= roll <= 60 and -45 <= swing <= 45):
        raise ValueError(
            f"ball_joint_compound_angle takes a pitch of -45 to 45, a roll of -60 to 60, and a swing of "
            f"-45 to 45, not {pitch}, {roll}, {swing}"
        )
    if finish not in ("tiles", "two-tone", "studs"):
        raise ValueError(
            f"ball_joint_compound_angle's finish is 'tiles', 'two-tone', or 'studs', not {finish!r}"
        )
    with m.step(f"{title}: ball"):
        m.add("22890", joint_color, at=(x, y, z - 0.5), rot=3)
    joint = (x + 2.5, y + 0.5, z + 0.5)
    # The socket plate lies along +x from the joint (its socket toward -x, a quarter turn), rolled about its length,
    # tipped up, then swung about the upright.
    turn = _mul(
        frame.rotation(0, 0, swing),
        _mul(
            frame.rotation(0, -pitch, 0),
            _mul(frame.rotation(roll, 0, 0), frame.rotation(0, 0, 90)),
        ),
    )

    def on(part, tint, offset):
        # A part whose origin is `offset` (LDU) in the socket plate's frame.
        _put(m, part, tint, joint, tuple(SOCKET[i] - offset[i] for i in range(3)), turn)

    with m.step(f"{title}: socket and panel"):
        on("14418", joint_color, (0, 0, 0))
        # The panel's edge at the socket plate's end, its anti-studs on the plate's two studs (a 4 x 4's are on whole
        # studs, so it sits half a stud to one side).
        on("3031", color, (-20, -8, 10))
    if finish != "studs":
        with m.step(f"{title}: tiles"):
            for k, (dx, dz) in enumerate(((0, -10), (0, 30), (-40, -10), (-40, 30))):
                tint = accent if finish == "two-tone" and dx == -40 else color
                on("3068b", tint, (dx, -16, dz))
    return joint


def example(m):
    """A panel held out past a deck's edge, rolled and tipped up, beside one swung and tipped down."""
    with m.step("Deck"):
        for yy in (0, 4):
            m.add("3001", "Dark Bluish Gray", at=(0, yy, 0), rot=1)
            m.add("3020", "Dark Bluish Gray", at=(0, yy, 3), rot=1)
    m.use("ball_joint_compound_angle", x=2, y=0, z=4, pitch=20, roll=25)
    m.use(
        "ball_joint_compound_angle",
        x=2,
        y=4,
        z=4,
        pitch=-15,
        roll=-20,
        swing=25,
        finish="two-tone",
        title="Second panel",
    )
