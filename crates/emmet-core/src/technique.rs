// SPDX-License-Identifier: AGPL-3.0-or-later
//! The technique library (plan section 08, data/techniques/): `emmet technique` and the MCP `technique` tool. Each
//! technique is a Python module that `m.use(name, …)` applies. Its docstring is its doc, its `PARTS` list names the
//! parts it uses, its `PROVENANCE` note says where the method came from (plan section 21, 3C; D-48), `JOB`, `FAMILY`,
//! `SCALE`, and `STYLE` say what it builds and how (E10), and its `example(m)` function, which builds it on its own for
//! its render and its test, is the snippet an agent copies. A project's own techniques (`techniques/<name>.py`) are
//! found first, so one with a library technique's name is the one `m.use` runs (E10).

use std::path::Path;

use schemars::JsonSchema;
use serde::{Deserialize, Serialize};

use crate::envelope::{Error, ErrorCode, Result};
use crate::python::TECHNIQUES;

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize, JsonSchema)]
pub struct Summary {
    /// What `m.use` takes.
    pub name: String,
    /// The doc's first line.
    pub title: String,
    /// What it builds: wall, roof, window, door, road, tree, hull, …
    pub job: String,
    /// How it builds it: tiles, studs out, curved slopes, hinges, …
    pub family: String,
    /// The scales it's for: figure, micro, midi, large, or any.
    pub scale: Vec<String>,
    /// The styles it suits: town, modern, medieval, space, … or any.
    pub style: Vec<String>,
    /// "project" for the project's own technique (`techniques/<name>.py`), which `m.use` runs before a library
    /// technique of the same name; "library" otherwise.
    pub source: String,
}

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize, JsonSchema)]
pub struct Technique {
    #[serde(flatten)]
    pub summary: Summary,
    /// The whole doc: what it builds, its arguments, and how to use it.
    pub doc: String,
    /// The body of its example: model code that uses it.
    pub snippet: String,
    /// The LDraw ids of the parts it uses (part helpers in it may pick other sizes for other arguments).
    pub parts: Vec<String>,
    /// Where its method came from: Emmet's own, and the instruction books or pages it was read in, by set number or
    /// URL. Never derived from an OMR model's file (D-48).
    pub provenance: String,
}

/// The approaches to one job.
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize, JsonSchema)]
pub struct Job {
    pub job: String,
    pub techniques: Vec<Summary>,
}

/// Every job and its approaches (no arguments), the matches grouped by job (words or filters), or one technique (a
/// name).
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize, JsonSchema)]
pub struct Techniques {
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub jobs: Vec<Job>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub technique: Option<Technique>,
    /// True when no search argument was given (`closest` aside): the jobs list every technique, by name only in the
    /// text.
    #[serde(default, skip_serializing_if = "std::ops::Not::not")]
    pub all: bool,
}

/// What to look for. Every field is optional; a name returns that technique and the rest is ignored.
#[derive(Debug, Clone, Default, PartialEq, Deserialize, JsonSchema)]
pub struct Query {
    /// A technique's name, like "gable_roof".
    #[serde(default)]
    pub name: Option<String>,
    /// Words to find in a technique's name, job, family, style, or doc: "steep tiled roof", "cobbles".
    #[serde(default)]
    pub words: Option<String>,
    /// Every approach to one job: "roof", "wall", "road", "track", …
    #[serde(default)]
    pub job: Option<String>,
    /// One family of methods: "tiles", "studs out", "curved slopes", "hinges", …
    #[serde(default)]
    pub family: Option<String>,
    /// A scale: figure, micro, midi, or large (techniques for any scale match too).
    #[serde(default)]
    pub scale: Option<String>,
    /// A style: town, modern, medieval, fantasy, pirate, space, video game, sculpture, or classic (techniques for any
    /// style match too).
    #[serde(default)]
    pub style: Option<String>,
    /// True when the user gave a photo or described the look: each job's approaches in the plain order (best match
    /// first, otherwise by name), not the project seed's (E10, Barry 2026-12-10).
    #[serde(default)]
    pub closest: Option<bool>,
}

impl Query {
    pub fn is_empty(&self) -> bool {
        [
            &self.name,
            &self.words,
            &self.job,
            &self.family,
            &self.scale,
            &self.style,
        ]
        .iter()
        .all(|f| f.as_deref().is_none_or(|s| s.trim().is_empty()))
    }
}

/// One module: the project's or the library's.
struct Module {
    name: String,
    text: String,
    project: bool,
}

/// The project's own techniques, then the library's, a project technique hiding a library one of the same name. A
/// project file that's a link out of the project, or isn't a file, is left out (`m.use` refuses it with a reason).
fn modules(project: Option<&Path>) -> Vec<Module> {
    let mut out: Vec<Module> = project.map(project_modules).unwrap_or_default();
    for (n, text) in TECHNIQUES {
        if !out.iter().any(|m| m.name == *n) {
            out.push(Module {
                name: n.to_string(),
                text: text.to_string(),
                project: false,
            });
        }
    }
    out
}

fn project_modules(root: &Path) -> Vec<Module> {
    let Ok(root) = crate::fsx::canonical(root) else {
        return vec![];
    };
    let Ok(entries) = std::fs::read_dir(root.join("techniques")) else {
        return vec![];
    };
    let mut out: Vec<Module> = entries
        .filter_map(|e| e.ok())
        .filter_map(|e| {
            let path = e.path();
            let name = path.file_name()?.to_str()?.strip_suffix(".py")?.to_string();
            if !is_identifier(&name) {
                return None;
            }
            let real = crate::fsx::canonical(&path).ok()?;
            if !real.starts_with(&root) || !real.is_file() {
                return None;
            }
            let text = std::fs::read_to_string(&real).ok()?;
            Some(Module {
                name,
                text,
                project: true,
            })
        })
        .collect();
    out.sort_by(|a, b| a.name.cmp(&b.name));
    out
}

fn is_identifier(s: &str) -> bool {
    let mut c = s.chars();
    c.next().is_some_and(|f| f == '_' || f.is_ascii_alphabetic()) && c.all(|x| x == '_' || x.is_ascii_alphanumeric())
}

fn summary(m: &Module) -> Summary {
    let none = |v: Vec<String>| if v.is_empty() { vec!["any".into()] } else { v };
    Summary {
        name: m.name.clone(),
        title: doc(&m.text).lines().next().unwrap_or("").to_string(),
        job: string_const(&m.text, "JOB").unwrap_or_else(|| "other".into()),
        family: string_const(&m.text, "FAMILY").unwrap_or_else(|| "other".into()),
        scale: none(tuple_const(&m.text, "SCALE")),
        style: none(tuple_const(&m.text, "STYLE")),
        source: if m.project { "project" } else { "library" }.into(),
    }
}

pub fn techniques(query: &Query, project: Option<&Path>) -> Result<Techniques> {
    let all = modules(project);
    if let Some(name) = query.name.as_deref().map(str::trim).filter(|n| !n.is_empty()) {
        return one(&all, name, project);
    }
    let summaries: Vec<(Summary, &Module)> = all.iter().map(|m| (summary(m), m)).collect();
    let low = |s: &Option<String>| s.as_deref().map(|s| s.trim().to_lowercase()).filter(|s| !s.is_empty());
    let (job, family, scale, style) = (
        low(&query.job),
        low(&query.family),
        low(&query.scale),
        low(&query.style),
    );
    if let Some(j) = &job {
        known(j, "job", summaries.iter().map(|(s, _)| s.job.as_str()))?;
    }
    if let Some(f) = &family {
        known(f, "family", summaries.iter().map(|(s, _)| s.family.as_str()))?;
    }
    let words: Vec<String> = query.words.as_deref().map(words).unwrap_or_default();
    let fits = |list: &[String], want: &Option<String>| {
        want.as_ref()
            .is_none_or(|w| list.iter().any(|v| v == "any" || singular(v) == singular(w)))
    };
    let mut hits: Vec<(usize, Summary)> = summaries
        .into_iter()
        .filter(|(s, _)| job.as_ref().is_none_or(|j| singular(&s.job) == singular(j)))
        .filter(|(s, _)| family.as_ref().is_none_or(|f| s.family.to_lowercase() == *f))
        .filter(|(s, _)| fits(&s.scale, &scale) && fits(&s.style, &style))
        .filter_map(|(s, m)| {
            if words.is_empty() {
                return Some((0, s));
            }
            score(&s, &doc(&m.text), &words).map(|n| (n, s))
        })
        .collect();
    // Best first; then the order of the jobs follows their best match.
    hits.sort_by(|a, b| b.0.cmp(&a.0).then_with(|| a.1.name.cmp(&b.1.name)));
    let mut jobs: Vec<Job> = Vec::new();
    for (_, s) in hits {
        match jobs.iter_mut().find(|j| j.job == s.job) {
            Some(j) => j.techniques.push(s),
            None => jobs.push(Job {
                job: s.job.clone(),
                techniques: vec![s],
            }),
        }
    }
    // The project's own come first in each job, always. Then the project's seed orders each job's approaches (E10,
    // Barry 2026-12-09): a build takes the first that suits, so two projects start from different ones. A words search
    // keeps its best match first, and a build from a photo or a described look asks for `closest`: both keep the plain
    // order (best match first, otherwise by name). A project that can't be read is an error, not a quiet "no seed".
    let seed = match project.filter(|_| query.closest != Some(true)) {
        Some(p) => crate::project::Project::find_if_any(Some(p))?.and_then(|p| p.config.seed),
        None => None,
    };
    for j in &mut jobs {
        match seed.filter(|_| words.is_empty()) {
            Some(seed) => j
                .techniques
                .sort_by_key(|s| (s.source != "project", seeded_rank(seed, &s.name))),
            None => j.techniques.sort_by_key(|s| s.source != "project"),
        }
    }
    let all = query.is_empty();
    if all {
        jobs.sort_by(|a, b| {
            b.techniques
                .len()
                .cmp(&a.techniques.len())
                .then_with(|| a.job.cmp(&b.job))
        });
    }
    Ok(Techniques {
        jobs,
        technique: None,
        all,
    })
}

/// A technique's place in a job's list for a seed: FNV-1a over the seed and the name, mixed by SplitMix64's finalizer,
/// so it is the same on every machine and in every version.
pub fn seeded_rank(seed: u64, name: &str) -> u64 {
    let mut h: u64 = 0xcbf2_9ce4_8422_2325;
    for b in seed.to_le_bytes().iter().chain(name.as_bytes()) {
        h = (h ^ u64::from(*b)).wrapping_mul(0x0100_0000_01b3);
    }
    h = (h ^ (h >> 30)).wrapping_mul(0xbf58_476d_1ce4_e5b9);
    h = (h ^ (h >> 27)).wrapping_mul(0x94d0_49bb_1331_11eb);
    h ^ (h >> 31)
}

fn one(all: &[Module], name: &str, project: Option<&Path>) -> Result<Techniques> {
    // As m.use does: a project file that can't be used isn't passed over for the library's.
    if let Some(why) = project.and_then(|p| refused(p, name)) {
        return Err(Error::new(
            ErrorCode::ParamInvalid,
            format!("The project's technique '{name}' can't be used: {why}."),
            format!("Make techniques/{name}.py a file inside the project."),
        ));
    }
    let Some(m) = all.iter().find(|m| m.name == name) else {
        let mut close: Vec<(usize, &str)> = all
            .iter()
            .map(|m| (crate::text::edit_distance(name, &m.name), m.name.as_str()))
            .collect();
        close.sort();
        let names: Vec<String> = close.iter().take(3).map(|(_, n)| format!("'{n}'")).collect();
        return Err(Error::new(
            ErrorCode::ParamInvalid,
            format!("There's no technique '{name}'."),
            format!(
                "Did you mean {}? technique with a job or words finds the approaches.",
                names.join(", ")
            ),
        ));
    };
    let doc = doc(&m.text);
    Ok(Techniques {
        jobs: vec![],
        technique: Some(Technique {
            summary: summary(m),
            snippet: snippet(&m.text),
            parts: parts(&m.text),
            provenance: provenance(&m.text),
            doc,
        }),
        all: false,
    })
}

/// Why a project's `techniques/<name>.py` that exists was left out, if it was.
fn refused(root: &Path, name: &str) -> Option<&'static str> {
    let path = root.join("techniques").join(format!("{name}.py"));
    std::fs::symlink_metadata(&path).ok()?;
    let root = crate::fsx::canonical(root).ok()?;
    match crate::fsx::canonical(&path) {
        Ok(real) if !real.starts_with(&root) => Some("it's a link to a file outside the project"),
        Ok(real) if !real.is_file() => Some("it isn't a file"),
        Err(_) => Some("it's a link to nothing"),
        Ok(_) => None,
    }
}

/// A bad job or family: the closest ones it might mean.
fn known<'a>(want: &str, what: &str, have: impl Iterator<Item = &'a str>) -> Result<()> {
    let mut names: Vec<&str> = have.collect();
    names.sort();
    names.dedup();
    if names.iter().any(|n| singular(n) == singular(want)) {
        return Ok(());
    }
    let mut close: Vec<(usize, &str)> = names
        .iter()
        .map(|n| (crate::text::edit_distance(want, n), *n))
        .collect();
    close.sort();
    let near: Vec<String> = close.iter().take(3).map(|(_, n)| format!("'{n}'")).collect();
    Err(Error::new(
        ErrorCode::ParamInvalid,
        format!("There's no {what} '{want}'."),
        format!(
            "Did you mean {}? technique with no arguments lists every job.",
            near.join(", ")
        ),
    ))
}

/// Lowercase words, "roofs" → "roof": letters and digits only.
fn words(s: &str) -> Vec<String> {
    s.split(|c: char| !c.is_alphanumeric())
        .filter(|w| !w.is_empty())
        .map(|w| singular(&w.to_lowercase()))
        .collect()
}

fn singular(w: &str) -> String {
    let w = w.trim().to_lowercase();
    if w.len() > 3 && w.ends_with('s') && !w.ends_with("ss") {
        w[..w.len() - 1].to_string()
    } else {
        w
    }
}

/// How well a technique matches every word, or None when a word is nowhere in it: a word in its name, job, or family
/// counts most, then its title, then the rest of its doc.
fn score(s: &Summary, doc: &str, want: &[String]) -> Option<usize> {
    let strong: Vec<String> = [s.name.as_str(), s.job.as_str(), s.family.as_str()]
        .iter()
        .flat_map(|t| words(t))
        .chain(s.style.iter().chain(&s.scale).flat_map(|t| words(t)))
        .collect();
    let title = words(&s.title);
    let rest = words(doc);
    let mut total = 0;
    for w in want {
        total += if strong.contains(w) {
            6
        } else if title.contains(w) {
            3
        } else if rest.contains(w) {
            1
        } else {
            return None;
        };
    }
    Some(total)
}

/// `NAME = "value"` at the start of a line.
fn string_const(text: &str, name: &str) -> Option<String> {
    let open = format!("\n{name} = \"");
    let start = text.find(&open)? + open.len();
    let rest = &text[start..];
    Some(rest[..rest.find('"')?].to_string())
}

/// `NAME = ("a", "b")` (or a list, or one string) at the start of a line.
fn tuple_const(text: &str, name: &str) -> Vec<String> {
    let open = format!("\n{name} = ");
    let Some(start) = text.find(&open) else {
        return vec![];
    };
    let rest = &text[start + open.len()..];
    let line = &rest[..rest.find('\n').unwrap_or(rest.len())];
    line.split('"').skip(1).step_by(2).map(String::from).collect()
}

/// The module docstring.
fn doc(text: &str) -> String {
    let Some(start) = text.find("\"\"\"") else {
        return String::new();
    };
    let rest = &text[start + 3..];
    rest[..rest.find("\"\"\"").unwrap_or(rest.len())].trim().to_string()
}

/// `PROVENANCE = """..."""`, its lines joined.
fn provenance(text: &str) -> String {
    const OPEN: &str = "\nPROVENANCE = \"\"\"";
    let Some(start) = text.find(OPEN) else {
        return String::new();
    };
    let rest = &text[start + OPEN.len()..];
    let note = &rest[..rest.find("\"\"\"").unwrap_or(rest.len())];
    note.split_whitespace().collect::<Vec<_>>().join(" ")
}

/// The quoted ids in `PARTS = [...]`.
fn parts(text: &str) -> Vec<String> {
    let Some(start) = text.find("\nPARTS = [") else {
        return vec![];
    };
    let rest = &text[start + 10..];
    let list = &rest[..rest.find(']').unwrap_or(0)];
    list.split('"').skip(1).step_by(2).map(String::from).collect()
}

/// `example(m)`'s body, without its docstring, dedented.
fn snippet(text: &str) -> String {
    let mut lines = text.lines().skip_while(|l| !l.starts_with("def example("));
    lines.next();
    let mut body: Vec<&str> = lines.take_while(|l| l.is_empty() || l.starts_with(' ')).collect();
    while body.last().is_some_and(|l| l.trim().is_empty()) {
        body.pop();
    }
    // The example's own docstring, one line or several.
    if body.first().is_some_and(|l| l.trim_start().starts_with("\"\"\"")) {
        let first = body[0].trim();
        let ends = if first.len() > 3 && first.ends_with("\"\"\"") {
            0
        } else {
            body.iter()
                .skip(1)
                .position(|l| l.trim_end().ends_with("\"\"\""))
                .map_or(0, |i| i + 1)
        };
        body.drain(..=ends);
    }
    body.iter()
        .map(|l| l.strip_prefix("    ").unwrap_or(l))
        .collect::<Vec<_>>()
        .join("\n")
}
