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

/// A fresh copy of the attach fixture running `body` (the inside of the model function, after `m = Model()` and the 4 x
/// 6 base, before `return m`): the run's envelope, its exit code, and the lines it printed.
fn run_body(body: &str) -> (serde_json::Value, i32, Vec<String>) {
    let dir = project("attach");
    let indented: String = body.lines().map(|l| format!("    {l}\n")).collect();
    std::fs::write(
        dir.join("model.py"),
        format!(
            "from emmet_dsl import Model, model\n\n\ndef panel(m):\n    m.add(\"3020\", \"Red\", at=(0, 0, 0), id=\"plate\")\n\n\n\
             def lid(m):\n    m.add(\"44302b\", \"Light Bluish Gray\", at=(0, 0, 0), id=\"top\")\n\n\n@model\ndef probe():\n    \
             m = Model()\n    base = m.add(\"3032\", \"Light Bluish Gray\", at=(0, 0, 0), id=\"base\")\n{indented}    return m\n"
        ),
    )
    .unwrap();
    let (v, code) = emmet_in(&dir, &["run"]);
    let log = std::fs::read_to_string(dir.join("build/run.log")).unwrap_or_default();
    (
        v,
        code,
        log.lines()
            .filter(|l| l.starts_with("OUT "))
            .map(String::from)
            .collect(),
    )
}

fn numbers(line: &str) -> Vec<f64> {
    line.split(|c: char| !(c.is_ascii_digit() || c == '.' || c == '-'))
        .filter_map(|w| w.parse().ok())
        .collect()
}

/// The turn each joint is given lands: spin=1 turns a 1 x 2 tile on a stud a quarter (its box turns), a clip hung on a
/// bar at 45 degrees faces 45 degrees from the clip at 0, and a lid on a hinge at -30 lifts its far edge, at +30 tips it down.
#[test]
fn spin_and_angle_turn_the_joint() {
    let (v, code, out) = run_body(
        "a = m.attach(\"3069b\", \"Red\", onto=base.connector(\"stud 1\"), id=\"a\")\n\
         b = m.attach(\"3069b\", \"Red\", onto=base.connector(\"stud 13\"), spin=1, id=\"b\")\n\
         print(\"OUT\", a.max[0] - a.min[0], a.max[1] - a.min[1], b.max[0] - b.min[0], b.max[1] - b.min[1])\n\
         clip = m.attach(\"11476\", \"Black\", onto=base.connector(\"stud 9\"), id=\"clip\")\n\
         bar = m.attach(\"87994\", \"Black\", onto=clip.connector(\"clip 1\"), id=\"bar\")\n\
         for s in (0, 45):\n    hung = m.attach(\"11476\", \"Black\", onto=bar.connector(\"bar 1\"), spin=s, id=f\"hung{s}\")\n    \
         print(\"OUT bar\", s, *hung.connector(\"anti-stud 1\").axis)\n\
         h = m.attach(\"44301b\", \"Light Bluish Gray\", onto=base.connector(\"stud 20\"), id=\"hinge\")\n\
         for a in (0, -30, 30):\n    lid_ = m.hinge(m.submodel(\"lid\", lid), onto=h.connector(\"fingers 1\"), using=\"top:fingers 1\", \
         angle=a, id=f\"lid{a}\")\n    print(\"OUT lid\", a, lid_.max[2], lid_.min[2])",
    );
    assert_eq!(code, 0, "{v}");
    let tiles = numbers(&out[0]);
    assert_eq!(
        (tiles[0], tiles[1]),
        (tiles[3], tiles[2]),
        "spin=1 turns the tile a quarter: {out:?}"
    );
    let axis = |s: &str| {
        let n = numbers(out.iter().find(|l| l.starts_with(&format!("OUT bar {s} "))).unwrap());
        (n[1], n[2], n[3])
    };
    let (a, b) = (axis("0"), axis("45"));
    let cos = a.0 * b.0 + a.1 * b.1 + a.2 * b.2;
    assert!((cos.abs() - 45f64.to_radians().cos()).abs() < 1e-3, "{a:?} {b:?}");
    let lid = |s: &str| numbers(out.iter().find(|l| l.starts_with(&format!("OUT lid {s} "))).unwrap());
    // -30 lifts the far edge (a 2-stud lid, sin 30 of it: 3 plates); +30 tips it down below flat.
    assert!(lid("-30")[1] > lid("0")[1] + 2.5, "{out:?}");
    assert!(lid("30")[2] < lid("0")[2] - 2.5, "{out:?}");
}

/// Each way an attach can't work says what to change.
#[test]
fn each_misuse_says_what_to_change() {
    for (body, message) in [
        (
            "m.attach(\"3069b\", \"Red\", onto=base.connector(\"stud 1\"), using=[\"anti-stud 1\", \"anti-stud 2\"])",
            "using names 2 connectors for 1 to go on.",
        ),
        (
            "m.attach(\"3069b\", \"Red\", onto=base.connector(\"stud 1\"), using=\"anti-stud 9\")",
            "3069b has no connector 'anti-stud 9'.",
        ),
        (
            "c = m.attach(\"11476\", \"Black\", onto=base.connector(\"stud 1\"))\nm.attach(\"87994\", \"Black\", \
             onto=c.connector(\"clip 1\"), using=\"bar 2\")",
            "87994 has no connector 'bar 2'.",
        ),
        (
            "m.attach(\"3069b\", \"Red\", onto=[base.connector(\"stud 1\"), base.connector(\"stud 13\")])",
            "3069b has no two connectors 3 studs apart that mate with stud 1 and stud 13.",
        ),
        (
            "m.attach(\"3069b\", \"Red\", onto=[base.connector(\"stud 1\"), base.connector(\"stud 2\")], spin=1)",
            "spin goes with a single connector in onto; a list already fixes the turn.",
        ),
        (
            "m.hinge(m.submodel(\"panel\", panel), onto=base.connector(\"stud 1\"), using=\"plate:anti-stud 1\", angle=0)",
            "base's stud 1 is a stud, which doesn't turn.",
        ),
        (
            "with m.mirror(\"x\", about=3):\n    m.attach(\"3069b\", \"Red\", onto=base.connector(\"stud 1\"))",
            "attach can't be mirrored yet.",
        ),
        (
            "m.attach(\"3069b\", \"Red\", onto=[])",
            "onto=[] isn't a connector or a list of them.",
        ),
        (
            "m.attach(\"3069b\", \"Red\", onto=\"stud 1\")",
            "onto='stud 1' isn't a connector or a list of them.",
        ),
        ("base.connector(\"stud 99\")", "base (3032) has no connector 'stud 99'."),
    ] {
        let (v, code, _) = run_body(body);
        assert_ne!(code, 0, "{body}: {v}");
        assert_eq!(v["error"]["message"], message, "{body}: {v}");
    }
}

/// Parts go on parts that went on by their connectors, a submodel copy's connectors are where the copy put them, and
/// a part goes on them too: a brick on the base, a plate on the brick, a panel mounted on its side studs, and a tile on
/// the panel's studs, all clean.
#[test]
fn chains_and_copies_place_where_they_landed() {
    let (v, code, out) = run_body(
        "brick = m.attach(\"30414\", \"Blue\", onto=base.connector(\"stud 1\"), id=\"brick\")\n\
         plate = m.attach(\"3023b\", \"Blue\", onto=brick.connector(\"stud 5\"), id=\"plate2\")\n\
         copy = m.mount(m.submodel(\"panel\", panel), onto=brick.connectors(kind=\"stud\", facing=\"+x\")[:2], \
         using=[\"plate:anti-stud 1\", \"plate:anti-stud 2\"], id=\"panel\")\n\
         stud = copy.connector(\"plate:stud 1\")\n\
         print(\"OUT\", stud.facing, *stud.at)\n\
         m.attach(\"3069b\", \"Red\", onto=stud, id=\"tile\")",
    );
    assert_eq!(code, 0, "{v}");
    assert!(
        out[0].starts_with("OUT +x "),
        "the panel's studs face out with the side studs: {out:?}"
    );
    assert!(numbers(&out[0])[1] > 0.0, "{out:?}");
}

/// A whole row goes on at once, as the doctrine shows it: a 1 x 4 plate on all four side studs of a 1 x 4 brick is clean;
/// a 1 x 2 tile on three of them fails at the third, and a hinge takes one connector.
#[test]
fn a_row_of_connectors_goes_on_together() {
    let (v, code, _) = run_body(
        "side = m.attach(\"30414\", \"Blue\", onto=base.connector(\"stud 1\"), id=\"side\")\n\
         m.attach(\"3710\", \"Red\", onto=side.connectors(kind=\"stud\", facing=\"+x\"), id=\"row\")",
    );
    assert_eq!(code, 0, "{v}");
    for (body, message) in [
        (
            "side = m.attach(\"30414\", \"Blue\", onto=base.connector(\"stud 1\"))\n\
             m.attach(\"3069b\", \"Red\", onto=side.connectors(kind=\"stud\", facing=\"+x\")[:3])",
            "3069b has no connector that lands on part/1's stud 3 once the first two are joined.",
        ),
        (
            "h = m.attach(\"44301b\", \"Light Bluish Gray\", onto=base.connector(\"stud 1\"))\n\
             m.hinge(m.submodel(\"lid\", lid), onto=[h.connector(\"fingers 1\")] * 2, using=[\"top:fingers 1\"] * 2, \
             angle=0)",
            "angle goes with a single connector in onto; a list already fixes the turn.",
        ),
    ] {
        let (v, code, _) = run_body(body);
        assert_ne!(code, 0, "{body}: {v}");
        assert_eq!(v["error"]["message"], message, "{body}: {v}");
    }
}
