// SPDX-License-Identifier: AGPL-3.0-or-later
//! `emmet mcp`: the stdio MCP server named `emmet` (plan section 09). Each tool calls the same `emmet_core::ops`
//! function as its CLI command and returns the CLI's JSON envelope as structured content, plus a short text summary
//! sized for an agent's context. Nothing here decides anything; it only shapes output.

use std::collections::BTreeMap;
use std::path::{Path, PathBuf};
use std::sync::Arc;
use std::time::Instant;

use emmet_core::data::DataDir;
use emmet_core::envelope::{Envelope, Error, ErrorCode, Meta, Result};
use emmet_core::ops::{self, ColorList, Params, PartInfo, SearchResult};
use emmet_core::project::Project;
use emmet_core::run::{RunMeta, RunSummary};
use rmcp::handler::server::router::tool::ToolRouter;
use rmcp::handler::server::tool::schema_for_output;
use rmcp::handler::server::wrapper::Parameters;
use rmcp::model::{
    CallToolRequestParams, CallToolResponse, CallToolResult, ContentBlock, Implementation, ServerCapabilities,
    ServerConfig,
};
use rmcp::service::RequestContext;
use rmcp::{ErrorData, RoleServer, ServerHandler, ServiceExt, tool, tool_handler, tool_router};
use schemars::JsonSchema;
use serde::{Deserialize, Serialize};
use serde_json::Value;

#[derive(Debug, Deserialize, JsonSchema)]
pub struct SearchArgs {
    /// Words and dimensions, for example "brick 2x4" or "slope 45 2 x 2".
    pub query: String,
    /// Only parts in this category (Brick, Plate, Slope, Tile, …).
    #[serde(default)]
    pub category: Option<String>,
    /// How many parts to return (default 10, at most 100), per query.
    #[serde(default)]
    pub limit: Option<usize>,
    /// More queries to answer in the same call (up to 9): look up everything a stage needs at once.
    #[serde(default)]
    pub more: Option<Vec<String>>,
}

#[derive(Debug, Deserialize, JsonSchema)]
pub struct PartArgs {
    /// An LDraw part id, like "3001".
    pub id: String,
}

#[derive(Debug, Deserialize, JsonSchema)]
pub struct RunArgs {
    /// Parameter values for this run only, on top of params.json.
    #[serde(default)]
    pub params: Option<BTreeMap<String, Value>>,
}

#[derive(Debug, Deserialize, JsonSchema)]
pub struct NoArgs {}

#[derive(Debug, Deserialize, JsonSchema)]
pub struct OfficialArgs {
    /// What the subject is, in a few words: "police car", "fire station", "pickup truck".
    pub words: String,
    /// vehicle, building, or other.
    #[serde(default)]
    pub kind: Option<String>,
    /// The width to aim for, in studs (a City car is 6 to 8).
    #[serde(default)]
    pub width: Option<f64>,
    /// The length to aim for, in studs.
    #[serde(default)]
    pub length: Option<f64>,
    /// How many models, 1 to 10 (default 5).
    #[serde(default)]
    pub limit: Option<usize>,
    /// Only models whose every part the library or the model's own file has (default true).
    #[serde(default)]
    pub runnable: Option<bool>,
    /// True when the user gave a photo or described the look: the closest models, newest first, with no seed order
    /// and no pick.
    #[serde(default)]
    pub closest: Option<bool>,
}

#[derive(Debug, Deserialize, JsonSchema)]
pub struct SetPartsArgs {
    /// Words from the sets' names or themes: "pickup truck", "police car", "speed champions".
    pub words: String,
    /// Only one family's sets: city, creator, friends, or modular (default: every theme).
    #[serde(default)]
    pub family: Option<String>,
    /// The first year counted, 2015 or later (default 2018).
    #[serde(default)]
    pub since: Option<i64>,
    /// Parts a group, 1 to 20 (default 8).
    #[serde(default)]
    pub limit: Option<usize>,
}

#[derive(Debug, Deserialize, JsonSchema)]
pub struct StartFromArgs {
    /// An id official_models gave, like "4436-1/4436 - Car.ldr".
    pub model: String,
}

#[derive(Debug, Deserialize, JsonSchema)]
pub struct GuideArgs {
    /// A scale, style, or subject, like "micro", "blocky", or "vehicles"; leave it out for the guides for the
    /// project's build settings.
    #[serde(default)]
    pub name: Option<String>,
}

#[derive(Debug, Deserialize, JsonSchema)]
pub struct SetParamsArgs {
    /// Parameter values to keep in params.json. A value equal to its default is dropped from the file.
    pub values: BTreeMap<String, Value>,
}

#[derive(Debug, Deserialize, JsonSchema)]
pub struct ColorsArgs {
    /// A part id: only the colors that part was made in. Every color is returned when the parts data pack doesn't
    /// know the part.
    #[serde(default)]
    pub part: Option<String>,
}

#[derive(Debug, Deserialize, JsonSchema)]
pub struct BomArgs {
    /// Color names as LDraw, Rebrickable, or BrickLink spell them: ldraw, rebrickable, or bricklink (default: the
    /// user's setting).
    #[serde(default)]
    pub color_names: Option<emmet_core::bom::ColorNames>,
}

#[derive(Debug, Deserialize, JsonSchema)]
pub struct RenderArgs {
    /// iso (default), front, back, left, right, or top.
    #[serde(default)]
    pub view: Option<String>,
    /// Emmet ids to highlight; everything else is dimmed.
    #[serde(default)]
    pub highlight: Option<Vec<String>>,
    /// Width and height in pixels (default 768).
    #[serde(default)]
    pub size: Option<u32>,
}

#[derive(Debug, Deserialize, JsonSchema)]
pub struct CompareArgs {
    /// A photo the user attached, as refs/<name>.jpg; the newest in refs/ when left out.
    #[serde(default)]
    pub photo: Option<String>,
    /// A named view for the render: iso, front, back, left, right, or top. Or give yaw and pitch instead.
    #[serde(default)]
    pub view: Option<String>,
    /// Degrees around the model to match the photo's angle: 0 from the front, 90 from the right, 180 from the back.
    #[serde(default)]
    pub yaw: Option<f64>,
    /// Degrees down onto the model: 0 level, 90 from above.
    #[serde(default)]
    pub pitch: Option<f64>,
    /// The image's height in pixels, 64 to 2048 (default 512); the photo beside the render makes it wider.
    #[serde(default)]
    pub size: Option<u32>,
    /// Emmet ids (or a finding id) to highlight in the render.
    #[serde(default)]
    pub highlight: Option<Vec<String>>,
}

#[derive(Debug, Deserialize, JsonSchema)]
pub struct HighlightArgs {
    /// Emmet ids to highlight in the open app's viewer; an empty list clears the highlight.
    #[serde(default)]
    pub ids: Vec<String>,
    /// A finding id from validate ("F-0003"): highlights its parts.
    #[serde(default)]
    pub finding: Option<String>,
}

#[derive(Debug, Deserialize, JsonSchema)]
pub struct CameraArgs {
    /// Turn the open app's viewer to this view: iso, front, top, back, left, or right. Leave it out to read the view.
    #[serde(default)]
    pub view: Option<String>,
}

#[derive(Debug, Deserialize, JsonSchema)]
pub struct SaveVersionArgs {
    /// A few words for the version, in the user's terms ("Before the steeper roof").
    pub name: String,
    /// Why it was saved, when that helps later.
    #[serde(default)]
    pub note: Option<String>,
}

#[derive(Debug, Deserialize, JsonSchema)]
pub struct ValidateArgs {
    /// Only these rules (default: all): collision, floating, disconnected_submodel, step_order, step_size,
    /// weak_connection, off_grid, part_unavailable, color_unavailable, unknown_part, obsolete_part, alias_part,
    /// figure_clearance.
    #[serde(default)]
    pub rules: Option<Vec<String>>,
    /// Parameter values to check, on top of params.json, which isn't changed: runs the model with them first. Use it
    /// to check a slider's other values; params.json is the user's.
    #[serde(default)]
    pub params: Option<BTreeMap<String, Value>>,
}

/// What `validate` returns: the counts, and the first findings (all of them are in build/validation.json).
#[derive(Debug, Clone, Serialize, Deserialize, JsonSchema)]
pub struct Checked {
    pub counts_by_rule: BTreeMap<String, usize>,
    /// The first 50, errors first, in source order.
    pub findings: Vec<emmet_core::check::Finding>,
    pub total: usize,
    pub errors: usize,
    pub warnings: usize,
    /// Findings the project or the model allows (`[[check.allow]]`, `m.allow`), with their reasons.
    pub allowed: Vec<emmet_core::check::Allowed>,
    /// No errors and no warnings.
    pub clean: bool,
    /// Rules that couldn't run, and why: a rule skipped isn't one passed.
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub notes: Vec<String>,
    /// The rules checked, when the call named some; empty when every rule ran.
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub only: Vec<String>,
    /// How much of the official model the project started from is still in place (E11); absent when it didn't start
    /// from one.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub start: Option<emmet_core::check::StartKept>,
}

/// The most findings `validate` returns; the rest are in build/validation.json.
const MAX_FINDINGS: usize = 50;
/// How many findings the text summary lists.
const SUMMARY_FINDINGS: usize = 10;

/// Whether the open app showed the highlight.
#[derive(Debug, Clone, Serialize, Deserialize, JsonSchema)]
pub struct Highlighted {
    pub delivered: bool,
    /// Why not, when it wasn't delivered.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub reason: Option<String>,
}

/// The open app's view, and what the user has selected there.
#[derive(Debug, Clone, Serialize, Deserialize, JsonSchema)]
pub struct Viewing {
    pub delivered: bool,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub reason: Option<String>,
    /// iso, front, top, back, left, or right.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub view: Option<String>,
    /// The Emmet ids the user has selected (for `selection`).
    #[serde(default)]
    pub selected: Vec<String>,
}

/// The views the viewer has (plan section 13).
const VIEWS: [&str; 6] = ["iso", "front", "top", "back", "left", "right"];

/// The doctrine (plan section 10), embedded in the binary: printed by `emmet rules` and the `rules` tool.
pub const DOCTRINE: &str = include_str!("../doctrine/EMMET.md");
/// The DSL vocabulary, generated from emmet_dsl's docstrings: printed by `emmet api` and the `api` tool.
pub const API: &str = include_str!("../doctrine/api.md");

#[derive(Clone)]
pub struct EmmetMcp {
    data: DataDir,
    project: Option<PathBuf>,
    /// The app's chat session, which turns on redirect notes (`--session`, set only by the app).
    session: Option<String>,
    tool_router: ToolRouter<Self>,
}

/// Runs a blocking core operation off the async runtime. A panic in it becomes `failed(INTERNAL)`, so the call still
/// gets an answer instead of the server going down with it.
async fn blocking<T: Send + 'static>(f: impl FnOnce() -> T + Send + 'static, failed: impl FnOnce(Error) -> T) -> T {
    match tokio::task::spawn_blocking(f).await {
        Ok(t) => t,
        Err(e) => failed(Error::internal(format!("an emmet core task stopped: {e}"))),
    }
}

/// The envelope as structured content, plus `text` (or the error, with its file:line and hint) as the summary.
fn result<T: Serialize>(
    started: Instant,
    result: Result<T>,
    meta: RunMeta,
    project: Option<String>,
    text: impl FnOnce(&T) -> String,
) -> CallToolResult {
    let summary = match &result {
        Ok(data) => text(data),
        Err(e) => error_text(e),
    };
    let ok = result.is_ok();
    let env = Envelope::from_result(
        result,
        vec![],
        Meta {
            emmet: emmet_core::version().into(),
            project,
            inputs_hash: meta.inputs_hash,
            generation: meta.generation,
            ms: started.elapsed().as_millis() as u64,
        },
    );
    let value = serde_json::to_value(env).expect("envelope serializes");
    let mut out = if ok {
        CallToolResult::structured(value)
    } else {
        CallToolResult::structured_error(value)
    };
    out.content = vec![ContentBlock::text(summary)];
    out
}

fn error_text(e: &Error) -> String {
    let code = serde_json::to_value(e.code)
        .ok()
        .and_then(|v| v.as_str().map(String::from))
        .unwrap_or_default();
    let place = match e.details.as_ref().map(|d| (&d.file, d.line)) {
        Some((Some(f), Some(l))) => format!(" at {f}:{l}"),
        Some((Some(f), None)) => format!(" in {f}"),
        _ => String::new(),
    };
    format!("{code}{place}: {} {}", e.message, e.hint)
}

#[tool_router(router = tool_router)]
impl EmmetMcp {
    pub fn new(data: DataDir, project: Option<PathBuf>, session: Option<String>) -> Self {
        Self {
            data,
            project,
            session,
            tool_router: Self::tool_router(),
        }
    }

    fn find_project(&self) -> Result<Project> {
        Project::find(self.project.as_deref())
    }

    /// Search LDraw parts by words and dimensions; `more` asks several queries in one call. Returns ids, names,
    /// categories, and sizes (x and y in studs, z in plates), which is usually all you need to place a part.
    #[tool(output_schema = schema_for_output::<Envelope<SearchResult>>())]
    async fn search_parts(&self, Parameters(args): Parameters<SearchArgs>) -> CallToolResult {
        let started = Instant::now();
        let data = self.data.clone();
        let out = blocking(
            move || {
                ops::search_many(
                    &data,
                    &args.query,
                    &args.more.unwrap_or_default(),
                    args.category.as_deref(),
                    args.limit.unwrap_or(10),
                )
            },
            Err,
        )
        .await;
        result(started, out, RunMeta::default(), None, |r| {
            let one = |r: &SearchResult| {
                if r.parts.is_empty() {
                    return format!("No parts match '{}'.", r.query);
                }
                r.parts
                    .iter()
                    .map(|p| format!("{} {}{}{}", p.id, p.name, size(p.size), p.use_text()))
                    .collect::<Vec<_>>()
                    .join("\n")
            };
            if r.more.is_empty() {
                return one(r);
            }
            std::iter::once(r)
                .chain(r.more.iter())
                .map(|q| format!("## {}\n{}", q.query, one(q)))
                .collect::<Vec<_>>()
                .join("\n\n")
        })
    }

    /// One part: its name, size in studs and plates, flags (alias, obsolete, hidden, printed, sticker, shortcut),
    /// body box, and its Technic holes, pins, and axles by name, with where each is and which way it runs.
    #[tool(output_schema = schema_for_output::<Envelope<PartInfo>>())]
    async fn part_info(&self, Parameters(args): Parameters<PartArgs>) -> CallToolResult {
        let started = Instant::now();
        let data = self.data.clone();
        let out = blocking(move || ops::part_info(&data, &args.id), Err).await;
        result(started, out, RunMeta::default(), None, |p| {
            let mut s = format!(
                "{} {} ({}){}",
                p.part.id,
                p.part.name,
                p.part.category,
                size(p.part.size)
            );
            if !p.part.flags.is_empty() {
                s.push_str(&format!(". Flags: {}", p.part.flags.join(", ")));
            }
            if let Some(a) = &p.part.alias_of {
                s.push_str(&format!(". Use {a} instead"));
            }
            if let Some(c) = &p.produced_colors {
                s.push_str(&format!(". Made in {} colors", c.len()));
            }
            if let Some(a) = p.alternates.as_ref().filter(|a| !a.is_empty()) {
                s.push_str(&format!(". Alternates: {}", a.join(", ")));
            }
            if !p.holes.is_empty() {
                s.push_str(&format!(". {}", emmet_core::technic::holes_text(&p.holes)));
            }
            s
        })
    }

    /// Run the project's model.py and write build/model.mpd, placements.json, and manifest.json. Errors name the
    /// file and line, with a hint.
    #[tool(output_schema = schema_for_output::<Envelope<RunSummary>>())]
    async fn run_model(&self, Parameters(args): Parameters<RunArgs>) -> CallToolResult {
        let started = Instant::now();
        let (data, me) = (self.data.clone(), self.clone());
        let (out, meta, root) = blocking(
            move || {
                let project = match me.find_project() {
                    Ok(p) => p,
                    Err(e) => return (Err(e), RunMeta::default(), None),
                };
                let root = Some(project.root.display().to_string());
                let (out, meta) = ops::run_model(&data, &project, &args.params.unwrap_or_default());
                (out, meta, root)
            },
            |e| (Err(e), RunMeta::default(), None),
        )
        .await;
        result(started, out, meta, root, |r| {
            format!(
                "Built {} parts in {} steps ({:.2} s), generation {}.",
                r.parts,
                r.steps,
                r.ms as f64 / 1000.0,
                r.generation
            )
        })
    }

    /// The model's parameters (type, default, range, help) and their current values.
    #[tool(output_schema = schema_for_output::<Envelope<Params>>())]
    async fn get_params(&self, Parameters(_): Parameters<NoArgs>) -> CallToolResult {
        let started = Instant::now();
        let (data, me) = (self.data.clone(), self.clone());
        let (out, root) = blocking(
            move || with_project(&me, |p| ops::get_params(&data, p)),
            |e| (Err(e), None),
        )
        .await;
        result(started, out, RunMeta::default(), root, |p| {
            p.params
                .iter()
                .map(|s| format!("{} = {}", s.name, p.values[&s.name]))
                .collect::<Vec<_>>()
                .join(", ")
        })
    }

    /// Set parameter values in params.json, checked against their types and ranges first.
    #[tool(output_schema = schema_for_output::<Envelope<Params>>())]
    async fn set_params(&self, Parameters(args): Parameters<SetParamsArgs>) -> CallToolResult {
        let started = Instant::now();
        let (data, me) = (self.data.clone(), self.clone());
        let (out, root) = blocking(
            move || with_project(&me, |p| ops::set_params(&data, p, &args.values)),
            |e| (Err(e), None),
        )
        .await;
        result(started, out, RunMeta::default(), root, |p| {
            if p.changed.is_empty() {
                return "Nothing changed.".into();
            }
            let changed: Vec<String> = p.changed.iter().map(|k| format!("{k} = {}", p.values[k])).collect();
            format!("Changed {}.", changed.join(", "))
        })
    }

    /// Render the model to a PNG (image content) through the viewer: the open Emmet app, or its hidden render mode.
    /// Runs the model first if build/ is out of date.
    #[tool(output_schema = schema_for_output::<Envelope<crate::render::Rendered>>())]
    async fn render(&self, Parameters(args): Parameters<RenderArgs>) -> CallToolResult {
        let started = Instant::now();
        let (data, me) = (self.data.clone(), self.clone());
        let view = args.view.unwrap_or_else(|| "iso".into());
        let (out, root) = blocking(
            move || {
                with_project(&me, |p| {
                    crate::render::render(
                        &data,
                        p,
                        &view,
                        args.size.unwrap_or(768),
                        &args.highlight.unwrap_or_default(),
                    )
                })
            },
            |e| (Err(e), None),
        )
        .await;
        let image = out.as_ref().ok().map(|png| emmet_core::base64::encode(&png.bytes));
        let mut call = result(started, out.map(|png| png.info), RunMeta::default(), root, |r| {
            let lit = if r.highlighted.is_empty() {
                String::new()
            } else {
                format!(", highlighting {}", r.highlighted.join(", "))
            };
            format!("The {} view at {} px{lit}.", r.view, r.size)
        });
        if let Some(png) = image {
            call.content.insert(0, ContentBlock::image(png, "image/png"));
        }
        call
    }

    /// Compare the model with the user's photo: one image, the photo from the project's refs/ on the left and the model
    /// rendered from the photo's angle (a named view, or yaw and pitch) on the right, at the same height. Use it after
    /// the first full draft and before you end: list the biggest differences, then fix them.
    #[tool(output_schema = schema_for_output::<Envelope<crate::render::Rendered>>())]
    async fn compare(&self, Parameters(args): Parameters<CompareArgs>) -> CallToolResult {
        let started = Instant::now();
        let (data, me) = (self.data.clone(), self.clone());
        let (out, root) = blocking(
            move || with_project(&me, |p| crate::render::compare(&data, p, &args)),
            |e| (Err(e), None),
        )
        .await;
        let image = out.as_ref().ok().map(|png| emmet_core::base64::encode(&png.bytes));
        let mut call = result(started, out.map(|png| png.info), RunMeta::default(), root, |r| {
            format!(
                "{} beside the model from {}, at {} px.",
                r.photo.as_deref().unwrap_or("The photo"),
                r.view,
                r.size
            )
        });
        if let Some(png) = image {
            call.content.insert(0, ContentBlock::image(png, "image/png"));
        }
        call
    }

    /// Check the model: collisions, floating parts, submodels placed off the model, build steps (order and size),
    /// weak spans, parts a little off the grid, parts or colors never made, unknown or obsolete parts, and the style
    /// warnings (a vehicle with more plain bricks and plates than a current set's; parts with a current replacement;
    /// in a model started from an official one, a part left holding nothing). Runs the model
    /// first if build/ is out of date, or with `params` when given. Each finding has an id, the parts, the model.py
    /// line that placed them, and a hint that says what to change.
    #[tool(output_schema = schema_for_output::<Envelope<Checked>>())]
    async fn validate(&self, Parameters(args): Parameters<ValidateArgs>) -> CallToolResult {
        let started = Instant::now();
        let (data, me) = (self.data.clone(), self.clone());
        let (out, root) = blocking(
            move || {
                with_project(&me, |p| {
                    let rules = args
                        .rules
                        .unwrap_or_default()
                        .iter()
                        .map(|r| {
                            emmet_core::check::Rule::parse(r).ok_or_else(|| {
                                Error::new(
                                    emmet_core::envelope::ErrorCode::ParamInvalid,
                                    format!("There's no rule '{r}'."),
                                    format!("Use {}.", emmet_core::check::Rule::list()),
                                )
                            })
                        })
                        .collect::<Result<Vec<_>>>()?;
                    let names: Vec<String> = rules.iter().map(|r| r.name().to_string()).collect();
                    ops::check_with(&data, p, &rules, &args.params.unwrap_or_default()).map(|v| (v, names))
                })
            },
            |e| (Err(e), None),
        )
        .await;
        let meta = RunMeta {
            inputs_hash: out.as_ref().ok().and_then(|(v, _)| v.inputs_hash.clone()),
            generation: None,
        };
        let out = out.map(|(v, only)| {
            let count = |s| v.findings.iter().filter(|f| f.severity == s).count();
            Checked {
                counts_by_rule: v.counts.clone(),
                total: v.findings.len(),
                errors: count(emmet_core::check::Severity::Error),
                warnings: count(emmet_core::check::Severity::Warning),
                allowed: v.allowed.clone(),
                clean: v.clean,
                notes: v.notes.clone(),
                findings: v.findings.into_iter().take(MAX_FINDINGS).collect(),
                only,
                start: v.start,
            }
        });
        result(started, out, meta, root, validate_text)
    }

    /// The parts list: part × color × quantity, with totals, Rebrickable ids, and whether each part was ever made in
    /// its color. Runs the model first if build/ is out of date.
    #[tool(output_schema = schema_for_output::<Envelope<emmet_core::bom::Bom>>())]
    async fn bom(&self, Parameters(args): Parameters<BomArgs>) -> CallToolResult {
        let started = Instant::now();
        let (data, me) = (self.data.clone(), self.clone());
        let (out, root) = blocking(
            move || {
                with_project(&me, |p| {
                    let names = args
                        .color_names
                        .unwrap_or_else(|| emmet_core::bom::ColorNames::preferred(&data));
                    ops::bom(&data, p, names)
                })
            },
            |e| (Err(e), None),
        )
        .await;
        result(started, out, RunMeta::default(), root, bom_text)
    }

    /// Highlight parts in the open Emmet app's viewer, by Emmet id or by a finding id from validate. Says so when the
    /// app isn't open.
    #[tool(output_schema = schema_for_output::<Envelope<Highlighted>>())]
    async fn highlight(
        &self,
        Parameters(args): Parameters<HighlightArgs>,
        context: RequestContext<RoleServer>,
    ) -> CallToolResult {
        let started = Instant::now();
        let (data, me) = (self.data.clone(), self.clone());
        // Per request in MCP 2026-07-28 (Claude Code's), else from initialize.
        let from = context.client_info().map(|i| i.name);
        let (out, root) = blocking(
            move || {
                with_project(&me, |p| {
                    let mut ids = args.ids;
                    ids.extend(args.finding);
                    let ids = crate::render::expand_findings(p, &ids)?;
                    let reply = emmet_bus::send(
                        &data,
                        emmet_bus::Message::Highlight {
                            project: p.root.display().to_string(),
                            ids,
                            from,
                        },
                        std::time::Duration::from_secs(5),
                    );
                    Ok(Highlighted {
                        delivered: reply.delivered,
                        reason: reply.reason,
                    })
                })
            },
            |e| (Err(e), None),
        )
        .await;
        result(started, out, RunMeta::default(), root, |h| {
            if h.delivered {
                "Highlighted in the viewer.".into()
            } else {
                format!("Emmet app not open ({}).", h.reason.as_deref().unwrap_or("no answer"))
            }
        })
    }

    /// Turn the open Emmet app's viewer to a view (iso, front, top, back, left, right), or read the view the user is
    /// looking at. Says so when the app isn't open.
    #[tool(output_schema = schema_for_output::<Envelope<Viewing>>())]
    async fn camera(&self, Parameters(args): Parameters<CameraArgs>) -> CallToolResult {
        let view = args.view.map(|v| v.trim().to_lowercase());
        if let Some(v) = view.as_deref().filter(|v| !VIEWS.contains(v)) {
            let e = Error::new(
                ErrorCode::ParamInvalid,
                format!("There's no view '{v}'."),
                "Use iso, front, top, back, left, or right.",
            );
            return result(Instant::now(), Err(e), RunMeta::default(), None, |_: &Viewing| {
                String::new()
            });
        }
        self.ask_viewer(move |project| emmet_bus::Message::Camera { project, view })
            .await
    }

    /// What the user has selected in the open Emmet app's viewer (Emmet ids), and the view they're looking at: what
    /// they mean by "this" or "these".
    #[tool(output_schema = schema_for_output::<Envelope<Viewing>>())]
    async fn selection(&self, Parameters(_): Parameters<NoArgs>) -> CallToolResult {
        self.ask_viewer(|project| emmet_bus::Message::Selection { project })
            .await
    }

    /// Save the model's sources as a named version, which the user can compare and restore from the app's Versions
    /// list. Save one before a risky change, like reworking the whole roof.
    #[tool(output_schema = schema_for_output::<Envelope<emmet_core::versions::Version>>())]
    async fn save_version(&self, Parameters(args): Parameters<SaveVersionArgs>) -> CallToolResult {
        let started = Instant::now();
        let (data, me) = (self.data.clone(), self.clone());
        let (out, root) = blocking(
            move || {
                with_project(&me, |p| {
                    emmet_core::versions::save(&data, p, &args.name, args.note.as_deref(), false, None)
                })
            },
            |e| (Err(e), None),
        )
        .await;
        result(started, out, RunMeta::default(), root, |v| {
            format!("Saved version {}: {}.", v.n, v.name)
        })
    }

    /// How to build with Emmet: the frame and units, the loop, building in stages, when to ask, and redirects. Read it
    /// once, before anything else.
    #[tool]
    async fn rules(&self, Parameters(_): Parameters<NoArgs>) -> CallToolResult {
        CallToolResult::success(vec![ContentBlock::text(DOCTRINE)])
    }

    /// The emmet_dsl vocabulary for model.py: @model, Model.add, Model.step, Handle, and the param types.
    #[tool]
    async fn api(&self, Parameters(_): Parameters<NoArgs>) -> CallToolResult {
        CallToolResult::success(vec![ContentBlock::text(API)])
    }

    /// The build steps, like an instruction book: each step's title, the ids of the parts it adds, its parts box
    /// (part, color, count), and the sub-assemblies it puts on; then each sub-assembly's own steps and how many copies
    /// the model has. Runs the model first if build/ is out of date.
    #[tool(output_schema = schema_for_output::<Envelope<emmet_core::steps::Steps>>())]
    async fn steps(&self, Parameters(_): Parameters<NoArgs>) -> CallToolResult {
        let started = Instant::now();
        let (data, me) = (self.data.clone(), self.clone());
        let (out, root) = blocking(
            move || with_project(&me, |p| emmet_core::steps::steps(&data, p)),
            |e| (Err(e), None),
        )
        .await;
        result(started, out, RunMeta::default(), root, |s| {
            let titles: Vec<String> = s
                .steps
                .iter()
                .map(|st| {
                    let title = if st.title.is_empty() {
                        "(untitled)"
                    } else {
                        st.title.as_str()
                    };
                    let n: usize = st.parts.iter().map(|b| b.count).sum::<usize>()
                        + st.submodels.iter().map(|m| m.count).sum::<usize>();
                    format!("{}. {title} ({n})", st.n)
                })
                .collect();
            format!("{}.\n{}", emmet_core::steps::summary(s), titles.join("\n"))
        })
    }

    /// The official LEGO models closest to the subject, from LDraw's Official Model Repository: each one's id for
    /// start_from, set, year, part count, size, and credit, and an image of each model whose render could be fetched,
    /// in the same order (a missing one is in the notes). Newest first among close matches; in a project with a seed, the
    /// recent close ones in the seed's order, and `pick`, the first of them: start from the pick unless it misses
    /// something the user asked for. When the user gave a photo or described the look, pass `closest` for the closest
    /// with no seed order and no pick. Look before you build: starting from an official model and adapting it beats
    /// inventing one.
    #[tool(output_schema = schema_for_output::<Envelope<emmet_core::official::Officials>>())]
    async fn official_models(&self, Parameters(args): Parameters<OfficialArgs>) -> CallToolResult {
        let started = Instant::now();
        let data = self.data.clone();
        let out = match Project::find_if_any(self.project.as_deref()) {
            Err(e) => Err(e),
            Ok(project) => {
                let q = emmet_core::official::Query {
                    words: args.words,
                    kind: args.kind,
                    width: args.width,
                    length: args.length,
                    limit: args.limit.unwrap_or(5),
                    runnable: args.runnable.unwrap_or(true),
                    seed: project
                        .and_then(|p| p.config.seed)
                        .filter(|_| args.closest != Some(true)),
                };
                blocking(move || emmet_core::official::find(&data, &q, true), Err).await
            }
        };
        let images: Vec<String> = out
            .as_ref()
            .map(|o| {
                o.models
                    .iter()
                    .filter_map(|m| m.render.as_ref())
                    .filter_map(|p| std::fs::read(p).ok())
                    .map(|b| emmet_core::base64::encode(&b))
                    .collect()
            })
            .unwrap_or_default();
        let mut call = result(started, out, RunMeta::default(), None, officials_text);
        call.content
            .extend(images.into_iter().map(|png| ContentBlock::image(png, "image/png")));
        call
    }

    /// The parts current LEGO vehicle sets of a subject are built from (Rebrickable's set inventories since 2015):
    /// how many sets match the words, the newest of them, and their parts grouped by job (windscreens and windows,
    /// doors and pillars, fenders and wheels, front and lights, brackets and side studs, hoods and roofs, body), each
    /// with how many of the sets use it and its commonest colors. Ask before you choose the cab, hood, roof, doors, and
    /// windscreen of a vehicle, and build with the parts most of the sets use.
    #[tool(output_schema = schema_for_output::<Envelope<emmet_core::current_sets::SetParts>>())]
    async fn set_parts(&self, Parameters(args): Parameters<SetPartsArgs>) -> CallToolResult {
        let started = Instant::now();
        let data = self.data.clone();
        let q = emmet_core::current_sets::Query {
            words: args.words,
            family: args.family,
            since: args.since.unwrap_or(emmet_core::current_sets::DEFAULT_SINCE),
            limit: args.limit.unwrap_or(emmet_core::current_sets::DEFAULT_LIMIT),
        };
        let out = blocking(move || emmet_core::current_sets::set_parts(&data, &q), Err).await;
        result(started, out, RunMeta::default(), None, emmet_core::current_sets::text)
    }

    /// Start the project from an official model (an id official_models gave): model.py becomes every part of that
    /// model (not the set's whole file) as an m.add_raw line in the original's steps, parts it can't place left as
    /// comments, with a COLORS map to recolor it and its credit, which also goes
    /// into emmet.toml, CARD.md, and every export. The old model.py is saved as a version first. Then adapt it:
    /// recolor, remove what the subject doesn't have, and add what it does.
    #[tool(output_schema = schema_for_output::<Envelope<emmet_core::official::Started>>())]
    async fn start_from(&self, Parameters(args): Parameters<StartFromArgs>) -> CallToolResult {
        let started = Instant::now();
        let (data, me) = (self.data.clone(), self.clone());
        let (out, root) = blocking(
            move || match me.find_project() {
                Ok(mut p) => {
                    let root = Some(p.root.display().to_string());
                    (emmet_core::official::start_from(&data, &mut p, &args.model), root)
                }
                Err(e) => (Err(e), None),
            },
            |e| (Err(e), None),
        )
        .await;
        result(started, out, RunMeta::default(), root, started_text)
    }

    /// The technique library: building blocks that `m.use(name, …)` applies, several approaches for each job (walls,
    /// roofs, windows, roads, trees, hulls, …). With no arguments, every job and its approaches; with a job, words, a
    /// family, a scale, or a style, the matches grouped by job; with a name, its doc, an example to copy, and its
    /// parts. The project's own techniques (techniques/) come first; then, in a project with a seed, each job's
    /// approaches in the order its seed sets: take the first that suits. When the user gave a photo or described the
    /// look, pass `closest` for the plain order (best match first, otherwise by name).
    #[tool(output_schema = schema_for_output::<Envelope<emmet_core::technique::Techniques>>())]
    async fn technique(&self, Parameters(args): Parameters<emmet_core::technique::Query>) -> CallToolResult {
        let started = Instant::now();
        let out = Project::find_if_any(self.project.as_deref())
            .and_then(|p| emmet_core::technique::techniques(&args, p.map(|p| p.root).as_deref()));
        result(started, out, RunMeta::default(), None, technique_text)
    }

    /// The build guide: the rules for a scale (micro, figure scale, car 1:8, …), a style (town, blocky, video game, …),
    /// or a subject (vehicles, interiors, landscaping): proportions, parts, and which techniques to use. With no name,
    /// the guides for the project's build settings. In a project with a seed, also the project's look, for when the
    /// user leaves the style or the colors to you. Read it before the first draft, and again when the build settings
    /// change.
    #[tool(output_schema = schema_for_output::<Envelope<crate::guide::Guides>>())]
    async fn guide(&self, Parameters(args): Parameters<GuideArgs>) -> CallToolResult {
        let started = Instant::now();
        let out = crate::guide::answer(args.name.as_deref(), self.project.as_deref());
        result(started, out, RunMeta::default(), None, crate::guide::text)
    }

    /// LDraw colors: code, name, RGB, finish, other accepted spellings, and whether any part was made in it. With
    /// `part`, only the colors that part was made in.
    #[tool(output_schema = schema_for_output::<Envelope<ColorList>>())]
    async fn list_colors(&self, Parameters(args): Parameters<ColorsArgs>) -> CallToolResult {
        let started = Instant::now();
        let data = self.data.clone();
        let out = blocking(move || ops::list_colors(&data, args.part.as_deref()), Err).await;
        result(started, out, RunMeta::default(), None, |r| {
            let solid: Vec<String> = r
                .colors
                .iter()
                .filter(|c| c.finish == "solid")
                .map(|c| format!("{} {}", c.code, c.name))
                .collect();
            format!("{} colors. Solid: {}.", r.colors.len(), solid.join(", "))
        })
    }
}

/// Every job with its approaches by name; the matches by job, one a line; or one technique's doc and example.
pub fn technique_text(t: &emmet_core::technique::Techniques) -> String {
    if let Some(one) = &t.technique {
        let s = &one.summary;
        let from = if s.source == "project" {
            " · the project's own (techniques/)"
        } else {
            ""
        };
        return format!(
            "{}\n\nJob: {} · family: {} · scale: {} · style: {}{from}\n\nExample:\n{}\n\nParts: {}",
            one.doc,
            s.job,
            s.family,
            s.scale.join(", "),
            s.style.join(", "),
            one.snippet,
            one.parts.join(", ")
        );
    }
    if t.jobs.is_empty() {
        return "No technique matches. Try fewer words, or technique with no arguments for every job.".into();
    }
    if t.all {
        let n: usize = t.jobs.iter().map(|j| j.techniques.len()).sum();
        let mut out = format!(
            "{n} techniques for {} jobs. Ask with a job for its approaches side by side, or with words to search.\n",
            t.jobs.len()
        );
        for j in &t.jobs {
            let names: Vec<&str> = j.techniques.iter().map(|s| s.name.as_str()).collect();
            out.push_str(&format!("\n{} ({}): {}", j.job, names.len(), names.join(", ")));
        }
        return out;
    }
    let mut out = Vec::new();
    for j in &t.jobs {
        out.push(format!("{} ({}):", j.job, j.techniques.len()));
        for s in &j.techniques {
            let from = if s.source == "project" {
                ", the project's own"
            } else {
                ""
            };
            out.push(format!(
                "  {}: {} [{}; {}; {}{from}]",
                s.name,
                s.title,
                s.family,
                s.scale.join(", "),
                s.style.join(", ")
            ));
        }
    }
    out.join("\n")
}

/// The totals, the most used lines, and every line never made in its color (or never made at all).
fn bom_text(b: &emmet_core::bom::Bom) -> String {
    use emmet_core::parts_data::Status;
    let top: Vec<String> = b
        .lines
        .iter()
        .take(8)
        .map(|l| format!("{} × {} {}", l.qty, l.color_name, l.name))
        .collect();
    let more = if b.lines.len() > top.len() { ", …" } else { "" };
    let mut s = format!(
        "{} pieces: {} parts in {} part × color lines. Most used: {}{more}.",
        b.totals.pieces,
        b.totals.parts,
        b.totals.lines,
        top.join(", ")
    );
    if b.parts_data.is_none() {
        s.push_str(" Availability is unknown: the parts data pack isn't installed.");
        return s;
    }
    let never: Vec<String> = b
        .lines
        .iter()
        .filter_map(|l| match l.availability.status {
            Status::ColorUnavailable => Some(format!("{} ({}) in {}", l.part, l.name, l.color_name)),
            Status::PartUnavailable => Some(format!("{} ({}), in any color", l.part, l.name)),
            _ => None,
        })
        .collect();
    if never.is_empty() {
        s.push_str(" Every line with known availability was made in its color.");
    } else {
        s.push_str(&format!(" Never made: {}.", never.join("; ")));
    }
    let unknown = b
        .lines
        .iter()
        .filter(|l| l.availability.status == Status::Unknown)
        .count();
    if unknown > 0 {
        s.push_str(&format!(" {unknown} lines have unknown availability."));
    }
    s.push_str(&format!(" {}.", emmet_core::parts_data::CREDIT));
    s
}

/// The v1 summary, like a compiler's error list: the totals by severity and rule, then the first findings, errors
/// first and in source order, each `F-0001 error floating model.py:41 at (3, 4, 2): message Hint.`, and what to do
/// next.
fn validate_text(c: &Checked) -> String {
    let mut text = findings_text(c);
    if let Some(s) = &c.start {
        text.push('\n');
        text.push_str(&s.line());
    }
    for n in &c.notes {
        text.push('\n');
        text.push_str(n);
    }
    text
}

fn findings_text(c: &Checked) -> String {
    let allowed = match c.allowed.len() {
        0 => String::new(),
        1 => " (1 allowed)".into(),
        n => format!(" ({n} allowed)"),
    };
    if c.total == 0 {
        if !c.only.is_empty() {
            return format!(
                "No {} findings{allowed}. Only those rules were checked: validate with no rules to check them all.",
                c.only.join(", ")
            );
        }
        return format!("No findings{allowed}: the model is clean.");
    }
    let n = |k: usize, one: &str, many: &str| format!("{k} {}", if k == 1 { one } else { many });
    let mut head = Vec::new();
    if c.errors > 0 {
        head.push(n(c.errors, "error", "errors"));
    }
    if c.warnings > 0 {
        head.push(n(c.warnings, "warning", "warnings"));
    }
    let infos = c.total - c.errors - c.warnings;
    if infos > 0 {
        head.push(n(infos, "note", "notes"));
    }
    let counts: Vec<String> = c.counts_by_rule.iter().map(|(r, n)| format!("{n} {r}")).collect();
    let mut lines = vec![format!("{}{allowed}: {}.", head.join(", "), counts.join(", "))];
    for f in c.findings.iter().take(SUMMARY_FINDINGS) {
        let severity = serde_json::to_value(f.severity)
            .ok()
            .and_then(|s| s.as_str().map(String::from))
            .unwrap_or_default();
        let at = f
            .source
            .first()
            .map_or(String::new(), |s| format!(" {}:{}", s.file, s.line));
        let n = |v: f64| emmet_core::ldraw::num(v);
        lines.push(format!(
            "{} {severity} {}{at} at ({}, {}, {}): {} {}",
            f.id,
            f.rule.name(),
            n(f.at[0]),
            n(f.at[1]),
            n(f.at[2]),
            f.message,
            f.hint
        ));
    }
    let more = if c.total > SUMMARY_FINDINGS {
        format!(
            "…and {} more; the full list is in build/validation.json.",
            c.total - SUMMARY_FINDINGS
        )
    } else {
        "The full list is in build/validation.json.".into()
    };
    let next = if c.errors > 0 {
        " Fix the errors first, top down (one fix often clears the findings after it), then validate again."
    } else {
        " No errors: fix the warnings that matter for this build."
    };
    lines.push(format!("{more}{next}"));
    lines.join("\n")
}

/// `official_models`' summary: one line a model, then any notes.
pub fn officials_text(o: &emmet_core::official::Officials) -> String {
    let n = |v: f64| emmet_core::ldraw::num((v * 10.0).round() / 10.0);
    let mut lines: Vec<String> = o
        .models
        .iter()
        .enumerate()
        .map(|(i, m)| {
            let own = if m.own_parts > 0 {
                format!(", {} of its own parts", m.own_parts)
            } else {
                String::new()
            };
            format!(
                "{}. {} {}: {} ({}, {}), {}, {} parts{own}, {} x {} studs. id: {:?}. {}",
                i + 1,
                m.set,
                m.name,
                m.model,
                m.theme,
                m.year,
                m.kind,
                m.parts,
                n(m.width),
                n(m.length),
                m.id,
                m.credit
            )
        })
        .collect();
    if !o.models.is_empty() {
        let shown = o.models.iter().filter(|m| m.render.is_some()).count();
        let head = format!("The {} closest official models (of {}):", o.models.len(), o.catalog);
        lines.insert(0, head);
        if shown > 0 {
            let missing: Vec<String> = o
                .models
                .iter()
                .enumerate()
                .filter(|(_, m)| m.render.is_none())
                .map(|(i, _)| (i + 1).to_string())
                .collect();
            let without = if missing.is_empty() {
                String::new()
            } else {
                format!(" (none for {})", missing.join(", "))
            };
            lines.push(format!("{shown} renders follow, in the same order{without}."));
        }
    }
    if let Some(pick) = &o.pick {
        lines.push(format!(
            "This project's pick: {pick:?}. Start from it unless it misses something the user asked for; another \
             build of the same prompt starts from another."
        ));
    }
    lines.extend(o.notes.iter().cloned());
    lines.join("\n")
}

/// `start_from`'s summary.
pub fn started_text(s: &emmet_core::official::Started) -> String {
    let mut out = format!(
        "model.py now builds {} {}'s {}: {} parts in {} steps, {} colors. Adapt it: change COLORS to recolor, delete or \
         move parts, add steps of your own; then run_model.",
        s.set,
        s.name,
        s.model,
        s.parts,
        s.steps,
        s.colors.len()
    );
    if !s.own_parts.is_empty() {
        out.push_str(&format!(" Its own parts, installed: {}.", s.own_parts.join(", ")));
    }
    if !s.kept.is_empty() {
        out.push_str(&format!(
            " Own parts already installed from another model with other shapes, kept: {}.",
            s.kept.join(", ")
        ));
    }
    if !s.unplaced.is_empty() {
        let list: Vec<String> = s
            .unplaced
            .iter()
            .map(|u| format!("{} x{} ({})", u.part, u.count, u.why))
            .collect();
        out.push_str(&format!(
            " Not placed, left as comments in model.py: {}.",
            list.join("; ")
        ));
    }
    if let Some(v) = s.saved_version {
        out.push_str(&format!(" The old model.py is version {v}."));
    }
    out.push_str(&format!(" Credit: {}", s.credit));
    out
}

fn with_project<T>(me: &EmmetMcp, f: impl FnOnce(&Project) -> Result<T>) -> (Result<T>, Option<String>) {
    match me.find_project() {
        Ok(p) => (f(&p), Some(p.root.display().to_string())),
        Err(e) => (Err(e), None),
    }
}

fn size(s: Option<emmet_core::index::Size>) -> String {
    s.map(|s| {
        let n = |v: f64| emmet_core::ldraw::num((v * 100.0).round() / 100.0);
        let plates = if n(s.z) == "1" { "plate" } else { "plates" };
        format!(": {} x {} studs, {} {plates}", n(s.x), n(s.y), n(s.z))
    })
    .unwrap_or_default()
}

impl EmmetMcp {
    /// A camera or selection question for the open app, about this project.
    async fn ask_viewer(&self, msg: impl FnOnce(String) -> emmet_bus::Message + Send + 'static) -> CallToolResult {
        let started = Instant::now();
        let (data, me) = (self.data.clone(), self.clone());
        let (out, root) = blocking(
            move || {
                with_project(&me, |p| {
                    let reply = emmet_bus::send(
                        &data,
                        msg(p.root.display().to_string()),
                        std::time::Duration::from_secs(5),
                    );
                    Ok(Viewing {
                        delivered: reply.delivered,
                        reason: reply.reason,
                        view: reply.camera.as_ref().and_then(|c| c["view"].as_str().map(String::from)),
                        selected: reply.selected,
                    })
                })
            },
            |e| (Err(e), None),
        )
        .await;
        result(started, out, RunMeta::default(), root, |v| {
            if !v.delivered {
                return format!("Emmet app not open ({}).", v.reason.as_deref().unwrap_or("no answer"));
            }
            let view = v.view.as_deref().unwrap_or("unknown");
            match v.selected.len() {
                0 => format!("The viewer shows the {view} view. Nothing is selected."),
                n => format!(
                    "The viewer shows the {view} view. Selected ({n}): {}.",
                    v.selected.join(", ")
                ),
            }
        })
    }

    /// The session's pending redirect notes, taken from the app over the bus (D-33). None without `--session`, or
    /// when the app doesn't answer.
    fn take_notes(&self) -> Vec<emmet_core::envelope::UserNote> {
        let Some(session) = &self.session else {
            return vec![];
        };
        let reply = emmet_bus::send(
            &self.data,
            emmet_bus::Message::Notes {
                session: session.clone(),
            },
            std::time::Duration::from_secs(5),
        );
        reply
            .answer
            .filter(|_| reply.delivered)
            .and_then(|a| serde_json::from_value(a).ok())
            .unwrap_or_default()
    }
}

/// Puts the user's notes at the front of a tool result: in the envelope's `user_notes`, and as a first text line.
fn attach_notes(result: &mut CallToolResult, notes: Vec<emmet_core::envelope::UserNote>) {
    if notes.is_empty() {
        return;
    }
    let said: Vec<String> = notes.iter().map(|n| format!("\"{}\"", n.text)).collect();
    result.content.insert(
        0,
        ContentBlock::text(format!(
            "The user just said: {}. This overrides your current plan: acknowledge it in one line, then change course.",
            said.join(" and then ")
        )),
    );
    let value = serde_json::to_value(notes).expect("notes serialize");
    match result.structured_content.as_mut().and_then(Value::as_object_mut) {
        Some(env) => {
            env.insert("user_notes".into(), value);
        }
        None => result.structured_content = Some(serde_json::json!({ "user_notes": value })),
    }
}

#[tool_handler(router = self.tool_router)]
impl ServerHandler for EmmetMcp {
    /// The router's call, plus the session's notes (the macro writes the rest of the handler).
    async fn call_tool(
        &self,
        request: CallToolRequestParams,
        context: RequestContext<RoleServer>,
    ) -> std::result::Result<CallToolResponse, ErrorData> {
        let tcc = rmcp::handler::server::tool::ToolCallContext::new(self, request, context);
        let mut response = self.tool_router.call(tcc).await?;
        if self.session.is_some()
            && let CallToolResponse::Complete(result) = &mut response
        {
            let me = self.clone();
            let notes = tokio::task::spawn_blocking(move || me.take_notes())
                .await
                .unwrap_or_default();
            attach_notes(result, notes);
        }
        Ok(response)
    }

    fn get_info(&self) -> ServerConfig {
        let mut info = ServerConfig::new(ServerCapabilities::builder().enable_tools().build());
        info.server_info = Implementation::new("emmet", emmet_core::version());
        info.instructions = Some(
            "Emmet builds brick models from real LDraw parts. Edit model.py, call run_model, then validate, and fix \
             what they report. Find parts with search_parts and check one with part_info. Look at the result with \
             render. Units: x right and y back in studs, z up in plates."
                .into(),
        );
        info
    }
}

/// Serves MCP on stdin and stdout until the client closes them. `session` (the app's chat) turns on redirect notes.
pub fn serve(data: DataDir, project: Option<PathBuf>, session: Option<String>) -> Result<()> {
    let rt = tokio::runtime::Builder::new_current_thread()
        .enable_all()
        .build()
        .map_err(|e| Error::internal(format!("starting the MCP runtime: {e}")))?;
    rt.block_on(async move {
        let service = EmmetMcp::new(data, project, session)
            .serve(rmcp::transport::stdio())
            .await
            .map_err(|e| Error::internal(format!("starting the MCP server: {e}")))?;
        service
            .waiting()
            .await
            .map_err(|e| Error::internal(format!("the MCP server stopped: {e}")))?;
        Ok(())
    })
}

/// One tool's contract, as written to docs/spec/mcp/<tool>.schema.json.
#[derive(Serialize)]
struct ToolSchema {
    name: String,
    description: String,
    input: Value,
    output: Value,
}

/// Writes each tool's input and output schema to `dir`, from the same router the server serves. Returns the count.
pub fn write_schemas(dir: &Path) -> Result<usize> {
    let server = EmmetMcp::new(DataDir::at(dir), None, None);
    let tools = server.tool_router.list_all();
    std::fs::create_dir_all(dir).map_err(|e| Error::io(dir, e))?;
    for t in &tools {
        let schema = ToolSchema {
            name: t.name.to_string(),
            description: t.description.as_deref().unwrap_or("").to_string(),
            input: Value::Object(Arc::unwrap_or_clone(t.input_schema.clone())),
            output: t
                .output_schema
                .clone()
                .map(|s| Value::Object(Arc::unwrap_or_clone(s)))
                .unwrap_or(Value::Null),
        };
        let text = serde_json::to_string_pretty(&schema).expect("schema serializes") + "\n";
        emmet_core::fsx::write_atomic(&dir.join(format!("{}.schema.json", t.name)), text.as_bytes())?;
    }
    Ok(tools.len())
}
