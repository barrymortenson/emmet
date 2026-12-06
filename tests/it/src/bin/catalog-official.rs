// SPDX-License-Identifier: AGPL-3.0-or-later
//! Builds the official model catalog (session E6, D-61) from a fetch cache:
//!
//!   scripts/omr-catalog-fetch <cache>
//!   cargo run -p emmet-it --bin catalog-official -- <data dir> <cache> <out catalog.json> [--allow-skipped N]
//!
//! The data dir needs the full LDraw library and its parts index; without the parts data pack every `newer` is null.
//! Writes the vehicles, buildings, and other builds as JSON, one model a line inside its array (figures and props are
//! counted, not listed), and prints the counts by kind and line. Every file it couldn't read goes to stderr, and the
//! run fails when there are more of them than --allow-skipped (0 by default; one OMR file, 40379-1, has a malformed
//! line as of 2026-12-06).

use std::collections::BTreeMap;
use std::path::PathBuf;

use emmet_core::data::DataDir;
use emmet_core::index::Index;
use emmet_core::ldraw::geometry::LibFiles;
use emmet_core::parts_data::PartsData;
use emmet_it::catalog;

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
        eprintln!("usage: catalog-official <data dir> <cache> <out catalog.json> [--allow-skipped N]");
        std::process::exit(2);
    };
    let data = DataDir::at(data);
    let index = Index::ensure(&data).unwrap_or_else(|e| panic!("parts index: {e}"));
    let lib = LibFiles::probe(&data.ldraw());
    let pack = PartsData::open(&data).unwrap_or_else(|e| panic!("parts data: {e}"));
    if pack.is_none() {
        eprintln!("catalog-official: no parts data pack in the data dir, so every model's `newer` is null");
    }
    let (entries, skipped) = catalog::build(&index, &lib, pack.as_ref(), cache).unwrap_or_else(|e| panic!("{e}"));
    let listed: Vec<catalog::Entry> = entries.iter().filter(|e| e.listed()).cloned().collect();
    if listed.is_empty() {
        eprintln!("catalog-official: no models to list; not writing {}", out.display());
        std::process::exit(1);
    }
    std::fs::write(out, catalog::to_json(&listed)).unwrap_or_else(|e| panic!("{}: {e}", out.display()));
    let mut counts: BTreeMap<(String, String), usize> = BTreeMap::new();
    for e in &entries {
        let line = e.theme.split(" > ").next().unwrap_or("").to_string();
        *counts
            .entry((format!("{:?}", e.kind).to_lowercase(), line))
            .or_default() += 1;
    }
    println!(
        "{} models from {} files, {} of them listed, {} files skipped → {}",
        entries.len(),
        entries
            .iter()
            .map(|e| e.model_id)
            .collect::<std::collections::BTreeSet<_>>()
            .len(),
        listed.len(),
        skipped.len(),
        out.display()
    );
    for ((kind, line), n) in counts {
        println!("  {kind:8} {line:30} {n}");
    }
    for s in &skipped {
        eprintln!("skipped: {s}");
    }
    if skipped.len() > allowed {
        eprintln!(
            "catalog-official: {} files skipped, more than --allow-skipped {allowed}",
            skipped.len()
        );
        std::process::exit(1);
    }
}
