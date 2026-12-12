// SPDX-License-Identifier: AGPL-3.0-or-later
//! The `emmet` CLI (plan section 09). Every command calls one `emmet_core` operation; this file parses arguments and
//! prints the result, as the JSON envelope with `--json` or as text.

mod eval;
mod eval_photo;
mod eval_variety;
mod guide;
mod host;
mod mcp;
mod render;

use std::path::PathBuf;
use std::process::ExitCode;
use std::time::Instant;

use clap::{CommandFactory, Parser, Subcommand};
use emmet_core::data::DataDir;
use emmet_core::envelope::{Envelope, Error, Meta, Result};
use emmet_core::project::{Project, Template};
use emmet_core::{library, ops};
use serde::Serialize;

#[derive(Parser)]
#[command(
    name = "emmet",
    about = "Emmet: brick models from real LDraw parts",
    disable_version_flag = true
)]
struct Cli {
    /// Print the version.
    #[arg(short = 'V', long)]
    version: bool,
    /// Print the result as the JSON envelope (plan section 09).
    #[arg(long, global = true)]
    json: bool,
    /// The project (default: the nearest folder with an emmet.toml, from the current directory up).
    #[arg(long, global = true, value_name = "DIR")]
    project: Option<PathBuf>,
    /// The app data folder: library, parts index, Python (default: EMMET_DATA_DIR, else .dev-data/ in a debug build,
    /// else the platform's).
    #[arg(long, global = true, value_name = "DIR")]
    data_dir: Option<PathBuf>,
    #[command(subcommand)]
    command: Option<Command>,
}

#[derive(Subcommand)]
enum Command {
    /// Create a project: emmet.toml, model.py, params.json, CARD.md, AGENTS.md and CLAUDE.md, .gitignore, and a
    /// trust marker.
    New {
        dir: PathBuf,
        #[arg(long, value_enum, default_value_t = TemplateArg::Cottage)]
        template: TemplateArg,
        /// Make the project from an existing LDraw model (.ldr or .mpd): the file is copied in, and model.py brings
        /// it in with import_ldraw, so the agent can make it parametric.
        #[arg(long, value_name = "FILE", conflicts_with = "template")]
        import: Option<PathBuf>,
    },
    /// Run the model and write build/model.mpd, placements.json, and manifest.json.
    Run {
        /// Parameter values for this run only, on top of params.json.
        #[arg(long = "params", value_name = "K=V", num_args = 1..)]
        params: Vec<String>,
        /// Stop the run (and its Python) when stdin closes. The app's run queue cancels a run it no longer needs this
        /// way.
        #[arg(long, hide = true)]
        cancel_on_eof: bool,
    },
    /// Check the model for collisions, floating parts, and unknown or obsolete parts, and write build/validation.json.
    /// Runs the model first if build/ is out of date.
    Check {
        /// Exit 1 when there's an error-severity finding.
        #[arg(long)]
        strict: bool,
        /// Only these rules (repeatable): collision, floating, disconnected_submodel, step_order, step_size,
        /// weak_connection, off_grid, part_unavailable, color_unavailable, unknown_part, obsolete_part, alias_part,
        /// figure_clearance.
        #[arg(long = "rule", value_name = "RULE")]
        rules: Vec<String>,
        /// Check the model run with these values, on top of params.json (which isn't changed).
        #[arg(long = "params", value_name = "K=V", num_args = 1..)]
        params: Vec<String>,
    },
    /// The parts list (part × color × quantity), written to build/bom.json. Runs the model first if build/ is out of
    /// date.
    Bom {
        /// json (the default), csv, rebrickable (Rebrickable's parts-list import), or bricklink-xml (a BrickLink
        /// wanted list).
        #[arg(long, value_enum, default_value_t = BomFormat::Json)]
        format: BomFormat,
        /// Color names as LDraw, Rebrickable, or BrickLink spell them (default: the app's setting, else ldraw).
        #[arg(long, value_enum)]
        color_names: Option<ColorNamesArg>,
    },
    /// Render the model to a PNG through the running app, or the app's hidden render mode when it isn't open. Runs
    /// the model first if build/ is out of date.
    Render {
        #[arg(long, default_value = "iso", value_parser = clap::builder::PossibleValuesParser::new(render::VIEWS))]
        view: String,
        #[arg(long, default_value_t = 1024)]
        size: u32,
        /// Emmet ids to highlight, comma-separated.
        #[arg(long, value_delimiter = ',')]
        highlight: Vec<String>,
        /// Where to write the PNG (default: build/renders/<view>.png).
        #[arg(long, value_name = "FILE")]
        out: Option<PathBuf>,
    },
    /// Show the model's parameters and values, or set values in params.json.
    Params {
        /// Set a value (repeatable). A value equal to the default is dropped from params.json.
        #[arg(long = "set", value_name = "K=V", num_args = 1..)]
        set: Vec<String>,
        /// Write a parameter's current value into model.py as its default, and drop it from params.json.
        #[arg(long = "write-default", value_name = "K", conflicts_with = "set")]
        write_default: Option<String>,
    },
    /// Trust the project on this machine, so its model.py may run.
    Trust,
    /// Check the library, the parts index, and Python; --fix sets up what it can.
    Doctor {
        #[arg(long)]
        fix: bool,
    },
    /// Search parts by words and dimensions ("brick 2x4", "slope 45 2 x 2").
    Search {
        #[arg(required = true, num_args = 1..)]
        query: Vec<String>,
        #[arg(long)]
        category: Option<String>,
        #[arg(long, default_value_t = 10)]
        limit: usize,
    },
    /// Show one part: name, size in studs and plates, flags.
    Part { id: String },
    /// List colors (--part: only the colors that part was made in, by the parts data pack).
    Colors {
        #[arg(long)]
        part: Option<String>,
    },
    /// Saved versions (history/): save one, list them, restore one (the current state is saved first), or open one
    /// as a new project.
    Version {
        #[command(subcommand)]
        action: VersionAction,
    },
    /// Manage the LDraw library.
    Library {
        #[command(subcommand)]
        action: LibraryAction,
    },
    /// Print the doctrine: how an agent builds with Emmet (the same text as the MCP `rules` tool).
    Rules,
    /// Print the emmet_dsl vocabulary for model.py (the same text as the MCP `api` tool).
    Api,
    /// The build steps: each step's title, parts box, and sub-assemblies (runs the model first if needed).
    Steps,
    /// Export the model: a flat LDraw .ldr, an .mpd with its submodels, an LPub3D-ready .mpd, or building
    /// instructions as a PDF (drawn by the app's render mode).
    Export {
        #[arg(long, value_enum)]
        format: ExportFormat,
        /// The PDF's paper: a4 or letter (default: from the locale, letter where it's the usual paper: the US, Canada, Mexico, and a few more; else a4).
        #[arg(long, value_enum)]
        paper: Option<PaperArg>,
        /// Where to write it; by default build/export/.
        #[arg(long)]
        out: Option<PathBuf>,
    },
    /// Official LEGO models from LDraw's Official Model Repository: find the closest to a subject, or start the
    /// project from one (the same as the MCP `official_models` and `start_from` tools).
    Official {
        #[command(subcommand)]
        action: OfficialAction,
    },
    /// Current sets (the same as the MCP `set_parts` tool, E11): the parts current vehicle sets of a subject use.
    Sets {
        #[command(subcommand)]
        action: SetsAction,
    },
    /// The technique library (the same as the MCP `technique` tool): every job and its approaches; the matches for
    /// words, a job, a family, a scale, or a style, grouped by job; or one technique's doc, example, and parts.
    Technique {
        name: Option<String>,
        /// Words to find in a technique's name, job, family, style, or doc.
        #[arg(long)]
        words: Option<String>,
        /// Every approach to one job: roof, wall, road, track, …
        #[arg(long)]
        job: Option<String>,
        /// One family of methods: tiles, studs out, curved slopes, hinges, …
        #[arg(long)]
        family: Option<String>,
        /// figure, micro, midi, or large.
        #[arg(long)]
        scale: Option<String>,
        /// town, modern, medieval, fantasy, pirate, space, video game, sculpture, or classic.
        #[arg(long)]
        style: Option<String>,
        /// The plain order (best match first, otherwise by name), not the project seed's (a build from a photo or a
        /// described look).
        #[arg(long)]
        closest: bool,
    },
    /// The build guide for a scale, style, or subject (the same text as the MCP `guide` tool); with no name, the
    /// guides for the project's build settings.
    Guide { name: Option<String> },
    /// Run the stdio MCP server.
    Mcp {
        /// The app's chat session (set only by the app): every tool result carries the user's redirect notes.
        #[arg(long)]
        session: Option<String>,
        /// Write each tool's input and output schema to DIR and exit.
        #[arg(long, value_name = "DIR", hide = true)]
        write_schemas: Option<PathBuf>,
    },
    /// Live eval (plan section 16.1): one run of a ladder rung through a real agent CLI, on the eval API keys (D-37),
    /// scored and written to docs/evals/. It says what it bills and asks first (D-38). A dev tool.
    #[command(hide = !cfg!(debug_assertions))]
    Eval {
        #[arg(long, default_value = "1")]
        rung: String,
        /// The agent to run (not needed with --compare).
        #[arg(long, value_enum, required_unless_present = "compare")]
        agent: Option<AgentArg>,
        /// For the fake agents (CI): no keychain, no question before it starts.
        #[arg(long)]
        dry_run: bool,
        /// Don't ask before a live run.
        #[arg(long)]
        yes: bool,
        /// Where the report and its render go (default: docs/evals/).
        #[arg(long, value_name = "DIR")]
        out: Option<PathBuf>,
        /// Where to make the run's project (default: a new temp folder).
        #[arg(long, value_name = "DIR")]
        work: Option<PathBuf>,
        /// The photo or expert rung's subject (data/ladder/photo/ or data/ladder/expert/, subjects.toml).
        #[arg(long)]
        subject: Option<String>,
        /// The photo, expert, technique, and variety rungs: score this hand session's project instead of running one (it
        /// sends nothing to an agent).
        #[arg(long, value_name = "PROJECT")]
        score: Option<PathBuf>,
        /// The photo and expert rungs: Barry's scores, 0 to 2 each: proportions, recognizability, and buildability
        /// ("2,1,2"), and for the expert rung expert style ("2,1,2,0").
        #[arg(long, value_name = "P,R,B[,E]", value_parser = eval_photo::parse_rubric)]
        rubric: Option<eval_photo::Rubric>,
        /// The variety prompts (V1 to V3): set these builds' projects side by side and score how alike they are,
        /// instead of running one (it sends nothing to an agent). Once per build.
        #[arg(long, value_name = "PROJECT")]
        compare: Vec<PathBuf>,
    },
    /// The app-internal `emmet_host` MCP server for a chat session: approve and ask_user, over the bus.
    #[command(hide = true)]
    McpHost {
        #[arg(long)]
        session: String,
    },
    /// The parts data pack (plan section 12): build one from a Rebrickable catalog, install one, or roll back. For
    /// scripts/build-parts-data, dev, and tests.
    #[command(hide = true)]
    PartsData {
        #[command(subcommand)]
        action: PartsDataAction,
    },
}

#[derive(Subcommand)]
enum PartsDataAction {
    /// Build a pack from the catalog's .csv files: the SQLite file and parts-data.json in --out.
    Build {
        catalog: PathBuf,
        #[arg(long, value_name = "DIR")]
        out: PathBuf,
        /// The previous pack's parts-data.json: row counts must be within 10 % of it.
        #[arg(long, value_name = "FILE")]
        previous: Option<PathBuf>,
        /// ldraw-mini (tests/fixtures/ldraw-mini): every real part in its PARTS.txt must map.
        #[arg(long, value_name = "DIR")]
        ldraw_mini: Option<PathBuf>,
        /// The pack's date and version, YYYY-MM-DD (default: today, UTC).
        #[arg(long)]
        date: Option<String>,
        /// A PKCS#8 Ed25519 private key (DER) to sign parts-data.json with.
        #[arg(long, value_name = "FILE")]
        key: Option<PathBuf>,
    },
    /// Install a signed pack (a folder with parts-data.json, its .sig, and the SQLite file) after checking it.
    Install { dir: PathBuf },
    /// Go back to the pack installed before the current one.
    Rollback,
    /// The installed pack (after installing the bundled one when it's newer), or null.
    Status,
    /// The parts each guide's family of current sets uses most, by job (E2): writes `data/palettes.json`.
    Palette {
        #[arg(long, value_name = "FILE")]
        out: PathBuf,
        /// Parts a job.
        #[arg(long, default_value_t = 8)]
        per_job: usize,
    },
}

#[derive(Clone, Copy, clap::ValueEnum)]
enum AgentArg {
    Claude,
    Codex,
}

#[derive(Clone, Copy, PartialEq, clap::ValueEnum)]
enum ExportFormat {
    Ldr,
    Mpd,
    Lpub3d,
    /// Building instructions: a cover, the steps, and the parts list.
    Pdf,
}

#[derive(Clone, Copy, PartialEq, clap::ValueEnum)]
enum PaperArg {
    A4,
    Letter,
}

#[derive(Clone, Copy, PartialEq, clap::ValueEnum)]
enum BomFormat {
    Json,
    Csv,
    /// Rebrickable's parts-list import CSV.
    Rebrickable,
    /// A BrickLink wanted list.
    BricklinkXml,
}

#[derive(Clone, Copy, clap::ValueEnum)]
enum ColorNamesArg {
    Ldraw,
    Rebrickable,
    Bricklink,
}

impl From<ColorNamesArg> for emmet_core::bom::ColorNames {
    fn from(a: ColorNamesArg) -> Self {
        match a {
            ColorNamesArg::Ldraw => Self::Ldraw,
            ColorNamesArg::Rebrickable => Self::Rebrickable,
            ColorNamesArg::Bricklink => Self::Bricklink,
        }
    }
}

#[derive(Clone, Copy, clap::ValueEnum)]
enum TemplateArg {
    Cottage,
    Empty,
}

#[derive(Subcommand)]
enum VersionAction {
    /// Save the sources as a new version.
    Save {
        name: String,
        #[arg(long)]
        note: Option<String>,
    },
    /// The versions, newest first.
    List,
    /// Put version N's sources back, after saving the current state as a version.
    Restore { n: u32 },
    /// Copy version N out to a new project in DIR (missing or empty).
    Open { n: u32, dir: PathBuf },
}

#[derive(Subcommand)]
enum OfficialAction {
    /// The official models closest to a subject, newest first among close matches.
    Search {
        /// What the subject is, like "police car".
        words: Vec<String>,
        /// vehicle, building, or other.
        #[arg(long)]
        kind: Option<String>,
        /// The width to aim for, in studs.
        #[arg(long)]
        width: Option<f64>,
        /// The length to aim for, in studs.
        #[arg(long)]
        length: Option<f64>,
        /// How many models (1 to 10).
        #[arg(long, default_value_t = 5)]
        limit: usize,
        /// Include models with parts neither the library nor their file has.
        #[arg(long)]
        all: bool,
        /// Fetch each model's OMR render into the data folder.
        #[arg(long)]
        renders: bool,
        /// The closest models with no seed order and no pick (a build from a photo or a described look).
        #[arg(long)]
        closest: bool,
    },
    /// Start the project from an official model: model.py becomes its parts, the old one saved as a version.
    Start {
        /// An id `emmet official search` gave, like "4436-1/4436 - Car.ldr".
        model: String,
    },
}

#[derive(Subcommand)]
enum SetsAction {
    /// The parts current vehicle sets of a subject use, grouped by job, with how many sets use each.
    Parts {
        /// Words from the sets' names or themes, like "pickup truck".
        words: Vec<String>,
        /// Only one family's sets: city, creator, friends, or modular.
        #[arg(long)]
        family: Option<String>,
        /// The first year counted (2015 or later).
        #[arg(long, default_value_t = emmet_core::current_sets::DEFAULT_SINCE)]
        since: i64,
        /// Parts a group (1 to 20).
        #[arg(long, default_value_t = emmet_core::current_sets::DEFAULT_LIMIT)]
        limit: usize,
    },
}

#[derive(Subcommand)]
enum LibraryAction {
    /// Show what's installed and what this Emmet pins.
    Status,
    /// Download and install the pinned library, then build the parts index.
    Install {
        /// Install from a complete.zip on disk instead of downloading.
        #[arg(long, value_name = "FILE")]
        zip: Option<PathBuf>,
        /// Download from this URL instead of the pinned one (with --sha256 and --release).
        #[arg(long, hide = true)]
        url: Option<String>,
        #[arg(long, hide = true)]
        sha256: Option<String>,
        #[arg(long, hide = true)]
        release: Option<String>,
    },
    /// Check every installed file against its checksum.
    Verify {
        /// Rebuild the parts index too.
        #[arg(long)]
        reindex: bool,
    },
}

/// What a command produced, and the facts its envelope's meta reports. `finish` renders it as JSON or text.
struct Output<T> {
    result: Result<T>,
    project: Option<String>,
    inputs_hash: Option<String>,
    generation: Option<u64>,
}

impl<T> From<Result<T>> for Output<T> {
    fn from(result: Result<T>) -> Self {
        Self {
            result,
            project: None,
            inputs_hash: None,
            generation: None,
        }
    }
}

fn main() -> ExitCode {
    let started = Instant::now();
    // A panic is a bug in Emmet, but a --json caller still gets an envelope it can read, not a stack trace.
    if std::env::args().any(|a| a == "--json") {
        std::panic::set_hook(Box::new(|info| {
            let env = Envelope::<()>::from_result(
                Err(Error::internal(format!("emmet crashed: {info}"))),
                vec![],
                Meta {
                    emmet: emmet_core::version().into(),
                    ..Default::default()
                },
            );
            println!("{}", serde_json::to_string(&env).expect("envelope serializes"));
            std::process::exit(3);
        }));
    }
    let cli = Cli::parse();
    if cli.version {
        return finish(
            &cli,
            started,
            Output::from(Ok(serde_json::json!({ "version": emmet_core::version() }))),
            |_| format!("emmet {}", emmet_core::version()),
        );
    }
    let Some(command) = &cli.command else {
        Cli::command().print_help().ok();
        return ExitCode::from(2);
    };
    let data = DataDir::resolve(cli.data_dir.as_deref());
    match command {
        Command::New { dir, template, import } => {
            let template = match (template, import) {
                (_, Some(file)) => Template::Import(file.clone()),
                (TemplateArg::Cottage, None) => Template::Cottage,
                (TemplateArg::Empty, None) => Template::empty(),
            };
            let out = data.and_then(|d| ops::new_project(&d, dir, template));
            let project = out.as_ref().ok().map(|c| c.project.clone());
            let mut out = Output::from(out);
            out.project = project;
            finish(&cli, started, out, |c| {
                format!(
                    "Created {} in {}. Next: emmet run --project {}",
                    c.name,
                    c.project,
                    dir.display()
                )
            })
        }
        Command::Run { params, cancel_on_eof } => {
            let mut meta = emmet_core::run::RunMeta::default();
            let mut root = None;
            let cancel = std::sync::Arc::new(std::sync::atomic::AtomicBool::new(false));
            if *cancel_on_eof {
                let flag = cancel.clone();
                std::thread::spawn(move || {
                    let _ = std::io::copy(&mut std::io::stdin(), &mut std::io::sink());
                    flag.store(true, std::sync::atomic::Ordering::SeqCst);
                });
            }
            let out = data.and_then(|d| {
                let overrides = key_values(params)?;
                let project = Project::find(cli.project.as_deref())?;
                root = Some(project.root.display().to_string());
                let (result, m) = ops::run_model_until(&d, &project, &overrides, &cancel);
                meta = m;
                result
            });
            let out = Output {
                result: out,
                project: root,
                inputs_hash: meta.inputs_hash,
                generation: meta.generation,
            };
            finish(&cli, started, out, |r| {
                format!(
                    "Built {} parts in {} steps ({:.2} s) → build/model.mpd",
                    r.parts,
                    r.steps,
                    r.ms as f64 / 1000.0
                )
            })
        }
        Command::Check { strict, rules, params } => {
            let mut root = None;
            let mut meta = (None, None);
            let out = data.and_then(|d| {
                let rules = rules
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
                let project = Project::find(cli.project.as_deref())?;
                root = Some(project.root.display().to_string());
                let v = ops::check_with(&d, &project, &rules, &key_values(params)?)?;
                meta = (v.inputs_hash.clone(), None);
                Ok(v)
            });
            let errors = out.as_ref().map_or(0, |v| v.errors());
            let out = Output {
                result: out,
                project: root,
                inputs_hash: meta.0,
                generation: meta.1,
            };
            let code = finish(&cli, started, out, check_text);
            // Findings aren't errors; --strict makes error-severity findings exit 1 (plan section 09).
            if code == ExitCode::SUCCESS && *strict && errors > 0 {
                ExitCode::from(1)
            } else {
                code
            }
        }
        Command::Bom { format, color_names } => {
            let mut root = None;
            let out = data.and_then(|d| {
                let project = Project::find(cli.project.as_deref())?;
                root = Some(project.root.display().to_string());
                let names = color_names.map_or_else(|| emmet_core::bom::ColorNames::preferred(&d), Into::into);
                let bom = ops::bom(&d, &project, names)?;
                let export = match format {
                    BomFormat::Json => None,
                    BomFormat::Csv => Some((emmet_core::bom::csv(&bom), vec![])),
                    BomFormat::Rebrickable => Some(emmet_core::bom::rebrickable_csv(&bom)?),
                    BomFormat::BricklinkXml => Some(emmet_core::bom::bricklink_xml(&bom)?),
                };
                Ok((bom, export))
            });
            let warnings = out
                .as_ref()
                .ok()
                .and_then(|(_, e)| e.as_ref().map(|(_, w)| w.clone()))
                .unwrap_or_default();
            let mut output = Output::from(out.as_ref().map(|(b, _)| b.clone()).map_err(Clone::clone));
            output.project = root;
            let export = out.ok().and_then(|(_, e)| e.map(|(text, _)| text));
            finish_with(&cli, started, output, warnings, |b| {
                if let Some(text) = export {
                    return text.trim_end().to_string();
                }
                let mut lines: Vec<String> = b
                    .lines
                    .iter()
                    .map(|l| {
                        let made = match l.availability.status {
                            emmet_core::parts_data::Status::ColorUnavailable => "  (not made in this color)",
                            emmet_core::parts_data::Status::PartUnavailable => "  (not made)",
                            _ => "",
                        };
                        format!("{:>4} × {:<10} {:<24} {}{made}", l.qty, l.part, l.color_name, l.name)
                    })
                    .collect();
                lines.push(format!(
                    "{} pieces: {} parts in {} part × color lines → build/bom.json",
                    b.totals.pieces, b.totals.parts, b.totals.lines
                ));
                if b.parts_data.is_some() {
                    lines.push(emmet_core::parts_data::CREDIT.to_string());
                }
                lines.join("\n")
            })
        }
        Command::Render {
            view,
            size,
            highlight,
            out,
        } => {
            let mut root = None;
            let result = data.and_then(|d| {
                let project = Project::find(cli.project.as_deref())?;
                root = Some(project.root.display().to_string());
                let png = render::render(&d, &project, view, *size, highlight)?;
                let path = match out {
                    Some(p) => std::path::absolute(p).unwrap_or_else(|_| p.clone()),
                    None => render::default_out(&project, view)?,
                };
                render::write_png(&path, &png)?;
                let mut info = png.info;
                info.path = Some(path.display().to_string());
                Ok(info)
            });
            let mut out = Output::from(result);
            out.project = root;
            finish(&cli, started, out, |r| {
                format!(
                    "Rendered the {} view at {} px ({}) → {}",
                    r.view,
                    r.size,
                    if r.via == "app" {
                        "in the open app"
                    } else {
                        "in render mode"
                    },
                    r.path.as_deref().unwrap_or("")
                )
            })
        }
        Command::Params { set, write_default } => {
            let mut root = None;
            let out = data.and_then(|d| {
                let values = key_values(set)?;
                let project = Project::find(cli.project.as_deref())?;
                root = Some(project.root.display().to_string());
                if let Some(name) = write_default {
                    ops::write_default(&d, &project, name)
                } else if values.is_empty() {
                    ops::get_params(&d, &project)
                } else {
                    ops::set_params(&d, &project, &values)
                }
            });
            let mut out = Output::from(out);
            out.project = root;
            finish(&cli, started, out, |p| {
                let mut lines = vec![format!("{} ({})", p.model, p.file)];
                for spec in &p.params {
                    let range = match (spec.min, spec.max) {
                        (Some(a), Some(b)) => format!(" [{}–{}]", emmet_core::ldraw::num(a), emmet_core::ldraw::num(b)),
                        _ => String::new(),
                    };
                    let mark = if p.changed.contains(&spec.name) {
                        " (changed)"
                    } else {
                        ""
                    };
                    lines.push(format!(
                        "  {} = {}{range}  {}{mark}",
                        spec.name, p.values[&spec.name], spec.help
                    ));
                }
                lines.join("\n")
            })
        }
        Command::Trust => {
            let out = data.and_then(|d| {
                let project = Project::find(cli.project.as_deref())?;
                ops::trust(&d, &project)
            });
            finish(&cli, started, out.into(), |t| {
                format!("Trusted {} on this machine.", t.project)
            })
        }
        Command::Doctor { fix } => {
            let out = data.map(|d| ops::doctor(&d, *fix));
            let ready = out.as_ref().is_ok_and(|d| d.ready);
            let code = finish(&cli, started, out.into(), |d| {
                d.checks
                    .iter()
                    .map(|c| {
                        let fix = c.fix.as_ref().map_or(String::new(), |f| format!("  → {f}"));
                        format!("{} {:<12} {}{fix}", if c.ok { "ok " } else { "!! " }, c.name, c.detail)
                    })
                    .collect::<Vec<_>>()
                    .join("\n")
            });
            // Exit 4 (environment) when something isn't ready; the envelope still carries every check.
            if code == ExitCode::SUCCESS && !ready {
                ExitCode::from(4)
            } else {
                code
            }
        }
        Command::Search { query, category, limit } => {
            let q = query.join(" ");
            let out = data.and_then(|d| ops::search_parts(&d, &q, category.as_deref(), *limit));
            finish(&cli, started, out.into(), |r| {
                if r.parts.is_empty() {
                    return format!("No parts match '{}'.", r.query);
                }
                r.parts
                    .iter()
                    .map(|p| format!("{:<10} {}{}{}", p.id, p.name, size_text(p.size), p.use_text()))
                    .collect::<Vec<_>>()
                    .join("\n")
            })
        }
        Command::Part { id } => {
            let out = data.and_then(|d| ops::part_info(&d, id));
            finish(&cli, started, out.into(), |p| {
                let mut s = format!(
                    "{}  {}\ncategory: {}{}",
                    p.part.id,
                    p.part.name,
                    p.part.category,
                    size_text(p.part.size)
                );
                if !p.part.flags.is_empty() {
                    s.push_str(&format!("\nflags: {}", p.part.flags.join(", ")));
                }
                if let Some(a) = &p.part.alias_of {
                    s.push_str(&format!("\nuse instead: {a}"));
                }
                if !p.holes.is_empty() {
                    s.push_str(&format!("\n{}", emmet_core::technic::holes_text(&p.holes)));
                }
                s
            })
        }
        Command::Colors { part } => {
            let out = data.and_then(|d| ops::list_colors(&d, part.as_deref()));
            finish(&cli, started, out.into(), |r| {
                r.colors
                    .iter()
                    .map(|c| format!("{:>5}  {}  {}", c.code, c.rgb, c.name))
                    .collect::<Vec<_>>()
                    .join("\n")
            })
        }
        Command::Library { action } => library_command(&cli, started, data, action),
        Command::Version { action } => version_command(&cli, started, data, action),
        Command::Rules => finish(&cli, started, Output::from(Ok(mcp::DOCTRINE)), |d| {
            d.trim_end().to_string()
        }),
        Command::Api => finish(&cli, started, Output::from(Ok(mcp::API)), |d| d.trim_end().to_string()),
        Command::Steps => {
            let mut root = None;
            let out = data.and_then(|d| {
                let project = Project::find(cli.project.as_deref())?;
                root = Some(project.root.display().to_string());
                emmet_core::steps::steps(&d, &project)
            });
            let mut out = Output::from(out);
            out.project = root;
            finish(&cli, started, out, steps_text)
        }
        Command::Export {
            format: ExportFormat::Pdf,
            paper,
            out,
        } => {
            let mut root = None;
            let out = data.and_then(|d| {
                let project = Project::find(cli.project.as_deref())?;
                root = Some(project.root.display().to_string());
                let paper = match paper {
                    Some(PaperArg::A4) => emmet_core::instructions::Paper::A4,
                    Some(PaperArg::Letter) => emmet_core::instructions::Paper::Letter,
                    None => emmet_core::instructions::Paper::for_locale(&locale()),
                };
                let jobs = emmet_core::instructions::project_jobs(&d, &project)?;
                let drawn = render::render_book(&d, &project, &jobs)?;
                let (written, _) = emmet_core::instructions::write(&d, &project, &jobs, &drawn, paper, out.as_deref())?;
                Ok(written)
            });
            let mut out = Output::from(out);
            out.project = root;
            finish(&cli, started, out, |w| {
                format!(
                    "Exported the instructions: {} pages on {} → {}",
                    w.pages, w.paper, w.path
                )
            })
        }
        Command::Export { format, paper: _, out } => {
            let mut root = None;
            let out = data.and_then(|d| {
                let project = Project::find(cli.project.as_deref())?;
                root = Some(project.root.display().to_string());
                let format = match format {
                    ExportFormat::Ldr => emmet_core::export::Format::Ldr,
                    ExportFormat::Mpd => emmet_core::export::Format::Mpd,
                    ExportFormat::Lpub3d | ExportFormat::Pdf => emmet_core::export::Format::Lpub3d,
                };
                emmet_core::export::export(&d, &project, format, out.as_deref())
            });
            let mut out = Output::from(out);
            out.project = root;
            finish(&cli, started, out, |e| {
                format!("Exported {} parts as {} → {}", e.parts, e.format, e.path)
            })
        }
        Command::Official { action } => match action {
            OfficialAction::Search {
                words,
                kind,
                width,
                length,
                limit,
                all,
                renders,
                closest,
            } => {
                // A project that can't be read is an error, not a quiet "no seed".
                let out = Project::find_if_any(cli.project.as_deref()).and_then(|p| {
                    let q = emmet_core::official::Query {
                        words: words.join(" "),
                        kind: kind.clone(),
                        width: *width,
                        length: *length,
                        limit: *limit,
                        runnable: !all,
                        seed: p.and_then(|p| p.config.seed).filter(|_| !closest),
                    };
                    emmet_core::official::find(&data?, &q, *renders)
                });
                finish(&cli, started, Output::from(out), mcp::officials_text)
            }
            OfficialAction::Start { model } => {
                let mut root = None;
                let out = data.and_then(|d| {
                    let mut project = Project::find(cli.project.as_deref())?;
                    root = Some(project.root.display().to_string());
                    emmet_core::official::start_from(&d, &mut project, model)
                });
                let mut out = Output::from(out);
                out.project = root;
                finish(&cli, started, out, mcp::started_text)
            }
        },
        Command::Sets {
            action:
                SetsAction::Parts {
                    words,
                    family,
                    since,
                    limit,
                },
        } => {
            let q = emmet_core::current_sets::Query {
                words: words.join(" "),
                family: family.clone(),
                since: *since,
                limit: *limit,
            };
            let out = data.and_then(|d| emmet_core::current_sets::set_parts(&d, &q));
            finish(&cli, started, Output::from(out), emmet_core::current_sets::text)
        }
        Command::Technique {
            name,
            words,
            job,
            family,
            scale,
            style,
            closest,
        } => {
            let query = emmet_core::technique::Query {
                name: name.clone(),
                words: words.clone(),
                job: job.clone(),
                family: family.clone(),
                scale: scale.clone(),
                style: style.clone(),
                closest: closest.then_some(true),
            };
            let out = Project::find_if_any(cli.project.as_deref())
                .and_then(|p| emmet_core::technique::techniques(&query, p.map(|p| p.root).as_deref()));
            finish(&cli, started, Output::from(out), mcp::technique_text)
        }
        Command::Guide { name } => finish(
            &cli,
            started,
            Output::from(guide::answer(name.as_deref(), cli.project.as_deref())),
            guide::text,
        ),
        Command::Eval {
            rung,
            agent,
            dry_run,
            yes,
            out,
            work,
            subject,
            score,
            rubric,
            compare,
        } => {
            if !compare.is_empty() {
                let result = data.and_then(|d| eval_variety::compare(&d, rung, compare, out.as_deref()));
                let pass = result.as_ref().is_ok_and(|c| c.pass);
                let code = finish(&cli, started, result.into(), eval_variety::text);
                return if code == ExitCode::SUCCESS && !pass {
                    ExitCode::from(1)
                } else {
                    code
                };
            }
            let agent_kind = match agent {
                Some(AgentArg::Codex) => emmet_agent::AgentKind::Codex,
                _ => emmet_agent::AgentKind::Claude,
            };
            let photo = if rung.eq_ignore_ascii_case("photo") || rung.eq_ignore_ascii_case("p") {
                Some(eval_photo::RungKind::Photo)
            } else if rung.eq_ignore_ascii_case("expert") || rung.eq_ignore_ascii_case("e") {
                Some(eval_photo::RungKind::Expert)
            } else {
                None
            };
            let opts = eval::Options {
                rung: rung.clone(),
                agent: agent_kind,
                dry_run: *dry_run,
                yes: *yes,
                out: out.clone(),
                work: work.clone(),
                score: score.clone(),
            };
            let result = data.and_then(|d| {
                if let Some(kind) = photo {
                    let subject = match subject.clone() {
                        Some(s) => s,
                        None => {
                            let ids: Vec<String> = eval_photo::subjects(kind)?.into_iter().map(|s| s.id).collect();
                            return Err(emmet_core::envelope::Error::new(
                                emmet_core::envelope::ErrorCode::ParamInvalid,
                                format!("The {rung} rung needs a subject."),
                                format!("Pass --subject: {}.", ids.join(", ")),
                            ));
                        }
                    };
                    eval_photo::eval(
                        &d,
                        &eval_photo::Options {
                            rung: kind,
                            agent: agent_kind,
                            subject,
                            dry_run: *dry_run,
                            score: score.clone(),
                            rubric: rubric.clone().map(|r| r.0),
                            out: out.clone(),
                            work: work.clone(),
                        },
                    )
                } else {
                    eval::eval(&d, &opts)
                }
            });
            let pass = result.as_ref().is_ok_and(|r| r.pass);
            let code = finish(&cli, started, result.into(), |r| {
                let mut lines = vec![format!(
                    "Rung {} on {}: {} ({} min {} s, {} turns)",
                    rung,
                    r.run.agent,
                    if r.pass { "pass" } else { "fail" },
                    r.run.seconds / 60,
                    r.run.seconds % 60,
                    r.run.turns
                )];
                for s in &r.scores {
                    lines.push(format!(
                        "  {} {}: {}",
                        if s.pass { "ok " } else { "!! " },
                        s.name,
                        s.detail
                    ));
                }
                lines.push(format!("Project: {}", r.project));
                lines.join("\n")
            });
            // A run that finished but failed its scores exits 1, like a check under --strict.
            if code == ExitCode::SUCCESS && !pass {
                ExitCode::from(1)
            } else {
                code
            }
        }
        Command::PartsData { action } => parts_data_command(&cli, started, data, action),
        Command::McpHost { session } => {
            let out = data.and_then(|d| {
                let project = Project::find(cli.project.as_deref())?;
                host::serve(d, project.root, session.clone())
            });
            match out {
                Ok(()) => ExitCode::SUCCESS,
                Err(e) => finish::<()>(&cli, started, Err(e).into(), |_| String::new()),
            }
        }
        Command::Mcp { session, write_schemas } => {
            if let Some(dir) = write_schemas {
                let out = mcp::write_schemas(dir);
                return finish(&cli, started, out.into(), |n| {
                    format!("Wrote {n} schemas to {}.", dir.display())
                });
            }
            let out = data.and_then(|d| mcp::serve(d, cli.project.clone(), session.clone()));
            match out {
                Ok(()) => ExitCode::SUCCESS,
                Err(e) => finish::<()>(&cli, started, Err(e).into(), |_| String::new()),
            }
        }
    }
}

fn version_command(cli: &Cli, started: Instant, data: Result<DataDir>, action: &VersionAction) -> ExitCode {
    use emmet_core::versions;
    let project = || Project::find(cli.project.as_deref());
    let line = |v: &versions::Version| {
        let parts = v.parts.map(|p| format!(" · {p} parts")).unwrap_or_default();
        let by = if v.auto { " · saved by Emmet" } else { "" };
        format!("{}. {}{parts}{by}", v.n, v.name)
    };
    match action {
        VersionAction::Save { name, note } => {
            let out = data.and_then(|d| versions::save(&d, &project()?, name, note.as_deref(), false, None));
            finish(cli, started, out.into(), |v| format!("Saved version {}", line(v)))
        }
        VersionAction::List => finish(cli, started, project().and_then(|p| versions::list(&p)).into(), |l| {
            if l.is_empty() {
                "No versions yet. Save one with emmet version save <name>.".into()
            } else {
                l.iter().map(line).collect::<Vec<_>>().join("\n")
            }
        }),
        VersionAction::Restore { n } => {
            let out = data.and_then(|d| versions::restore(&d, &project()?, *n));
            finish(cli, started, out.into(), |r| {
                format!(
                    "Restored version {}. The state before is version {}.",
                    line(&r.restored),
                    r.saved.n
                )
            })
        }
        VersionAction::Open { n, dir } => {
            let out = data.and_then(|d| {
                let p = versions::open_as_new(&d, &project()?, *n, dir)?;
                Ok(serde_json::json!({ "project": p.root.display().to_string(), "name": p.config.name }))
            });
            finish(cli, started, out.into(), |o| {
                format!("Opened version {n} as {}", o["project"].as_str().unwrap_or(""))
            })
        }
    }
}

fn library_command(cli: &Cli, started: Instant, data: Result<DataDir>, action: &LibraryAction) -> ExitCode {
    match action {
        LibraryAction::Status => {
            let out = data.map(|d| library::status(&d));
            finish(cli, started, out.into(), |s| match &s.installed {
                Some(i) => format!(
                    "LDraw library {} ({} files) in {}\nparts index: {}\nthis Emmet pins {}",
                    i.release,
                    i.files,
                    s.path,
                    s.indexed_parts.map_or("not built".into(), |n| format!("{n} parts")),
                    s.pinned
                ),
                None => format!(
                    "No LDraw library in {}. Run emmet library install (release {}).",
                    s.path, s.pinned
                ),
            })
        }
        LibraryAction::Install {
            zip,
            url,
            sha256,
            release,
        } => {
            let out = data.and_then(|d| {
                let sha = sha256.as_deref().unwrap_or(library::SHA256);
                let release = release.as_deref().unwrap_or(library::RELEASE);
                let source = match zip {
                    Some(z) => library::Source::Zip(z),
                    None => library::Source::Url(url.as_deref().unwrap_or(library::URL)),
                };
                let mut last = 0u64;
                let quiet = cli.json;
                let mut progress = |done: u64, total: Option<u64>| {
                    if quiet || done < last + 8_000_000 && Some(done) != total {
                        return;
                    }
                    last = done;
                    match total {
                        Some(t) => eprintln!(
                            "downloading the LDraw library: {:.0} of {:.0} MB",
                            done as f64 / 1e6,
                            t as f64 / 1e6
                        ),
                        None => eprintln!("downloading the LDraw library: {:.0} MB", done as f64 / 1e6),
                    }
                };
                library::install(&d, release, sha, source, &mut progress)
            });
            finish(cli, started, out.into(), |s| {
                let i = s.installed.as_ref();
                format!(
                    "Installed LDraw library {} ({} files) and indexed {} parts.",
                    i.map_or("?", |i| i.release.as_str()),
                    i.map_or(0, |i| i.files),
                    s.indexed_parts.unwrap_or(0)
                )
            })
        }
        LibraryAction::Verify { reindex } => {
            let out = data.and_then(|d| library::verify(&d, *reindex));
            finish(cli, started, out.into(), |v| {
                let mut s = format!("LDraw library {}: all {} files match.", v.release, v.files);
                if let Some(n) = v.reindexed_parts {
                    s.push_str(&format!(" Rebuilt the parts index: {n} parts."));
                }
                s
            })
        }
    }
}

fn parts_data_command(cli: &Cli, started: Instant, data: Result<DataDir>, action: &PartsDataAction) -> ExitCode {
    use emmet_core::parts_data;
    let text = |m: &parts_data::Manifest| {
        let rows: Vec<String> = m.rows.iter().map(|(t, n)| format!("{t} {n}")).collect();
        format!(
            "Parts data {} ({} bytes, sha256 {}): {}.",
            m.version,
            m.size,
            m.sha256,
            rows.join(", ")
        )
    };
    match action {
        PartsDataAction::Build {
            catalog,
            out,
            previous,
            ldraw_mini,
            date,
            key,
        } => {
            let result = (|| {
                let key = match key {
                    Some(k) => Some(std::fs::read(k).map_err(|e| Error::io(k, e))?),
                    None => None,
                };
                let opts = parts_data::BuildOptions {
                    date: date.clone(),
                    previous: previous.clone(),
                    ldraw_mini: ldraw_mini.clone(),
                    key,
                };
                parts_data::build(catalog, out, &opts)
            })();
            finish(cli, started, result.into(), |m| format!("Built {}", text(m)))
        }
        PartsDataAction::Install { dir } => {
            let out = data.and_then(|d| match parts_data::TRUSTED_KEY {
                Some(key) => parts_data::install(&d, dir, key),
                None => Err(emmet_core::envelope::Error::new(
                    emmet_core::envelope::ErrorCode::LibraryCorrupt,
                    "This build has no key to check a signed parts data pack with yet.",
                    "Packs come bundled with Emmet until signed updates arrive.",
                )),
            });
            finish(cli, started, out.into(), |m| format!("Installed {}", text(m)))
        }
        PartsDataAction::Rollback => {
            let out = data.and_then(|d| parts_data::rollback(&d));
            finish(cli, started, out.into(), |m| format!("Back to {}", text(m)))
        }
        PartsDataAction::Palette { out, per_job } => {
            let result = data.and_then(|d| {
                let index = emmet_core::index::Index::ensure(&d)?;
                let pack = parts_data::PartsData::open(&d)?.ok_or_else(|| {
                    Error::new(
                        emmet_core::envelope::ErrorCode::ParamInvalid,
                        "No parts data pack is installed.",
                        "Install one built with themes (scripts/build-parts-data), then run this again.",
                    )
                })?;
                let palettes = pack.palettes(&index, *per_job)?;
                let text = serde_json::to_string_pretty(&palettes).expect("palettes serialize") + "\n";
                emmet_core::fsx::write_atomic(out, text.as_bytes())?;
                Ok(palettes)
            });
            // A short or empty job (a small pack, a category Rebrickable renamed) is written, and said.
            let warnings: Vec<emmet_core::envelope::Warning> = result
                .as_ref()
                .map(|p| {
                    p.guides
                        .iter()
                        .flat_map(|g| g.jobs.iter().map(move |j| (g, j)))
                        .filter(|(_, j)| j.parts.len() < *per_job)
                        .map(|(g, j)| emmet_core::envelope::Warning {
                            code: "PALETTE_SHORT".into(),
                            message: format!(
                                "{}'s \"{}\" has {} of {} parts in the {} family",
                                g.guide,
                                j.job,
                                j.parts.len(),
                                per_job,
                                g.family
                            ),
                        })
                        .collect()
                })
                .unwrap_or_default();
            finish_with(cli, started, result.into(), warnings, |p| {
                format!("Wrote {} palettes from pack {}", p.guides.len(), p.pack)
            })
        }
        PartsDataAction::Status => {
            let out = data.and_then(|d| Ok(parts_data::PartsData::open(&d)?.map(|p| p.manifest().clone())));
            finish(cli, started, out.into(), |m| match m {
                Some(m) => format!("Installed {}", text(m)),
                None => "No parts data pack is installed.".into(),
            })
        }
    }
}

/// Findings as a compiler-style list: `error[collision] F-0001: …`, then `--> model.py:41` and `help:`.
fn steps_text(s: &emmet_core::steps::Steps) -> String {
    fn lines(steps: &[emmet_core::steps::Step], indent: &str, out: &mut Vec<String>) {
        for st in steps {
            let mut what: Vec<String> = st
                .parts
                .iter()
                .map(|b| format!("{}x {} ({})", b.count, b.part, b.color))
                .collect();
            what.extend(st.submodels.iter().map(|m| format!("{}x {}", m.count, m.name)));
            let title = if st.title.is_empty() {
                "(untitled)"
            } else {
                st.title.as_str()
            };
            out.push(format!("{indent}{:>3}. {title}: {}", st.n, what.join(", ")));
        }
    }
    let mut out = Vec::new();
    for m in &s.submodels {
        out.push(format!("Built apart: {} × {} ({} parts)", m.name, m.count, m.parts));
        lines(&m.steps, "    ", &mut out);
    }
    lines(&s.steps, "", &mut out);
    out.push(format!("{} → build/steps.json", emmet_core::steps::summary(s)));
    out.join("\n")
}

fn check_text(v: &emmet_core::check::Validation) -> String {
    let start = v.start.as_ref().map(|s| format!("\n{}", s.line())).unwrap_or_default();
    if v.findings.is_empty() {
        let allowed = if v.allowed.is_empty() {
            String::new()
        } else {
            format!(" ({} allowed)", v.allowed.len())
        };
        return format!("No findings{allowed}. → build/validation.json{start}");
    }
    let mut out = Vec::new();
    for f in &v.findings {
        let severity = serde_json::to_value(f.severity)
            .ok()
            .and_then(|s| s.as_str().map(String::from))
            .unwrap_or_default();
        out.push(format!("{severity}[{}] {}: {}", f.rule.name(), f.id, f.message));
        for s in &f.source {
            out.push(format!("  --> {}:{}", s.file, s.line));
        }
        out.push(format!("help: {}", f.hint));
    }
    let counts: Vec<String> = v.counts.iter().map(|(r, n)| format!("{n} {r}")).collect();
    out.push(format!(
        "{} findings ({}) → build/validation.json{start}",
        v.findings.len(),
        counts.join(", ")
    ));
    out.join("\n")
}

/// `k=v` pairs as parameter values: JSON when the value parses as JSON (8, true, "Tan"), else the text itself.
fn key_values(pairs: &[String]) -> Result<std::collections::BTreeMap<String, serde_json::Value>> {
    let mut out = std::collections::BTreeMap::new();
    for pair in pairs {
        let Some((k, v)) = pair.split_once('=') else {
            return Err(Error::new(
                emmet_core::envelope::ErrorCode::ParamInvalid,
                format!("'{pair}' isn't name=value."),
                "Write each value as name=value, for example width=10 or wall_color=\"Dark Tan\".",
            ));
        };
        let value = serde_json::from_str(v).unwrap_or_else(|_| serde_json::Value::String(v.to_string()));
        out.insert(k.trim().to_string(), value);
    }
    Ok(out)
}

fn size_text(size: Option<emmet_core::index::Size>) -> String {
    let Some(s) = size else { return String::new() };
    let n = |v: f64| emmet_core::ldraw::num((v * 100.0).round() / 100.0);
    let plates = if n(s.z) == "1" { "plate" } else { "plates" };
    format!("  [{} x {} studs, {} {plates}]", n(s.x), n(s.y), n(s.z))
}

/// Prints the envelope (`--json`) or the text, and turns the result into the exit code (plan section 09).
fn finish<T: Serialize>(cli: &Cli, started: Instant, out: Output<T>, text: impl FnOnce(&T) -> String) -> ExitCode {
    finish_with(cli, started, out, vec![], text)
}

/// [`finish`] with the envelope's warnings, which text mode prints to stderr.
fn finish_with<T: Serialize>(
    cli: &Cli,
    started: Instant,
    out: Output<T>,
    warnings: Vec<emmet_core::envelope::Warning>,
    text: impl FnOnce(&T) -> String,
) -> ExitCode {
    let code = match &out.result {
        Ok(_) => 0,
        Err(e) => e.code.exit_code(),
    };
    if cli.json {
        let meta = Meta {
            emmet: emmet_core::version().into(),
            project: out.project,
            inputs_hash: out.inputs_hash,
            generation: out.generation,
            ms: started.elapsed().as_millis() as u64,
        };
        let env = Envelope::from_result(out.result, warnings, meta);
        println!("{}", serde_json::to_string(&env).expect("envelope serializes"));
    } else {
        for w in &warnings {
            eprintln!("warning[{}]: {}", w.code, w.message);
        }
        match &out.result {
            Ok(data) => {
                let t = text(data);
                if !t.is_empty() {
                    println!("{t}");
                }
            }
            Err(e) => print_error(e),
        }
    }
    ExitCode::from(code as u8)
}

/// A compiler-style error: `error[CODE]: message`, then `--> file:line`, the excerpt, and `help:`.
fn print_error(e: &Error) {
    let code = serde_json::to_value(e.code)
        .ok()
        .and_then(|v| v.as_str().map(String::from))
        .unwrap_or_default();
    eprintln!("error[{code}]: {}", e.message);
    if let Some(d) = &e.details {
        match (&d.file, d.line) {
            (Some(f), Some(l)) => eprintln!("  --> {f}:{l}"),
            (Some(f), None) => eprintln!("  --> {f}"),
            _ => {}
        }
        if let (Some(x), Some(l)) = (&d.excerpt, d.line) {
            eprintln!("{:>5} | {x}", l);
        }
    }
    eprintln!("help: {}", e.hint);
}

/// The locale the paper follows: LC_ALL, then LC_PAPER, then LANG (macOS GUI apps set none, so the app asks the
/// webview instead).
fn locale() -> String {
    ["LC_ALL", "LC_PAPER", "LANG"]
        .iter()
        .find_map(|k| std::env::var(k).ok().filter(|v| !v.is_empty()))
        .unwrap_or_default()
}
