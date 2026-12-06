// SPDX-License-Identifier: AGPL-3.0-or-later
//! `emmet render` and the MCP `render` tool (plan sections 09 and 13, D-24): a PNG through the viewer's own code. The
//! running app renders it over the bus when it has the project open; when the bus doesn't deliver (no app, another
//! project open, or no answer in time), emmet starts the app's render mode, a hidden window that renders and exits
//! (ADR 0005).

use std::path::{Path, PathBuf};
use std::process::{Command, Stdio};
use std::time::{Duration, Instant};

use emmet_bus::Message;
use emmet_core::data::DataDir;
use emmet_core::envelope::{Error, ErrorCode, Result};
use emmet_core::project::Project;
use schemars::JsonSchema;
use serde::{Deserialize, Serialize};

pub const VIEWS: [&str; 6] = ["iso", "front", "back", "left", "right", "top"];
/// How long the open app may take to answer (its own window gives up at 25 s).
const BUS_TIMEOUT: Duration = Duration::from_secs(30);
/// How long render mode may take (a cold WebView2 on CI loads parts slowly; the app gives up at 100 s).
const RENDER_MODE_TIMEOUT: Duration = Duration::from_secs(120);

/// What a render produced; the PNG itself goes to a file (CLI) or into image content (MCP).
#[derive(Debug, Clone, Serialize, Deserialize, JsonSchema)]
pub struct Rendered {
    pub view: String,
    pub size: u32,
    /// "app" (the running app, over the bus) or "render-mode" (a hidden window of the app).
    pub via: String,
    /// The render's camera: `{view, position, target, fov}` in the viewer's frame.
    pub camera: Option<serde_json::Value>,
    pub highlighted: Vec<String>,
    /// Where the PNG was written (CLI only).
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub path: Option<String>,
    /// compare's photo, project-relative (`refs/<name>.jpg`), on the image's left.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub photo: Option<String>,
    pub bytes: usize,
}

pub struct Png {
    pub bytes: Vec<u8>,
    pub info: Rendered,
}

/// Where the camera is and what goes beside the render: a named view, or an angle and a photo (session E5's compare).
#[derive(Debug, Clone, Default)]
pub struct Shot {
    pub view: String,
    pub yaw: Option<f64>,
    pub pitch: Option<f64>,
    /// A photo in the project's refs/ (checked), set on the render's left.
    pub photo: Option<PathBuf>,
}

impl Shot {
    /// What the render is from, as its line and `view` say it.
    fn label(&self) -> String {
        if self.yaw.is_some() || self.pitch.is_some() {
            format!("yaw {}, pitch {}", deg(self.yaw), deg(self.pitch))
        } else {
            self.view.clone()
        }
    }
}

/// Renders the project's current model, running it first if build/ is missing or out of date.
pub fn render(data: &DataDir, project: &Project, view: &str, size: u32, highlight: &[String]) -> Result<Png> {
    let shot = Shot {
        view: view.into(),
        ..Shot::default()
    };
    render_shot(data, project, &shot, size, highlight)
}

/// `compare` (MCP, session E5, D-60): a photo from the project's refs/ (the newest when `photo` is None) on the left
/// and the model rendered from `view`, or from `yaw` and `pitch`, on the right, at one height: one PNG.
pub fn compare(data: &DataDir, project: &Project, args: &crate::mcp::CompareArgs) -> Result<Png> {
    let (view, yaw, pitch) = (args.view.as_deref(), args.yaw, args.pitch);
    // The photo goes beside the render at its height, so the image is wider than `size`: 2048 high at most.
    let size = args.size.unwrap_or(512).clamp(64, 2048);
    let highlight = args.highlight.clone().unwrap_or_default();
    if view.is_some() && (yaw.is_some() || pitch.is_some()) {
        return Err(Error::new(
            ErrorCode::ParamInvalid,
            "compare takes a view or a yaw and pitch, not both.",
            "Leave out view to give the photo's angle, or leave out yaw and pitch for a named view.",
        ));
    }
    if pitch.is_some_and(|p| !(-90.0..=90.0).contains(&p)) || yaw.is_some_and(|y| !y.is_finite()) {
        return Err(Error::new(
            ErrorCode::ParamInvalid,
            "compare's pitch is from -90 to 90 degrees (0 level, 90 from above), and yaw a number of degrees.",
            "Yaw 0 is from the front, 90 from the right, 180 from the back.",
        ));
    }
    let rel = match args.photo.as_deref() {
        Some(p) => {
            // A path that leaves the project says so; refs::resolve then holds the rest to refs/<name>.jpg.
            // `/x` is rooted on every system, though Windows doesn't call it absolute without a drive.
            let leaves = Path::new(p).is_absolute()
                || p.starts_with(['/', '\\'])
                || p.split(['/', '\\']).any(|c| c == "..")
                || p.contains(':');
            if leaves {
                return Err(Error::new(
                    ErrorCode::ParamInvalid,
                    format!("{p} is outside the project; compare reads photos from its refs/ only."),
                    "Give a photo the user attached, as refs/<name>.jpg, or leave photo out for the newest.",
                ));
            }
            p.to_string()
        }
        None => newest_ref(&project.root)?.ok_or_else(|| {
            Error::new(
                ErrorCode::ParamInvalid,
                "There's no photo in the project's refs/ to compare with.",
                "Ask the user to attach a photo of the subject in the chat.",
            )
        })?,
    };
    let path = emmet_core::refs::resolve(&project.root, &rel)?;
    let shot = Shot {
        view: view
            .unwrap_or(if yaw.is_some() || pitch.is_some() {
                "iso"
            } else {
                "front"
            })
            .into(),
        yaw,
        pitch,
        photo: Some(path),
    };
    let mut png = render_shot(data, project, &shot, size, &highlight)?;
    png.info.photo = Some(rel);
    Ok(png)
}

/// The newest photo in the project's refs/ that refs::resolve accepts, as `refs/<name>.jpg`; None when refs/ is
/// missing or holds none. An error reading refs/ is an error, not "no photo".
fn newest_ref(root: &Path) -> Result<Option<String>> {
    let dir = root.join(emmet_core::refs::DIR);
    let entries = match std::fs::read_dir(&dir) {
        Ok(e) => e,
        Err(e) if e.kind() == std::io::ErrorKind::NotFound => return Ok(None),
        Err(e) => {
            return Err(Error::new(
                ErrorCode::IoError,
                format!("Couldn't read {}: {e}", dir.display()),
                "Check the folder's permissions, then try again.",
            ));
        }
    };
    let mut photos = Vec::new();
    for entry in entries {
        let entry = entry.map_err(|e| {
            Error::new(
                ErrorCode::IoError,
                format!("Couldn't read {}: {e}", dir.display()),
                "Check the folder's permissions, then try again.",
            )
        })?;
        let rel = format!("{}/{}", emmet_core::refs::DIR, entry.file_name().to_string_lossy());
        // Only photos compare can use: a dotfile, a folder, or one over the size limit is passed over.
        if emmet_core::refs::resolve(root, &rel).is_err() {
            continue;
        }
        let modified = entry.metadata().and_then(|m| m.modified()).map_err(|e| {
            Error::new(
                ErrorCode::IoError,
                format!("Couldn't read {rel}'s date: {e}"),
                "Give the photo by name: refs/<name>.jpg.",
            )
        })?;
        photos.push((modified, rel));
    }
    Ok(photos.into_iter().max().map(|(_, rel)| rel))
}

/// Degrees as a short number: 30, 12.5.
fn deg(d: Option<f64>) -> String {
    let d = d.unwrap_or(0.0);
    if d.fract() == 0.0 {
        format!("{d:.0}")
    } else {
        format!("{d}")
    }
}

fn render_shot(data: &DataDir, project: &Project, shot: &Shot, size: u32, highlight: &[String]) -> Result<Png> {
    let view = shot.view.as_str();
    if !VIEWS.contains(&view) {
        return Err(Error::new(
            ErrorCode::ParamInvalid,
            format!("There's no view '{view}'."),
            format!("Use one of {}.", VIEWS.join(", ")),
        ));
    }
    let size = size.clamp(16, 4096);
    emmet_core::ops::ensure_built(data, project)?;
    let highlight = &expand_findings(project, highlight)?;
    let root = project.root.display().to_string();
    let photo = match &shot.photo {
        Some(p) => Some(emmet_core::base64::encode(&std::fs::read(p).map_err(|e| {
            Error::new(
                ErrorCode::IoError,
                format!("Can't read {}: {e}", p.display()),
                "Attach the photo again.",
            )
        })?)),
        None => None,
    };
    let reply = emmet_bus::send(
        data,
        Message::Render {
            project: root.clone(),
            view: view.into(),
            size,
            highlight: highlight.to_vec(),
            yaw: shot.yaw,
            pitch: shot.pitch,
            photo,
        },
        BUS_TIMEOUT,
    );
    if reply.delivered {
        if let Some(e) = reply.error {
            return Err(unavailable(format!("The Emmet app couldn't render: {e}")));
        }
        let bytes = reply
            .png
            .as_deref()
            .and_then(emmet_core::base64::decode)
            .ok_or_else(|| unavailable("The Emmet app replied without a PNG."))?;
        return Ok(Png {
            info: info(&shot.label(), size, "app", reply.camera, reply.highlighted, &bytes),
            bytes,
        });
    }
    let why = reply.reason.unwrap_or_default();
    render_mode(data, project, shot, size, highlight).map_err(|mut e| {
        // Say why the open app wasn't used, too.
        e.message = format!("{} (The open app wasn't used: {why}.)", e.message);
        e
    })
}

fn info(
    view: &str,
    size: u32,
    via: &str,
    camera: Option<serde_json::Value>,
    highlighted: Vec<String>,
    bytes: &[u8],
) -> Rendered {
    Rendered {
        view: view.into(),
        size,
        via: via.into(),
        camera,
        highlighted,
        path: None,
        photo: None,
        bytes: bytes.len(),
    }
}

/// The highlight list with each finding id (`F-0003`) replaced by its parts, from build/validation.json.
pub fn expand_findings(project: &Project, highlight: &[String]) -> Result<Vec<String>> {
    if !highlight.iter().any(|h| is_finding_id(h)) {
        return Ok(highlight.to_vec());
    }
    let path = project.root.join("build/validation.json");
    let validation: Option<emmet_core::check::Validation> = std::fs::read_to_string(&path)
        .ok()
        .and_then(|t| serde_json::from_str(&t).ok());
    let mut out = Vec::new();
    for h in highlight {
        if !is_finding_id(h) {
            out.push(h.clone());
            continue;
        }
        let finding = validation.as_ref().and_then(|v| v.finding(h)).ok_or_else(|| {
            Error::new(
                ErrorCode::ParamInvalid,
                format!("There's no finding {h} in build/validation.json."),
                "Run validate (emmet check) first; finding ids come from its latest result.",
            )
        })?;
        out.extend(finding.parts.iter().cloned());
    }
    Ok(out)
}

pub fn is_finding_id(s: &str) -> bool {
    let s = s.trim();
    s.len() > 2 && s[..2].eq_ignore_ascii_case("F-") && s[2..].bytes().all(|b| b.is_ascii_digit())
}

fn unavailable(message: impl Into<String>) -> Error {
    Error::new(
        ErrorCode::RenderUnavailable,
        message,
        "Open Emmet, or check the GPU drivers (Windows).",
    )
}

/// The app binary: `EMMET_APP`, else next to this emmet (the app bundle's sidecar layout, or target/<profile>/ in
/// development). Names match exactly: on a case-insensitive disk `Emmet` would otherwise find this `emmet`.
fn app_binary() -> Option<PathBuf> {
    if let Some(p) = std::env::var_os("EMMET_APP") {
        return Some(PathBuf::from(p));
    }
    let me = std::env::current_exe().ok()?;
    let names: Vec<String> = std::fs::read_dir(me.parent()?)
        .ok()?
        .flatten()
        .map(|e| e.file_name().to_string_lossy().into_owned())
        .collect();
    ["Emmet", "emmet-desktop"]
        .iter()
        .map(|n| format!("{n}{}", std::env::consts::EXE_SUFFIX))
        .find(|n| names.contains(n))
        .map(|n| me.with_file_name(n))
}

/// `Emmet --render <project> --view … --size … --out …` in a hidden window, then the PNG it wrote.
fn render_mode(data: &DataDir, project: &Project, shot: &Shot, size: u32, highlight: &[String]) -> Result<Png> {
    let out = scratch(project, "png")?;
    run_app(data, project, &out, RENDER_MODE_TIMEOUT, "The render", |cmd| {
        if shot.yaw.is_some() || shot.pitch.is_some() {
            cmd.args(["--yaw", &shot.yaw.unwrap_or(0.0).to_string()]);
            cmd.args(["--pitch", &shot.pitch.unwrap_or(0.0).to_string()]);
        } else {
            cmd.args(["--view", &shot.view]);
        }
        cmd.args(["--size", &size.to_string()]);
        if let Some(p) = &shot.photo {
            cmd.arg("--photo").arg(p);
        }
        if !highlight.is_empty() {
            cmd.args(["--highlight", &highlight.join(",")]);
        }
    })?;
    let bytes = std::fs::read(&out).map_err(|_| unavailable("The render wrote no PNG"))?;
    let _ = std::fs::remove_file(&out);
    let camera = std::fs::read_to_string(out.with_extension("json"))
        .ok()
        .and_then(|t| serde_json::from_str(&t).ok());
    let _ = std::fs::remove_file(out.with_extension("json"));
    Ok(Png {
        info: info(&shot.label(), size, "render-mode", camera, highlight.to_vec(), &bytes),
        bytes,
    })
}

/// How long render mode may take to draw a book (a 500-part model's takes seconds; a cold WebView2 on CI, minutes).
const BOOK_TIMEOUT: Duration = Duration::from_secs(900);

/// Every picture a book needs, drawn by render mode's hidden window (`--instructions <jobs.json>`; session 4E).
pub fn render_book(
    data: &DataDir,
    project: &Project,
    jobs: &emmet_core::instructions::Jobs,
) -> Result<emmet_core::instructions::Drawn> {
    let input = scratch(project, "jobs.json")?;
    let text = serde_json::to_string(jobs).expect("jobs serialize");
    emmet_core::fsx::write_atomic(&input, text.as_bytes())?;
    let out = scratch(project, "json")?;
    let ran = run_app(data, project, &out, BOOK_TIMEOUT, "Drawing the instructions", |cmd| {
        cmd.arg("--instructions").arg(&input);
    });
    let _ = std::fs::remove_file(&input);
    ran?;
    let text = std::fs::read_to_string(&out).map_err(|_| unavailable("Render mode wrote no pictures"))?;
    let _ = std::fs::remove_file(&out);
    serde_json::from_str(&text).map_err(|e| Error::internal(format!("render mode's pictures don't parse: {e}")))
}

/// A file of its own under build/renders/ for one render mode run: an MCP server can render several at once.
fn scratch(project: &Project, ext: &str) -> Result<PathBuf> {
    static N: std::sync::atomic::AtomicU64 = std::sync::atomic::AtomicU64::new(0);
    let n = N.fetch_add(1, std::sync::atomic::Ordering::SeqCst);
    let out = project
        .build_dir()?
        .join("renders")
        .join(format!(".render-{}-{n}.{ext}", std::process::id()));
    std::fs::create_dir_all(out.parent().expect("renders/")).map_err(|e| Error::io(&out, e))?;
    let _ = std::fs::remove_file(&out);
    Ok(out)
}

/// Runs `Emmet --render <project> … --out <out>` and waits for it, at most `timeout`; `what` names it in errors.
fn run_app(
    data: &DataDir,
    project: &Project,
    out: &Path,
    timeout: Duration,
    what: &str,
    args: impl FnOnce(&mut Command),
) -> Result<()> {
    let app = app_binary()
        .ok_or_else(|| unavailable("The Emmet app isn't installed next to emmet, so render mode can't run."))?;
    let mut cmd = Command::new(&app);
    cmd.arg("--render").arg(&project.root);
    args(&mut cmd);
    cmd.arg("--out")
        .arg(out)
        .arg("--data-dir")
        .arg(data.root())
        .stdin(Stdio::null())
        .stdout(Stdio::null())
        .stderr(Stdio::piped());
    let mut child = cmd
        .spawn()
        .map_err(|e| unavailable(format!("Can't start {}: {e}", app.display())))?;
    let stderr = child.stderr.take().expect("piped stderr");
    let log = std::thread::spawn(move || {
        let mut s = String::new();
        let _ = std::io::Read::read_to_string(&mut std::io::BufReader::new(stderr), &mut s);
        s
    });
    let started = Instant::now();
    let status = loop {
        match child.try_wait() {
            Ok(Some(s)) => break Some(s),
            Ok(None) if started.elapsed() > timeout => {
                let _ = child.kill();
                let _ = child.wait();
                break None;
            }
            Ok(None) => std::thread::sleep(Duration::from_millis(20)),
            Err(e) => return Err(unavailable(format!("waiting for the render: {e}"))),
        }
    };
    let log = log.join().unwrap_or_default();
    // The app's own "render failed: …" line, else a panic's, never Rust's "note: run with RUST_BACKTRACE" line.
    let failed = |why: String| {
        let lines: Vec<&str> = log
            .lines()
            .map(str::trim)
            .filter(|l| !l.is_empty() && !l.starts_with("note:"))
            .collect();
        let said = lines
            .iter()
            .rev()
            .find(|l| l.starts_with("render failed:"))
            .or_else(|| lines.iter().rev().find(|l| l.contains("panicked at")))
            .or(lines.last())
            .copied()
            .unwrap_or("");
        unavailable(if said.is_empty() { why } else { format!("{why}: {said}") })
    };
    match status {
        None => Err(failed(format!("{what} took over {} s", timeout.as_secs()))),
        Some(s) if !s.success() => Err(failed(format!("{what} failed"))),
        Some(_) => Ok(()),
    }
}

/// The default output path: build/renders/<view>.png.
pub fn default_out(project: &Project, view: &str) -> Result<PathBuf> {
    Ok(project.build_dir()?.join("renders").join(format!("{view}.png")))
}

pub fn write_png(path: &Path, png: &Png) -> Result<()> {
    emmet_core::fsx::write_atomic(path, &png.bytes)
}
