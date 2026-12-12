// SPDX-License-Identifier: AGPL-3.0-or-later
//! The build guides (session 3D, `crates/emmet-cli/doctrine/guides/`): every scale and style the app's Options offer
//! has one, each answers to its other names, `emmet guide` with no name gives the ones for the project's `[build]`,
//! and every technique a guide names exists.

use std::collections::BTreeSet;

use emmet_core::python::TECHNIQUES;
use emmet_it::{emmet, emmet_in, emmet_json, repo, shared_data, temp_dir, text};
use serde_json::Value;

/// The choice ids of one build setting in the Options tab (`apps/desktop/src/Options.tsx`'s BRIEF).
fn options(setting: &str) -> Vec<String> {
    let src = std::fs::read_to_string(repo().join("apps/desktop/src/Options.tsx")).unwrap();
    let start = src
        .find(&format!("  {setting}: {{"))
        .unwrap_or_else(|| panic!("Options.tsx has no {setting}"));
    let block = &src[start..];
    let block = &block[..block.find("\n  },").expect("the setting's block ends")];
    block
        .split("{ id: \"")
        .skip(1)
        .map(|s| s[..s.find('"').unwrap()].to_string())
        .collect()
}

fn guide(name: &str) -> Value {
    let (v, code) = emmet_json(&["guide", name]);
    assert_eq!(code, 0, "no guide for {name:?}: {v:#}");
    v["data"]["guides"][0].clone()
}

#[test]
fn every_size_and_style_the_options_offer_has_a_guide() {
    for (setting, kind) in [("size", "scale"), ("style", "style")] {
        let ids = options(setting);
        assert!(ids.len() >= 6, "{setting}: {ids:?}");
        for id in ids {
            let g = guide(&id);
            assert_eq!(g["kind"], kind, "{id}: {g:#}");
            assert!(g["text"].as_str().unwrap().len() > 800, "{id}'s guide is too thin");
        }
    }
}

#[test]
fn a_guide_answers_to_its_other_names() {
    for (asked, name) in [
        ("Figure scale", "figure-scale"),
        ("minifig", "figure-scale"),
        ("Car 1:8", "car-1-8"),
        // Size's words for them (Barry 2026-11-10).
        ("Display", "large"),
        ("1:8", "car-1-8"),
        ("voxel", "blocky"),
        ("sci-fi", "space"),
        ("garden", "landscaping"),
        ("furniture", "interiors"),
        ("trucks", "vehicles"),
    ] {
        assert_eq!(guide(asked)["name"], name, "{asked}");
    }
    let (v, code) = emmet_json(&["guide", "steampunkk"]);
    assert_ne!(code, 0);
    assert_eq!(v["error"]["code"], "PARAM_INVALID");
}

/// With no name, `guide` reads the project's `[build]`: its scale's and style's guides, figure scale's when no scale
/// is set; a scale or style in the user's own words (a scale's name given as the style, say) gets a note and the list;
/// no settings get the list and what to do.
#[test]
fn with_no_name_it_gives_the_guides_for_the_build_settings() {
    let dir = temp_dir("guide-build").join("p");
    let out = emmet()
        .arg("--data-dir")
        .arg(shared_data())
        .args(["new", "--template", "empty"])
        .arg(&dir)
        .output()
        .unwrap();
    assert!(out.status.success(), "{}", text(&out));
    let toml = std::fs::read_to_string(dir.join("emmet.toml")).unwrap();
    let with = |build: &str| {
        std::fs::write(dir.join("emmet.toml"), format!("{toml}\n{build}")).unwrap();
        let (v, code) = emmet_in(&dir, &["guide"]);
        assert_eq!(code, 0, "{v:#}");
        let names: Vec<&str> = v["data"]["guides"]
            .as_array()
            .map(|a| a.iter().map(|g| g["name"].as_str().unwrap()).collect())
            .unwrap_or_default();
        (names.join(" "), v)
    };

    let (names, v) = with("[build]\nsize = \"Micropolis\"\nstyle = \"Town\"\n");
    assert_eq!(names, "micropolis town");
    assert!(
        v["data"].get("list").is_none() && v["data"].get("note").is_none(),
        "{v:#}"
    );

    let (names, v) = with("[build]\nsize = \"Figure scale\"\nstyle = \"Steampunk harbor\"\n");
    assert_eq!(names, "figure-scale");
    assert!(
        v["data"]["note"].as_str().unwrap().contains("Steampunk harbor"),
        "{v:#}"
    );
    assert!(!v["data"]["list"].as_array().unwrap().is_empty());

    // An emmet.toml from before Size reads its Scale as the Size, "Large" as "Display", and its Pieces not at all.
    let (names, _) = with("[build]\nscale = \"Large\"\npieces = \"Medium\"\nstyle = \"Town\"\n");
    assert_eq!(names, "large town");
    let (names, _) = with("[build]\nsize = \"Display\"\n");
    assert_eq!(names, "large");
    // With no size set, it's figure scale (the doctrine's default), so that guide comes too.
    let (names, _) = with("[build]\nstyle = \"Blocky\"\n");
    assert_eq!(names, "figure-scale blocky");
    // A blank size is no size; a style that names a scale isn't a style, so it doesn't bring a second scale's guide.
    let (names, v) = with("[build]\nsize = \"  \"\nstyle = \"minifig\"\n");
    assert_eq!(names, "figure-scale");
    assert!(v["data"]["note"].as_str().unwrap().contains("\"minifig\""), "{v:#}");
    let (names, v) = with("[build]\nsize = \"Dollhouse\"\nstyle = \"Blocky\"\n");
    assert_eq!(names, "blocky");
    assert!(
        v["data"]["note"].as_str().unwrap().contains("size \"Dollhouse\""),
        "{v:#}"
    );
    // A blank name is no name.
    let (v, code) = emmet_in(&dir, &["guide", " "]);
    assert_eq!(code, 0, "{v:#}");
    assert_eq!(v["data"]["guides"][0]["name"], "blocky", "{v:#}");
    let (names, v) = with("");
    assert_eq!(names, "figure-scale");
    assert!(
        v["data"]["note"].as_str().unwrap().contains("No size or style is set"),
        "{v:#}"
    );
}

/// A technique name in backticks in a guide is a technique the library has, so a guide never sends the agent to one
/// that doesn't exist.
#[test]
fn every_technique_a_guide_names_exists() {
    let (v, code) = emmet_json(&["guide"]);
    assert_eq!(code, 0, "{v:#}");
    let mut have: BTreeSet<&str> = TECHNIQUES.iter().map(|(n, _)| *n).collect();
    // A guide may also name a tool or a validator rule (E8: official_models, start_from, leftover_part).
    have.extend(OFFICIAL_TOOLS);
    // And the technique tool, which lists a job's approaches in the project's order (E10).
    have.insert("technique");
    // And official_models' `pick`, a seeded project's start (E10).
    have.insert("pick");
    // And set_parts, the parts current sets of a subject use (E11).
    have.insert("set_parts");
    have.extend(emmet_core::check::Rule::ALL.iter().map(|r| r.name()));
    for g in v["data"]["list"].as_array().unwrap() {
        let name = g["name"].as_str().unwrap();
        let text = guide(name)["text"].as_str().unwrap().to_string();
        let missing: Vec<&str> = text
            .split('`')
            .skip(1)
            .step_by(2)
            .filter(|t| {
                !t.is_empty()
                    && t.chars()
                        .all(|c| c.is_ascii_lowercase() || c.is_ascii_digit() || c == '_')
            })
            .filter(|t| t.chars().next().unwrap().is_ascii_lowercase() && !have.contains(t))
            .collect();
        assert!(
            missing.is_empty(),
            "the {name} guide names techniques that don't exist: {missing:?}"
        );
    }
}

/// The agent's tools for starting from an official model (session E7).
const OFFICIAL_TOOLS: [&str; 2] = ["official_models", "start_from"];

/// The doctrine's loop starts from the closest official model and adapts it, and the vehicle, town, and modern guides
/// lead with that, before any technique (session E8, D-61): each names the tools and the rule that checks the
/// adaptation, the way the technique-naming tests hold the guides to the library.
#[test]
fn the_doctrine_and_the_guides_start_from_an_official_model() {
    let out = emmet().arg("rules").output().unwrap();
    let doctrine = String::from_utf8_lossy(&out.stdout).into_owned();
    let adapt = doctrine
        .find("## Adapt, don't invent")
        .expect("the doctrine has an adapt section");
    assert!(
        adapt < doctrine.find("## The loop").unwrap(),
        "the doctrine adapts before its loop"
    );
    let named = |text: &str, what: &str| {
        for word in OFFICIAL_TOOLS.iter().chain(&["leftover_part", "COLORS"]) {
            assert!(text.contains(&format!("`{word}`")), "{what} doesn't name `{word}`");
        }
        assert!(text.contains("newest"), "{what} doesn't prefer the newest (D-62)");
    };
    named(
        &doctrine[adapt..doctrine.find("## The loop").unwrap()],
        "the doctrine's adapt section",
    );
    let have: BTreeSet<&str> = TECHNIQUES.iter().map(|(n, _)| *n).collect();
    for name in ["vehicles", "town", "modern"] {
        let text = guide(name)["text"].as_str().unwrap().to_string();
        named(&text, &format!("the {name} guide"));
        let first_technique = text
            .split('`')
            .enumerate()
            .find(|(k, t)| k % 2 == 1 && have.contains(t))
            .map(|(k, _)| text.split('`').take(k).map(|t| t.len() + 1).sum::<usize>())
            .expect("the guide names techniques");
        assert!(
            text.find("`official_models`").unwrap() < first_technique,
            "the {name} guide names a technique before official_models"
        );
    }
}

/// A project whose emmet.toml can't be read is an error, never a quiet "no scale or style is set": the agent reads the
/// guide before its first draft and would build at the wrong scale.
#[test]
fn a_project_that_cant_be_read_is_an_error() {
    let dir = temp_dir("guide-broken").join("p");
    let out = emmet()
        .arg("--data-dir")
        .arg(shared_data())
        .args(["new", "--template", "empty"])
        .arg(&dir)
        .output()
        .unwrap();
    assert!(out.status.success(), "{}", text(&out));
    let toml = std::fs::read_to_string(dir.join("emmet.toml")).unwrap();
    std::fs::write(dir.join("emmet.toml"), format!("{toml}\n[build]\nscale = [oops\n")).unwrap();
    let (v, code) = emmet_in(&dir, &["guide"]);
    assert_ne!(code, 0, "{v:#}");
    assert_eq!(v["ok"], false, "{v:#}");
    // A folder named with --project that isn't a project is an error too.
    let (v, code) = emmet_in(&temp_dir("guide-nowhere"), &["guide"]);
    assert_ne!(code, 0, "{v:#}");
    assert_eq!(v["error"]["code"], "PROJECT_NOT_FOUND", "{v:#}");
    // A name still answers, whatever the project.
    let (v, code) = emmet_in(&dir, &["guide", "micro"]);
    assert_eq!(code, 0, "{v:#}");
}

/// The project's seed picks a look for when the user leaves the style or the colors to the agent (E10, Barry
/// 2026-12-10): `guide` gives it with the build settings' guides or a guide by name, the same each time, different
/// across seeds, its accent never its main color; a project with no seed, and no project, give none.
#[test]
fn the_project_seed_picks_a_look() {
    let base = temp_dir("guide-look");
    let project = |seed: u64| {
        let dir = base.join(format!("s{seed}"));
        let out = emmet()
            .env("EMMET_NEW_SEED", seed.to_string())
            .arg("--data-dir")
            .arg(shared_data())
            .args(["new", "--template", "empty"])
            .arg(&dir)
            .output()
            .unwrap();
        assert!(out.status.success(), "{}", text(&out));
        dir
    };
    let look = |dir: &std::path::Path, args: &[&str]| {
        let (v, code) = emmet_in(dir, args);
        assert_eq!(code, 0, "{v:#}");
        v["data"]["look"].clone()
    };
    let mut looks = BTreeSet::new();
    for seed in 1..=8u64 {
        let dir = project(seed);
        let l = look(&dir, &["guide"]);
        assert!(l["feel"].is_string() && l["main"].is_string(), "seed {seed}: {l:#}");
        assert_ne!(l["main"], l["accent"], "seed {seed}: {l:#}");
        assert_eq!(look(&dir, &["guide"]), l, "seed {seed}: the same look twice");
        assert_eq!(
            look(&dir, &["guide", "medieval"]),
            l,
            "seed {seed}: a guide by name gives it too"
        );
        let out = emmet()
            .arg("--data-dir")
            .arg(shared_data())
            .arg("--project")
            .arg(&dir)
            .arg("guide")
            .output()
            .unwrap();
        assert!(
            text(&out).contains(&format!(
                "This project's look, for when the user leaves the style or the colors to you: {}",
                l["feel"].as_str().unwrap()
            )),
            "{}",
            text(&out)
        );
        looks.insert(l.to_string());
    }
    assert!(looks.len() >= 6, "8 seeds gave only {looks:?}");
    let dir = project(9);
    let toml = std::fs::read_to_string(dir.join("emmet.toml")).unwrap();
    let unseeded: String = toml
        .lines()
        .filter(|l| !l.starts_with("seed"))
        .map(|l| format!("{l}\n"))
        .collect();
    std::fs::write(dir.join("emmet.toml"), unseeded).unwrap();
    assert!(look(&dir, &["guide"]).is_null(), "no seed, no look");
    let out = emmet()
        .current_dir(temp_dir("guide-look-nowhere"))
        .arg("--json")
        .arg("--data-dir")
        .arg(shared_data())
        .args(["guide", "medieval"])
        .output()
        .unwrap();
    let (v, code) = emmet_it::envelope(&out);
    assert_eq!(code, 0, "{v:#}");
    assert!(v["data"]["look"].is_null(), "no project, no look: {v:#}");
}

/// Each guide file is a `# Title` line, an `Also:` line, then its text, and no name answers to two guides: `find`
/// takes the first match, so a clash would send one guide's readers to the other without a word.
#[test]
fn every_guide_file_has_a_title_and_names_no_other_guide_answers_to() {
    let key = |s: &str| -> String {
        s.chars()
            .filter(char::is_ascii_alphanumeric)
            .map(|c| c.to_ascii_lowercase())
            .collect()
    };
    let dir = repo().join("crates/emmet-cli/doctrine/guides");
    let mut owner: std::collections::BTreeMap<String, String> = Default::default();
    let mut files = 0;
    for e in std::fs::read_dir(&dir).unwrap() {
        let path = e.unwrap().path();
        let stem = path.file_stem().unwrap().to_string_lossy().into_owned();
        let text = std::fs::read_to_string(&path).unwrap();
        let mut lines = text.lines();
        assert!(
            lines.next().unwrap_or("").starts_with("# "),
            "{stem}.md: line 1 isn't '# Title'"
        );
        let also = lines
            .next()
            .unwrap_or("")
            .strip_prefix("Also: ")
            .unwrap_or_else(|| panic!("{stem}.md: line 2 isn't 'Also: ...'"));
        assert!(
            !lines.any(|l| l.starts_with("Also: ")),
            "{stem}.md: a second 'Also:' line"
        );
        for name in std::iter::once(stem.as_str()).chain(also.split(',').map(str::trim)) {
            if let Some(other) = owner.insert(key(name), stem.clone()) {
                assert_eq!(other, stem, "'{name}' answers to both {other} and {stem}");
            }
        }
        files += 1;
    }
    assert_eq!(files, 19);
}

/// E2: the vehicles, town, and modern guides list the parts their family of current sets uses most, by job, from
/// `data/palettes.json`, every part of it; and `emmet parts-data palette` writes that file from a pack built with themes
/// (here the mini pack, whose few sets give short lists).
#[test]
fn three_guides_list_the_parts_designers_use() {
    let palettes: Value =
        serde_json::from_str(&std::fs::read_to_string(repo().join("data/palettes.json")).unwrap()).unwrap();
    assert!(
        palettes["credit"].as_str().unwrap().contains("Rebrickable"),
        "{palettes}"
    );
    let guides: Vec<&str> = palettes["guides"]
        .as_array()
        .unwrap()
        .iter()
        .map(|g| g["guide"].as_str().unwrap())
        .collect();
    assert_eq!(guides, ["vehicles", "town", "modern"]);
    for g in palettes["guides"].as_array().unwrap() {
        let text = guide(g["guide"].as_str().unwrap())["text"]
            .as_str()
            .unwrap()
            .to_string();
        assert!(text.contains("\n## Parts designers use\n"), "{text}");
        for job in g["jobs"].as_array().unwrap() {
            let parts = job["parts"].as_array().unwrap();
            assert!(!parts.is_empty(), "{} has an empty job: {job}", g["guide"]);
            for p in parts {
                let line = format!("{} {}", p["id"].as_str().unwrap(), p["name"].as_str().unwrap());
                assert!(text.contains(&line), "{} lists {line}", g["guide"]);
            }
        }
    }
    let out = temp_dir("palettes").join("palettes.json");
    let run = emmet()
        .arg("--data-dir")
        .arg(emmet_it::shared_data_with_parts())
        .args(["parts-data", "palette", "--out"])
        .arg(&out)
        .output()
        .unwrap();
    assert!(run.status.success(), "{}", text(&run));
    let mini: Value = serde_json::from_str(&std::fs::read_to_string(&out).unwrap()).unwrap();
    assert_eq!(mini["guides"].as_array().unwrap().len(), 3, "{mini}");
}
