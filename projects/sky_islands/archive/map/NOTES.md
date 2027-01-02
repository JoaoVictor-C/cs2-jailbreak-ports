# sky_base: the full map in debug blocks (PC felipe)

Step 2 of `../PLAN.md`, with the first parts of step 3. Addon `jail_sky_islands`, map `sky_base`. **Played once 2026-12-26: only a study of sizes now.** João's report and the next steps are in `../TODO.md`. Do not work on this layout, except for the script.
Textures, sky and sounds are made by test map 1 (`../sky_test1/build_sky_test1.py`), this map only uses them.

| File | What |
|---|---|
| `build_sky_base.py` | makes map and script. `--script` = script only, no build. `SKY_OUT` = other folder, for a dry run |
| `sky_base.js` | the script. Places come from the generator (`/*MAPDATA*/`) |
| `sky_base.sim.mjs` | tests, all parts side by side (10 s). Also walks every way, checks spawns, jumps, wind and roads against the blocks |
| `build.sh` | light 2048, no vis, no nav, checks. `nolight` for logic |
| `blocks.json`, `picture.py`, `map.png` | all shapes as numbers, and the picture from above |

Before writing the map: João closes `sky_base` in Hammer without saving. Then **Claude builds with `build.sh`** (CS2 may stay open, `sky_base` not loaded in the game): Hammer's window switched vis and nav on by itself, and vis hangs after "Outside detection" in this open sky.

**Load in the game:** `map_workshop jail_sky_islands sky_base` (plain `map` does not work).

## What is in it
- **Main island:** 12 cells on 2 floors (3 spawns each), gallery and stairs, armory with 2 doors that open only for guards, 10 gun plates, lighthouse with the sky table on top (wind lift goes up), mushroom, ledges.
- **6 flying islands** with a rough layout: colors, arenas (10 of 280 x 550), race (green and blue blocks), wipeout, slither, hall.
- **West:** hide and run, lane 600 x 3000 with 12 rows of cover and a sniper stand. **East:** sky climb, 4 parts, one portal each, 2448 high.
- **12 yellow rings:** size of the sky race, only to look at.
- Warden roads to all 6 docks and to W and E. W and E stay when the islands fly.

## Rules in the script
- Cells open alone after 60 s. Closed by a guard = they stay closed. A fall is free until 20 s after they open, then it kills.
- Table, cell button and portals: guards only. Alone on the server everything is allowed.
- Prisoners can take 2 guns per round.
- For tests: dead players come back, no win.

## Not made yet
The games themselves, the Roots, seeds and pots, the secret way into the armory, stepping stones between all docks.

## Test commands
`!help` | `!go main table cell gallery armory lift hide sniper climb easy medium hard extreme east west rocks` or an island name | `!cells` | `!portals` | `!shuffle` | `!ride hall` | `!road n` (nw n ne sw s se w e) | `!all` | `!weather storm` | `!speed` | `!check` | `!where`

## First play test: questions for João
1. Do sizes feel right: yard, cells, islands, distances?
2. Hide and run: is the cover fair from both sides?
3. Sky climb: is each part as hard as its name?
4. Does everything fly well with the new shapes on the islands?
