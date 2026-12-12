// SPDX-License-Identifier: AGPL-3.0-or-later
//! The Python runtime models run in (plan sections 04, 06, 15; D-05): uv (the bundled sidecar, or `uv` on PATH in
//! dev) creates a Python 3.13 venv in app data, and emmet installs the `emmet_dsl` wheel it builds from the sources
//! embedded in this binary, with no network. A stamp file holds the sources' hash, so a newer emmet reinstalls.

use std::io::Write;
use std::path::{Path, PathBuf};
use std::process::{Command, Stdio};
use std::time::{Duration, Instant};

use schemars::JsonSchema;
use serde::{Deserialize, Serialize};

use crate::data::DataDir;
use crate::envelope::{Error, ErrorCode, Result};
use crate::fsx::{self, write_atomic};

pub const PYTHON_VERSION: &str = "3.13";

macro_rules! dsl_files {
    ($($name:literal),* $(,)?) => {
        &[$(($name, include_str!(concat!("../../../python/emmet_dsl/src/emmet_dsl/", $name)))),*]
    };
}

/// The `emmet_dsl` package, file by file. `tests/it/tests/python.rs` checks this list against the folder.
pub const DSL_FILES: &[(&str, &str)] = dsl_files![
    "__init__.py",
    "api.py",
    "connect.py",
    "core.py",
    "emit.py",
    "errors.py",
    "frame.py",
    "ldraw.py",
    "params.py",
    "parts.py",
    "rewrite.py",
    "run.py",
    "technic.py"
];

macro_rules! technique_files {
    ($($name:literal),* $(,)?) => {
        &[$(($name, include_str!(concat!("../../../data/techniques/", $name, ".py")))),*]
    };
}

/// The technique library (data/techniques/, plan section 08), installed as `emmet_dsl.techniques`, so `m.use(name)`
/// imports it. `tests/it/tests/techniques.rs` checks this list against the folder.
pub const TECHNIQUES: &[(&str, &str)] = technique_files![
    "a_frame_tent",
    "angled_corner_door",
    "angled_display_stand",
    "angled_hull_panel",
    "angled_light_nose",
    "antenna_mast",
    "arched_entrance",
    "architecture_base",
    "armchair_and_sofa",
    "arrow_slit",
    "axle_round_stack",
    "ball_joint_arm",
    "ball_joint_compound_angle",
    "ballast_shoulder",
    "balustrade_parapet",
    "bamboo_grove",
    "banded_chimney",
    "banded_round_turret",
    "bar_clip_rail_fence",
    "bar_counter",
    "bar_spire",
    "bar_truss_brace",
    "bare_stud_greeble",
    "bartizan",
    "baseplate_road",
    "battery_case",
    "battlements",
    "bay_window",
    "beam_bow_bumper",
    "beam_spine_floor",
    "belfry_louvers",
    "bench",
    "bent_plate_arch_span",
    "bent_wall_tower",
    "bermed_wall_reveal",
    "big_round_eye",
    "bike_seat_rack",
    "birch_stud_shooter",
    "blade_sign",
    "block_beast",
    "block_column",
    "block_fence_post",
    "block_signal_mast",
    "block_tree",
    "block_water_and_falls",
    "blossom_tree",
    "bollard_row",
    "bolted_pillar",
    "bookcase",
    "bookshelf_block",
    "bracket_bond_wall",
    "bracket_side_panel",
    "bracket_tread_stair",
    "brick_built_arch",
    "brick_built_fender",
    "brick_campfire",
    "brick_cobble_hump",
    "brick_enemy",
    "brick_letters",
    "bumper_subassembly",
    "bush",
    "buttress",
    "cab_over_sleeper",
    "cab_seat",
    "cactus_column",
    "candle_mullion_arch",
    "candlestick_pillar",
    "cannon_port",
    "canopy",
    "canopy_hump",
    "canopy_on_columns",
    "car_wheels",
    "cargo_pallet",
    "cave_mouth",
    "chain_drive",
    "chamfered_door_portal",
    "checker_dither",
    "checker_light_wall",
    "cheese_slope_current_river",
    "chimney_stack",
    "chunky_kart",
    "churning_rapids",
    "city_crew_cab",
    "city_truck_front",
    "clamshell_pod",
    "clapboard_siding",
    "claw_bar_grille",
    "clear_over_color_depth_water",
    "cliff_wall",
    "climbing_ivy_trellis",
    "clip_and_tile_headlights",
    "clip_bar_upright_triangle",
    "clip_flag_awning",
    "clip_mirrors",
    "clipped_hedge",
    "cockpit_canopy",
    "color_block_facade",
    "concrete_slab_track",
    "cone_tessellated_roof",
    "console_shell",
    "contour_slab",
    "contour_terraces",
    "control_console",
    "controller_slab",
    "corbelled_balcony",
    "countershade_belly",
    "crank_winch",
    "crop_field",
    "cross_display_stand",
    "cross_gable",
    "crows_nest",
    "crt_cabinet",
    "cube_head_character",
    "cupola_crowned_corner",
    "curb_rumble_strip",
    "current_car_doors",
    "curtain_wall_glazing",
    "curved_booth",
    "curved_curb_corner",
    "curved_dormer",
    "curved_garden_path",
    "curved_hood",
    "curved_skylight",
    "curved_slope_crown_crossing",
    "curved_slope_hood",
    "curved_slope_minaret",
    "curved_slope_skin",
    "curved_wall_end",
    "curved_wedge_nose",
    "cypress",
    "dashboard_and_wheel",
    "davit_lifeboat",
    "dentil_band",
    "dirt_path",
    "display_case_counter",
    "dock_pier",
    "dome_from_quarters",
    "dome_window_hood",
    "door_frame",
    "door_hood",
    "doorstep_and_mat",
    "double_arch_colonnade",
    "downpipe",
    "drawbridge",
    "dresser_shelf",
    "eaves_fascia",
    "engine_bay_greebles",
    "engine_nozzle",
    "entrance_canopy",
    "exhaust_stack",
    "exposed_stud_stonework",
    "eyebrow_arch_hood",
    "faded_shade_mix",
    "feather_shingles",
    "fence",
    "fender_crown",
    "fern_ground_cover",
    "figure_bed",
    "fin_merlon_crenels",
    "flagstone_paving",
    "flange_plate_sandwich",
    "flared_exhaust",
    "flat_jumper_roof",
    "flip_bridge",
    "float_on_clear",
    "floor_band_bricks",
    "floor_lamp_and_candle",
    "floor_rug",
    "floppy_ear",
    "flower_bed",
    "fluted_snot_column",
    "flying_buttress_arch",
    "footbridge",
    "fountain_court",
    "four_wide_car",
    "front_bumper",
    "front_fender",
    "front_grille",
    "front_hinged_hood",
    "fur_collar_topiary",
    "gable_roof",
    "game_pipe",
    "garden_boulder",
    "garden_gate",
    "gear_pair",
    "glass_box_cab",
    "glass_double_doors",
    "glow_trim_edge",
    "gnarled_tree",
    "graduated_color_steps",
    "grand_portico_entrance",
    "grass_block",
    "grass_edge",
    "greeble_strip",
    "grille_light_cluster",
    "gutter_drain_inlet",
    "half_plate_sheer_hull",
    "half_roof_hinge",
    "half_round_pillar_frame",
    "half_timber_band",
    "handlebars",
    "hang_on_side_panel",
    "hangar_chevron_floor",
    "hanging_emblem_sign",
    "hanging_planter",
    "hatch_on_hinge",
    "headlights",
    "hearth_fireplace",
    "hillside",
    "hinge_plate_triple_wall",
    "hinge_polygon_plate_ring",
    "hinge_polygon_tower",
    "hinge_roof",
    "hinged_limb",
    "hinged_quarter_turn_stair",
    "hinged_tailgate",
    "hinged_windscreen",
    "hip_roof",
    "hollow_drop_chimney",
    "hover_stand",
    "inset_motif_cornice",
    "interior_arch_doorway",
    "inverted_arch_pediment",
    "inverted_arch_wheel_well",
    "inverted_cornice",
    "inverted_curve_chin",
    "ironwork_roof_railing",
    "irregular_stone_wall",
    "item_block",
    "item_launcher",
    "jettied_floor",
    "jumper_offset",
    "jumper_rail_buffer_stop",
    "jumper_tread_stair",
    "kickstand",
    "kitchen_counter",
    "ladder_plate_blinds",
    "lamp_post",
    "lancet_window",
    "landing_leg",
    "landing_zone",
    "large_display_wheel",
    "lattice_screen_fence",
    "lattice_shopfront",
    "lattice_skirt_foundation",
    "lattice_tower",
    "lava_inset",
    "lawn_with_plant_sockets",
    "layered_conifer",
    "layered_plate_cap",
    "layered_plate_taper_hull",
    "lean_to_awning",
    "lift_arm_linkage",
    "lift_off_floor",
    "lift_off_roof_seat",
    "lift_off_window_cab",
    "liftarm_ladder_frame",
    "light_bar",
    "lily_and_reeds",
    "lineside_cable_trough",
    "lit_window_panel",
    "locked_technic_beam",
    "loft_half_floor",
    "log_bow_wall",
    "low_car_base",
    "machicolation",
    "mansard_module",
    "masonry_wall",
    "mast_and_yard",
    "micro_boat",
    "micro_house_on_wall",
    "micro_tower",
    "micro_traffic",
    "micro_tree_cluster",
    "micropolis_block",
    "mini_dormer",
    "mixed_shape_tile_cobble_walk",
    "modern_shop_window",
    "modern_street_lamp",
    "module_link_block",
    "mossy_stone_block",
    "motorbike_frame",
    "mowed_pitch",
    "mudguard_wedge_nose",
    "mudguard_wheel_arch",
    "muzzle_and_nose",
    "neon_sign_on_arms",
    "oars",
    "offroad_fender_flare",
    "one_stud_angled_bay",
    "open_stair_element",
    "organic_ground_outline",
    "ornate_lamp_post",
    "overgrown_siding",
    "overlap_tile_roof",
    "paired_colonnade",
    "palm_tree",
    "panel_garage_door",
    "panel_pilaster",
    "panel_rust_patches",
    "pebbled_round_plate_rock",
    "pillar_flanked_door",
    "pine_tree",
    "pinnacle_stack",
    "pinned_technic_brick_hull",
    "pinwheel_tile_paving",
    "pipe_column_cluster",
    "pixel_mosaic_panel",
    "plank_and_stone_wall",
    "plank_deck",
    "plank_door",
    "plank_floor",
    "plaster_with_exposed_stones",
    "plate_girder_span",
    "plate_shingle_roof",
    "plate_stack_truss_legs",
    "platform_edge",
    "pleated_seat",
    "pointed_buttress_strip",
    "pole_street_sign",
    "polka_dot_cube",
    "pond",
    "pontoon_curved_brick_fender",
    "porch_posts",
    "portcullis",
    "porthole_band",
    "portholes",
    "posable_neck_ball",
    "potted_plant",
    "printed_tile_plaque",
    "pyramid_pedestal",
    "pyramid_spire_tower",
    "quarter_cut_tile_inlay",
    "quarter_tile_headlights",
    "quoin_corner",
    "racing_scale_base",
    "radar_dish",
    "radial_spoke_saucer",
    "ragged_ballast_spill",
    "rail_plate_rocker",
    "raised_module_base",
    "raked_seating_panel",
    "rear_spoiler",
    "recessed_glow_panel",
    "rectangle_trick_diagonal",
    "reed_stalks",
    "removable_soft_top",
    "revolving_door",
    "ribbed_hip_roof",
    "ribbed_side_panel",
    "ridge_cap",
    "ring_light_grille",
    "rippled_round_stud_stream",
    "river",
    "road_plate_lane_dressing",
    "rock_facet",
    "rock_mosaic_panel",
    "rock_outcrop",
    "rock_spire",
    "rolled_sill",
    "roof_cresting",
    "roof_dormer",
    "roof_eaves_overhang_frame",
    "roof_hatch",
    "roof_light_bar",
    "roof_rack_cargo",
    "rooftop_hvac_units",
    "rose_window_ring",
    "rotating_platform",
    "rough_stone_ledge",
    "round_bastion",
    "round_brick_ridge",
    "round_brick_rod_roof",
    "round_corner_bay",
    "round_deck_dome",
    "round_funnel",
    "round_plate_cylinder_column",
    "round_tail_light_cluster",
    "round_tile_cobble_road",
    "round_tower",
    "round_window",
    "round_window_frame",
    "rounded_building_corner",
    "rounded_cab_roof",
    "rounded_car_end",
    "rounded_column",
    "rounded_pier_nose",
    "rounded_tail",
    "rounded_truck_nose",
    "rudder_hinge",
    "rusticated_stone_pilaster",
    "saucer_petal_panels",
    "scalloped_awning",
    "scattered_tile_grime",
    "seasonal_hinged_branch_tree",
    "ship_hull",
    "shipping_container",
    "shop_window",
    "shuttered_window",
    "side_stud_eyes",
    "side_stud_lights",
    "side_vent_grille",
    "side_wall_billboard",
    "sidewalk",
    "sideways_box_frame",
    "sideways_brick_curved_roof",
    "sideways_chimney_column",
    "sideways_curved_slope_hull",
    "sideways_frame_strip_window",
    "signboard_beam",
    "sill_cheese_rocker",
    "six_wide_truck_cab",
    "skyline_depth_rows",
    "slender_column_capital",
    "sliding_glass_door",
    "slope_hood_small_window",
    "smoking_chimney_plume",
    "smooth_display_base",
    "smooth_side_stripe",
    "snot_core",
    "snot_masonry_quoins",
    "snot_panel",
    "snot_side_skirt",
    "snow_cap",
    "snow_drift_edge",
    "solar_panel",
    "speckled_block_wall",
    "speed_champions_cab",
    "speed_champions_chassis",
    "speed_champions_nose",
    "sphere_from_caps",
    "spiral_dish_stack",
    "spliced_chassis",
    "stacked_plate_crag",
    "stacked_plate_stained_glass",
    "stacked_plate_tail_lights",
    "stacked_traffic_signal",
    "staggered_curved_slope_roof",
    "stairs",
    "start_gantry",
    "statuette_group",
    "stave_cylinder",
    "steep_nave_roof",
    "steering_rack",
    "stepped_block_terrain",
    "stepped_chimney_with_pots",
    "stepped_curve_hull",
    "stepped_plank_roof",
    "stepped_tower_setbacks",
    "stepping_stones",
    "stick_torch",
    "stone_lantern",
    "storefront_pilasters",
    "street_cart",
    "street_furniture",
    "striated_sideways_slope_rock",
    "string_course",
    "striped_awning",
    "studs_out_shop_sign",
    "studs_up_snow_roof",
    "sunken_pond_bank",
    "surf_line",
    "suspension_fork",
    "swingarm_shock",
    "table_and_chairs",
    "tail_lights",
    "tapered_deck",
    "tapered_hood_wedges",
    "tapered_tower_cap",
    "technic_brace",
    "technic_brick_ring_chassis",
    "technic_pin_hinge",
    "technic_plate_spiral_stair",
    "technic_spine",
    "teeth_row",
    "thick_wall",
    "tile_brick_texture",
    "tile_ramp_level_crossing",
    "tile_sleeper_retie",
    "tile_stripe_shingles",
    "tiled_bed_with_rails",
    "tiled_floor",
    "tiled_low_arch",
    "tiled_pond_water",
    "tiled_roof_panel",
    "tiled_sidewalk_curb",
    "tilting_hood",
    "timber_frame_panels",
    "torch_sconce",
    "tow_hitch_exhaust",
    "tow_truck_bed",
    "tower_crown",
    "tower_setback_plinth",
    "tower_side_fins",
    "track_curve",
    "track_straight_run",
    "track_switch",
    "trailer_hitch",
    "train_carriage",
    "tree",
    "triangle_tile_floor",
    "truck_spine_chassis",
    "turned_post_porch",
    "turntable_angle",
    "turret",
    "twin_arched_window",
    "two_door_truck_cab",
    "two_story_color_split",
    "two_tone_band_side",
    "two_tone_masonry",
    "two_tone_waterline_hull",
    "upright_piano",
    "van_windscreen_front",
    "vegetable_patch",
    "vent_fins",
    "vintage_chassis",
    "vintage_fenders",
    "vintage_radiator",
    "wainscot_split_wall",
    "wall_banner",
    "wall_lamp_bracket",
    "wall_picture_and_clock",
    "wall_shelf",
    "wall_top_cornice",
    "wall_top_tie",
    "wall_vent",
    "warm_mixed_tile_floor",
    "water_tile_field",
    "waterfall",
    "wedge_wing",
    "white_ashlar_wall",
    "window_band",
    "window_box",
    "window_flower_box",
    "window_frame",
    "window_hood",
    "window_sill",
    "window_surround_frame",
    "windscreen",
    "wing_plate_porch_roof",
    "wood_stove",
    "wooden_hoarding",
    "woodpile",
    "worm_drive",
    "wrought_iron_railing",
];

/// `__version__` from the embedded `__init__.py`.
pub fn dsl_version() -> &'static str {
    let init = DSL_FILES[0].1;
    init.lines()
        .find_map(|l| l.strip_prefix("__version__ = \"").and_then(|r| r.strip_suffix('"')))
        .expect("emmet_dsl/__init__.py sets __version__")
}

/// Every file the wheel installs under `emmet_dsl/`: the package, then `techniques/`.
fn package_files() -> Vec<(String, &'static str)> {
    let mut files: Vec<(String, &'static str)> = DSL_FILES.iter().map(|(n, t)| (n.to_string(), *t)).collect();
    files.push(("techniques/__init__.py".into(), TECHNIQUES_INIT));
    files.extend(TECHNIQUES.iter().map(|(n, t)| (format!("techniques/{n}.py"), *t)));
    files
}

const TECHNIQUES_INIT: &str = "# SPDX-License-Identifier: Apache-2.0\n\"\"\"Emmet's technique library (data/techniques/ in the Emmet repo); m.use(name) applies one.\"\"\"\n";

fn dsl_hash() -> String {
    let mut all = Vec::new();
    for (name, text) in package_files() {
        all.extend_from_slice(name.as_bytes());
        all.push(0);
        all.extend_from_slice(text.as_bytes());
        all.push(0);
    }
    fsx::sha256_hex(&all)
}

#[derive(Debug, Clone, Serialize, Deserialize, JsonSchema)]
pub struct Status {
    /// The uv emmet would use, or None.
    pub uv: Option<String>,
    /// The venv's Python, when it exists.
    pub python: Option<String>,
    /// The installed emmet_dsl version, when it matches this emmet.
    pub emmet_dsl: Option<String>,
    pub ready: bool,
}

fn venv(data: &DataDir) -> PathBuf {
    data.python().join("venv")
}

/// The venv's interpreter.
pub fn interpreter(data: &DataDir) -> PathBuf {
    if cfg!(windows) {
        venv(data).join("Scripts/python.exe")
    } else {
        venv(data).join("bin/python3")
    }
}

fn stamp(data: &DataDir) -> PathBuf {
    venv(data).join("emmet-dsl.stamp")
}

/// The uv sidecar next to this executable, else `uv` on PATH.
pub fn find_uv() -> Option<PathBuf> {
    let name = format!("uv{}", std::env::consts::EXE_SUFFIX);
    if let Some(dir) = std::env::current_exe()
        .ok()
        .and_then(|e| e.parent().map(Path::to_path_buf))
    {
        let sidecar = dir.join(&name);
        if sidecar.is_file() {
            return Some(sidecar);
        }
    }
    std::env::split_paths(&std::env::var_os("PATH")?)
        .map(|d| d.join(&name))
        .find(|p| p.is_file())
}

pub fn status(data: &DataDir) -> Status {
    let python = interpreter(data);
    let installed = std::fs::read_to_string(stamp(data))
        .ok()
        .filter(|s| s.trim() == dsl_hash());
    let python = python.is_file().then(|| python.display().to_string());
    let ready = python.is_some() && installed.is_some();
    Status {
        uv: find_uv().map(|p| p.display().to_string()),
        python,
        emmet_dsl: installed.map(|_| dsl_version().to_string()),
        ready,
    }
}

fn missing(message: impl Into<String>) -> Error {
    Error::new(ErrorCode::PythonMissing, message, "Run emmet doctor --fix.")
}

/// The interpreter, bootstrapping Python and emmet_dsl first if they're missing or stale.
pub fn ensure(data: &DataDir) -> Result<PathBuf> {
    if status(data).ready {
        return Ok(interpreter(data));
    }
    let _lock = Lock::take(&data.python().join("bootstrap.lock"))?;
    if status(data).ready {
        return Ok(interpreter(data)); // another emmet finished it while we waited
    }
    let uv = find_uv().ok_or_else(|| {
        Error::new(
            ErrorCode::PythonMissing,
            "Python isn't set up for models yet, and uv (which installs it) isn't next to emmet or on PATH.",
            "Install uv (https://docs.astral.sh/uv/), then run emmet doctor --fix.",
        )
    })?;
    let uv_failed = |message: String| {
        Error::new(
            ErrorCode::PythonMissing,
            message,
            "Run emmet doctor --fix. If it fails the same way, check the network (uv downloads Python once).",
        )
    };
    if !interpreter(data).is_file() {
        let venv_cmd = || {
            uv_command(&uv, data)
                .args(["venv", "--quiet", "--python", PYTHON_VERSION])
                .arg(venv(data))
                .output()
                .map_err(|e| missing(format!("Can't run uv at {}: {e}", uv.display())))
        };
        let mut out = venv_cmd()?;
        if !out.status.success() {
            // A half-installed runtime (an interrupted download, files restored from a backup) can trip uv. emmet
            // owns these folders, so clear them and start once more from nothing.
            for dir in ["venv", "installs"] {
                let path = data.python().join(dir);
                let _ = std::fs::remove_dir_all(&path).or_else(|_| std::fs::remove_file(&path));
            }
            out = venv_cmd()?;
        }
        if !out.status.success() {
            let why = tail(&out.stderr);
            return Err(uv_failed(format!(
                "uv couldn't create the Python {PYTHON_VERSION} environment: {why}"
            )));
        }
    }
    let wheel = data
        .python()
        .join(format!("emmet_dsl-{}-py3-none-any.whl", dsl_version()));
    write_atomic(&wheel, &build_wheel())?;
    let out = uv_command(&uv, data)
        .args([
            "pip",
            "install",
            "--quiet",
            "--offline",
            "--no-index",
            "--no-deps",
            "--reinstall",
            "--compile-bytecode",
        ])
        .arg("--python")
        .arg(interpreter(data))
        .arg(&wheel)
        .output()
        .map_err(|e| missing(format!("Can't run uv at {}: {e}", uv.display())))?;
    if !out.status.success() {
        return Err(uv_failed(format!(
            "uv couldn't install emmet_dsl: {}",
            tail(&out.stderr)
        )));
    }
    write_atomic(&stamp(data), dsl_hash().as_bytes())?;
    Ok(interpreter(data))
}

fn tail(bytes: &[u8]) -> String {
    let text = String::from_utf8_lossy(bytes);
    let lines: Vec<&str> = text.lines().filter(|l| !l.trim().is_empty()).collect();
    lines[lines.len().saturating_sub(3)..].join(" / ")
}

/// uv with its Pythons and cache in app data, no user config, and only the environment it needs (no API keys).
fn uv_command(uv: &Path, data: &DataDir) -> Command {
    let mut cmd = Command::new(uv);
    cmd.env_clear();
    for key in [
        "PATH",
        "HOME",
        "USERPROFILE",
        "SYSTEMROOT",
        "WINDIR",
        "TEMP",
        "TMP",
        "TMPDIR",
        "HTTPS_PROXY",
        "HTTP_PROXY",
        "NO_PROXY",
        "https_proxy",
        "http_proxy",
        "no_proxy",
        "SSL_CERT_FILE",
        "SSL_CERT_DIR",
        "LOCALAPPDATA",
        "APPDATA",
        "UV_PYTHON_INSTALL_MIRROR",
    ] {
        if let Some(v) = std::env::var_os(key) {
            cmd.env(key, v);
        }
    }
    cmd.env("UV_PYTHON_INSTALL_DIR", data.python().join("installs"))
        .env("UV_CACHE_DIR", data.python().join("uv-cache"))
        .env("UV_NO_CONFIG", "1")
        .env("UV_PYTHON_PREFERENCE", "only-managed")
        .stdin(Stdio::null());
    cmd
}

/// A wheel (a zip with a dist-info folder) holding the embedded emmet_dsl sources.
fn build_wheel() -> Vec<u8> {
    let version = dsl_version();
    let dist = format!("emmet_dsl-{version}.dist-info");
    let mut files: Vec<(String, Vec<u8>)> = package_files()
        .into_iter()
        .map(|(n, t)| (format!("emmet_dsl/{n}"), t.as_bytes().to_vec()))
        .collect();
    files.push((
        format!("{dist}/METADATA"),
        format!("Metadata-Version: 2.1\nName: emmet-dsl\nVersion: {version}\n").into(),
    ));
    files.push((
        format!("{dist}/WHEEL"),
        b"Wheel-Version: 1.0\nGenerator: emmet\nRoot-Is-Purelib: true\nTag: py3-none-any\n".to_vec(),
    ));
    let mut record = String::new();
    for (name, bytes) in &files {
        let digest = sha2::Digest::finalize(<sha2::Sha256 as sha2::Digest>::new_with_prefix(bytes));
        record.push_str(&format!(
            "{name},sha256={},{}\n",
            crate::base64::encode_url(&digest),
            bytes.len()
        ));
    }
    record.push_str(&format!("{dist}/RECORD,,\n"));
    files.push((format!("{dist}/RECORD"), record.into_bytes()));

    let mut buf = std::io::Cursor::new(Vec::new());
    let mut zip = zip::ZipWriter::new(&mut buf);
    let opts = zip::write::SimpleFileOptions::default()
        .compression_method(zip::CompressionMethod::Deflated)
        .last_modified_time(zip::DateTime::default());
    for (name, bytes) in &files {
        zip.start_file(name.as_str(), opts).expect("wheel entry");
        zip.write_all(bytes).expect("wheel write");
    }
    zip.finish().expect("wheel finish");
    buf.into_inner()
}

/// A lock file held while bootstrapping, so two emmets don't build the venv at once. A lock older than 10 minutes is
/// a crashed bootstrap's and is taken over.
struct Lock(PathBuf);

impl Lock {
    fn take(path: &Path) -> Result<Self> {
        if let Some(dir) = path.parent() {
            std::fs::create_dir_all(dir).map_err(|e| Error::io(dir, e))?;
        }
        let started = Instant::now();
        loop {
            match std::fs::OpenOptions::new().write(true).create_new(true).open(path) {
                Ok(_) => return Ok(Self(path.to_path_buf())),
                Err(e) if e.kind() == std::io::ErrorKind::AlreadyExists => {
                    let stale = std::fs::metadata(path)
                        .and_then(|m| m.modified())
                        .ok()
                        .and_then(|t| t.elapsed().ok())
                        .is_some_and(|age| age > Duration::from_secs(600));
                    if stale {
                        let _ = std::fs::remove_file(path);
                    } else if started.elapsed() > Duration::from_secs(600) {
                        return Err(missing("Another emmet has been setting up Python for 10 minutes."));
                    } else {
                        std::thread::sleep(Duration::from_millis(100));
                    }
                }
                Err(e) => return Err(Error::io(path, e)),
            }
        }
    }
}

impl Drop for Lock {
    fn drop(&mut self) {
        let _ = std::fs::remove_file(&self.0);
    }
}
