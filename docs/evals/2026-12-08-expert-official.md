# Live eval: Build like an expert, from official models (E9, 2026-12-08)

Scored by `emmet eval --rung expert` (docs/spec/ladder.md, rung E; session E1): from Barry's hand sessions in the app on his plan with `--score`, which sends nothing to an agent (Q-18), or with the fake agents with `--dry-run`. Each subject is sent with its own prompt and photos (or none). Barry scores proportions, recognizability, buildability, and expert style, 0 to 2 each, with the photo beside the render; a subject passes at 6 of 8 with 0 validator errors. The style measures (D-57, docs/spec/expert-style.md) are reported beside the scores, not gated. The photos stay on Barry's Mac (Q-17), so only the renders are here.

<!-- eval:expert-work-truck-claude -->
## Claude Code: work-truck — pass

A blue stake-bed work truck with yellow tanks, in the style of a current LEGO City pickup (Figure scale, Town, no base) (250 to 600 parts), from Barry's hand session in the app. Claude Code (version unknown), model claude-opus-5-5, billed to Max plan. Emmet 0.1.0.

| Score | Required | Result | Detail |
|---|---|---|---|
| Runs and validates with 0 errors | yes | pass | 176 parts, 4 findings (0 errors) |
| Part count | no | pass | 176 parts (a display set of it has 250 to 600) |
| Style measures | no | pass | 67 exposed studs (38.1 per 100 parts); shaping 53 %, basic 25 %, newer 19 %, dated 0 %; 8.8 x 24.8 studs, 22.8 plates tall |
| Started from | no | pass | Based on LEGO set 60017-1 Flatbed Truck ("60017 - Flatbed.ldr"), an LDraw model from the Official Model Repository by Marc Giraudet [Mad_Marc], CC BY 2.0. |
| Built from the photo | yes | pass | the session's first message carried its photos: work-truck (subject), lego-side (style), lego-front (style) |
| First draft within a minute | no | pass | the first build ran 32 s after the first message (≤ 60 s) |
| Barry's rubric | yes | pass | proportions 2, recognizability 2, buildability 2, expert style 2: 8 of 8 (≥ 6) |

![The model Claude Code built of work-truck](2026-12-08-expert-work-truck-claude.png)

62 turns, 9 min 59 s; 5624643 input and 58013 output tokens where the CLI reports them.

Questions: none.

The agent's last message:

> I built the work truck at minifigure scale, starting from LEGO's 60017 Flatbed Truck. It has a blue cab with a white roof, a red stripe along the cab sides, a tandem rear axle, and a stake bed with 12 upright yellow gas tanks behind gray rails and hoops. The red stripe runs at the bottom of the doors, lower than on the real truck, because this cab has no room for it under the windows.
> 
> It's about 25 studs long, 6 wide and 7 bricks tall, with 176 parts. Validate shows no errors, only 4 warnings on the wheel holders: they still hold the wheels, and Emmet just doesn't recognize the newer wheel rims I swapped in. The real truck's long hood is shortened to the set's short nose. There are no knobs yet.
<!-- /eval:expert-work-truck-claude -->

<!-- eval:expert-pickup-claude -->
## Claude Code: pickup — pass

A small four-door pickup truck, rung P's, at minifigure scale (Figure scale, Town, no base) (200 to 500 parts), from Barry's hand session in the app. Claude Code (version unknown), model claude-opus-5-5, billed to Max plan. Emmet 0.1.0.

| Score | Required | Result | Detail |
|---|---|---|---|
| Runs and validates with 0 errors | yes | pass | 151 parts, 1 findings (0 errors) |
| Part count | no | pass | 151 parts (a display set of it has 200 to 500) |
| Style measures | no | pass | 80 exposed studs (53 per 100 parts); shaping 40 %, basic 44 %, newer 26 %, dated 0 %; 10 x 21.4 studs, 21 plates tall |
| Started from | no | pass | Based on LEGO set 60054-1 Light Repair Truck ("60054 - car.ldr"), an LDraw model from the Official Model Repository by Robert Paciorek [bercik], CC BY 2.0. |
| Built from the photo | yes | pass | the session's first message carried its photos: pickup (subject) |
| First draft within a minute | no | fail | the first build ran 62 s after the first message (≤ 60 s) |
| Barry's rubric | yes | pass | proportions 2, recognizability 2, buildability 2, expert style 1: 7 of 8 (≥ 6) |

![The model Claude Code built of pickup](2026-12-08-expert-pickup-claude.png)

83 turns, 11 min 8 s; 6842360 input and 65853 output tokens where the CLI reports them.

Questions: none.

The agent's last message:

> The pickup is built at minifigure scale: a pale blue crew cab 6 studs wide, 21 long and 7 bricks tall, with 151 parts. It has four doors, seats for four figures, a lift-off roof, tinted windows and an open bed. I started from LEGO's 60054 Light Repair Truck, kept its wheels-and-mudguards setup, and rebuilt it 6 wide around a crew cab. The 60054 is 4 wide with only two seats.
> 
> Validate shows no errors and one minor warning: the roof's top layer is a 10-part instruction step, a bit over the target of 8. The mudguards, mirrors and window pillars are black because those parts were never made in Bright Light Blue, the closest LEGO color to the photo. The one knob is **doors open**, which swings all four doors open.
> 
> The photo only shows the front and right side, so the bed and the back are my guesses. A photo from the back or the left side would let me match them.
<!-- /eval:expert-pickup-claude -->

<!-- eval:expert-police-car-claude -->
## Claude Code: police-car — pass

A police car from a prompt alone, no photo (Figure scale, Town, no base) (150 to 400 parts), from Barry's hand session in the app. Claude Code (version unknown), model claude-opus-5-5, billed to Max plan. Emmet 0.1.0.

| Score | Required | Result | Detail |
|---|---|---|---|
| Runs and validates with 0 errors | yes | pass | 66 parts, 2 findings (0 errors) |
| Part count | no | pass | 66 parts (a display set of it has 150 to 400) |
| Style measures | no | pass | 16 exposed studs (24.2 per 100 parts); shaping 56 %, basic 24 %, newer 6 %, dated 0 %; 6 x 13.6 studs, 17.8 plates tall |
| Started from | no | pass | Based on LEGO set 4436-1 Patrol Car ("4436 - Car.ldr"), an LDraw model from the Official Model Repository by Marc Giraudet [Mad_Marc], CC BY 2.0. |
| First draft within a minute | no | fail | no build ran |
| Barry's rubric | yes | pass | proportions 2, recognizability 2, buildability 2, expert style 1: 7 of 8 (≥ 6) |

![The model Claude Code built of police-car](2026-12-08-expert-police-car-claude.png)

35 turns, 3 min 15 s; 1919525 input and 18127 output tokens where the CLI reports them.

Questions: none.

The agent's last message:

> I built a police car from LEGO's 2012 City Patrol Car (set 4436): it's 6 studs wide, about 14 long, 66 parts, blue with a white roof, side stripe and mudguards. I added a raised black light bar on the roof with red and blue lights, switched old parts to the ones current sets use, and reordered the steps so no part goes in after the way to it is blocked.
> 
> Validate shows 0 errors and two warnings, both false alarms. It says the two wheel-holder plates hold nothing, but the wheels are on them. The newer rims have a different part number from the original's, so the checker doesn't match them.
> 
> There are two knobs: `light_colors` (red and blue, or all blue) and `spotlight` (the yellow search light by the windscreen).
<!-- /eval:expert-police-car-claude -->

<!-- eval:expert-bradbury-claude -->
## Claude Code: bradbury — pass

The Bradbury Building, rung P's, as a detailed modular building at minifigure scale (Figure scale, Modern) (1500 to 3000 parts), from Barry's hand session in the app. Claude Code (version unknown), model claude-opus-5-5, billed to Max plan. Emmet 0.1.0.

| Score | Required | Result | Detail |
|---|---|---|---|
| Runs and validates with 0 errors | yes | pass | 2318 parts, 39 findings (0 errors) |
| Part count | no | pass | 2318 parts (a display set of it has 1500 to 3000) |
| Style measures | no | pass | 1750 exposed studs (75.5 per 100 parts); shaping 27 %, basic 51 %, newer 17 %, dated 0 %; 32 x 32 studs, 103.5 plates tall |
| Started from | no | pass | Based on LEGO set 10251-1 Brick Bank ("10251 - First Floor.ldr"), an LDraw model from the Official Model Repository by Merlijn Wissink [Legolijntje], CC BY 2.0. |
| Built from the photo | yes | pass | the session's first message carried its photos: bradbury (subject) |
| First draft within a minute | no | fail | the first build ran 463 s after the first message (≤ 60 s) |
| Barry's rubric | yes | pass | proportions 2, recognizability 2, buildability 2, expert style 1: 7 of 8 (≥ 6) |

![The model Claude Code built of bradbury](2026-12-08-expert-bradbury-claude.png)

115 turns, 23 min 34 s; 18251065 input and 140431 output tokens where the CLI reports them.

Questions: none.

The agent's last message:

> I built the Bradbury as a corner modular on a 32 x 32 baseplate. I kept the sidewalk from LEGO's Brick Bank set and built the rest. The long Third Street face with the fire escape is the front, and Broadway is the right side, with the BRADBURY blade sign and the arched entrance. To fit the base, I shortened both street faces to 24 studs. That makes the model about half as long as the real building is for its height, so it reads taller than the photo.
> 
> The building is 24 x 24 studs and 34 bricks tall, with 2,318 parts. The checks show 0 errors. Some floor-plate and cornice steps run past 8 parts, which is normal for long runs of one plate. Inside, there's a glass skylight over an open atrium ringed by black railings, and furnished offices on each floor. The sign has a column of white lamps instead of letters, because no lettered part exists to spell BRADBURY.
> 
> Two knobs: `office_floors` sets 1 to 3 office floors and `fire_escape` turns the fire escape on or off. Each floor lifts off so you can see inside.
<!-- /eval:expert-bradbury-claude -->

## Summary: from official models (E6 to E8, H-30), against the baseline and E5

The same four prompts, photos, and build settings as the baseline (`docs/evals/2026-12-05-expert.md`) and E5's after
runs (`docs/evals/2026-12-06-expert-after.md`), on the same plan, driven through the app the same way (Q-18). This
time the agent had `official_models` and `start_from` (E7) and the doctrine's "Adapt, don't invent" (E8). Every run
called `official_models` before its first draft and started from an official model; each one's credit is in its
"Started from" line above and in its project's CARD.md. Barry scored each build against its photo on 2026-12-07, on
the scoring page, with the baseline, the E5 build, and the official model it started from beside it.

| Subject | Started from | Parts | Exposed studs per 100 | Shaping | Basic | Proportions | Recognizable | Buildable | Expert style | Total |
|---|---|---|---|---|---|---|---|---|---|---|
| Work truck | 60017-1 Flatbed Truck | 252 → 219 → 176 | 52.8 → 42 → 38.1 | 37 → 41 → 53 % | 47 → 45 → 25 % | 1 → 1 → 2 | 1 → 1 → 2 | 2 → 2 → 2 | 0 → 0 → 2 | 4 → 4 → 8 of 8 |
| Pickup | 60054-1 Light Repair Truck | 124 → 158 → 151 | 66.1 → 30.4 → 53 | 36 → 38 → 40 % | 42 → 47 → 44 % | 0 → 0 → 2 | 0 → 1 → 2 | 1 → 2 → 2 | 0 → 0 → 1 | 1 → 3 → 7 of 8 |
| Police car | 4436-1 Patrol Car | 97 → 187 → 66 | 64.9 → 28.9 → 24.2 | 45 → 48 → 56 % | 34 → 40 → 24 % | 0 → 0 → 2 | 0 → 0 → 2 | 1 → 2 → 2 | 0 → 0 → 1 | 1 → 2 → 7 of 8 |
| Bradbury Building | 10251-1 Brick Bank (its sidewalk) | 2,949 → 2,936 → 2,318 | 37.5 → 6.6 → 75.5 | 33 → 27 → 27 % | 37 → 51 → 51 % | 2 → 1 → 2 | 2 → 2 → 2 | 2 → 2 → 2 | 1 → 0 → 1 | 7 → 5 → 7 of 8 |

Each cell reads baseline → after E5 → E9. Barry scored buildability on all four, so it counts on all four.

### Rung E's bar: cleared

| Bar (E9) | Result |
|---|---|
| Expert style 1 or more on every vehicle | pass: work truck 2, pickup 1, police car 1 (all three were 0 in the baseline and after E5) |
| No subject's total below the baseline | pass: 4 → 8, 1 → 7, 1 → 7, and 7 → 7 |
| The mean total up at least 1.5 of 8 over the baseline | pass: 3.25 → 7.25, up 4.0 (E5 was 3.5) |
| A build that could stand beside a current set (what good looks like) | the work truck: expert style 2, the rubric's "it could stand beside a current set" |

### Barry's notes, in his words (typos fixed)

- Pickup, expert style: "The style is still a little off, and the doors have parts over them, making them
  non-functional."
- Police car, expert style: "Does not appear to have working doors; LEGO doors are a perfect use for a car, I would
  expect an expert to use them."
- Bradbury Building: "Pretty good overall. The placement of the street light is questionable, but overall this looks
  pretty good. I would have liked to have had the corner design at an angle like the photo, but this is overall good
  design."

### What the report shows (no changes made)

- **Starting from an official model fixed proportions first.** Every vehicle scored 2 on proportions, against 0 or 1
  before. The work truck is 8.8 x 24.8 studs where E5's was 10 x 31.4, and the police car is 6 x 13.6, a City car's
  size. The agent kept the official chassis and adapted the body: the work truck shortened the real truck's hood to
  the set's nose, and the pickup rebuilt the 4-wide 60054 car 6 wide around a crew cab.
- **Doors are what's left on the cars.** Both the pickup and the police car lost working doors: the pickup's doors
  are covered by parts over them, and the police car has none that open.
  Neither the doctrine nor a check says that a figure-scale car keeps opening doors.
- **`leftover_part` warned falsely on two builds.** The work truck (4) and the police car (2) swapped in newer wheel
  rims, and the rule reported the original wheel holders as holding nothing, since it matches what a holder held by
  part number. Both agents said so in their last message. It's a false positive in E7's rule, recorded here, not
  fixed.
- **The Bradbury Building kept only the Brick Bank's sidewalk.** No current modular's facade is close to the
  Bradbury's, so the agent kept the set's corner sidewalk and baseplate and built the stories above it itself, which the
  doctrine allows when nothing is close. It scored as the baseline did (7), now on a 32 x 32 base with a square
  corner where the photo has an angled one. Its exposed studs rose (75.5 per 100) because the baseplate and sidewalk
  count. The OMR names this model "First Floor", which is the set's ground floor.
- **Faster, cheaper vehicles.** The police car took 3 min 15 s and 1.9M input tokens (E5: 11 min 56 s, 4.7M). The
  other runs took about as long as E5's.
- **The run script.** E5's height question was answered "No base" because it contained the word "base"; this run's
  script answers a height or story question with the recommended option. No run asked a question this time.
