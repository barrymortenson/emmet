// SPDX-License-Identifier: AGPL-3.0-or-later
//! The official model catalog (session E6, D-61): every model in LDraw's Official Model Repository (OMR), what it is,
//! its size and style measures, and its credit, so that an agent can start from the closest real set. Built by the
//! `catalog-official` dev tool from the files `scripts/omr-catalog-fetch` caches; the catalog holds facts only, never
//! geometry (D-61).
//!
//! A set's file holds one or more models: each submodel the main model places directly is one, with the parts the
//! main model places itself as one more when there are any (a single-model set is all main), and the ones that stand
//! on each other (a building's floors) joined into one. Each is classified by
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

/// Below this many parts a model is a prop, unless it's on wheels (a small car stays a vehicle).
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
    /// The OMR model's id and file: E7 downloads it from `https://library.ldraw.org/media/omr_models/<id>/<file>`.
    pub model_id: u64,
    pub file: String,
    pub sha256: String,
    /// The submodels the set's main model places for this model: one, or several joined because they stand on each
    /// other (a building's floors). Empty for the main model's own parts when they're a model of their own.
    pub submodels: Vec<String>,
    pub kind: Kind,
    /// Lowercase words from the set's name, its theme, and the submodel's name, for search.
    pub words: Vec<String>,
    pub parts: usize,
    /// Whether the model holds the main model's own parts (those it places directly, not through a submodel): alone
    /// when `submodels` is empty, or joined with the submodels they stand on.
    pub main_parts: bool,
    /// Parts the file carries inside itself (`0 FILE x.dat`) that the library doesn't have: E7 installs them as the
    /// model's own parts (D-63). The measures leave them out.
    pub own_parts: usize,
    /// Parts neither the library nor the file has. A model with any can't be started from as is; the measures leave
    /// them out.
    pub missing_parts: usize,
    pub footprint: [f64; 3],
    pub exposed_per_100: f64,
    pub shaping: f64,
    pub basic: f64,
    pub newer: Option<f64>,
    /// The file's first `0 Author:` and `0 !LICENSE` lines, without their keywords.
    pub author: String,
    pub license: String,
}

/// A model of a file: its submodels (none for the main model's own parts), whether it holds the main model's own
/// parts, and its placements.
pub struct Model {
    pub submodels: Vec<String>,
    pub main_parts: bool,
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
        .map(|(submodel, placements)| Model {
            main_parts: submodel.is_none(),
            submodels: submodel.into_iter().collect(),
            placements,
        })
        .collect()
}

/// Joins the models that stand on each other into one: a building's floors, its roof, a stand under a display. Two
/// buildings or other builds join when their plans (the parts' origins, seen from above) overlap by half the smaller
/// one; vehicles, figures, and props stay their own, so a figure in a car's seat isn't part of the car.
pub fn stack(index: &Index, models: Vec<Model>) -> Result<Vec<Model>, String> {
    let kinds: Vec<Kind> = models
        .iter()
        .map(|m| classify(index, &m.placements))
        .collect::<Result<_, _>>()?;
    let plans: Vec<[f64; 4]> = models.iter().map(|m| plan(&m.placements)).collect();
    let mut group: Vec<usize> = (0..models.len()).collect();
    fn root(g: &[usize], mut i: usize) -> usize {
        while g[i] != i {
            i = g[i];
        }
        i
    }
    let joins = |k: Kind| matches!(k, Kind::Building | Kind::Other);
    for i in 0..models.len() {
        for j in i + 1..models.len() {
            if joins(kinds[i]) && joins(kinds[j]) && overlap(&plans[i], &plans[j]) >= 0.5 {
                let (a, b) = (root(&group, i), root(&group, j));
                group[a.max(b)] = a.min(b);
            }
        }
    }
    let mut out: BTreeMap<usize, Model> = BTreeMap::new();
    for (i, m) in models.into_iter().enumerate() {
        match out.get_mut(&root(&group, i)) {
            Some(into) => {
                into.submodels.extend(m.submodels);
                into.main_parts |= m.main_parts;
                into.placements.extend(m.placements);
            }
            None => {
                out.insert(root(&group, i), m);
            }
        }
    }
    Ok(out.into_values().collect())
}

/// The box of the parts' origins seen from above, in LDU: [min x, min z, max x, max z].
fn plan(placements: &[Placement]) -> [f64; 4] {
    let mut b = [f64::MAX, f64::MAX, f64::MIN, f64::MIN];
    for p in placements {
        let (x, z) = (p.matrix[12], p.matrix[14]);
        b = [b[0].min(x), b[1].min(z), b[2].max(x), b[3].max(z)];
    }
    b
}

/// How much two plans overlap, as a share of the smaller (each at least a stud a side).
fn overlap(a: &[f64; 4], b: &[f64; 4]) -> f64 {
    let area = |p: &[f64; 4]| (p[2] - p[0]).max(20.0) * (p[3] - p[1]).max(20.0);
    let w = (a[2].min(b[2]) - a[0].max(b[0])).max(0.0);
    let d = (a[3].min(b[3]) - a[1].max(b[1])).max(0.0);
    w * d / area(a).min(area(b))
}

/// The first `0 Author:` and `0 !LICENSE` lines anywhere in the file, without their keywords.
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

/// What a model is from its parts' categories: a figure when most are minifigure parts; a vehicle with two or more
/// wheels or tires, or one on a model under MIN_PARTS (an old car's wheels come on their holder as one part); a prop
/// under MIN_PARTS; a building with a door, a window, or a baseplate; else other. An error when the index can't be read.
pub fn classify(index: &Index, placements: &[Placement]) -> Result<Kind, String> {
    let mut counts: BTreeMap<String, usize> = BTreeMap::new();
    let mut wheels = 0;
    for p in placements {
        if let Some((category, name)) = category(index, &p.part)? {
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
    Ok(if n > 0 && of(&["Minifig"]) * 2 > n {
        Kind::Figure
    } else if wheels >= 2 || (wheels >= 1 && n < MIN_PARTS) {
        Kind::Vehicle
    } else if n < MIN_PARTS {
        Kind::Prop
    } else if of(&["Door", "Window", "Baseplate"]) >= 1 {
        Kind::Building
    } else {
        Kind::Other
    })
}

/// A part's category and name, through a moved part to the one it moved to, and "Minifig" for an obsolete or moved
/// part whose name says it is one (old minifigure parts are filed under Obsolete).
/// None for a part the library doesn't have; an error when the index can't be read.
fn category(index: &Index, id: &str) -> Result<Option<(String, String)>, String> {
    let look = |id: &str| {
        index
            .part(id)
            .map_err(|e| format!("the parts index, looking up {id}: {e}"))
    };
    let Some(mut part) = look(id)? else { return Ok(None) };
    for _ in 0..3 {
        match part.alias_of.clone() {
            Some(to) if matches!(part.category.as_str(), "Moved" | "Obsolete") => match look(&to)? {
                Some(p) => part = p,
                None => break,
            },
            _ => break,
        }
    }
    if matches!(part.category.as_str(), "Moved" | "Obsolete") && part.name.contains("Minifig") {
        return Ok(Some(("Minifig".into(), part.name)));
    }
    Ok(Some((part.category, part.name)))
}

/// Lowercase words for search: runs of letters (so no numbers), three or more long, minus "ldr", "mpd", "dat", "main",
/// "model", and "the".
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
    let embedded = Embedded::of(text);
    let mut out = Vec::new();
    let sha256 = file
        .sha256
        .clone()
        .ok_or_else(|| "no sha256: the fetch didn't finish it".to_string())?;
    for m in stack(index, split(ldraw::placements::placements(&doc)))? {
        let style = measure(index, lib, pack, &squared_up(index, &m.placements)?)?;
        let (own, missing) = unknown(index, &embedded, &m.placements)?;
        let sub = m.submodels.join(" ");
        out.push(Entry {
            set: set.set_num.clone(),
            set_name: set.name.clone(),
            theme: set.theme.clone(),
            year: set.year,
            model_id: file.id,
            file: file.file.clone(),
            sha256: sha256.clone(),
            submodels: m.submodels.clone(),
            kind: classify(index, &m.placements)?,
            words: words(&[&set.name, &set.theme, &sub]),
            parts: style.parts,
            main_parts: m.main_parts,
            own_parts: embedded.count(&m.submodels, m.main_parts)? + own,
            missing_parts: missing,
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

/// The placements of parts the library doesn't have, as (the file's own, neither's): an embedded part the file
/// marks as one (`0 !LDRAW_ORG Unofficial_Part`, which the parser places as a part) is the file's own; a part id
/// neither has is missing. Primitives inside an unmarked embedded file are left to Embedded, which counts that file
/// once.
fn unknown(index: &Index, embedded: &Embedded, placements: &[Placement]) -> Result<(usize, usize), String> {
    let (mut own, mut missing) = (0, 0);
    for p in placements {
        if p.submodel.iter().any(|s| norm(s).ends_with(".dat")) {
            continue;
        }
        if index
            .part(&p.part)
            .map_err(|e| format!("the parts index, looking up {}: {e}", p.part))?
            .is_none()
        {
            if embedded.files.contains_key(&format!("{}.dat", norm(&p.part))) {
                own += 1;
            } else {
                missing += 1;
            }
        }
    }
    Ok((own, missing))
}

/// A file name as references and `0 FILE` lines are compared: lowercase, with forward slashes.
fn norm(name: &str) -> String {
    name.trim().to_lowercase().replace('\\', "/")
}

/// The parts a file carries inside itself without marking them as parts (`0 FILE x.dat` with no `!LDRAW_ORG` part
/// line): the parser flattens those like submodels, so their drawn geometry is no part at all to the measures. This
/// counts how many times each model places one, from the file's structure. Marked ones are counted by `unknown`.
struct Embedded {
    files: BTreeMap<String, Vec<String>>,
    marked: BTreeSet<String>,
    main: String,
}

impl Embedded {
    fn of(text: &str) -> Self {
        let mut files: BTreeMap<String, Vec<String>> = BTreeMap::new();
        let mut marked = BTreeSet::new();
        let mut current: Option<String> = None;
        let mut main = String::new();
        for line in text.lines() {
            if let Some(kind) = line.trim().strip_prefix("0 !LDRAW_ORG ")
                && let Some(c) = &current
            {
                let kind = kind.split_whitespace().next().unwrap_or("");
                let kind = kind.strip_prefix("Unofficial_").unwrap_or(kind);
                if [
                    "Part",
                    "Subpart",
                    "Primitive",
                    "8_Primitive",
                    "48_Primitive",
                    "Shortcut",
                ]
                .contains(&kind)
                {
                    marked.insert(c.clone());
                }
                continue;
            }
            if let Some(n) = line.trim().strip_prefix("0 FILE ") {
                let n = norm(n);
                if main.is_empty() {
                    main = n.clone();
                }
                files.entry(n.clone()).or_default();
                current = Some(n);
                continue;
            }
            let fields: Vec<&str> = line.split_whitespace().collect();
            if fields.first() == Some(&"1")
                && fields.len() > 14
                && let Some(c) = &current
            {
                files.entry(c.clone()).or_default().push(norm(&fields[14..].join(" ")));
            }
        }
        Self { files, marked, main }
    }

    /// An embedded file this counts: a `.dat` the file holds and doesn't mark as a part.
    fn counts(&self, r: &str) -> bool {
        r.ends_with(".dat") && self.files.contains_key(r) && !self.marked.contains(r)
    }

    /// How many embedded parts a model places: through its submodels, and the main model's own lines when it holds
    /// them.
    fn count(&self, submodels: &[String], main_parts: bool) -> Result<usize, String> {
        let mut n = 0;
        if main_parts {
            n += self
                .files
                .get(&self.main)
                .map_or(0, |refs| refs.iter().filter(|r| self.counts(r)).count());
        }
        for s in submodels {
            n += self.within(&norm(s), &mut Vec::new())?;
        }
        Ok(n)
    }

    fn within(&self, file: &str, path: &mut Vec<String>) -> Result<usize, String> {
        if path.iter().any(|f| f == file) {
            return Err(format!("{file} places itself (through {})", path.join(" → ")));
        }
        let Some(refs) = self.files.get(file) else { return Ok(0) };
        path.push(file.to_string());
        let mut n = 0;
        for r in refs {
            if self.counts(r) {
                n += 1;
            } else if !r.ends_with(".dat") && self.files.contains_key(r) {
                n += self.within(r, path)?;
            }
        }
        path.pop();
        Ok(n)
    }
}

/// The placements squared up as `start_from` squares them (E11), so a model the file places at an angle measures its
/// own width and length, not its slanted box's.
fn squared_up(index: &Index, placements: &[Placement]) -> Result<Vec<Placement>, String> {
    let mut parts = Vec::new();
    for p in placements {
        let body = index
            .part(&p.part)
            .map_err(|e| format!("the parts index, looking up {}: {e}", p.part))?
            .and_then(|x| x.body_box);
        parts.push((glam::DMat4::from_cols_array(&p.matrix), body));
    }
    let Some(frame) = emmet_core::official::square_up(&parts) else {
        return Ok(placements.to_vec());
    };
    Ok(placements
        .iter()
        .map(|p| Placement {
            matrix: (frame * glam::DMat4::from_cols_array(&p.matrix)).to_cols_array(),
            ..p.clone()
        })
        .collect())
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
    let path = cache.join("sets.json");
    let bytes = std::fs::read(&path).map_err(|e| format!("{}: {e}", path.display()))?;
    let sets: serde_json::Value = serde_json::from_slice(&bytes).map_err(|e| format!("{}: {e}", path.display()))?;
    let sets: Vec<CachedSet> =
        serde_json::from_value(sets["sets"].clone()).map_err(|e| format!("{}: its \"sets\": {e}", path.display()))?;
    if sets.is_empty() {
        return Err(format!(
            "{} lists no sets: run scripts/omr-catalog-fetch first",
            path.display()
        ));
    }
    let mut out = Vec::new();
    let mut skipped = Vec::new();
    // The OMR has a few models twice, under two ids: the same file is read once.
    let mut seen = BTreeSet::new();
    for set in &sets {
        for file in set.models.iter().flatten() {
            if file.missing {
                skipped.push(format!("{} {}: not on the OMR", set.set_num, file.file));
                continue;
            }
            let Some(sha) = &file.sha256 else {
                skipped.push(format!("{} {}: not fetched yet", set.set_num, file.file));
                continue;
            };
            if !seen.insert(sha.clone()) {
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
    out.sort_by(|a, b| (&a.set, &a.file, &a.submodels, a.model_id).cmp(&(&b.set, &b.file, &b.submodels, b.model_id)));
    Ok((out, skipped))
}

impl Entry {
    /// Whether the committed catalog lists it: a vehicle, a building, or another build. A set's figures and small
    /// props are counted, not listed; nobody starts a build from them.
    pub fn listed(&self) -> bool {
        matches!(self.kind, Kind::Vehicle | Kind::Building | Kind::Other)
    }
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

/// One model of an .mpd as an .mpd of its own: the named submodel first, as the main model, then every file it
/// places, directly or through others, in the order they're first reached. Lines are kept as written, each ended
/// with `\n`.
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
