// SPDX-License-Identifier: AGPL-3.0-or-later
//! Starting from an official model (session E7, D-61 to D-63): `emmet official search` and `start`, the model.py it
//! writes (its placements match the original's), the credit in the project and every export, the model's own parts
//! (installed, indexed, checked, and carried by the .mpd export), and leftover_part. The fixtures are OMR files in
//! tests/fixtures/official/; the Boutique Hotel's is trimmed to two of its models, so a fixture catalog
//! (tests/fixtures/official/catalog.json) lists it.

use std::io::{BufRead, BufReader, Write};
use std::net::TcpListener;
use std::path::{Path, PathBuf};
use std::sync::Arc;
use std::sync::atomic::{AtomicUsize, Ordering};

use emmet_core::ldraw;
use emmet_it::{emmet, envelope, fixture, official_data, seed_official, temp_dir};
use serde_json::Value;

const CAR: &str = "4436-1/4436 - Car.ldr";
const TRUCK: &str = "60054-1/60054 - car.ldr";
const HOTEL: &str = "10297-1/10297 - bowwindow.ldr";

/// `emmet --json --data-dir <official data> <args>`, with the fixture catalog when `catalog` is set and the OMR at
/// `omr` when given (never the real one).
fn official(args: &[&str], project: Option<&Path>, catalog: bool, omr: Option<&str>) -> (Value, i32) {
    official_in(official_data(), args, project, catalog, omr)
}

fn official_in(data: &Path, args: &[&str], project: Option<&Path>, catalog: bool, omr: Option<&str>) -> (Value, i32) {
    let mut cmd = emmet();
    cmd.arg("--json").arg("--data-dir").arg(data).args(args);
    if let Some(p) = project {
        cmd.arg("--project").arg(p);
    }
    if catalog {
        cmd.env("EMMET_OFFICIAL_CATALOG", fixture("official/catalog.json"));
    }
    // Nothing here may reach the real OMR: a port nothing listens on unless the test runs a server.
    cmd.env("EMMET_OMR_URL", omr.unwrap_or("http://127.0.0.1:9/omr"));
    envelope(&cmd.output().expect("run emmet"))
}

/// A new empty project, started from `model`.
fn started(name: &str, model: &str, catalog: bool) -> (PathBuf, Value) {
    let dir = temp_dir(name).join("project");
    let out = emmet()
        .arg("--data-dir")
        .arg(official_data())
        .arg("new")
        .arg(&dir)
        .output()
        .unwrap();
    assert!(out.status.success(), "{}", emmet_it::text(&out));
    let (v, code) = official(&["official", "start", model], Some(&dir), catalog, None);
    assert_eq!(code, 0, "{v}");
    (dir, v["data"].clone())
}

fn seed() {
    seed_official(official_data(), "4436-1.mpd", &[]);
    seed_official(official_data(), "60054-1.mpd", &[]);
    seed_official(official_data(), "10297-1-trimmed.mpd", &[]);
}

fn run(dir: &Path) -> Value {
    let (v, code) = official(&["run"], Some(dir), false, None);
    assert_eq!(code, 0, "{v}");
    v
}

fn check(dir: &Path) -> Value {
    let (v, code) = official(&["check"], Some(dir), false, None);
    assert!(code == 0 || code == 1, "{v}");
    v["data"].clone()
}

type Row = (String, u32, Vec<i64>);

fn rows(it: impl Iterator<Item = (String, u32, Vec<f64>)>) -> Vec<Row> {
    let mut out: Vec<Row> = it
        .map(|(p, c, m)| (p, c, m.iter().map(|v| (v * 1000.0).round() as i64).collect()))
        .collect();
    out.sort();
    out
}

fn built(dir: &Path) -> Vec<Row> {
    let v: Value = serde_json::from_str(&std::fs::read_to_string(dir.join("build/placements.json")).unwrap()).unwrap();
    rows(v["parts"].as_array().unwrap().iter().map(|p| {
        (
            p["part"].as_str().unwrap().to_string(),
            p["color"].as_u64().unwrap() as u32,
            p["matrix"]
                .as_array()
                .unwrap()
                .iter()
                .map(|x| x.as_f64().unwrap())
                .collect(),
        )
    }))
}

/// The original's parts: those under the named submodels, with the OMR's set prefix taken off embedded parts' names.
fn original(file: &str, submodels: &[&str]) -> Vec<Row> {
    let text = String::from_utf8(std::fs::read(fixture("official").join(file)).unwrap()).unwrap();
    let doc = ldraw::parse(&text).unwrap();
    rows(
        ldraw::placements::placements(&doc)
            .into_iter()
            .filter(|p| p.submodel.first().is_some_and(|s| submodels.contains(&s.as_str())))
            .map(|p| {
                let part = p.part.strip_prefix("10297 - ").unwrap_or(&p.part).to_string();
                (part, p.color, p.matrix.to_vec())
            }),
    )
}

/// Done when 1: start_from on each fixture writes a model.py whose placements match the original's: every part, color,
/// and transform, in the original's steps.
#[test]
fn start_from_matches_the_original() {
    seed();
    for (model, file, submodels, catalog, steps) in [
        (CAR, "4436-1.mpd", vec!["4436 - Car.ldr"], false, "Step 1"),
        (TRUCK, "60054-1.mpd", vec!["60054 - car.ldr"], false, "Step 1"),
        (
            HOTEL,
            "10297-1-trimmed.mpd",
            vec!["10297 - bowwindow.ldr", "10297 - barista.ldr"],
            true,
            "bowwindow: step 1",
        ),
    ] {
        let (dir, s) = started("official-match", model, catalog);
        assert!(s["unplaced"].as_array().unwrap().is_empty(), "{s}");
        let py = std::fs::read_to_string(dir.join("model.py")).unwrap();
        assert!(py.contains(&format!("with m.step({steps:?})")), "{model}: {py}");
        assert!(py.contains("COLORS = {") && py.contains("m.add_raw("), "{model}");
        let v = run(&dir);
        assert_eq!(v["data"]["parts"], s["parts"], "{model}");
        let want = original(file, &submodels);
        assert_eq!(want.len(), s["parts"].as_u64().unwrap() as usize, "{model}");
        assert_eq!(built(&dir), want, "{model}: the placements differ from the original's");
    }
}

/// Done when 2: the credit is in emmet.toml, CARD.md, model.py, and each export format; the old model.py is a version.
#[test]
fn the_credit_reaches_card_and_every_export() {
    seed();
    let (dir, s) = started("official-credit", CAR, false);
    assert_eq!(s["saved_version"], 1, "{s}");
    let credit = "Based on LEGO set 4436-1 Patrol Car (\"4436 - Car.ldr\"), an LDraw model from the Official Model \
                  Repository by Marc Giraudet [Mad_Marc], CC BY 2.0.";
    assert_eq!(s["credit"], credit);
    let toml = std::fs::read_to_string(dir.join("emmet.toml")).unwrap();
    assert!(
        toml.contains("[[credit]]") && toml.contains("set = \"4436-1\""),
        "{toml}"
    );
    let card = std::fs::read_to_string(dir.join("CARD.md")).unwrap();
    assert!(
        card.contains(&format!(
            "## Credit\n\n{credit} Source: https://library.ldraw.org/media/omr_models/1261/4436-1.mpd."
        )),
        "{card}"
    );
    assert!(card.contains("LEGO is a trademark of the LEGO Group"), "{card}");
    let py = std::fs::read_to_string(dir.join("model.py")).unwrap();
    assert!(
        py.starts_with("# SPDX-License-Identifier: CC-BY-2.0\n\"\"\"Based on LEGO set 4436-1"),
        "{py}"
    );
    for format in ["ldr", "mpd", "lpub3d"] {
        let (v, code) = official(&["export", "--format", format], Some(&dir), false, None);
        assert_eq!(code, 0, "{v}");
        assert_eq!(v["data"]["credit"], credit, "{format}");
        let text = std::fs::read_to_string(v["data"]["path"].as_str().unwrap()).unwrap();
        assert!(text.contains(&format!("0 // {credit}\n")), "{format}: {text}");
        assert!(
            text.contains("0 // Source: https://library.ldraw.org/media/omr_models/1261/4436-1.mpd"),
            "{format}"
        );
        // The credit is in the main file's header, before its first part.
        let at = text.find("0 // Based on").unwrap();
        assert!(text.find("\n1 ").unwrap() > at, "{format}");
    }
}

/// What good looks like: starting from a model and recoloring it is one call and one edit.
#[test]
fn recolor_is_one_edit() {
    seed();
    let (dir, _) = started("official-recolor", CAR, false);
    let blue = built(&{
        run(&dir);
        dir.clone()
    })
    .iter()
    .filter(|r| r.1 == 1)
    .count();
    assert!(blue > 0);
    let py = std::fs::read_to_string(dir.join("model.py")).unwrap();
    let edited = py.replacen("    1: \"Blue\",\n", "    1: \"Red\",\n", 1);
    assert_ne!(edited, py, "COLORS has Blue");
    std::fs::write(dir.join("model.py"), edited).unwrap();
    run(&dir);
    let now = built(&dir);
    assert_eq!(now.iter().filter(|r| r.1 == 1).count(), 0);
    assert_eq!(now.iter().filter(|r| r.1 == 4).count(), blue);
}

/// Done when 4 (D-63): the Boutique Hotel's own parts install beside the library under their LDraw names, run, check
/// as parts the index knows, and go inside the .mpd export, which reads back with every part. Its 73878 is in the
/// library (ldraw-mini has it), so the library's wins and it isn't installed.
#[test]
fn own_parts_run_check_and_export() {
    seed();
    let (dir, s) = started("official-own", HOTEL, true);
    let own: Vec<&str> = s["own_parts"]
        .as_array()
        .unwrap()
        .iter()
        .map(|v| v.as_str().unwrap())
        .collect();
    assert_eq!(own, ["3816bp8a", "3817bp8a"], "{s}");
    let data = official_data();
    let legs = std::fs::read_to_string(data.join("own-parts/parts/3816bp8a.dat")).unwrap();
    assert!(
        legs.contains("0 Name: 3816bp8a.dat") && legs.contains("0 !LDRAW_ORG Unofficial_Part"),
        "{legs}"
    );
    assert!(
        !data.join("own-parts/parts/73878.dat").exists(),
        "the library's 73878 wins"
    );
    let list: Value = serde_json::from_str(&std::fs::read_to_string(data.join("own-parts/own.json")).unwrap()).unwrap();
    assert_eq!(list["parts/3816bp8a.dat"]["from"], "10297-1/10297-1-trimmed.mpd");
    let (v, code) = official(&["part", "3816bp8a"], None, false, None);
    assert_eq!(code, 0, "{v}");
    run(&dir);
    let c = check(&dir);
    assert!(c["counts"].get("unknown_part").is_none(), "{c}");
    let (v, code) = official(&["export", "--format", "lpub3d"], Some(&dir), false, None);
    assert_eq!(code, 0, "{v}");
    let lpub = std::fs::read_to_string(v["data"]["path"].as_str().unwrap()).unwrap();
    assert!(lpub.contains("0 FILE 3816bp8a.dat"), "the LPub3D .mpd carries them too");
    let (v, code) = official(&["export", "--format", "mpd"], Some(&dir), false, None);
    assert_eq!(code, 0, "{v}");
    assert_eq!(v["data"]["own_parts"], serde_json::json!(["3816bp8a", "3817bp8a"]));
    let text = std::fs::read_to_string(v["data"]["path"].as_str().unwrap()).unwrap();
    assert!(text.contains("0 FILE 3816bp8a.dat") && text.contains("0 FILE 3817bp8a.dat"));
    assert!(!text.contains("0 FILE 73878.dat"), "library parts stay out of the file");
    let doc = ldraw::parse(&text).unwrap();
    let back = ldraw::placements::placements(&doc);
    assert_eq!(back.len(), s["parts"].as_u64().unwrap() as usize);
    assert_eq!(back.iter().filter(|p| p.part == "3816bp8a").count(), 1);
    assert_eq!(back.iter().filter(|p| p.part == "73878").count(), 3);
}

/// Done when 4 (D-63): the app's render mode draws a model with own parts. A render refuses when any part fails to
/// load (ADR 0005), so a PNG means the viewer got every own part from the app's library protocol.
#[test]
fn own_parts_render() {
    seed();
    let (dir, _) = started("official-render", HOTEL, true);
    let (v, code) = official(&["render", "--size", "128"], Some(&dir), false, None);
    assert_eq!(code, 0, "{v}");
    emmet_it::check_png(&std::fs::read(v["data"]["path"].as_str().unwrap()).unwrap(), 128);
}

/// D-63: rebuilding the parts index keeps the own parts' rows.
#[test]
fn a_rebuilt_index_keeps_the_own_parts() {
    seed();
    started("official-reindex", HOTEL, true);
    // A data dir of its own: rebuilding the shared one's index would pull it from under the other tests.
    let dir = temp_dir("official-reindex").join("data");
    std::fs::create_dir_all(&dir).unwrap();
    emmet_it::install_library(&dir);
    emmet_it::copy_tree(&official_data().join("own-parts"), &dir.join("own-parts"));
    let data = emmet_core::data::DataDir::at(&dir);
    emmet_core::index::build(&data).unwrap();
    let index = emmet_core::index::Index::open(&data).unwrap();
    let part = index.part("3816bp8a").unwrap().expect("3816bp8a in the rebuilt index");
    assert_eq!(part.file, "own:parts/3816bp8a.dat");
    assert!(index.part("3001").unwrap().is_some());
}

fn leftovers(c: &Value) -> Vec<String> {
    c["findings"]
        .as_array()
        .unwrap()
        .iter()
        .filter(|f| f["rule"] == "leftover_part")
        .map(|f| f["message"].as_str().unwrap().to_string())
        .collect()
}

/// Done when 3: on the 60054 pickup adaptation, the crane's turntable gone and its clips kept, leftover_part names
/// the clips and what they held (the set's spanner and mallet); putting the tools back clears it.
#[test]
fn leftover_part_on_the_pickup_adaptation() {
    seed();
    let (dir, _) = started("official-leftover", TRUCK, false);
    // The pickup: the crane and its turntable off (steps 17 and 18, but the wheels), as the first adaptation did.
    let py = std::fs::read_to_string(dir.join("model.py")).unwrap();
    let mut out = Vec::new();
    let mut step = String::new();
    for l in py.lines() {
        if l.contains("m.step(") {
            step = l.to_string();
        }
        let crane = (step.contains("\"Step 17\"") || step.contains("\"Step 18\""))
            && l.contains("m.add_raw(")
            && !l.contains("\"87697\"")
            && !l.contains("\"6014\"");
        if !crane {
            out.push(l.to_string());
        }
    }
    let pickup = out.join("\n").replace(
        "    with m.step(\"Step 17\"):\n    with m.step(\"Step 18\"):",
        "    with m.step(\"Step 18\"):",
    );
    std::fs::write(dir.join("model.py"), &pickup).unwrap();
    run(&dir);
    let found = leftovers(&check(&dir));
    assert_eq!(found.len(), 2, "{found:?}");
    assert!(
        found.iter().any(|m| m.contains("Clip") && m.contains("Spanner")),
        "{found:?}"
    );
    assert!(
        found.iter().any(|m| m.contains("Clip") && m.contains("Mallet")),
        "{found:?}"
    );

    // The tools back in their clips, where the set has them: nothing left over.
    let tools = "    with m.step(\"Tools\"):\n        m.add_raw(\"4522\", 0, (-100, -80, 80, 0, 0, 1, 0, 1, 0, -1, 0, 0))\n        \
                 m.add_raw(\"4006\", 0, (-100, -72, -20, 0, 0, 1, 0, 1, 0, -1, 0, 0))\n    return m";
    let text = std::fs::read_to_string(fixture("official/60054-1.mpd")).unwrap();
    assert!(
        text.contains("1 0 -100 -80 80 0 0 1 0 1 0 -1 0 0 4522.dat"),
        "the set's mallet moved"
    );
    std::fs::write(dir.join("model.py"), pickup.replace("    return m", tools)).unwrap();
    run(&dir);
    assert_eq!(leftovers(&check(&dir)), Vec::<String>::new());
}

/// Done when 3: every official fixture, checked whole as designed against itself, has no leftover part.
#[test]
fn no_leftover_part_on_the_originals() {
    let data = emmet_core::data::DataDir::at(official_data());
    let index = emmet_core::index::Index::ensure(&data).unwrap();
    let lib = emmet_core::ldraw::geometry::LibFiles::probe_data(&data);
    for file in ["4436-1.mpd", "60054-1.mpd", "10297-1-trimmed.mpd"] {
        let text = String::from_utf8(std::fs::read(fixture("official").join(file)).unwrap()).unwrap();
        let placements = ldraw::placements::placements(&ldraw::parse(&text).unwrap());
        let options = emmet_core::check::Options {
            original: placements.clone(),
            ..Default::default()
        };
        let v = emmet_core::check::validate(
            &index,
            &lib,
            None,
            &placements,
            &[emmet_core::check::Rule::LeftoverPart],
            &options,
            None,
        )
        .unwrap();
        assert!(v.findings.is_empty(), "{file}: {:?}", v.findings);
    }
}

/// Session E8's Done when 2 on the fixtures: the Patrol Car and the Light Repair Truck, started from and checked as
/// designed, get no style warning (basic_parts or dated_part, the style rules there are; leftover_part has its own
/// test). Before E8 the truck got basic_parts (its shaping share was 49 %), and both got warnings E8 retired; the sweep
/// over the whole catalog is in docs/spec/sessions/E8.md.
#[test]
fn official_vehicles_as_designed_get_no_style_warning() {
    seed();
    for (name, model) in [("style-car", CAR), ("style-truck", TRUCK)] {
        let (dir, _) = started(name, model, false);
        run(&dir);
        let v = check(&dir);
        assert!(
            v["style"]["parts"].as_u64().unwrap() >= 60,
            "{model} is measured as a vehicle: {v}"
        );
        let style: Vec<&Value> = v["findings"]
            .as_array()
            .unwrap()
            .iter()
            .filter(|f| f["rule"] == "basic_parts" || f["rule"] == "dated_part")
            .collect();
        assert!(style.is_empty(), "{model}: {style:#?}");
        assert!(
            v["style"]["basic"].as_f64().unwrap() <= 0.3,
            "{model} is well under the bar: {}",
            v["style"]
        );
    }
}

/// official_models' search: the closest models, newest first among close ones, each with an id start_from takes;
/// bad values are PARAM_INVALID, and nothing close says so.
#[test]
fn search_finds_the_closest_and_checks_its_values() {
    let (v, code) = official(
        &[
            "official", "search", "police", "car", "--kind", "vehicle", "--limit", "5",
        ],
        None,
        false,
        None,
    );
    assert_eq!(code, 0, "{v}");
    let models = v["data"]["models"].as_array().unwrap();
    assert_eq!(models.len(), 5);
    assert!(models.iter().any(|m| m["id"] == CAR), "{v}");
    assert!(models.iter().all(|m| m["kind"] == "vehicle" && m["missing_parts"] == 0));

    let (v, _) = official(
        &["official", "search", "police", "car", "--width", "6", "--length", "14"],
        None,
        false,
        None,
    );
    assert_eq!(
        v["data"]["models"][0]["id"], CAR,
        "the right size wins among police cars: {v}"
    );

    for bad in [
        vec!["official", "search", "car", "--kind", "boat"],
        vec!["official", "search", "car", "--limit", "11"],
        vec!["official", "search", "car", "--width=-2"],
        vec!["official", "search", "the"],
    ] {
        let (v, code) = official(&bad, None, false, None);
        assert_eq!(code, 3, "{bad:?}: {v}");
        assert_eq!(v["error"]["code"], "PARAM_INVALID", "{bad:?}");
    }
    let (v, code) = official(&["official", "search", "zyxxyz"], None, false, None);
    assert_eq!(code, 0, "{v}");
    assert!(v["data"]["models"].as_array().unwrap().is_empty());
    assert!(
        v["data"]["notes"][0]
            .as_str()
            .unwrap()
            .contains("build it from scratch"),
        "{v}"
    );

    let (v, code) = official(
        &["official", "start", "9999-1/nothing.ldr"],
        Some(&fixture("projects/dsl-v1")),
        false,
        None,
    );
    assert_eq!(code, 3, "{v}");
    assert_eq!(v["error"]["code"], "PARAM_INVALID");
}

/// E11: check reports how much of the start model is still in place. Fresh from start_from, all of the Patrol Car's 61
/// parts; with ten of its lines gone, 51; moved whole a stud to the side and recolored, still 51.
#[test]
fn check_reports_the_start_models_share() {
    seed();
    let (dir, _) = started("official-share", CAR, false);
    run(&dir);
    let start = |dir: &Path| check(dir)["start"].clone();
    let s = start(&dir);
    assert_eq!(
        (s["kept"].as_u64(), s["of"].as_u64(), s["share"].as_f64()),
        (Some(61), Some(61), Some(1.0)),
        "{s}"
    );
    assert_eq!(s["model"], "4436-1 Patrol Car's Car");

    let path = dir.join("model.py");
    let py = std::fs::read_to_string(&path).unwrap();
    let mut gone = 0;
    let fewer: String = py
        .lines()
        .map(|l| {
            let drop = l.contains("m.add_raw(") && gone < 10;
            gone += usize::from(drop);
            match drop {
                true => format!("{}pass\n", &l[..l.len() - l.trim_start().len()]),
                false => format!("{l}\n"),
            }
        })
        .collect();
    std::fs::write(&path, &fewer).unwrap();
    run(&dir);
    assert_eq!(start(&dir)["kept"], 51);

    // Every part 20 LDU along X (a stud), and every color changed: the same model, moved and recolored.
    let moved: String = fewer
        .lines()
        .map(|l| match l.find("c(").zip(l.find(", (")) {
            Some((c, at)) if l.contains("m.add_raw(") => {
                let rest = &l[at + 3..];
                let comma = rest.find(',').unwrap();
                let x: f64 = rest[..comma].trim().parse().unwrap();
                format!(
                    "{}\"Red\"{}{}{}\n",
                    &l[..c],
                    &l[l[c..].find(')').unwrap() + c + 1..at + 3],
                    x + 20.0,
                    &rest[comma..]
                )
            }
            _ => format!("{l}\n"),
        })
        .collect();
    std::fs::write(&path, moved).unwrap();
    run(&dir);
    let s = start(&dir);
    assert_eq!(s["kept"], 51, "{s}");
    assert_eq!(s["share"], 0.84);
}

/// E11: a model its file places at an angle starts square. The Patrol Car's file, with the car turned 30°, starts as
/// the car as designed: every part, color, and turn the same, every part at the same place relative to the others; the
/// turn is in emmet.toml's credit, and leftover_part, which compares with the file turned the same way, finds nothing.
#[test]
fn a_model_at_an_angle_starts_square() {
    let text = std::fs::read_to_string(fixture("official/4436-1.mpd")).unwrap();
    let turned = text.replacen(
        "1 0 0 -22 -340 1 0 0 0 1 0 0 0 1 4436 - Car.ldr",
        "1 0 37 -22 -351 0.866025 0 0.5 0 1 0 -0.5 0 0.866025 4436 - Car.ldr",
        1,
    );
    assert_ne!(turned, text, "the fixture's car line moved");
    let dir = temp_dir("official-turned");
    let models = official_data().join("official/models");
    std::fs::create_dir_all(&models).unwrap();
    let sha = emmet_it::sha256(turned.as_bytes());
    std::fs::write(models.join(format!("{sha}.mpd")), &turned).unwrap();
    let catalog: Vec<Value> =
        serde_json::from_str(&std::fs::read_to_string(fixture("official/catalog.json")).unwrap()).unwrap();
    let mut car = catalog.iter().find(|e| e["set"] == "4436-1").unwrap().clone();
    car["set"] = "4436-9".into();
    car["sha256"] = sha.into();
    let path = dir.join("catalog.json");
    std::fs::write(&path, serde_json::to_string(&[car]).unwrap()).unwrap();
    let project = dir.join("project");
    let cli = |args: &[&str]| {
        let mut cmd = emmet();
        cmd.arg("--json")
            .arg("--data-dir")
            .arg(official_data())
            .arg("--project")
            .arg(&project)
            .args(args);
        cmd.env("EMMET_OFFICIAL_CATALOG", &path)
            .env("EMMET_OMR_URL", "http://127.0.0.1:9/omr");
        envelope(&cmd.output().unwrap())
    };
    let out = emmet()
        .arg("--data-dir")
        .arg(official_data())
        .arg("new")
        .arg(&project)
        .output()
        .unwrap();
    assert!(out.status.success(), "{}", emmet_it::text(&out));
    let (v, code) = cli(&["official", "start", "4436-9/4436 - Car.ldr"]);
    assert_eq!(code, 0, "{v}");
    assert!(
        std::fs::read_to_string(project.join("emmet.toml"))
            .unwrap()
            .contains("frame = [")
    );
    let (v, code) = cli(&["run"]);
    assert_eq!(code, 0, "{v}");
    // Each part's place relative to the first part's, so the move that centers the model drops out.
    let relative = |rows: Vec<Row>| -> Vec<Row> {
        let o = rows[0].2.clone();
        let mut out: Vec<Row> = rows
            .into_iter()
            .map(|(p, c, m)| {
                let m = m
                    .iter()
                    .enumerate()
                    .map(|(i, v)| if (12..15).contains(&i) { v - o[i] } else { *v })
                    .collect();
                (p, c, m)
            })
            .collect();
        out.sort();
        out
    };
    assert_eq!(
        relative(built(&project)),
        relative(original("4436-1.mpd", &["4436 - Car.ldr"])),
        "the turned car starts as the car as designed"
    );
    let (v, code) = cli(&["check", "--rule", "leftover_part"]);
    assert_eq!(code, 0, "{v}");
    assert_eq!(v["data"]["findings"].as_array().unwrap().len(), 0, "{v}");
    assert!(v["data"]["notes"].as_array().is_none_or(|n| n.is_empty()), "{v}");
}

/// E11: the newest truck in the catalog, 10264's, is the start for "pickup" and "tow truck", and a model its file
/// places at an angle measures square: the truck's width is its body's 7 studs, not the 13.6 of its slanted box.
#[test]
fn search_finds_the_tow_truck_for_a_pickup() {
    let first = |args: &[&str]| {
        let (v, code) = official(args, None, false, None);
        assert_eq!(code, 0, "{v}");
        v["data"]["models"][0].clone()
    };
    let truck = first(&["official", "search", "pickup", "--width", "6", "--kind", "vehicle"]);
    assert_eq!(truck["id"], "10264-1/10264 - truck.ldr", "{truck}");
    assert_eq!(truck["width"], 7.0, "{truck}");
    assert_eq!(
        first(&["official", "search", "tow", "truck"])["id"],
        "10264-1/10264 - truck.ldr"
    );
}

/// A server on this machine standing in for the OMR: it serves tests/fixtures/official/ by file name and counts the
/// requests.
fn omr() -> (String, Arc<AtomicUsize>) {
    let listener = TcpListener::bind("127.0.0.1:0").unwrap();
    let url = format!("http://{}", listener.local_addr().unwrap());
    let hits = Arc::new(AtomicUsize::new(0));
    let count = hits.clone();
    std::thread::spawn(move || {
        for stream in listener.incoming().flatten() {
            count.fetch_add(1, Ordering::SeqCst);
            let mut reader = BufReader::new(&stream);
            let mut line = String::new();
            reader.read_line(&mut line).unwrap_or(0);
            let path = line.split_whitespace().nth(1).unwrap_or("").to_string();
            loop {
                let mut h = String::new();
                if reader.read_line(&mut h).unwrap_or(0) <= 2 {
                    break;
                }
            }
            let name = path.rsplit('/').next().unwrap_or("").replace("%20", " ");
            let body = if name.ends_with(".png") {
                Some(emmet_it::TINY_PNG.to_vec())
            } else {
                std::fs::read(fixture("official").join(&name)).ok()
            };
            let mut s = &stream;
            let _ = match body {
                Some(b) => s
                    .write_all(
                        format!(
                            "HTTP/1.1 200 OK\r\nContent-Length: {}\r\nConnection: close\r\n\r\n",
                            b.len()
                        )
                        .as_bytes(),
                    )
                    .and_then(|_| s.write_all(&b)),
                None => s.write_all(b"HTTP/1.1 404 Not Found\r\nContent-Length: 0\r\nConnection: close\r\n\r\n"),
            };
        }
    });
    (url, hits)
}

/// start_from downloads a model once, checked against the catalog's sha256, into the data folder (never the project);
/// a file that doesn't match is refused; official_models fetches each render once.
#[test]
fn downloads_once_and_checks_the_file() {
    // A data dir of its own with the library and nothing fetched: starting needs no Python.
    let data = temp_dir("official-download").join("data");
    std::fs::create_dir_all(&data).unwrap();
    emmet_it::install_library(&data);
    let (url, hits) = omr();
    let dir = temp_dir("official-download").join("project");
    let out = emmet()
        .arg("--data-dir")
        .arg(&data)
        .arg("new")
        .arg(&dir)
        .output()
        .unwrap();
    assert!(out.status.success());
    let (v, code) = official_in(&data, &["official", "start", CAR], Some(&dir), false, Some(&url));
    assert_eq!(code, 0, "{v}");
    assert_eq!(hits.load(Ordering::SeqCst), 1);
    let sha = emmet_it::sha256(&std::fs::read(fixture("official/4436-1.mpd")).unwrap());
    let file = data.join(format!("official/models/{sha}.mpd"));
    assert!(file.is_file());
    assert!(!dir.join("4436-1.mpd").exists());
    let (v, code) = official_in(&data, &["official", "start", CAR], Some(&dir), false, Some(&url));
    assert_eq!(code, 0, "{v}");
    assert_eq!(hits.load(Ordering::SeqCst), 1, "a second start reads the file it has");

    // The catalog's sha256 for the trimmed hotel doesn't match what this server sends under the full file's name.
    let bad = temp_dir("official-download").join("catalog.json");
    let text = std::fs::read_to_string(fixture("official/catalog.json")).unwrap();
    std::fs::write(&bad, text.replace("10297-1-trimmed.mpd", "60054-1.mpd")).unwrap();
    let mut cmd = emmet();
    cmd.arg("--json")
        .arg("--data-dir")
        .arg(&data)
        .args(["official", "start", HOTEL, "--project"])
        .arg(&dir);
    cmd.env("EMMET_OFFICIAL_CATALOG", &bad).env("EMMET_OMR_URL", &url);
    let (v, code) = envelope(&cmd.output().unwrap());
    assert_ne!(code, 0, "{v}");
    assert!(
        v["error"]["message"]
            .as_str()
            .unwrap()
            .contains("isn't the file the catalog lists"),
        "{v}"
    );

    let (v, code) = official_in(
        &data,
        &["official", "search", "patrol", "car", "--limit", "2", "--renders"],
        None,
        false,
        Some(&url),
    );
    assert_eq!(code, 0, "{v}");
    let render = v["data"]["models"][0]["render"].as_str().expect("a render path");
    let cat = emmet_core::official::catalog().unwrap();
    let id = cat
        .get(v["data"]["models"][0]["id"].as_str().unwrap())
        .unwrap()
        .1
        .model_id;
    assert_eq!(
        Path::new(render),
        std::path::absolute(data.join(format!("official/renders/{id}.png"))).unwrap()
    );
    let before = hits.load(Ordering::SeqCst);
    official_in(
        &data,
        &["official", "search", "patrol", "car", "--limit", "2", "--renders"],
        None,
        false,
        Some(&url),
    );
    assert_eq!(hits.load(Ordering::SeqCst), before, "renders are fetched once");
}

/// D-62's order, on a catalog made for it: among close matches the newest first, then the rest by score; a size asked
/// for counts; and `runnable` leaves out a model with parts nowhere.
#[test]
fn search_puts_the_newest_close_match_first() {
    let entry = |set: &str, year: u16, words: &[&str], footprint: [f64; 3], missing: usize| {
        serde_json::json!({
            "set": set, "set_name": set, "theme": "City", "year": year, "model_id": 1, "file": format!("{set}.mpd"),
            "sha256": "x", "submodels": [format!("{set} - car.ldr")], "kind": "vehicle", "words": words, "parts": 60,
            "main_parts": false, "own_parts": 0, "missing_parts": missing, "footprint": footprint,
            "exposed_per_100": 0, "shaping": 0.5, "basic": 0, "newer": null, "author": "A Builder", "license": "CC BY 4.0",
        })
    };
    let catalog = serde_json::json!([
        entry("1-1", 2010, &["police", "car"], [6.0, 14.0, 6.0], 0),
        entry("2-1", 2016, &["police", "car"], [6.0, 14.0, 6.0], 0),
        entry("3-1", 2014, &["police", "car"], [6.0, 14.0, 6.0], 0),
        entry("4-1", 2020, &["police", "boat"], [8.0, 30.0, 6.0], 0),
        entry("5-1", 2021, &["police", "car"], [6.0, 14.0, 6.0], 3),
        entry("6-1", 2022, &["police", "car"], [8.0, 14.0, 6.0], 0),
    ]);
    let path = temp_dir("official-order").join("catalog.json");
    std::fs::write(&path, catalog.to_string()).unwrap();
    let search = |args: &[&str]| {
        let mut cmd = emmet();
        cmd.arg("--json")
            .arg("--data-dir")
            .arg(official_data())
            .args(["official", "search"])
            .args(args);
        cmd.env("EMMET_OFFICIAL_CATALOG", &path)
            .env("EMMET_OMR_URL", "http://127.0.0.1:9/omr");
        let (v, code) = envelope(&cmd.output().unwrap());
        assert_eq!(code, 0, "{v}");
        v["data"]["models"]
            .as_array()
            .unwrap()
            .iter()
            .map(|m| m["set"].as_str().unwrap().to_string())
            .collect::<Vec<_>>()
    };
    // The cars match both words: close, newest first. The boat matches one: after them. 5-1 has parts nowhere.
    assert_eq!(search(&["police", "car"]), ["6-1", "2-1", "3-1", "1-1", "4-1"]);
    assert_eq!(search(&["police", "car", "--all", "--limit", "2"]), ["6-1", "5-1"]);
    // Asked for 6 wide, the newest car is 8 wide: no longer close, it goes after the 6-wide ones (E11).
    assert_eq!(
        search(&["police", "car", "--width", "6"]),
        ["2-1", "3-1", "1-1", "6-1", "4-1"]
    );
    // Asked for the boat's size, its 30-stud length outweighs the cars' match.
    assert_eq!(search(&["police", "--width", "8", "--length", "30"])[0], "4-1");
}

/// The project's seed orders the five newest close sets (E10, Barry 2026-12-10): two builds of one prompt start from
/// different models, and they stay D-62's modern ones. Each set gives one model, its best match then its biggest file,
/// and a piece under 30 parts (a figure) is left out; an older close set stays after the five, and a far one last.
/// The first in the seed's order is the project's pick. With no project, or with `--closest` (a build from a photo),
/// D-62's order, every file listed, no pick.
#[test]
fn the_project_seed_orders_the_newest_close_sets_and_picks_one() {
    let entry = |set: &str, year: u16, words: &[&str], model: &str, parts: usize| {
        serde_json::json!({
            "set": set, "set_name": set, "theme": "City", "year": year, "model_id": 1, "file": format!("{set}.mpd"),
            "sha256": "x", "submodels": [format!("{} - {model}.ldr", set.split('-').next().unwrap())], "kind": "building",
            "words": words, "parts": parts, "main_parts": false, "own_parts": 0, "missing_parts": 0, "footprint": [16.0, 16.0, 20.0],
            "exposed_per_100": 0, "shaping": 0.5, "basic": 0, "newer": null, "author": "A Builder",
            "license": "CC BY 4.0",
        })
    };
    let house = |set: &str, year: u16| entry(set, year, &["family", "house"], "house", 600);
    let catalog = serde_json::json!([
        house("1-1", 2020),
        entry("1-1", 2020, &["family", "house"], "garage", 200),
        entry("1-1", 2020, &["family", "house"], "figure", 20),
        house("2-1", 2019),
        house("3-1", 2017),
        house("4-1", 2016),
        house("5-1", 2008),
        house("7-1", 2005),
        entry("6-1", 2021, &["house", "boat"], "house", 600),
    ]);
    let base = temp_dir("official-seed-order");
    let path = base.join("catalog.json");
    std::fs::write(&path, catalog.to_string()).unwrap();
    let ranked = |project: Option<&std::path::Path>, closest: bool| {
        let mut cmd = emmet();
        cmd.arg("--json").arg("--data-dir").arg(official_data());
        if let Some(p) = project {
            cmd.arg("--project").arg(p);
        }
        cmd.args(["official", "search", "family", "house", "--limit", "10"])
            .env("EMMET_OFFICIAL_CATALOG", &path)
            .env("EMMET_OMR_URL", "http://127.0.0.1:9/omr");
        if closest {
            cmd.arg("--closest");
        }
        let (v, code) = envelope(&cmd.output().unwrap());
        assert_eq!(code, 0, "{v}");
        let models = v["data"]["models"].as_array().unwrap();
        let first = models.first().and_then(|m| m["id"].as_str()).map(String::from);
        let pick = v["data"]["pick"].as_str().map(String::from);
        let order = models
            .iter()
            .map(|m| format!("{} {}", m["set"].as_str().unwrap(), m["model"].as_str().unwrap()))
            .collect::<Vec<_>>();
        (order, pick, first)
    };
    let search = |project: Option<&std::path::Path>| ranked(project, false);
    let (d62, pick, _) = search(None);
    assert_eq!(pick, None, "with no project, no pick");
    let sets: Vec<&str> = d62.iter().map(|m| m.split(' ').next().unwrap()).collect();
    assert_eq!(
        sets,
        ["1-1", "1-1", "1-1", "2-1", "3-1", "4-1", "5-1", "7-1", "6-1"],
        "with no project, D-62's order: {d62:?}"
    );
    let mut firsts = std::collections::BTreeSet::new();
    for seed in 1..=8u64 {
        let dir = base.join(format!("s{seed}"));
        let out = emmet()
            .env("EMMET_NEW_SEED", seed.to_string())
            .arg("--data-dir")
            .arg(official_data())
            .args(["new", "--template", "empty"])
            .arg(&dir)
            .output()
            .unwrap();
        assert!(out.status.success(), "{}", String::from_utf8_lossy(&out.stderr));
        let (order, pick, first) = search(Some(&dir));
        assert_eq!(
            search(Some(&dir)).0,
            order,
            "seed {seed} orders them the same way twice"
        );
        assert!(pick.is_some(), "seed {seed}: a seeded project gets a pick");
        assert_eq!(pick, first, "seed {seed}: the pick is the first in the seed's order");
        assert_eq!(
            order.len(),
            7,
            "seed {seed}: one model a set, the figure left out: {order:?}"
        );
        let mut newest = order[..5].to_vec();
        newest.sort();
        assert_eq!(
            newest,
            ["1-1 house", "2-1 house", "3-1 house", "4-1 house", "5-1 house"],
            "seed {seed}: the five newest close sets first, 1-1 by its biggest file"
        );
        assert_eq!(
            order[5..],
            ["7-1 house", "6-1 house"],
            "seed {seed}: the older close set, then the far one"
        );
        firsts.insert(order[0].clone());
        // A build from a photo or a described look asks for the closest: D-62's order and no pick, whatever the seed.
        let (closest, pick, _) = ranked(Some(&dir), true);
        assert_eq!(closest, d62, "seed {seed} with --closest: D-62's order");
        assert_eq!(pick, None, "seed {seed} with --closest: no pick");
    }
    assert!(firsts.len() >= 3, "8 seeds put only {firsts:?} first");
    let text = emmet()
        .arg("--data-dir")
        .arg(official_data())
        .arg("--project")
        .arg(base.join("s1"))
        .args(["official", "search", "family", "house"])
        .env("EMMET_OFFICIAL_CATALOG", &path)
        .env("EMMET_OMR_URL", "http://127.0.0.1:9/omr")
        .output()
        .unwrap();
    let text = String::from_utf8_lossy(&text.stdout);
    assert!(
        text.contains("This project's pick: "),
        "the summary names the pick: {text}"
    );
}

/// D-63: own.json keeps every record when two starts install at once, gets back a record a stopped install lost, and
/// an own part another model installed with other content is kept and reported.
#[test]
fn own_parts_are_recorded_and_kept() {
    let data = temp_dir("official-own-json").join("data");
    std::fs::create_dir_all(&data).unwrap();
    emmet_it::install_library(&data);
    seed_official(&data, "10297-1-trimmed.mpd", &[]);
    let start = |data: PathBuf, n: usize| {
        let dir = temp_dir("official-own-json").join(format!("p{n}"));
        let out = emmet()
            .arg("--data-dir")
            .arg(&data)
            .arg("new")
            .arg(&dir)
            .output()
            .unwrap();
        assert!(out.status.success());
        official_in(&data, &["official", "start", HOTEL], Some(&dir), true, None)
    };
    let threads: Vec<_> = (0..2)
        .map(|n| {
            let data = data.clone();
            std::thread::spawn(move || start(data, n))
        })
        .collect();
    for t in threads {
        let (v, code) = t.join().unwrap();
        assert_eq!(code, 0, "{v}");
    }
    let list = data.join("own-parts/own.json");
    let records = |path: &Path| -> Value { serde_json::from_str(&std::fs::read_to_string(path).unwrap()).unwrap() };
    for part in ["parts/3816bp8a.dat", "parts/3817bp8a.dat"] {
        assert_eq!(records(&list)[part]["author"], "Philippe Hurbain [Philo]", "{part}");
    }
    assert!(!data.join("own-parts/.lock").exists());

    std::fs::remove_file(&list).unwrap();
    let (v, code) = start(data.clone(), 2);
    assert_eq!(code, 0, "{v}");
    assert_eq!(
        records(&list)["parts/3816bp8a.dat"]["from"],
        "10297-1/10297-1-trimmed.mpd"
    );

    let legs = data.join("own-parts/parts/3816bp8a.dat");
    std::fs::write(&legs, "0 Another model's 3816bp8a\n").unwrap();
    let (v, code) = start(data.clone(), 3);
    assert_eq!(code, 0, "{v}");
    assert_eq!(v["data"]["kept"], serde_json::json!(["3816bp8a"]));
    assert_eq!(std::fs::read_to_string(&legs).unwrap(), "0 Another model's 3816bp8a\n");
}

/// leftover_part on a project that didn't start from an official model finds nothing and notes nothing, and one whose
/// original can't be read says the rule didn't run instead of passing for clean.
#[test]
fn leftover_part_says_when_it_cannot_run() {
    seed();
    let plain = emmet_it::project_for("dsl-v1", official_data());
    let c = check(&plain);
    assert!(
        c["counts"].get("leftover_part").is_none() && c.get("notes").is_none(),
        "{c}"
    );

    let (dir, _) = started("official-no-original", TRUCK, false);
    let toml = std::fs::read_to_string(dir.join("emmet.toml")).unwrap();
    let toml = toml.replace("model = \"60054-1/60054 - car.ldr\"", "model = \"9999-1/gone.ldr\"");
    std::fs::write(dir.join("emmet.toml"), toml).unwrap();
    let c = check(&dir);
    let notes = c["notes"].as_array().expect("a note");
    assert!(
        notes[0].as_str().unwrap().starts_with("leftover_part didn't run:"),
        "{c}"
    );
}
