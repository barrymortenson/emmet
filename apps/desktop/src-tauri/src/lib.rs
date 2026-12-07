// SPDX-License-Identifier: AGPL-3.0-or-later
//! The Emmet desktop host (plan section 04): the window, the typed commands, the project watcher, the run queue that
//! calls the emmet sidecar, the bus server, the `emmet-lib://` protocol, and render mode.
//!
//! `Emmet [project] [--data-dir dir]` opens the app, with `project` open if given.
//! `Emmet --render <project> --view iso --size 1024 --out file.png [--highlight a,b] [--data-dir dir]` renders the
//! project's last build in a hidden window, writes the PNG (and the camera next to it as .json), and exits (ADR 0005).
//! `Emmet --render <project> --instructions jobs.json --out drawn.json` draws a book's pictures instead (4E).
//! `--yaw <deg> --pitch <deg>` render from an angle instead of a view, and `--photo <refs/x.jpg>` puts that photo on the
//! render's left, at its height (session E5's compare). The app reads the photo it's given, as it reads --out's path:
//! these come from the local command line, and emmet's compare only ever passes a photo it found in refs/.

pub mod app;
pub mod chat;
pub mod chatgpt;
#[cfg(all(feature = "webdriver", target_os = "macos"))]
mod e2e;
pub mod library;
pub mod menu;
pub mod paths;
pub mod prefs;
pub mod projects;
pub mod recent;
pub mod runs;
pub mod setup;
pub mod tools;
pub mod watcher;
pub mod webview;

use std::path::PathBuf;
use std::sync::{Arc, OnceLock};
use std::time::Duration;

use emmet_core::data::DataDir;
use tauri::{Manager, WebviewUrl, WebviewWindowBuilder};

/// Render mode gives up after this long, so a stuck webview can't hang `emmet render`.
const RENDER_TIMEOUT: Duration = Duration::from_secs(100);
/// A book's pictures take longer (emmet waits 900 s for them).
const BOOK_TIMEOUT: Duration = Duration::from_secs(880);

#[derive(Debug, Clone, PartialEq)]
pub struct RenderArgs {
    pub project: PathBuf,
    pub view: String,
    pub size: u32,
    pub out: PathBuf,
    pub highlight: Vec<String>,
    /// A book's jobs to draw instead of one view (`--instructions <jobs.json>`).
    pub instructions: Option<PathBuf>,
    /// The camera's angle in degrees instead of `view` (`--yaw`, `--pitch`): around from the front, and down.
    pub yaw: Option<f64>,
    pub pitch: Option<f64>,
    /// A photo to set on the render's left (`--photo`).
    pub photo: Option<PathBuf>,
}

#[derive(Debug, Clone, PartialEq)]
pub struct Args {
    pub data_dir: Option<PathBuf>,
    pub open: Option<PathBuf>,
    pub render: Option<RenderArgs>,
}

/// Parses the app's arguments (without the program name).
pub fn parse_args(args: impl IntoIterator<Item = String>) -> Result<Args, String> {
    let mut it = args.into_iter();
    let (mut data_dir, mut open, mut render) = (None, None, None::<PathBuf>);
    let (mut view, mut size, mut out, mut highlight) = ("iso".to_string(), 1024u32, None, Vec::new());
    let mut instructions = None;
    let (mut yaw, mut pitch, mut photo) = (None, None, None);
    let mut view_given = false;
    while let Some(a) = it.next() {
        let mut value = |name: &str| it.next().ok_or_else(|| format!("{name} needs a value"));
        match a.as_str() {
            "--data-dir" => data_dir = Some(PathBuf::from(value("--data-dir")?)),
            "--render" => render = Some(PathBuf::from(value("--render")?)),
            "--view" => {
                view = value("--view")?;
                view_given = true;
            }
            "--yaw" => yaw = Some(degrees("--yaw", &value("--yaw")?)?),
            "--pitch" => pitch = Some(degrees("--pitch", &value("--pitch")?)?),
            "--photo" => photo = Some(PathBuf::from(value("--photo")?)),
            "--size" => {
                size = value("--size")?
                    .parse()
                    .map_err(|_| "--size needs a number of pixels")?
            }
            "--out" => out = Some(PathBuf::from(value("--out")?)),
            "--instructions" => instructions = Some(PathBuf::from(value("--instructions")?)),
            "--highlight" => {
                highlight = value("--highlight")?
                    .split(',')
                    .filter(|s| !s.is_empty())
                    .map(String::from)
                    .collect()
            }
            // macOS adds -psn_… when Finder launches an app.
            s if s.starts_with("-psn_") => {}
            s if s.starts_with('-') => return Err(format!("unknown option {s}")),
            s => open = Some(PathBuf::from(s)),
        }
    }
    if view_given && (yaw.is_some() || pitch.is_some()) {
        return Err("give --view or --yaw and --pitch, not both".into());
    }
    if pitch.is_some_and(|p: f64| !(-90.0..=90.0).contains(&p)) {
        return Err("--pitch is from -90 to 90 degrees".into());
    }
    if render.is_none() && (yaw.is_some() || pitch.is_some() || photo.is_some()) {
        return Err("--yaw, --pitch, and --photo go with --render".into());
    }
    if !["iso", "front", "back", "left", "right", "top"].contains(&view.as_str()) {
        return Err(format!(
            "there's no view '{view}': use iso, front, back, left, right, or top"
        ));
    }
    let render = match render {
        Some(project) => Some(RenderArgs {
            project,
            view,
            size: size.clamp(16, 4096),
            out: out.ok_or("--render needs --out <file.png>")?,
            highlight,
            instructions,
            yaw,
            pitch,
            photo,
        }),
        None => None,
    };
    Ok(Args { data_dir, open, render })
}

fn degrees(name: &str, v: &str) -> Result<f64, String> {
    v.parse::<f64>()
        .ok()
        .filter(|d| d.is_finite())
        .ok_or_else(|| format!("{name} needs a number of degrees"))
}

/// The tauri-specta builder: every command and event the webview can use.
pub fn specta() -> tauri_specta::Builder<tauri::Wry> {
    use app::*;
    tauri_specta::Builder::<tauri::Wry>::new()
        .commands(tauri_specta::collect_commands![
            app_info,
            ui_state,
            open_recent,
            crate::projects::new_project,
            crate::projects::open_dialog,
            crate::projects::trust_project,
            crate::projects::set_build_settings,
            crate::projects::allow_finding,
            crate::projects::unallow_finding,
            crate::projects::keep_params,
            crate::projects::reset_params,
            crate::projects::save_version,
            crate::projects::list_versions,
            crate::projects::version_scene,
            crate::projects::restore_version,
            crate::projects::open_version_as_new,
            crate::projects::export,
            crate::projects::reveal_export,
            crate::projects::save_screenshot,
            crate::prefs::get_prefs,
            crate::prefs::set_prefs,
            crate::prefs::pick_projects_folder,
            crate::prefs::tips_seen,
            crate::prefs::tip_seen,
            crate::tools::cli_status,
            crate::tools::install_cli,
            crate::tools::diagnostics,
            crate::tools::report_problem,
            get_params,
            set_params,
            list_colors,
            data_settings,
            set_color_names,
            rebuild,
            bus_reply,
            render_job,
            render_done,
            render_failed,
            render_book_done,
            render_progress,
            crate::projects::instructions_jobs,
            crate::projects::export_instructions,
            crate::projects::last_book,
            crate::setup::setup,
            crate::setup::agent_install,
            crate::setup::claude_sign_in,
            crate::setup::agent_cancel,
            crate::setup::provider_notice,
            crate::setup::provider_notice_seen,
            crate::setup::open_terminal,
            crate::setup::open_plans,
            crate::chat::agents,
            crate::chat::chat_send,
            crate::chat::chat_attach,
            crate::chat::chat_photo,
            crate::chat::chat_steer,
            crate::chat::chat_note,
            crate::chat::chat_stop,
            crate::chat::chat_respond,
            crate::chat::chat_answer,
            crate::chat::chat_state,
            crate::chat::chat_fresh,
            crate::chat::chat_model,
            crate::chat::chat_restart,
            crate::chat::chat_undo,
            viewer_state,
            crate::chat::usage,
            crate::chat::openai_key_saved,
            crate::chat::openai_key_set,
            crate::chatgpt::chatgpt_state,
            crate::chatgpt::chatgpt_sign_in,
            crate::chatgpt::chatgpt_cancel,
            crate::chatgpt::chatgpt_sign_out,
            crate::chatgpt::chatgpt_choose,
            crate::chatgpt::chatgpt_notice_seen,
            crate::chatgpt::open_chatgpt_usage,
        ])
        .events(tauri_specta::collect_events![
            ProjectOpened,
            RunStarted,
            RunFinished,
            BusRender,
            BusHighlight,
            BusCamera,
            crate::chat::ChatEvent,
            crate::chat::ChatUndo,
            crate::setup::SetupEvent,
            crate::setup::PartsProgress,
            crate::menu::MenuAction
        ])
        .dangerously_cast_bigints_to_number()
        .disable_serde_phases()
}

/// Writes the TypeScript bindings (apps/desktop/src/bindings.ts). A test fails when the committed file is stale.
pub fn export_bindings(path: &std::path::Path) -> Result<(), String> {
    let ts = specta_typescript::Typescript::default().header(
        "// SPDX-License-Identifier: AGPL-3.0-or-later\n// Generated by tauri-specta from apps/desktop/src-tauri; don't edit. \
         Regenerate: EMMET_UPDATE_BINDINGS=1 cargo test -p emmet-desktop --test bindings\n",
    );
    specta().export(ts, path).map_err(|e| e.to_string())
}

/// The emmet sidecar: `EMMET_BIN`, else next to this executable.
fn sidecar() -> PathBuf {
    if let Some(p) = std::env::var_os("EMMET_BIN") {
        return PathBuf::from(p);
    }
    let exe = std::env::current_exe().unwrap_or_default();
    exe.with_file_name(format!("emmet{}", std::env::consts::EXE_SUFFIX))
}

static RENDER_OUT: OnceLock<PathBuf> = OnceLock::new();
static STARTED: OnceLock<std::time::Instant> = OnceLock::new();

/// When the app started (the first thing `run` does), for the warm start's timing.
pub fn started() -> std::time::Instant {
    *STARTED.get_or_init(std::time::Instant::now)
}

/// Ends render mode's book job: writes what the window drew as JSON, and exits.
fn finish_book(drawn: &emmet_core::instructions::Drawn) {
    let Some(out) = RENDER_OUT.get() else { return };
    let text = serde_json::to_string(drawn).expect("drawn serializes");
    let code = match emmet_core::fsx::write_atomic(out, text.as_bytes()) {
        Ok(()) => 0,
        Err(e) => {
            eprintln!("render failed: {}", e.message);
            1
        }
    };
    std::process::exit(code);
}

/// Ends render mode: writes the PNG and camera, or reports the failure, and exits.
fn finish_render(result: Result<(String, serde_json::Value), String>) {
    let Some(out) = RENDER_OUT.get() else { return };
    let code = match result.and_then(|(png, camera)| {
        let bytes = emmet_core::base64::decode(&png).ok_or("the window sent a PNG that isn't base64")?;
        emmet_core::fsx::write_atomic(out, &bytes).map_err(|e| e.message)?;
        let camera = serde_json::to_string_pretty(&camera).unwrap_or_default();
        emmet_core::fsx::write_atomic(&out.with_extension("json"), camera.as_bytes()).map_err(|e| e.message)?;
        Ok(())
    }) {
        Ok(()) => 0,
        Err(e) => {
            eprintln!("render failed: {e}");
            1
        }
    };
    std::process::exit(code);
}

pub fn run() {
    started();
    let args = match parse_args(std::env::args().skip(1)) {
        Ok(a) => a,
        Err(e) => {
            eprintln!("Emmet: {e}");
            std::process::exit(2);
        }
    };
    let data = match DataDir::resolve(args.data_dir.as_deref()) {
        Ok(d) => d,
        Err(e) => {
            eprintln!("Emmet: {}", e.message);
            std::process::exit(2);
        }
    };
    let render = match &args.render {
        Some(r) => {
            let _ = RENDER_OUT.set(std::path::absolute(&r.out).unwrap_or_else(|_| r.out.clone()));
            match app::render_job_for(r) {
                Ok(job) => Some(job),
                Err(e) => {
                    eprintln!("render failed: {e}");
                    std::process::exit(1);
                }
            }
        }
        None => None,
    };
    let rendering = render.is_some();
    let specta = specta();
    let library = Arc::new(library::Library::with_own(data.ldraw(), Some(data.own_parts())));
    let builder = tauri::Builder::default()
        .plugin(tauri_plugin_dialog::init())
        .register_asynchronous_uri_scheme_protocol("emmet-lib", move |_ctx, request, responder| {
            let library = library.clone();
            std::thread::spawn(move || {
                let uri = request.uri();
                let reply = library.respond(uri.path(), uri.query());
                let response = tauri::http::Response::builder()
                    .status(reply.status)
                    .header("Content-Type", reply.mime)
                    // The page's origin is the app's, so these fetches are cross-origin (ADR 0005).
                    .header("Access-Control-Allow-Origin", "*")
                    .body(reply.body)
                    .expect("response");
                responder.respond(response);
            });
        })
        .manage(app::AppState::new(data, sidecar(), render))
        .invoke_handler(specta.invoke_handler());
    #[cfg(feature = "webdriver")]
    let builder = builder.plugin(tauri_plugin_wdio_webdriver::init());
    // E2E on Barry's Mac doesn't take focus from his work at launch (D-50).
    #[cfg(all(feature = "webdriver", target_os = "macos"))]
    let builder = builder.activate_ignoring_other_apps(false);
    builder
        .setup(move |tauri_app| {
            specta.mount_events(tauri_app);
            let handle = tauri_app.handle().clone();
            // Before any window: with no WebView2, or one too old, say so and stop (webview.rs).
            #[cfg(windows)]
            #[cfg(windows)]
            let webview2 = tauri::webview_version();
            #[cfg(windows)]
            if let Err(e) = &webview2 {
                eprintln!("WebView2's version couldn't be read: {e}");
            }
            #[cfg(windows)]
            if let Some(problem) = webview::problem(webview2.ok().as_deref()) {
                if rendering {
                    eprintln!("render failed: {problem}");
                } else {
                    use tauri_plugin_dialog::{DialogExt, MessageDialogKind};
                    handle
                        .dialog()
                        .message(&problem)
                        .title("Emmet")
                        .kind(MessageDialogKind::Error)
                        .blocking_show();
                }
                std::process::exit(1);
            }
            if rendering {
                let job = tauri_app.state::<app::AppState>().render.clone().expect("render job");
                let size = f64::from(job.size.max(256));
                WebviewWindowBuilder::new(tauri_app, "render", WebviewUrl::default())
                    .title("Emmet render")
                    .inner_size(size, size)
                    .visible(false)
                    // WebKit runs a hidden page's process at background priority (macOS 14+ lets an app opt out),
                    // and a book's 400 pictures crawled at a picture every few seconds (4E, ADR 0014).
                    .background_throttling(tauri::utils::config::BackgroundThrottlingPolicy::Disabled)
                    .build()?;
                let timeout = if job.book.is_some() {
                    BOOK_TIMEOUT
                } else {
                    RENDER_TIMEOUT
                };
                std::thread::spawn(move || {
                    std::thread::sleep(timeout);
                    finish_render(Err(format!("no render after {} s", timeout.as_secs())));
                });
                return Ok(());
            }
            let dev = tauri_app.config().identifier.ends_with(".dev");
            // The frozen design's window (docs/design/frozen): 1280 × 800 to start. macOS draws the title row itself
            // over the traffic lights (tokens.css's --titlebar-height and --titlebar-inset-start); Windows has no
            // system title bar, and the title row draws the menu bar and the caption buttons.
            let window = WebviewWindowBuilder::new(tauri_app, "main", WebviewUrl::default())
                .title(if dev { "Emmet DEV" } else { "Emmet" })
                .inner_size(1280.0, 800.0)
                .min_inner_size(960.0, 600.0)
                // A photo dropped on the chat reaches the page as an HTML5 file (4D), so no path crosses IPC: Tauri's
                // own handler would hand the page the file's path instead.
                .disable_drag_drop_handler();
            #[cfg(target_os = "macos")]
            let window = window
                .title_bar_style(tauri::TitleBarStyle::Overlay)
                .hidden_title(true)
                .traffic_light_position(tauri::LogicalPosition::new(20.0, 22.0));
            #[cfg(windows)]
            let window = window.decorations(false);
            let window = window.build()?;
            // E2E on Barry's Mac: no Dock icon, Cmd-Tab entry, or menu bar, and the window draws while covered (D-50).
            #[cfg(all(feature = "webdriver", target_os = "macos"))]
            {
                tauri_app.set_activation_policy(tauri::ActivationPolicy::Accessory);
                e2e::keep_drawing(&window)?;
            }
            #[cfg(not(all(feature = "webdriver", target_os = "macos")))]
            let _ = window;
            crate::menu::install(&handle)?;
            let state = tauri_app.state::<app::AppState>();
            state.start_runs(&handle);
            // The login shell's environment and the agents' detection, ready before the user picks an agent.
            let warm = handle.clone();
            std::thread::spawn(move || {
                let _ = crate::chat::agents_now(&warm);
            });
            let bus_handle = handle.clone();
            match emmet_bus::Server::start(&state.data, move |msg| app::on_bus(&bus_handle, msg)) {
                // The server lives as long as the app.
                Ok(server) => {
                    tauri_app.manage(server);
                }
                Err(e) => state.notify(format!(
                    "emmet render and highlight can't reach this window: the bus didn't start ({}). They use render \
                     mode instead.",
                    e.message
                )),
            }
            if let Some(dir) = &args.open
                && let Err(e) = app::open(&handle, dir)
            {
                state.notify(format!("Couldn't open {}: {} {}", dir.display(), e.message, e.hint));
            }
            Ok(())
        })
        .build(tauri::generate_context!())
        .expect("error while building Emmet")
        .run(|handle, event| {
            // Tauri exits without dropping managed state, so the bus's token file is removed, and the agent's CLI
            // ended, here.
            if let tauri::RunEvent::Exit = event {
                if let Some(server) = handle.try_state::<emmet_bus::Server>() {
                    server.close();
                }
                handle.state::<app::AppState>().chat.close();
            }
        });
}
