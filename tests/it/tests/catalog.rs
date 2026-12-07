// SPDX-License-Identifier: AGPL-3.0-or-later
//! The official model catalog (session E6, D-61): a set's file split into its models, each classified, measured as
//! `emmet check` measures it, and credited from its own header; a second build of the same cache writes the same
//! catalog.

use std::path::{Path, PathBuf};

use emmet_core::data::DataDir;
use emmet_core::index::Index;
use emmet_core::ldraw::geometry::LibFiles;
use emmet_core::parts_data::PartsData;
use emmet_it::catalog::{self, Entry, Kind};
use emmet_it::{emmet_in_data, repo, shared_data_with_parts, temp_dir};

/// The fixtures as a fetch cache: the Patrol Car (a car, a gate, two figures) and two single-model files of one set.
const FIXTURES: [(&str, &str, &str, u16, &str); 3] = [
    ("official/4436-1.mpd", "4436-1", "Patrol Car", 2012, "City > Police"),
    ("omr/544-1_Car.mpd", "544-1", "Basic Set", 1981, "Basic Set"),
    ("omr/544-1_House.mpd", "544-1", "Basic Set", 1981, "Basic Set"),
];

fn cache() -> PathBuf {
    let dir = temp_dir("catalog-cache");
    std::fs::create_dir_all(dir.join("files")).unwrap();
    let mut sets = Vec::new();
    for (k, (path, set, name, year, theme)) in FIXTURES.iter().enumerate() {
        let file = Path::new(path).file_name().unwrap().to_string_lossy().into_owned();
        let id = 100 + k as u64;
        std::fs::copy(
            repo().join("tests/fixtures").join(path),
            dir.join("files").join(format!("{id}-{file}")),
        )
        .unwrap();
        sets.push(serde_json::json!({
            "omr_id": k, "set_num": set, "name": name, "theme": theme, "year": year,
            "models": [{ "id": id, "file": file, "url": format!("https://example.invalid/{file}"), "sha256": format!("{id:064}") }],
        }));
    }
    std::fs::write(dir.join("sets.json"), serde_json::json!({ "sets": sets }).to_string()).unwrap();
    dir
}

fn open(data: &Path) -> (Index, LibFiles, Option<PartsData>) {
    let data = DataDir::at(data);
    (
        Index::ensure(&data).unwrap(),
        LibFiles::probe(&data.ldraw()),
        PartsData::open(&data).unwrap(),
    )
}

fn build(data: &Path, cache: &Path) -> Vec<Entry> {
    let (index, lib, pack) = open(data);
    let (entries, skipped) = catalog::build(&index, &lib, pack.as_ref(), cache).unwrap();
    assert!(skipped.is_empty(), "{skipped:?}");
    entries
}

#[test]
fn splits_a_set_into_its_models() {
    let entries = build(shared_data_with_parts(), &cache());
    let patrol: Vec<(Option<&str>, Kind)> = entries
        .iter()
        .filter(|e| e.set == "4436-1")
        .map(|e| (e.submodels.first().map(String::as_str), e.kind))
        .collect();
    assert_eq!(
        patrol,
        [
            (Some("4436 - Car.ldr"), Kind::Vehicle),
            // The gate's barrier is filed as a door, so it lists with the buildings, where a street scene looks.
            (Some("4436 - Gate.ldr"), Kind::Building),
            (Some("4436 - Policeman.ldr"), Kind::Figure),
            (Some("4436 - Prisoner.ldr"), Kind::Figure),
        ]
    );
    let car = entries.iter().find(|e| e.submodels == ["4436 - Car.ldr"]).unwrap();
    assert_eq!(car.words, ["car", "city", "patrol", "police"]);
    assert_eq!((car.parts, car.footprint[0], car.footprint[1]), (61, 6.0, 13.6));
    // A set whose file holds one model is one entry, named by that model's submodel; a small car on wheels is still
    // a vehicle.
    let basic: Vec<(Option<&str>, Kind)> = entries
        .iter()
        .filter(|e| e.set == "544-1")
        .map(|e| (e.submodels.first().map(String::as_str), e.kind))
        .collect();
    assert_eq!(
        basic,
        [
            (Some("544-1 - Car.ldr"), Kind::Vehicle),
            (Some("544-1 - Building.ldr"), Kind::Building)
        ]
    );
}

/// The catalog's measures are the validator's: the car on its own, as a project, checks to the same numbers.
#[test]
fn measures_match_check() {
    let data = shared_data_with_parts();
    let entries = build(data, &cache());
    let car = entries.iter().find(|e| e.submodels == ["4436 - Car.ldr"]).unwrap();
    let text = std::fs::read_to_string(repo().join("tests/fixtures/official/4436-1.mpd")).unwrap();
    let mpd = catalog::submodel_mpd(&text, "4436 - Car.ldr").expect("the car's submodel");
    let dir = temp_dir("catalog-car");
    let file = dir.join("car.mpd");
    std::fs::write(&file, mpd).unwrap();
    let project = dir.join("car");
    let out = emmet_it::emmet()
        .arg("--data-dir")
        .arg(data)
        .args(["new", "--import"])
        .arg(&file)
        .arg(&project)
        .output()
        .unwrap();
    assert!(out.status.success(), "{}", emmet_it::text(&out));
    let (v, code) = emmet_in_data(data, &project, &["check", "--json"]);
    assert_eq!(code, 0, "{v}");
    let style = &v["data"]["style"];
    assert_eq!(style["parts"], car.parts, "{style}");
    assert_eq!(style["exposed_per_100"], car.exposed_per_100, "{style}");
    assert_eq!(style["shaping"], car.shaping, "{style}");
    assert_eq!(style["basic"], car.basic, "{style}");
    assert_eq!(style["footprint"]["length"], car.footprint[1], "{style}");
}

/// Every entry's credit is its file's own author and license lines.
#[test]
fn credits_match_the_files() {
    for e in build(shared_data_with_parts(), &cache()) {
        let path = FIXTURES.iter().find(|f| f.0.ends_with(&e.file)).unwrap().0;
        let text = std::fs::read_to_string(repo().join("tests/fixtures").join(path)).unwrap();
        assert!(!e.author.is_empty() && !e.license.is_empty(), "{}: no credit", e.file);
        assert!(
            text.contains(&format!("0 Author: {}", e.author)),
            "{}: {}",
            e.file,
            e.author
        );
        assert!(
            text.contains(&format!("0 !LICENSE {}", e.license)),
            "{}: {}",
            e.file,
            e.license
        );
        assert!(e.license.starts_with("Redistributable under CCAL"), "{}", e.license);
    }
}

#[test]
fn a_second_run_writes_the_same_catalog() {
    let cache = cache();
    let data = shared_data_with_parts();
    let first = catalog::to_json(&build(data, &cache));
    assert_eq!(first, catalog::to_json(&build(data, &cache)));
    assert_eq!(first.lines().count(), build(data, &cache).len() + 2, "one model a line");
    // A file the fetch couldn't get is listed, not dropped silently.
    let mut sets: serde_json::Value =
        serde_json::from_str(&std::fs::read_to_string(cache.join("sets.json")).unwrap()).unwrap();
    sets["sets"][0]["models"][0]["missing"] = true.into();
    std::fs::write(cache.join("sets.json"), sets.to_string()).unwrap();
    let (index, lib, pack) = open(data);
    let (_, skipped) = catalog::build(&index, &lib, pack.as_ref(), &cache).unwrap();
    assert_eq!(skipped.len(), 1, "{skipped:?}");
}

/// A building's floors, each its own submodel standing on the one below, are one model; a build beside them isn't.
#[test]
fn floors_that_stand_on_each_other_are_one_model() {
    // A 4 x 10 floor of 20 bricks 1 x 2 (3004), as a submodel; two of them, one on the other, and one 400 LDU away.
    let mut floor = String::from("0 FILE floor.ldr\n0 floor\n");
    for k in 0..20 {
        let (x, z) = (40 * (k % 2) - 20, 20 * (k / 2) - 90);
        floor.push_str(&format!("1 4 {x} 0 {z} 1 0 0 0 1 0 0 0 1 3004.dat\n"));
    }
    let text = format!(
        "0 FILE main.ldr\n0 Main\n0 Author: A Builder [builder]\n0 !LICENSE Licensed under CC BY 4.0 : see CAreadme.txt\n\
         1 16 0 0 0 1 0 0 0 1 0 0 0 1 ground.ldr\n1 16 0 -24 0 1 0 0 0 1 0 0 0 1 upper.ldr\n\
         1 16 400 0 0 1 0 0 0 1 0 0 0 1 shed.ldr\n{}{}{}",
        floor.replace("floor.ldr", "ground.ldr"),
        floor.replace("floor.ldr", "upper.ldr"),
        floor.replace("floor.ldr", "shed.ldr"),
    );
    let (index, lib, pack) = open(shared_data_with_parts());
    let set: catalog::CachedSet = serde_json::from_value(serde_json::json!({
        "omr_id": 1, "set_num": "1-1", "name": "Street", "theme": "Town", "year": 2020,
    }))
    .unwrap();
    let file: catalog::CachedFile =
        serde_json::from_value(serde_json::json!({ "id": 1, "file": "1-1.mpd", "url": "x", "sha256": "x" })).unwrap();
    let entries = catalog::entries(&index, &lib, pack.as_ref(), &set, &file, &text).unwrap();
    let models: Vec<(Vec<String>, usize)> = entries.iter().map(|e| (e.submodels.clone(), e.parts)).collect();
    assert_eq!(
        models,
        [
            (vec!["ground.ldr".to_string(), "upper.ldr".to_string()], 40),
            (vec!["shed.ldr".to_string()], 20),
        ]
    );
    assert_eq!(entries[0].author, "A Builder [builder]");
}

/// A part the library lacks is counted once a placement: one the file marks as a part (placed as a part), and one it
/// carries unmarked inside a submodel (flattened, so counted from the file's structure), each on its own model, as
/// the file's own; and a part neither has, as missing (E7, D-63).
#[test]
fn a_part_the_library_lacks_is_counted_once() {
    let text = "0 FILE main.ldr\n0 Main\n0 !LICENSE Licensed under CC BY 4.0 : see CAreadme.txt\n\
                1 16 0 0 0 1 0 0 0 1 0 0 0 1 wall.ldr\n1 16 400 0 0 1 0 0 0 1 0 0 0 1 gate.ldr\n\
                0 FILE wall.ldr\n0 Wall\n1 4 0 0 0 1 0 0 0 1 0 0 0 1 3004.dat\n\
                1 4 0 -24 0 1 0 0 0 1 0 0 0 1 1-1 - marked.dat\n\
                0 FILE gate.ldr\n0 Gate\n1 4 0 0 0 1 0 0 0 1 0 0 0 1 3004.dat\n\
                1 4 0 -24 0 1 0 0 0 1 0 0 0 1 1-1 - plain.dat\n\
                1 4 0 -48 0 1 0 0 0 1 0 0 0 1 99999x.dat\n\
                0 FILE 1-1 - marked.dat\n0 A newer part\n0 !LDRAW_ORG Unofficial_Part\n3 16 0 0 0 20 0 0 0 0 20\n\
                0 FILE 1-1 - plain.dat\n0 Another\n3 16 0 0 0 20 0 0 0 0 20\n\
                1 16 0 0 0 1 0 0 0 1 0 0 0 1 4-4edge.dat\n";
    let (index, lib, pack) = open(shared_data_with_parts());
    let entries = catalog::entries(&index, &lib, pack.as_ref(), &set("Wall"), &file(), text).unwrap();
    let counts: Vec<(String, usize, usize)> = entries
        .iter()
        .map(|e| (e.submodels.join(" "), e.own_parts, e.missing_parts))
        .collect();
    assert_eq!(counts, [("gate.ldr".to_string(), 1, 1), ("wall.ldr".to_string(), 1, 0)]);
}

/// Floors join through each other (a third on the second), and a vehicle parked inside a building's plan stays its
/// own model.
#[test]
fn stacking_joins_through_floors_and_leaves_vehicles_apart() {
    let mut text = String::from(
        "0 FILE main.ldr\n0 Main\n0 !LICENSE Licensed under CC BY 4.0 : see CAreadme.txt\n\
         1 16 0 0 0 1 0 0 0 1 0 0 0 1 a.ldr\n1 16 0 -24 0 1 0 0 0 1 0 0 0 1 b.ldr\n\
         1 16 0 -48 0 1 0 0 0 1 0 0 0 1 c.ldr\n1 16 0 -72 0 1 0 0 0 1 0 0 0 1 car.ldr\n",
    );
    for name in ["a", "b", "c"] {
        text.push_str(&floor(&format!("{name}.ldr")));
    }
    // A car: two wheel-pin plates with a wheel on each pin, on the same plan as the floors.
    text.push_str("0 FILE car.ldr\n0 Car\n");
    for z in [-40, 40] {
        text.push_str(&format!("1 0 0 0 {z} 1 0 0 0 1 0 0 0 1 4600.dat\n"));
        text.push_str(&format!("1 0 30 6 {z} 1 0 0 0 1 0 0 0 1 4624.dat\n"));
        text.push_str(&format!("1 0 -30 6 {z} 1 0 0 0 1 0 0 0 1 4624.dat\n"));
    }
    let (index, lib, pack) = open(shared_data_with_parts());
    let entries = catalog::entries(&index, &lib, pack.as_ref(), &set("Street"), &file(), &text).unwrap();
    let models: Vec<(String, Kind)> = entries.iter().map(|e| (e.submodels.join(" "), e.kind)).collect();
    assert_eq!(
        models,
        [
            ("a.ldr b.ldr c.ldr".to_string(), Kind::Other),
            ("car.ldr".to_string(), Kind::Vehicle)
        ]
    );
}

/// The committed catalog reads as entries, sorted and unique, every one listed and credited.
#[test]
fn the_committed_catalog_is_whole() {
    let text = std::fs::read_to_string(repo().join("data/official/catalog.json")).unwrap();
    let entries: Vec<Entry> = serde_json::from_str(&text).expect("the catalog parses");
    assert!(entries.len() > 3000, "{} entries", entries.len());
    assert_eq!(
        catalog::to_json(&entries),
        text,
        "written as catalog-official writes it"
    );
    let key = |e: &Entry| (e.set.clone(), e.file.clone(), e.submodels.clone(), e.model_id);
    for w in entries.windows(2) {
        assert!(
            key(&w[0]) < key(&w[1]),
            "sorted and unique: {:?} then {:?}",
            key(&w[0]),
            key(&w[1])
        );
    }
    for e in &entries {
        assert!(e.listed(), "{} {:?} is a {:?}", e.set, e.submodels, e.kind);
        assert!(
            e.sha256.len() == 64 && !e.license.is_empty(),
            "{} {}: no hash or license",
            e.set,
            e.file
        );
    }
}

fn set(name: &str) -> catalog::CachedSet {
    serde_json::from_value(serde_json::json!({
        "omr_id": 1, "set_num": "1-1", "name": name, "theme": "Town", "year": 2020,
    }))
    .unwrap()
}

fn file() -> catalog::CachedFile {
    serde_json::from_value(serde_json::json!({ "id": 1, "file": "1-1.mpd", "url": "x", "sha256": "x" })).unwrap()
}

/// A 4 x 10 floor of 20 bricks 1 x 2 (3004), as a submodel.
fn floor(name: &str) -> String {
    let mut out = format!("0 FILE {name}\n0 floor\n");
    for k in 0..20 {
        let (x, z) = (40 * (k % 2) - 20, 20 * (k / 2) - 90);
        out.push_str(&format!("1 4 {x} 0 {z} 1 0 0 0 1 0 0 0 1 3004.dat\n"));
    }
    out
}
