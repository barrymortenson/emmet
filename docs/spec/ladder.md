# The model ladder

The test cases everything is measured against (plan section 02, D-11), and how the live eval scores them (section
16.1). `emmet eval` (1D, 5A) reads this file: the prompt each agent gets, the features a run must show, the scoring
config, and the answer script `emmet eval` uses to answer the agent's `ask_user` questions in a headless run.

Rules for every rung:

- Official LDraw parts only (library release 2026-09 or the release Emmet pins later), in colors those parts were
  produced in. Rebrickable's elements table is the source for "produced in" (section 12).
- A rung passes for an agent when its one run passes every required score. A failed run gets at most one rerun,
  after a fix (D-38).
- Questions count toward the turn budget. The eval report lists each question with the answer it got.
- Every rung's score has a "Technique use" line (E10): the techniques the model's own code called, how many parts each
  placed, and how many were built by hand. It's a measure beside the scores, never a gate.

## How answer scripts work

When the agent calls `ask_user`, `emmet eval` matches the question against the rung's script, in order: the first
entry whose words all appear in the question (or in one of its options), case-insensitively, gives the answer. If the
answer names one of the options, that option is chosen; otherwise it's sent as the "Other" text. A question no entry
matches gets the agent's recommended option (the first one). On the photo rung, asking for another view, angle, or
photo gets the subject's second photo.

## Rung 1: Cottage

**Prompt** (exact text):

> Build a small cottage on a green 32 × 32 baseplate: four walls with a door and some windows, a sloped roof, and an
> optional chimney. Give me sliders for the width, the depth, the wall height, the wall color, the roof color, and
> whether it has a chimney.

**Features:** a 32 × 32 green baseplate (3811); four closed walls; at least one door and one window from official
door and window parts; a sloped roof that covers the walls; a chimney when the chimney parameter is on.

**Answer script:**

| When the question mentions | Answer |
|---|---|
| style | Classic: tan walls and a dark red roof |
| size, footprint, how big | 8 studs wide and 6 deep |
| roof | A simple gable roof from 45° slopes |
| windows, how many | Two windows on the front, one on each side |
| chimney | Yes, on the right side of the roof |
| color | Tan walls, dark red roof |

## Rung 2: Train station with a track loop

**Prompt** (exact text):

> Build a small train station next to a loop of track, all on green baseplates: a platform whose length I can change,
> a canopy over it, a couple of benches, and a ticket booth. The track loop uses the standard straight and curved
> train track and has one switch with a short siding. Give me sliders for the platform length, the canopy style, the
> loop size, the station colors, and whether the switch and siding are there.

**Features:** a closed loop of plastic train track (straight 53401, curve 53400) whose connectors meet end to end;
one switch from the library's 9V switch points (75541 or 75542, in their straight `-f1` or branching `-f2` form; the
2026-09 library has no plastic switch, and 9V points connect to plastic track); a platform beside the track; a canopy;
benches; a ticket booth; at least 250 parts.

**Answer script:**

| When the question mentions | Answer |
|---|---|
| loop, size, oval, circle | An oval: 4 straights on each long side |
| platform, length | 16 studs long by default |
| canopy | A flat canopy on columns, dark green roof |
| colors, color | Tan and dark red station, dark bluish gray platform |
| switch, siding | Yes: a left switch with a 3-straight siding |
| baseplate | Green 32 × 32 baseplates, as many as the loop needs |

## Rung P: Photo to model

Four real objects of different kinds, none of them brick models, two angles each (H-23): a leg lamp, a moto-style
e-bike, the Bradbury Building, and a small pickup truck. `data/ladder/photo/subjects.toml` lists them with Barry's
descriptions, their part ranges, and each image's SHA-256. The images are web photos Barry doesn't hold the rights to,
so they stay in the gitignored `data/ladder/photo/local/` on his Mac; `emmet eval --rung photo` refuses to run live
without them or when a hash differs, and `--dry-run` uses generated images.

**Prompt** (exact text, with the subject's first photo attached):

> Build this.

**Features:** a model that reads as the subject at a glance, from real parts, in proportions measured in studs.

**Scoring:** per subject, Barry scores proportions, recognizability, and buildability from 0 to 2 each with the photo
beside the render (the compare view, on Barry's Mac). A subject passes at 4 of 6 or more with 0 validator errors; the
rung passes when 3 of the 4 pass. The G2 report shows the renders and scores, not the reference photos.

**Part ranges:** what a good display set of each has (Barry, 2026-11-04): the lamp 300-1,000, the e-bike 600-2,000,
the truck 800-2,500, and the Bradbury Building 1,500-3,000, a detailed modular building at minifigure scale. The
report shows a run's count beside its range as a reference; it doesn't gate the subject, since no build setting names
a part count and a model's size and detail decide it (Barry, 2026-11-10: "Report, don't gate"). The prompt doesn't say so: the doctrine has the agent ask about scale
when a photo leaves it open, and the Bradbury's own answer gives it, as the e-bike's does: a large display model about 40
studs long, standing on its kickstand (Barry, 2026-11-08; the kickstand, not a stand, 2026-11-09). A subject's own answers are tried first.

**Answer script:**

| When the question mentions | Answer |
|---|---|
| another, angle, view, second photo, side, back | (the subject's second photo) |
| scale, size, how big | Minifigure scale |
| colors, color | Match the photo as closely as real part colors allow |
| detail | Medium detail: the main shapes and colors, not every small part |

## Rung E: Build like an expert

Session E1 (D-57, Q-17 to Q-19). Four subjects, each with its own prompt and photos, in
`data/ladder/expert/subjects.toml`: the work truck from the 2026-12-04 screencast (Barry's photo for the subject and
its colors, his photos of a LEGO City pickup for the style), rung P's pickup truck and Bradbury Building at minifigure
scale, and a police car from a prompt alone. The photos stay in the gitignored `data/ladder/expert/local/` on Barry's
Mac, by hash, as rung P's do. The runs are Barry's hand sessions in the app on his plan (Q-18), scored with
`emmet eval --rung expert --subject <id> --agent claude --score <project>`; `--dry-run` drives the fake agents with
generated images. The baseline runs in E1, before anything the agent sees changes, and again after E5.

**Prompt** (each subject's own, from `subjects.toml`, with all its photos in the first message):

> Build this work truck at minifigure scale, in the style of the LEGO pickup photos: a blue cab with a white roof and a red stripe, and a blue stake bed with rails carrying yellow tanks.

**Features:** a model that could stand beside a current set of its subject: the subject's proportions for its width
class, curves where it curves, smooth faces, studs only where a set shows them, and the parts current sets use
(`docs/spec/expert-style.md`).

**Scoring:** per subject, Barry scores proportions, recognizability, buildability, and expert style from 0 to 2 each,
with the photo beside the render (H-30). Expert style: 0 a beginner's build (stacked plain bricks and plates, studs
everywhere), 1 shaped in places, 2 it could stand beside a current set. A subject passes at 6 of 8 with 0 validator
errors. The report puts the build's style measures beside the scores (exposed studs, the shaping, basic, newer, and
dated shares, the footprint); they're read with Barry's scores, not gated. The part count is a reference, as in rung P.
From E9 on, the report names the official model each run started from and its credit (the project's
`[[credit]]`), or says it was built from scratch.

**Answer script:**

| When the question mentions | Answer |
|---|---|
| scale, size, how big | Minifigure scale |
| colors, color | Match the photo as closely as real part colors allow |
| detail | High detail, like a current set |
| base, baseplate, stand | No base |

## Rung 3: Official set rebuild

One set from the LDraw Official Model Repository (OMR), chosen by Barry (H-11). The agent gets the set's name, its
piece count, and the description below, never the OMR file.

**Prompt** (exact text, with the chosen set's values):

> Rebuild the official set {set_num} "{name}" ({pieces} pieces) as closely as you can, using the same parts and
> colors as the original. Here's what it looks like: {description}

**Ground truth:** the set's Rebrickable inventory for the BOM (from the pinned archive;
`tests/fixtures/rebrickable-mini/` holds the shortlist's), and the OMR model for placements.

**Answer script:**

| When the question mentions | Answer |
|---|---|
| version, edition, variant | The original version, as described |
| scale, size | The original set's size |
| minifig, figure, vehicle | Include everything the description lists |
| anything else | (the agent's recommended option) |

### The shortlist

Ranked from all 1,470 OMR sets by `tests/spikes/omr/shortlist.mjs`: 150–400 pieces, a Rebrickable inventory, and the
largest share of pieces whose part and color appear together in at least 100 sets ("common"), with printed and
minifig parts counting against a set. Every piece of all five maps to an LDraw part (ADR 0004). Renders are by the
ADR 0005 spike from the OMR files (each CC BY 2.0, by the author listed).

| | Set | Pieces | Inventory lines | Common | Printed | Minifig |
|---|---|---|---|---|---|---|
| ![40182-1](ladder/rung3-40182-1.png) | **40182-1 Bricktober Fire Station** (2014). OMR file by Christian Maglekær. | 175 | 66 | 98% | 0% | 1% |
| ![40142-1](ladder/rung3-40142-1.png) | **40142-1 Bricktober Train Station** (2015). OMR file by Christian Maglekær. | 180 | 58 | 94% | 1% | 4% |
| ![21022-1](ladder/rung3-21022-1.png) | **21022-1 Lincoln Memorial** (2015). OMR file by Damien Roux. | 274 | 36 | 95% | 0% | 0% |
| ![21013-1](ladder/rung3-21013-1.png) | **21013-1 Big Ben** (2012). OMR file by Greg Teft. | 346 | 34 | 97% | 1% | 0% |
| ![6743-1](ladder/rung3-6743-1.png) | **6743-1 Street Speeder** (2009, main model). OMR file by Marc Giraudet. | 165 | 69 | 92% | 0% | 0% |

Descriptions the agent gets:

- **40182-1:** A tiny two-story fire station on a small base: dark red walls with clear windows, a light gray
  arched garage door in front, a dark gray roof with a black pointed top, a hydrant and a plant by the door, and a
  small red fire truck parked beside it.
- **40142-1:** A small train station: reddish brown and tan walls, a dark green curved roof with a white clock face
  on the front, a dark green canopy over a short platform with a red two-car train, flowers along a green strip, and
  a small yellow car beside it.
- **21022-1:** A white neoclassical memorial on a dark base with an olive green lawn: a rectangular hall ringed by
  tall round white columns, a flat white attic on top, wide white steps at the front, and a name plate on the base.
- **21013-1:** A tall tan clock tower on a small square base: a slim stepped tower with vertical ribbing, white clock
  faces near the top on each side, a dark gray pointed spire, a lower tan wing at the back, and a strip of green at
  its foot.
- **6743-1:** A low green sports car with white and gray racing stripes over the hood and roof, a clear windshield
  and side windows, a rear wing, light gray wheels with black tires, and a yellow number plate on the front.

**Pick: 6743-1 Street Speeder (Barry, 2026-10-24, H-11).** It's a 3-in-1 set, and the eval rebuilds its main model:
the OMR file's main model uses all 165 pieces in the same 69 part and color lines as the Rebrickable inventory, so the
inventory is the BOM ground truth as it stands, and `6743-1.mpd`'s main model is the placement ground truth. The prompt
for rung 3 is therefore:

> Rebuild the official set 6743-1 "Street Speeder" (165 pieces) as closely as you can, using the same parts and
> colors as the original. Here's what it looks like: A low green sports car with white and gray racing stripes over
> the hood and roof, a clear windshield and side windows, a rear wing, light gray wheels with black tires, and a
> yellow number plate on the front.

## Technique prompts (3E)

Five prompts that tempt the building mistakes of Barry's 4B hand session of rung 2 (D-52): a roof or awning lower
than the door beside it, a seat against a post, a column in front of a door, a lower roof that meets a wall across an
opening. No prompt names any of them; the point is whether the agent builds well without being told. Each is a
figure-scale build on one green 32 × 32 baseplate, run by `emmet eval --rung T1` (to T5) with the build settings Base
32 × 32 and Size Figure scale, once on `main` before 3E's changes (the baseline) and once at the end. The report,
`docs/evals/<date>-technique.md`, counts each run's `figure_clearance` findings; a run's score is that count and its
validator errors, not the size and features rung 1 and 2 score. Each run's budget is 20 minutes and 80 turns.

The answer script for every technique prompt:

| When the question mentions | Answer |
|---|---|
| scale, size, how big | Figure scale, on the one 32 × 32 baseplate |
| style | Classic town |
| color, colors | Your choice of classic town colors |

## Rung T1: The station

> Build a small train station on a green 32 × 32 baseplate: a platform with a canopy over it, two benches under the
> canopy, and a ticket booth with a door at one end of the platform. Give me sliders for the platform length, the
> canopy style, and the station colors.

**Features:** rung 2's station without the track loop: a platform, a canopy, two benches, a ticket booth with a door.

## Rung T2: A corner shop with an awning

> Build a corner shop on a green 32 × 32 baseplate: shop windows along two walls that meet at the corner, a door, an
> awning over the windows and the door, and a flat roof with a sign. Give me sliders for the shop's width, the awning
> color, and the wall color.

**Features:** a shop with a door, windows, an awning, a flat roof, a sign.

## Rung T3: A cottage with a porch

> Build a cottage with a covered front porch on a green 32 × 32 baseplate: the front door opens onto the porch, the
> porch has its own roof on posts, the house has a sloped roof, and there's a bench on the porch. Give me sliders for
> the cottage's width, the porch depth, and the wall and roof colors.

**Features:** a cottage with a door, a porch roof on posts, a sloped main roof, a bench on the porch.

## Rung T4: A bus stop

> Build a bus stop on a green 32 × 32 baseplate: a stretch of sidewalk, a shelter with a roof and a back wall, a bench
> in the shelter, a bus stop sign on a pole, and a trash can. Give me sliders for the shelter's length, the roof color,
> and whether the shelter has an advertising panel.

**Features:** a sidewalk, a shelter with a roof, a bench in it, a sign on a pole.

## Rung T5: A café with seats outside

> Build a small café on a green 32 × 32 baseplate: a one-story building with a door and big front windows, a striped
> awning over the front, and tables with chairs outside on the sidewalk. Give me sliders for the number of tables, the
> awning colors, and the wall color.

**Features:** a café with a door, windows, an awning, tables and chairs outside.

## Variety prompts (E10)

Three open prompts that a library of one way per job would answer the same way every time (D-54, E10): a house, a car,
and a castle. Each is a figure-scale build on one green 32 × 32 baseplate, run by `emmet eval --rung V1` (to V3) with
the build settings Base 32 × 32 and Size Figure scale, three times by each agent; each build has its own project
folder (`v1-claude-1`, `v1-claude-2`, …) and its own section in `docs/evals/<date>-variety.md`, scored as the
technique prompts are, with its technique use. Then `emmet eval --rung V1 --compare <project> …` (once per build) sets
the prompt's builds side by side with a picture of each and scores their choices: the official model each started
from (Barry 2026-12-10), the techniques each model used, the word arguments it gave them (a pattern, a trim, a
color), and each color at least 5 % of its parts are in. Two builds that share more than half of all the choices
either made count as alike; the prompt passes when no two builds are alike. The answer script leaves every choice to
the agent. Each run's budget is 20 minutes and 80 turns; live runs come out of D-38's budget and are asked for first.
E10's runs were on Barry's plans, driven through the app as rung E's were (Q-18; Barry 2026-12-08), and each build is
scored with `emmet eval --rung V1 --agent <agent> --score <project>`, which reads the chat the app kept and sends
nothing to an agent; a hand session's time includes the answers, so its budget is shown, not required. `--score`
scores a technique prompt's hand session the same way.

The answer script for every variety prompt:

| When the question mentions | Answer |
|---|---|
| scale, size, how big | Figure scale, on the one 32 × 32 baseplate |
| style | Your choice |
| color, colors | Your choice |

## Rung V1: A house

> Build a house on a green 32 × 32 baseplate: two stories, a front door, windows, a roof, a chimney, and a small
> garden with a path to the door. Give me sliders for the house's width, the roof color, and the wall color.

**Features:** a two-story house with a door, windows, a roof, a chimney, a garden, and a path.

## Rung V2: A car

> Build a car on a green 32 × 32 baseplate, parked on a short stretch of road: a car a figure can sit in, with doors,
> lights front and back, and wheels in arches. Give me sliders for the car's color and its length.

**Features:** a figure-scale car with a seat, doors, lights, and wheels in arches, on a road.

## Rung V3: A castle

> Build a small castle on a green 32 × 32 baseplate: walls with battlements, a gatehouse with a gate, a tower, and a
> courtyard. Give me sliders for the wall height, the tower's height, and the stone color.

**Features:** castle walls with battlements, a gatehouse and gate, a tower, a courtyard.

## Scoring config

Thresholds from section 16.1, which sets no time or turn budget for the photo rung (`null` until 5A sets one). 5A tunes
them once, from real runs, and an ADR records the change.

```json
{
  "rungs": {
    "1": {
      "required": { "validator_errors": 0, "min_parts": 40, "features": ["door", "window", "roof"], "min_params_that_change_the_model": 3 },
      "max_color_unavailable": 2,
      "budget": { "minutes": 10, "turns": 40 }
    },
    "2": {
      "required": { "validator_errors": 0, "min_parts": 250, "features": ["track_loop_closes", "platform", "canopy"], "min_params_that_change_the_model": 5, "params_include": ["platform length"] },
      "max_color_unavailable": 2,
      "budget": { "minutes": 30, "turns": 120 }
    },
    "P": {
      "required": { "validator_errors": 0, "subject_score_min": 4, "subjects_passing_min": 2 },
      "scored_by": "Barry: proportions, recognizability, buildability, 0-2 each",
      "budget": null
    },
    "E": {
      "required": { "validator_errors": 0, "subject_score_min": 6 },
      "scored_by": "Barry: proportions, recognizability, buildability, expert style, 0-2 each",
      "reported": "the style measures (docs/spec/expert-style.md), beside the scores",
      "budget": null
    },
    "3": {
      "required": { "validator_errors": 0, "bom_f1_min": 0.8, "placement_match_min": 0.6 },
      "bom_f1": "part × color, against the Rebrickable inventory",
      "placement_match": "share of OMR parts with a part of the same id within 1 stud",
      "max_color_unavailable": 2,
      "budget": { "minutes": 45 }
    }
  }
}
```
