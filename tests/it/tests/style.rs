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

/// The style warnings a check gives (session E5, D-60; E8, D-64), by rule.
fn style_rules(v: &Value) -> Vec<String> {
    let mut out: Vec<String> = v["data"]["findings"]
        .as_array()
        .unwrap()
        .iter()
        .map(|f| f["rule"].as_str().unwrap().to_string())
        .filter(|r| ["basic_parts", "dated_part"].contains(&r.as_str()))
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

/// A beginner's truck (plain plates and bricks on car_wheels) has more plain parts than any current set's vehicle, so
/// it gets basic_parts, which says how far it is from a set's and sends the agent to an official model first. Its
/// showing studs and its length are measures only (E8): official City vehicles show as many and run as long.
#[test]
fn a_beginners_truck_gets_basic_parts() {
    let dir = project("style-truck");
    let (v, code) = emmet_in(&dir, &["check"]);
    assert_eq!(code, 0, "{v}");
    assert_eq!(style_rules(&v), ["basic_parts"], "{v:#}");
    let f = finding(&v, "basic_parts");
    assert_eq!(f["severity"], "warning");
    let message = f["message"].as_str().unwrap();
    let basic = (style(&v)["basic"].as_f64().unwrap() * 100.0).round();
    assert!(
        message.starts_with(&format!("Plain bricks and plates are {basic:.0} %")),
        "{f}"
    );
    let hint = f["hint"].as_str().unwrap();
    assert!(
        hint.contains("official_models") && hint.contains("mudguard_wheel_arch"),
        "{f}"
    );
    let shown = f["parts"].as_array().unwrap();
    assert!((1..=8).contains(&shown.len()), "some of the plain parts: {f}");
}

/// On a baseplate the truck isn't a vehicle the bar measures, and neither its length nor its studs bring a warning
/// back.
#[test]
fn basic_parts_goes_with_its_cause() {
    for (setting, want) in [
        ("base=true", vec![]),
        ("length=20", vec!["basic_parts"]),
        ("studded=true", vec!["basic_parts"]),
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

fn facing(v: &Value) -> Vec<String> {
    let mut out: Vec<String> = v["data"]["findings"]
        .as_array()
        .unwrap()
        .iter()
        .filter(|f| f["rule"] == "vehicle_facing")
        .map(|f| f["parts"][0].as_str().unwrap().to_string())
        .collect();
    out.sort();
    out
}

/// vehicle_facing (session E11): a hood slope ahead of the windscreen that falls toward the cab, and a lamp lying on top
/// of the back, each get a warning naming the part, as Barry's E11 pickup had them; turned the right way, or left off,
/// neither does.
#[test]
fn a_hood_on_backwards_and_a_lamp_on_top_get_vehicle_facing() {
    for (hood, lamp, want) in [
        ("front", "none", vec![]),
        ("cab", "none", vec!["hood"]),
        ("front", "up", vec!["lamp"]),
        ("cab", "up", vec!["hood", "lamp"]),
    ] {
        let dir = project("facing-truck");
        let (v, code) = emmet_in(
            &dir,
            &[
                "params",
                "--set",
                &format!("hood={hood}"),
                "--set",
                &format!("lamp={lamp}"),
            ],
        );
        assert_eq!(code, 0, "{v}");
        let (v, _) = emmet_in(&dir, &["check"]);
        assert_eq!(facing(&v), want, "hood={hood} lamp={lamp}: {v:#}");
        for f in v["data"]["findings"]
            .as_array()
            .unwrap()
            .iter()
            .filter(|f| f["rule"] == "vehicle_facing")
        {
            assert_eq!(f["severity"], "warning");
            let message = f["message"].as_str().unwrap();
            assert!(
                message.contains("falls toward the cab") || message.contains("faces up"),
                "{f}"
            );
        }
    }
}
