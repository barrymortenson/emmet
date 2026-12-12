# Live eval: the technique prompts (2026-12-08)

Run by `emmet eval --rung T1` to `T5` (docs/spec/ladder.md, "Technique prompts", session 3E): one run per prompt and agent on the eval API keys, headless, at figure scale on a 32 × 32 base, with questions answered from the prompts' script.

<!-- eval:t1-claude -->
## Rung T1: The station, Claude Code — pass

**Prompt:** Build a small train station on a green 32 × 32 baseplate: a platform with a canopy over it, two benches under the canopy, and a ticket booth with a door at one end of the platform. Give me sliders for the platform length, the canopy style, and the station colors.

Claude Code (version unknown), model claude-opus-5-5, billed to Max plan. Emmet 0.1.0.

| Score | Required | Result | Detail |
|---|---|---|---|
| Runs and validates with 0 errors | yes | pass | 347 parts, 0 findings (0 errors) |
| figure_clearance | yes | pass | 0 findings, 0 allowed, in 3 spaces kept clear |
| Budget | no | pass | 7 min 7 s (≤ 20 min, a hand session: its time includes the answers), 62 turns (≤ 80), ended: completed |
| Technique use | no | pass | 11 techniques, 13 calls, placed 232 of 347 parts (66 %); 115 built by hand: track_straight_run (2), platform_edge (14), canopy ×2 (96), bench (10), fence (13), street_furniture (1), window_frame ×2 (34), door_frame (15), lift_off_roof_seat (16), hip_roof (25), lamp_post (6) |

![The model Claude Code built](2026-12-08-t1-claude.png)

Usage: 3551112 input and 41274 output tokens (where the CLI reports them; the provider's console has the cost).

Questions: none.

The agent's last message:

> The station is built: a 28-stud platform with a yellow safety line along the track, a canopy over 20 studs of it, two benches, and a 6 × 6 ticket booth at the right end. It's 347 parts, and the checks find no problems at the default settings or at either end of the length slider.
> 
> The booth has a ticket window facing the track, a door at the back with steps down to a path, and a roof that lifts off. I also added a platform clock, a station sign, a railing, lamps and trees.
> 
> Your three sliders are platform length (24–32 studs), canopy style (gabled or flat, and the booth roof matches), and station colors (cream and maroon, red brick, or modern blue). The platform can't go shorter than 24 studs, because below that the canopy has room for only one bench.
<!-- /eval:t1-claude -->

<!-- eval:t2-claude -->
## Rung T2: A corner shop with an awning, Claude Code — pass

**Prompt:** Build a corner shop on a green 32 × 32 baseplate: shop windows along two walls that meet at the corner, a door, an awning over the windows and the door, and a flat roof with a sign. Give me sliders for the shop's width, the awning color, and the wall color.

Claude Code (version unknown), model claude-opus-5-5, billed to Max plan. Emmet 0.1.0.

| Score | Required | Result | Detail |
|---|---|---|---|
| Runs and validates with 0 errors | yes | pass | 493 parts, 1 findings (0 errors): step_size 1 |
| figure_clearance | yes | pass | 0 findings, 0 allowed, in 2 spaces kept clear |
| Budget | no | pass | 9 min 7 s (≤ 20 min, a hand session: its time includes the answers), 73 turns (≤ 80), ended: completed |
| Technique use | no | pass | 9 techniques, 19 calls, placed 222 of 493 parts (45 %); 271 built by hand: tiled_sidewalk_curb ×2 (93), modern_street_lamp ×2 (18), street_furniture ×4 (7), door_frame ×2 (4), display_case_counter (17), tree ×2 (20), window_frame ×4 (36), studs_out_shop_sign (15), rooftop_hvac_units (12) |

![The model Claude Code built](2026-12-08-t2-claude.png)

Usage: 4220264 input and 55323 output tokens (where the CLI reports them; the provider's console has the cost).

Questions: none.

The agent's last message:

> I built the corner shop at the front-right corner of the base, so the iso view looks straight at the corner. It's 20 × 16 studs and about 8 bricks tall to the top of the sign, with tall windows down the front and side walls, glass doors at the front, red-and-white striped awnings, and a flat roof with a sign and air-conditioning units. Around it are sidewalks with lamps, plus a back yard with trees and bins. It has 493 parts, and the check finds no errors. The one warning is a sign step of 9 parts, one over the 8-part target.
> 
> The three sliders are `shop_width` (16 to 24 studs; a wider shop gets more front windows), `awning_color`, which also colors the front door, and `wall_color` (default Sand Green). Widths 16 and 24 and one other color pair also check clean. None of LEGO's official models fit a shop whose width can change, so I built it from Emmet's own shop pieces instead of adapting one.
<!-- /eval:t2-claude -->

<!-- eval:t3-claude -->
## Rung T3: A cottage with a porch, Claude Code — pass

**Prompt:** Build a cottage with a covered front porch on a green 32 × 32 baseplate: the front door opens onto the porch, the porch has its own roof on posts, the house has a sloped roof, and there's a bench on the porch. Give me sliders for the cottage's width, the porch depth, and the wall and roof colors.

Claude Code (version unknown), model claude-opus-5-5, billed to Max plan. Emmet 0.1.0.

| Score | Required | Result | Detail |
|---|---|---|---|
| Runs and validates with 0 errors | yes | pass | 489 parts, 1 findings (0 errors): step_size 1 |
| figure_clearance | yes | pass | 0 findings, 0 allowed, in 3 spaces kept clear |
| Budget | no | pass | 9 min 43 s (≤ 20 min, a hand session: its time includes the answers), 68 turns (≤ 80), ended: completed |
| Technique use | no | pass | 13 techniques, 16 calls, placed 416 of 489 parts (85 %); 73 built by hand: door_frame (18), window_frame ×3 (73), bench (5), potted_plant (6), lean_to_awning (53), banded_chimney (55), lift_off_roof_seat (20), gable_roof (127), garden_gate (16), flower_bed (11), bush ×2 (16), lamp_post (3), tree (13) |

![The model Claude Code built](2026-12-08-t3-claude.png)

Usage: 3399571 input and 56471 output tokens (where the CLI reports them; the provider's console has the cost).

Questions: none.

The agent's last message:

> The cottage is built: 14 × 10 studs with a 5-stud-deep porch, 489 parts. Validation shows no errors and one warning, which comes from a library technique that puts 10 roof-seat tiles in one step. I built it from Emmet's techniques instead of starting from an official set, because the width slider needed a model that resizes. The porch roof is hinged to the front wall and rests on two posts, with a bench under it, and the gable roof lifts off to show the furnished room.
> 
> You have four sliders: **cottage_width** (10–18), **porch_depth** (4–8), **wall_color** and **roof_color**. I checked the extremes and some odd combinations, and none of them gives an error. At porch depths of 6 and 8, the deck runs one stud past the posts. That's because the porch roof only comes in certain depths.
<!-- /eval:t3-claude -->

<!-- eval:t4-claude -->
## Rung T4: A bus stop, Claude Code — pass

**Prompt:** Build a bus stop on a green 32 × 32 baseplate: a stretch of sidewalk, a shelter with a roof and a back wall, a bench in the shelter, a bus stop sign on a pole, and a trash can. Give me sliders for the shelter's length, the roof color, and whether the shelter has an advertising panel.

Claude Code (version unknown), model claude-opus-5-5, billed to Max plan. Emmet 0.1.0.

| Score | Required | Result | Detail |
|---|---|---|---|
| Runs and validates with 0 errors | yes | pass | 287 parts, 0 findings (0 errors) |
| figure_clearance | yes | pass | 0 findings, 0 allowed, in 1 spaces kept clear |
| Budget | no | pass | 10 min 4 s (≤ 20 min, a hand session: its time includes the answers), 63 turns (≤ 80), ended: completed |
| Technique use | no | pass | 2 techniques, 2 calls, placed 28 of 287 parts (9 %); 259 built by hand: modern_street_lamp (10), tree (18) |

![The model Claude Code built](2026-12-08-t4-claude.png)

Usage: 5140259 input and 59969 output tokens (where the CLI reports them; the provider's console has the cost).

Questions: none.

The agent's last message:

> I built the bus stop on the green 32 × 32 baseplate. It has 287 parts and `validate` reports 0 errors and 0 warnings. The sidewalk is 32 × 12 studs with a curb and a yellow tactile strip. The glass shelter is 6 bricks tall to the roof, with a bench inside, and there's a yellow bus stop sign above a timetable on a pole, a green trash can, a street lamp, and trees, a hedge, and flowers on the grass behind.
> 
> I started from the bus stop in LEGO set 7641 City Corner. Its shelter is only 2 bricks high, too low for a figure, so I kept its layout and rebuilt the shelter in glass.
> 
> The three sliders:
> - **`shelter_length`:** 6 to 18 studs, one glass panel per 4 studs.
> - **`roof_color`:** eight colors to pick from.
> - **`ad_panel`:** on, it puts a beach poster on the outside of the right end, with a route map inside; off, that end is glass.
> 
> I checked the longest and shortest shelters with other roof colors and the panel on and off, and all came back clean. To get there, I marked the 12 glass panes as allowed: the validator flags them as overlapping and unsupported, but they sit in their frames where LDraw expects them.
<!-- /eval:t4-claude -->

<!-- eval:t5-claude -->
## Rung T5: A café with seats outside, Claude Code — pass

**Prompt:** Build a small café on a green 32 × 32 baseplate: a one-story building with a door and big front windows, a striped awning over the front, and tables with chairs outside on the sidewalk. Give me sliders for the number of tables, the awning colors, and the wall color.

Claude Code (version unknown), model claude-opus-5-5, billed to Max plan. Emmet 0.1.0.

| Score | Required | Result | Detail |
|---|---|---|---|
| Runs and validates with 0 errors | yes | pass | 787 parts, 19 findings (0 errors): step_size 19 |
| figure_clearance | yes | pass | 0 findings, 0 allowed, in 14 spaces kept clear |
| Budget | no | fail | 9 min 45 s (≤ 20 min, a hand session: its time includes the answers), 99 turns (≤ 80), ended: completed |
| Technique use | no | pass | 14 techniques, 19 calls, placed 432 of 787 parts (54 %); 355 built by hand: door_frame ×2 (4), display_case_counter (22), table_and_chairs ×2 (55), shop_window (28), ornate_lamp_post ×2 (8), potted_plant (10), wall_lamp_bracket (15), striped_awning (62), studs_out_shop_sign (15), lift_off_roof_seat (30), inverted_cornice (60), pinwheel_tile_paving ×2 (62), flower_bed ×2 (37), bush (24) |

![The model Claude Code built](2026-12-08-t5-claude.png)

Usage: 6770202 input and 58090 output tokens (where the CLI reports them; the provider's console has the cost).

Questions: none.

The agent's last message:

> I built the café, and it checks out with 0 errors. It's a 24 × 16 stud building on the 32 × 32 baseplate, and it has 787 parts. In front there's a green door between two big shop windows, a striped awning, a sign and a white cornice. The flat roof lifts off to show a checkered floor, a glass counter and two tables. Outside are three tables with chairs on a 10-stud sidewalk, plus lamp posts, flower beds and a back yard. The only warnings are 19 steps that have more parts than the usual eight, mostly in long plain runs.
> 
> I tried starting from LEGO's Cafe Corner, but its ground floor is an L-shaped corner block, so I built a new café in that set's style. I left the set's credit in.
> 
> The sliders are `tables` (0 to 4), `awning_color` and `awning_stripe` for the two stripes, and `wall_color`. `awning_color` also colors the door and the sign, so if you pick a color the door was never made in, the check will flag it. I tested 4 tables with red awning and sand green walls, and 0 tables with yellow awning and dark red walls, and both came back clean.
<!-- /eval:t5-claude -->
