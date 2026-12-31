# The Deep: the lost human city, layout "Under Feathers" (2026-12-29)

**João chose Under Feathers on 2026-12-29 and built it in CS2 (2026-12-31).** The built map is `../games/district2/`, its yards and streets are bigger than this design. From now on the built map counts, this folder is where it comes from. The numbers of the design are in `deep.json`, a copy of `out/under_feathers_deep.json`: copy it again after every change. Low Tide and The Cut stay here as the other two ideas. The brief is João's `BRIEF.md`. Comparison with all numbers: the doc "The Deep: three layouts compared" (https://claude.ai/artifact/B27rYCz1P9ZeJR2GMbtdbF, only João can open it).

| Layout | 3D model, open in a browser | Plan | Cut | Numbers | Every block |
|---|---|---|---|---|---|
| **Low Tide**, a harbour whose sea is gone | `out/low_tide.html` | `out/low_tide_plan.png` | `out/low_tide_cut.png` | `out/low_tide_deep.json` | `out/low_tide_blocks.json` |
| **The Cut**, a town torn in two | `out/the_cut.html` | `out/the_cut_plan.png` | `out/the_cut_cut.png` | `out/the_cut_deep.json` | `out/the_cut_blocks.json` |
| **Under Feathers**, a town buried up to its roofs | `out/under_feathers.html` | `out/under_feathers_plan.png` | `out/under_feathers_cut.png` | `out/under_feathers_deep.json` | `out/under_feathers_blocks.json` |

![Low Tide](out/low_tide_plan.png)

## How to build it from here
`*_deep.json` has what the brief asks for (areas, games, paths, stairs, landmarks, connections, notes) plus doors of the guards, lamps, secrets and the measured numbers. `*_blocks.json` has every block with outline, bottom, top and slope: enough to write a `.vmap` from it. x = east, y = north, z = up, main square at z = 0. The sanctuary is at about z = 2000.

## Change something
One file per layout holds all numbers: `low_tide.js`, `the_cut.js`, `under_feathers.js`. Then:
```
npm install                      once, in this folder (then: npx playwright install chromium, for the pictures)
node run.mjs low_tide            checks and writes the two json files, about 20 s
node make.mjs low_tide           3D page, plan and cut. With "all" at the end also pictures from inside
```
`build.js` = houses, stairs, tunnels, the four games with their fixed sizes. `core.js` = moving and seeing, the same code in the checks and in the 3D page. `checks.js` = what is checked. `viewer.js`, `page.html` = the 3D page.

## What is checked, and what is not
- Checked: no game overlaps another one or a house, size inside 6000 x 5000, every street, guard way and secret way can be walked from point to point, at least two entrances into every game, no dead ends on main streets, prisoners cannot walk onto guard ways without a secret way, nobody who falls hits a bridge.
- Seconds: shortest way on foot at 250 units a second, middle to middle, without secret ways.
- View of the guards: free line from eyes (64) on a guard way to the head of a prisoner (60), up to 1500 units at a game and 1700 in the streets.
- **Not checked:** nothing was loaded in CS2. How it feels, how it looks, fps, bots, 30 people on the stairs, and the climbs and lifts (they are only drawn).
- The walls of the maze are 110 high in the checks, because the brief gives no height.
