// SPDX-License-Identifier: AGPL-3.0-or-later
//! The MCP contract (plan sections 09 and 16): an rmcp client against the real `emmet mcp`, one test per tool. Each
//! checks the tool's advertised schemas against docs/spec/mcp/, that its structured output validates against its
//! output schema, its text summary, and an error shape.

use std::path::Path;

use emmet_it::schema::validate;
use emmet_it::{emmet, emmet_bin, emmet_json, isolate, project, redact, repo, shared_data, temp_dir};
use rmcp::ServiceExt;
use rmcp::model::{CallToolRequestParams, CallToolResult};
use rmcp::service::RunningService;
use rmcp::transport::TokioChildProcess;
use serde_json::{Value, json};

struct Client {
    service: RunningService<rmcp::RoleClient, ()>,
    tools: Vec<rmcp::model::Tool>,
}

/// What one call returned: the structured envelope, the text summary, and whether it's an error.
struct Call {
    envelope: Value,
    text: String,
    is_error: bool,
    /// Image content blocks: (base64 data, MIME type).
    images: Vec<(String, String)>,
}

async fn connect(project: Option<&Path>) -> Client {
    connect_with(project, shared_data()).await
}

async fn connect_with(project: Option<&Path>, data: &Path) -> Client {
    connect_as(project, data, None).await
}

async fn connect_as(project: Option<&Path>, data: &Path, session: Option<&str>) -> Client {
    let mut cmd = tokio::process::Command::new(emmet_bin());
    let mut std_cmd = std::process::Command::new(emmet_bin());
    isolate(&mut std_cmd);
    for (k, v) in std_cmd.get_envs() {
        match v {
            Some(v) => cmd.env(k, v),
            None => cmd.env_remove(k),
        };
    }
    cmd.arg("--data-dir").arg(data).arg("mcp");
    if let Some(p) = project {
        cmd.arg("--project").arg(p);
    }
    if let Some(s) = session {
        cmd.arg("--session").arg(s);
    }
    let service = ().serve(TokioChildProcess::new(cmd).expect("spawn emmet mcp")).await.expect("initialize");
    let tools = service.list_all_tools().await.expect("tools/list");
    Client { service, tools }
}

impl Client {
    async fn call(&self, name: &str, args: Value) -> Call {
        let params = CallToolRequestParams::new(name.to_string()).with_arguments(args.as_object().unwrap().clone());
        let r: CallToolResult = self.service.call_tool(params).await.expect("tools/call");
        let envelope = r.structured_content.clone().expect("structured content");
        let text = r
            .content
            .iter()
            .filter_map(|c| c.as_text().map(|t| t.text.clone()))
            .collect::<Vec<_>>()
            .join("\n");
        let images = r
            .content
            .iter()
            .filter_map(|c| c.as_image().map(|i| (i.data.clone(), i.mime_type.clone())))
            .collect();
        let tool = self.tools.iter().find(|t| t.name == name).expect("the tool is listed");
        let schema = Value::Object((*tool.output_schema.clone().expect("an output schema")).clone());
        let problems = validate(&schema, &envelope);
        assert!(
            problems.is_empty(),
            "{name}'s output doesn't match its schema:\n{}\n{envelope}",
            problems.join("\n")
        );
        let input = Value::Object((*tool.input_schema).clone());
        assert!(
            validate(&input, &args).is_empty(),
            "{name}: the test's own arguments don't match the input schema"
        );
        Call {
            envelope,
            text,
            is_error: r.is_error == Some(true),
            images,
        }
    }
}

/// The schemas the server advertises are the committed ones.
fn assert_matches_committed(client: &Client, name: &str) {
    let tool = client
        .tools
        .iter()
        .find(|t| t.name == name)
        .unwrap_or_else(|| panic!("{name} isn't listed"));
    let path = repo().join(format!("docs/spec/mcp/{name}.schema.json"));
    let committed: Value = serde_json::from_str(&std::fs::read_to_string(&path).expect("committed schema")).unwrap();
    assert_eq!(
        committed["input"],
        Value::Object((*tool.input_schema).clone()),
        "{name} input schema is stale"
    );
    assert_eq!(
        committed["output"],
        Value::Object((*tool.output_schema.clone().unwrap()).clone()),
        "{name} output schema is stale"
    );
}

#[tokio::test]
async fn lists_exactly_the_tools_built_so_far() {
    let client = connect(None).await;
    let mut names: Vec<String> = client.tools.iter().map(|t| t.name.to_string()).collect();
    names.sort();
    assert_eq!(
        names,
        [
            "api",
            "bom",
            "camera",
            "compare",
            "get_params",
            "guide",
            "highlight",
            "list_colors",
            "official_models",
            "part_info",
            "render",
            "rules",
            "run_model",
            "save_version",
            "search_parts",
            "selection",
            "set_params",
            "set_parts",
            "start_from",
            "steps",
            "technique",
            "validate"
        ]
    );
    let info = client.service.peer_info().expect("server info");
    assert_eq!(info.server_info.as_ref().map(|s| s.name.as_str()), Some("emmet"));
}

#[tokio::test]
async fn search_parts() {
    let client = connect(None).await;
    assert_matches_committed(&client, "search_parts");
    let c = client
        .call("search_parts", json!({ "query": "brick 2x4", "limit": 3 }))
        .await;
    assert!(!c.is_error);
    assert_eq!(c.envelope["data"]["parts"][0]["id"], "3001");
    assert_eq!(c.text.lines().next(), Some("3001 Brick 2 x 4: 2 x 4 studs, 3 plates"));
    assert_eq!(c.text.lines().count(), 3, "one line per part");
    let c = client.call("search_parts", json!({ "query": "zzzz" })).await;
    assert_eq!((c.is_error, c.text.as_str()), (false, "No parts match 'zzzz'."));
    // Several queries in one call: each answered in order, under its own heading.
    let c = client
        .call(
            "search_parts",
            json!({ "query": "brick 2x4", "more": ["plate 2x4", "zzzz"], "limit": 1 }),
        )
        .await;
    assert!(!c.is_error, "{}", c.envelope);
    assert_eq!(c.envelope["data"]["more"][0]["parts"][0]["id"], "3020");
    assert_eq!(c.envelope["data"]["more"][1]["parts"], json!([]));
    assert_eq!(
        c.text,
        "## brick 2x4\n3001 Brick 2 x 4: 2 x 4 studs, 3 plates\n\n## plate 2x4\n3020 Plate 2 x 4: 2 x 4 studs, 1 plate\n\n## zzzz\nNo parts match 'zzzz'."
    );
    let ten: Vec<String> = (0..10).map(|i| format!("brick {i}")).collect();
    let c = client
        .call("search_parts", json!({ "query": "brick", "more": ten }))
        .await;
    assert_eq!(
        c.envelope["error"]["code"], "PARAM_INVALID",
        "at most 10 queries a call"
    );
    // The error shape: no library in this data dir.
    let empty = temp_dir("mcp-no-library");
    let client = connect_with(None, &empty).await;
    let c = client.call("search_parts", json!({ "query": "brick" })).await;
    assert!(c.is_error);
    assert_eq!(c.envelope["error"]["code"], "LIBRARY_MISSING");
    assert!(
        c.text.starts_with("LIBRARY_MISSING: The LDraw library isn't installed"),
        "{}",
        c.text
    );
}

#[tokio::test]
async fn part_info() {
    let client = connect(None).await;
    assert_matches_committed(&client, "part_info");
    let c = client.call("part_info", json!({ "id": "3023" })).await;
    assert_eq!(
        c.text,
        "3023 ~Moved to 3023b (Moved): 1 x 2 studs, 1 plate. Flags: alias. Use 3023b instead"
    );
    let c = client.call("part_info", json!({ "id": "3001x" })).await;
    assert!(c.is_error);
    assert_eq!(c.envelope["error"]["code"], "UNKNOWN_PART");
    assert!(
        c.text.starts_with("UNKNOWN_PART: There's no part '3001x'"),
        "{}",
        c.text
    );
}

#[tokio::test]
async fn run_model() {
    let dir = temp_dir("mcp-run").join("demo");
    let out = emmet()
        .arg("--data-dir")
        .arg(shared_data())
        .arg("new")
        .arg(&dir)
        .output()
        .unwrap();
    assert!(out.status.success());
    let client = connect(Some(&dir)).await;
    assert_matches_committed(&client, "run_model");
    let c = client.call("run_model", json!({})).await;
    assert!(!c.is_error, "{}", c.text);
    assert_eq!(c.envelope["data"]["parts"], 905);
    assert!(c.text.starts_with("Built 905 parts in 160 steps ("), "{}", c.text);
    assert_eq!(c.envelope["meta"]["generation"], 1);
    // The same output the CLI writes.
    assert!(dir.join("build/model.mpd").is_file());

    let c = client.call("run_model", json!({ "params": { "width": 99 } })).await;
    assert!(c.is_error);
    assert_eq!(c.envelope["error"]["code"], "PARAM_INVALID");
    assert!(
        c.text.starts_with("PARAM_INVALID at model.py:"),
        "the file:line leads the summary: {}",
        c.text
    );
}

#[tokio::test]
async fn run_model_error_has_file_and_line() {
    let dir = project("unknown-color");
    let client = connect(Some(&dir)).await;
    let c = client.call("run_model", json!({})).await;
    assert!(c.is_error);
    let v = redact(c.envelope.clone(), &[(&dir, "[project]")]);
    insta::assert_json_snapshot!("mcp_run_model_error", v);
    assert!(
        c.text
            .starts_with("UNKNOWN_COLOR at model.py:10: There's no color 'Light Blush Gray'."),
        "{}",
        c.text
    );
}

#[tokio::test]
async fn get_params() {
    let dir = project("bad-param");
    std::fs::write(dir.join("params.json"), "{}\n").unwrap();
    let client = connect(Some(&dir)).await;
    assert_matches_committed(&client, "get_params");
    let c = client.call("get_params", json!({})).await;
    assert!(!c.is_error, "{}", c.text);
    assert_eq!(c.text, "width = 4, color = \"Tan\"");
    assert_eq!(c.envelope["data"]["params"][0]["max"], 16.0);

    let none = temp_dir("mcp-none");
    let client = connect(Some(&none)).await;
    let c = client.call("get_params", json!({})).await;
    assert!(c.is_error);
    assert_eq!(c.envelope["error"]["code"], "PROJECT_NOT_FOUND");
}

#[tokio::test]
async fn set_params() {
    let dir = project("bad-param");
    std::fs::write(dir.join("params.json"), "{}\n").unwrap();
    let client = connect(Some(&dir)).await;
    assert_matches_committed(&client, "set_params");
    let c = client
        .call("set_params", json!({ "values": { "width": 6, "color": "LBG" } }))
        .await;
    assert!(!c.is_error, "{}", c.text);
    assert_eq!(c.text, "Changed color = \"LBG\", width = 6.");
    let file: Value = serde_json::from_str(&std::fs::read_to_string(dir.join("params.json")).unwrap()).unwrap();
    assert_eq!(file, json!({ "color": "LBG", "width": 6 }));

    let c = client
        .call("set_params", json!({ "values": { "width": "wide" } }))
        .await;
    assert!(c.is_error);
    assert_eq!(c.envelope["error"]["details"]["line"], 9);
    let file: Value = serde_json::from_str(&std::fs::read_to_string(dir.join("params.json")).unwrap()).unwrap();
    assert_eq!(
        file,
        json!({ "color": "LBG", "width": 6 }),
        "a rejected value leaves params.json alone"
    );
}

#[tokio::test]
async fn list_colors() {
    let client = connect(None).await;
    assert_matches_committed(&client, "list_colors");
    let c = client.call("list_colors", json!({})).await;
    assert!(!c.is_error);
    assert!(c.text.contains("71 Light Bluish Gray"), "{}", c.text);
    let c = client.call("list_colors", json!({ "part": "nope" })).await;
    assert!(c.is_error);
    assert_eq!(c.envelope["error"]["code"], "UNKNOWN_PART");
}

/// With no app open, render goes through the app's render mode (a hidden window) and returns a PNG as image content.
#[tokio::test]
async fn render() {
    let dir = project("scene-colors");
    let client = connect(Some(&dir)).await;
    assert_matches_committed(&client, "render");
    let c = client.call("render", json!({ "view": "front", "size": 128 })).await;
    assert!(!c.is_error, "{}", c.envelope);
    assert_eq!(c.envelope["data"]["via"], "render-mode");
    assert_eq!(c.envelope["data"]["view"], "front");
    assert_eq!(c.text, "The front view at 128 px.");
    let [(png, mime)] = c.images.as_slice() else {
        panic!("one image, not {:?}", c.images.len())
    };
    assert_eq!(mime, "image/png");
    emmet_it::check_png(&emmet_core::base64::decode(png).expect("base64"), 128);
    // Several renders at once, each in its own render mode: each gets its own view back.
    let (a, b) = tokio::join!(
        client.call("render", json!({ "view": "top", "size": 128 })),
        client.call("render", json!({ "view": "left", "size": 160 }))
    );
    assert_eq!(
        (a.envelope["data"]["view"].clone(), b.envelope["data"]["view"].clone()),
        (json!("top"), json!("left"))
    );
    for (c, size) in [(&a, 128), (&b, 160)] {
        assert!(!c.is_error, "{}", c.envelope);
        emmet_it::check_png(&emmet_core::base64::decode(&c.images[0].0).unwrap(), size);
    }
    let c = client.call("render", json!({ "view": "sideways" })).await;
    assert!(c.is_error);
    assert_eq!(c.envelope["error"]["code"], "PARAM_INVALID");
}

/// compare (session E5, D-60) through render mode: the newest photo in refs/ on the left and the model from the photo's
/// angle on the right, one PNG at the asked height and wider than tall; a photo outside the project, a view with an
/// angle, and a project with no photo are refused.
#[tokio::test]
async fn compare() {
    let dir = project("scene-colors");
    let client = connect(Some(&dir)).await;
    assert_matches_committed(&client, "compare");
    let c = client.call("compare", json!({})).await;
    assert!(c.is_error);
    assert_eq!(c.envelope["error"]["code"], "PARAM_INVALID");
    assert_eq!(
        c.envelope["error"]["message"],
        "There's no photo in the project's refs/ to compare with."
    );

    std::fs::create_dir_all(dir.join("refs")).unwrap();
    std::fs::copy(
        repo().join("tests/fixtures/photos/angle-a.jpg"),
        dir.join("refs/truck-0a1b.jpg"),
    )
    .unwrap();
    for (args, from) in [
        (json!({ "view": "front", "size": 128 }), "front"),
        (json!({ "yaw": 30, "pitch": 15, "size": 128 }), "yaw 30, pitch 15"),
    ] {
        let c = client.call("compare", args).await;
        assert!(!c.is_error, "{}", c.envelope);
        assert_eq!(c.envelope["data"]["photo"], "refs/truck-0a1b.jpg");
        assert_eq!(c.envelope["data"]["view"], from);
        assert_eq!(
            c.text,
            format!("refs/truck-0a1b.jpg beside the model from {from}, at 128 px.")
        );
        let [(png, mime)] = c.images.as_slice() else {
            panic!("one image, not {:?}", c.images.len())
        };
        assert_eq!(mime, "image/png");
        let bytes = emmet_core::base64::decode(png).expect("base64");
        let (w, h) = png_size(&bytes);
        assert_eq!(h, 128, "the render's height");
        assert!(w > 128 + 32, "the photo beside a 128 px render, not {w} wide");
    }
    // The newest photo it can use: a later one wins, and a dotfile or a folder named .jpg, newer still, is passed over.
    let later = std::time::SystemTime::now() + std::time::Duration::from_secs(60);
    let newest = dir.join("refs/cab-2c3d.jpg");
    std::fs::copy(repo().join("tests/fixtures/photos/angle-a.jpg"), &newest).unwrap();
    std::fs::File::options()
        .write(true)
        .open(&newest)
        .unwrap()
        .set_modified(later)
        .unwrap();
    let hidden = dir.join("refs/.later.jpg");
    std::fs::copy(repo().join("tests/fixtures/photos/angle-a.jpg"), &hidden).unwrap();
    std::fs::File::options()
        .write(true)
        .open(&hidden)
        .unwrap()
        .set_modified(later + std::time::Duration::from_secs(60))
        .unwrap();
    std::fs::create_dir(dir.join("refs/folder.jpg")).unwrap();
    let c = client.call("compare", json!({ "view": "front", "size": 128 })).await;
    assert!(!c.is_error, "{}", c.envelope);
    assert_eq!(c.envelope["data"]["photo"], "refs/cab-2c3d.jpg");
    for (args, says) in [
        (json!({ "photo": "../secret.jpg" }), "is outside the project"),
        (json!({ "photo": "/etc/hosts" }), "is outside the project"),
        (json!({ "photo": "refs/missing.jpg" }), "isn't a photo in this project"),
        (json!({ "view": "front", "yaw": 30 }), "not both"),
        (json!({ "pitch": 120 }), "-90 to 90"),
        (json!({ "photo": "C:/photos/x.jpg" }), "is outside the project"),
        (json!({ "photo": "refs\\..\\..\\x.jpg" }), "is outside the project"),
    ] {
        let c = client.call("compare", args.clone()).await;
        assert!(c.is_error, "{args}");
        assert_eq!(c.envelope["error"]["code"], "PARAM_INVALID", "{args}");
        assert!(
            c.envelope["error"]["message"].as_str().unwrap().contains(says),
            "{args}: {}",
            c.envelope
        );
    }
}

/// official_models and start_from (session E7): the closest models with a render each, in order; then the project
/// starts from one, its credit in the summary; a bad kind and an unknown id are PARAM_INVALID.
#[tokio::test]
async fn official_tools() {
    // The renders are seeded so nothing reaches the OMR: one for each model the search will return.
    let q = emmet_core::official::Query {
        words: "patrol car".into(),
        kind: Some("vehicle".into()),
        width: None,
        length: None,
        limit: 3,
        runnable: true,
        seed: None,
    };
    let cat = emmet_core::official::catalog().unwrap();
    let ids: Vec<u64> = emmet_core::official::search(&q)
        .unwrap()
        .iter()
        .map(|f| cat.get(&f.id).unwrap().1.model_id)
        .collect();
    emmet_it::seed_official(shared_data(), "4436-1.mpd", &ids);
    let dir = project("scene-colors");
    let client = connect(Some(&dir)).await;
    assert_matches_committed(&client, "official_models");
    assert_matches_committed(&client, "start_from");

    let c = client
        .call(
            "official_models",
            json!({ "words": "patrol car", "kind": "vehicle", "limit": 3 }),
        )
        .await;
    assert!(!c.is_error, "{}", c.envelope);
    let models = c.envelope["data"]["models"].as_array().unwrap();
    assert_eq!(models.len(), 3);
    assert_eq!(c.images.len(), 3, "a render for each model");
    assert!(c.text.starts_with("The 3 closest official models (of "), "{}", c.text);
    assert!(c.text.contains("id: \"4436-1/4436 - Car.ldr\""), "{}", c.text);
    assert!(c.text.contains("3 renders follow, in the same order."), "{}", c.text);

    let c = client
        .call("official_models", json!({ "words": "car", "kind": "boat" }))
        .await;
    assert!(c.is_error);
    assert_eq!(c.envelope["error"]["code"], "PARAM_INVALID");

    let c = client
        .call("start_from", json!({ "model": "4436-1/4436 - Car.ldr" }))
        .await;
    assert!(!c.is_error, "{}", c.envelope);
    assert_eq!(c.envelope["data"]["parts"], 61);
    assert!(
        c.text
            .starts_with("model.py now builds 4436-1 Patrol Car's Car: 61 parts in "),
        "{}",
        c.text
    );
    assert!(
        c.text.contains("Credit: Based on LEGO set 4436-1 Patrol Car"),
        "{}",
        c.text
    );
    let c = client.call("run_model", json!({})).await;
    assert!(!c.is_error, "{}", c.envelope);
    assert_eq!(c.envelope["data"]["parts"], 61);

    let c = client
        .call("start_from", json!({ "model": "4436-1/nothing.ldr" }))
        .await;
    assert!(c.is_error);
    assert_eq!(c.envelope["error"]["code"], "PARAM_INVALID");
}

/// set_parts (E11, D-65): the vehicle sets matching the words since a year, newest first, and the parts they use by
/// group with set counts and colors, from each set's newest inventory, spares left out; a set with no vehicle part and
/// one before `since` don't count; bad values are PARAM_INVALID.
#[tokio::test]
async fn set_parts_tool() {
    let client = connect_with(None, emmet_it::shared_data_with_vehicle_sets()).await;
    assert_matches_committed(&client, "set_parts");

    let c = client
        .call("set_parts", json!({ "words": "pickup", "family": "city" }))
        .await;
    assert!(!c.is_error, "{}", c.envelope);
    let d = &c.envelope["data"];
    assert_eq!(
        d["sets"], 2,
        "2019 and 2021; the 2016 one is before 2018, the stand has no vehicle part: {d}"
    );
    assert_eq!(d["newest"][0]["set"], "990001-1");
    assert_eq!(
        d["newest"][1]["name"], "Pick-Up Truck",
        "a hyphen inside a word joins it"
    );
    assert_eq!(d["newest"][0]["theme"], "City");
    let group = |g: &str| -> Vec<(String, u64, Vec<String>)> {
        d["groups"]
            .as_array()
            .unwrap()
            .iter()
            .find(|x| x["group"] == g)
            .unwrap_or_else(|| panic!("no {g} group: {d}"))["parts"]
            .as_array()
            .unwrap()
            .iter()
            .map(|p| {
                (
                    p["id"].as_str().unwrap().to_string(),
                    p["sets"].as_u64().unwrap(),
                    p["colors"]
                        .as_array()
                        .unwrap()
                        .iter()
                        .map(|c| c.as_str().unwrap().to_string())
                        .collect(),
                )
            })
            .collect()
    };
    assert_eq!(
        group("windscreens and windows"),
        [("92583".into(), 2, vec!["Trans-Clear".into()])]
    );
    assert_eq!(
        group("doors and pillars"),
        [("32028".into(), 2, vec!["Black".into(), "Red".into()])]
    );
    assert_eq!(
        group("fenders and wheels")
            .iter()
            .map(|p| p.0.as_str())
            .collect::<Vec<_>>(),
        ["50745", "98282"]
    );
    assert_eq!(group("hoods and roofs")[0].0, "93273");
    let body = group("body");
    assert_eq!(
        body.len(),
        1,
        "the spare 3024 and the first inventory's 3001 are left out: {body:?}"
    );
    assert_eq!(body[0].0, "3023b", "listed by its LDraw id");
    assert!(
        c.text.starts_with("2 vehicle sets since 2018 in city match \"pickup\""),
        "{}",
        c.text
    );
    assert!(c.text.contains("from Rebrickable"), "{}", c.text);

    let c = client
        .call("set_parts", json!({ "words": "pickup", "since": 2015 }))
        .await;
    assert_eq!(c.envelope["data"]["sets"], 3, "{}", c.envelope);

    let c = client
        .call("set_parts", json!({ "words": "pickup", "family": "friends" }))
        .await;
    assert!(!c.is_error);
    assert_eq!(c.envelope["data"]["sets"], 0);
    assert!(c.text.contains("No vehicle set since 2018 in friends"), "{}", c.text);

    for bad in [
        json!({ "words": "pickup", "family": "all" }),
        json!({ "words": "pickup", "since": 2014 }),
        json!({ "words": "pickup", "limit": 21 }),
        json!({ "words": "the" }),
    ] {
        let c = client.call("set_parts", bad.clone()).await;
        assert!(c.is_error, "{bad}");
        assert_eq!(c.envelope["error"]["code"], "PARAM_INVALID", "{bad}");
    }
}

/// A PNG's width and height, from its IHDR.
fn png_size(bytes: &[u8]) -> (u32, u32) {
    assert_eq!(&bytes[..8], b"\x89PNG\r\n\x1a\n", "a PNG");
    let be = |i: usize| u32::from_be_bytes(bytes[i..i + 4].try_into().unwrap());
    (be(16), be(20))
}

/// With no app open, highlight says so instead of failing.
#[tokio::test]
async fn highlight() {
    let dir = project("scene-colors");
    let client = connect(Some(&dir)).await;
    assert_matches_committed(&client, "highlight");
    let c = client.call("highlight", json!({ "ids": ["p1"] })).await;
    assert!(!c.is_error, "{}", c.envelope);
    assert_eq!(c.envelope["data"]["delivered"], false);
    assert!(c.text.starts_with("Emmet app not open"), "{}", c.text);
}

/// camera and selection ask the open app about this project (4B): the view to turn to, and what the user picked. With
/// no app, they say so; a view the viewer doesn't have is a usage error.
#[tokio::test]
async fn camera_and_selection() {
    let data = temp_dir("mcp-camera");
    let dir = project("scene-colors");
    let root = emmet_core::fsx::canonical(&dir).unwrap().display().to_string();
    let seen = std::sync::Arc::new(std::sync::Mutex::new(vec![]));
    let log = seen.clone();
    let _bus = emmet_bus::Server::start(&emmet_core::data::DataDir::at(&data), move |msg| {
        log.lock().unwrap().push(msg.clone());
        match msg {
            emmet_bus::Message::Camera { project, view } if project == root => emmet_bus::Reply {
                delivered: true,
                camera: Some(json!({ "view": view.unwrap_or_else(|| "iso".into()) })),
                ..Default::default()
            },
            emmet_bus::Message::Selection { project } if project == root => emmet_bus::Reply {
                delivered: true,
                camera: Some(json!({ "view": "front" })),
                selected: vec!["p1".into(), "p2".into()],
                ..Default::default()
            },
            _ => emmet_bus::Reply::undelivered("that project isn't open in Emmet"),
        }
    })
    .unwrap();
    let client = connect_with(Some(&dir), &data).await;
    for name in ["camera", "selection"] {
        assert_matches_committed(&client, name);
    }
    let c = client.call("camera", json!({ "view": "Top" })).await;
    assert_eq!(c.envelope["data"]["view"], "top", "{}", c.envelope);
    assert!(matches!(&seen.lock().unwrap()[0], emmet_bus::Message::Camera { view: Some(v), .. } if v == "top"));
    let c = client.call("selection", json!({})).await;
    assert_eq!(c.envelope["data"]["selected"], json!(["p1", "p2"]));
    assert_eq!(c.text, "The viewer shows the front view. Selected (2): p1, p2.");
    let c = client.call("camera", json!({ "view": "underneath" })).await;
    assert!(c.is_error);
    assert_eq!(c.envelope["error"]["code"], "PARAM_INVALID");
    assert_eq!(seen.lock().unwrap().len(), 2, "a bad view never reaches the app");

    let client = connect(Some(&dir)).await;
    let c = client.call("selection", json!({})).await;
    assert_eq!(c.envelope["data"]["delivered"], false);
    assert!(c.text.starts_with("Emmet app not open"), "{}", c.text);
}

/// save_version saves the sources as a named version the app lists, as the user's own (never pruned with Emmet's).
#[tokio::test]
async fn save_version_tool() {
    let dir = project("scene-colors");
    let client = connect(Some(&dir)).await;
    assert_matches_committed(&client, "save_version");
    let c = client
        .call(
            "save_version",
            json!({ "name": "Before the steeper roof", "note": "the roof is next" }),
        )
        .await;
    assert!(!c.is_error, "{}", c.envelope);
    assert_eq!(c.envelope["data"]["name"], "Before the steeper roof");
    assert_eq!(c.envelope["data"]["auto"], false);
    assert_eq!(c.text, "Saved version 1: Before the steeper roof.");
    let p = emmet_core::project::Project::find(Some(&dir)).unwrap();
    let saved = emmet_core::versions::get(&p, 1).unwrap();
    assert_eq!(saved.note.as_deref(), Some("the roof is next"));
    assert_eq!(
        std::fs::read(dir.join("history").join(&saved.dir).join("model.py")).unwrap(),
        std::fs::read(dir.join("model.py")).unwrap()
    );
}

/// A finding id highlights the finding's parts; one that build/validation.json doesn't have is a usage error.
#[tokio::test]
async fn highlight_a_finding() {
    let dir = project("broken-collision");
    let client = connect(Some(&dir)).await;
    let v = client.call("validate", json!({})).await;
    assert_eq!(v.envelope["data"]["findings"][0]["id"], "F-0001");
    let c = client.call("highlight", json!({ "finding": "F-0001" })).await;
    assert!(!c.is_error, "{}", c.envelope);
    assert_eq!(c.envelope["data"]["delivered"], false, "no app is open");
    let c = client.call("highlight", json!({ "finding": "F-0099" })).await;
    assert!(c.is_error);
    assert_eq!(c.envelope["error"]["code"], "PARAM_INVALID");
    assert!(c.text.contains("F-0099"), "{}", c.text);
}

/// validate: counts and findings with ids, source lines, and hints, errors first; the text reads like a compiler's
/// error list and points at build/validation.json.
#[tokio::test]
async fn validate_tool() {
    let dir = project("broken-floating");
    let client = connect(Some(&dir)).await;
    assert_matches_committed(&client, "validate");
    let c = client.call("validate", json!({})).await;
    assert!(!c.is_error, "{}", c.envelope);
    let data = &c.envelope["data"];
    assert_eq!(data["total"], 1);
    assert_eq!(data["clean"], false);
    assert_eq!(data["counts_by_rule"], json!({ "floating": 1 }));
    assert_eq!(data["findings"][0]["parts"], json!(["tower/2", "tower/cap"]));
    assert_eq!(
        data["findings"][0]["source"][0],
        json!({ "file": "model.py", "line": 11 })
    );
    insta::assert_snapshot!(c.text);
    assert!(dir.join("build/validation.json").is_file());
    let c = client.call("validate", json!({ "rules": ["collision"] })).await;
    assert_eq!(c.envelope["data"]["total"], 0);
    // Only collision ran, so the floating group is unseen: the summary doesn't call the model clean.
    assert_eq!(
        c.text,
        "No collision findings. Only those rules were checked: validate with no rules to check them all."
    );
    assert_eq!(c.envelope["data"]["only"], json!(["collision"]));
    let c = client.call("validate", json!({ "rules": ["wobbly"] })).await;
    assert!(c.is_error);
    assert_eq!(c.envelope["error"]["code"], "PARAM_INVALID");

    // Warnings only: the header counts them, and the next step says there are no errors.
    let dir = project("broken-step-size");
    let client = connect(Some(&dir)).await;
    let c = client.call("validate", json!({})).await;
    assert!(
        c.text.starts_with("1 warning: 1 step_size.\nF-0001 warning step_size "),
        "{}",
        c.text
    );
    assert!(
        c.text
            .ends_with(" No errors: fix the warnings that matter for this build."),
        "{}",
        c.text
    );
}

/// bom: part × color × quantity with totals, the most-used lines first.
#[tokio::test]
async fn bom_tool() {
    let dir = project("broken-floating");
    let client = connect(Some(&dir)).await;
    assert_matches_committed(&client, "bom");
    let c = client.call("bom", json!({})).await;
    assert!(!c.is_error, "{}", c.envelope);
    let data = &c.envelope["data"];
    assert_eq!(data["totals"], json!({ "pieces": 4, "lines": 3, "parts": 3 }));
    assert_eq!(data["lines"][0]["part"], "3001");
    assert_eq!(data["lines"][0]["qty"], 2);
    assert_eq!(data["lines"][0]["color_name"], "Red");
    insta::assert_snapshot!(c.text);
}

#[tokio::test]
async fn steps_tool() {
    let dir = project("submodel-x4");
    let client = connect(Some(&dir)).await;
    assert_matches_committed(&client, "steps");
    let c = client.call("steps", json!({})).await;
    assert!(!c.is_error, "{}", c.envelope);
    let data = &c.envelope["data"];
    assert_eq!(data["steps"][1]["submodels"][0]["count"], 4);
    assert_eq!(data["submodels"][0]["count"], 4);
    insta::assert_snapshot!(c.text);
}

#[tokio::test]
async fn technique_tool() {
    let client = connect(None).await;
    assert_matches_committed(&client, "technique");
    // No arguments: every job with its approaches, every technique once.
    let c = client.call("technique", json!({})).await;
    assert!(!c.is_error, "{}", c.envelope);
    let jobs = c.envelope["data"]["jobs"].as_array().unwrap();
    let listed: usize = jobs.iter().map(|j| j["techniques"].as_array().unwrap().len()).sum();
    assert_eq!(listed, emmet_core::python::TECHNIQUES.len());
    assert!(c.text.contains("\nroof ("), "{}", c.text);
    // A job: all its approaches together, each with its family, scale, and style.
    let c = client
        .call("technique", json!({ "job": "roofs", "style": "medieval" }))
        .await;
    assert!(!c.is_error, "{}", c.envelope);
    let jobs = c.envelope["data"]["jobs"].as_array().unwrap();
    assert_eq!(jobs.len(), 1, "{}", c.envelope);
    let roofs: Vec<&str> = jobs[0]["techniques"]
        .as_array()
        .unwrap()
        .iter()
        .map(|t| t["name"].as_str().unwrap())
        .collect();
    assert!(
        roofs.contains(&"plate_shingle_roof") && roofs.contains(&"gable_roof"),
        "{roofs:?}"
    );
    assert!(
        !roofs.contains(&"stepped_plank_roof"),
        "a video game roof isn't medieval: {roofs:?}"
    );
    assert!(c.text.contains("plate_shingle_roof: "), "{}", c.text);
    let c = client.call("technique", json!({ "job": "rooof" })).await;
    assert!(c.is_error);
    assert!(
        c.envelope["error"]["hint"].as_str().unwrap().contains("'roof'"),
        "{}",
        c.envelope
    );
    let c = client.call("technique", json!({ "name": "track_curve" })).await;
    assert!(!c.is_error, "{}", c.envelope);
    assert_eq!(c.envelope["data"]["technique"]["parts"], json!(["53400"]));
    assert!(c.text.contains("m.use(\"track_curve\""), "{}", c.text);
    let c = client.call("technique", json!({ "name": "gable_rof" })).await;
    assert!(c.is_error);
    assert_eq!(c.envelope["error"]["code"], "PARAM_INVALID");
    assert!(
        c.envelope["error"]["hint"].as_str().unwrap().contains("'gable_roof'"),
        "{}",
        c.envelope
    );
}

#[tokio::test]
async fn guide_tool() {
    let client = connect(None).await;
    assert_matches_committed(&client, "guide");
    // Outside a project there are no build settings: the list, and what to do.
    let c = client.call("guide", json!({})).await;
    assert!(!c.is_error, "{}", c.envelope);
    assert!(
        c.envelope["data"]["list"].as_array().unwrap().len() >= 19,
        "{}",
        c.envelope
    );
    assert!(c.text.contains("No size or style is set"), "{}", c.text);
    let c = client.call("guide", json!({ "name": "Voxel" })).await;
    assert!(!c.is_error, "{}", c.envelope);
    assert_eq!(c.envelope["data"]["guides"][0]["name"], "blocky");
    assert!(c.text.starts_with("# Blocky"), "{}", c.text);
    // In a project, the guides for its build settings.
    let dir = temp_dir("mcp-guide").join("p");
    let (v, code) = emmet_json(&["new", "--template", "empty", dir.to_str().unwrap()]);
    assert_eq!(code, 0, "{v}");
    let toml = std::fs::read_to_string(dir.join("emmet.toml")).unwrap();
    std::fs::write(dir.join("emmet.toml"), format!("{toml}\n[build]\nscale = \"Micro\"\n")).unwrap();
    let inside = connect(Some(&dir)).await;
    let c = inside.call("guide", json!({})).await;
    assert!(!c.is_error, "{}", c.envelope);
    assert_eq!(c.envelope["data"]["guides"][0]["name"], "micro", "{}", c.envelope);
    let c = client.call("guide", json!({ "name": "blockey" })).await;
    assert!(c.is_error);
    assert_eq!(c.envelope["error"]["code"], "PARAM_INVALID");
    assert!(
        c.envelope["error"]["hint"].as_str().unwrap().contains("'blocky'"),
        "{}",
        c.envelope
    );
}

/// With `--session` (the app's chat), a tool result starts with what the user just said (D-33): `user_notes` in the
/// envelope, which still matches the tool's output schema, and a first text line. Without it, no notes.
#[tokio::test]
async fn a_session_tool_result_carries_the_users_notes() {
    let data = temp_dir("mcp-notes");
    let _bus = emmet_bus::Server::start(&emmet_core::data::DataDir::at(&data), |msg| match msg {
        emmet_bus::Message::Notes { session } if session == "s1" => emmet_bus::Reply {
            delivered: true,
            answer: Some(json!([{ "id": "n1", "text": "Make it blue", "at": "2026-10-25T12:00:00.000Z" }])),
            ..Default::default()
        },
        _ => emmet_bus::Reply::undelivered("not this session"),
    })
    .unwrap();
    let none = temp_dir("mcp-notes-none");
    let client = connect_as(Some(&none), &data, Some("s1")).await;
    let c = client.call("get_params", json!({})).await;
    assert_eq!(c.envelope["user_notes"][0]["text"], "Make it blue");
    assert!(c.text.starts_with("The user just said: \"Make it blue\""), "{}", c.text);
    assert_eq!(
        c.envelope["error"]["code"], "PROJECT_NOT_FOUND",
        "the result itself is unchanged"
    );

    let client = connect_as(Some(&none), &data, None).await;
    let c = client.call("get_params", json!({})).await;
    assert!(c.envelope.get("user_notes").is_none());
}

/// The doctrine and the DSL vocabulary (plan section 10): what `emmet rules` and `emmet api` print, as plain text,
/// which an agent reads once before it builds.
#[tokio::test]
async fn rules_and_api_return_the_doctrine_and_the_dsl() {
    let client = connect(None).await;
    for (tool, cli, starts) in [
        ("rules", "rules", "# Emmet doctrine"),
        ("api", "api", "# emmet_dsl API"),
    ] {
        let params = CallToolRequestParams::new(tool.to_string()).with_arguments(serde_json::Map::new());
        let r: CallToolResult = client.service.call_tool(params).await.expect("tools/call");
        let text = r.content[0].as_text().unwrap().text.clone();
        assert!(text.starts_with(starts), "{tool}: {text}");
        let out = emmet().arg(cli).output().unwrap();
        assert_eq!(
            String::from_utf8_lossy(&out.stdout).trim_end(),
            text.trim_end(),
            "emmet {cli} prints the same"
        );
        let committed: Value = serde_json::from_str(
            &std::fs::read_to_string(repo().join(format!("docs/spec/mcp/{tool}.schema.json"))).unwrap(),
        )
        .unwrap();
        let listed = client.tools.iter().find(|t| t.name == tool).unwrap();
        assert_eq!(committed["input"], Value::Object((*listed.input_schema).clone()));
    }
    let doctrine = emmet().arg("rules").output().unwrap();
    let doctrine = String::from_utf8_lossy(&doctrine.stdout);
    for must in [
        "Adapt, don't invent",
        "Build in visible stages",
        "Run → validate → render → fix",
        "Show a draft in the first minute",
        "Don't design the whole model before you write any of it",
        "Keep it lean",
        "Lean means few tool calls, never few parts",
        "Finished, not basic",
        "Match the photo's detail",
        "Real parts for real things",
        "Build like an expert",
        "Sized for the figure",
        "never write it",
        "Say numbers",
        "ask_user",
        "user_notes",
        "2,000 parts",
        "one tip per reply",
        "Building from a photo",
        "asking for a photo from the side",
    ] {
        assert!(
            doctrine.to_lowercase().contains(&must.to_lowercase()),
            "the doctrine covers {must}"
        );
    }
}

#[test]
fn mcp_schemas_are_fresh() {
    // The committed docs/spec/mcp/*.schema.json are what `emmet mcp --write-schemas` writes now.
    let fresh = temp_dir("schemas");
    let out = emmet().arg("mcp").arg("--write-schemas").arg(&fresh).output().unwrap();
    assert!(out.status.success());
    let committed = repo().join("docs/spec/mcp");
    let names = |d: &Path| {
        let mut v: Vec<String> = std::fs::read_dir(d)
            .unwrap()
            .map(|e| e.unwrap().file_name().to_string_lossy().into_owned())
            .collect();
        v.sort();
        v
    };
    assert_eq!(
        names(&committed),
        names(&fresh),
        "run `emmet mcp --write-schemas docs/spec/mcp`"
    );
    for name in names(&fresh) {
        let a = std::fs::read_to_string(fresh.join(&name)).unwrap();
        let b = std::fs::read_to_string(committed.join(&name))
            .unwrap()
            .replace("\r\n", "\n");
        assert!(
            a == b,
            "docs/spec/mcp/{name} is stale: run `emmet mcp --write-schemas docs/spec/mcp`"
        );
    }
}

#[test]
fn the_schema_validator_catches_mistakes() {
    // The contract tests lean on emmet_it::schema, so it has to fail when it should.
    let schema = json!({
        "type": "object",
        "required": ["ok", "parts"],
        "properties": {
            "ok": { "type": "boolean" },
            "parts": { "type": "array", "items": { "$ref": "#/$defs/Part" }, "maxItems": 2 },
            "size": { "anyOf": [{ "$ref": "#/$defs/Size" }, { "type": "null" }] }
        },
        "$defs": {
            "Part": { "type": "object", "required": ["id"], "properties": { "id": { "type": "string" } } },
            "Size": { "type": "object", "properties": { "x": { "type": "number" } } }
        }
    });
    assert!(
        validate(
            &schema,
            &json!({ "ok": true, "parts": [{ "id": "3001" }], "size": null })
        )
        .is_empty()
    );
    let bad = validate(
        &schema,
        &json!({ "ok": "yes", "parts": [{ "id": 3001 }, {}, {}], "size": { "x": "1" } }),
    );
    let text = bad.join("\n");
    for want in [
        "$.ok: expected boolean",
        "$.parts[0].id: expected string",
        "$.parts[1]: missing required 'id'",
        "3 items is too many",
        "$.size: matches 0 of the anyOf",
    ] {
        assert!(text.contains(want), "missing '{want}' in:\n{text}");
    }
    assert_eq!(
        validate(&schema, &json!({ "ok": true }))[0],
        "$: missing required 'parts'"
    );
}
