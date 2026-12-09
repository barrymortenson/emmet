# Town
Also: city, village, houses, house, cottage, modular, street, shop, shops

Houses, cottages, shops, and streets at figure scale (`guide figure-scale` for the sizes). What makes a building read
as a real one with character, not a box with holes in it.

## Start from an official model

The Modular Buildings and Creator houses are the bar for a town building. Call `official_models` first
(`kind: "building"`, the footprint you want) and `start_from` the closest, the newest where several fit: a hotel, a
shop, a corner building, a cottage. Adapt it (the doctrine's order): recolor its walls and roof in `COLORS`, remove
what the subject lacks and clear `leftover_part`, swap its facade's sections (a shopfront, a floor, a roof) for the
subject's, and resize by whole bays or floors, never by stretching. The techniques below are additions to it, or
what you build from when nothing is close; then keep the closest model's floors, stairs, and roof seat.

The techniques named here are some of each job's approaches, in no order and none the default: `technique` with the job
(and `style: "town"`) sets them all side by side. It lists them in this project's own order: take the first that suits
this building's look.

## Character

- No face is symmetric. One big feature per face (a bay window, a porch, a cross gable, a chimney), never two at the
  same spot, and the front door off center. A town building may be symmetric about its entrance, then breaks it with
  a sign, a lamp, or a balcony on one side.
- Two or three wall textures, never one. The heavier one goes on the lower third: a stone or brick plinth or
  wainscot, then plaster, siding, or timber above (`wainscot_split_wall`, `masonry_wall`, `two_tone_masonry`,
  `plaster_with_exposed_stones`, `clapboard_siding`, `half_timber_band`, `timber_frame_panels`, `log_bow_wall`,
  `bracket_bond_wall`). Contrast corners
  (`quoin_corner`, `rusticated_stone_pilaster`).
- Nothing flush for long. Sills and string courses stand a plate proud, pilasters a plate to a stud, windows and doors
  sit a stud back, signs and awnings stand 1 to 2 studs out. That relief is most of what reads as architecture
  (`string_course`, `window_sill`, `window_hood`, `panel_pilaster`, `dentil_band`, `wall_top_cornice`,
  `inset_motif_cornice`, `inverted_arch_pediment`, `climbing_ivy_trellis`).
- Steep, overhanging roofs. A cottage roof is 45° and as tall as its walls; it overhangs a stud at the eaves and its
  edge is finished (`eaves_fascia`). A shallow roof reads as modern or Mediterranean.
- A chimney, always taller than the ridge by 1 to 2 bricks, with pots (`chimney_stack`, `banded_chimney`,
  `stepped_chimney_with_pots`, `hollow_drop_chimney`, `smoking_chimney_plume`).
- Stories read as stories: a different color or texture per story (`two_story_color_split`), a ledge of rough stone
  under a jettied or set-back story (`rough_stone_ledge`), a balcony on corbels (`corbelled_balcony`). A storybook or
  cartoon house paints its wall in blocks of bright color, each with its own window (`color_block_facade`).
- About one small detail every 2 to 3 studs of face: a lamp, a window box, a downpipe, a sign, a planter
  (`window_box`, `wall_lamp_bracket`, `downpipe`, `hanging_planter`, `blade_sign`, `printed_tile_plaque`,
  `hanging_emblem_sign`, `neon_sign_on_arms`).

## Palette

Four or five colors plus one accent. The roof differs from every wall color; window frames and shutters share one
color; the accent shows 3 to 6 times (flowers, a lantern, the door). A town street gives each building, and each story
of a tall one, its own 2 or 3 colors.

- Cottage: white or tan plaster, medium nougat or dark bluish gray stone, dark red or dark bluish gray roof, dark
  green or reddish brown door and shutters.
- Town house: medium nougat or dark orange brick, tan stone trim, white window frames, sand blue or dark red roof.

## Openings

- Door: `door_frame` (a 1 x 4 x 6 door in its frame), `plank_door`, `pillar_flanked_door`, `angled_corner_door` (a
  cut corner), or `sliding_glass_door`; a `doorstep_and_mat` or steps up to it; a `door_hood`, `turned_post_porch`,
  `porch_posts`, `canopy_on_columns`, or `clip_flag_awning` over it.
- Windows: `shuttered_window`, `window_frame`, `bay_window`, `one_stud_angled_bay`, `twin_arched_window`,
  `candle_mullion_arch`, `stacked_plate_stained_glass`, `ladder_plate_blinds` (blinds behind the glass),
  `sideways_frame_strip_window`, `round_window` (in a gable); dress
  them with `window_sill`, `window_hood`, `eyebrow_arch_hood`, `dome_window_hood`, `window_box`; a small window under
  a sloped hood in a gable or an attic (`slope_hood_small_window`).
- A garage or workshop: `panel_garage_door`. A porch roof on wing plates: `wing_plate_porch_roof`.
- Shops: `modern_shop_window`, `shop_window`, `lattice_shopfront`, `storefront_pilasters`, `studs_out_shop_sign`,
  `striped_awning`, `scalloped_awning`, `signboard_beam`, `rounded_building_corner` (a corner shop), `round_corner_bay`.
- The entrance carries a shop or a grand building: never a plain single door there. A shop gets `glass_double_doors`
  (with a `door_hood` or `canopy` over it) or an `entrance_canopy` over its door; a hotel, bank, or department store a
  `revolving_door`, a `grand_portico_entrance` (columns, steps, a pediment; `fluted_snot_column`), or an
  `arched_entrance`. Each builds its own stretch of wall: pick one per doorway.
- Relief on a modular's face: `snot_masonry_quoins` (a stone ground floor), `window_surround_frame`,
  `window_flower_box`, `inverted_cornice` at the roofline.

## Roofs

Any of `gable_roof`, `hip_roof`, `staggered_curved_slope_roof`, `round_brick_rod_roof` (barrel tiles),
`sideways_brick_curved_roof` (a curved roof), `cone_tessellated_roof` (a turret), `mansard_module` (a town house's steep
top story), `cross_gable` (breaks a long roof, carries a nameplate), `roof_dormer`, `curved_dormer`, `mini_dormer`,
`ridge_cap`, `roof_cresting`, `studs_up_snow_roof` or `snow_cap` in winter. Roof surfaces: plain slopes at Low detail,
`plate_shingle_roof`, `tile_stripe_shingles`, `overlap_tile_roof`, or `tiled_roof_panel` at High; a `ribbed_hip_roof`
for a pavilion or a shop. Seat it with `lift_off_roof_seat` so it lifts off, or build it on a
`roof_eaves_overhang_frame` that overhangs the walls a stud and lifts off with it. Small roofs: a `lean_to_awning` over
a porch or a back door, a `roof_hatch` in a flat roof, a `curved_skylight`. A ridge of round bricks:
`round_brick_ridge`. A chimney built sideways against a gable: `sideways_chimney_column`.

## Layout

- A cottage: a rectangle 12 to 16 by 8 to 10 on a 32 x 32 base, raised a brick (`lattice_skirt_foundation` under a
  porch), with the garden as big as the house: a path to the door, a fence and gate, beds, a tree, a bench
  (`guide landscaping`).
- A town building: 16 or 32 wide, about 24 deep, with 6 to 8 studs of tiled sidewalk in front (`tiled_sidewalk_curb`,
  `curved_curb_corner` at a corner, `pinwheel_tile_paving`, `gutter_drain_inlet`, `modern_street_lamp` or
  `ornate_lamp_post`, `pole_street_sign`, `bollard_row`, `street_furniture`). Pilasters 2 studs wide at each end and
  between bays, a string course at each floor line, a cornice or `balustrade_parapet` on top. Stories stack and lift
  off (`lift_off_floor`).
- Inside, every room says what the building is (`guide interiors`).

## Common mistakes

- One color and one texture for every wall: add a plinth and a second texture.
- Windows with nothing around them: give each a sill and a hood, or shutters, or a box.
- A roof that stops at the wall: overhang it a stud.
- A house in the middle of a bare baseplate: landscape the rest.
- A plain single door on a shop or a grand building: give it a grand entrance (Openings).
