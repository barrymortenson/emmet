// SPDX-License-Identifier: AGPL-3.0-or-later
//! The official model catalog (session E6, D-61): every model in LDraw's Official Model Repository (OMR), what it is,
//! its size and style measures, and its credit, so that an agent can start from the closest real set. Built by the
//! `catalog-official` dev tool from the files `scripts/omr-catalog-fetch` caches; the catalog holds facts only, never
//! geometry (D-61).
//!
//! A set's file holds one or more models: each submodel the main model places directly is one, with the parts the
//! main model places itself as one more when there are any (a single-model set is all main). Each is classified by
//! its parts' categories, measured with the validator's style measures, and named by the words of its set, theme, and
//! submodel.

use std::collections::{BTreeMap, BTreeSet};
use std::path::Path;

use emmet_core::check::style::Style;
use emmet_core::check::{self, Options};
use emmet_core::index::Index;
use emmet_core::ldraw::geometry::LibFiles;
use emmet_core::ldraw::{self, placements::Placement};
use emmet_core::parts_data::PartsData;
use serde::{Deserialize, Serialize};

/// The fewest parts a vehicle or building has; fewer is a prop.
pub const MIN_PARTS: usize = 15;

/// One set in the fetch cache's sets.json.
#[derive(Debug, Clone, Deserialize)]
pub struct CachedSet {
    pub omr_id: u64,
    pub set_num: String,
    pub name: String,
    pub theme: String,
    pub year: u16,
    #[serde(default)]
    pub models: Option<Vec<CachedFile>>,
}

/// One model file of a set in the cache.
#[derive(Debug, Clone, Deserialize)]
pub struct CachedFile {
    pub id: u64,
    pub file: String,
    pub url: String,
    #[serde(default)]
    pub sha256: Option<String>,
    #[serde(default)]
    pub missing: bool,
}

/// What a model is, from its parts.
#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord, Serialize, Deserialize)]
#[serde(rename_all = "lowercase")]
pub enum Kind {
    Vehicle,
    Building,
    Figure,
    Prop,
    Other,
}

/// One model in the catalog.
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct Entry {
    /// The set number, as LEGO and the OMR give it ("4436-1").
    pub set: String,
    pub set_name: String,
    /// The OMR's theme path ("City > Police").
    pub theme: String,
    pub year: u16,
    /// The OMR model's id and file, where E7 downloads it from.
    pub model_id: u64,
    pub file: String,
    pub url: String,
    pub sha256: String,
    /// The submodel the set's main model places for this model; None for the main model's own parts.
    pub submodel: Option<String>,
    pub kind: Kind,
    /// Lowercase words from the set's name, its theme, and the submodel's name, for search.
    pub words: Vec<String>,
    pub parts: usize,
    pub footprint: [f64; 3],
    pub exposed_per_100: f64,
    pub shaping: f64,
    pub basic: f64,
    pub newer: Option<f64>,
    /// The file's own `0 Author:` and `0 !LICENSE` lines.
    pub author: String,
    pub license: String,
}

/// A model of a file: its submodel (None for the main model's own parts) and its placements.
pub struct Model {
    pub submodel: Option<String>,
    pub placements: Vec<Placement>,
}

/// Splits a parsed file's placements into its models: each submodel the main model places directly, and the main
/// model's own parts when there are any. A part's first submodel names the model it belongs to.
pub fn split(placements: Vec<Placement>) -> Vec<Model> {
    let mut by: BTreeMap<Option<String>, Vec<Placement>> = BTreeMap::new();
    for p in placements {
        by.entry(p.submodel.first().cloned()).or_default().push(p);
    }
    by.into_iter()
        .map(|(submodel, placements)| Model { submodel, placements })
        .collect()
}

/// The `0 Author:` and `0 !LICENSE` lines of a file's first model, as written.
pub fn credit(text: &str) -> (String, String) {
    let mut author = String::new();
    let mut license = String::new();
    for line in text.lines() {
        let line = line.trim();
        if author.is_empty()
            && let Some(a) = line.strip_prefix("0 Author:")
        {
            author = a.trim().to_string();
        }
        if license.is_empty()
            && let Some(l) = line.strip_prefix("0 !LICENSE")
        {
            license = l.trim().to_string();
        }
        if !author.is_empty() && !license.is_empty() {
            break;
        }
    }
    (author, license)
}

/// What a model is from its parts' categories: figure when most are minifigure parts, vehicle with two or more wheels
/// or tires (a small car too), prop under MIN_PARTS, building with a door or a window (or a baseplate), else other.
pub fn classify(index: &Index, placements: &[Placement]) -> Kind {
    let mut counts: BTreeMap<String, usize> = BTreeMap::new();
    let mut wheels = 0;
    for p in placements {
        if let Some((category, name)) = category(index, &p.part) {
            // An old car's wheels come on their holder as one part, filed under Car.
            if category.starts_with("Wheel") || category.starts_with("Tyre") || name.contains("Wheel") {
                wheels += 1;
            }
            *counts.entry(category).or_default() += 1;
        }
    }
    let n: usize = counts.values().sum();
    let of = |cats: &[&str]| -> usize {
        counts
            .iter()
            .filter(|(c, _)| cats.iter().any(|w| c.starts_with(w)))
            .map(|(_, k)| k)
            .sum()
    };
    if n > 0 && of(&["Minifig"]) * 2 > n {
        Kind::Figure
    } else if wheels >= 2 || (wheels >= 1 && n < MIN_PARTS) {
        Kind::Vehicle
    } else if n < MIN_PARTS {
        Kind::Prop
    } else if of(&["Door", "Window", "Baseplate"]) >= 1 {
        Kind::Building
    } else {
        Kind::Other
    }
}

/// A part's category and name, through a moved part to the one it moved to, and "Minifig" for an obsolete or moved part whose
/// name says it is one (old minifigure parts are filed under Obsolete).
fn category(index: &Index, id: &str) -> Option<(String, String)> {
    let mut part = index.part(id).ok().flatten()?;
    for _ in 0..3 {
        match part.alias_of.as_deref() {
            Some(to) if matches!(part.category.as_str(), "Moved" | "Obsolete") => match index.part(to).ok().flatten() {
                Some(p) => part = p,
                None => break,
            },
            _ => break,
        }
    }
    if matches!(part.category.as_str(), "Moved" | "Obsolete") && part.name.contains("Minifig") {
        return Some(("Minifig".into(), part.name));
    }
    Some((part.category, part.name))
}

/// Lowercase words for search: letters only, three or more of them, without the set number and LDraw's file words.
pub fn words(parts: &[&str]) -> Vec<String> {
    const SKIP: [&str; 6] = ["ldr", "mpd", "dat", "main", "model", "the"];
    let mut out = BTreeSet::new();
    for text in parts {
        for w in text.split(|c: char| !c.is_alphabetic()) {
            let w = w.to_lowercase();
            if w.chars().count() >= 3 && !SKIP.contains(&w.as_str()) {
                out.insert(w);
            }
        }
    }
    out.into_iter().collect()
}

/// The catalog's entries for one cached file.
pub fn entries(
    index: &Index,
    lib: &LibFiles,
    pack: Option<&PartsData>,
    set: &CachedSet,
    file: &CachedFile,
    text: &str,
) -> Result<Vec<Entry>, String> {
    let doc = ldraw::parse(text).map_err(|e| format!("{}: {e}", file.file))?;
    let (author, license) = credit(text);
    let mut out = Vec::new();
    for m in split(ldraw::placements::placements(&doc)) {
        let style = measure(index, lib, pack, &m.placements)?;
        let sub = m.submodel.as_deref().unwrap_or("");
        out.push(Entry {
            set: set.set_num.clone(),
            set_name: set.name.clone(),
            theme: set.theme.clone(),
            year: set.year,
            model_id: file.id,
            file: file.file.clone(),
            url: file.url.clone(),
            sha256: file.sha256.clone().unwrap_or_default(),
            submodel: m.submodel.clone(),
            kind: classify(index, &m.placements),
            words: words(&[&set.name, &set.theme, sub]),
            parts: style.parts,
            footprint: [style.footprint.width, style.footprint.length, style.footprint.height],
            exposed_per_100: style.exposed_per_100,
            shaping: style.shaping,
            basic: style.basic,
            newer: style.newer,
            author: author.clone(),
            license: license.clone(),
        });
    }
    Ok(out)
}

/// The validator's style measures for some placements: the same numbers `emmet check` gives for them.
pub fn measure(
    index: &Index,
    lib: &LibFiles,
    pack: Option<&PartsData>,
    placements: &[Placement],
) -> Result<Style, String> {
    let v = check::validate(index, lib, pack, placements, &[], &Options::default(), None).map_err(|e| e.to_string())?;
    v.style
        .ok_or_else(|| "the validator gave no style measures".to_string())
}

/// The whole catalog from a fetch cache: every cached file's models, sorted by set, file, and submodel. Files that
/// don't parse or measure are listed in the second value, not dropped silently.
pub fn build(
    index: &Index,
    lib: &LibFiles,
    pack: Option<&PartsData>,
    cache: &Path,
) -> Result<(Vec<Entry>, Vec<String>), String> {
    let sets: serde_json::Value = serde_json::from_slice(
        &std::fs::read(cache.join("sets.json")).map_err(|e| format!("{}: {e}", cache.display()))?,
    )
    .map_err(|e| e.to_string())?;
    let sets: Vec<CachedSet> = serde_json::from_value(sets["sets"].clone()).map_err(|e| e.to_string())?;
    let mut out = Vec::new();
    let mut skipped = Vec::new();
    for set in &sets {
        for file in set.models.iter().flatten() {
            if file.missing {
                skipped.push(format!("{} {}: not on the OMR", set.set_num, file.file));
                continue;
            }
            let path = cache.join("files").join(format!("{}-{}", file.id, file.file));
            let text = match std::fs::read(&path) {
                Ok(b) => String::from_utf8_lossy(&b).into_owned(),
                Err(e) => {
                    skipped.push(format!("{} {}: {e}", set.set_num, file.file));
                    continue;
                }
            };
            match entries(index, lib, pack, set, file, &text) {
                Ok(e) => out.extend(e),
                Err(e) => skipped.push(format!("{} {}: {e}", set.set_num, file.file)),
            }
        }
    }
    out.sort_by(|a, b| (&a.set, &a.file, &a.submodel).cmp(&(&b.set, &b.file, &b.submodel)));
    Ok((out, skipped))
}

/// The catalog as JSON: an array with one entry a line, so a diff shows the models that changed.
pub fn to_json(entries: &[Entry]) -> String {
    let mut out = String::from("[\n");
    for (k, e) in entries.iter().enumerate() {
        out.push_str(&serde_json::to_string(e).expect("an entry serializes"));
        out.push_str(if k + 1 < entries.len() { ",\n" } else { "\n" });
    }
    out.push_str("]\n");
    out
}

/// One model of an .mpd as an .mpd of its own: the named submodel first, as the main model, with every file it
/// places after it, in the original's order and unchanged.
pub fn submodel_mpd(text: &str, name: &str) -> Option<String> {
    let mut files: Vec<(String, Vec<&str>)> = Vec::new();
    for line in text.lines() {
        if let Some(n) = line.trim().strip_prefix("0 FILE ") {
            files.push((n.trim().to_string(), Vec::new()));
        }
        if let Some(f) = files.last_mut() {
            f.1.push(line);
        }
    }
    let find = |n: &str| files.iter().position(|(f, _)| f.eq_ignore_ascii_case(n));
    let mut keep = vec![find(name)?];
    let mut k = 0;
    while k < keep.len() {
        for line in &files[keep[k]].1 {
            let fields: Vec<&str> = line.split_whitespace().collect();
            if fields.first() == Some(&"1")
                && fields.len() > 14
                && let Some(i) = find(&fields[14..].join(" "))
                && !keep.contains(&i)
            {
                keep.push(i);
            }
        }
        k += 1;
    }
    let mut out = String::new();
    for i in keep {
        for line in &files[i].1 {
            out.push_str(line);
            out.push('\n');
        }
    }
    Some(out)
}
