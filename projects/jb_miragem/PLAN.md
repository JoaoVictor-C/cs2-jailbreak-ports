# Hotel Miragem (idea name `jb_miragem`)

**State (2027-01-01): only a PREVIEW, nothing is built for CS2. João has not said yes yet.** He asked for a complete remake: "the only thing I want is a hotel, underground and outside ... don't take anything from the older map", and a preview before any modeling. Private page: <https://claude.ai/artifact/1qFE1kpei4XpTNvs6c8Ecs> (source in `page/`).

**The idea:** mountains of Brazil, 1 May 1946. The day before, [Decree-Law 9.215](https://planalto.gov.br/ccivil_03/decreto-lei/Del9215.htm) closed all casinos. Police raided the big casino hotel, the rain took the bridge. Guests = prisoners, police = guards, the casino moved under the hotel.
**To remember:** one beam of light falls through the dome, the glass in the hall floor ("the Eye") and onto the wheel of the casino below.
**Colors:** ivory, sea green, brass, accent coral. Under the ground: dark rock, dark red, warm lamps.

![outside](page/outside.jpg)
![cut](page/cut.jpg)

| | |
|---|---|
| `layout.py` | the whole map as numbers (CS2 units): places, ways, cells. Everything reads it |
| `python check.py` | seconds on foot for guards and prisoners, places with only one way, size |
| `python plans.py` | the two plans as SVG into `page/` |
| `bash look.sh OUT 20 960 hall,baths cave` | quick pictures with Blender, 2 at a time. Views: outside air hall baths casino cave salon cut (`cut` always alone). Final: 110 samples, 1800 wide. Needs the Poly Haven files in `work/polyhaven` (not in git) |

## Rules in the plan
- Guards are faster than prisoners in every place (about 3.5 s, boiler room 1 s), from the police post between baths and hall. They have their own stairs: post to boiler room, club to stage.
- One bell opens all cabins. One loud vent: the pool drain to the boiler room. Three guns for prisoners: boat cave, bought with chips, prize in the vault.
- Games: our finished rules move in (Colors, Gartic, football, Wipeout, casino, roulette, lasers, maze, dodge, jump rope, board games). New: Flood in the pool, hide and seek, last request with the cable car.

## Open
- The Eye shows two levels at once: test performance and vis first.
- Flood (rising water) and the cable car are not tested in CS2.
- After a yes: gray map to walk through, then tests of flood and cable car, then the Old Baths as the first finished room.
