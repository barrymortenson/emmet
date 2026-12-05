// SPDX-License-Identifier: AGPL-3.0-or-later
//! Parts search on ldraw-mini (plan section 12): the golden queries, the 20 ms budget, and `emmet part` / `emmet
//! colors` through the CLI.

use std::time::Instant;

use emmet_core::data::DataDir;
use emmet_core::index::{Index, dims};
use emmet_it::{emmet, envelope, shared_library};

fn golden() -> Vec<(String, String)> {
    let text = std::fs::read_to_string(emmet_it::repo().join("tests/it/search-golden.toml")).unwrap();
    let doc: toml::Table = text.parse().unwrap();
    doc["queries"]
        .as_array()
        .unwrap()
        .iter()
        .map(|q| {
            (
                q["q"].as_str().unwrap().to_string(),
                q["want"].as_str().unwrap().to_string(),
            )
        })
        .collect()
}

#[test]
fn golden_queries() {
    let index = Index::open(&DataDir::at(shared_library())).unwrap();
    let queries = golden();
    assert!(queries.len() >= 30, "the golden set needs 30+ queries");
    let mut failures = Vec::new();
    for (q, want) in &queries {
        let hits = index.search(q, None, 3).unwrap();
        if !hits.iter().any(|h| &h.id == want) {
            let got: Vec<String> = hits.iter().map(|h| format!("{} ({})", h.id, h.name)).collect();
            failures.push(format!("'{q}': want {want}, got {got:?}"));
        }
    }
    assert!(
        failures.is_empty(),
        "{} of {} queries miss:\n{}",
        failures.len(),
        queries.len(),
        failures.join("\n")
    );
}

#[test]
fn search_is_fast() {
    let index = Index::open(&DataDir::at(shared_library())).unwrap();
    let queries = golden();
    for (q, _) in &queries {
        index.search(q, None, 10).unwrap(); // warm the statement cache
    }
    let started = Instant::now();
    let rounds = 5;
    for _ in 0..rounds {
        for (q, _) in &queries {
            index.search(q, None, 10).unwrap();
        }
    }
    let mean_ms = started.elapsed().as_secs_f64() * 1000.0 / (rounds * queries.len()) as f64;
    println!("search: {mean_ms:.3} ms a query over {} queries", queries.len());
    assert!(mean_ms <= 20.0, "queries average {mean_ms:.2} ms");
}

#[test]
fn dimensions_parse() {
    let d = |q: &str| dims::parse(q).dims;
    assert_eq!(d("brick 2x4"), vec![2.0, 4.0]);
    assert_eq!(d("1 x 2 x 3 brick"), vec![1.0, 2.0, 3.0]);
    assert_eq!(d("2×2 round"), vec![2.0, 2.0]);
    assert_eq!(d("slope 1 x 1 x 2/3"), vec![1.0, 1.0, 2.0 / 3.0]);
    assert_eq!(d("window 1 x 2 x 2.667"), vec![1.0, 2.0, 2.667]);
    assert_eq!(d("2 by 4"), vec![2.0, 4.0]);
    assert_eq!(dims::parse("box 4").dims, Vec::<f64>::new(), "'box' isn't a dimension");
    assert_eq!(dims::parse("slope 45 2x2").rest, "slope 45");
}

#[test]
fn part_and_colors_through_the_cli() {
    let run = |args: &[&str]| {
        let out = emmet()
            .arg("--json")
            .arg("--data-dir")
            .arg(shared_library())
            .args(args)
            .output()
            .unwrap();
        envelope(&out)
    };
    let (v, code) = run(&["part", "3001.DAT"]);
    assert_eq!(code, 0, "{v}");
    assert_eq!(v["data"]["id"], "3001");
    assert_eq!(v["data"]["size"], serde_json::json!({ "x": 2.0, "y": 4.0, "z": 3.0 }));
    assert_eq!(
        v["data"]["body_box"],
        serde_json::json!([-40.0, 0.0, -20.0, 40.0, 24.0, 20.0])
    );

    let (v, _) = run(&["part", "3023"]);
    assert_eq!(v["data"]["flags"], serde_json::json!(["alias"]));
    assert_eq!(v["data"]["alias_of"], "3023b");

    let (v, code) = run(&["colors"]);
    assert_eq!(code, 0);
    let colors = v["data"]["colors"].as_array().unwrap();
    let lbg = colors.iter().find(|c| c["code"] == 71).unwrap();
    assert_eq!(lbg["name"], "Light Bluish Gray", "US spelling");
    assert!(
        lbg["aliases"]
            .as_array()
            .unwrap()
            .iter()
            .any(|a| a == "Light_Bluish_Grey")
            && lbg["aliases"].as_array().unwrap().iter().any(|a| a == "lbg")
    );
    assert_eq!(
        colors.iter().find(|c| c["code"] == 47).unwrap()["finish"],
        "transparent"
    );

    let (v, code) = run(&["search", "brick", "2x4", "--limit", "1"]);
    assert_eq!(code, 0);
    assert_eq!(v["data"]["parts"][0]["id"], "3001");
    assert_eq!(v["data"]["parts"].as_array().unwrap().len(), 1);
}

/// Corner shapes sink unless the query asks for a corner, and rise when it does (3D: "4x4 round" found three corner-round
/// parts before the round plate).
#[test]
fn corner_shapes_only_when_asked() {
    let index = Index::open(&DataDir::at(shared_library())).unwrap();
    let names = |q: &str| -> Vec<String> { index.search(q, None, 3).unwrap().into_iter().map(|h| h.name).collect() };
    let plain = names("tile 2x2 round");
    assert!(!plain[0].contains("Corner"), "tile 2x2 round: {plain:?}");
    let asked = names("tile 4x4 corner round");
    assert!(asked[0].contains("Corner"), "tile 4x4 corner round: {asked:?}");
}

/// With a pack that has the recent-use counts (E2), every result a set uses says how many sets since 2015 use it, and
/// the text line says it too.
#[test]
fn results_carry_their_use_in_current_sets() {
    let out = emmet()
        .arg("--json")
        .arg("--data-dir")
        .arg(emmet_it::shared_data_with_parts())
        .args(["search", "brick", "1", "x", "2"])
        .output()
        .unwrap();
    let (v, code) = envelope(&out);
    assert_eq!(code, 0, "{v}");
    let parts = v["data"]["parts"].as_array().unwrap();
    assert!(
        parts.iter().any(|p| p["recent_sets"].as_u64().is_some_and(|n| n > 0)),
        "{v}"
    );
    let text = emmet()
        .arg("--data-dir")
        .arg(emmet_it::shared_data_with_parts())
        .args(["search", "brick", "1", "x", "2"])
        .output()
        .unwrap();
    assert!(
        emmet_it::text(&text).contains(" since 2015"),
        "{}",
        emmet_it::text(&text)
    );
}

/// The full pack's ranking (E2's Done when 1), on a machine where it's installed in the repo's `.dev-data` (built from
/// Rebrickable's archive with themes): `cargo test -p emmet-it --test it -- --ignored current_sets`.
#[test]
#[ignore = "needs the full parts pack with themes in .dev-data"]
fn search_puts_the_parts_current_sets_use_first() {
    let data = emmet_it::repo().join(".dev-data");
    let ids = |q: &[&str]| -> Vec<String> {
        let out = emmet()
            .arg("--json")
            .arg("--data-dir")
            .arg(&data)
            .arg("search")
            .args(q)
            .args(["--limit", "8"])
            .output()
            .unwrap();
        let (v, code) = envelope(&out);
        assert_eq!(code, 0, "{v}");
        let parts = v["data"]["parts"].as_array().unwrap();
        assert!(
            parts.iter().all(|p| p.get("recent_sets").is_some()),
            "every result carries its count: {v}"
        );
        parts.iter().map(|p| p["id"].as_str().unwrap().to_string()).collect()
    };
    assert_eq!(ids(&["slope", "curved", "2", "x", "2"])[0], "15068");
    let curved = ids(&["slope", "curved"]);
    for id in ["11477", "50950", "61678"] {
        assert!(curved.contains(&id.to_string()), "{id} in {curved:?}");
    }
    let inverted = ids(&["slope", "curved", "inverted"]);
    for id in ["24201", "32803", "13547"] {
        assert!(
            inverted[..3].contains(&id.to_string()),
            "{id} in the first 3 of {inverted:?}"
        );
    }
}

/// An inverted slope sinks unless the words ask for it (E2), as a corner shape does.
#[test]
fn inverted_slopes_only_when_asked() {
    let index = Index::open(&DataDir::at(shared_library())).unwrap();
    let ids = |q: &str| -> Vec<String> { index.search(q, None, 10).unwrap().into_iter().map(|h| h.id).collect() };
    let plain = ids("slope 45 2 x 1");
    let first_inverted = plain.iter().position(|id| id.starts_with("3665"));
    assert!(
        first_inverted.is_none_or(|i| i > plain.iter().position(|id| id.starts_with("3040")).unwrap()),
        "{plain:?}"
    );
    assert!(ids("slope 45 2 x 1 inverted")[0].starts_with("3665"));
}

/// The boost from use in current sets (E2) orders the parts that match about as well: at its largest it can't lift a
/// part of the wrong size over the right one; and every candidate a short search returns is asked for its boost, cut
/// or no cut.
#[test]
fn the_boost_orders_close_matches_only() {
    let index = Index::open(&DataDir::at(shared_library())).unwrap();
    let max = emmet_core::index::RECENT_BOOST_MAX;
    let boosted =
        |id: &'static str| move |h: &str| -> emmet_core::envelope::Result<f64> { Ok(if h == id { max } else { 0.0 }) };
    let hits = index.search_ranked("brick 1 x 2", None, 10, &boosted("3001")).unwrap();
    let pos = |id: &str| hits.iter().position(|h| h.id == id);
    assert!(
        pos("3004").unwrap() < pos("3001").unwrap_or(usize::MAX),
        "a 2 x 4 doesn't pass the 1 x 2"
    );
    let asked = std::cell::RefCell::new(Vec::new());
    let record = |h: &str| -> emmet_core::envelope::Result<f64> {
        asked.borrow_mut().push(h.to_string());
        Ok(0.0)
    };
    let few = index.search_ranked("brick 1 x 2 log", None, 50, &record).unwrap();
    assert!(few.len() < 50, "{few:?}");
    for h in &few {
        assert!(asked.borrow().contains(&h.id), "{} wasn't boosted", h.id);
    }
}
