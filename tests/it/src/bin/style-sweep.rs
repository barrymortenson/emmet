// SPDX-License-Identifier: AGPL-3.0-or-later
//! Runs the vehicle style warning (`basic_parts`) over every model of every official
//! file in a fetch cache, as designed (session E8): the sweep that checks the warnings never misjudge an official set.
//!
//!   cargo run -p emmet-it --bin style-sweep -- <data dir> <cache> <out.jsonl>
//!
//! The data dir and the cache are the ones `catalog-official` reads. Writes one line per model the catalog lists
//! (set, year, theme, submodels, kind, measures, and the warnings it got), and prints how many got each warning. Every
//! file or model it couldn't read or check goes to stderr, and the run fails when there are any beyond
//! --allow-skipped (0 by default; one OMR file, 40379-1, has a malformed line as of 2026-12-06).

use std::collections::{BTreeMap, BTreeSet};
use std::io::Write;
use std::path::PathBuf;

use emmet_core::check::{self, Options, Rule};
use emmet_core::data::DataDir;
use emmet_core::index::Index;
use emmet_core::ldraw::{self, geometry::LibFiles};
use emmet_it::catalog::{self, CachedSet, Kind};
use serde_json::json;

fn main() {
    let mut args: Vec<String> = std::env::args().skip(1).collect();
    let mut allowed = 0usize;
    if let Some(i) = args.iter().position(|a| a == "--allow-skipped") {
        allowed = args.get(i + 1).and_then(|n| n.parse().ok()).unwrap_or_else(|| {
            eprintln!("--allow-skipped needs a number");
            std::process::exit(2)
        });
        args.drain(i..i + 2);
    }
    let args: Vec<PathBuf> = args.into_iter().map(PathBuf::from).collect();
    let [data, cache, out] = args.as_slice() else {
        eprintln!("usage: style-sweep <data dir> <cache> <out.jsonl> [--allow-skipped N]");
        std::process::exit(2);
    };
    let data = DataDir::at(data);
    let index = Index::ensure(&data).unwrap_or_else(|e| panic!("parts index: {e}"));
    let lib = LibFiles::probe(&data.ldraw());
    let sets: serde_json::Value =
        serde_json::from_slice(&std::fs::read(cache.join("sets.json")).expect("the cache's sets.json")).unwrap();
    let sets: Vec<CachedSet> = serde_json::from_value(sets["sets"].clone()).unwrap();
    let rules = [Rule::BasicParts];
    let mut w = std::io::BufWriter::new(std::fs::File::create(out).unwrap());
    let mut seen = BTreeSet::new();
    let mut counts: BTreeMap<String, usize> = BTreeMap::new();
    let mut skipped = 0;
    let mut read = 0;
    let mut skip = |what: String| {
        eprintln!("skipped: {what}");
        skipped += 1;
    };
    for set in &sets {
        for file in set.models.iter().flatten() {
            let Some(sha) = file.sha256.as_ref().filter(|_| !file.missing) else {
                continue;
            };
            if !seen.insert(sha.clone()) {
                continue;
            }
            let path = cache.join("files").join(format!("{}-{}", file.id, file.file));
            let doc = match std::fs::read(&path)
                .map_err(|e| e.to_string())
                .and_then(|b| ldraw::parse(&String::from_utf8_lossy(&b)).map_err(|e| e.to_string()))
            {
                Ok(d) => d,
                Err(e) => {
                    skip(format!("{} {}: {e}", set.set_num, file.file));
                    continue;
                }
            };
            let models = match catalog::stack(&index, catalog::split(ldraw::placements::placements(&doc))) {
                Ok(m) => m,
                Err(e) => {
                    skip(format!("{} {}: {e}", set.set_num, file.file));
                    continue;
                }
            };
            read += 1;
            for m in models {
                let kind = match catalog::classify(&index, &m.placements) {
                    Ok(k) => k,
                    Err(e) => {
                        skip(format!("{} {} {:?}: {e}", set.set_num, file.file, m.submodels));
                        continue;
                    }
                };
                if !matches!(kind, Kind::Vehicle | Kind::Building | Kind::Other) {
                    continue;
                }
                let v = match check::validate(&index, &lib, None, &m.placements, &rules, &Options::default(), None) {
                    Ok(v) => v,
                    Err(e) => {
                        skip(format!("{} {} {:?}: {e}", set.set_num, file.file, m.submodels));
                        continue;
                    }
                };
                let fired: Vec<&str> = v.findings.iter().map(|f| f.rule.name()).collect();
                for r in &fired {
                    *counts.entry(format!("{kind:?} {r}")).or_default() += 1;
                }
                *counts.entry(format!("{kind:?} (models)")).or_default() += 1;
                let Some(s) = v.style else {
                    skip(format!(
                        "{} {} {:?}: no style block",
                        set.set_num, file.file, m.submodels
                    ));
                    continue;
                };
                let line = json!({
                    "set": set.set_num, "name": set.name, "theme": set.theme, "year": set.year,
                    "file": file.file, "submodels": m.submodels, "kind": kind,
                    "parts": s.parts, "exposed_per_100": s.exposed_per_100, "shaping": s.shaping, "basic": s.basic,
                    "footprint": [s.footprint.width, s.footprint.length, s.footprint.height],
                    "fired": fired,
                    "messages": v.findings.iter().map(|f| f.message.clone()).collect::<Vec<_>>(),
                });
                writeln!(w, "{line}").unwrap();
            }
        }
    }
    for (k, n) in counts {
        println!("  {k:40} {n}");
    }
    w.flush().unwrap();
    drop(w);
    println!(
        "{read} files read, {skipped} files or models skipped → {}",
        out.display()
    );
    if skipped > allowed {
        eprintln!("style-sweep: {skipped} skipped, more than --allow-skipped {allowed}");
        std::process::exit(1);
    }
}
