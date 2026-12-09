# Vehicles
Also: vehicle, car, cars, truck, trucks, van, bus, train, trains, kart, racing car, sports car

Cars, trucks, and trains at every scale.

## Start from an official model

At figure scale, LEGO has built nearly every vehicle: City's police cars, tow trucks, vans, and campers, Speed
Champions' cars, Creator's trucks. Call `official_models` first (`kind: "vehicle"`, the width and length you want)
and `start_from` the closest, the newest where several fit. Then adapt it (the doctrine's order): recolor in
`COLORS`, remove what the subject lacks and clear `leftover_part`, add or swap sections, and resize along its own
sections (a longer bed, a longer wheelbase), never by stretching. A police car becomes a taxi by its colors, its
light bar, and its sign; a tow truck becomes a pickup by its bed.

When nothing is close, start from the nearest vehicle of the same width class and keep its chassis, wheels, and
cab. The width class decides the wheels, the lights, the glass, and where the figure sits.

## Width classes (figure scale)

| | 4 wide | 6 wide | 8 wide | Vintage |
|---|---|---|---|---|
| What | small city car, cart, forklift | truck, van, bus, train | racing-scale replica | 1920s-30s car |
| Length | 10 to 18 | 14 to 22 (train car 28 to 32) | 18 to 22 | 14 to 18 |
| Wheels | small, on wheel-holder plates | 14 to 18 mm on wheel-holder plates | low-profile car wheels on axles in 2 x 2 axle bricks | spoked, narrow tires |
| Arches | none or a 2 x 4 mudguard plate | mudguards, the fender line sweeping past them | mudguard wedges over the wheels | one big fender a wheel |
| Lights | 1 x 1 round on a side stud or a 1 x 1 trans tile | 1 x 1 on a side-stud brick, a grille between | quarter tiles or curved plates, swept | round pods on brackets |
| Glass | 2 x 4 x 2 windshield or roll cage | 2 x 6 x 2 windshield | sloped 6-wide screen on a hinge | short upright screen |
| Figure | sits on the plate, open top | 2 x 2 seat, roof lifts off | one figure on the left seat, roof or screen lifts | a bench, open top |

Wheels and arches: `car_wheels` (4 and 6 wide, and a plain 8-wide car), `mudguard_wheel_arch`, `tiled_low_arch`,
`pontoon_curved_brick_fender` (a classic car's), `brick_built_fender`; `racing_scale_base` for a racing-scale car's
low-profile wheels and its base; `four_wide_car` for a whole small car (18 studs long).

The techniques named here are some of each job's approaches, in no order and none the default: `technique` with the job
(and `style: "town"`) sets them all side by side. It lists them in this project's own order: take the first that suits
this build's look.


## Rules

- Faces with lights and a grille are built on studs that point forward (side-stud bricks, brackets, or a front built
  flat and stood up). Never stack lights as studs-up 1 x 1 bricks (`headlights`, `side_stud_lights`,
  `quarter_tile_headlights`, `front_grille`, `front_bumper`, `tail_lights`).
- The figure decides the cab: a 2 x 2 footprint, 3 bricks of headroom from the seat plate (the seat techniques keep
  it clear, so validate flags a roof lower than that), a steering wheel a stud in front, and a roof
  or glass that lifts off (`cab_seat`, `windscreen`, `six_wide_truck_cab`, `cab_over_sleeper`,
  `glass_box_cab`).
- Length is compressed: trucks and trains stay long (that's their character), cars stay short.
- One body color, black for the chassis, arches, and bumpers, gray for machinery, one accent for stripes. Trans-clear
  at the front, trans-red at the back, trans-orange on the roof.
- Studs only where a set shows them: a truck bed or a deck where cargo goes, marked with `m.studded`. A hood, cab,
  roof, fender, and side are smooth (below). Racing-scale cars show none (`curved_wedge_nose`, `tapered_hood_wedges`,
  `snot_side_skirt`, `rounded_car_end`, `bracket_side_panel`).
- Use plain, grille, and mosaic tiles where the real set uses stickers; never fake a sticker with many tiny parts.
- Chassis: `truck_spine_chassis`, `spliced_chassis` for long ones, `racing_scale_base` for 8 wide, `vintage_chassis`
  with a `vintage_radiator` at its front. A cab whose windows and roof lift off as one: `lift_off_window_cab`. A cart
  or a stall on wheels: `street_cart`.
- Trains: `train_carriage` on a train base, `window_band`, `shipping_container`; body 6 wide, 8 to 9
  bricks to the roof from the rail, roof in lift-off sections.

## Shape it like a current City set

The official model you start from is already shaped part by part; a beginner's is stacked plates. These techniques
are additions to it, the section a subject has and the model doesn't, or the parts you build when nothing was close:

- Chassis and wheels: `low_car_base` (a 4-wide car on the one-piece base), `mudguard_wheel_arch` (a current mudguard
  over each wheel at 6 wide, the body's edge sweeping down either side), `brick_built_fender` (a classic pickup's
  rounded fenders), `mudguard_wedge_nose` (8 wide).
- Nose: `curved_slope_hood` (tiled, rolling down into the grille, with a stripe if the livery has one),
  `grille_light_cluster` (studs-forward lights and grille), `clip_and_tile_headlights`, `claw_bar_grille` (a classic
  car's bars), `inverted_curve_chin` under it, `bumper_subassembly` or `beam_bow_bumper`.
- Cab: `hinged_windscreen` or `van_windscreen_front` (or `windscreen`), `current_car_doors` (hinged at the front edge,
  never the back), `clip_mirrors` at the A-pillars, `rounded_cab_roof` that lifts off.
- Sides and back: `smooth_side_stripe` (the livery stripe on studs-out bricks), `two_tone_band_side`,
  `sill_cheese_rocker` or `rail_plate_rocker`, `rounded_tail`, `stacked_plate_tail_lights`,
  `tow_hitch_exhaust`; a truck's `tiled_bed_with_rails` with a tailgate that drops.
- Roof: `roof_light_bar` (police, tow, service), `roof_rack_cargo` (a camper's board, a work van's ladder).
- When it moves or carries: `tilting_hood` (a hood that opens on the engine), `hinged_tailgate`, `rear_spoiler`,
  `exhaust_stack` (a truck's upright pipe), `trailer_hitch`, `cargo_pallet`. `curved_hood` is the older, plainer
  version of `curved_slope_hood` (no tiles, no roll into the grille, no stripe); use the new one.

## Other scales

- Micro and micropolis: a car is 1 x 2 or 2 x 4 studs: a plate with a tile or a slope, no figure, no working wheels
  below 2 x 4 (`guide micro`).
- Large display cars (1:12 to 1:16, 18 to 20 studs wide): `guide large`.
- Technic cars (1:8 to 1:14): `guide car-1-8`.
