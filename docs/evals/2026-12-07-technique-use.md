# Technique use: the baseline before E10 (2026-12-07)

Session E10 measures which techniques each run's model used before it adds any. A run now records each `m.use` call
in the model's own code and the parts that call placed (`build/manifest.json`'s `techniques`), and `emmet eval` scores
show it as "Technique use". A technique another technique calls counts toward the outer one, a technique inside a
submodel counts every copy, and the parts no call placed were built by hand.

The runs below were scored again from what they left. Rung E's projects (E1, E5, and E9) were copied out of the
projects folder and rebuilt on `main` at E9's merge, so the parts are each model as its agent wrote it. "Looked up"
lists the techniques the agent read with `technique` in its chat transcript. 3E's technique-prompt projects no longer
exist, so for those only the Codex session logs remain: they show the techniques each run's code called, but not the
parts. All of these runs were by Claude Code, except 3E's Codex runs.

## Rung E

| Run | Parts | By technique | By hand | Techniques used (parts) | Looked up, not used |
|---|---|---|---|---|---|
| Work truck, E1 | 252 | 15 (6 %) | 237 | front_bumper (4), front_grille (8), cab_seat (3) | six_wide_truck_cab, truck_spine_chassis, car_wheels, lift_off_window_cab, windscreen, headlights, light_bar, tail_lights |
| Work truck, E5 | 219 | 96 (44 %) | 123 | truck_spine_chassis (43), smooth_side_stripe ×2 (4), bumper_subassembly (7), grille_light_cluster (9), curved_slope_hood (11), cab_seat (3), clip_mirrors (4), rounded_cab_roof (15) | six_wide_truck_cab, car_wheels, tiled_bed_with_rails, mudguard_wheel_arch, current_car_doors |
| Work truck, E9 | 176 | 0 | 176 | none (started from 60017-1) | none |
| Pickup, E1 | 124 | 25 (20 %) | 99 | car_wheels (18), front_grille (4), cab_seat (3) | six_wide_truck_cab, truck_spine_chassis, lift_off_window_cab, headlights, hinged_tailgate, tail_lights, front_bumper, windscreen, trailer_hitch |
| Pickup, E5 | 158 | 67 (42 %) | 91 | car_wheels (18), curved_slope_hood (11), cab_seat (3), current_car_doors ×2 (16), clip_mirrors (4), rounded_cab_roof (15) | mudguard_wheel_arch, six_wide_truck_cab, tiled_bed_with_rails, truck_spine_chassis, grille_light_cluster, hinged_windscreen, sill_cheese_rocker |
| Pickup, E9 | 151 | 48 (32 %) | 103 | curved_slope_hood (9), current_car_doors ×2 (16), clip_mirrors (4), rounded_cab_roof (19) | car_wheels, mudguard_wheel_arch, grille_light_cluster, tiled_bed_with_rails, six_wide_truck_cab, cab_seat, tail_lights |
| Police car, E1 | 97 | 42 (43 %) | 55 | car_wheels (18), front_bumper (4), headlights (5), tail_lights (12), cab_seat (3) | light_bar, windscreen, front_grille |
| Police car, E5 | 187 | 105 (56 %) | 82 | car_wheels (17), inverted_curve_chin (9), smooth_side_stripe ×4 (20), cab_seat (3), grille_light_cluster (9), curved_slope_hood (18), clip_mirrors (4), window_frame (6), rounded_tail (14), roof_light_bar (5) | mudguard_wheel_arch, current_car_doors, rounded_cab_roof, hinged_windscreen |
| Police car, E9 | 66 | 0 | 66 | none (started from 4436-1) | roof_light_bar |
| Bradbury Building, E1 | 2949 | 383 (13 %) | 2566 | table_and_chairs ×5 (210), display_case_counter (13), bench (5), bookcase ×2 (94), potted_plant ×3 (12), lamp_post ×3 (9), roof_hatch (18), chimney_stack ×2 (22) | masonry_wall, lift_off_floor, sidewalk, module_link_block, window_frame, shop_window, blade_sign, stairs |
| Bradbury Building, E5 | 2936 | 334 (11 %) | 2602 | display_case_counter (17), table_and_chairs ×4 (106), stairs ×2 (117), bookshelf_block (94) | masonry_wall, brick_built_arch, lift_off_floor, window_frame, arched_entrance, inverted_cornice, shop_window, blade_sign, dentil_band |
| Bradbury Building, E9 | 2318 | 148 (6 %) | 2170 | inverted_cornice ×2 (126), modern_street_lamp ×2 (22) | masonry_wall, window_frame, arched_entrance, lift_off_floor, string_course, blade_sign, gable_roof, tree, stairs |

In E9 the parts "by hand" include the official model the run started from. The police car's and the work truck's
techniques were all replaced by the official model's own parts.

## 3E's technique prompts (Codex, from its session logs)

| Prompt | Techniques the code called, 3E's baseline | At 3E's end |
|---|---|---|
| T1: The station | bench, canopy, door_frame, gable_roof, shop_window, window_frame | bench, canopy, door_frame, window_frame |
| T2: A corner shop with an awning | door_frame, lift_off_roof_seat, shop_window | door_frame, lift_off_roof_seat, shop_window, wall_top_tie |
| T3: A cottage with a porch | bench, door_frame, gable_roof, porch_posts, window_frame | bench, door_frame, gable_roof, lean_to_awning, lift_off_roof_seat, porch_posts, window_frame |
| T4: A bus stop | bench, canopy, sidewalk | bench, canopy, sidewalk, snot_panel |
| T5: A café with seats outside | door_frame, shop_window | door_frame, lean_to_awning, shop_window |

## What it shows

- **One way per job.** Where a run used a technique for a door, it was `door_frame`; for a shop front,
  `shop_window`; for a roof, `gable_roof`. No run used a second approach to any of these jobs: the library had one
  for most of them, and the doctrine names one technique per job.
- **Big models are built by hand.** The Bradbury Building placed 6 to 13 % of its parts through techniques. Its walls,
  windows, and cornices were hand-built, though the agent read `masonry_wall`, `window_frame`, and `shop_window`
  each time. On vehicles the share rose from E1 to E5 (6–43 % to 42–56 %), as E4's shaping techniques arrived.
- **Starting from an official model leaves techniques out.** E9's work truck and police car used none.
- **The agents read more than they use.** Each rung E run looked up 3 to 9 techniques it then didn't use: the
  technique didn't fit, or the agent built the job its own way.
