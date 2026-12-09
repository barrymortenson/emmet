# Modern
Also: contemporary, glass, minimalist, office, villa, skyscraper

Contemporary buildings: glass, flat roofs, clean lines, and few colors.

Start from an official model: call `official_models` (`kind: "building"`, "modern house", "office", "villa") and
`start_from` the closest, the newest where several fit, then adapt it in the doctrine's order: recolor in `COLORS`,
remove what the subject lacks and clear `leftover_part`, swap sections (a glass wall, a floor, a roof terrace), and
resize by whole bays or floors. The rules below say what to add to it, or what to build from when nothing is close.

## Rules

- Few colors, large fields: white, light gray, or tan walls with dark gray or black trim, wood (reddish brown or
  medium nougat) as the one warm accent, trans-clear or trans-black glass.
- Clean lines: smooth tiled faces, no wall textures, no ornament; long horizontal runs of window; flat roofs with a
  thin parapet, or a shallow single pitch.
- Big glass: window walls of 1 x 4 x 3 frames or glass panels side by side, a sliding door; at High detail, mullions
  of thin tiles over glass (`snot_panel`, `bracket_side_panel` for the smooth faces).
- The entrance and the ground floor: `glass_double_doors`, a `revolving_door`, or an `entrance_canopy` (each builds
  its own stretch of wall), a `sliding_glass_door`, `modern_shop_window`, `sideways_frame_strip_window`,
  `ladder_plate_blinds`, a `rounded_building_corner`, a `canopy_on_columns`.
- Cantilevers and offsets: an upper floor that overhangs the one below, a carport, a deck (`jettied_floor`,
  `lift_off_floor`).
- Shallow, flat, or green roofs: a roof terrace with a rail, planters, solar panels (`solar_panel`, `potted_plant`,
  `balustrade_parapet`), air-conditioning units and vents (`rooftop_hvac_units`).
- Landscaping is ordered: rectangles of lawn and paving, a pool of trans tiles, clipped hedges, slim trees
  (`flagstone_paving`, `pinwheel_tile_paving`, `lattice_screen_fence`, `clipped_hedge`, `cypress`,
  `tiled_pond_water`, `clear_over_color_depth_water`).
- Interiors are open-plan: one big room, a kitchen island, a long sofa, few objects.
