// SPDX-License-Identifier: AGPL-3.0-or-later
//! The style measures (session E1, `docs/spec/expert-style.md`): `emmet check`'s `style` block on a fixture where each
//! measure has a known answer, `m.studded`, and the pack's shares.

use emmet_it::{emmet_in, emmet_in_data, project, project_for, shared_data_with_parts};
use serde_json::{Value, json};

fn style(v: &Value) -> Value {
    v["data"]["style"].clone()
}

#[test]
fn each_measure_has_its_known_answer() {
    let dir = project("style-measures");
    let (v, code) = emmet_in(&dir, &["check"]);
    assert_eq!(code, 0, "{v}");
    // On a 4 x 6 plate (ground, so its studs don't count): a 2 x 4 brick with a 1 x 2 tile over two of its studs (6
    // open), a 1 x 2 brick (2 open), and a curved slope (none). The tile and the slope shape; the plate and the two
    // bricks are basic. Without a parts pack the newer and dated shares are unknown.
    assert_eq!(
        style(&v),
        json!({
            "parts": 5,
            "exposed_studs": 8,
            "exposed_per_100": 160.0,
            "shaping": 0.4,
            "basic": 0.6,
            "newer": null,
            "dated": null,
            "footprint": { "width": 4.0, "length": 6.0, "height": 5.0 }
        })
    );
    let written: Value = serde_json::from_slice(&std::fs::read(dir.join("build/validation.json")).unwrap()).unwrap();
    assert_eq!(written["style"], style(&v), "build/validation.json has the same block");
}

#[test]
fn studded_parts_leave_their_studs_out() {
    let dir = project("style-measures");
    let (v, code) = emmet_in(&dir, &["params", "--set", "studded=true"]);
    assert_eq!(code, 0, "{v}");
    let (v, _) = emmet_in(&dir, &["check"]);
    assert_eq!(
        style(&v)["exposed_studs"],
        json!(6),
        "the 1 x 2 brick's 2 studs show on purpose: {v}"
    );
    let placements: Value = serde_json::from_slice(&std::fs::read(dir.join("build/placements.json")).unwrap()).unwrap();
    assert_eq!(placements["studded"], json!(["bed"]));
}

#[test]
fn the_pack_gives_the_newer_and_dated_shares() {
    let data = shared_data_with_parts();
    let dir = project_for("style-measures", data);
    let (v, code) = emmet_in_data(data, &dir, &["check"]);
    assert_eq!(code, 0, "{v}");
    let s = style(&v);
    for share in ["newer", "dated"] {
        let x = s[share]
            .as_f64()
            .unwrap_or_else(|| panic!("{share} is a number with a pack: {s}"));
        assert!((0.0..=1.0).contains(&x), "{share} is a share: {s}");
    }
}
