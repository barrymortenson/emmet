# The expert bar

What "builds like an expert" means for Emmet (D-57, session E1): what current figure-scale City, Creator, and Friends
sets do, and how Emmet checks each trait. Written from general building knowledge and the methods in Barry's
instruction books (D-48); no official model file is read for it.

The worked example of the gap is the work truck built for the demo screencast on 2026-12-04: 252 parts in 47 kinds,
mostly 1 x 6 and 2 x 6 plates and 2 x 2 round bricks, 6 curved slopes, no inverted curves or brackets, 133 studs left
showing, and 33 studs long for a 6-wide truck, where a set's is 14 to 22. It reads as a beginner's build: right in
color and outline, wrong in how it's built.

## The traits

| # | Trait | What current sets do | Check |
|---|---|---|---|
| 1 | Proportions for the class | A vehicle keeps its width class's length (a 6-wide truck 14 to 22 studs, a 4-wide car 10 to 18; `guide vehicles`). A building keeps its type's footprint (a modular on 32 x 32). The photo sets the shape within the class, not the class. | The footprint measure; Barry's proportions score |
| 2 | Shape before detail | The outline comes from shaping parts: curved slopes on hoods, roofs, and fenders; inverted curves under noses and bumpers; wedges for tapers; round corners. Plain bricks fill the inside. | The shaping share; Barry's expert style score |
| 3 | Curves where the subject curves | Wheel arches are mudguard parts or curves over the wheels; a cab's roof edge rounds off; a building's awning or corner curves where the real one does. | Barry's expert style score, the photo beside the render |
| 4 | Smooth faces | Tops that aren't for standing on are tiled. Sides, stripes, grilles, and light clusters are built studs out (brackets, bricks with studs on the side) and covered with tiles and curves. | Exposed studs per 100 parts |
| 5 | Studs only where a set shows them | A truck bed, a deck, a roof to put things on, and the ground show studs; a hood, a cab, a fender, or a wall top doesn't. The model marks the ones it means with `m.studded`. | Exposed studs (outside `m.studded` and ground parts) |
| 6 | The parts current sets use | The part a current set uses for each job: 2 x 2, 3 x 1, and 4 x 1 curves, inverted curves, brackets, side-stud bricks, jumpers, clips and bars, current car doors and windscreens. | The newer share (first in a set in 2010 or later); the dated share (last in a set in 2010 or earlier) |
| 7 | Few plain bricks and plates where a shaped part does the job | Stacks of plain bricks and plates in the body's color are a placeholder, not a finish. | The basic share |
| 8 | Details at a set's density | A vehicle has mirrors, lights front and back, a grille, a plate, and a stripe; a building has its sign, awning, cornice, and window surrounds. Each is a real part, never a stand-in. | Barry's recognizability and expert style scores |
| 9 | Colored like a set | One body color, an accent for stripes, black for the chassis, arches, and bumpers, gray for machinery; trans-clear at the front, trans-red at the back. | Barry's expert style score; the vehicles guide |
| 10 | Built to play with | A figure fits the seat and the door, the roof or a side lifts off or opens, and what moves moves. | `figure_clearance`; Barry's buildability score |

## The measures

`emmet check --json` and `build/validation.json` carry a `style` block (`check/style.rs`); the agent's `validate`
tool doesn't until E5, which turns the ones that hold up into warnings. They are numbers to read beside Barry's scores.

| Measure | What it counts |
|---|---|
| `exposed_studs`, `exposed_per_100` | Studs facing up that nothing mates with and no part's body covers, on parts that aren't ground (a baseplate, the lowest level, `m.ground`) or marked with `m.studded` |
| `shaping` | Parts that shape an outline or smooth a face, by category and name: slopes, wedges, tiles, brackets, hinges, bars, panels, arches, windscreens, and parts named curved, inverted, round, clip, mudguard, grille, or with studs on the side |
| `basic` | Plain bricks and plates, named by their size alone ("Brick 1 x 6") |
| `newer` | Parts first in a set in 2010 or later (from the parts data pack); `newer` and `dated` are null without a pack, when it knows none of the parts, or when it can't be read |
| `dated` | Parts last in a set in 2010 or earlier (from the pack) |
| `footprint` | `width` and `length` in studs (width the shorter), `height` in plates, over the parts the index knows |

Where they stand before Phase E changes anything (E1's baseline, `docs/evals/2026-12-05-expert.md`):

| Build | Parts | Exposed per 100 | Shaping | Basic | Newer | Dated | Footprint |
|---|---|---|---|---|---|---|---|
| The work truck (2026-12-04) | 252 | 52.8 | 37 % | 47 % | 14 % | 0 % | 8 x 33, 27 plates |
| The Cottage (rung 1's template) | 905 | 65.7 | 52 % | 28 % | 24 % | 1 % | 32 x 32, 55 plates |

Most plain parts are still in current sets, so the dated share stays near zero; what sets a beginner's build apart is
which parts it reaches for (the newer and basic shares) and how much of it shows studs.

## Measured on official sets (E8, D-64)

Traits 1, 4, and 5 above are what to aim for, read through Barry's scores; their measures aren't warnings (below).

E8 measured every model in the OMR as designed (`style-sweep`, `docs/spec/sessions/E8.md`). The 72 current
figure-scale vehicles (2010 on; City, Town, Friends, Creator, Speed Champions) span:

| Measure | Lowest | Most (10th to 90th percentile) | Highest |
|---|---|---|---|
| Exposed studs per 100 parts | 0 | 16 to 100 | 420 (a trailer's deck) |
| Shaping | 14 % | 35 to 56 % | 78 % |
| Basic | 6 % | 17 to 37 % | 46 % |
| Length at 6 wide | 8.2 | 12 to 21 | 32.3 (a trailer) |

So the exposed studs, the shaping share, and the class length are measures to read, not bars: an official set shows
studs and runs long as often as a beginner's build. The basic share is the one a set never goes above, and
`basic_parts` warns over 46 %. What a measure can't see (proportions, recognizability, expert style) is why the agent
starts from an official model and adapts it (D-61).
