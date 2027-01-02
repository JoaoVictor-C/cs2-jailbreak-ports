# Hotel Miragem (idea name `jb_miragem`)

**State (2027-01-02): the GRAY version 3 can be walked in CS2: `map_workshop jail_sky_games jb_miragem`. João said yes to it, wants it even bigger, ready for the big games to come, and a real jail map with secrets. What that means: [JAIL.md](JAIL.md) (read it before changing anything). He has not played it yet.** He asked for a complete remake: "the only thing I want is a hotel, underground and outside ... don't take anything from the older map". Preview with pictures (still version 2): <https://claude.ai/artifact/1qFE1kpei4XpTNvs6c8Ecs> (source in `page/`).

**The idea:** mountains of Brazil, 1 May 1946. The day before, [Decree-Law 9.215](https://planalto.gov.br/ccivil_03/decreto-lei/Del9215.htm) closed all casinos. Police raided the big casino hotel, the rain took the bridge. Guests = prisoners, police = guards, the casino moved under the hotel.
**To remember:** one beam of light falls through the dome, the glass in the hall floor ("the Eye") and onto the wheel of the casino below.
**Colors:** ivory, sea green, brass, accent coral. Under the ground: dark rock, dark red, warm lamps.

![gray version in CS2](pictures/gray.jpg)

![outside](page/outside.jpg)
![cut](page/cut.jpg)
![north](page/north.jpg)

| | |
|---|---|
| `layout.py` | version 3 as numbers: places, real size and place of every game, tiles, guns, rules. Everything reads it |
| `python gray.py` | the geometry (walls, stairs, tunnels, doors) and the checks, 15 s: does every game fit, seconds on foot for guards and prisoners, with doors shut, with everything broken, secrets reached, places without a way back |
| `bash build.sh fast` | everything: checks, map, script test, compile. CS2 closed. `good` = nicer light |
| `jb_miragem.js`, `node miragem.sim.mjs` | the script and its test without the game |
| `python plans.py` | the three plans as SVG into `page/`, yellow = animals, red = guns |
| `scene.py`, `north.py`, `look.sh` | the Blender pictures, still version 2 (`layout_v2.py`). `bash look.sh OUT 20 960 hall,baths cave`, 2 at a time, `cut` always alone, final 110 samples and 1800 wide. Needs the Poly Haven files in `work/polyhaven` (not in git) |

**Chat words for testing** (only when one human is on the server): `go` (list), `go vault`, `open` (all guard doors), `animals` (where they are), `find` (collect all), `new` (new round).

## Rules in the plan
- **Halls of games have walls along x and y** (the scripts need it). So the Grand Salon stands straight now, only winter garden and kitchen are bent. In the pictures of version 2 the salon is still turned.
- Guards are first in every place except the pool itself. Size 11090 x 14550 units, farthest place 40 s from the cabins (fairground), before 28 s.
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
- Play it with people: distances, does the balcony let guards see all? Lift and cable car carried one player well (measured in the game 2027-01-02), not yet several who jump or stand in the way.
- fps, gray and alone, no vis (2027-01-02, joao-victor): 170 to 182 in all rooms, 129 from high in the air. Measure again with furniture: `python tools/fps.py jail_sky_games jb_miragem projects/jb_miragem/views.txt`.
- Surf has no solution yet, see JAIL.md. Flood (rising water) is not built.
- After his walk: put the first finished game on its parking place (Colors in the salon), then the Old Baths as the first finished room, then new pictures.
