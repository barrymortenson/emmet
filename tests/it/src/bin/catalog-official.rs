// SPDX-License-Identifier: AGPL-3.0-or-later
//! Builds the official model catalog (session E6, D-61) from a fetch cache:
//!
//!   scripts/omr-catalog-fetch <cache>
//!   cargo run -p emmet-it --bin catalog-official -- <data dir> <cache> <out catalog.json>
//!
//! The data dir needs the full LDraw library, its parts index, and the parts data pack (for the `newer` measure).
//! Writes the vehicles, buildings, and other builds as JSON, one model a line inside its array (figures and props are
//! counted, not listed), and prints the counts by kind and line, and every file it couldn't read.

use std::collections::BTreeMap;
use std::path::PathBuf;

use emmet_core::data::DataDir;
use emmet_core::index::Index;
use emmet_core::ldraw::geometry::LibFiles;
use emmet_core::parts_data::PartsData;
use emmet_it::catalog;

fn main() {
    let args: Vec<PathBuf> = std::env::args_os().skip(1).map(PathBuf::from).collect();
    let [data, cache, out] = args.as_slice() else {
        eprintln!("usage: catalog-official <data dir> <cache> <out catalog.json>");
        std::process::exit(2);
    };
    let data = DataDir::at(data);
    let index = Index::ensure(&data).unwrap_or_else(|e| panic!("parts index: {e}"));
    let lib = LibFiles::probe(&data.ldraw());
    let pack = PartsData::open(&data).unwrap_or_else(|e| panic!("parts data: {e}"));
    let (entries, skipped) = catalog::build(&index, &lib, pack.as_ref(), cache).unwrap_or_else(|e| panic!("{e}"));
    let listed: Vec<catalog::Entry> = entries.iter().filter(|e| e.listed()).cloned().collect();
    std::fs::write(out, catalog::to_json(&listed)).unwrap_or_else(|e| panic!("{}: {e}", out.display()));
    let mut counts: BTreeMap<(String, String), usize> = BTreeMap::new();
    for e in &entries {
        let line = e.theme.split(" > ").next().unwrap_or("").to_string();
        *counts
            .entry((format!("{:?}", e.kind).to_lowercase(), line))
            .or_default() += 1;
    }
    println!(
        "{} models from {} files, {} of them listed → {}",
        entries.len(),
        entries
            .iter()
            .map(|e| e.model_id)
            .collect::<std::collections::BTreeSet<_>>()
            .len(),
        listed.len(),
        out.display()
    );
    for ((kind, line), n) in counts {
        println!("  {kind:8} {line:30} {n}");
    }
    for s in &skipped {
        println!("skipped: {s}");
    }
}
