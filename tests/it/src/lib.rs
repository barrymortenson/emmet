// SPDX-License-Identifier: AGPL-3.0-or-later
//! The harness the integration tests in `tests/` share. They run the built binaries, so `cargo build --workspace`
//! comes first (`just test` does it).
//!
//! Nothing here touches the real app data or home: every `emmet` gets `--data-dir`, and HOME (USERPROFILE and
//! APPDATA on Windows) points at the test home. CI's runner guard sets `EMMET_DATA_DIR` and `EMMET_TEST_HOME` inside
//! the runner's temp dir; locally they default to `target/it-data` and `target/it-home`.
//!
//! The shared data dir has no parts data pack, so availability reads unknown there. Tests that need the pack opt in
//! with [`shared_data_with_parts`], a second data dir next to it with the pack built from rebrickable-mini.

pub mod agents;
pub mod catalog;
pub mod chatgpt;
pub mod corpus;
pub mod schema;

use std::path::{Path, PathBuf};
use std::process::{Command, Output};
use std::sync::OnceLock;
use std::sync::atomic::{AtomicU32, Ordering};

use serde_json::Value;

pub fn repo() -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR"))
        .join("../..")
        .canonicalize()
        .expect("repo root")
}

pub fn fixture(rel: &str) -> PathBuf {
    repo().join("tests/fixtures").join(rel)
}

/// target/<profile>/, from a test (target/<profile>/deps/) or a binary (target/<profile>/).
pub fn target_dir() -> PathBuf {
    let mut dir = std::env::current_exe().expect("test exe path");
    dir.pop();
    if dir.ends_with("deps") {
        dir.pop();
    }
    dir
}

/// The `emmet` binary next to this test's own build output (target/<profile>/), or `EMMET_BIN`.
pub fn emmet_bin() -> PathBuf {
    let bin = std::env::var_os("EMMET_BIN")
        .map(PathBuf::from)
        .unwrap_or_else(|| target_dir().join(format!("emmet{}", std::env::consts::EXE_SUFFIX)));
    assert!(
        bin.exists(),
        "{} is missing; run `cargo build --workspace` first",
        bin.display()
    );
    bin
}

fn env_dir(var: &str, default: &str) -> PathBuf {
    let dir = std::env::var_os(var)
        .map(PathBuf::from)
        .unwrap_or_else(|| target_dir().parent().expect("target/").join(default));
    std::fs::create_dir_all(&dir).expect("create test dir");
    dir
}

/// The home directory every spawned process sees.
pub fn test_home() -> PathBuf {
    env_dir("EMMET_TEST_HOME", "it-home")
}

/// `emmet` with the test home, no inherited data dir, and no agent or API-key variables.
pub fn emmet() -> Command {
    let mut cmd = Command::new(emmet_bin());
    isolate(&mut cmd);
    cmd
}

/// Points HOME at the test home and drops variables a test must not inherit.
pub fn isolate(cmd: &mut Command) {
    let home = test_home();
    cmd.env("HOME", &home)
        .env("USERPROFILE", &home)
        .env("APPDATA", home.join("AppData/Roaming"));
    cmd.env("LOCALAPPDATA", home.join("AppData/Local"));
    for (key, _) in std::env::vars_os() {
        let k = key.to_string_lossy().to_uppercase();
        if k.starts_with("EMMET_") || k.contains("API_KEY") || k.contains("TOKEN") || k.starts_with("UV_") {
            cmd.env_remove(&key);
        }
    }
    // A test's new project has no seed, so its techniques build as their examples and renders do; the seed's own test
    // takes this out (E10).
    cmd.env("EMMET_NEW_SEED", "none");
}

/// A fresh, empty directory for one test under `target/it-tmp/`.
pub fn temp_dir(name: &str) -> PathBuf {
    static N: AtomicU32 = AtomicU32::new(0);
    let dir = target_dir().parent().expect("target/").join("it-tmp").join(format!(
        "{name}-{}-{}",
        std::process::id(),
        N.fetch_add(1, Ordering::SeqCst)
    ));
    let _ = std::fs::remove_dir_all(&dir);
    std::fs::create_dir_all(&dir).expect("create temp dir");
    dir
}

/// A zip of ldraw-mini laid out like the official `complete.zip` (everything under `ldraw/`), plus extra entries.
pub fn library_zip(extra: &[(&str, &[u8])]) -> Vec<u8> {
    use std::io::Write;
    let mut buf = std::io::Cursor::new(Vec::new());
    let mut zip = zip::ZipWriter::new(&mut buf);
    let opts = zip::write::SimpleFileOptions::default().compression_method(zip::CompressionMethod::Deflated);
    let root = fixture("ldraw-mini");
    let mut files = Vec::new();
    collect(&root, &root, &mut files);
    files.sort();
    for rel in files {
        zip.start_file(format!("ldraw/{rel}"), opts).expect("zip entry");
        zip.write_all(&std::fs::read(root.join(&rel)).expect("read fixture"))
            .expect("zip write");
    }
    for (name, bytes) in extra {
        zip.start_file(*name, opts).expect("zip entry");
        zip.write_all(bytes).expect("zip write");
    }
    zip.finish().expect("zip finish");
    buf.into_inner()
}

fn collect(root: &Path, dir: &Path, out: &mut Vec<String>) {
    for entry in std::fs::read_dir(dir).expect("read fixture dir") {
        let path = entry.expect("entry").path();
        if path.is_dir() {
            collect(root, &path, out);
        } else {
            out.push(path.strip_prefix(root).unwrap().to_string_lossy().replace('\\', "/"));
        }
    }
}

pub fn sha256(bytes: &[u8]) -> String {
    use sha2::Digest;
    sha2::Sha256::digest(bytes).iter().map(|b| format!("{b:02x}")).collect()
}

/// The data dir most tests share, with ldraw-mini installed from a local zip and the parts index built, once per run
/// of the test binary.
pub fn shared_library() -> &'static Path {
    static DATA: OnceLock<PathBuf> = OnceLock::new();
    DATA.get_or_init(|| {
        let data = env_dir("EMMET_DATA_DIR", "it-data");
        install_library(&data);
        data
    })
}

/// Installs ldraw-mini into `data` and builds the parts index, unless it's already there.
pub fn install_library(data: &Path) {
    let zip = library_zip(&[]);
    let installed = std::fs::read_to_string(data.join("library.json")).unwrap_or_default();
    if installed.contains(&sha256(&zip)) && data.join("parts.sqlite").exists() {
        return;
    }
    let zip_path = data.join("ldraw-mini.zip");
    std::fs::write(&zip_path, &zip).expect("write library zip");
    let out = emmet()
        .arg("--data-dir")
        .arg(data)
        .args([
            "library",
            "install",
            "--release",
            "ldraw-mini",
            "--sha256",
            &sha256(&zip),
            "--zip",
        ])
        .arg(&zip_path)
        .output()
        .expect("run emmet library install");
    assert!(out.status.success(), "library install failed: {}", text(&out));
}

/// Bootstraps Python in `data` (`emmet doctor --fix`).
fn setup_python(data: &Path) {
    let out = emmet()
        .arg("--data-dir")
        .arg(data)
        .args(["doctor", "--fix"])
        .output()
        .expect("run emmet doctor");
    assert!(out.status.success(), "doctor --fix failed: {}", text(&out));
}

/// [`shared_library`] with Python bootstrapped too (`emmet doctor --fix`).
pub fn shared_data() -> &'static Path {
    static DATA: OnceLock<PathBuf> = OnceLock::new();
    DATA.get_or_init(|| {
        let data = shared_library().to_path_buf();
        setup_python(&data);
        data
    })
}

/// The date of the test pack: rebrickable-mini's download.
pub const MINI_PACK_DATE: &str = "2026-10-24";

/// Builds a parts data pack from `tests/fixtures/rebrickable-mini` into `out` with `emmet parts-data build`, signed
/// with the fixture key, and returns the manifest.
pub fn build_mini_pack(out: &Path, date: &str) -> Value {
    build_pack(&fixture("rebrickable-mini"), out, date)
}

/// [`build_mini_pack`] from any catalog folder.
pub fn build_pack(catalog: &Path, out: &Path, date: &str) -> Value {
    let built = emmet()
        .arg("--json")
        .args(["parts-data", "build"])
        .arg(catalog)
        .arg("--out")
        .arg(out)
        .args(["--date", date, "--key"])
        .arg(fixture("parts-data/test-signing-key.der"))
        .output()
        .expect("run emmet parts-data build");
    let (v, code) = envelope(&built);
    assert_eq!(code, 0, "parts-data build failed: {v}");
    v["data"].clone()
}

/// A data dir beside the shared one, `<shared>-<suffix>`, with ldraw-mini and Python. It lasts between runs, as the
/// shared one does, so the setup is paid once.
fn data_beside(suffix: &str) -> PathBuf {
    let base = std::env::var_os("EMMET_DATA_DIR")
        .map(PathBuf::from)
        .unwrap_or_else(|| target_dir().parent().expect("target/").join("it-data"));
    let mut name = base.file_name().expect("a data dir name").to_os_string();
    name.push(format!("-{suffix}"));
    let data = base.with_file_name(name);
    std::fs::create_dir_all(&data).expect("create test dir");
    install_library(&data);
    setup_python(&data);
    data
}

/// A data dir like [`shared_data`] for the official model tests (session E7), whose own parts and index rows they add.
pub fn official_data() -> &'static Path {
    static DATA: OnceLock<PathBuf> = OnceLock::new();
    DATA.get_or_init(|| data_beside("official"))
}

/// A 1 x 1 PNG: an official model's render, for tests that mustn't fetch the OMR's.
pub const TINY_PNG: &[u8] = &[
    0x89, 0x50, 0x4E, 0x47, 0x0D, 0x0A, 0x1A, 0x0A, 0x00, 0x00, 0x00, 0x0D, 0x49, 0x48, 0x44, 0x52, 0x00, 0x00, 0x00,
    0x01, 0x00, 0x00, 0x00, 0x01, 0x08, 0x06, 0x00, 0x00, 0x00, 0x1F, 0x15, 0xC4, 0x89, 0x00, 0x00, 0x00, 0x0D, 0x49,
    0x44, 0x41, 0x54, 0x78, 0x9C, 0x63, 0x00, 0x01, 0x00, 0x00, 0x05, 0x00, 0x01, 0x0D, 0x0A, 0x2D, 0xB4, 0x00, 0x00,
    0x00, 0x00, 0x49, 0x45, 0x4E, 0x44, 0xAE, 0x42, 0x60, 0x82,
];

/// Puts an official model's file (`tests/fixtures/official/<file>`) into `data`'s official models, where start_from
/// looks before downloading, and a render for each of `renders` (OMR model ids), so a test never reaches the OMR.
pub fn seed_official(data: &Path, file: &str, renders: &[u64]) {
    let bytes = std::fs::read(fixture("official").join(file)).expect("official fixture");
    let models = data.join("official/models");
    std::fs::create_dir_all(&models).expect("create official/models");
    // Tests seed while others read: a file that's there is left alone, and a new one appears whole (by rename).
    let put = |path: PathBuf, bytes: &[u8]| {
        if std::fs::read(&path).is_ok_and(|b| b == bytes) {
            return;
        }
        // Unique per call: tests in this process seed the same file from several threads at once.
        static SEEDS: AtomicU32 = AtomicU32::new(0);
        let tmp = path.with_extension(format!(
            "{}-{}.tmp",
            std::process::id(),
            SEEDS.fetch_add(1, Ordering::SeqCst)
        ));
        std::fs::write(&tmp, bytes).expect("seed");
        std::fs::rename(&tmp, &path).expect("seed");
    };
    put(models.join(format!("{}.mpd", sha256(&bytes))), &bytes);
    let dir = data.join("official/renders");
    std::fs::create_dir_all(&dir).expect("create official/renders");
    for id in renders {
        put(dir.join(format!("{id}.png")), TINY_PNG);
    }
}

/// Seeds `data` for the official replays (session E7): 4436-1's file, and a render for each model a search for
/// "patrol car" vehicles returns, three of them, so the agent's official_models and start_from never reach the OMR.
pub fn seed_patrol_car(data: &Path) {
    let q = emmet_core::official::Query {
        words: "patrol car".into(),
        kind: Some("vehicle".into()),
        width: None,
        length: None,
        limit: 3,
        runnable: true,
        seed: None,
    };
    let cat = emmet_core::official::catalog().expect("the catalog");
    let ids: Vec<u64> = emmet_core::official::search(&q)
        .expect("search")
        .iter()
        .map(|f| cat.get(&f.id).expect("listed").1.model_id)
        .collect();
    seed_official(data, "4436-1.mpd", &ids);
}

/// A data dir like [`shared_data`] whose bus nothing holds. The agent tests' hub (agents.rs) keeps a bus on the shared
/// data dir for the whole test binary, and `emmet eval` refuses a data dir with a bus, since it answers on its own.
pub fn eval_data() -> &'static Path {
    static DATA: OnceLock<PathBuf> = OnceLock::new();
    DATA.get_or_init(|| data_beside("eval"))
}

/// A second shared data dir like [`shared_data`] (ldraw-mini and Python), plus the parts data pack built from
/// rebrickable-mini and installed through its signature check: for the tests that opt in to availability.
pub fn shared_data_with_parts() -> &'static Path {
    static DATA: OnceLock<PathBuf> = OnceLock::new();
    DATA.get_or_init(|| {
        let data = data_beside("parts");
        let pack = temp_dir("mini-pack");
        build_mini_pack(&pack, MINI_PACK_DATE);
        let out = emmet()
            .arg("--data-dir")
            .arg(&data)
            .args(["parts-data", "install"])
            .arg(&pack)
            .output()
            .expect("run emmet parts-data install");
        assert!(out.status.success(), "parts-data install failed: {}", text(&out));
        data
    })
}

/// rebrickable-mini with four made-up City sets added (E11): "Test Pickup" (2021, its second inventory the newest,
/// with a spare), "Pick-Up Truck" (2019), "Old Pickup" (2016), and "Pickup Stand" (2021, no vehicle part). Their parts
/// are ldraw-mini's; the mudguards, windscreen, and curved brick rows the cut lacks are added to parts.csv.
pub fn vehicle_catalog() -> PathBuf {
    let dir = temp_dir("vehicle-catalog");
    for entry in std::fs::read_dir(fixture("rebrickable-mini")).expect("rebrickable-mini") {
        let path = entry.expect("entry").path();
        std::fs::copy(&path, dir.join(path.file_name().unwrap())).expect("copy");
    }
    let add = |name: &str, rows: &str| {
        let path = dir.join(format!("{name}.csv"));
        let mut text = std::fs::read_to_string(&path).expect("read");
        text.push_str(rows);
        std::fs::write(&path, text).expect("write");
    };
    add(
        "parts",
        "98282,\"Wheel Arch, Mudguard 4 x 2 1/2 x 1\",36,Plastic\n\
         50745,\"Wheel Arch, Mudguard 4 x 2 1/2 x 2 with 2 x 2 Plate\",36,Plastic\n\
         92583,Windscreen 3 x 6 x 2,47,Plastic\n\
         93273,\"Brick Curved 4 x 1 Double, No Studs\",37,Plastic\n",
    );
    add(
        "sets",
        "990001-1,Test Pickup,2021,52,0\n990002-1,Pick-Up Truck,2019,52,0\n990003-1,Old Pickup,2016,52,0\n\
         990004-1,Pickup Stand,2021,52,0\n",
    );
    add(
        "inventories",
        "990010,1,990001-1\n990011,2,990001-1\n990020,1,990002-1\n990030,1,990003-1\n990040,1,990004-1\n",
    );
    add(
        "inventory_parts",
        "990010,3001,4,9,False\n\
         990011,98282,0,2,False\n990011,92583,47,1,False\n990011,32028,4,2,False\n990011,93273,4,2,False\n\
         990011,3023,4,3,False\n990011,3023,4,1,False\n990011,3024,4,1,True\n\
         990020,50745,0,2,False\n990020,92583,47,1,False\n990020,32028,0,2,False\n990020,93273,0,2,False\n\
         990020,3023,0,2,False\n\
         990030,98282,0,2,False\n990030,3069b,0,1,False\n\
         990040,3023,4,4,False\n",
    );
    dir
}

/// A data dir like [`shared_data_with_parts`] whose pack is built from [`vehicle_catalog`].
pub fn shared_data_with_vehicle_sets() -> &'static Path {
    static DATA: OnceLock<PathBuf> = OnceLock::new();
    DATA.get_or_init(|| {
        let data = data_beside("vehicle-sets");
        let pack = temp_dir("vehicle-pack");
        build_pack(&vehicle_catalog(), &pack, MINI_PACK_DATE);
        let out = emmet()
            .arg("--data-dir")
            .arg(&data)
            .args(["parts-data", "install"])
            .arg(&pack)
            .output()
            .expect("run emmet parts-data install");
        assert!(out.status.success(), "parts-data install failed: {}", text(&out));
        data
    })
}

pub fn text(out: &Output) -> String {
    format!(
        "{}{}",
        String::from_utf8_lossy(&out.stdout),
        String::from_utf8_lossy(&out.stderr)
    )
}

/// Runs `emmet --json --data-dir <shared> <args>` and returns the envelope and the exit code.
pub fn emmet_json(args: &[&str]) -> (Value, i32) {
    let out = emmet()
        .arg("--json")
        .arg("--data-dir")
        .arg(shared_data())
        .args(args)
        .output()
        .expect("run emmet");
    envelope(&out)
}

pub fn envelope(out: &Output) -> (Value, i32) {
    let v: Value =
        serde_json::from_slice(&out.stdout).unwrap_or_else(|e| panic!("stdout isn't JSON ({e}): {}", text(out)));
    (v, out.status.code().unwrap_or(-1))
}

/// Copies a project fixture (`tests/fixtures/projects/<name>`) into a fresh temp dir and trusts it.
pub fn project(name: &str) -> PathBuf {
    project_for(name, shared_data())
}

/// [`project`], trusted for the data dir `data` (trust is per data dir).
pub fn project_for(name: &str, data: &Path) -> PathBuf {
    let dir = temp_dir(name).join(name);
    copy_tree(&fixture("projects").join(name), &dir);
    let out = emmet()
        .arg("--data-dir")
        .arg(data)
        .args(["trust", "--project"])
        .arg(&dir)
        .output()
        .unwrap();
    assert!(out.status.success(), "trust failed: {}", text(&out));
    dir
}

pub fn copy_tree(from: &Path, to: &Path) {
    std::fs::create_dir_all(to).expect("create dir");
    for entry in std::fs::read_dir(from).expect("read dir") {
        let path = entry.expect("entry").path();
        let dest = to.join(path.file_name().unwrap());
        if path.is_dir() {
            copy_tree(&path, &dest);
        } else {
            std::fs::copy(&path, &dest).expect("copy file");
        }
    }
}

/// Replaces values that change from run to run or machine to machine, for snapshots: each path in `paths` (in
/// either separator style) by its label, and the envelope's timing and version.
pub fn redact(mut v: Value, paths: &[(&Path, &str)]) -> Value {
    fn walk(v: &mut Value, paths: &[(String, &str)]) {
        match v {
            Value::String(s) => {
                for (p, label) in paths {
                    *s = s.replace(p.as_str(), label).replace(&p.replace('\\', "/"), label);
                }
                *s = s.replace('\\', "/");
            }
            Value::Array(a) => a.iter_mut().for_each(|x| walk(x, paths)),
            Value::Object(o) => o.values_mut().for_each(|x| walk(x, paths)),
            _ => {}
        }
    }
    // Longest first, so a path inside another is replaced before its parent; canonical forms too (/private/var).
    let mut all: Vec<(String, &str)> = Vec::new();
    for (p, label) in paths {
        all.push((p.display().to_string(), label));
        if let Ok(c) = p.canonicalize() {
            all.push((c.display().to_string(), label));
        }
    }
    all.sort_by_key(|(p, _)| std::cmp::Reverse(p.len()));
    walk(&mut v, &all);
    if let Some(meta) = v.get_mut("meta").and_then(Value::as_object_mut) {
        for key in ["ms", "emmet", "inputs_hash"] {
            if meta.contains_key(key) {
                meta.insert(key.into(), Value::String(format!("[{key}]")));
            }
        }
    }
    v
}

/// Runs `emmet --json --data-dir <shared> <args> --project <dir>`.
pub fn emmet_in(project: &Path, args: &[&str]) -> (Value, i32) {
    emmet_in_data(shared_data(), project, args)
}

/// [`emmet_in`] with the data dir `data`.
pub fn emmet_in_data(data: &Path, project: &Path, args: &[&str]) -> (Value, i32) {
    let out = emmet()
        .arg("--json")
        .arg("--data-dir")
        .arg(data)
        .args(args)
        .arg("--project")
        .arg(project)
        .output()
        .expect("run emmet");
    envelope(&out)
}

/// Checks a render: a PNG of `size` × `size` that isn't one flat color.
pub fn check_png(png: &[u8], size: u32) {
    assert!(png.starts_with(b"\x89PNG\r\n\x1a\n"), "not a PNG");
    let width = u32::from_be_bytes(png[16..20].try_into().unwrap());
    let height = u32::from_be_bytes(png[20..24].try_into().unwrap());
    assert_eq!((width, height), (size, size), "the PNG's size");
    // One flat color compresses to a few hundred bytes at any of these sizes; a model with edges and shading to
    // more than a kilobyte (a 128 px front view of scene-colors is 1.7 KB). The E2E specs decode and compare pixels.
    assert!(png.len() > 1_000, "the PNG looks blank ({} bytes)", png.len());
}
