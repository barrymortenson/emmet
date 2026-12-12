// SPDX-License-Identifier: AGPL-3.0-or-later
//! Official models (session E7, D-61 to D-63): the catalog of LDraw's Official Model Repository (OMR) that E6 made,
//! searching it for the models closest to a subject, and starting a project from one. Starting downloads the model's
//! file into the data folder on first use (checked against the catalog's sha256), installs the parts the file carries
//! inside itself as the data folder's own parts, and writes model.py: every part an `m.add_raw` line in the original's
//! steps, a COLORS map, and the credit. The credit also goes into emmet.toml and CARD.md, and from there into every
//! export. Nothing is dropped silently: a part neither the library nor the file has stays in model.py as a comment and
//! is reported.

use std::collections::{BTreeMap, BTreeSet, HashMap};
use std::path::{Path, PathBuf};
use std::sync::OnceLock;

use glam::{DMat3, DMat4, DVec3};
use schemars::JsonSchema;
use serde::{Deserialize, Serialize};

use crate::data::DataDir;
use crate::envelope::{Error, ErrorCode, Result};
use crate::fsx::{self, write_atomic};
use crate::ldraw::geometry::LibFiles;
use crate::ldraw::placements::{Placement, to_mat4};
use crate::ldraw::{self, Document, Line, Meta, normalize_ref};
use crate::project::{Credit, Project};

const CATALOG: &str = include_str!("../../../data/official/catalog.json");
/// Where OMR model files and their renders are: `<OMR>/<model id>/<file>`.
pub const OMR: &str = "https://library.ldraw.org/media/omr_models";
/// The most models `official_models` returns.
pub const MAX_LIMIT: usize = 10;
/// The kinds of model the catalog lists.
pub const KINDS: [&str; 3] = ["vehicle", "building", "other"];

/// One model in the catalog (data/official/catalog.json, written by E6's catalog-official). Fields the search doesn't
/// use are left out.
#[derive(Debug, Clone, Deserialize)]
pub struct Entry {
    pub set: String,
    pub set_name: String,
    pub theme: String,
    pub year: u16,
    pub model_id: u64,
    pub file: String,
    pub sha256: String,
    pub submodels: Vec<String>,
    pub kind: String,
    pub words: Vec<String>,
    pub parts: usize,
    /// Whether the model holds the main model's own parts (true for an older catalog's entry with no submodels).
    #[serde(default)]
    pub main_parts: Option<bool>,
    #[serde(default)]
    pub own_parts: usize,
    pub missing_parts: usize,
    /// Width and length in studs (the shorter side first), height in plates.
    pub footprint: [f64; 3],
    pub author: String,
    pub license: String,
}

impl Entry {
    fn main_parts(&self) -> bool {
        self.main_parts.unwrap_or(self.submodels.is_empty())
    }

    /// The model's name in its set: its first submodel without the set's prefix and extension ("Car" for
    /// "4436 - Car.ldr"), or the set's name for the main model.
    pub fn model_name(&self) -> String {
        match self.submodels.first() {
            Some(s) => short_name(&self.set, s),
            None => self.set_name.clone(),
        }
    }

    /// The model's credit, `id` being its id in the catalog.
    pub fn credit(&self, id: &str) -> Credit {
        Credit {
            set: self.set.clone(),
            name: self.set_name.clone(),
            model: id.to_string(),
            file: self.file.clone(),
            author: self.author.clone(),
            license: self.license.clone(),
            source: format!("{OMR}/{}/{}", self.model_id, encode(&self.file)),
            sha256: self.sha256.clone(),
            frame: None,
        }
    }
}

/// "4436 - Car.ldr" → "Car"; a name without the set's prefix keeps it.
fn short_name(set: &str, name: &str) -> String {
    let base = set.split('-').next().unwrap_or(set);
    let n = name.rsplit(['/', '\\']).next().unwrap_or(name);
    let n = n.strip_prefix(&format!("{base} - ")).unwrap_or(n);
    let n = n
        .strip_suffix(".ldr")
        .or_else(|| n.strip_suffix(".LDR"))
        .or_else(|| n.strip_suffix(".mpd"))
        .unwrap_or(n);
    n.trim().to_string()
}

/// The catalog: its entries and each one's id for `start_from` (`<set>/<first submodel or file>`, made unique with
/// `#<model id>` where two would share one).
pub struct Catalog {
    entries: Vec<Entry>,
    ids: Vec<String>,
}

impl Catalog {
    pub fn parse(text: &str) -> Result<Self> {
        let entries: Vec<Entry> = serde_json::from_str(text)
            .map_err(|e| Error::internal(format!("the official model catalog doesn't read: {e}")))?;
        let mut seen = BTreeSet::new();
        let ids = entries
            .iter()
            .map(|e| {
                let id = format!("{}/{}", e.set, e.submodels.first().unwrap_or(&e.file));
                if seen.insert(id.to_lowercase()) {
                    id
                } else {
                    format!("{id}#{}", e.model_id)
                }
            })
            .collect();
        Ok(Self { entries, ids })
    }

    pub fn len(&self) -> usize {
        self.entries.len()
    }

    pub fn is_empty(&self) -> bool {
        self.entries.is_empty()
    }

    /// The entry an id names, any case.
    pub fn get(&self, id: &str) -> Option<(&str, &Entry)> {
        let id = id.trim();
        self.ids
            .iter()
            .zip(&self.entries)
            .find(|(i, _)| i.eq_ignore_ascii_case(id))
            .map(|(i, e)| (i.as_str(), e))
    }
}

/// The catalog Emmet ships, or the one `EMMET_OFFICIAL_CATALOG` names (tests and developers: a catalog of fixtures).
pub fn catalog() -> Result<&'static Catalog> {
    static CAT: OnceLock<std::result::Result<Catalog, String>> = OnceLock::new();
    CAT.get_or_init(|| {
        let text = match std::env::var_os("EMMET_OFFICIAL_CATALOG") {
            Some(p) => std::fs::read_to_string(&p).map_err(|e| format!("{}: {e}", Path::new(&p).display()))?,
            None => CATALOG.to_string(),
        };
        Catalog::parse(&text).map_err(|e| e.message)
    })
    .as_ref()
    .map_err(|m| Error::internal(m.clone()))
}

/// What `official_models` looks for.
#[derive(Debug, Clone)]
pub struct Query {
    pub words: String,
    pub kind: Option<String>,
    pub width: Option<f64>,
    pub length: Option<f64>,
    pub limit: usize,
    /// Only models whose every part the library or the file has.
    pub runnable: bool,
    /// The project's seed (E10): it orders the [`SEEDED_SETS`] newest close sets, one model a set, pieces under
    /// [`MIN_SEEDED_PARTS`] parts left out.
    pub seed: Option<u64>,
}

/// One model `official_models` found.
#[derive(Debug, Clone, Serialize, Deserialize, JsonSchema)]
pub struct Found {
    /// What `start_from` takes.
    pub id: String,
    pub set: String,
    /// The set's name.
    pub name: String,
    /// The model's name in the set ("Car").
    pub model: String,
    pub theme: String,
    pub year: u16,
    pub kind: String,
    pub parts: usize,
    /// Studs across, studs long, and plates high.
    pub width: f64,
    pub length: f64,
    pub height: f64,
    /// Newer parts the file carries inside itself, installed as the data folder's own parts on start.
    pub own_parts: usize,
    /// Parts neither the library nor the file has (0 unless `runnable` was false).
    pub missing_parts: usize,
    pub credit: String,
    /// How well it matches, 0 to 1: the words, and the size when one was asked for.
    pub score: f64,
    /// The OMR's render of the model's file, in the data folder, once fetched.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub render: Option<String>,
}

/// In a project with a seed, a file with fewer parts is a piece of a set (a figure, a step), not a model to start
/// from, and `official_models` leaves it out (E10, Barry 2026-12-09).
pub const MIN_SEEDED_PARTS: usize = 30;

/// In a project with a seed, how many of the newest close sets its seed orders (E10, Barry 2026-12-10): enough that two
/// builds of one prompt start from different models where the newest years have only one, few enough that they stay
/// D-62's modern ones.
pub const SEEDED_SETS: usize = 5;

/// Words a model answers to that its set's and file's names don't say (E11): what it is, for the newest vehicles the
/// catalog's names hide ("10264 - truck.ldr" is a tow truck on a pickup's body).
const MORE_WORDS: &[(&str, &[&str])] = &[("10264-1/10264 - truck.ldr", &["tow", "pickup", "wrecker"])];

/// A word as search compares it: lowercase letters and digits, a plural's s dropped.
fn stem(w: &str) -> String {
    crate::current_sets::tokens(w).into_iter().next().unwrap_or_default()
}

/// The words of a query or a name, as `set_parts` reads them too: "Pick-Up" is "pickup".
fn tokens(s: &str) -> Vec<String> {
    crate::current_sets::tokens(s)
}

/// How well a model's size fits the size asked for, 0 to 1: 1 less the gap over the larger, so a 7-wide model fits a
/// 6-wide ask at 0.86, an 8-wide one at 0.75, and a 21-wide one at 0.29.
fn fit(asked: f64, have: f64) -> f64 {
    1.0 - (asked - have).abs() / asked.max(have).max(1e-9)
}

/// Checks a query's values: `PARAM_INVALID` for a kind the catalog doesn't have, a size that isn't a positive number
/// of studs, a limit outside 1 to 10, or no words.
pub fn check_query(q: &Query) -> Result<()> {
    let bad = |m: String, hint: &str| Err(Error::new(ErrorCode::ParamInvalid, m, hint));
    if tokens(&q.words).is_empty() {
        return bad(
            format!("words {:?} has nothing to search for.", q.words),
            "Say what the subject is in a few words, like \"police car\" or \"fire station\".",
        );
    }
    if let Some(k) = &q.kind
        && !KINDS.contains(&k.as_str())
    {
        return bad(
            format!("kind {k:?} isn't one the catalog has."),
            "Use vehicle, building, or other.",
        );
    }
    for (name, v) in [("width", q.width), ("length", q.length)] {
        if let Some(v) = v
            && !(v.is_finite() && v > 0.0 && v <= 500.0)
        {
            return bad(
                format!("{name} {v} isn't a size in studs."),
                "Give the size in studs, 1 to 500.",
            );
        }
    }
    if !(1..=MAX_LIMIT).contains(&q.limit) {
        return bad(
            format!("limit {} is outside 1 to {MAX_LIMIT}.", q.limit),
            "Ask for 1 to 10 models.",
        );
    }
    Ok(())
}

/// The catalog's models closest to the query, newest first among close matches (D-62): those within 85% of the best
/// score by year, newest first, then the rest by score. With a project seed, the list has one model a set (its best
/// match, then its biggest file), leaves out pieces under [`MIN_SEEDED_PARTS`] parts, and puts the [`SEEDED_SETS`]
/// newest close sets first in the seed's order (E10).
pub fn search(q: &Query) -> Result<Vec<Found>> {
    check_query(q)?;
    let cat = catalog()?;
    let want = tokens(&q.words);
    let mut found: Vec<Found> = Vec::new();
    for (id, e) in cat.ids.iter().zip(&cat.entries) {
        if q.kind.as_ref().is_some_and(|k| *k != e.kind)
            || (q.runnable && e.missing_parts > 0)
            || (q.seed.is_some() && e.parts < MIN_SEEDED_PARTS)
        {
            continue;
        }
        let mut have: BTreeSet<String> = e.words.iter().map(|w| stem(w)).collect();
        if let Some((_, more)) = MORE_WORDS.iter().find(|(m, _)| *m == id.as_str()) {
            have.extend(more.iter().map(|w| stem(w)));
        }
        let hit = want
            .iter()
            .filter(|w| {
                have.contains(*w)
                    || (w.len() >= 4
                        && have
                            .iter()
                            .any(|h| h.len() >= 4 && (h.starts_with(*w) || w.starts_with(h))))
            })
            .count();
        if hit == 0 {
            continue;
        }
        let words = hit as f64 / want.len() as f64;
        let (w, l) = (e.footprint[0].min(e.footprint[1]), e.footprint[0].max(e.footprint[1]));
        let sizes: Vec<f64> = [(q.width, w), (q.length, l)]
            .iter()
            .filter_map(|(asked, have)| asked.map(|a| fit(a, *have)))
            .collect();
        // The size counts as much as the words (E11): a model of the right words and the wrong size isn't close.
        let score = if sizes.is_empty() {
            words
        } else {
            words * sizes.iter().sum::<f64>() / sizes.len() as f64
        };
        found.push(Found {
            id: id.clone(),
            set: e.set.clone(),
            name: e.set_name.clone(),
            model: e.model_name(),
            theme: e.theme.clone(),
            year: e.year,
            kind: e.kind.clone(),
            parts: e.parts,
            width: w,
            length: l,
            height: e.footprint[2],
            own_parts: e.own_parts,
            missing_parts: e.missing_parts,
            credit: e.credit(id).line(),
            score: (score * 1000.0).round() / 1000.0,
            render: None,
        });
    }
    let best = found.iter().map(|f| f.score).fold(0.0, f64::max);
    let close = |f: &Found| f.score >= best * 0.85;
    found.sort_by(|a, b| {
        close(b)
            .cmp(&close(a))
            .then_with(|| match close(a) {
                true => b.year.cmp(&a.year).then(b.score.total_cmp(&a.score)),
                false => b.score.total_cmp(&a.score).then(b.year.cmp(&a.year)),
            })
            .then_with(|| a.id.cmp(&b.id))
    });
    // The project's seed orders the newest close sets, one model a set (E10, Barry 2026-12-10), so two builds of one
    // prompt start from different models even where the newest years have only one; the rest stay after them.
    if let Some(seed) = q.seed {
        // Each set's model: its best match, then its biggest file.
        let better = |a: &Found, b: &Found| a.score.total_cmp(&b.score).then(a.parts.cmp(&b.parts)).is_gt();
        let mut pick: BTreeMap<&str, &Found> = BTreeMap::new();
        for f in &found {
            let p = pick.entry(f.set.as_str()).or_insert(f);
            if better(f, p) {
                *p = f;
            }
        }
        let keep: BTreeSet<String> = pick.values().map(|f| f.id.clone()).collect();
        found.retain(|f| keep.contains(&f.id));
        let n = found.iter().take_while(|f| close(f)).count().min(SEEDED_SETS);
        found[..n].sort_by_key(|f| crate::technique::seeded_rank(seed, &f.id));
    }
    found.truncate(q.limit);
    Ok(found)
}

/// What `official_models` returns.
#[derive(Debug, Clone, Serialize, Deserialize, JsonSchema)]
pub struct Officials {
    pub models: Vec<Found>,
    /// In a project with a seed, this project's start (E10, Barry 2026-12-10): the first close model in the seed's
    /// order, so two builds of one prompt start from different sets. Absent with no seed, or when the first model scores
    /// under 0.5.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub pick: Option<String>,
    /// How many models the catalog has.
    pub catalog: usize,
    /// What to know: nothing close, a render that couldn't be fetched.
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub notes: Vec<String>,
}

/// The closest models, with each one's OMR render fetched (a render that can't be is a note, not an error).
pub fn find(data: &DataDir, q: &Query, renders: bool) -> Result<Officials> {
    let mut models = search(q)?;
    let cat = catalog()?;
    let mut notes = Vec::new();
    if models.is_empty() {
        notes.push(format!(
            "Nothing in the official catalog is close to {:?}{}: build it from scratch.",
            q.words,
            q.kind.as_ref().map(|k| format!(" as a {k}")).unwrap_or_default()
        ));
    } else if models[0].score < 0.5 {
        notes.push(
            "None of these is a close match: start from one only if its shape fits, else build from scratch.".into(),
        );
    }
    if renders {
        let mut unreachable = false;
        for f in &mut models {
            let Some((_, e)) = cat.get(&f.id) else { continue };
            if unreachable {
                if let Some(p) = cached_render(data, e) {
                    f.render = Some(p.display().to_string());
                }
                continue;
            }
            match fetch_render(data, e) {
                Ok(p) => f.render = Some(p.display().to_string()),
                // The OMR can't be reached: say so once, and show only the renders already fetched.
                Err(Fetch::Unreachable(err)) => {
                    unreachable = true;
                    notes.push(format!(
                        "No renders: {} The models are listed without them.",
                        err.message
                    ));
                }
                Err(Fetch::Failed(err)) => notes.push(format!("No render for {}: {}", f.id, err.message)),
            }
        }
    }
    let pick = match (q.seed, models.first()) {
        (Some(_), Some(f)) if f.score >= 0.5 => Some(f.id.clone()),
        _ => None,
    };
    Ok(Officials {
        models,
        pick,
        catalog: cat.len(),
        notes,
    })
}

/// Percent-encodes a file name for a URL path segment.
fn encode(name: &str) -> String {
    let mut out = String::new();
    for b in name.bytes() {
        if b.is_ascii_alphanumeric() || b"-._~".contains(&b) {
            out.push(b as char);
        } else {
            out.push_str(&format!("%{b:02X}"));
        }
    }
    out
}

/// The OMR's address: `EMMET_OMR_URL` (tests: a server on this machine), else the OMR's own.
fn base() -> String {
    std::env::var("EMMET_OMR_URL").unwrap_or_else(|_| OMR.to_string())
}

/// Why a download failed: the OMR couldn't be reached at all, or it answered with something else.
enum Fetch {
    Unreachable(Error),
    Failed(Error),
}

impl Fetch {
    fn error(self) -> Error {
        match self {
            Fetch::Unreachable(e) | Fetch::Failed(e) => e,
        }
    }
}

fn get(url: &str) -> std::result::Result<Vec<u8>, Fetch> {
    if !crate::library::allowed_url(url) {
        return Err(Fetch::Failed(Error::new(
            ErrorCode::IoError,
            format!("Refusing to download over plain HTTP: {url}"),
            "Use an https:// URL.",
        )));
    }
    let fail = |e: String, hint: &str| {
        Error::new(
            ErrorCode::IoError,
            format!("The download from {url} failed: {e}."),
            hint,
        )
    };
    let offline = "Check the internet connection and try again.";
    let mut resp = match crate::library::agent().get(url).call() {
        Ok(r) => r,
        Err(ureq::Error::StatusCode(code)) => {
            return Err(Fetch::Failed(fail(
                format!("the OMR answered {code}"),
                "The OMR may have moved or removed the file; pick another model.",
            )));
        }
        Err(e) => return Err(Fetch::Unreachable(fail(e.to_string(), offline))),
    };
    resp.body_mut()
        .with_config()
        .limit(64 << 20)
        .read_to_vec()
        .map_err(|e| Fetch::Unreachable(fail(e.to_string(), offline)))
}

/// Where a model's file goes in the data folder: by its sha256, so a changed file is a new one.
pub fn model_path(data: &DataDir, e: &Entry) -> PathBuf {
    data.official().join("models").join(format!("{}.mpd", e.sha256))
}

/// The model's file, downloaded on first use and checked against the catalog's sha256.
pub fn fetch_model(data: &DataDir, e: &Entry) -> Result<PathBuf> {
    let path = model_path(data, e);
    if path.is_file() && fsx::sha256_file(&path)? == e.sha256 {
        return Ok(path);
    }
    let url = format!("{}/{}/{}", base(), e.model_id, encode(&e.file));
    let body = get(&url).map_err(Fetch::error)?;
    if fsx::sha256_hex(&body) != e.sha256 {
        return Err(Error::new(
            ErrorCode::IoError,
            format!(
                "{url} isn't the file the catalog lists for {} (its sha256 differs).",
                e.set
            ),
            "The OMR changed the model since this Emmet's catalog was made: pick another model, or update Emmet.",
        ));
    }
    write_atomic(&path, &body)?;
    Ok(path)
}

fn render_path(data: &DataDir, e: &Entry) -> PathBuf {
    data.official().join("renders").join(format!("{}.png", e.model_id))
}

fn cached_render(data: &DataDir, e: &Entry) -> Option<PathBuf> {
    Some(render_path(data, e)).filter(|p| p.is_file())
}

/// The OMR's render of the model's file, downloaded on first use into `official/renders/`.
fn fetch_render(data: &DataDir, e: &Entry) -> std::result::Result<PathBuf, Fetch> {
    let path = render_path(data, e);
    if path.is_file() {
        return Ok(path);
    }
    let stem = e.file.rsplit_once('.').map_or(e.file.as_str(), |(s, _)| s);
    let url = format!("{}/{}/{}.png", base(), e.model_id, encode(stem));
    let body = get(&url)?;
    if !body.starts_with(b"\x89PNG\r\n\x1a\n") {
        return Err(Fetch::Failed(Error::new(
            ErrorCode::IoError,
            format!("{url} didn't return a PNG."),
            "The render is only for looking; start_from works without it.",
        )));
    }
    write_atomic(&path, &body).map_err(Fetch::Failed)?;
    Ok(path)
}

/// A part `start_from` couldn't place, kept in model.py as a comment.
#[derive(Debug, Clone, Serialize, Deserialize, JsonSchema)]
pub struct Unplaced {
    pub part: String,
    pub count: usize,
    pub why: String,
}

/// What `start_from` did.
#[derive(Debug, Clone, Serialize, Deserialize, JsonSchema)]
pub struct Started {
    pub id: String,
    pub set: String,
    pub name: String,
    pub model: String,
    pub parts: usize,
    pub steps: usize,
    /// The original's colors, as LDraw codes, in COLORS.
    pub colors: Vec<u32>,
    /// The parts the file carries that the model uses, installed as own parts (D-63), by part id.
    pub own_parts: Vec<String>,
    /// Own parts already installed from another model with other content, which were kept as they were.
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub kept: Vec<String>,
    pub unplaced: Vec<Unplaced>,
    /// The version the old model.py was saved as.
    pub saved_version: Option<u32>,
    pub credit: String,
}

/// A part of the model as the original places it.
#[derive(Debug, Clone)]
struct Row {
    /// Index into `Walk::steps`.
    step: usize,
    part: String,
    color: u32,
    world: DMat4,
    /// Why it can't be placed, or None.
    why: Option<&'static str>,
}

/// One embedded file of the model's file and where it goes as an own part.
struct OwnFile {
    /// Its LDraw name, without the OMR's set prefix ("s/67338s01.dat").
    target: String,
    /// "parts" or "p".
    dir: &'static str,
    text: String,
}

/// An OMR file's own parts: every embedded `.dat`, renamed without the set's prefix. A name the library has is the
/// library's, so those aren't installed.
fn own_files(text: &str, set: &str, lib: &LibFiles) -> (HashMap<String, String>, Vec<OwnFile>) {
    // The OMR names a file's own parts "<set number> - <part>.dat", most often without the set's "-1".
    let base = set.split('-').next().unwrap_or(set);
    let prefixes = [format!("{set} - "), format!("{base} - ")];
    let mut sections: Vec<(String, Vec<&str>)> = Vec::new();
    for line in text.lines() {
        if let Some(n) = line.trim().strip_prefix("0 FILE ") {
            sections.push((normalize_ref(n), Vec::new()));
        } else if let Some((_, lines)) = sections.last_mut() {
            lines.push(line);
        }
    }
    let rename: HashMap<String, String> = sections
        .iter()
        .filter(|(n, _)| n.ends_with(".dat") && plain_ref(n))
        .map(|(n, _)| {
            let (dir, file) = n.rsplit_once('/').map_or(("", n.as_str()), |(d, f)| (d, f));
            let file = prefixes
                .iter()
                .find_map(|p| file.strip_prefix(p.as_str()))
                .unwrap_or(file);
            let target = if dir.is_empty() {
                file.to_string()
            } else {
                format!("{dir}/{file}")
            };
            (n.clone(), target)
        })
        .collect();
    let in_library = |r: &str| ["parts", "p"].iter().any(|d| lib.root.join(d).join(r).is_file());
    let mut files = Vec::new();
    for (name, lines) in &sections {
        let Some(target) = rename.get(name) else { continue };
        if in_library(target) {
            continue;
        }
        let primitive = lines.iter().any(|l| {
            l.trim()
                .strip_prefix("0 !LDRAW_ORG")
                .is_some_and(|k| k.split_whitespace().next().unwrap_or("").contains("Primitive"))
        });
        let mut out = String::new();
        for l in lines {
            let t = l.trim();
            let f: Vec<&str> = t.split_whitespace().collect();
            if t.starts_with("0 Name:") {
                out.push_str(&format!("0 Name: {}\n", target.replace('/', "\\")));
            } else if f.first() == Some(&"1") && f.len() > 14 {
                let r = normalize_ref(&f[14..].join(" "));
                let r = rename.get(&r).cloned().unwrap_or(r);
                out.push_str(&format!("{} {}\n", f[..14].join(" "), r.replace('/', "\\")));
            } else {
                out.push_str(l.trim_end());
                out.push('\n');
            }
        }
        files.push(OwnFile {
            target: target.clone(),
            dir: if primitive { "p" } else { "parts" },
            text: out,
        });
    }
    (rename, files)
}

/// A reference that stays inside a library folder: relative, with no empty, `.`, or `..` part and no drive (what
/// `LibFiles::path` accepts). A file's own part named otherwise isn't installed; its placements are reported.
fn plain_ref(r: &str) -> bool {
    !r.is_empty()
        && !r.starts_with('/')
        && !r.contains(':')
        && !r.split('/').any(|c| c.is_empty() || c == "." || c == "..")
}

/// What own.json records about each installed own part, by its path in the own parts folder.
#[derive(Debug, Clone, Serialize, Deserialize, PartialEq)]
pub struct OwnRecord {
    pub sha256: String,
    /// The model it came from (`<set>/<file>`).
    pub from: String,
    pub author: String,
    pub license: String,
}

/// Installs the model's own parts; returns the ones kept as they were because another model installed different
/// content under the name first.
fn install_own(data: &DataDir, e: &Entry, files: &[OwnFile]) -> Result<Vec<String>> {
    if files.is_empty() {
        return Ok(Vec::new());
    }
    let own = data.own_parts();
    let _lock = OwnLock::take(&own)?;
    let list = own.join("own.json");
    let mut records: BTreeMap<String, OwnRecord> = match std::fs::read_to_string(&list) {
        Ok(t) => serde_json::from_str(&t).map_err(|err| {
            Error::new(
                ErrorCode::IoError,
                format!("{} doesn't read: {err}", list.display()),
                "Move it aside and start from the model again; Emmet writes it again.",
            )
        })?,
        Err(err) if err.kind() == std::io::ErrorKind::NotFound => BTreeMap::new(),
        Err(err) => return Err(Error::io(&list, err)),
    };
    let mut kept = Vec::new();
    for f in files {
        let rel = format!("{}/{}", f.dir, f.target);
        if !plain_ref(&f.target) {
            return Err(Error::internal(format!("{rel} would leave the own parts folder")));
        }
        let path = own.join(&rel);
        let sha = fsx::sha256_hex(f.text.as_bytes());
        if path.is_file() && fsx::sha256_file(&path)? != sha {
            kept.push(f.target.trim_end_matches(".dat").to_string());
            continue;
        }
        if !path.is_file() {
            write_atomic(&path, f.text.as_bytes())?;
        }
        // A file already there with this content keeps its record, or gets one if a stopped install lost it: the
        // record is the part's credit.
        records.entry(rel).or_insert_with(|| OwnRecord {
            sha256: sha,
            from: format!("{}/{}", e.set, e.file),
            author: e.author.clone(),
            license: e.license.clone(),
        });
    }
    let json = serde_json::to_string_pretty(&records).expect("own.json");
    write_atomic(&list, json.as_bytes())?;
    let parts: Vec<String> = files
        .iter()
        .filter(|f| f.dir == "parts" && !f.target.contains('/'))
        .map(|f| f.target.clone())
        .collect();
    let added = crate::index::add_own(data, &parts)?;
    if added != parts.len() {
        return Err(Error::internal(format!(
            "the parts index took {added} of the {} own parts installed ({})",
            parts.len(),
            parts.join(", ")
        )));
    }
    Ok(kept)
}

/// The own parts folder's lock, held while own.json is read, changed, and written, so two starts at once don't lose
/// each other's records. A lock older than a minute is from a process that stopped, and is taken over.
struct OwnLock(PathBuf);

impl OwnLock {
    fn take(own: &Path) -> Result<Self> {
        std::fs::create_dir_all(own).map_err(|e| Error::io(own, e))?;
        let path = own.join(".lock");
        let started = std::time::Instant::now();
        loop {
            match std::fs::OpenOptions::new().write(true).create_new(true).open(&path) {
                Ok(_) => return Ok(Self(path)),
                Err(e) if e.kind() == std::io::ErrorKind::AlreadyExists => {
                    let stale = std::fs::metadata(&path)
                        .and_then(|m| m.modified())
                        .ok()
                        .and_then(|t| t.elapsed().ok())
                        .is_some_and(|age| age > std::time::Duration::from_secs(60));
                    if stale {
                        let _ = std::fs::remove_file(&path);
                    } else if started.elapsed() > std::time::Duration::from_secs(30) {
                        return Err(Error::new(
                            ErrorCode::IoError,
                            format!("{} is held by another start_from.", path.display()),
                            "Try again when it's done.",
                        ));
                    } else {
                        std::thread::sleep(std::time::Duration::from_millis(50));
                    }
                }
                Err(e) => return Err(Error::io(&path, e)),
            }
        }
    }
}

impl Drop for OwnLock {
    fn drop(&mut self) {
        let _ = std::fs::remove_file(&self.0);
    }
}

/// The original's parts, in its steps, as the walk finds them.
struct Walk<'a> {
    doc: &'a Document,
    lib: &'a LibFiles,
    rename: &'a HashMap<String, String>,
    steps: Vec<String>,
    rows: Vec<Row>,
}

impl Walk<'_> {
    fn new_step(&mut self, label: String) -> usize {
        self.steps.push(label);
        self.steps.len() - 1
    }

    /// A reference that's a submodel of the file (not one of its own parts).
    fn submodel(&self, r: &str) -> Option<&ldraw::File> {
        (!r.ends_with(".dat")).then(|| self.doc.file(r)).flatten()
    }

    fn part(&mut self, r: &str, color: u32, world: DMat4, step: usize) {
        let target = self.rename.get(r).cloned().unwrap_or_else(|| r.to_string());
        let in_dir = |d: &str| {
            std::iter::once(&self.lib.root)
                .chain(self.lib.own.as_ref())
                .any(|root| root.join(d).join(&target).is_file())
        };
        let why = if !plain_ref(&target) {
            Some("its name leaves the library's folders")
        } else if in_dir("parts") {
            None
        } else if in_dir("p") {
            Some("a primitive (geometry parts are made of), not a part")
        } else {
            Some("neither the library nor the model's file has it")
        };
        self.rows.push(Row {
            step,
            part: target.trim_end_matches(".dat").to_string(),
            color,
            world,
            why,
        });
    }

    /// The lines of a submodel inside a step: nested submodels flatten into it.
    fn flat(&mut self, lines: &[Line], parent: DMat4, parent_color: u32, step: usize, depth: usize) {
        if depth > 16 {
            return;
        }
        for line in lines {
            if let Line::Sub {
                color,
                pos,
                matrix,
                file,
            } = line
            {
                let color = if *color == 16 { parent_color } else { *color };
                let world = parent * to_mat4(*matrix, *pos);
                let r = normalize_ref(file);
                match self.submodel(&r) {
                    Some(sub) => {
                        let lines = sub.lines.clone();
                        self.flat(&lines, world, color, step, depth + 1);
                    }
                    None => self.part(&r, color, world, step),
                }
            }
        }
    }

    /// A submodel the model is made of, in its own steps.
    fn stepped(&mut self, lines: &[Line], parent: DMat4, parent_color: u32, label: &dyn Fn(usize) -> String) {
        let mut n = 1;
        let mut step = self.new_step(label(n));
        for line in lines {
            match line {
                Line::Meta(Meta::Step) => {
                    if self.rows.last().is_some_and(|r| r.step == step) {
                        n += 1;
                        step = self.new_step(label(n));
                    }
                }
                Line::Sub {
                    color,
                    pos,
                    matrix,
                    file,
                } => {
                    let color = if *color == 16 { parent_color } else { *color };
                    let world = parent * to_mat4(*matrix, *pos);
                    let r = normalize_ref(file);
                    match self.submodel(&r) {
                        Some(sub) => {
                            let lines = sub.lines.clone();
                            self.flat(&lines, world, color, step, 1);
                        }
                        None => self.part(&r, color, world, step),
                    }
                }
                _ => {}
            }
        }
    }
}

/// The model's parts as the original places them: the submodels the entry names, each in its own steps, and the main
/// model's own parts when the entry holds them.
fn walk(
    doc: &Document,
    e: &Entry,
    lib: &LibFiles,
    rename: &HashMap<String, String>,
) -> Result<(Vec<String>, Vec<Row>)> {
    let main = doc
        .files
        .first()
        .ok_or_else(|| Error::internal(format!("{} has no model in it", e.file)))?;
    let mut w = Walk {
        doc,
        lib,
        rename,
        steps: Vec::new(),
        rows: Vec::new(),
    };
    let wanted: BTreeSet<String> = e.submodels.iter().map(|s| normalize_ref(s)).collect();
    let groups = wanted.len() + usize::from(e.main_parts());
    let label = |group: String| -> Box<dyn Fn(usize) -> String> {
        if groups == 1 {
            Box::new(|n| format!("Step {n}"))
        } else {
            Box::new(move |n| format!("{group}: step {n}"))
        }
    };
    let mut main_step: Option<usize> = None;
    let mut main_n = 1;
    let main_label = label("Main".into());
    for line in &main.lines {
        match line {
            Line::Meta(Meta::Step) => {
                if main_step.is_some_and(|s| w.rows.last().is_some_and(|r| r.step == s)) {
                    main_n += 1;
                    main_step = None;
                }
            }
            Line::Sub {
                color,
                pos,
                matrix,
                file,
            } => {
                let world = to_mat4(*matrix, *pos);
                let r = normalize_ref(file);
                match w.submodel(&r) {
                    Some(sub) if doc.files.len() > 1 => {
                        if wanted.contains(&r) {
                            let lines = sub.lines.clone();
                            let group = label(short_name(&e.set, sub.name.as_deref().unwrap_or(&r)));
                            w.stepped(&lines, world, *color, &*group);
                        }
                    }
                    _ if e.main_parts() || wanted.contains(&r) => {
                        let step = match main_step {
                            Some(s) => s,
                            None => {
                                let s = w.new_step(main_label(main_n));
                                main_step = Some(s);
                                s
                            }
                        };
                        w.part(&r, *color, world, step);
                    }
                    _ => {}
                }
            }
            _ => {}
        }
    }
    Ok((w.steps, w.rows))
}

/// The turn about the vertical, and the move, that square a model up (E11): many OMR files place a model at an angle
/// in its set's scene (10264's tow truck at 30°, 60216's fire truck at 11°), which makes its footprint read wider than
/// it is and leaves no grid for an adapted model's own parts. The angle is the commonest one, modulo a quarter turn, of
/// the parts' level axes; the move puts the parts' box corners on the stud grid (multiples of 20 LDU, as the DSL's
/// footprints are) and the model's middle near the origin, keeping its height. None when fewer than half the parts'
/// level axes agree on one angle within a degree, or that angle is under a degree, so a square model keeps its file's
/// frame. `parts` are each part's placement and its
/// body box in its own frame, when the index has one.
pub fn square_up(parts: &[(DMat4, Option<[f64; 6]>)]) -> Option<DMat4> {
    let level = |m: &DMat4| -> Vec<f64> {
        [m.x_axis, m.y_axis, m.z_axis]
            .iter()
            .filter(|a| a.y.abs() < 0.02 && a.x.hypot(a.z) > 0.5)
            .map(|a| (a.z.atan2(a.x).to_degrees() + 45.0).rem_euclid(90.0) - 45.0)
            .collect()
    };
    let angles: Vec<f64> = parts.iter().flat_map(|(m, _)| level(m)).collect();
    let mut bins: BTreeMap<i64, usize> = BTreeMap::new();
    for a in &angles {
        *bins.entry((a * 2.0).round() as i64).or_default() += 1;
    }
    let (&bin, _) = bins
        .iter()
        .max_by(|a, b| a.1.cmp(b.1).then(b.0.abs().cmp(&a.0.abs())))?;
    let near: Vec<f64> = angles
        .iter()
        .copied()
        .filter(|a| (a * 2.0 - bin as f64).abs() <= 1.0)
        .collect();
    let angle = near.iter().sum::<f64>() / near.len() as f64;
    // Only a model most of whose parts agree on a turn of a degree or more: a bow window's panes or a figure's arms at
    // their own angles don't turn the model they're in.
    if angle.abs() < 1.0 || near.len() * 2 < angles.len() {
        return None;
    }
    // The turn that brings the commonest angle to 0: whichever sign does.
    let turn = [angle, -angle]
        .into_iter()
        .map(|a| DMat4::from_rotation_y(a.to_radians()))
        .min_by(|a, b| {
            let off = |t: &DMat4| {
                parts
                    .iter()
                    .flat_map(|(m, _)| level(&(*t * *m)))
                    .map(f64::abs)
                    .fold(0.0, |s, v| s + v.min(1.0))
            };
            off(a).total_cmp(&off(b))
        })
        .expect("two turns");
    // Each square part's box, turned: its corners vote for where the grid is, and together they give the middle.
    let boxes: Vec<(DVec3, DVec3)> = parts
        .iter()
        .filter_map(|(m, b)| {
            let t = turn * *m;
            let square = [t.x_axis, t.z_axis]
                .iter()
                .all(|a| a.y.abs() < 0.02 && (a.x.abs() < 0.02 || a.z.abs() < 0.02));
            let b = (*b)?;
            square.then(|| {
                let (mut lo, mut hi) = (DVec3::splat(f64::INFINITY), DVec3::splat(f64::NEG_INFINITY));
                for i in 0..8 {
                    let c = DVec3::new(
                        b[if i & 1 == 0 { 0 } else { 3 }],
                        b[if i & 2 == 0 { 1 } else { 4 }],
                        b[if i & 4 == 0 { 2 } else { 5 }],
                    );
                    let w = t.transform_point3(c);
                    lo = lo.min(w);
                    hi = hi.max(w);
                }
                (lo, hi)
            })
        })
        .collect();
    let mut votes: BTreeMap<(i64, i64), usize> = BTreeMap::new();
    for (lo, _) in &boxes {
        let r = |v: f64| ((v.rem_euclid(20.0) * 10.0).round() as i64).rem_euclid(200);
        *votes.entry((r(lo.x), r(lo.z))).or_default() += 1;
    }
    let (dx, dz) = votes
        .iter()
        .max_by(|a, b| a.1.cmp(b.1).then(b.0.cmp(a.0)))
        .map_or((0.0, 0.0), |(&(x, z), _)| (x as f64 / 10.0, z as f64 / 10.0));
    let (lo, hi) = boxes.iter().fold(
        (DVec3::splat(f64::INFINITY), DVec3::splat(f64::NEG_INFINITY)),
        |(l, h), (a, b)| (l.min(*a), h.max(*b)),
    );
    let mid = if lo.is_finite() { (lo + hi) / 2.0 } else { DVec3::ZERO };
    let grid = |v: f64, d: f64| ((v - d) / 20.0).round() * 20.0 + d;
    Some(DMat4::from_translation(DVec3::new(-grid(mid.x, dx), 0.0, -grid(mid.z, dz))) * turn)
}

/// A part squared up by `frame`, cleaned of what the file's rounding leaves (its 0.866 and 0.5 aren't quite a turn):
/// a turn entry within 0.001 of 0 or ±1 is that, and a coordinate within 0.06 LDU of a whole LDU is that.
fn squared(frame: &DMat4, world: &DMat4) -> DMat4 {
    let mut a = (*frame * *world).to_cols_array();
    for (i, v) in a.iter_mut().enumerate() {
        let near = if i >= 12 { 0.06 } else { 0.001 };
        if (*v - v.round()).abs() <= near {
            *v = v.round() + 0.0;
        }
    }
    DMat4::from_cols_array(&a)
}

/// A credit's frame as a matrix, or None.
fn frame_of(credit: &Credit) -> Option<DMat4> {
    credit
        .frame
        .as_ref()
        .and_then(|f| <[f64; 16]>::try_from(f.as_slice()).ok())
        .map(|a| DMat4::from_cols_array(&a))
}

/// Every part of the official model's file the project started from, in LDraw's frame (LDU, -Y up) as model.py
/// places them: for the validator's `leftover_part`, which compares the adapted model with it. The whole file, not
/// only the model started from, since a model's clips can hold what its set places beside it (60054's car holds the
/// set's spanner and mallet). Parts the walk can't place are left out. The file is downloaded again when the data
/// folder lacks it (a project moved to another computer). None when the project didn't start from an official model;
/// an error when it did and the original can't be read.
pub fn original(data: &DataDir, project: &Project) -> Result<Option<Vec<Placement>>> {
    let Some(credit) = project.config.credit() else {
        return Ok(None);
    };
    let Some((_, e)) = catalog()?.get(&credit.model) else {
        return Err(Error::new(
            ErrorCode::ParamInvalid,
            format!(
                "emmet.toml's credit names {:?}, which isn't in this Emmet's official catalog.",
                credit.model
            ),
            "Start from the model again, or remove the [[credit]] if the model isn't from it any more.",
        ));
    };
    let path = fetch_model(data, e)?;
    let bytes = std::fs::read(&path).map_err(|err| Error::io(&path, err))?;
    let text = String::from_utf8_lossy(&bytes);
    let doc = ldraw::parse(&text).map_err(|err| Error::internal(format!("{} doesn't read as LDraw: {err}", e.file)))?;
    let lib = LibFiles::probe_data(data);
    let (rename, _) = own_files(&text, &e.set, &lib);
    // The whole file: every submodel the main model places, and its own parts.
    let mut all = e.clone();
    all.main_parts = Some(true);
    all.submodels = doc
        .files
        .first()
        .map(|f| {
            f.lines
                .iter()
                .filter_map(|l| match l {
                    Line::Sub { file, .. } if !normalize_ref(file).ends_with(".dat") && doc.file(file).is_some() => {
                        Some(file.clone())
                    }
                    _ => None,
                })
                .collect()
        })
        .unwrap_or_default();
    let (_, rows) = walk(&doc, &all, &lib, &rename)?;
    let frame = frame_of(credit);
    Ok(Some(
        rows.iter()
            .filter(|r| r.why.is_none())
            .enumerate()
            .map(|(i, r)| Placement {
                id: format!("original/{}", i + 1),
                part: r.part.clone(),
                color: r.color,
                matrix: frame.map_or(r.world, |f| squared(&f, &r.world)).to_cols_array(),
                step: r.step as u32 + 1,
                submodel: Vec::new(),
                copies: Vec::new(),
                src: String::new(),
            })
            .collect(),
    ))
}

/// The parts of the official model a project started from, that model only and squared as `start_from` squared it,
/// and its name ("60054-1 Light Repair Truck's car"), for the start share `check` reports (E11). None when the project
/// didn't start from an official model; an error when it did and the original can't be read.
pub fn start_model(data: &DataDir, project: &Project) -> Result<Option<(String, Vec<Placement>)>> {
    let Some(credit) = project.config.credit() else {
        return Ok(None);
    };
    let Some((_, e)) = catalog()?.get(&credit.model) else {
        return Ok(None);
    };
    let path = fetch_model(data, e)?;
    let bytes = std::fs::read(&path).map_err(|err| Error::io(&path, err))?;
    let text = String::from_utf8_lossy(&bytes);
    let doc = ldraw::parse(&text).map_err(|err| Error::internal(format!("{} doesn't read as LDraw: {err}", e.file)))?;
    let lib = LibFiles::probe_data(data);
    let (rename, _) = own_files(&text, &e.set, &lib);
    let (_, rows) = walk(&doc, e, &lib, &rename)?;
    let frame = frame_of(credit);
    let parts = rows
        .iter()
        .filter(|r| r.why.is_none())
        .enumerate()
        .map(|(i, r)| Placement {
            id: format!("start/{}", i + 1),
            part: r.part.clone(),
            color: r.color,
            matrix: frame.map_or(r.world, |f| squared(&f, &r.world)).to_cols_array(),
            step: r.step as u32 + 1,
            submodel: Vec::new(),
            copies: Vec::new(),
            src: String::new(),
        })
        .collect();
    Ok(Some((format!("{} {}'s {}", e.set, e.set_name, e.model_name()), parts)))
}

/// How many of `start`'s parts the build still has: the same part at the same place and turn, color ignored, each
/// part of the build matched once. The places are compared after the move most of the matches share, so a start model
/// moved whole (lifted onto a base, slid back a stud) is still kept.
pub fn kept(start: &[Placement], built: &[Placement]) -> usize {
    let turn_same = |a: &[f64; 16], b: &[f64; 16]| (0..12).all(|i| (a[i] - b[i]).abs() <= 0.01);
    let mut by_part: HashMap<String, Vec<usize>> = HashMap::new();
    for (i, b) in built.iter().enumerate() {
        by_part.entry(b.part.to_lowercase()).or_default().push(i);
    }
    // The move: the commonest offset, to the nearest LDU, between a start part and a built one of the same part and
    // turn; ties go to no move, then the smallest.
    let mut moves: HashMap<(i64, i64, i64), usize> = HashMap::new();
    for s in start {
        for &i in by_part.get(&s.part.to_lowercase()).into_iter().flatten() {
            let b = &built[i].matrix;
            if turn_same(b, &s.matrix) {
                let d = |k: usize| (b[k] - s.matrix[k]).round() as i64;
                *moves.entry((d(12), d(13), d(14))).or_default() += 1;
            }
        }
    }
    let shift = moves
        .iter()
        .max_by(|a, b| {
            a.1.cmp(b.1)
                .then_with(|| (*b.0 == (0, 0, 0)).cmp(&(*a.0 == (0, 0, 0))).reverse())
                .then_with(|| b.0.cmp(a.0))
        })
        .map_or((0, 0, 0), |(m, _)| *m);
    let mut taken = vec![false; built.len()];
    let mut n = 0;
    for s in start {
        let want = [
            s.matrix[12] + shift.0 as f64,
            s.matrix[13] + shift.1 as f64,
            s.matrix[14] + shift.2 as f64,
        ];
        let found = by_part
            .get(&s.part.to_lowercase())
            .into_iter()
            .flatten()
            .copied()
            .find(|&i| {
                let b = &built[i].matrix;
                !taken[i] && turn_same(b, &s.matrix) && (0..3).all(|k| (b[12 + k] - want[k]).abs() <= 1.0)
            });
        if let Some(i) = found {
            taken[i] = true;
            n += 1;
        }
    }
    n
}

/// A Python string literal.
fn py(s: &str) -> String {
    serde_json::to_string(s).expect("json string")
}

/// Text that goes inside a triple-quoted docstring.
fn doc_text(s: &str) -> String {
    s.replace('\\', "/").replace("\"\"\"", "'''")
}

/// model.py for the walked model.
fn model_py(e: &Entry, id: &str, steps: &[String], rows: &[Row], names: &HashMap<u32, String>) -> String {
    let credit = e.credit(id);
    let spdx = match credit.license.to_lowercase() {
        l if l.contains("4.0") => "# SPDX-License-Identifier: CC-BY-4.0\n",
        l if l.contains("2.0") => "# SPDX-License-Identifier: CC-BY-2.0\n",
        _ => "",
    };
    let colors: BTreeSet<u32> = rows.iter().map(|r| r.color).collect();
    let mut out = format!(
        "{spdx}\"\"\"{}\n\nKeep this credit with the model: emmet.toml's [[credit]] carries it into CARD.md and every export.\n\nEvery part is an m.add_raw line in the original's steps, placed by its LDraw origin in LDU (-Y is up). Adapt it:\nchange COLORS to recolor, delete or move lines, and add parts and steps of your own.\n\"\"\"\n\nfrom emmet_dsl import Model, model\n\n# The original's colors (LDraw codes) -> this build's. Change a value to recolor every part of that color.\nCOLORS = {{\n",
        doc_text(&credit.line()),
    );
    for c in &colors {
        match names.get(c) {
            Some(n) => out.push_str(&format!("    {c}: {},\n", py(n))),
            None => out.push_str(&format!("    {c}: {c},\n")),
        }
    }
    out.push_str("}\n\n\ndef c(code):\n    return COLORS.get(code, code)\n\n\n@model\ndef build():\n");
    out.push_str(&format!(
        "    \"\"\"{}'s {}, from the official model ({}).\"\"\"\n    m = Model()\n",
        doc_text(&format!("{} {}", e.set, e.set_name)),
        doc_text(&e.model_name()),
        doc_text(id),
    ));
    for (i, label) in steps.iter().enumerate() {
        let lines: Vec<&Row> = rows.iter().filter(|r| r.step == i).collect();
        if lines.is_empty() {
            continue;
        }
        out.push_str(&format!("    with m.step({}):\n", py(label)));
        let mut placed = false;
        for r in &lines {
            let m = DMat3::from_mat4(r.world);
            let t: DVec3 = r.world.w_axis.truncate();
            let nums: Vec<String> = [
                t.x, t.y, t.z, m.x_axis.x, m.y_axis.x, m.z_axis.x, m.x_axis.y, m.y_axis.y, m.z_axis.y, m.x_axis.z,
                m.y_axis.z, m.z_axis.z,
            ]
            .iter()
            .map(|v| ldraw::num((v * 1e6).round() / 1e6))
            .collect();
            let call = format!("m.add_raw({}, c({}), ({}))", py(&r.part), r.color, nums.join(", "));
            match r.why {
                None => {
                    out.push_str(&format!("        {call}\n"));
                    placed = true;
                }
                Some(why) => out.push_str(&format!("        # {call}  # not placed: {why}\n")),
            }
        }
        if !placed {
            out.push_str("        pass\n");
        }
    }
    out.push_str("    return m\n");
    out
}

/// Writes the credit into CARD.md: a `## Credit` section, replacing one that's there, else before the first of
/// `## Design notes`, `## Don't`, and the auto block, else at the end.
pub fn card_credit(card: &str, credit: &Credit) -> String {
    let section = format!("## Credit\n\n{}\n\n", credit.card_line());
    if let Some(start) = card.find("## Credit\n") {
        let rest = &card[start + 10..];
        let end = rest
            .find("\n## ")
            .or_else(|| rest.find("\n<!-- emmet:auto"))
            .map_or(card.len(), |i| start + 10 + i + 1);
        return format!("{}{section}{}", &card[..start], &card[end..]);
    }
    for at in ["## Design notes", "## Don't", "<!-- emmet:auto -->"] {
        if let Some(i) = card.find(at) {
            return format!("{}{section}{}", &card[..i], &card[i..]);
        }
    }
    format!("{}\n\n{section}", card.trim_end())
}

/// `start_from`: the project starts from the official model `id`.
pub fn start_from(data: &DataDir, project: &mut Project, id: &str) -> Result<Started> {
    let cat = catalog()?;
    let Some((id, e)) = cat.get(id) else {
        return Err(Error::new(
            ErrorCode::ParamInvalid,
            format!("{id:?} isn't a model in the official catalog."),
            "Pass an id official_models gave, like \"4436-1/4436 - Car.ldr\".",
        ));
    };
    let path = fetch_model(data, e)?;
    let bytes = std::fs::read(&path).map_err(|err| Error::io(&path, err))?;
    let text = String::from_utf8_lossy(&bytes);
    let doc = ldraw::parse(&text).map_err(|err| {
        Error::new(
            ErrorCode::IoError,
            format!("{} doesn't read as LDraw: {err}", e.file),
            "Pick another model.",
        )
    })?;
    let lib = LibFiles::probe_data(data);
    let (rename, files) = own_files(&text, &e.set, &lib);
    let kept = install_own(data, e, &files)?;
    let (steps, mut rows) = walk(&doc, e, &lib, &rename)?;
    let index = crate::index::Index::ensure(data)?;
    let mut placed = Vec::new();
    for r in rows.iter().filter(|r| r.why.is_none()) {
        placed.push((r.world, index.part(&r.part)?.and_then(|p| p.body_box)));
    }
    let frame = square_up(&placed);
    if let Some(f) = frame {
        for r in &mut rows {
            r.world = squared(&f, &r.world);
        }
    }
    let names: HashMap<u32, String> = index.colors()?.into_iter().map(|c| (c.code, c.name)).collect();
    let text = model_py(e, id, &steps, &rows, &names);

    let saved_version = if project.root.join("model.py").is_file() {
        let v = crate::versions::save(
            data,
            project,
            &format!("Before starting from {}", e.set),
            Some(&format!("model.py before start_from {id}")),
            false,
            None,
        )?;
        Some(v.n)
    } else {
        None
    };
    write_atomic(&project.root.join("model.py"), text.as_bytes())?;
    let mut credit = e.credit(id);
    credit.frame = frame.map(|f| f.to_cols_array().iter().map(|v| (v * 1e6).round() / 1e6).collect());
    project.config.credit = vec![credit.clone()];
    project.write_config()?;
    let card_path = project.root.join("CARD.md");
    let card = std::fs::read_to_string(&card_path).unwrap_or_default();
    write_atomic(&card_path, card_credit(&card, &credit).as_bytes())?;

    let mut unplaced: BTreeMap<(String, &str), usize> = BTreeMap::new();
    for r in rows.iter().filter_map(|r| r.why.map(|w| (r.part.clone(), w))) {
        *unplaced.entry(r).or_default() += 1;
    }
    let used: BTreeSet<&str> = rows.iter().map(|r| r.part.as_str()).collect();
    Ok(Started {
        id: id.to_string(),
        set: e.set.clone(),
        name: e.set_name.clone(),
        model: e.model_name(),
        parts: rows.iter().filter(|r| r.why.is_none()).count(),
        steps: steps
            .iter()
            .enumerate()
            .filter(|(i, _)| rows.iter().any(|r| r.step == *i && r.why.is_none()))
            .count(),
        colors: rows
            .iter()
            .map(|r| r.color)
            .collect::<BTreeSet<_>>()
            .into_iter()
            .collect(),
        own_parts: files
            .iter()
            .map(|f| f.target.trim_end_matches(".dat").to_string())
            .filter(|t| used.contains(t.as_str()))
            .collect(),
        kept,
        unplaced: unplaced
            .into_iter()
            .map(|((part, why), count)| Unplaced {
                part,
                count,
                why: why.to_string(),
            })
            .collect(),
        saved_version,
        credit: credit.line(),
    })
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn names_and_words() {
        assert_eq!(short_name("4436-1", "4436 - Car.ldr"), "Car");
        assert_eq!(short_name("10297-1", "10297 - 1stfloor.ldr"), "1stfloor");
        assert_eq!(tokens("The police cars"), ["police", "car"]);
        assert_eq!(encode("4436 - Car.mpd"), "4436%20-%20Car.mpd");
    }

    /// An OMR file's own parts lose the set's prefix, a subpart goes under s/ and a primitive under p/, and the
    /// references between them follow; a name the library has stays the library's.
    #[test]
    fn own_files_take_their_ldraw_names() {
        let lib = LibFiles::probe(Path::new("/nonexistent-library"));
        let text = "0 FILE 1-1 - main.ldr\n1 16 0 0 0 1 0 0 0 1 0 0 0 1 1-1 - 12345.dat\n\
                    0 FILE 1-1 - 12345.dat\n0 A newer part\n0 Name: 1-1 - 12345.dat\n0 !LDRAW_ORG Unofficial_Part\n\
                    1 16 0 0 0 1 0 0 0 1 0 0 0 1 s\\1-1 - 12345s01.dat\n1 16 0 0 0 1 0 0 0 1 0 0 0 1 8\\1-1 - ring.dat\n\
                    0 FILE s\\1-1 - 12345s01.dat\n0 !LDRAW_ORG Unofficial_Subpart\n3 16 0 0 0 1 0 0 0 0 1\n\
                    0 FILE 8\\1-1 - ring.dat\n0 !LDRAW_ORG Unofficial_8_Primitive\n3 16 0 0 0 1 0 0 0 0 1\n";
        let (rename, files) = own_files(text, "1-1", &lib);
        assert_eq!(rename["1-1 - 12345.dat"], "12345.dat");
        assert_eq!(rename["s/1-1 - 12345s01.dat"], "s/12345s01.dat");
        let at: Vec<(String, &str)> = files.iter().map(|f| (f.target.clone(), f.dir)).collect();
        assert_eq!(
            at,
            [
                ("12345.dat".to_string(), "parts"),
                ("s/12345s01.dat".to_string(), "parts"),
                ("8/ring.dat".to_string(), "p")
            ]
        );
        assert!(files[0].text.contains("0 Name: 12345.dat\n"), "{}", files[0].text);
        assert!(files[0].text.contains(" s\\12345s01.dat\n") && files[0].text.contains(" 8\\ring.dat\n"));
    }

    /// A file's own part whose name would leave the own parts folder isn't one.
    #[test]
    fn an_own_part_named_out_of_the_folder_is_refused() {
        let lib = LibFiles::probe(Path::new("/nonexistent-library"));
        for name in [
            "../../evil.dat",
            "/etc/evil.dat",
            "c:/evil.dat",
            "s//evil.dat",
            "./evil.dat",
        ] {
            let text = format!(
                "0 FILE main.ldr\n1 16 0 0 0 1 0 0 0 1 0 0 0 1 {name}\n0 FILE {name}\n3 16 0 0 0 1 0 0 0 0 1\n"
            );
            let (rename, files) = own_files(&text, "1-1", &lib);
            assert!(rename.is_empty() && files.is_empty(), "{name}");
        }
    }

    #[test]
    fn the_credit_section_replaces_its_old_self() {
        let credit = Credit {
            set: "1-1".into(),
            name: "Car".into(),
            model: "1-1/car.ldr".into(),
            file: "1-1.mpd".into(),
            author: "A Builder".into(),
            license: "CC BY 4.0".into(),
            source: "https://example.com".into(),
            sha256: "x".into(),
            frame: None,
        };
        let card = "# M\n\n## What it is\n\nA car.\n\n## Design notes\n\n- n\n";
        let once = card_credit(card, &credit);
        assert!(once.contains("## Credit\n\nBased on LEGO set 1-1 Car"), "{once}");
        assert!(once.find("## Credit").unwrap() < once.find("## Design notes").unwrap());
        assert_eq!(card_credit(&once, &credit), once);
    }
}
