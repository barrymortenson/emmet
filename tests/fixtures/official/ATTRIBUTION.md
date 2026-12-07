# Official model catalog fixtures

Official models from the LDraw Official Model Repository (OMR, https://library.ldraw.org/omr), for the official model
catalog's tests (session E6, D-61; ADR 0003) and for starting a project from an official model (session E7). Each file
keeps its header, author, and license line, and all but one are unmodified: `10297-1-trimmed.mpd` is the Boutique
Hotel's file cut down to two of its models (the bow window and the barista) and the parts the file carries for them,
with a comment line in its main model saying so. `catalog.json` lists the trimmed file for the tests (with its own
sha256), with the 4436-1 and 60054-1 entries copied from `data/official/catalog.json`.

The parts the files use are in `tests/fixtures/ldraw-mini/`. The catalog's other fixtures are the OMR fixtures in
`tests/fixtures/omr/`.

| File | Model | Author | License | Source | sha256 |
|---|---|---|---|---|---|
| `4436-1.mpd` | 4436-1 Patrol Car (2012): the car, a gate, two minifigures | Marc Giraudet [Mad_Marc] | CC BY 2.0 ("Redistributable under CCAL version 2.0") | https://library.ldraw.org/omr/sets/1060 | `db901fbecf98a6ae669259e255e555c3b4f01047718f09b72ea247c9d4c3cd68` |
| `60054-1.mpd` | 60054-1 Light Repair Truck (2014): the truck, a street lamp, a cone, a minifigure, and the truck's tools | Robert Paciorek [bercik] | CC BY 2.0 ("Redistributable under CCAL version 2.0") | https://library.ldraw.org/media/omr_models/1746/60054-1.mpd | `b7cb571a0bd2cf008f500beb1e4067b17bbb2910c092b09208dff0b095f222f6` |
| `10297-1-trimmed.mpd` | 10297-1 Boutique Hotel (2022), trimmed: the bow window and the barista, with the parts the file carries for them (73878, 3816bp8a, 3817bp8a) | Philippe Hurbain [Philo] | CC BY 2.0 ("Redistributable under CCAL version 2.0") | https://library.ldraw.org/media/omr_models/1800/10297-1.mpd (full file `195030cbf376e42dcf8752b9f5140fecd358a9f5ca75ab79e230a1259370320e`) | `115c7766577d96b0b1ed5711c078f8c3a32dc0fde25576b00c12fee5966ffd3c` |
