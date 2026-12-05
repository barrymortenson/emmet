// SPDX-License-Identifier: AGPL-3.0-or-later
//! Placement by connection (plan section 08, session E3, D-59): `Handle.connector`, `m.attach`, `m.mount`, and
//! `m.hinge` on ldraw-mini, each case of `tests/fixtures/projects/attach` validated by the same connection model that
//! placed it: a tile on a bracket's side studs, a light on a side stud, a bar in a clip straight and at 45 degrees, a
//! panel built flat and mounted on side studs, and a lid on a click hinge, each piece put on its base by its
//! connectors too.

use emmet_it::{emmet_in, project};
use serde_json::json;

#[test]
fn each_joint_is_held_and_clean() {
    let dir = project("attach");
    for case in ["tile", "light", "clip", "clip45", "panel", "hinge"] {
        let (v, code) = emmet_in(&dir, &["params", "--set", &format!("case={case}")]);
        assert_eq!(code, 0, "{case}: {v}");
        let (v, code) = emmet_in(&dir, &["check"]);
        assert_eq!(code, 0, "{case}: {v}");
        assert_eq!(v["data"]["findings"], json!([]), "{case} isn't clean: {v:#}");
    }
}

#[test]
fn a_part_with_nothing_that_fits_says_what_the_joint_takes() {
    let dir = project("attach");
    let (_, code) = emmet_in(&dir, &["params", "--set", "case=mismatch"]);
    assert_eq!(code, 0);
    let (v, code) = emmet_in(&dir, &["run"]);
    assert_ne!(code, 0, "{v}");
    assert_eq!(v["error"]["code"], "MODEL_EXEC_FAILED", "{v}");
    assert_eq!(
        v["error"]["message"], "3069b has nothing that mates with clip's clip 1: a clip takes bar.",
        "{v}"
    );
    assert!(
        v["error"]["hint"].as_str().unwrap().starts_with("Its connectors: "),
        "{v}"
    );
}

/// A placed part's connectors, in the model frame: a 1 x 4 brick with studs on its side has 4 facing sideways and 4
/// up, numbered by where they are.
#[test]
fn connectors_are_named_and_found_by_kind_and_facing() {
    let dir = project("attach");
    std::fs::write(
        dir.join("model.py"),
        "from emmet_dsl import Model, model\n\n\n@model\ndef side():\n    m = Model()\n    s = m.add(\"30414\", \"Blue\", \
         at=(0, 0, 0), id=\"side\")\n    print(\"SIDE\", len(s.connectors(kind=\"stud\", facing=\"+x\")), \
         len(s.connectors(kind=\"stud\", facing=\"+z\")), s.connector(\"stud 1\"))\n    return m\n",
    )
    .unwrap();
    let (v, code) = emmet_in(&dir, &["run"]);
    assert_eq!(code, 0, "{v}");
    let log = std::fs::read_to_string(dir.join("build/run.log")).unwrap();
    let line = log
        .lines()
        .find(|l| l.starts_with("SIDE"))
        .unwrap_or_else(|| panic!("{log}"));
    assert!(line.starts_with("SIDE 4 4 <stud 1 of side at ("), "{line}");
}
