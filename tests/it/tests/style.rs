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

/// The style warnings a check gives (session E5, D-60), by rule.
fn style_rules(v: &Value) -> Vec<String> {
    let mut out: Vec<String> = v["data"]["findings"]
        .as_array()
        .unwrap()
        .iter()
        .map(|f| f["rule"].as_str().unwrap().to_string())
        .filter(|r| ["exposed_studs", "basic_parts", "dated_part", "out_of_class"].contains(&r.as_str()))
        .collect();
    out.sort();
    out
}

fn finding<'a>(v: &'a Value, rule: &str) -> &'a Value {
    v["data"]["findings"]
        .as_array()
        .unwrap()
        .iter()
        .find(|f| f["rule"] == rule)
        .unwrap_or_else(|| panic!("no {rule}: {v:#}"))
}

/// A beginner's truck (6 wide, 26 long, plain plates and bricks, its roof's studs showing) gets the three vehicle
/// warnings, each saying how far it is from a set's and naming the techniques that fix it.
#[test]
fn a_beginners_truck_gets_the_vehicle_warnings() {
    let dir = project("style-truck");
    let (v, code) = emmet_in(&dir, &["check"]);
    assert_eq!(code, 0, "{v}");
    assert_eq!(
        style_rules(&v),
        ["basic_parts", "exposed_studs", "out_of_class"],
        "{v:#}"
    );
    let f = finding(&v, "exposed_studs");
    assert_eq!(f["severity"], "warning");
    assert!(
        f["message"]
            .as_str()
            .unwrap()
            .contains("a current set's shows 25 or fewer per 100"),
        "{f}"
    );
    assert!(f["hint"].as_str().unwrap().contains("curved_slope_hood"), "{f}");
    let shown = f["parts"].as_array().unwrap();
    assert!((1..=8).contains(&shown.len()), "the parts showing the most: {f}");
    assert!(
        finding(&v, "basic_parts")["hint"]
            .as_str()
            .unwrap()
            .contains("mudguard_wheel_arch")
    );
    assert_eq!(
        finding(&v, "out_of_class")["message"],
        "The vehicle is 26 studs long at 6.9 wide; a 6-wide vehicle is 14 to 22 studs long."
    );
}

/// Each warning goes when its cause does: a class length, studs marked as shown on purpose, or a baseplate under it
/// (then it isn't a vehicle the bar measures).
#[test]
fn each_vehicle_warning_goes_with_its_cause() {
    for (setting, want) in [
        ("length=20", vec!["basic_parts", "exposed_studs"]),
        ("studded=true", vec!["basic_parts", "out_of_class"]),
        ("base=true", vec![]),
    ] {
        let dir = project("style-truck");
        let (v, code) = emmet_in(&dir, &["params", "--set", setting]);
        assert_eq!(code, 0, "{v}");
        let (v, _) = emmet_in(&dir, &["check"]);
        assert_eq!(style_rules(&v), want, "{setting}: {v:#}");
    }
}

/// The Cottage and rung 2's reference give no style warning, with the pack too; and a part no set has used since 2010
/// warns only when current sets use an alternate of it: 4085c is dated in the test pack, but its mold variant 60897
/// was last in a set in 2014, so nothing current replaces it.
#[test]
fn references_and_a_part_with_no_current_alternate_give_none() {
    let data = shared_data_with_parts();
    let dir = emmet_it::temp_dir("style-cottage").join("cottage");
    let out = emmet_it::emmet()
        .arg("--data-dir")
        .arg(data)
        .args(["new", "--template", "cottage"])
        .arg(&dir)
        .output()
        .unwrap();
    assert!(out.status.success(), "{}", emmet_it::text(&out));
    for dir in [dir, project_for("rung2-claude", data)] {
        let (v, _) = emmet_in_data(data, &dir, &["trust"]);
        let _ = v;
        let (v, code) = emmet_in_data(data, &dir, &["check"]);
        assert_eq!(code, 0, "{v}");
        assert_eq!(style_rules(&v), Vec::<String>::new(), "{}: {v:#}", dir.display());
    }
    let dir = project_for("style-measures", data);
    std::fs::write(
        dir.join("model.py"),
        "from emmet_dsl import Model, model\n\n\n@model\ndef clip():\n    \"\"\"A clip.\"\"\"\n    m = Model()\n    \
         m.add(\"3022\", \"Blue\", at=(0, 0, 0))\n    m.add(\"4085c\", \"Blue\", at=(0, 0, 1))\n    return m\n",
    )
    .unwrap();
    let (v, code) = emmet_in_data(data, &dir, &["check"]);
    assert_eq!(code, 0, "{v}");
    assert_eq!(style_rules(&v), Vec::<String>::new(), "{v:#}");
}

/// With the full pack, a dated part current sets have a replacement for warns, naming it: 3063b, the round corner
/// brick last in a set in 2010, for 85080 (E5's Done when 2 on a machine with the pack in .dev-data:
/// `cargo test -p emmet-it --test it -- --ignored dated_part`).
#[test]
#[ignore = "needs the full parts pack in .dev-data"]
fn dated_part_names_the_current_one_with_the_full_pack() {
    let data = emmet_it::repo().join(".dev-data");
    let dir = project_for("style-measures", &data);
    std::fs::write(
        dir.join("model.py"),
        "from emmet_dsl import Model, model\n\n\n@model\ndef corner():\n    \"\"\"A corner.\"\"\"\n    m = Model()\n    \
         m.add(\"3022\", \"Blue\", at=(0, 0, 0))\n    m.add(\"3063b\", \"Blue\", at=(0, 0, 1))\n    return m\n",
    )
    .unwrap();
    let (v, code) = emmet_in_data(&data, &dir, &["check"]);
    assert_eq!(code, 0, "{v}");
    let f = finding(&v, "dated_part");
    assert!(f["message"].as_str().unwrap().contains("current sets use 85080"), "{f}");
    assert_eq!(f["hint"], "Use 85080 instead.");
}
