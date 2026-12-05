# SPDX-License-Identifier: AGPL-3.0-or-later
from emmet_dsl import Model, model


@model
def style_measures(studded: bool = False):
    """Each style measure with a known answer (tests/it/tests/style.rs): on a 4 x 4 plate (ground), a 2 x 4 brick
    with a 1 x 2 tile over two of its studs, a 1 x 2 brick, and a curved slope. Exposed: the 2 x 4's 6 open studs and
    the 1 x 2's 2, or 6 with the 1 x 2 marked studded."""
    m = Model()
    m.add("3031", "Light Bluish Gray", at=(0, 0, 0), id="base")
    m.add("3001", "Blue", at=(0, 0, 1), id="body")
    m.add("3069b", "Blue", at=(0, 0, 4), id="tile")
    bed = m.add("3004", "Blue", at=(2, 0, 1), id="bed")
    m.add("15068", "Blue", at=(2, 2, 1), id="curve")
    if studded:
        m.studded(bed)
    return m
