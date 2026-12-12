# Town
Also: city, village, houses, house, cottage, modular, street, shop, shops

Houses, cottages, shops, and streets at figure scale (`guide figure-scale` for the sizes). What makes a building read
as a real one with character, not a box with holes in it.

## Start from an official model

The Modular Buildings and Creator houses are the bar for a town building. Call `official_models` first (`kind:
"building"`, the footprint you want) and `start_from` its `pick` where it gives one, else the closest, the first
listed where several fit (the newest come first): a hotel, a shop, a corner building, a cottage. Adapt it (the
doctrine's order): recolor its walls and roof in `COLORS`, remove what the subject lacks and clear `leftover_part`,
swap its facade's sections (a shopfront, a floor, a roof) for the subject's, and resize by whole bays or floors, never
by stretching. The techniques below are additions to it, or what you build from when nothing is close; then keep the
closest model's floors, stairs, and roof seat.

Each job below has many approaches, and none is the default. Ask `technique` for the job (`job: "roof"`, with
`style: "town"`): it lists them in this project's own order, so take the first that suits this building's look, then
make it this build's own. The few techniques named here are the one way to do their thing.

## Character

- No face is symmetric. One big feature per face (a bay window, a porch, a cross gable, a chimney), never two at the
  same spot, and the front door off center. A town building may be symmetric about its entrance, then breaks it with
  a sign, a lamp, or a balcony on one side.
- Two or three wall textures, never one. The heavier one goes on the lower third: a stone or brick plinth or
  wainscot, then plaster, siding, or timber above (job "wall"). Contrast the corners (job "facade trim").
- Nothing flush for long. Sills and string courses stand a plate proud, pilasters a plate to a stud, windows and doors
  sit a stud back, signs and awnings stand 1 to 2 studs out. That relief is most of what reads as architecture (job
  "facade trim").
- Steep, overhanging roofs. A cottage roof is 45° and as tall as its walls; it overhangs a stud at the eaves and its
  edge is finished. A shallow roof reads as modern or Mediterranean.
- A chimney, always taller than the ridge by 1 to 2 bricks, with pots (job "chimney").
- Stories read as stories: a different color or texture per story, a ledge of rough stone under a jettied or set-back
  story, a balcony on corbels. A storybook or cartoon house paints its wall in blocks of bright color, each with its
  own window.
- About one small detail every 2 to 3 studs of face: a lamp, a window box, a downpipe, a sign, a planter (jobs
  "lamp", "sign", "plant", "facade trim").

## Palette

Four or five colors plus one accent. The roof differs from every wall color; window frames and shutters share one
color; the accent shows 3 to 6 times (flowers, a lantern, the door). A town street gives each building, and each story
of a tall one, its own 2 or 3 colors.

- Cottage: white or tan plaster, medium nougat or dark bluish gray stone, dark red or dark bluish gray roof, dark
  green or reddish brown door and shutters.
- Town house: medium nougat or dark orange brick, tan stone trim, white window frames, sand blue or dark red roof.

## Openings

- Door (job "door"): a door in its frame, a step or a mat before it, a hood, a porch, or an awning over it (job
  "awning").
- Windows (job "window"): framed, shuttered, bayed, arched, or round in a gable, each dressed with a sill and a hood,
  shutters, or a box.
- A garage or workshop: `panel_garage_door`.
- Shops: a shop window, a shopfront between pilasters, a sign, and an awning (jobs "window", "sign", "awning"); a
  corner shop rounds its corner.
- The entrance carries a shop or a grand building: never a plain single door there. A shop gets glass double doors
  under a hood or a canopy; a hotel, bank, or department store a revolving door, a portico (columns, steps, a
  pediment), or an arched entrance (job "door"). Each builds its own stretch of wall: one per doorway.

## Roofs

A roof (job "roof") and its details (job "roof detail": dormers, ridges, cresting, a skylight, snow in winter). Plain
slopes at Low detail, a shingled or tiled surface at High. Seat it with `lift_off_roof_seat` so it lifts off, or build
it on a `roof_eaves_overhang_frame` that overhangs the walls a stud and lifts off with it.

## Layout

- A cottage: a rectangle 12 to 16 by 8 to 10 on a 32 x 32 base, raised a brick, with the garden as big as the house:
  a path to the door, a fence and gate, beds, a tree, a bench (`guide landscaping`).
- A town building: 16 or 32 wide, about 24 deep, with 6 to 8 studs of tiled sidewalk in front (jobs "road", "path",
  "lamp", "street prop", "sign"). Pilasters 2 studs wide at each end and between bays, a string course at each floor
  line, a cornice or a parapet on top. Stories stack and lift off (`lift_off_floor`).
- Inside, every room says what the building is (`guide interiors`).

## Common mistakes

- One color and one texture for every wall: add a plinth and a second texture.
- Windows with nothing around them: give each a sill and a hood, or shutters, or a box.
- A roof that stops at the wall: overhang it a stud.
- A house in the middle of a bare baseplate: landscape the rest.
- A plain single door on a shop or a grand building: give it a grand entrance (Openings).
