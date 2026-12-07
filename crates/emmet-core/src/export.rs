// SPDX-License-Identifier: AGPL-3.0-or-later
//! LDraw exports (plan section 09's `emmet export`), from build/model.mpd: a flat `.ldr` (every part in one file, the
//! main model's steps kept), a clean `.mpd` (submodels as files), and an LPub3D-ready `.mpd` (each sub-assembly a
//! callout, so its steps print in a framed box beside the step that puts it on). Emmet's own `0 !EMMET` lines are left
//! out of all three; the PDF is 4E's. A project started from an official model (E7) gets its credit in each file's
//! header, and the .mpd exports carry the model's own parts (D-63) as files of their own, so they open anywhere.

use std::path::{Path, PathBuf};

use schemars::JsonSchema;
use serde::{Deserialize, Serialize};

use crate::data::DataDir;
use crate::envelope::{Error, Result};
use crate::ldraw::{self, Document, File, Line, Meta};
use crate::project::Project;

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Format {
    Ldr,
    Mpd,
    Lpub3d,
}

impl Format {
    fn file_name(self, model: &str) -> String {
        match self {
            Format::Ldr => format!("{model}.ldr"),
            Format::Mpd => format!("{model}.mpd"),
            Format::Lpub3d => format!("{model}-lpub3d.mpd"),
        }
    }
}

#[derive(Debug, Clone, Serialize, Deserialize, JsonSchema)]
pub struct Exported {
    pub format: String,
    /// Where the file went.
    pub path: String,
    pub parts: usize,
    pub bytes: usize,
    /// The official model's credit, in the file's header.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub credit: Option<String>,
    /// The own parts the model uses (D-63), by part id, not their subparts or primitives: an .mpd carries them and
    /// what they use; an .ldr needs them beside it.
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub own_parts: Vec<String>,
}

/// Writes the export to `out`, or to build/export/ (running the model first if build/ is stale).
pub fn export(data: &DataDir, project: &Project, format: Format, out: Option<&Path>) -> Result<Exported> {
    crate::ops::ensure_built(data, project)?;
    let path = project.root.join("build/model.mpd");
    let text = std::fs::read_to_string(&path).map_err(|e| Error::io(&path, e))?;
    let doc = ldraw::parse(&text).map_err(|e| Error::internal(format!("build/model.mpd: {e}")))?;
    let parts = ldraw::placements::placements(&doc).len();
    let model = doc
        .files
        .first()
        .and_then(|f| f.name.as_deref())
        .map_or("model", |n| n.trim_end_matches(".ldr"))
        .to_string();
    let credit = project.config.credit();
    let header: Vec<String> = credit
        .map(|c| vec![format!("0 // {}", c.line()), format!("0 // Source: {}", c.source)])
        .unwrap_or_default();
    let lib = crate::ldraw::geometry::LibFiles::probe_data(data);
    let own = own_parts(&lib, &doc)?;
    let text = match format {
        Format::Ldr => with_header(&flat(&doc, &model), &header),
        Format::Mpd | Format::Lpub3d => {
            let mut text = with_header(&ldraw::write(&clean(&doc, format == Format::Lpub3d)), &header);
            for f in &own {
                text.push_str(&format!("\n0 FILE {}\n{}", f.name, f.text.trim_end()));
                text.push('\n');
            }
            text
        }
    };
    let target: PathBuf = match out {
        Some(p) => p.to_path_buf(),
        None => crate::instructions::own_export(project, &crate::fsx::file_name(&format.file_name(&model)))?,
    };
    crate::fsx::write_atomic(&target, text.as_bytes())?;
    Ok(Exported {
        format: match format {
            Format::Ldr => "ldr",
            Format::Mpd => "mpd",
            Format::Lpub3d => "lpub3d",
        }
        .into(),
        path: target.display().to_string(),
        parts,
        bytes: text.len(),
        credit: credit.map(|c| c.line()),
        own_parts: own
            .iter()
            .filter(|f| f.part)
            .map(|f| f.name.trim_end_matches(".dat").to_string())
            .collect(),
    })
}

/// The text with `lines` after the first file's leading comment lines (its title, name, and author).
fn with_header(text: &str, lines: &[String]) -> String {
    if lines.is_empty() {
        return text.to_string();
    }
    let mut out = String::new();
    let mut put = false;
    for (i, l) in text.lines().enumerate() {
        let t = l.trim_start();
        if !put && i > 0 && !(t.starts_with("0 ") && !t.starts_with("0 STEP") && !t.starts_with("0 FILE")) {
            for h in lines {
                out.push_str(h);
                out.push('\n');
            }
            put = true;
        }
        out.push_str(l);
        out.push('\n');
    }
    if !put {
        for h in lines {
            out.push_str(h);
            out.push('\n');
        }
    }
    out
}

/// One own file an .mpd export carries: its LDraw name, its text, and whether it's a part (in the own `parts/`
/// folder, not a subpart or primitive).
struct OwnFile {
    name: String,
    text: String,
    part: bool,
}

/// The own parts (D-63) the model uses, and every own file they use in turn, sorted by name. Library files stay out:
/// every LDraw tool has the library. An own file that can't be read fails the export rather than leave the .mpd
/// without it.
fn own_parts(lib: &crate::ldraw::geometry::LibFiles, doc: &Document) -> Result<Vec<OwnFile>> {
    let mut todo: Vec<String> = ldraw::placements::placements(doc)
        .iter()
        .map(|p| format!("{}.dat", p.part))
        .collect();
    let mut seen = std::collections::BTreeSet::new();
    let mut out = Vec::new();
    while let Some(name) = todo.pop() {
        if !seen.insert(name.clone()) {
            continue;
        }
        let Some(path) = lib.path(&name).filter(|p| lib.is_own(p)) else {
            continue;
        };
        let bytes = std::fs::read(&path).map_err(|e| Error::io(&path, e))?;
        let text = String::from_utf8_lossy(&bytes).into_owned();
        for l in text.lines() {
            let f: Vec<&str> = l.split_whitespace().collect();
            if f.first() == Some(&"1") && f.len() > 14 {
                todo.push(ldraw::normalize_ref(&f[14..].join(" ")));
            }
        }
        let part = lib
            .own
            .as_ref()
            .is_some_and(|own| path.parent() == Some(own.join("parts").as_path()));
        out.push(OwnFile {
            name: name.replace('/', "\\"),
            text,
            part,
        });
    }
    out.sort_by(|a, b| a.name.cmp(&b.name));
    Ok(out)
}

fn emmet_line(line: &Line) -> bool {
    matches!(line, Line::Meta(Meta::EmmetPart { .. } | Meta::Emmet(_)))
}

/// The document without `0 !EMMET` lines; for LPub3D, each run of references to one submodel in a step wrapped in
/// `0 !LPUB CALLOUT BEGIN` / `END`.
fn clean(doc: &Document, lpub: bool) -> Document {
    let submodel = |name: &str| doc.files.len() > 1 && doc.file(name).is_some();
    let files = doc
        .files
        .iter()
        .map(|f| {
            let mut lines: Vec<Line> = Vec::new();
            let mut open: Option<String> = None;
            for line in f.lines.iter().filter(|l| !emmet_line(l)) {
                let target = match line {
                    Line::Sub { file, .. } if lpub && submodel(file) => Some(ldraw::normalize_ref(file)),
                    _ => None,
                };
                if open.is_some() && open != target {
                    lines.push(Line::Meta(Meta::Comment("!LPUB CALLOUT END".into())));
                    open = None;
                }
                if target.is_some() && open.is_none() {
                    lines.push(Line::Meta(Meta::Comment("!LPUB CALLOUT BEGIN".into())));
                    open = target;
                }
                lines.push(line.clone());
            }
            if open.is_some() {
                lines.push(Line::Meta(Meta::Comment("!LPUB CALLOUT END".into())));
            }
            File {
                name: f.name.clone(),
                lines,
            }
        })
        .collect();
    Document { files }
}

/// One file: the header, then every part in world coordinates, a part inside a submodel in the step that places its
/// copy.
fn flat(doc: &Document, model: &str) -> String {
    let mut placed = ldraw::placements::placements(doc);
    placed.sort_by_key(|p| p.copies.first().map_or(p.step, |c| c.step));
    let title = doc
        .files
        .first()
        .and_then(|f| {
            f.lines.iter().find_map(|l| match l {
                Line::Meta(Meta::Comment(c)) if !c.is_empty() && !c.starts_with('!') && !c.contains(':') => {
                    Some(c.clone())
                }
                _ => None,
            })
        })
        .unwrap_or_else(|| model.to_string());
    let mut out = format!("0 {title}\n0 Name: {model}.ldr\n\n");
    let mut step = placed
        .first()
        .map_or(1, |p| p.copies.first().map_or(p.step, |c| c.step));
    for p in &placed {
        let s = p.copies.first().map_or(p.step, |c| c.step);
        if s != step {
            out.push_str("0 STEP\n");
            step = s;
        }
        let m = glam::DMat4::from_cols_array(&p.matrix);
        let line = Line::Sub {
            color: p.color,
            pos: m.w_axis.truncate(),
            matrix: glam::DMat3::from_mat4(m),
            file: format!("{}.dat", p.part),
        };
        out.push_str(&ldraw::write_line(&line));
        out.push('\n');
    }
    out.push_str("0 STEP\n");
    out
}
