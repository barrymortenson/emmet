# SPDX-License-Identifier: Apache-2.0
"""Placement by connection (plan section 08, session E3, D-59): a part's studs, anti-studs, bars, bar holders, clips,
and hinge fingers, and a part or a submodel placed so its connectors mate with others.

emmet passes each part's connectors in build/part-geometry.json ("conns": kind, start, axis, a direction across it,
length, and a group for fingers, in the part's LDraw frame, LDU), read from the same LDCad data the validator checks
connections with. Here they're named by kind and number ("stud 1", "clip 2") and turned into the model's frame.

How each pair mates, from that data: a stud and an anti-stud (and a bar and a bar holder) start at the same point and
run the same way (a stud's start is its base, an anti-stud's its open end); a bar and a clip share an axis, the clip at
the bar's middle; two sets of hinge fingers share a start and run opposite ways (the validator's rule for fingers).
"""

from __future__ import annotations

import math

from . import frame
from . import technic as _t
from .errors import EmmetError

STUD = frame.STUD

# What each kind mates with.
MATES = {
    "stud": ("anti-stud",),
    "anti-stud": ("stud",),
    "bar": ("clip", "bar-holder"),
    "clip": ("bar",),
    "bar-holder": ("bar",),
    "fingers": ("fingers",),
}
# Joints that turn freely about their axis: spin is degrees for these, quarter turns for the rest.
TURNING = ("bar", "clip", "fingers")
KINDS = tuple(MATES)


class Connector:
    """A connection point of a placed part, in the model's frame: what Handle.connector returns.

    name: its kind and number ("stud 1", "anti-stud 2", "bar 1", "bar-holder 1", "clip 1", "fingers 1"); in a
    submodel copy, "<part id>:<name>". kind: the kind alone. at: its start, (x, y, z) in studs, studs, plates (a stud's
    base, an anti-stud's open end, a clip's or a bar's first end). axis: a unit direction it runs along, in the DSL's
    axes (a stud's points out of its part). facing: the axis as "+x" … "-z" when it lies along one, else None.
    length: in studs. part and id: the part it belongs to."""

    __slots__ = ("name", "kind", "at", "axis", "length", "part", "id", "pending", "_pos", "_dir", "_len", "_group")

    def __init__(self, name, kind, pos, axis, length, group, part, id, pending=False):
        self.name, self.kind, self.part, self.id, self.pending = name, kind, part, id, pending
        self._pos, self._dir, self._len, self._group = pos, axis, length, group
        self.at = tuple(frame.clean(v) for v in _t._dsl_point(pos))
        self.axis = tuple(frame.clean(v) for v in _t._unit(_t._dsl_dir(axis)))
        self.length = length / STUD

    @property
    def facing(self):
        """The axis as "+x" … "-z" when it lies along one of the DSL's axes, else None."""
        for i, name in enumerate("xyz"):
            if abs(abs(self.axis[i]) - 1) < 1e-6:
                return ("-" if self.axis[i] < 0 else "+") + name
        return None

    def __repr__(self) -> str:
        at = ", ".join(frame.num(v) for v in self.at)
        return f"<{self.name} of {self.id} at ({at}) facing {self.facing or _t.axis_words(self.axis)}>"


def _mul(a, b):
    return tuple(tuple(sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)) for i in range(3))


def _about(axis, degrees):
    """The rotation by `degrees` about the unit `axis` (LDraw directions), right-handed."""
    a = math.radians(degrees)
    c, s = math.cos(a), math.sin(a)
    x, y, z = axis
    t = 1 - c
    return _t._snap_m(
        (
            (t * x * x + c, t * x * y - s * z, t * x * z + s * y),
            (t * x * y + s * z, t * y * y + c, t * y * z - s * x),
            (t * x * z - s * y, t * y * z + s * x, t * z * z + c),
        )
    )


def _named(entries):
    """(name, kind, pos, axis, length, group) for each connector, numbered within its kind by where it is in the
    part's own frame: by z, then y, then x, lowest first, so "anti-stud 1" is the one with the lowest z, then the
    lowest y, then the lowest x."""
    counts: dict[str, int] = {}
    out = []

    def where(e):
        x, y, z = _t._dsl_point(e["pos"])
        return (e["kind"], round(z, 3), round(y, 3), round(x, 3))

    for e in sorted(entries, key=where):
        counts[e["kind"]] = counts.get(e["kind"], 0) + 1
        out.append((f"{e['kind']} {counts[e['kind']]}", e["kind"], e["pos"], e["axis"], e["len"], e.get("group")))
    return out


def local(ctx, part: str):
    """The part's connectors in its own LDraw frame, named; None before emmet has sent the part."""
    found = ctx.geometry.get(part)
    if part.startswith("?") or found is None:
        return None
    return _named(found.get("conns", []))


def world(ctx, placed, pos=(0.0, 0.0, 0.0), rot=None, prefix=""):
    """A placed part's connectors (or a submodel copy's parts', named "<part id>:<name>") in the frame `rot`, `pos`
    puts the placement in (the model's own, by default); None while any part's geometry is still coming."""
    rot = rot or frame.quarter_turns(0)
    r = _mul(rot, placed.rot)
    p = _t._apply(rot, placed.pos, pos)
    if placed.sub is not None:
        out = []
        for step in placed.sub.model._steps:
            for inner in step.parts:
                more = world(ctx, inner, p, r, f"{prefix}{inner.id}:")
                if more is None:
                    return None
                out.extend(more)
        return out
    conns = local(ctx, placed.part)
    if conns is None:
        return None
    return [
        Connector(
            prefix + name,
            kind,
            _t._apply(r, cpos, p),
            _t._unit(_t._apply(r, axis)),
            length,
            group,
            placed.part,
            placed.id,
        )
        for name, kind, cpos, axis, length, group in conns
    ]


def connector_of(ctx, placed, name, rel: str, line: int) -> Connector:
    conns = world(ctx, placed)
    if conns is None:  # emmet hasn't sent a part yet: any point will do until the next pass
        return Connector(
            str(name),
            str(name).split(" ")[0],
            (0.0, 0.0, 0.0),
            (0.0, -1.0, 0.0),
            4.0,
            None,
            placed.part,
            placed.id,
            True,
        )
    for c in conns:
        if c.name == name:
            return c
    raise EmmetError(
        "MODEL_EXEC_FAILED",
        f"{placed.id} ({placed.part}) has no connector '{name}'.",
        _offer(conns),
        rel,
        line,
    )


def _offer(conns) -> str:
    if not conns:
        return "It has none Emmet can place by: use m.add with at=, or its Technic holes."
    names = [c.name for c in conns]
    shown = ", ".join(names[:12]) + (f", and {len(names) - 12} more" if len(names) > 12 else "")
    return f"Its connectors: {shown}. Handle.connectors(kind=, facing=) lists them with where they are."


def _resolve_onto(onto, rel, line):
    targets = list(onto) if isinstance(onto, list | tuple) else [onto]
    if not targets or not all(isinstance(t, Connector) for t in targets):
        raise EmmetError(
            "MODEL_EXEC_FAILED",
            f"onto={onto!r} isn't a connector or a list of them.",
            'Pass a placed part\'s connector, like bracket.connector("stud 1"), or a list of them.',
            rel,
            line,
        )
    return targets


def _seat(kind, mate_kind, pos, axis, length):
    """The point a connector meets its mate at: a clip, and a bar against a clip, at their middles; the rest (fingers
    too, which meet start to start, running opposite ways) at their start."""
    if kind == "clip" or (kind == "bar" and mate_kind == "clip"):
        return _t._add(pos, axis, length / 2)
    return pos


class _Miss(Exception):
    """A candidate set of connectors that doesn't fit: the next one is tried, and the last one's error is raised."""

    def __init__(self, error):
        self.error = error


def pose(mine, targets, using, spin, what: str, rel: str, line: int):
    """The LDraw (pos, rotation) that mates the connectors `mine` (name, kind, pos, axis, length, group, in the piece's
    own frame) named in `using`, or the first that fit, with `targets`, turned `spin` about the joint. Two or more
    targets fix the turn by their first two; every one must then land on a connector of the piece."""
    if any(t.pending for t in targets):
        return None
    miss = None
    for chosen in _choose(mine, targets, using, what, rel, line):
        try:
            return _solve(mine, chosen, targets, using is None, spin, what, rel, line)
        except _Miss as m:
            miss = m.error
    raise miss


def _a(kind: str) -> str:
    """The kind with its article: "a stud", "an anti-stud"."""
    return f"{'an' if kind[0] in 'aeiou' else 'a'} {kind}"


def _err(message, hint, rel, line):
    return EmmetError("MODEL_EXEC_FAILED", message, hint, rel, line)


def _solve(mine, chosen, targets, auto: bool, spin, what: str, rel: str, line: int):
    n1, t1 = chosen[0], targets[0]
    # Hinge fingers run opposite ways from a shared start (one piece turned to face the other); the rest the same way.
    flip = -1 if t1.kind == "fingers" else 1
    r = _t._rotation_onto(_t._unit(n1[3]), tuple(flip * v for v in t1._dir))
    if len(targets) >= 2:
        # The second pair fixes the turn about the first joint's axis.
        n2, t2 = chosen[1], targets[1]
        v = _t._apply(r, _t._add(n2[2], n1[2], -1))
        w = _t._add(t2._pos, t1._pos, -1)
        ax = t1._dir
        vp = _t._add(v, ax, -_t._dot(v, ax))
        wp = _t._add(w, ax, -_t._dot(w, ax))
        if abs(_t._dot(v, ax) - _t._dot(w, ax)) > 0.5 or abs(math.dist(vp, (0, 0, 0)) - math.dist(wp, (0, 0, 0))) > 0.5:
            raise _Miss(
                _err(
                    f"{what}'s {n1[0]} and {n2[0]} are {frame.num(math.dist(n1[2], n2[2]) / STUD)} studs apart, and "
                    f"the connectors they go on are {frame.num(math.dist(t1._pos, t2._pos) / STUD)}.",
                    "Pick connectors the same distance apart, or attach by one and give spin=.",
                    rel,
                    line,
                )
            )
        angle = 0.0
        if math.dist(vp, (0, 0, 0)) > 1e-6:
            angle = math.degrees(
                math.atan2(_t._dot(_t._cross(_t._unit(vp), _t._unit(wp)), ax), _t._dot(_t._unit(vp), _t._unit(wp)))
            )
        r = _mul(_about(ax, angle), r)
    else:
        degrees = spin if t1.kind in TURNING else 90 * spin
        r = _mul(_about(t1._dir, degrees), r)
    seat_mine = _seat(n1[1], t1.kind, n1[2], _t._unit(n1[3]), n1[4])
    seat_target = _seat(t1.kind, n1[1], t1._pos, t1._dir, t1._len)
    pos = _t._add(seat_target, _t._apply(r, seat_mine), -1)
    # Every pair must meet once the piece is placed: the same start (fingers' too), and facing the same way (fingers
    # the opposite way). The targets past the first two take whatever connector of the piece lands on them.
    placed = [(c, _t._apply(r, c[2], pos), _t._unit(_t._apply(r, c[3]))) for c in mine]
    for i, t in enumerate(targets):
        want = chosen[i] if i < len(chosen) else None
        hit = None
        for c, at, ax in placed:
            if (want is None and auto and c[1] in MATES[t.kind]) or c is want:
                lands = t.kind in TURNING or math.dist(at, t._pos) < 0.5
                if lands and flip * _t._dot(ax, t._dir) > 0.99:
                    hit = c
                    break
        if hit is None:
            raise _Miss(
                _err(
                    (
                        f"{what}'s {want[0]} doesn't meet {t.id}'s {t.name} once the first pair is joined (it must "
                        "start where it does and face the same way)."
                        if want
                        else f"{what} has no connector that lands on {t.id}'s {t.name} once the first two are joined."
                    ),
                    "Pick connectors laid out the same on both, or attach by fewer.",
                    rel,
                    line,
                )
            )
    return pos, _t._snap_m(r)


def _choose(mine, targets, using, what: str, rel: str, line: int):
    """The piece's connectors to try against the first targets (all of them, with `using`): with `using`, the ones it
    names; else each that fits the first target, and for two or more targets each pair the same distance apart."""
    by_name = {c[0]: c for c in mine}

    def fits(c, t):
        return c[1] in MATES[t.kind] and (t.kind != "fingers" or c[5] == t._group)

    if using is not None:
        names = [using] if isinstance(using, str) else list(using)
        if len(names) != len(targets):
            raise _err(
                f"using names {len(names)} connectors for {len(targets)} to go on.",
                "Give one of the piece's connectors for each one in onto, in the same order.",
                rel,
                line,
            )
        out = []
        for name, t in zip(names, targets, strict=True):
            c = by_name.get(name)
            if c is None:
                raise _err(f"{what} has no connector '{name}'.", _offer_local(mine), rel, line)
            if not fits(c, t):
                raise _err(
                    f"{what}'s {name} doesn't mate with {t.id}'s {t.name}: "
                    f"{_a(t.kind)} takes {' or '.join(MATES[t.kind])}.",
                    _offer_local(mine, MATES[t.kind]),
                    rel,
                    line,
                )
            out.append(c)
        yield out
        return
    first = [c for c in mine if fits(c, targets[0])]
    if not first:
        raise _err(
            f"{what} has nothing that mates with {targets[0].id}'s {targets[0].name}: {_a(targets[0].kind)} takes "
            f"{' or '.join(MATES[targets[0].kind])}.",
            _offer_local(mine),
            rel,
            line,
        )
    if len(targets) == 1:
        yield [first[0]]
        return
    span = math.dist(targets[0]._pos, targets[1]._pos)
    pairs = [
        [c1, c2]
        for c1 in first
        for c2 in mine
        if c2 is not c1 and fits(c2, targets[1]) and abs(math.dist(c1[2], c2[2]) - span) < 0.5
    ]
    if not pairs:
        raise _err(
            f"{what} has no two connectors {frame.num(span / STUD)} studs apart that mate with {targets[0].name} and "
            f"{targets[1].name}.",
            "Name them with using=, or attach by one connector and give spin=.",
            rel,
            line,
        )
    yield from pairs


def _offer_local(mine, kinds=None) -> str:
    names = [c[0] for c in mine if kinds is None or c[1] in kinds]
    if not names:
        return "It has none of those."
    shown = ", ".join(names[:12]) + (f", and {len(names) - 12} more" if len(names) > 12 else "")
    return f"Its connectors: {shown}."


def sub_local(ctx, sub):
    """A submodel's parts' connectors in its own frame, named "<part id>:<name>"; None while any is still coming."""
    out = []
    for step in sub.model._steps:
        for inner in step.parts:
            conns = world(ctx, inner, prefix=f"{inner.id}:")
            if conns is None:
                return None
            out.extend((c.name, c.kind, c._pos, c._dir, c._len, c._group) for c in conns)
    return out
