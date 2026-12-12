// SPDX-License-Identifier: AGPL-3.0-or-later
//! The technique library (plan section 08, data/techniques/): each technique's example builds on ldraw-mini and
//! validates with no findings, it has a render, and `emmet technique` gives its doc, an example that uses it through
//! `m.use`, its parts, and its provenance note.

use emmet_core::python::TECHNIQUES;
use emmet_it::{check_png, emmet, emmet_in, emmet_json, repo, shared_data, temp_dir, text};

/// One test per technique, and a test that the list here is every technique there is.
macro_rules! techniques {
    ($($name:ident),* $(,)?) => {
        $(
            #[test]
            fn $name() {
                builds_clean(stringify!($name));
            }
        )*

        #[test]
        fn every_technique_has_a_test() {
            let mut tested = vec![$(stringify!($name)),*];
            tested.sort();
            let mut embedded: Vec<&str> = TECHNIQUES.iter().map(|(n, _)| *n).collect();
            embedded.sort();
            assert_eq!(tested, embedded, "add the new technique to techniques! here");
            let mut on_disk: Vec<String> = std::fs::read_dir(repo().join("data/techniques"))
                .unwrap()
                .map(|e| e.unwrap().file_name().to_string_lossy().into_owned())
                .filter_map(|n| n.strip_suffix(".py").map(String::from))
                .collect();
            on_disk.sort();
            assert_eq!(on_disk, embedded, "add the new technique to TECHNIQUES in crates/emmet-core/src/python.rs");
        }
    };
}

techniques!(
    a_frame_tent,
    angled_corner_door,
    angled_display_stand,
    angled_hull_panel,
    angled_light_nose,
    antenna_mast,
    arched_entrance,
    architecture_base,
    armchair_and_sofa,
    arrow_slit,
    axle_round_stack,
    ball_joint_arm,
    ball_joint_compound_angle,
    ballast_shoulder,
    balustrade_parapet,
    bamboo_grove,
    banded_chimney,
    banded_round_turret,
    bar_clip_rail_fence,
    bar_counter,
    bar_spire,
    bar_truss_brace,
    bare_stud_greeble,
    bartizan,
    baseplate_road,
    battery_case,
    battlements,
    bay_window,
    beam_bow_bumper,
    beam_spine_floor,
    belfry_louvers,
    bench,
    bent_plate_arch_span,
    bent_wall_tower,
    bermed_wall_reveal,
    big_round_eye,
    bike_seat_rack,
    birch_stud_shooter,
    blade_sign,
    block_beast,
    block_column,
    block_fence_post,
    block_signal_mast,
    block_tree,
    block_water_and_falls,
    blossom_tree,
    bollard_row,
    bolted_pillar,
    bookcase,
    bookshelf_block,
    bracket_bond_wall,
    bracket_side_panel,
    bracket_tread_stair,
    brick_built_arch,
    brick_built_fender,
    brick_campfire,
    brick_cobble_hump,
    brick_enemy,
    brick_letters,
    bumper_subassembly,
    bush,
    buttress,
    cab_over_sleeper,
    cab_seat,
    cactus_column,
    candle_mullion_arch,
    candlestick_pillar,
    cannon_port,
    canopy,
    canopy_hump,
    canopy_on_columns,
    car_wheels,
    cargo_pallet,
    cave_mouth,
    chain_drive,
    chamfered_door_portal,
    checker_dither,
    checker_light_wall,
    cheese_slope_current_river,
    chimney_stack,
    chunky_kart,
    churning_rapids,
    city_crew_cab,
    city_truck_front,
    clamshell_pod,
    clapboard_siding,
    claw_bar_grille,
    clear_over_color_depth_water,
    cliff_wall,
    climbing_ivy_trellis,
    clip_and_tile_headlights,
    clip_bar_upright_triangle,
    clip_flag_awning,
    clip_mirrors,
    clipped_hedge,
    cockpit_canopy,
    color_block_facade,
    concrete_slab_track,
    cone_tessellated_roof,
    console_shell,
    contour_slab,
    contour_terraces,
    control_console,
    controller_slab,
    corbelled_balcony,
    countershade_belly,
    crank_winch,
    crop_field,
    cross_display_stand,
    cross_gable,
    crows_nest,
    crt_cabinet,
    cube_head_character,
    cupola_crowned_corner,
    curb_rumble_strip,
    current_car_doors,
    curtain_wall_glazing,
    curved_booth,
    curved_curb_corner,
    curved_dormer,
    curved_garden_path,
    curved_hood,
    curved_skylight,
    curved_slope_crown_crossing,
    curved_slope_hood,
    curved_slope_minaret,
    curved_slope_skin,
    curved_wall_end,
    curved_wedge_nose,
    cypress,
    dashboard_and_wheel,
    davit_lifeboat,
    dentil_band,
    dirt_path,
    display_case_counter,
    dock_pier,
    dome_from_quarters,
    dome_window_hood,
    door_frame,
    door_hood,
    doorstep_and_mat,
    double_arch_colonnade,
    downpipe,
    drawbridge,
    dresser_shelf,
    eaves_fascia,
    engine_bay_greebles,
    engine_nozzle,
    entrance_canopy,
    exhaust_stack,
    exposed_stud_stonework,
    eyebrow_arch_hood,
    faded_shade_mix,
    feather_shingles,
    fence,
    fender_crown,
    fern_ground_cover,
    figure_bed,
    fin_merlon_crenels,
    flagstone_paving,
    flange_plate_sandwich,
    flared_exhaust,
    flat_jumper_roof,
    flip_bridge,
    float_on_clear,
    floor_band_bricks,
    floor_lamp_and_candle,
    floor_rug,
    floppy_ear,
    flower_bed,
    fluted_snot_column,
    flying_buttress_arch,
    footbridge,
    fountain_court,
    four_wide_car,
    front_bumper,
    front_fender,
    front_grille,
    front_hinged_hood,
    fur_collar_topiary,
    gable_roof,
    game_pipe,
    garden_boulder,
    garden_gate,
    gear_pair,
    glass_box_cab,
    glass_double_doors,
    glow_trim_edge,
    gnarled_tree,
    graduated_color_steps,
    grand_portico_entrance,
    grass_block,
    grass_edge,
    greeble_strip,
    grille_light_cluster,
    gutter_drain_inlet,
    half_plate_sheer_hull,
    half_roof_hinge,
    half_round_pillar_frame,
    half_timber_band,
    handlebars,
    hang_on_side_panel,
    hangar_chevron_floor,
    hanging_emblem_sign,
    hanging_planter,
    hatch_on_hinge,
    headlights,
    hearth_fireplace,
    hillside,
    hinge_plate_triple_wall,
    hinge_polygon_plate_ring,
    hinge_polygon_tower,
    hinge_roof,
    hinged_limb,
    hinged_quarter_turn_stair,
    hinged_tailgate,
    hinged_windscreen,
    hip_roof,
    hollow_drop_chimney,
    hover_stand,
    inset_motif_cornice,
    interior_arch_doorway,
    inverted_arch_pediment,
    inverted_arch_wheel_well,
    inverted_cornice,
    inverted_curve_chin,
    ironwork_roof_railing,
    irregular_stone_wall,
    item_block,
    item_launcher,
    jettied_floor,
    jumper_offset,
    jumper_rail_buffer_stop,
    jumper_tread_stair,
    kickstand,
    kitchen_counter,
    ladder_plate_blinds,
    lamp_post,
    lancet_window,
    landing_leg,
    landing_zone,
    large_display_wheel,
    lattice_screen_fence,
    lattice_shopfront,
    lattice_skirt_foundation,
    lattice_tower,
    lava_inset,
    lawn_with_plant_sockets,
    layered_conifer,
    layered_plate_cap,
    layered_plate_taper_hull,
    lean_to_awning,
    lift_arm_linkage,
    lift_off_floor,
    lift_off_roof_seat,
    lift_off_window_cab,
    liftarm_ladder_frame,
    light_bar,
    lily_and_reeds,
    lineside_cable_trough,
    lit_window_panel,
    locked_technic_beam,
    loft_half_floor,
    log_bow_wall,
    low_car_base,
    machicolation,
    mansard_module,
    masonry_wall,
    mast_and_yard,
    micro_boat,
    micro_house_on_wall,
    micro_tower,
    micro_traffic,
    micro_tree_cluster,
    micropolis_block,
    mini_dormer,
    mixed_shape_tile_cobble_walk,
    modern_shop_window,
    modern_street_lamp,
    module_link_block,
    mossy_stone_block,
    motorbike_frame,
    mowed_pitch,
    mudguard_wedge_nose,
    mudguard_wheel_arch,
    muzzle_and_nose,
    neon_sign_on_arms,
    oars,
    offroad_fender_flare,
    one_stud_angled_bay,
    open_stair_element,
    organic_ground_outline,
    ornate_lamp_post,
    overgrown_siding,
    overlap_tile_roof,
    paired_colonnade,
    palm_tree,
    panel_garage_door,
    panel_pilaster,
    panel_rust_patches,
    pebbled_round_plate_rock,
    pillar_flanked_door,
    pine_tree,
    pinnacle_stack,
    pinned_technic_brick_hull,
    pinwheel_tile_paving,
    pipe_column_cluster,
    pixel_mosaic_panel,
    plank_and_stone_wall,
    plank_deck,
    plank_door,
    plank_floor,
    plaster_with_exposed_stones,
    plate_girder_span,
    plate_shingle_roof,
    plate_stack_truss_legs,
    platform_edge,
    pleated_seat,
    pointed_buttress_strip,
    pole_street_sign,
    polka_dot_cube,
    pond,
    pontoon_curved_brick_fender,
    porch_posts,
    portcullis,
    porthole_band,
    portholes,
    posable_neck_ball,
    potted_plant,
    printed_tile_plaque,
    pyramid_pedestal,
    pyramid_spire_tower,
    quarter_cut_tile_inlay,
    quarter_tile_headlights,
    quoin_corner,
    racing_scale_base,
    radar_dish,
    radial_spoke_saucer,
    ragged_ballast_spill,
    rail_plate_rocker,
    raised_module_base,
    raked_seating_panel,
    rear_spoiler,
    recessed_glow_panel,
    rectangle_trick_diagonal,
    reed_stalks,
    removable_soft_top,
    revolving_door,
    ribbed_hip_roof,
    ribbed_side_panel,
    ridge_cap,
    ring_light_grille,
    rippled_round_stud_stream,
    river,
    road_plate_lane_dressing,
    rock_facet,
    rock_mosaic_panel,
    rock_outcrop,
    rock_spire,
    rolled_sill,
    roof_cresting,
    roof_dormer,
    roof_eaves_overhang_frame,
    roof_hatch,
    roof_light_bar,
    roof_rack_cargo,
    rooftop_hvac_units,
    rose_window_ring,
    rotating_platform,
    rough_stone_ledge,
    round_bastion,
    round_brick_ridge,
    round_brick_rod_roof,
    round_corner_bay,
    round_deck_dome,
    round_funnel,
    round_plate_cylinder_column,
    round_tail_light_cluster,
    round_tile_cobble_road,
    round_tower,
    round_window,
    round_window_frame,
    rounded_building_corner,
    rounded_cab_roof,
    rounded_car_end,
    rounded_column,
    rounded_pier_nose,
    rounded_tail,
    rounded_truck_nose,
    rudder_hinge,
    rusticated_stone_pilaster,
    saucer_petal_panels,
    scalloped_awning,
    scattered_tile_grime,
    seasonal_hinged_branch_tree,
    ship_hull,
    shipping_container,
    shop_window,
    shuttered_window,
    side_stud_eyes,
    side_stud_lights,
    side_vent_grille,
    side_wall_billboard,
    sidewalk,
    sideways_box_frame,
    sideways_brick_curved_roof,
    sideways_chimney_column,
    sideways_curved_slope_hull,
    sideways_frame_strip_window,
    signboard_beam,
    sill_cheese_rocker,
    six_wide_truck_cab,
    skyline_depth_rows,
    slender_column_capital,
    sliding_glass_door,
    slope_hood_small_window,
    smoking_chimney_plume,
    smooth_display_base,
    smooth_side_stripe,
    snot_core,
    snot_masonry_quoins,
    snot_panel,
    snot_side_skirt,
    snow_cap,
    snow_drift_edge,
    solar_panel,
    speckled_block_wall,
    speed_champions_cab,
    speed_champions_chassis,
    speed_champions_nose,
    sphere_from_caps,
    spiral_dish_stack,
    spliced_chassis,
    stacked_plate_crag,
    stacked_plate_stained_glass,
    stacked_plate_tail_lights,
    stacked_traffic_signal,
    staggered_curved_slope_roof,
    stairs,
    start_gantry,
    statuette_group,
    stave_cylinder,
    steep_nave_roof,
    steering_rack,
    stepped_block_terrain,
    stepped_chimney_with_pots,
    stepped_curve_hull,
    stepped_plank_roof,
    stepped_tower_setbacks,
    stepping_stones,
    stick_torch,
    stone_lantern,
    storefront_pilasters,
    street_cart,
    street_furniture,
    striated_sideways_slope_rock,
    string_course,
    striped_awning,
    studs_out_shop_sign,
    studs_up_snow_roof,
    sunken_pond_bank,
    surf_line,
    suspension_fork,
    swingarm_shock,
    table_and_chairs,
    tail_lights,
    tapered_deck,
    tapered_hood_wedges,
    tapered_tower_cap,
    technic_brace,
    technic_brick_ring_chassis,
    technic_pin_hinge,
    technic_plate_spiral_stair,
    technic_spine,
    teeth_row,
    thick_wall,
    tile_brick_texture,
    tile_ramp_level_crossing,
    tile_sleeper_retie,
    tile_stripe_shingles,
    tiled_bed_with_rails,
    tiled_floor,
    tiled_low_arch,
    tiled_pond_water,
    tiled_roof_panel,
    tiled_sidewalk_curb,
    tilting_hood,
    timber_frame_panels,
    torch_sconce,
    tow_hitch_exhaust,
    tow_truck_bed,
    tower_crown,
    tower_setback_plinth,
    tower_side_fins,
    track_curve,
    track_straight_run,
    track_switch,
    trailer_hitch,
    train_carriage,
    tree,
    triangle_tile_floor,
    truck_spine_chassis,
    turned_post_porch,
    turntable_angle,
    turret,
    twin_arched_window,
    two_door_truck_cab,
    two_story_color_split,
    two_tone_band_side,
    two_tone_masonry,
    two_tone_waterline_hull,
    upright_piano,
    van_windscreen_front,
    vegetable_patch,
    vent_fins,
    vintage_chassis,
    vintage_fenders,
    vintage_radiator,
    wainscot_split_wall,
    wall_banner,
    wall_lamp_bracket,
    wall_picture_and_clock,
    wall_shelf,
    wall_top_cornice,
    wall_top_tie,
    wall_vent,
    warm_mixed_tile_floor,
    water_tile_field,
    waterfall,
    wedge_wing,
    white_ashlar_wall,
    window_band,
    window_box,
    window_flower_box,
    window_frame,
    window_hood,
    window_sill,
    window_surround_frame,
    windscreen,
    wing_plate_porch_roof,
    wood_stove,
    wooden_hoarding,
    woodpile,
    worm_drive,
    wrought_iron_railing,
);

/// The doctrine's "Build with the library" section (`emmet rules`), as `wc -w` counts it, heading included.
fn library_section() -> String {
    let out = emmet().arg("rules").output().unwrap();
    let doctrine = String::from_utf8_lossy(&out.stdout).into_owned();
    let start = doctrine
        .find("## Build with the library")
        .expect("the doctrine has a library section");
    let rest = &doctrine[start + 3..];
    doctrine[start..start + 3 + rest.find("\n## ").unwrap_or(rest.len())].to_string()
}

/// Every technique has a family, and every family is named in the doctrine's "Build with the library" section or in a
/// build guide (`emmet guide`), so an agent knows the ways a job can be built without a list of every technique (E10;
/// it was a test that every technique was named, which the library outgrew).
#[test]
fn every_technique_has_a_family_the_doctrine_or_a_guide_names() {
    let mut text = library_section();
    let (list, code) = emmet_json(&["guide"]);
    assert_eq!(code, 0, "{list}");
    for g in list["data"]["list"].as_array().unwrap() {
        let (v, code) = emmet_json(&["guide", g["name"].as_str().unwrap()]);
        assert_eq!(code, 0, "{v}");
        text.push_str(v["data"]["guides"][0]["text"].as_str().unwrap());
    }
    let text = text.split_whitespace().collect::<Vec<_>>().join(" ").to_lowercase();
    let mut missing = Vec::new();
    for (name, _) in TECHNIQUES {
        let q = emmet_core::technique::Query {
            name: Some(name.to_string()),
            ..Default::default()
        };
        let t = emmet_core::technique::techniques(&q, None).unwrap().technique.unwrap();
        let family = t.summary.family.to_lowercase();
        assert_ne!(family, "other", "{name} has no FAMILY");
        if !text.contains(&family) && !missing.contains(&family) {
            missing.push(family);
        }
    }
    assert!(
        missing.is_empty(),
        "neither the library section of crates/emmet-cli/doctrine/EMMET.md nor a guide in \
         crates/emmet-cli/doctrine/guides/ names the families {missing:?}"
    );
}

/// Each of the 25 jobs in docs/techniques/jobs.md has at least 3 approaches, and the list's counts are the library's
/// (E10): a technique added or moved to another job shows there.
#[test]
fn every_job_has_three_approaches() {
    let jobs = std::fs::read_to_string(repo().join("docs/techniques/jobs.md")).unwrap();
    let rows: Vec<Vec<&str>> = jobs
        .lines()
        .skip_while(|l| !l.starts_with("|---"))
        .skip(1)
        .take_while(|l| l.starts_with('|'))
        .map(|l| l.split('|').map(str::trim).collect())
        .collect();
    assert_eq!(rows.len(), 25, "docs/techniques/jobs.md lists 25 jobs");
    let mut thin = Vec::new();
    for row in rows {
        let (job, listed) = (row[1], row[3].parse::<usize>().unwrap());
        let q = emmet_core::technique::Query {
            job: Some(job.to_string()),
            ..Default::default()
        };
        let found: usize = emmet_core::technique::techniques(&q, None)
            .unwrap()
            .jobs
            .iter()
            .map(|j| j.techniques.len())
            .sum();
        assert_eq!(
            listed, found,
            "docs/techniques/jobs.md says {job} has {listed}; the library has {found}"
        );
        if found < 3 {
            thin.push(format!("{job} ({found})"));
        }
    }
    assert!(
        thin.is_empty(),
        "jobs with fewer than 3 approaches: {}",
        thin.join(", ")
    );
}

/// The library section stays no longer than it was before E6 (402 words by `wc -w`, heading included, at 13c70a8),
/// however many techniques the library holds: it names jobs and families, not techniques (E10).
#[test]
fn build_with_the_library_stays_within_402_words() {
    let section = library_section();
    let words = section.split_whitespace().count();
    assert!(
        words <= 402,
        "\"Build with the library\" is {words} words (at most 402)"
    );
}

/// pixel_mosaic_panel holds together at odd sizes too: its two backing layers' joints once met along the last column
/// of a 5-wide picture, which floated (3D's review). Its example is 10 x 8, so these sizes are checked here.
#[test]
fn pixel_mosaic_panel_holds_at_odd_sizes() {
    let dir = temp_dir("technique-mosaic-odd").join("p");
    let out = emmet()
        .arg("--data-dir")
        .arg(shared_data())
        .args(["new", "--template", "empty"])
        .arg(&dir)
        .output()
        .unwrap();
    assert!(out.status.success(), "{}", text(&out));
    let (v, code) = emmet_in(&dir, &["trust"]);
    assert_eq!(code, 0, "{v}");
    for (w, h) in [(5, 3), (7, 5), (3, 7), (9, 4)] {
        std::fs::write(
            dir.join("model.py"),
            format!(
                "from emmet_dsl import Model, model\n\n\n@model\ndef mosaic():\n    \"\"\"A checkered picture.\"\"\"\n    \
                 m = Model()\n    with m.step(\"Base\"):\n        m.add(\"3811\", \"Green\", at=(0, 0, 0))\n    \
                 rows = [\"\".join(\"RB\"[(r + c) % 2] for c in range({w})) for r in range({h})]\n    \
                 m.use(\"pixel_mosaic_panel\", x=4, y=4, z=0.5, rows=rows, palette={{\"R\": \"Red\", \"B\": \"Blue\"}})\n    \
                 return m\n"
            ),
        )
        .unwrap();
        let (v, code) = emmet_in(&dir, &["check", "--strict"]);
        assert_eq!(code, 0, "{w} x {h}: {v}");
        assert_eq!(v["data"]["findings"], serde_json::json!([]), "{w} x {h}: {v:#}");
    }
}

/// Stands a technique's example on its lowest level, as a baseplate would. Loose on the table, a group of parts that
/// floats beside something passes as a separate toy put there, which hid floating parts in headlights,
/// bracket_side_panel, and grass_edge until 3D. Only plain parts are grounded: grounding a submodel copy would ground
/// every part inside it, so an example whose lowest parts are all in submodels stays loose. (Model._ids is the DSL's
/// own record of what was placed.)
const GROUND: &str = "low = min(p.box[0][2] for p in m._ids.values())\n    \
                      m.ground(*[i for i, p in m._ids.items() if p.sub is None and p.box[0][2] <= low + 0.01])\n";

fn builds_clean(name: &str) {
    let dir = temp_dir(&format!("technique-{name}")).join(name);
    let out = emmet()
        .arg("--data-dir")
        .arg(shared_data())
        .args(["new", "--template", "empty"])
        .arg(&dir)
        .output()
        .unwrap();
    assert!(out.status.success(), "{}", text(&out));
    std::fs::write(
        dir.join("model.py"),
        format!(
            "from emmet_dsl import Model, model\nfrom emmet_dsl.techniques import {name} as technique\n\n\n@model\n\
             def example():\n    \"\"\"The technique on its own.\"\"\"\n    m = Model()\n    technique.example(m)\n    \
             {GROUND}    return m\n"
        ),
    )
    .unwrap();
    let (v, code) = emmet_in(&dir, &["trust"]);
    assert_eq!(code, 0, "{v}");
    let (v, code) = emmet_in(&dir, &["check"]);
    assert_eq!(code, 0, "{v}");
    assert_eq!(
        v["data"]["findings"],
        serde_json::json!([]),
        "{name} isn't clean: {v:#}"
    );

    let (v, code) = emmet_json(&["technique", name]);
    assert_eq!(code, 0, "{v}");
    let t = &v["data"]["technique"];
    assert!(!t["doc"].as_str().unwrap().is_empty(), "{name} has no doc");
    // Whitespace aside, so a call the formatter wraps still counts.
    let snippet: String = t["snippet"].as_str().unwrap().split_whitespace().collect();
    assert!(
        snippet.contains(&format!("m.use(\"{name}\"")),
        "{name}'s example doesn't use it through m.use: {t:#}"
    );
    assert!(!t["parts"].as_array().unwrap().is_empty(), "{name} lists no PARTS");
    // Every technique says where its method came from (3C, D-48). None is derived from a model's file, except E11's
    // mined vehicle sections (D-65), and each of those keeps its model's credit: the set, the file, the author, and
    // the CC BY license.
    let provenance = t["provenance"].as_str().unwrap();
    assert!(!provenance.is_empty(), "{name} has no PROVENANCE note");
    let lower = provenance.to_lowercase();
    if lower.starts_with("mined from an official model") {
        assert!(
            lower.contains("lego set")
                && (lower.contains(".ldr") || lower.contains(".mpd"))
                && lower.contains(" by ")
                && lower.contains("cc by "),
            "{name} is mined but its provenance lacks the model's credit (set, file, author, CC BY): {provenance}"
        );
    } else {
        assert!(
            !lower.contains(".mpd") && !lower.contains(".ldr") && !lower.contains("omr_models"),
            "{name}'s provenance names a model file: {provenance}"
        );
    }

    let png = std::fs::read(repo().join(format!("data/techniques/{name}.png")))
        .unwrap_or_else(|_| panic!("{name} has no render; run scripts/render-techniques {name}"));
    check_png(&png, 512);
}

/// E4's techniques with a choice (a kind, a side, a facing, a shape, open or shut) build clean at each choice, not only
/// at the example's: each runs the technique's own example with that one setting overridden (PR #77's review found a
/// ladder in a color the part never came in, and kinds whose parts weren't in ldraw-mini).
#[test]
fn e4_techniques_build_clean_at_each_choice() {
    for (name, setting) in [
        ("mudguard_wheel_arch", "kind=\"tall\""),
        ("mudguard_wheel_arch", "kind=\"rounded\""),
        ("mudguard_wedge_nose", "shape=\"sharp\""),
        ("roof_rack_cargo", "cargo=\"ladder\""),
        ("roof_rack_cargo", "cargo=None"),
        ("current_car_doors", "open=True"),
        ("current_car_doors", "open=\"right\""),
        ("current_car_doors", "open=False"),
        ("tow_hitch_exhaust", "exhaust=\"stack\""),
        ("tow_hitch_exhaust", "exhaust=None"),
        ("tiled_bed_with_rails", "open=90"),
        ("tiled_bed_with_rails", "studded=True"),
        ("striped_awning", "angle=40"),
        ("striped_awning", "angle=0"),
        ("curved_curb_corner", "corner=\"back-right\""),
        ("modern_street_lamp", "facing=\"right\""),
        ("curved_slope_hood", "stripe=\"White\""),
    ] {
        let dir = temp_dir(&format!("technique-choice-{name}")).join("p");
        let out = emmet()
            .arg("--data-dir")
            .arg(shared_data())
            .args(["new", "--template", "empty"])
            .arg(&dir)
            .output()
            .unwrap();
        assert!(out.status.success(), "{}", text(&out));
        std::fs::write(
            dir.join("model.py"),
            format!(
                "from emmet_dsl import Model, model\nfrom emmet_dsl.techniques import {name} as technique\n\n\n@model\n\
                 def example():\n    \"\"\"The technique with one choice changed.\"\"\"\n    m = Model()\n    _use = m.use\n    \
                 m.use = lambda n, **kw: _use(n, **{{**kw, **(dict({setting}) if n == \"{name}\" else {{}})}})\n    \
                 technique.example(m)\n    {GROUND}    return m\n"
            ),
        )
        .unwrap();
        let (v, code) = emmet_in(&dir, &["trust"]);
        assert_eq!(code, 0, "{v}");
        let (v, code) = emmet_in(&dir, &["check"]);
        assert_eq!(code, 0, "{name} {setting}: {v}");
        assert_eq!(
            v["data"]["findings"],
            serde_json::json!([]),
            "{name} {setting} isn't clean: {v:#}"
        );
    }
}

/// A model of `body` (the lines of a @model function after `m = Model()`) on a baseplate, checked: every finding.
fn findings_of(name: &str, body: &str) -> serde_json::Value {
    let (v, code) = check_of(name, body);
    assert_eq!(code, 0, "{v}");
    v["data"]["findings"].clone()
}

/// [`findings_of`]'s check, as its envelope and exit code.
fn check_of(name: &str, body: &str) -> (serde_json::Value, i32) {
    let dir = temp_dir(&format!("beside-door-{name}")).join("p");
    let out = emmet()
        .arg("--data-dir")
        .arg(shared_data())
        .args(["new", "--template", "empty"])
        .arg(&dir)
        .output()
        .unwrap();
    assert!(out.status.success(), "{}", text(&out));
    let (v, code) = emmet_in(&dir, &["trust"]);
    assert_eq!(code, 0, "{v}");
    // Each line indented once into the function, keeping its own indentation (a `with` block's body).
    let body: String = body.lines().map(|l| format!("    {l}\n")).collect();
    std::fs::write(
        dir.join("model.py"),
        format!(
            "from emmet_dsl import Model, model\n\n\n@model\ndef beside_a_door():\n    \"\"\"{name} beside a door.\"\"\"\n    \
             m = Model()\n    with m.step(\"Base\"):\n        m.add(\"3811\", \"Green\", at=(0, 0, 0))\n{body}    \
             return m\n"
        ),
    )
    .unwrap();
    emmet_in(&dir, &["check"])
}

/// The techniques a figure walks under or past, each at its defaults against a door_frame's wall (3E, Done when 6):
/// no findings, figure_clearance included, so a canopy or a porch roof clears the door and no post stands in its way.
/// The door is cells 3 to 7 of a wall along y = 8, from z = 0.5 (its top at 18.5).
const DOOR: &str = "wall = m.use(\"door_frame\", x=0, y=8, z=0.5, length=10, rows=ROWS, offset=3, facing=\"front\")";

fn beside_a_door(name: &str, rows: u32, body: &str) {
    let v = findings_of(name, &format!("{}\n{body}", DOOR.replace("ROWS", &rows.to_string())));
    assert_eq!(v, serde_json::json!([]), "{name} beside a door: {v:#}");
}

#[test]
fn canopy_clears_a_door_beside_it() {
    beside_a_door("canopy", 7, "m.use(\"canopy\", x=0, y=2, z=0.5, length=10, depth=6)");
}

#[test]
fn porch_posts_clear_a_door_behind_them() {
    beside_a_door(
        "porch_posts",
        7,
        "m.use(\"porch_posts\", x=1, y=5, z=0.5, length=8, gap=(2, 4))",
    );
}

#[test]
fn turned_post_porch_clears_a_door_behind_it() {
    beside_a_door(
        "turned_post_porch",
        7,
        "m.use(\"turned_post_porch\", x=1, y=5, z=0.5, length=8, depth=3, gap=(2, 4))",
    );
}

#[test]
fn lean_to_awning_clears_a_door_under_it() {
    beside_a_door(
        "lean_to_awning",
        8,
        "m.use(\"lean_to_awning\", x=0, y=8, z=wall, length=10, ground=0.5, clears=wall.door_top)",
    );
}

#[test]
fn wing_plate_porch_roof_clears_a_door_under_it() {
    beside_a_door(
        "wing_plate_porch_roof",
        6,
        "m.use(\"wing_plate_porch_roof\", x=0, y=8, z=wall.door_top, ground=0.5, corbel=False)",
    );
}

#[test]
fn door_hood_clears_its_door() {
    beside_a_door("door_hood", 6, "m.use(\"door_hood\", x=3, y=8, z=wall.door_top)");
}

/// docs/techniques/audit.md has one row for every technique, and only for techniques (3E, Done when 5), each with a
/// verdict: fine, fixed, or limited.
#[test]
fn the_audit_has_a_row_for_every_technique() {
    let audit = std::fs::read_to_string(repo().join("docs/techniques/audit.md")).unwrap();
    let mut rows: Vec<(String, String)> = audit
        .lines()
        .filter(|l| l.starts_with("| `"))
        .map(|l| {
            let cells: Vec<&str> = l.trim_matches('|').split('|').map(str::trim).collect();
            (cells[0].trim_matches('`').to_string(), cells[5].to_string())
        })
        .collect();
    rows.sort();
    let names: Vec<&str> = rows.iter().map(|(n, _)| n.as_str()).collect();
    let mut want: Vec<&str> = TECHNIQUES.iter().map(|(n, _)| *n).collect();
    want.sort();
    assert_eq!(
        names, want,
        "docs/techniques/audit.md needs exactly one row per technique"
    );
    for (name, verdict) in &rows {
        assert!(
            ["fine", "fixed", "limited"].iter().any(|v| verdict.starts_with(v)),
            "{name}'s verdict is {verdict:?}: fine, fixed, or limited"
        );
    }
}

#[test]
fn double_arch_colonnade_clears_a_door_behind_it() {
    // 3 studs out from the wall, the door's way out ends where the colonnade's plinth begins; a bay is in line with
    // the door, its columns either side.
    beside_a_door(
        "double_arch_colonnade",
        7,
        "m.use(\"double_arch_colonnade\", x=2, y=4, z=0.5)",
    );
}

#[test]
fn scalloped_awning_clears_a_door_under_it() {
    beside_a_door(
        "scalloped_awning",
        6,
        "m.use(\"scalloped_awning\", x=3, y=8, z=wall.door_top)",
    );
}

#[test]
fn corbelled_balcony_clears_a_door_under_it() {
    // The corbels hang 3 bricks under the slab: on a wall 3 bricks taller than the door, they end at its top.
    beside_a_door("corbelled_balcony", 9, "m.use(\"corbelled_balcony\", x=3, y=8, z=wall)");
}

#[test]
fn cross_gable_clears_a_door_under_it() {
    // The sign hangs 4 plates under the roof: on a wall 2 bricks taller than the door, it clears the door's top.
    beside_a_door(
        "cross_gable",
        8,
        "m.use(\"cross_gable\", x=0, y=8, z=wall, length=10, depth=6, at=3)",
    );
}

/// The seats (3E, building rule 3), each at its defaults on a baseplate: no findings, figure_clearance included; and a
/// 1 x 1 brick at `at`, where a seated figure's legs or shoulder go, is one figure_clearance finding that names the
/// seat.
fn seat_keeps_clear(name: &str, seat: &str, at: (u32, u32), why: &str) {
    assert_eq!(findings_of(name, seat), serde_json::json!([]), "{name} at its defaults");
    let brick = format!("m.add(\"3005\", \"White\", at=({}, {}, 0.5), id=\"post\")", at.0, at.1);
    let v = findings_of(name, &format!("{seat}\n{brick}"));
    let hits: Vec<_> = v
        .as_array()
        .unwrap()
        .iter()
        .filter(|f| f["rule"] == "figure_clearance")
        .collect();
    assert_eq!(hits.len(), 1, "{name} with a brick in the way: {v:#}");
    assert!(hits[0]["message"].as_str().unwrap().contains(why), "{v:#}");
}

#[test]
fn an_armchair_keeps_clear_the_room_in_front_of_it() {
    // The armchair is x 2 to 6 and y 4 to 6, its seat x 3 to 5 facing -y: the brick stands where the legs go.
    seat_keeps_clear(
        "armchair_and_sofa",
        "m.use(\"armchair_and_sofa\", x=2, y=4, z=0.5)",
        (3, 3),
        "a figure sitting on the armchair",
    );
}

#[test]
fn a_chair_keeps_clear_a_stud_beside_it() {
    // The round set is x 2 to 6 and y 2 to 6; its first chair is at (2, 3) facing +x: the brick stands at its end.
    seat_keeps_clear(
        "table_and_chairs",
        "m.use(\"table_and_chairs\", x=2, y=2, z=0.5)",
        (2, 2),
        "a figure sitting on the chair",
    );
}

#[test]
fn bermed_wall_reveal_clears_a_door_in_its_wall() {
    // In the middle of the baseplate: the hill's cheeks reach 12 studs out from each end of the wall.
    let v = findings_of(
        "bermed_wall_reveal",
        "m.use(\"door_frame\", x=12, y=8, z=0.5, length=8, rows=6, offset=2)\n\
         m.use(\"bermed_wall_reveal\", x=12, y=8, z=0.5, length=8, wall=False)",
    );
    assert_eq!(v, serde_json::json!([]), "bermed_wall_reveal around a door: {v:#}");
}

/// A technique that makes a way through (3E, rule 2), at its defaults: alone, no findings; with a crate (a 1 x 1 brick)
/// at `crate_at` in its way through, one figure_clearance finding.
fn keeps_clear(name: &str, body: &str, crate_at: &str) {
    let v = findings_of(name, body);
    assert_eq!(v, serde_json::json!([]), "{name} alone: {v:#}");
    let v = findings_of(
        name,
        &format!("{body}\nwith m.step(\"Crate\"): m.add(\"3005\", \"Red\", at=({crate_at}))"),
    );
    let rules: Vec<&str> = v
        .as_array()
        .unwrap()
        .iter()
        .map(|f| f["rule"].as_str().unwrap())
        .collect();
    assert_eq!(
        rules,
        ["figure_clearance"],
        "{name} with a crate in its way through: {v:#}"
    );
}

#[test]
fn chamfered_door_portal_keeps_its_way_through_clear() {
    keeps_clear(
        "chamfered_door_portal",
        "m.use(\"chamfered_door_portal\", x=4, y=8, z=0.5)",
        "6, 6, 0.5",
    );
}

#[test]
fn plank_door_keeps_its_way_through_clear() {
    // The door stands 0.8 stud proud of the wall: the space starts in front of it.
    keeps_clear("plank_door", "m.use(\"plank_door\", x=4, y=8, z=0.5)", "5, 5, 0.5");
}

#[test]
fn interior_arch_doorway_keeps_its_way_through_clear() {
    keeps_clear(
        "interior_arch_doorway",
        "m.use(\"interior_arch_doorway\", x=2, y=8, z=0.5)",
        "5, 10, 0.5",
    );
}

#[test]
fn garden_gate_keeps_its_way_through_clear() {
    keeps_clear("garden_gate", "m.use(\"garden_gate\", x=2, y=8, z=0.5)", "7, 6, 0.5");
    // Open, the gate stands in the front space's last stud, which the space leaves out.
    let v = findings_of("garden_gate", "m.use(\"garden_gate\", x=2, y=8, z=0.5, open=True)");
    assert_eq!(v, serde_json::json!([]), "garden_gate open: {v:#}");
}

#[test]
fn panel_garage_door_keeps_its_way_through_clear() {
    // Behind it only: a car parks in front.
    keeps_clear(
        "panel_garage_door",
        "m.use(\"panel_garage_door\", x=4, y=8, z=0.5)",
        "6, 10, 0.5",
    );
}

#[test]
fn brick_built_arch_keeps_its_way_through_clear() {
    keeps_clear(
        "brick_built_arch",
        "m.use(\"brick_built_arch\", x=0, y=8, z=0.5, length=10)",
        "4, 6, 0.5",
    );
}

#[test]
fn portcullis_keeps_its_way_through_clear() {
    keeps_clear("portcullis", "m.use(\"portcullis\", x=0, y=8, z=0.5)", "4, 12, 0.5");
}

#[test]
fn cave_mouth_keeps_its_way_in_clear() {
    keeps_clear("cave_mouth", "m.use(\"cave_mouth\", x=0, y=8, z=0.5)", "3, 6, 0.5");
}

/// The figure_clearance findings' (rule, parts) in order, leaving the other rules out.
fn clearance_parts(v: &serde_json::Value) -> Vec<Vec<String>> {
    v.as_array()
        .unwrap()
        .iter()
        .filter(|f| f["rule"] == "figure_clearance")
        .map(|f| serde_json::from_value(f["parts"].clone()).unwrap())
        .collect()
}

/// A space declared inside m.repeat or m.mirror goes with each copy, as its parts do (the review of PR #49: every copy's
/// space stayed on the first, so a crate in the second door's way went unseen). The second door is 12 studs on, the
/// mirrored one across x = 12.
#[test]
fn a_space_goes_with_each_repeated_or_mirrored_copy() {
    let door = "m.use(\"door_frame\", x=0, y=8, z=0.5, length=10, rows=7, offset=3, title=f\"Shop {i + 1}\")";
    let v = findings_of(
        "repeat",
        &format!(
            "m.repeat(lambda i: {door}, 2, dx=12)\nwith m.step(\"Crate\"):\n    m.add(\"3005\", \"Brown\", at=(16, 6, 0.5), id=\"crate\")"
        ),
    );
    assert_eq!(clearance_parts(&v), [["crate"]], "{v:#}");
    assert!(v[0]["message"].as_str().unwrap().contains("Shop 2"), "{v:#}");
    let v = findings_of(
        "mirror",
        &format!(
            "with m.mirror(\"x\", about=12):\n    {}\nwith m.step(\"Crate\"):\n    m.add(\"3005\", \"Brown\", at=(18, 6, 0.5), id=\"crate\")",
            door.replace("{i + 1}", "1")
        ),
    );
    assert_eq!(clearance_parts(&v), [["crate"]], "{v:#}");
}

/// A door's space has a box each side of its wall, and the parts in each get their own finding and their own move (the
/// review: one finding measured a crate behind the door against the box in front of it).
#[test]
fn each_side_of_a_door_gets_its_own_finding() {
    let v = findings_of(
        "both-sides",
        &format!(
            "{}\nwith m.step(\"Crates\"):\n    m.add(\"3005\", \"Brown\", at=(4, 6, 0.5), id=\"crate/front\")\n    \
             m.add(\"3005\", \"Brown\", at=(5, 10, 0.5), id=\"crate/back\")",
            DOOR.replace("ROWS", "7")
        ),
    );
    assert_eq!(clearance_parts(&v), [["crate/front"], ["crate/back"]], "{v:#}");
}

/// What can stand in a figure's way: a door frame does (the review: the whole Door category was skipped, frames with
/// the leaves), and a figure, an open door leaf, or a figure on a bench doesn't.
#[test]
fn a_frame_blocks_a_doorway_and_a_figure_or_a_leaf_doesnt() {
    let door = DOOR.replace("ROWS", "7");
    let v = findings_of(
        "frame-across",
        &format!(
            "{door}\nwith m.step(\"Frame\"):\n    m.add(\"60596\", \"White\", at=(3, 6, 0.5), rot=3, id=\"frame\")"
        ),
    );
    assert_eq!(clearance_parts(&v), [["frame"]], "{v:#}");
    let v = findings_of(
        "figure-and-leaf",
        &format!(
            "{door}\nwith m.step(\"Figure and leaf\"):\n    m.add(\"3817b\", \"Blue\", at=(4, 6, 0.5), id=\"legs\")\n    \
             m.add(\"60623\", \"Red\", at=(3, 5, 0.5), rot=3, id=\"leaf\")\nwith m.step(\"Bench\"):\n    \
             m.use(\"bench\", at=(14, 2, 0.5))\nwith m.step(\"Sitter\"):\n    m.add(\"973\", \"Red\", at=(15, 2.5, 5.5), id=\"torso\")"
        ),
    );
    assert_eq!(clearance_parts(&v), Vec::<Vec<String>>::new(), "{v:#}");
}

/// figure_clearance leads the warnings, after the errors (D-53), whatever its source line; m.allow moves it to allowed.
#[test]
fn figure_clearance_leads_the_warnings_and_can_be_allowed() {
    let door = DOOR.replace("ROWS", "7");
    let body = format!(
        "with m.step(\"Nudged\"):\n    m.add(\"3005\", \"Red\", at=(20.2, 2, 0.5), id=\"nudged\")\n{door}\n\
         with m.step(\"Crate\"):\n    m.add(\"3005\", \"Brown\", at=(4, 6, 0.5), id=\"crate\")\n\
         with m.step(\"Loose\"):\n    m.add(\"3005\", \"Red\", at=(25, 25, 10), id=\"loose\")"
    );
    let v = findings_of("order", &body);
    let rules: Vec<&str> = v
        .as_array()
        .unwrap()
        .iter()
        .map(|f| f["rule"].as_str().unwrap())
        .collect();
    // The errors (the loose brick, and the nudged one, which floats too), then figure_clearance, then off_grid, though
    // the nudged brick's line comes first.
    let at = |r: &str| {
        rules
            .iter()
            .position(|x| *x == r)
            .unwrap_or_else(|| panic!("no {r}: {v:#}"))
    };
    assert!(
        rules[..at("figure_clearance")].iter().all(|r| *r == "floating") && at("figure_clearance") < at("off_grid"),
        "{rules:?}"
    );
    let (v, code) = check_of(
        "allowed",
        &format!("{body}\nm.allow(\"figure_clearance\", \"crate\", \"a display crate; no figure goes in\")"),
    );
    assert_eq!(code, 0, "{v}");
    assert_eq!(
        clearance_parts(&v["data"]["findings"]),
        Vec::<Vec<String>>::new(),
        "{v:#}"
    );
    assert_eq!(v["data"]["allowed"][0]["rule"], "figure_clearance", "{v:#}");
}

/// m.keep_clear refuses a space no part could stand in: no box, or a flat one (the review: they were taken and never
/// fired).
#[test]
fn keep_clear_refuses_a_space_that_could_never_fire() {
    for (box_, says) in [("[]", "needs a box"), ("((0, 0, 1), (4, 0, 10))", "is flat")] {
        let (v, code) = check_of("bad-space", &format!("m.keep_clear({box_}, \"a path\")"));
        assert_ne!(code, 0, "{box_}: {v}");
        assert_eq!(v["error"]["code"], "MODEL_EXEC_FAILED", "{box_}: {v}");
        assert!(v["error"]["message"].as_str().unwrap().contains(says), "{box_}: {v}");
        assert_eq!(v["error"]["details"]["line"], 10, "{box_}: {v}");
    }
}

/// A run says which techniques the model's own code used and the parts each placed (E10's technique use): a technique
/// another technique calls counts as the outer one's, a technique inside a submodel counts each copy, and what no
/// technique placed was built by hand. `emmet eval` reports it per run.
#[test]
fn a_run_records_each_technique_and_the_parts_it_placed() {
    let dir = temp_dir("technique-use").join("use");
    let out = emmet()
        .arg("--data-dir")
        .arg(shared_data())
        .args(["new", "--template", "empty"])
        .arg(&dir)
        .output()
        .unwrap();
    assert!(out.status.success(), "{}", text(&out));
    std::fs::write(
        dir.join("model.py"),
        "from emmet_dsl import Model, model\n\n\ndef shrub(m):\n    m.use(\"bush\", x=0, y=0, z=0)\n\n\n\
         @model\ndef camp():\n    \"\"\"A tent, two shrubs, and a brick.\"\"\"\n    m = Model()\n    \
         m.use(\"a_frame_tent\", x=0, y=0, z=0)\n    s = m.submodel(\"shrub\", shrub)\n    \
         m.place(s, at=(12, 0, 0))\n    m.place(s, at=(12, 6, 0))\n    m.add(\"3001\", \"Red\", at=(20, 0, 0))\n    \
         return m\n",
    )
    .unwrap();
    let (v, code) = emmet_in(&dir, &["trust"]);
    assert_eq!(code, 0, "{v}");
    let (v, code) = emmet_in(&dir, &["run"]);
    assert_eq!(code, 0, "{v}");
    let manifest: serde_json::Value =
        serde_json::from_slice(&std::fs::read(dir.join("build/manifest.json")).unwrap()).unwrap();
    let used = manifest["techniques"].as_array().unwrap();
    let names: Vec<(&str, &str)> = used
        .iter()
        .map(|t| (t["name"].as_str().unwrap(), t["src"].as_str().unwrap()))
        .collect();
    // In the order the model calls them; the tent's own m.use (its canvas roof) isn't a call of the model's.
    assert_eq!(
        names,
        [("a_frame_tent", "model.py:12"), ("bush", "model.py:5")],
        "{manifest:#}"
    );
    let parts = |i: usize| used[i]["parts"].as_u64().unwrap();
    assert!(parts(0) > 10, "the tent's parts, its roof's included: {manifest:#}");
    assert!(
        parts(1) > 0 && parts(1) % 2 == 0,
        "both shrub copies count: {manifest:#}"
    );
    assert_eq!(
        manifest["parts"].as_u64().unwrap(),
        parts(0) + parts(1) + 1,
        "one brick by hand"
    );
}

/// Every technique is found by its job, among that job's approaches, and by the words of its title (E10): search over
/// the whole library, so a technique with no job or a doc search can't reach fails here.
#[test]
fn search_finds_every_technique_by_job_and_by_its_doc() {
    use emmet_core::technique::{Query, techniques};
    let found = |q: Query| -> Vec<String> {
        techniques(&q, None)
            .unwrap()
            .jobs
            .into_iter()
            .flat_map(|j| j.techniques.into_iter().map(|t| t.name))
            .collect()
    };
    let mut missed = Vec::new();
    for (name, _) in TECHNIQUES {
        let one = techniques(
            &Query {
                name: Some(name.to_string()),
                ..Default::default()
            },
            None,
        )
        .unwrap();
        let t = one.technique.unwrap();
        let s = &t.summary;
        assert!(s.job != "other" && s.family != "other", "{name} has no JOB or FAMILY");
        if !found(Query {
            job: Some(s.job.clone()),
            ..Default::default()
        })
        .contains(&name.to_string())
        {
            missed.push(format!("{name} by its job '{}'", s.job));
        }
        // The title's words after its name: what it is, said in its own doc ("a leafy shrub with no trunk").
        let title = s.title.split_once(':').map_or(s.title.as_str(), |(_, rest)| rest);
        let words: String = title.split_whitespace().take(6).collect::<Vec<_>>().join(" ");
        if !found(Query {
            words: Some(words.clone()),
            ..Default::default()
        })
        .contains(&name.to_string())
        {
            missed.push(format!("{name} by \"{words}\""));
        }
    }
    assert!(missed.is_empty(), "technique search misses:\n  {}", missed.join("\n  "));
}

/// A project's own technique (techniques/<name>.py) is the one m.use runs, before a library technique of the same name;
/// `technique` says it's the project's, and its parts count as that call's (E10).
#[test]
fn a_project_technique_wins_over_the_library() {
    let dir = temp_dir("technique-project").join("own");
    let out = emmet()
        .arg("--data-dir")
        .arg(shared_data())
        .args(["new", "--template", "empty"])
        .arg(&dir)
        .output()
        .unwrap();
    assert!(out.status.success(), "{}", text(&out));
    std::fs::create_dir(dir.join("techniques")).unwrap();
    // Named like the library's bush, built differently: two bricks.
    std::fs::write(
        dir.join("techniques/bush.py"),
        "\"\"\"Bush: the project's own, two green bricks.\"\"\"\n\nJOB = \"plant\"\nFAMILY = \"bonded bricks\"\n\
         SCALE = (\"figure\",)\nSTYLE = (\"any\",)\n\n\ndef build(m, x, y, z):\n    \
         m.add(\"3003\", \"Green\", at=(x, y, z))\n    m.add(\"3003\", \"Green\", at=(x, y, z + 3))\n\n\n\
         def example(m):\n    m.use(\"bush\", x=0, y=0, z=0)\n",
    )
    .unwrap();
    std::fs::write(
        dir.join("model.py"),
        "from emmet_dsl import Model, model\n\n\n@model\ndef garden():\n    \"\"\"One bush.\"\"\"\n    m = Model()\n    \
         m.use(\"bush\", x=0, y=0, z=0)\n    return m\n",
    )
    .unwrap();
    let (v, code) = emmet_in(&dir, &["trust"]);
    assert_eq!(code, 0, "{v}");
    let (v, code) = emmet_in(&dir, &["run"]);
    assert_eq!(code, 0, "{v}");
    assert_eq!(v["data"]["parts"], 2, "the project's bush, not the library's: {v:#}");
    let manifest: serde_json::Value =
        serde_json::from_slice(&std::fs::read(dir.join("build/manifest.json")).unwrap()).unwrap();
    assert_eq!(
        manifest["techniques"],
        serde_json::json!([{"name": "bush", "src": "model.py:8", "parts": 2}])
    );
    let (v, code) = emmet_in(&dir, &["technique", "bush"]);
    assert_eq!(code, 0, "{v}");
    assert_eq!(v["data"]["technique"]["source"], "project", "{v:#}");
    let (v, code) = emmet_in(&dir, &["technique", "--job", "plant"]);
    assert_eq!(code, 0, "{v}");
    let plants = v["data"]["jobs"][0]["techniques"].as_array().unwrap();
    let bushes: Vec<&serde_json::Value> = plants.iter().filter(|t| t["name"] == "bush").collect();
    assert_eq!(bushes.len(), 1, "the project's hides the library's: {plants:#?}");
    assert_eq!(bushes[0]["source"], "project");
    // The project's own come first in their job, in a project with no seed and in a words search too.
    assert_eq!(plants[0]["source"], "project", "{plants:#?}");
    let (v, code) = emmet_in(&dir, &["technique", "--words", "green bush"]);
    assert_eq!(code, 0, "{v}");
    let job = v["data"]["jobs"]
        .as_array()
        .unwrap()
        .iter()
        .find(|j| j["job"] == "plant")
        .unwrap_or_else(|| panic!("no plant job: {v:#}"));
    assert_eq!(job["techniques"][0]["source"], "project", "{job:#}");
    // Editing it is a change to the model's sources: the build is out of date.
    let before = manifest["inputs_hash"].clone();
    let path = dir.join("techniques/bush.py");
    let edited = std::fs::read_to_string(&path).unwrap().replace("z + 3", "z + 6");
    std::fs::write(&path, edited).unwrap();
    let (v, code) = emmet_in(&dir, &["run"]);
    assert_eq!(code, 0, "{v}");
    assert_ne!(v["meta"]["inputs_hash"], before, "techniques/ is a source");
}

/// A project technique that leads outside the project (a link) is refused, by m.use and by `technique`, and never passed
/// over for the library's technique of the same name.
#[cfg(unix)]
#[test]
fn a_project_technique_outside_the_project_is_refused() {
    let base = temp_dir("technique-outside");
    let dir = base.join("own");
    let out = emmet()
        .arg("--data-dir")
        .arg(shared_data())
        .args(["new", "--template", "empty"])
        .arg(&dir)
        .output()
        .unwrap();
    assert!(out.status.success(), "{}", text(&out));
    std::fs::write(
        base.join("elsewhere.py"),
        "def build(m, x, y, z):\n    m.add(\"3003\", \"Red\", at=(x, y, z))\n",
    )
    .unwrap();
    std::fs::create_dir(dir.join("techniques")).unwrap();
    std::os::unix::fs::symlink(base.join("elsewhere.py"), dir.join("techniques/bush.py")).unwrap();
    std::fs::write(
        dir.join("model.py"),
        "from emmet_dsl import Model, model\n\n\n@model\ndef garden():\n    \"\"\"One bush.\"\"\"\n    m = Model()\n    \
         m.use(\"bush\", x=0, y=0, z=0)\n    return m\n",
    )
    .unwrap();
    let (v, code) = emmet_in(&dir, &["trust"]);
    assert_eq!(code, 0, "{v}");
    let (v, code) = emmet_in(&dir, &["run"]);
    assert_ne!(code, 0, "{v}");
    assert_eq!(v["error"]["code"], "MODEL_EXEC_FAILED", "{v:#}");
    assert!(
        v["error"]["message"]
            .as_str()
            .unwrap()
            .contains("techniques/bush.py leads outside the project"),
        "{v:#}"
    );
    assert_eq!(v["error"]["details"]["line"], 8, "{v:#}");
    let (v, code) = emmet_in(&dir, &["technique", "bush"]);
    assert_ne!(code, 0, "{v}");
    assert!(
        v["error"]["message"].as_str().unwrap().contains("outside the project"),
        "{v:#}"
    );
}

/// Every technique with a random texture (a `seed` argument) takes its seed from the project's (E10): two seeds build
/// it differently, the same seed rebuilds it byte for byte, a project with no seed builds it with the technique's own
/// default as before, and it builds clean at both seeds. The examples pass their own seed=, which would win, so the
/// model drops it before each call.
#[test]
fn seeded_techniques_follow_the_project_seed() {
    let seeded: Vec<&str> = TECHNIQUES
        .iter()
        .filter(|(_, text)| {
            let sig = &text[text.find("\ndef build(").unwrap_or(0)..];
            sig[..sig.find("):").unwrap_or(0)].contains("seed=")
        })
        .map(|(n, _)| *n)
        .collect();
    assert!(seeded.len() >= 70, "{} seeded techniques", seeded.len());
    let base = temp_dir("technique-seeds");
    let failures = std::sync::Mutex::new(Vec::new());
    std::thread::scope(|scope| {
        for chunk in seeded.chunks(seeded.len().div_ceil(8)) {
            let (base, failures) = (&base, &failures);
            scope.spawn(move || {
                for name in chunk {
                    if let Err(e) = seed_case(base, name) {
                        failures.lock().unwrap().push(format!("{name}: {e}"));
                    }
                }
            });
        }
    });
    let failures = failures.into_inner().unwrap();
    assert!(failures.is_empty(), "{}", failures.join("\n"));
}

/// One seeded technique's case: the placements at seed 11, again at 11, at 4242 (and 77 if those match), with no seed,
/// and with no seed but its default passed outright.
fn seed_case(base: &std::path::Path, name: &str) -> Result<(), String> {
    let dir = base.join(name);
    let out = emmet()
        .arg("--data-dir")
        .arg(shared_data())
        .args(["new", "--template", "empty"])
        .arg(&dir)
        .output()
        .unwrap();
    if !out.status.success() {
        return Err(text(&out));
    }
    // An example that fixes what the seed would pick (the lawn's sockets) gives that up too.
    let fixed = match name {
        "lawn_with_plant_sockets" => "kw.pop(\"sockets\", None)",
        _ => "pass",
    };
    let model = |seed: &str| {
        format!(
            "import inspect\n\nfrom emmet_dsl import Model, model\nfrom emmet_dsl.techniques import {name} as technique\n\n\n\
             @model\ndef example():\n    \"\"\"The technique on its own.\"\"\"\n    m = Model()\n    use = m.use\n\n    \
             def drop_seed(t, **kw):\n        kw.pop(\"seed\", None)\n        {fixed}\n        {seed}\n        return use(t, **kw)\n\n    \
             m.use = drop_seed\n    technique.example(m)\n    {GROUND}    return m\n"
        )
    };
    let toml = std::fs::read_to_string(dir.join("emmet.toml")).unwrap();
    let set_seed = |seed: Option<u64>| {
        let line = seed.map_or(String::new(), |n| format!("seed = {n}\n"));
        let text = toml.replacen("\n[agent]", &format!("\n{line}[agent]"), 1);
        std::fs::write(dir.join("emmet.toml"), text).unwrap();
    };
    let build = |clean: bool| -> Result<String, String> {
        let (v, code) = emmet_in(&dir, &["run"]);
        if code != 0 {
            return Err(format!("run failed: {v}"));
        }
        if clean {
            let (v, code) = emmet_in(&dir, &["check"]);
            if code != 0 || v["data"]["findings"] != serde_json::json!([]) {
                return Err(format!("not clean: {}", v["data"]["findings"]));
            }
        }
        // The parts without their source lines, which move when the model's text does.
        let mut v: serde_json::Value =
            serde_json::from_slice(&std::fs::read(dir.join("build/placements.json")).unwrap()).unwrap();
        for row in v["parts"].as_array_mut().unwrap() {
            row.as_object_mut().unwrap().remove("src");
        }
        Ok(v["parts"].to_string())
    };
    std::fs::write(dir.join("model.py"), model("pass")).unwrap();
    let (v, code) = emmet_in(&dir, &["trust"]);
    if code != 0 {
        return Err(format!("trust: {v}"));
    }
    set_seed(Some(11));
    let a = build(true)?;
    if build(false)? != a {
        return Err("seed 11 built twice differs".into());
    }
    // A short example has few variants, so two seeds may land on the same one; three seeds never all do.
    set_seed(Some(4242));
    if build(true)? == a {
        set_seed(Some(77));
        if build(true)? == a {
            return Err("seeds 11, 4242, and 77 build the same".into());
        }
    }
    set_seed(None);
    let none = build(false)?;
    let default = "kw[\"seed\"] = inspect.signature(technique.build).parameters[\"seed\"].default if t == \
                   technique.__name__.rsplit(\".\", 1)[1] else kw.get(\"seed\")\n        \
                   kw = {k: v for k, v in kw.items() if v is not None}";
    std::fs::write(dir.join("model.py"), model(default)).unwrap();
    if build(false)? != none {
        return Err("a project with no seed doesn't build with the technique's own default".into());
    }
    Ok(())
}

/// The project's seed orders each job's approaches (E10, Barry 2026-12-09): every build starts in a new session that
/// can't see the last, so the doctrine has it take the first approach that suits, and the seed makes that first one
/// differ from project to project. The same seed lists them the same way, no approach is lost or added, a project's own
/// technique still comes first, and with no project, or with `closest` (a build from a photo), by name as before.
#[test]
fn the_project_seed_orders_each_jobs_approaches() {
    use emmet_core::technique::{Query, techniques};
    let ordered = |project: Option<&std::path::Path>, closest: bool| -> Vec<String> {
        let q = Query {
            job: Some("roof".into()),
            closest: closest.then_some(true),
            ..Default::default()
        };
        let t = techniques(&q, project).unwrap();
        assert_eq!(t.jobs.len(), 1, "one job");
        t.jobs[0].techniques.iter().map(|s| s.name.clone()).collect()
    };
    let roofs = |project: Option<&std::path::Path>| ordered(project, false);
    let by_name = roofs(None);
    let mut sorted = by_name.clone();
    sorted.sort();
    assert_eq!(by_name, sorted, "with no project, by name");
    let base = temp_dir("technique-order");
    let project = |name: &str, seed: u64| {
        let dir = base.join(name);
        let out = emmet()
            .env("EMMET_NEW_SEED", seed.to_string())
            .arg("--data-dir")
            .arg(shared_data())
            .args(["new", "--template", "empty"])
            .arg(&dir)
            .output()
            .unwrap();
        assert!(out.status.success(), "{}", text(&out));
        dir
    };
    let mut firsts = std::collections::BTreeSet::new();
    for seed in 1..=8u64 {
        let order = roofs(Some(&project(&format!("s{seed}"), seed)));
        let mut same = order.clone();
        same.sort();
        assert_eq!(same, sorted, "seed {seed} lists the same approaches");
        assert_eq!(
            roofs(Some(&project(&format!("again{seed}"), seed))),
            order,
            "seed {seed} lists them the same way twice"
        );
        firsts.insert(order[0].clone());
    }
    assert!(firsts.len() >= 4, "8 seeds put only {firsts:?} first");
    // A build from a photo or a described look asks for `closest`: the library's order, whatever the seed.
    for seed in [1u64, 5] {
        let dir = base.join(format!("s{seed}"));
        assert_ne!(roofs(Some(&dir)), by_name, "seed {seed} reorders the roofs");
        assert_eq!(ordered(Some(&dir), true), by_name, "seed {seed} with closest: by name");
    }
    // A project's own roof comes before the library's, whatever the seed.
    let own = project("own", 3);
    std::fs::create_dir(own.join("techniques")).unwrap();
    std::fs::write(
        own.join("techniques/zz_own_roof.py"),
        "\"\"\"Own roof: the project's own.\"\"\"\n\nJOB = \"roof\"\nFAMILY = \"slopes and wedges\"\n\
         SCALE = (\"figure\",)\nSTYLE = (\"any\",)\n\n\ndef build(m, x, y, z):\n    \
         m.add(\"3003\", \"Red\", at=(x, y, z))\n\n\ndef example(m):\n    m.use(\"zz_own_roof\", x=0, y=0, z=0)\n",
    )
    .unwrap();
    assert_eq!(roofs(Some(&own))[0], "zz_own_roof");
}

/// A technique called on one line in a loop is one entry in the run's record that says how many times it ran and every
/// word it was given, so technique use counts each call and the variety score sees each choice (E10's review).
#[test]
fn a_looped_technique_call_counts_each_run_and_its_words() {
    let dir = temp_dir("technique-loop").join("loop");
    let out = emmet()
        .arg("--data-dir")
        .arg(shared_data())
        .args(["new", "--template", "empty"])
        .arg(&dir)
        .output()
        .unwrap();
    assert!(out.status.success(), "{}", text(&out));
    std::fs::create_dir(dir.join("techniques")).unwrap();
    std::fs::write(
        dir.join("techniques/post.py"),
        "\"\"\"Post: one brick in a color.\"\"\"\n\nJOB = \"column\"\nFAMILY = \"bonded bricks\"\n\
         SCALE = (\"figure\",)\nSTYLE = (\"any\",)\n\n\ndef build(m, x, y, z, color=\"Red\"):\n    \
         m.add(\"3003\", color, at=(x, y, z))\n\n\ndef example(m):\n    m.use(\"post\", x=0, y=0, z=0)\n",
    )
    .unwrap();
    std::fs::write(
        dir.join("model.py"),
        "from emmet_dsl import Model, model\n\n\n@model\ndef posts():\n    \"\"\"Three posts.\"\"\"\n    m = Model()\n    \
         for i, c in enumerate((\"Red\", \"Blue\", \"Red\")):\n        m.use(\"post\", x=4 * i, y=0, z=0, color=c)\n    \
         return m\n",
    )
    .unwrap();
    let (v, code) = emmet_in(&dir, &["trust"]);
    assert_eq!(code, 0, "{v}");
    let (v, code) = emmet_in(&dir, &["run"]);
    assert_eq!(code, 0, "{v}");
    let manifest: serde_json::Value =
        serde_json::from_slice(&std::fs::read(dir.join("build/manifest.json")).unwrap()).unwrap();
    assert_eq!(
        manifest["techniques"],
        serde_json::json!([{"name": "post", "src": "model.py:9", "parts": 3, "calls": 3,
                            "args": {"color": ["Red", "Blue"]}}]),
        "{manifest:#}"
    );
}

/// An emmet.toml that can't be read is an error from `technique` and `official search`, never a quiet "no seed and no
/// project techniques" (E10's review).
#[test]
fn a_project_that_cant_be_read_is_an_error_not_no_seed() {
    let dir = temp_dir("technique-bad-toml").join("bad");
    let out = emmet()
        .arg("--data-dir")
        .arg(shared_data())
        .args(["new", "--template", "empty"])
        .arg(&dir)
        .output()
        .unwrap();
    assert!(out.status.success(), "{}", text(&out));
    let toml = std::fs::read_to_string(dir.join("emmet.toml")).unwrap();
    std::fs::write(
        dir.join("emmet.toml"),
        toml.replace("schema = 1", "schema = 1\nseed = \"abc\""),
    )
    .unwrap();
    for args in [&["technique", "--job", "roof"][..], &["official", "search", "car"][..]] {
        let (v, code) = emmet_in(&dir, args);
        assert_ne!(code, 0, "{args:?} read a broken emmet.toml as no seed: {v:#}");
        assert_eq!(v["ok"], false, "{v:#}");
    }
}

/// A new project gets a seed at random, so two projects of one prompt differ (E10): the tests' own projects have none.
#[test]
fn a_new_project_gets_a_seed() {
    let base = temp_dir("technique-new-seed");
    let seed_of = |name: &str| -> u64 {
        let dir = base.join(name);
        let out = emmet()
            .env_remove("EMMET_NEW_SEED")
            .arg("--data-dir")
            .arg(shared_data())
            .args(["new", "--template", "empty"])
            .arg(&dir)
            .output()
            .unwrap();
        assert!(out.status.success(), "{}", text(&out));
        let toml = std::fs::read_to_string(dir.join("emmet.toml")).unwrap();
        let line = toml
            .lines()
            .find_map(|l| l.strip_prefix("seed = "))
            .unwrap_or_else(|| panic!("no seed in emmet.toml:\n{toml}"));
        line.trim().parse().unwrap()
    };
    let (a, b) = (seed_of("a"), seed_of("b"));
    assert!((1..=999_999).contains(&a) && (1..=999_999).contains(&b), "{a} {b}");
    assert_ne!(a, b, "two new projects, one seed");
}
