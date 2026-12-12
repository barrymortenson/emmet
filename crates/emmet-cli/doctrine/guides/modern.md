# Modern
Also: contemporary, glass, minimalist, office, villa, skyscraper

Contemporary buildings: glass, flat roofs, clean lines, and few colors.

Start from an official model: call `official_models` (`kind: "building"`, "modern house", "office", "villa") and
`start_from` its `pick` where it gives one, else the closest, the first listed where several fit (the newest come
first), then adapt it in the doctrine's order: recolor in `COLORS`, remove what the subject lacks and clear
`leftover_part`, swap sections (a glass wall, a floor, a roof terrace), and resize by whole bays or floors. The rules
below say what to add to it, or what to build from when nothing is close.

Each job below has many approaches, and none is the default. Ask `technique` for the job (`job: "window"`, with
`style: "modern"`): it lists them in this project's own order, so take the first that suits this building's look.

## Rules

- Few colors, large fields: white, light gray, or tan walls with dark gray or black trim, wood (reddish brown or
  medium nougat) as the one warm accent, trans-clear or trans-black glass.
- Clean lines: smooth tiled faces, no wall textures, no ornament; long horizontal runs of window; flat roofs with a
  thin parapet, or a shallow single pitch.
- Big glass: window walls of 1 x 4 x 3 frames or glass panels side by side, a sliding door; at High detail, mullions
  of thin tiles over glass, smooth faces built studs out (jobs "window", "wall").
- The entrance and the ground floor: glass double doors, a revolving door, a sliding door, or a canopy over the door
  (each builds its own stretch of wall), shop windows, a rounded corner (jobs "door", "window", "awning").
- Cantilevers and offsets: an upper floor that overhangs the one below, a carport, a deck; floors lift off
  (`lift_off_floor`).
- Shallow, flat, or green roofs: a roof terrace with a rail, planters, solar panels, air-conditioning units and vents
  (job "roof detail").
- Landscaping is ordered: rectangles of lawn and paving, a pool of trans tiles, clipped hedges, slim trees
  (jobs "path", "fence", "plant", "tree", "water").
- Interiors are open-plan: one big room, a kitchen island, a long sofa, few objects.
