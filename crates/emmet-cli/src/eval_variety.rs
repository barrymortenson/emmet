// SPDX-License-Identifier: AGPL-3.0-or-later
//! The variety eval (session E10, docs/spec/ladder.md "Variety prompts"): a prompt's builds side by side, each scored
//! by its choices (the official model it started from, the techniques it used, the word arguments it gave them, and
//! its main colors), and every pair by
//! how many choices they share. Two builds that share more than half of all their choices count as alike; the prompt
//! passes when no two are.

use std::collections::{BTreeMap, BTreeSet};
use std::path::{Path, PathBuf};

use emmet_core::data::DataDir;
use emmet_core::envelope::{Error, ErrorCode, Result};
use emmet_core::project::Project;
use serde::Serialize;
use serde_json::Value;

/// A color counts as a choice when at least this share of the build's parts are in it.
const MAIN_COLOR: f64 = 0.05;
/// Two builds are alike past this share of their choices in common.
const ALIKE: f64 = 0.5;

#[derive(Debug, Clone, Serialize)]
pub struct Build {
    /// The project's folder name (`v1-claude-2`).
    pub label: String,
    pub project: String,
    pub parts: usize,
    /// `start:<official model>`, `technique:<name>`, `<name>.<argument>=<value>`, and `color:<name>`, sorted.
    pub choices: Vec<String>,
    /// The picture's file name beside the report, when the render worked.
    pub render: Option<String>,
}

#[derive(Debug, Clone, Serialize)]
pub struct Pair {
    pub a: String,
    pub b: String,
    pub shared: usize,
    /// Every choice either build made.
    pub all: usize,
    pub alike: bool,
}

#[derive(Debug, Clone, Serialize)]
pub struct Compared {
    pub rung: String,
    pub builds: Vec<Build>,
    pub pairs: Vec<Pair>,
    /// No two builds are alike.
    pub pass: bool,
}

/// A build's choices, from its model run now: the official model it started from (its `[[credit]]`; Barry 2026-12-10),
/// each technique its own code called, the word arguments it gave each (a pattern, a trim, a color), and each color
/// at least 5 % of its parts are in.
pub fn choices(data: &DataDir, project: &Project) -> Result<(BTreeSet<String>, usize)> {
    emmet_core::ops::run_model(data, project, &BTreeMap::new()).0?;
    let path = project.build_dir()?.join("manifest.json");
    let manifest: Value = std::fs::read(&path)
        .ok()
        .and_then(|b| serde_json::from_slice(&b).ok())
        .ok_or_else(|| Error::io(&path, std::io::Error::other("no manifest after the run")))?;
    let mut out = BTreeSet::new();
    if let Some(c) = project.config.credit() {
        out.insert(format!("start:{}", c.model));
    }
    for call in manifest["techniques"].as_array().into_iter().flatten() {
        let name = call["name"].as_str().unwrap_or("?");
        out.insert(format!("technique:{name}"));
        // An argument a looped call gave several words is a list of them, each a choice.
        for (k, v) in call["args"].as_object().into_iter().flatten() {
            let words = v.as_array().map_or_else(|| vec![v], |a| a.iter().collect());
            for w in words {
                out.insert(format!("{name}.{k}={}", w.as_str().unwrap_or("")));
            }
        }
    }
    let (placements, _) = emmet_core::ops::built_placements(project)?;
    let names: BTreeMap<u32, String> = emmet_core::ops::list_colors(data, None)
        .map(|l| l.colors.into_iter().map(|c| (c.code, c.name)).collect())
        .unwrap_or_default();
    let mut counts: BTreeMap<u32, usize> = BTreeMap::new();
    for p in &placements {
        *counts.entry(p.color).or_default() += 1;
    }
    for (code, n) in counts {
        if n as f64 >= MAIN_COLOR * placements.len() as f64 {
            let name = names.get(&code).cloned().unwrap_or_else(|| format!("color {code}"));
            out.insert(format!("color:{name}"));
        }
    }
    Ok((out, placements.len()))
}

/// Whether two builds' choices are alike: more than half of all the choices either made, both made.
pub fn alike(a: &BTreeSet<String>, b: &BTreeSet<String>) -> (usize, usize, bool) {
    let shared = a.intersection(b).count();
    let all = a.union(b).count();
    (shared, all, all > 0 && shared as f64 > ALIKE * all as f64)
}

/// Compares a variety prompt's builds and writes the side-by-side section into `<out>/<date>-variety.md`.
pub fn compare(data: &DataDir, rung: &str, projects: &[PathBuf], out: Option<&Path>) -> Result<Compared> {
    let rung = rung.to_ascii_uppercase();
    if !crate::eval::is_variety(&rung) {
        return Err(Error::new(
            ErrorCode::ParamInvalid,
            format!("--compare is for the variety prompts V1 to V3, not rung {rung}."),
            "Pass --rung V1, V2, or V3 with the projects of that prompt's builds.",
        ));
    }
    if projects.len() < 2 {
        return Err(Error::new(
            ErrorCode::ParamInvalid,
            "--compare needs two builds or more.",
            "Pass --compare once for each build's project.",
        ));
    }
    let out_dir = match out {
        Some(o) => o.to_path_buf(),
        None => crate::eval::repo_dir()?.join("docs/evals"),
    };
    std::fs::create_dir_all(&out_dir).map_err(|e| Error::io(&out_dir, e))?;
    let date = emmet_agent::time::rfc3339(emmet_agent::time::now_ms())[..10].to_string();
    let mut builds = Vec::new();
    let mut sets = Vec::new();
    for (i, dir) in projects.iter().enumerate() {
        let project = Project::find(Some(dir))?;
        let (set, parts) = choices(data, &project)?;
        let label = project
            .root
            .file_name()
            .map_or_else(|| format!("build {}", i + 1), |n| n.to_string_lossy().into_owned());
        let png = format!("{date}-{}-compare-{}.png", rung.to_lowercase(), i + 1);
        let render = match crate::render::render(data, &project, "iso", 512, &[]) {
            Ok(bytes) => {
                crate::render::write_png(&out_dir.join(&png), &bytes)?;
                Some(png)
            }
            Err(e) => {
                eprintln!("eval: no render of {label} ({})", e.message);
                None
            }
        };
        builds.push(Build {
            label,
            project: project.root.display().to_string(),
            parts,
            choices: set.iter().cloned().collect(),
            render,
        });
        sets.push(set);
    }
    let mut pairs = Vec::new();
    for i in 0..builds.len() {
        for j in i + 1..builds.len() {
            let (shared, all, alike) = alike(&sets[i], &sets[j]);
            pairs.push(Pair {
                a: builds[i].label.clone(),
                b: builds[j].label.clone(),
                shared,
                all,
                alike,
            });
        }
    }
    let pass = !pairs.iter().any(|p| p.alike);
    let compared = Compared {
        rung,
        builds,
        pairs,
        pass,
    };
    write_section(&out_dir.join(format!("{date}-variety.md")), &compared, &date)?;
    Ok(compared)
}

/// The prompt's side-by-side section, replacing an earlier one for the same prompt.
fn write_section(path: &Path, c: &Compared, date: &str) -> Result<()> {
    let tag = format!("{}-compare", c.rung);
    let mut s = vec![
        format!("<!-- eval:{tag} -->"),
        format!(
            "## {} side by side — {}",
            c.rung,
            if c.pass { "no two alike" } else { "some alike" }
        ),
        String::new(),
        format!(
            "Each build's choices are the official model it started from, the techniques its model used, the word \
             arguments it gave them, and the colors of at least {:.0} % of its parts. Two builds are alike when they share more than half of all the choices \
             either made.",
            MAIN_COLOR * 100.0
        ),
        String::new(),
        format!(
            "| {} |",
            c.builds
                .iter()
                .map(|b| b.label.as_str())
                .collect::<Vec<_>>()
                .join(" | ")
        ),
        format!("|{}", "---|".repeat(c.builds.len())),
        format!(
            "| {} |",
            c.builds
                .iter()
                .map(|b| b
                    .render
                    .as_ref()
                    .map_or("(no picture)".to_string(), |p| format!("![{}]({p})", b.label)))
                .collect::<Vec<_>>()
                .join(" | ")
        ),
        format!(
            "| {} |",
            c.builds
                .iter()
                .map(|b| format!("{} parts; {}", b.parts, b.choices.join(", ").replace('|', "\\|")))
                .collect::<Vec<_>>()
                .join(" | ")
        ),
        String::new(),
        "| Builds | Shared choices | Alike |".into(),
        "|---|---|---|".into(),
    ];
    for p in &c.pairs {
        s.push(format!(
            "| {} and {} | {} of {} | {} |",
            p.a,
            p.b,
            p.shared,
            p.all,
            if p.alike { "yes" } else { "no" }
        ));
    }
    s.push(format!("<!-- /eval:{tag} -->"));
    let section = s.join("\n");
    let text = match std::fs::read_to_string(path) {
        Ok(text) => {
            let (open, close) = (format!("<!-- eval:{tag} -->"), format!("<!-- /eval:{tag} -->"));
            match (text.find(&open), text.find(&close)) {
                (Some(a), Some(b)) if b > a => format!("{}{section}{}", &text[..a], &text[b + close.len()..]),
                _ => format!("{}\n\n{section}\n", text.trim_end()),
            }
        }
        // Only a report that isn't there yet starts a new one: one that can't be read is never written over.
        Err(e) if e.kind() == std::io::ErrorKind::NotFound => {
            format!("# Live eval: the variety prompts ({date})\n\n{section}\n")
        }
        Err(e) => return Err(Error::io(path, e)),
    };
    emmet_core::fsx::write_atomic(path, text.as_bytes())
}

/// The comparison in a few lines.
pub fn text(c: &Compared) -> String {
    let mut out = vec![format!(
        "{}: {} builds, {}.",
        c.rung,
        c.builds.len(),
        if c.pass { "no two alike" } else { "some alike" }
    )];
    for p in &c.pairs {
        out.push(format!(
            "{} and {}: {} of {} choices shared{}",
            p.a,
            p.b,
            p.shared,
            p.all,
            if p.alike { ", alike" } else { "" }
        ));
    }
    out.join("\n")
}
