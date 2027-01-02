# Hotel Miragem (idea name `jb_miragem`)

**State (2027-01-01): only a PREVIEW, nothing is built for CS2. João liked version 1 ("I really liked it") but it was too small: "I want to fit a lot of minigames". Version 2 (same day) is the answer, he has not said yes to it yet.** He asked for a complete remake: "the only thing I want is a hotel, underground and outside ... don't take anything from the older map", and a preview before any modeling. Private page: <https://claude.ai/artifact/1qFE1kpei4XpTNvs6c8Ecs> (source in `page/`).

**The idea:** mountains of Brazil, 1 May 1946. The day before, [Decree-Law 9.215](https://planalto.gov.br/ccivil_03/decreto-lei/Del9215.htm) closed all casinos. Police raided the big casino hotel, the rain took the bridge. Guests = prisoners, police = guards, the casino moved under the hotel.
**To remember:** one beam of light falls through the dome, the glass in the hall floor ("the Eye") and onto the wheel of the casino below.
**Colors:** ivory, sea green, brass, accent coral. Under the ground: dark rock, dark red, warm lamps.

![outside](page/outside.jpg)
![cut](page/cut.jpg)
![north](page/north.jpg)

| | |
|---|---|
| `layout.py` | the whole map as numbers (CS2 units): places, ways, cells. Everything reads it |
| `python check.py` | seconds on foot for guards and prisoners, places with only one way, places inside each other or on the race road, size |
| `python plans.py` | the three plans as SVG into `page/` |
| `scene.py`, `north.py` | the Blender scene: hotel and casino, north grounds and mine |
| `bash look.sh OUT 20 960 hall,baths cave` | quick pictures with Blender, 2 at a time. Views: outside air north station hall baths casino cave mine salon cut (`cut` always alone). Final: 110 samples, 1800 wide. Needs the Poly Haven files in `work/polyhaven` (not in git) |

## Rules in the plan
- Guards are faster than prisoners in every place (3 to 5 s, boiler room 1 s), from the police post between baths and hall. They have their own stairs: post to boiler room, club to stage.
- One bell opens all cabins. One loud vent: the pool drain to the boiler room. Three guns for prisoners: boat cave, bought with chips, prize in the vault.
- **24 games have a place with their real size** (measured from the built test maps on 2027-01-01) and 4 places are free (tennis court, cinema, ice cellar, engine shed). The list is in `page/index.html`. Size 9050 x 11950 units, farthest place 28 s from the cells.
- Three parts: hotel and lake (always open), casino level (guards open the stairs), north grounds (two guard gates) and the gem mine (guard lift, 35 s without it). A small round uses only the hotel and the lake.

| Game | Real size measured |
|---|---|
| Colors 1600 box, field 930 | Lasers 885 x 885 |
| Maze 1136 x 1150 | Roulette 912, casino 1070 x 1080 |
| Stadium field 2331 x 1649 | Slither 1600 x 1600 |
| Hide and run 1200 x 3000 | Arenas 10 x (300 x 680) and a range |
| Deathrace 3817 x 1656 | Kart road 6850 x 4350 |
| Bhop 2419 x 2537 | Surf about 12000 x 7600, its three courses must be stacked |
| Dropper 760 wide, 5600 deep | Sky climb 1164 x 1102, 4183 high (the Sugarloaf is 1900: make the rock higher or the climb shorter) |
| Puzzle tower 1349 x 675 x 1169 | Longjump 1440 x 943 |

## Open
- fps and build time of a map this big: test the north grounds early.
- The Eye shows two levels at once: test performance and vis first.
- Flood (rising water) and the cable car are not tested in CS2.
- After a yes: gray map to walk through, then tests of flood and cable car, then the Old Baths as the first finished room.
