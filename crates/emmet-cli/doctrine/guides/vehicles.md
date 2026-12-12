# Vehicles
Also: vehicle, car, cars, truck, trucks, van, bus, train, trains, kart, racing car, sports car

Cars, trucks, and trains at every scale.

## Start from an official model

At figure scale, LEGO has built nearly every vehicle: City's police cars, tow trucks, vans, and campers, Speed
Champions' cars, Creator's trucks. Call `official_models` first (`kind: "vehicle"`, the width and length you want, and
`closest: true` for a photo) and `start_from` its `pick` where it gives one, else the closest, the first listed where
several fit (the newest come first). Then adapt it (the doctrine's order): recolor in `COLORS`, remove what the
subject lacks and clear `leftover_part`, add or swap sections, and resize along its own sections (a longer bed, a
longer wheelbase), never by stretching. A police car becomes a taxi by its colors, its light bar, and its sign; a tow
truck becomes a pickup by its bed.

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

Each job below has many approaches, and none is the default. Ask `technique` for the job (`job: "vehicle front"`,
with the scale and style): it lists them in this project's own order, so take the first that suits this vehicle's
look, then make it this build's own. The few techniques named here are the one way to do their thing.

## Rules

- Faces with lights and a grille are built on studs that point forward (side-stud bricks, brackets, or a front built
  flat and stood up). Never stack lights as studs-up 1 x 1 bricks (jobs "vehicle front", "vehicle rear").
- The figure decides the cab: a 2 x 2 footprint, 3 bricks of headroom from the seat plate (`cab_seat` keeps it clear,
  so validate flags a roof lower than that), a steering wheel a stud in front, and a roof or glass that lifts off (job
  "cab").
- Length is compressed: trucks and trains stay long (that's their character), cars stay short.
- One body color, black for the chassis, arches, and bumpers, gray for machinery, one accent for stripes. Trans-clear
  at the front, trans-red at the back, trans-orange on the roof.
- Studs only where a set shows them: a truck bed or a deck where cargo goes, marked with `m.studded`. A hood, cab,
  roof, fender, and side are smooth (below). Racing-scale cars show none.
- Use plain, grille, and mosaic tiles where the real set uses stickers; never fake a sticker with many tiny parts.
- Wheels and arches (job "wheel"), the chassis (job "chassis"; `racing_scale_base` for a racing-scale car's
  low-profile wheels and its base), a whole small car to start from (job "whole vehicle").
- Trains: a carriage on a train base, a band of windows, containers; body 6 wide, 8 to 9 bricks to the roof from the
  rail, roof in lift-off sections.

## Shape it like a current City set

The official model you start from is already shaped part by part; a beginner's is stacked plates. Add what the subject
has and the model doesn't, or build the parts when nothing was close, each from its job:

- Nose (job "vehicle front"): a smooth hood rolling into the grille, studs-forward lights, a chin, a bumper.
- Cab (job "cab"): a windscreen, doors hinged at the front edge (never the back), mirrors at the A-pillars, a roof
  that lifts off. For a current truck, pickup, or car, take the sections mined from current sets, which are built as
  those sets build them: `city_crew_cab` (four doors) or `two_door_truck_cab` on `city_truck_front` or behind
  `rounded_truck_nose`, with `tow_truck_bed` for a pickup's bed; `speed_champions_chassis`, `speed_champions_nose`,
  and `speed_champions_cab` for a car. Never a roof of your own and never a rack the photo doesn't show. `set_parts`
  names the parts current sets of the subject use for anything else.
- Way round: a hood's slopes fall to the grille, and the lights are built into the front and back faces, facing out,
  never laid on top; `validate`'s `vehicle_facing` flags either. No part goes on only to cover studs: a set's top is
  the tiles and slopes it is built of.
- Sides and back (jobs "vehicle side", "vehicle rear"): the livery stripe on studs-out bricks, a rocker, a rounded
  tail and its lights, a hitch; a truck's bed with a tailgate that drops.
- Roof (job "vehicle roof"): a light bar (police, tow, service), a rack with cargo.
- When it moves or carries (jobs "vehicle detail", "mechanism"): a hood that opens on the engine, a tailgate, a
  spoiler, a truck's upright exhaust, a hitch, a pallet.

## Other scales

- Micro and micropolis: a car is 1 x 2 or 2 x 4 studs: a plate with a tile or a slope, no figure, no working wheels
  below 2 x 4 (`guide micro`).
- Large display cars (1:12 to 1:16, 18 to 20 studs wide): `guide large`.
- Technic cars (1:8 to 1:14): `guide car-1-8`.
