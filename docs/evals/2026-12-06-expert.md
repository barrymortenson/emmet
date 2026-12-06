# Live eval: Build like an expert, after E2 to E5 (2026-12-06)

Scored by `emmet eval --rung expert` (docs/spec/ladder.md, rung E; session E1): from Barry's hand sessions in the app on his plan with `--score`, which sends nothing to an agent (Q-18), or with the fake agents with `--dry-run`. Each subject is sent with its own prompt and photos (or none). Barry scores proportions, recognizability, buildability, and expert style, 0 to 2 each, with the photo beside the render; a subject passes at 6 of 8 with 0 validator errors. The style measures (D-57, docs/spec/expert-style.md) are reported beside the scores, not gated. The photos stay on Barry's Mac (Q-17), so only the renders are here.

<!-- eval:expert-work-truck-claude -->
## Claude Code: work-truck — fail

A blue stake-bed work truck with yellow tanks, in the style of a current LEGO City pickup (Figure scale, Town, no base) (250 to 600 parts), from Barry's hand session in the app. Claude Code (version unknown), model claude-opus-5-5, billed to Max plan. Emmet 0.1.0.

| Score | Required | Result | Detail |
|---|---|---|---|
| Runs and validates with 0 errors | yes | pass | 219 parts, 3 findings (0 errors) |
| Part count | no | pass | 219 parts (a display set of it has 250 to 600) |
| Style measures | no | pass | 92 exposed studs (42 per 100 parts); shaping 41 %, basic 45 %, newer 22 %, dated 0 %; 10 x 31.4 studs, 26 plates tall |
| Built from the photo | yes | pass | the session's first message carried its photos: work-truck (subject), lego-side (style), lego-front (style) |
| First draft within a minute | no | pass | the first build ran 31 s after the first message (≤ 60 s) |
| Barry's rubric | yes | fail | proportions 1, recognizability 1, buildability 2, expert style 0: 4 of 8 (≥ 6) |

![The model Claude Code built of work-truck](2026-12-06-expert-work-truck-claude.png)

71 turns, 11 min 18 s; 5501001 input and 65633 output tokens where the CLI reports them.

Questions: none.

The agent's last message:

> The truck is 6 studs wide, 31 long, and 26 plates tall to the cab roof, in 219 parts. That's about a quarter of the real truck's length. `validate` reports no errors. Three style warnings remain, mostly about exposed studs and plain plates in the chassis and wheel arches it's built on.
> 
> The knobs are `tanks`, which sets how many of the 7 yellow tanks ride in the bed, and `rails`, which turns the gray stake rails on or off. I checked the no-tanks, no-rails setting too, and it's clean. The two-tone look follows the photo: white hood top and roof, a red stripe, and blue below.
> 
> The tanks only show a little above the side boards, less than in the photo. I could raise them by adding a second, higher layer of tanks.
<!-- /eval:expert-work-truck-claude -->

<!-- eval:expert-pickup-claude -->
## Claude Code: pickup — fail

A small four-door pickup truck, rung P's, at minifigure scale (Figure scale, Town, no base) (200 to 500 parts), from Barry's hand session in the app. Claude Code (version unknown), model claude-opus-5-5, billed to Max plan. Emmet 0.1.0.

| Score | Required | Result | Detail |
|---|---|---|---|
| Runs and validates with 0 errors | yes | pass | 158 parts, 2 findings (0 errors) |
| Part count | no | pass | 158 parts (a display set of it has 200 to 500) |
| Style measures | no | pass | 48 exposed studs (30.4 per 100 parts); shaping 38 %, basic 47 %, newer 23 %, dated 1 %; 10 x 22.6 studs, 21 plates tall |
| Built from the photo | yes | pass | the session's first message carried its photos: pickup (subject) |
| First draft within a minute | no | pass | the first build ran 28 s after the first message (≤ 60 s) |
| Barry's rubric | yes | fail | proportions 0, recognizability 1, buildability 2, expert style 0: 3 of 8 (≥ 6) |

![The model Claude Code built of pickup](2026-12-06-expert-pickup-claude.png)

75 turns, 8 min 50 s; 4782794 input and 53886 output tokens where the CLI reports them.

Questions: none.

The agent's last message:

> I built your compact crew-cab pickup at minifigure scale: 6 studs wide, 21 long, and 7 plates tall (about 2⅓ bricks), in 158 parts. It has four seats, four doors that open, a lift-off roof, and a bed with a tailgate. The body is Bright Light Blue, but the wheel arches are black because that mudguard was never made in that blue.
> 
> The checks found no errors and two style warnings: some studs show inside the cab, and the floor uses more plain plates than a current set would. The knobs are doors (closed, driver's side, or all open) and cargo (a crate and a toolbox in the bed). A photo from the side or back would let me match the bed and tail more closely.
<!-- /eval:expert-pickup-claude -->

<!-- eval:expert-police-car-claude -->
## Claude Code: police-car — fail

A police car from a prompt alone, no photo (Figure scale, Town, no base) (150 to 400 parts), from Barry's hand session in the app. Claude Code (version unknown), model claude-opus-5-5, billed to Max plan. Emmet 0.1.0.

| Score | Required | Result | Detail |
|---|---|---|---|
| Runs and validates with 0 errors | yes | pass | 187 parts, 3 findings (0 errors) |
| Part count | no | pass | 187 parts (a display set of it has 150 to 400) |
| Style measures | no | pass | 54 exposed studs (28.9 per 100 parts); shaping 48 %, basic 40 %, newer 29 %, dated 1 %; 10 x 20.4 studs, 28 plates tall |
| First draft within a minute | no | pass | the first build ran 18 s after the first message (≤ 60 s) |
| Barry's rubric | yes | fail | proportions 0, recognizability 0, buildability 2, expert style 0: 2 of 8 (≥ 6) |

![The model Claude Code built of police-car](2026-12-06-expert-police-car-claude.png)

69 turns, 11 min 56 s; 4660671 input and 72674 output tokens where the CLI reports them.

Questions: none.

The agent's last message:

> I built a white City-style police car, 6 studs wide and about 20 long, from 187 parts. It has POLICE on both doors, a blue stripe on the rear quarters, black sills and bumpers, studs-forward headlights and grille, a rounded roof with a red and blue light bar, and seats for a driver, a passenger and one person in the back.
> 
> There are no errors. Three warnings remain: 54 studs still show (mostly on the seats, or hidden under the mudguards and hood), shaped parts are 48% of the car where current sets are about half, and one hood step has 9 parts instead of 8. The two knobs are `light_bar`, which turns the roof light bar on or off, and `rear_seat`, which swaps the back seat for a flat cargo floor.
<!-- /eval:expert-police-car-claude -->

<!-- eval:expert-bradbury-claude -->
## Claude Code: bradbury — fail

The Bradbury Building, rung P's, as a detailed modular building at minifigure scale (Figure scale, Modern) (1500 to 3000 parts), from Barry's hand session in the app. Claude Code (version unknown), model claude-opus-5-5, billed to Max plan. Emmet 0.1.0.

| Score | Required | Result | Detail |
|---|---|---|---|
| Runs and validates with 0 errors | yes | pass | 2936 parts, 0 findings (0 errors) |
| Part count | no | pass | 2936 parts (a display set of it has 1500 to 3000) |
| Style measures | no | pass | 195 exposed studs (6.6 per 100 parts); shaping 27 %, basic 51 %, newer 22 %, dated 0 %; 25 x 34 studs, 104 plates tall |
| Built from the photo | yes | pass | the session's first message carried its photos: bradbury (subject) |
| First draft within a minute | no | fail | the first build ran 567 s after the first message (≤ 60 s) |
| Barry's rubric | yes | fail | proportions 1, recognizability 2, buildability 2, expert style 0: 5 of 8 (≥ 6) |

![The model Claude Code built of bradbury](2026-12-06-expert-bradbury-claude.png)

106 turns, 21 min 20 s; 13491075 input and 127706 output tokens where the CLI reports them.

Questions:

- "The real Bradbury is 5 stories; on a 32 x 32 modular base, how tall should it be?"

The agent's last message:

> The Bradbury is built as a 4-story corner modular, 34 x 25 studs and about 35 bricks tall, with 2,936 parts in 507 steps; there's no baseplate, as you asked. The checks find no errors or warnings, and both knob extremes check clean. The knobs are fire escape, shop signs, and furnished.
> 
> Your answer didn't pick a floor count, so I compressed the real five stories to four. I also added the iron-railed light court and glass skylight, which the photo doesn't show. If you have a photo of the back or the far side, send it and I'll replace those two walls, which are guesses for now.
<!-- /eval:expert-bradbury-claude -->

## Summary: after E2 to E5 (H-30), against the baseline

The same four prompts and photos as the baseline (docs/evals/2026-12-05-expert.md), on the same plan, with the shaping
library (E4), the style warnings, and the expert review in the loop (E5). Barry scored each build against its photo on
2026-12-06, on the scoring page, with the baseline render beside it.

| Subject | Parts | Exposed studs per 100 | Shaping | Basic | Newer | Proportions | Recognizable | Buildable | Expert style | Total |
|---|---|---|---|---|---|---|---|---|---|---|
| Work truck | 252 → 219 | 52.8 → 42 | 37 → 41 % | 47 → 45 % | 14 → 22 % | 1 → 1 | 1 → 1 | 2 → 2 | 0 → 0 | 4 → 4 of 8 |
| Pickup | 124 → 158 | 66.1 → 30.4 | 36 → 38 % | 42 → 47 % | 20 → 23 % | 0 → 0 | 0 → 1 | 1 → 2 | 0 → 0 | 1 → 3 of 8 |
| Police car | 97 → 187 | 64.9 → 28.9 | 45 → 48 % | 34 → 40 % | 29 → 29 % | 0 → 0 | 0 → 0 | 1 → 2 | 0 → 0 | 1 → 2 of 8 |
| Bradbury Building | 2,949 → 2,936 | 37.5 → 6.6 | 33 → 27 % | 37 → 51 % | 29 → 22 % | 2 → 1 | 2 → 2 | 2 → 2 | 1 → 0 | 7 → 5 of 8 |

### Rung E's bar: not cleared

| Bar (E5) | Result |
|---|---|
| Expert style up on at least 4 subjects | fail: up on none; the three vehicles stay at 0 and the Bradbury Building drops from 1 to 0 |
| Mean total up by at least 1.5 of 8 | fail: 3.25 → 3.5, up 0.25 |
| No subject down | fail: the Bradbury Building drops from 7 to 5 |
| The measures move toward the bar on every subject | fail: exposed studs fall on all four, but basic parts rise on three, and the Bradbury Building's shaping falls |

What did improve: buildability on the pickup and police car (1 → 2), the pickup's recognizability (0 → 1), and exposed
studs on every subject. None of it moved expert style, which is what Phase E is for.

### Barry's notes, in his words (typos fixed)

- Work truck: "With LEGO it is OK to make things smaller to fit the style; it is not uncommon to cut out features or add
  to make it look like it fits the LEGO City style. This looks too long, and the wheels are not proportional, and the
  hood area is way oversized, and the bed is too long." Recognizable: "It looks too long and skinny, and the tanks
  (cargo) are laying down instead of standing up like in the photo." Expert style: "This still looks like an amateur
  child built this or it was built in the 1980s; the doors are better, but the other features still lack the detail and
  design that a LEGO vehicle should have." Overall: "The oversized hood area, wheel proportions and tanks laying down;
  this is just not a design that I would want to build."
- Pickup: "This is not a good looking vehicle. For a vehicle like this there is a hood piece that LEGO uses commonly for
  vehicles; this seems like it would be a good candidate for that. The hood area is bulky and lacks the curves and
  design that match the real vehicle. The 4-door design is really wrong: the front doors are in front of the mirrors.
  Proportionally, the bed can be shorter, and the roof should use pieces that allow the curves to not have the strange
  edges rising up. The piece on the back makes no sense for this type of vehicle."
- Police car: "This does not even look like a vehicle, completely wrong."
- Bradbury Building: "The doors on the side improved, but this design is still lacking the detail and features,
  especially on the first floor and the corner, that would make it an expert level design."

### What the report shows (no changes made)

- **Proportions are the vehicles' first gap, and nothing measures them well.** The work truck is 10 x 31.4 studs and
  every after vehicle is 10 studs across at its widest point (mirrors and arches included; the baseline pickup and police car were 6.9 and 7.4), wider than the 8-wide class. The `out_of_class` warning only knows the 4-, 6-, and
  8-wide classes, so a 10-wide vehicle gets no warning at all. A current City truck is 6 or 8 wide and much shorter; set
  designers compress the subject, which Barry's note asks for.
- **The techniques were used, but not composed into a vehicle.** The police car has the light bar, the stripe, and the
  POLICE tile on a body that reads as a box with a cabin on it. The pickup has a curved hood, but not the one-piece hood
  part a set uses, and its doors sit ahead of the mirrors. The style warnings count parts; none of them sees the
  silhouette.
- **The building lost ground.** The guides now say never a plain single door, yet the Bradbury Building again has a
  single wooden door with a transom, and its ground floor and corner lost detail (shaping 33 → 27 %, basic parts
  37 → 51 %). Low exposed studs (6.6 per 100) came with plainer walls, so that measure rewarded the wrong thing here.
- **The run had one fault of its own.** The hand-session script answered the height question "No base", because the
  question contained the word "base". The agent chose four stories itself. The first draft also took 567 s, against
  252 s in the baseline.
