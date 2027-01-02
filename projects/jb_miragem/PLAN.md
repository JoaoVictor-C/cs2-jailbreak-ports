# Hotel Miragem (idea name `jb_miragem`)

**State (2027-01-02, afternoon): all 14 areas are modeled and lit, `map_workshop jail_sky_games jb_miragem`. The games are not in it yet, signs show their places. João has not walked through this version yet.** The plan under it is gray version 4. João about version 3: "This doesn't feel much like a hotel (the last one felt like one)". He was right, and it was not the missing decoration: the old one was gray too. Version 3 had no reception, no corridor with rooms, halls everywhere. Version 4 has a real hotel in the middle (see "What makes it a hotel"). Round and secrets: [JAIL.md](JAIL.md). He asked for a complete remake: "the only thing I want is a hotel, underground and outside ... don't take anything from the older map". Preview with pictures (still version 2): <https://claude.ai/artifact/1qFE1kpei4XpTNvs6c8Ecs> (source in `page/`).

**The idea:** mountains of Brazil, 1 May 1946. The day before, [Decree-Law 9.215](https://planalto.gov.br/ccivil_03/decreto-lei/Del9215.htm) closed all casinos. Police raided the big casino hotel, the rain took the bridge. Guests = prisoners, police = guards, the casino moved under the hotel.
**To remember:** one beam of light falls through the glass roof of the Palm Court, the glass in its floor ("the Eye") and onto the wheel of the casino below.
**Colors:** ivory, sea green, brass, accent coral. Under the ground: dark rock, dark red, warm lamps.

![gray version in CS2](pictures/gray.jpg)

![outside](page/outside.jpg)
![cut](page/cut.jpg)
![north](page/north.jpg)

| | |
|---|---|
| `layout.py` | version 4 as numbers: places, real size and place of every game, tiles, guns, rules. Everything reads it |
| `python gray.py` | the geometry (walls, stairs, tunnels, doors) and the checks, 15 s: does every game fit, seconds on foot for guards and prisoners, with doors shut, with everything broken, secrets reached, places without a way back |
| `bash build.sh fast` | everything: checks, map, script test, compile, 100 s. CS2 closed. `good` = 130 s, for João always this one: with `fast` some stair steps and furniture are black |
| `jb_miragem.js`, `node miragem.sim.mjs` | the script and its test without the game |
| `python plans.py` | the three plans as SVG into `page/`, yellow = animals, red = guns |
| `scene.py`, `north.py`, `look.sh` | the Blender pictures, still version 2 (`layout_v2.py`). `bash look.sh OUT 20 960 hall,baths cave`, 2 at a time, `cut` always alone, final 110 samples and 1800 wide. Needs the Poly Haven files in `work/polyhaven` (not in git) |

**Chat words for testing** (only when one human is on the server): `go` (list), `go vault`, `open` (all guard doors), `animals` (where they are), `find` (collect all), `new` (new round).

## The look: folder `look/` (2027-01-02)
João: "Model everything now ... Make it as beautiful as you can", and: "There are a ton of model bugs, things that don't look correctly placed, or that there is something that doesn't connect to the others, be extra careful with that." `gray.py` stays the truth for everything people stand on or bump into, `look/` draws it. Guide: [look/STYLE.md](look/STYLE.md), what each area tells: [look/AREAS.md](look/AREAS.md).
| | |
|---|---|
| `look/areas/AREA.py`, `look/models/AREA.py` | the 14 areas: horizon, front, lobby, palmcourt, rooms, baths, restaurant, salon, casino, cellars, mine, lake, halls, north, and their own models |
| `look/house.py` | the shell of all rooms (floors, panels, rails, frames, cornices), `MAP` = sky, light, exposure, factor for all lamps |
| `look/kit.py`, `look/materials.py` | the building box and the materials (`materials.py area AREA` = own materials of an area) |
| `python look/preview.py AREA [--at "x y z pitch yaw"]` | picture with Blender, 30 s |
| `python look/models_build.py AREA [NAMES]`, `look/catalogue.py WORD` | own models, list of all models |
| **`python look/check_place.py AREA`** | floats? in a wall? in a door? walk-through or invisible? flickers? a light without a lamp? Must say 0. `check_place.py selftest` = ten mistakes on purpose, it must find ten |
| `python look/check_holes.py AREA` | can people look through a wall, floor or ceiling somewhere? |
| `python look/check_floor.py [AREA]` | what do people stand on in every doorway and room? Must not say `lawn_light`, `white` or `NOTHING` in a door that people walk through (windows: `white` is the sill). Water, shafts and furniture also show up, they are fine |
| `python look/game_views.py OUT.txt [AREA ...]` | the camera places of all areas (150) for `projects/jb_hotel_cs2/design/look.py`, which takes the pictures in CS2 |
| `python look/near_views.py OUT.txt AREA ...` | camera places from one step away for every own model (and `doors`): furniture is judged from near, not in pictures of rooms |
| `bash look/build_models.sh [AREA ...]` | all own models again (after a change in `finer_blender.py`), 2 areas side by side, 8 minutes |
| `python look/check_models.py [WORD]` | after compiling: size, direction, collision and materials of every model in the CS2 files |
| `python look/count_light.py [AREA]` | how many faces get baked light: too many = "Too many charts" |
| `KEEP=1 bash build.sh good` | compile the map as it was written last. `MIRAGEM_SKIP="halls"` leaves an area out |

Open: the compiler says once "Flat Hull, 9 vertices": one very thin shape gets no collision. No shape in the source is flat (all areas and the parts of `build_jb_miragem.py` measured), so `build.sh` reports one and stops from two on.

Lessons: (1) the frames of ALL doors and windows stood inside the opening, not around it: a sign in one line of `house.py`. Whole pictures looked fine, a picture from one step away showed it at once. **Look at joints from near first, because the shell repeats in every room.** (2) At most 3 previews or checks at the same time (1 GB each, they wait for a seat), 7 agents at most: 14 used up the limit in 20 minutes. (3) CS2 shows lamps and wood more orange than Blender: `lamps=(.45, ...)` in `MAP` makes all lamps whiter.

## What makes it a hotel (version 4)
**Lesson: a hotel is known by how you move through it: front, reception, stairs, corridor, numbered door, room. Halls with hotel names are not a hotel.** It has to work in gray, furniture does not repair it.
| Part | What |
|---|---|
| Front, to the north | arrival court with fountain and lamps, canopy, four floors of lit windows, balconies, green roofs, small tower, the name on the roof |
| Lobby | reception with the wall of keys, grand stairs, lift in an open cage (works, for everybody), gallery on three sides |
| Guest rooms 101 to 112 | here the prisoners wake up, up to four in a room. Corridor 200 wide, one button for all doors. The south rooms look into the baths |
| Floor above (201 to 217) | 8 rooms are open, the others are only doors. Ways: gallery of the lobby, balcony of the baths, 14 steps up to the old guest floor |
| Small places | luggage, hotel bar, restaurant, kitchen, laundry, winter garden, lounge |
| Palm Court | glass roof, palms, the Eye. The place for BIG BELL |

Furniture is plain blocks: `furnish()`, `bench()`, `palm()` in `gray.py`. Windows from outside that nobody can look through: `front()`. Water towers moved 390 north for the guest wing.

## Rules in the plan
- **Halls of games have walls along x and y** (the scripts need it). So the Grand Salon stands straight now, only winter garden, restaurant and kitchen are bent. In the pictures of version 2 the salon is still turned.
- Guards are first in every place except the corridor of the rooms and its own rooms, also against the prisoner whose bed is nearest to the lobby. Often only by 1 s: prisoners and guards now leave from the same corridor. Size 11090 x 14550 units, farthest place 40 s from the rooms (gem cathedral), fairground 34 s.
- Areas: hotel and lake always open. Guards open north grounds (two gates), casino level (stairs), vault, mine (lift). With E, they stay open until a guard closes them. Staff doors open only while a guard stands there.

| Game | Real size measured |
|---|---|
| Colors 1600 box, field 930 | Lasers 885 x 885 |
| Maze 1136 x 1150 | Roulette 912, casino 1070 x 1080 |
| Stadium field 2331 x 1649 | Slither 1600 x 1600 |
| Hide and run 1200 x 3000 | Arenas 10 x (300 x 680) and a range |
| Deathrace 3817 x 1656 | Kart road 6850 x 4350 |
| Bhop 2419 x 2537 | Surf about 12000 x 7600, its three courses must be stacked |
| Dropper 760 wide, 5600 deep | Sky climb 1164 x 1102, 4183 high (the split in the Sugarloaf is exactly as high) |
| Puzzle tower 1349 x 675 x 1169 | Longjump 1440 x 943 |

## Open
- Play it with people: distances, can guards control the two corridors and the open rooms upstairs? Both lifts and the cable car carried one player well (measured in the game 2027-01-02), not yet several who jump or stand in the way.
- fps, gray version 4 with simple furniture, alone, no vis (2027-01-02, joao-victor): 156 to 180 in the rooms, 145 at the pool, 139 from high in the air. With all furniture and the finer models (same PC, 1920x1200, 8x MSAA, highest settings, alone, no vis): 94 on average, 112 to 123 in small rooms, 91 in the lobby, 84 in the palm court and at the pool, 77 from high in the air. The graphics card is the limit. Measure again after the final build with vis: `python tools/fps.py jail_sky_games jb_miragem projects/jb_miragem/views.txt`.
- Surf has no solution yet, see JAIL.md. Flood (rising water) is not built.
- After his walk: put the first finished game on its parking place (Colors in the salon), then lobby or one guest room as the first finished room, then new pictures.
