# CS2 Jailbreak map ports

Goal: port the best CS:GO (and some CS 1.6) Jailbreak maps to CS2 **with care**. Minigames must really work. Automatic ports that look fine but play badly are exactly what João wants to avoid. Later he may build his own map.

## Read this first
| When | File |
|---|---|
| **Starting a new map: read this one first** (order of work, which way, what cost time) | `docs/9-next-port.md` |
| The two ways in detail | `docs/6-hand-conversion.md` (**João prefers it**) or `docs/1-port-pipeline.md` (Valve's importer) |
| Something looks, sounds or behaves wrong | `docs/2-problems-and-fixes.md` |
| Editing `.vmap` files with code | `docs/3-vmap-editing.md` |
| Minigames, armory, sounds, map logic | `docs/4-scripting.md` |
| Lighting, reflections, builds, publishing | `docs/5-lighting-and-builds.md` |
| Surf ramps, bhop, gravity, push | `docs/7-surf-and-movement.md` |
| How each minigame was made | `docs/8-minigames.md` |
| Own models, sounds, animations by script, clicking on the world, computer players | `docs/10-own-assets-and-games.md` |
| **Own models with Blender by script** (scale, axes, normals, collision, all measured) | `docs/11-blender-models.md` |
| **Our own map: islands in the sky** (started 2026-12-26, built on joao-victor) | `projects/sky_islands/TODO.md` (one step at a time), then `PLAN.md`. Old test maps and plans: `projects/sky_islands/archive/README.md` |
| **Games of our own map, one by one** (test maps, addon `jail_sky_games`, both PCs: everything is made by the scripts in the repo) | **`projects/sky_islands/games/README.md`: where every game stands**, then `projects/sky_islands/games/GAME/NOTES.md`, ideas and new CS2 features: `projects/sky_islands/CS2_FEATURES.md` |
| **District 1 of the jailbreak map** (2026-12-29: walkable sanctuary, plaza with the jails, arena with Stadium, Slither and Longjump; the games are reached on foot) | `projects/sky_islands/games/district1/NOTES.md`, plans in `projects/sky_islands/design/` (`district1.py`, `plaza.py`, `arena.py`) |
| **The Deep, the lost city below our map** (layout Under Feathers, **built by João 2026-12-31** as `district2` and joined with District 1 as `under_feathers`) | `projects/sky_islands/games/district2/NOTES.md`, the design it comes from: `projects/sky_islands/deep/README.md` |
| Changing Electric Revamp again | `projects/electric_revamp/NOTES.md` |
| Arcade (finished 2026-12-26, PC joao-victor, upload by João) | `projects/arcade/NOTES.md`, from "START HERE" |
| Changing Undertale again (finished 2026-12-26 with build 19, friends-only on the Workshop, PC felipe). New minigame modes for a future map: `projects/undertale/extras/README.md` | `projects/undertale/NOTES.md`, then `MINIGAMES.md`. Older test maps in `tests/` |

## Two PCs: check which one this is first
Run `hostname`, or look for `CS2\content\csgo_addons\jail_electric_revamp`.

| | PC "felipe" (where the port was made) | PC "joao-victor" |
|---|---|---|
| This project | `C:\Joao\Programação\cs2-jailbreak-ports` | same path |
| CS2 | installed, with Workshop Tools | installed, with Workshop Tools |
| Addon `jail_electric_revamp` | yes, the full source | **partial**: complete compiled map, but only some source files (see below) |
| Import files and clean backup | `C:\Users\joaoc\Downloads\jail_port` | no |
| Original .bsp and BSPSource | `C:\Users\joaoc\Downloads` | no |
| Undertale: original map, unpacked data, addons `jail_undertale` and `jail_ramp_test` | `C:\Users\joaoc\Downloads\jb_undertale`, `C:\Joao\undertale_import`, CS2 addon folder | no |

The project is in a **public** GitHub repo: `JoaoVictor-C/cs2-jailbreak-ports` (João's decision, 2026-12-29). `git pull` before working, commit and push after. Everybody can read it: no songs, original maps, models of others, passwords or personal data in a commit.
**Not in the repo** (see `.gitignore`): original maps and unpacked content (`work/<map>/bsp`, `pak`, `source` ...), songs, and the CS2 addon folders. Those stay on the PC where the map is made, so work on one map on one PC only.

**On joao-victor**, the addon was unpacked on 2026-12-24 from the installed Workshop copy (`steamapps\workshop\content\730\3862083975`), so it can be played. Source exists only for: the script, sound events, the football model and five map prefabs. Script, sound and football changes work here. **Map edits do not:** the main `.vmap`, the nav prefab and the material and model sources are missing, so a map build would fail or overwrite the good map. Compiled files can be decompiled with Source 2 Viewer CLI (ValveResourceFormat); that is how the football source was recovered.

## Paths (same Steam location on both PCs)
- CS2: `C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive` (called `CS2` below)
- Addon source: `CS2\content\csgo_addons\<addon>` | compiled: `CS2\game\csgo_addons\<addon>`
- Script API: `CS2\content\csgo_addons\jail_electric_revamp\maps\scripts\point_script.d.ts`. Check it before using any function.
- Entity definitions (keys, inputs, outputs): `CS2\game\core\*.fgd` and `CS2\game\csgo\csgo.fgd` (csgo overrides core)

## Rules
1. **Never run the importer again on an addon that was edited.** It overwrites everything. The same goes for `build_full.py` of Undertale after an edit in Hammer.
2. **Before changing a `.vmap`, ask João to close the map in Hammer without saving.** Hammer holds its own copy and saving it erases your edit. After the edit he reopens the map and builds.
3. Back up a file before its first edit, then validate it (`tools/vmap.py check`) and run `sim/run.mjs` for script changes.
4. Do not edit Valve's files. Work only inside the addon folder.
5. Look things up instead of guessing: fgd files for entities, `point_script.d.ts` for the script, `tools/vpk.py ls` for sounds that exist in CS2. Wrong guesses cost João a build each time.
6. Never start CS2 with window options (it overwrites his video settings), and stop only programs you started.
7. Say clearly what was tested and what only the game can show. Do not claim that something looks, sounds or feels right.
8. Credit original authors. Check the license before anything is published (Electric Revamp may NOT be published, see its notes).
9. Do not download or supply copyrighted music. João provides the files, this project only wires them up.

## Working with João
- **Small steps: just do them. Big ones** (layout, a new game, the look): think it through with him first (João, 2026-12-26).
- **Loading a map in the game: always give him `map_workshop ADDON MAP`** (for example `map_workshop jail_sky_games under_feathers`). Plain `map NAME` does not work for addon maps (João, 2026-12-26).
- He builds in Hammer, plays, and reports with screenshots. The AI edits files. Short rounds, several fixes per build.
- Tell him every time **whether a build is needed** and which preset, then list 3 or 4 things to check.
- **No vis and no nav in test builds**, only in the final build (his rule, 2026-12-25). Bots use the navigation mesh of the installed map.
- **He tests himself, no bot tests in the engine** (2026-12-26), only the quick checks. On joao-victor the file `C:/Joao/arcade_import/no_bots` switches them off.
- Simple English (he is Brazilian, Portuguese is fine too). He is new to Hammer: name the exact button or preset.
- He knows how the original maps felt. When he says "the old one did X", believe him and look again: he was right about the door sounds.
- **Do not change the player models of T or CT** (no other body, color, size, hiding) without asking: servers have custom skins (João, 2026-12-26). The camera may go behind the player.
- He likes fun extras (kick-ups by spamming E stayed in), as long as the original gameplay is kept.

## What needs what
| Changed | Needed |
|---|---|
| script `.js`, `.vsndevts`, `.vmat`, texture | nothing: recompiles when saved while Workshop Tools are open. Then `mp_restartgame 1` |
| mp3 / wav | convert with `resourcecompiler` (`templates/COMPILE_SOUNDS.bat`) |
| entity keyvalues or connections | F9 > **Only Entities** |
| geometry, static lights, probe volumes | full build with lighting, then paint the original light (`paint_light.py`), then `buildcubemaps` in the game |

## Commands
```
python tools/vmap.py info|check|ents|meshes FILE        look inside a prefab
python tools/compare.py MAP.vmf PREFAB_FOLDER           what did the importer lose?
python tools/check_io.py PREFAB_FOLDER                  connections and entities that CS2 can not run
python tools/bsp_info.py MAP.bsp OUT_FOLDER             entities and packed files of the original
python tools/light_report.py ENV.vmap CUBEMAPS.vmap     lamps too close to walls or without a volume (needs numpy)
python tools/check_files.py ADDON MAP                   files the map uses but the addon does not have (pink screen)
python -I tools/check_light.py ADDON                    after a lit build: broken numbers in the light?
python -I tools/bsp_extract.py MAP.bsp WORK              hand conversion: shapes and entities of the original
python tools/original_light.py MAP.bsp ADDON MAP        after a lit build: as bright as the original?
python tools/vpk.py ls FILE TEXT                        find sounds, check a compiled map
bash projects/arcade/build_all.sh FOLDER quick|light|full  Arcade: prefabs, build, painted light, checks (joao-victor only, CS2 closed). light = play test, full = final. Then install.sh FOLDER
python tools/paint_light.py MAP.bsp ADDON IN.vpk OUT.vpk  after a lit build: the light of the original onto the walls (maps with sun: like paint_arcade.py)
python projects/arcade/light_compare.py painted          Arcade: pictures original / build / painted, counts bright circles
python projects/arcade/shadow_owner.py "x y z;pitch yaw"  Arcade: which entity makes the baked shadow in this view (numbers of getpos)
python projects/arcade/light_rooms.py                    Arcade: after a lit build, wall light against the original room by room. Lamps: fit_arcade.py
python tools/cs2_console.py SECONDS "command" ...         commands to a running CS2 (-netconport 29000, VConsole closed)
node tools/bsp_solid_boxes.mjs MAP.bsp OUT.json 32      vis: simple boxes in the solid space, then python tools/vis_shell.py
python tools/vis_game.py FOLDER 32                      vis: stand-in game folder with bigger cells. Remove ONLY with: vis_game.py remove FOLDER
node tools/vis_check.mjs MAP.bsp MAP.vpk 3000            vis: hidden walls? tools/vis_eyes.mjs = from where players stand
python tools/cubemaps.py MAP.vpk                         the baked reflection pictures of a map
python tools/bsp_disp.py MAP.bsp                         solid signs (displacements) of the original: the importer makes them walk-through
python projects/arcade/box_edges.py                      Arcade: parts cut by the edge of a light box (rectangles on doors)
python projects/arcade/make_radar.py                     Arcade: the radar (joao-victor only)
python tools/selftest.py PREFAB_FOLDER                  after changing vmap.py
bash sim/all.sh                                         all script tests side by side (under a minute)
powershell -NoProfile -ExecutionPolicy Bypass -File tools/cs2_windows.ps1     is a map open in Hammer?
templates\BUILD_MAP.bat ADDON MAP [good|nolight]        build a small test map without Hammer
node projects/undertale/tests/surf_course/surf_course.sim.mjs   Undertale surf (felipe only: reads the test addon)
node projects/undertale/tests/three_games/three_games.sim.mjs   Undertale Simon, 9 Colors, Dodge course (felipe only)
bash projects/undertale/build_all.sh N fine              Undertale: generate, compile and check the whole map (felipe only, CS2 closed)
bash projects/undertale/build_final.sh N                  Undertale: after build_all.sh, the final build with vis (felipe only, CS2 closed, 15 minutes)
python projects/undertale/make_radar.py                    Undertale: installs the original minimap (felipe only, no map build)
bash projects/undertale/all_sims.sh [extras]             Undertale, all games of the whole map (felipe only). extras: the new modes that are kept for a future map
bash projects/sky_islands/games/build.sh colors          Sky islands: one game as its own test map (both PCs, CS2 closed). Same for deathrace, arenas, hub. Tests: node projects/sky_islands/games/GAME/GAME.sim.mjs
bash projects/sky_islands/games/build.sh hub fine         Sky islands: the hub with ALL games in one map and portals (`hub/HUB.md`, `world.py`). First build the games that changed
bash projects/sky_islands/games/build_games.sh          Sky islands: all test maps after a pull (CS2 closed)
bash projects/sky_islands/games/classics.sh GAME         Classic games: longjump dropper bhop surf roulette casino maze gartic. 1 minute each. The stadium has its own: stadium/build.sh
python projects/sky_islands/games/pictures/play.py GAME OUT "" 12 "NAME seconds own"   starts a classic game in the running CS2, prints every script problem, takes pictures
bash projects/sky_islands/games/pictures/pictures.sh wipeout OUT   Sky islands: build one game, start CS2, pictures and fps
python tools/cs2_shots.py OUT "NAME x y z pitch yaw" ... --before "noclip 1"   pictures from a running CS2 (-tools -netconport 29000, map loaded): NAME.jpg and sheet.jpg. Its window comes to the front. Set the cvars back after it
python tools/pack_game.py MAP                            one game as its own clean addon jail_sky_MAP. Upload THAT one, never jail_sky_games (Colors: 21 instead of 270 MB)
python tools/map_needs.py ADDON MAP ...                  which files does a map really use, what is heavy?
python tools/check_flicker.py MAP.vmap                    two materials at the same height, which flicker when the camera moves (z-fighting)
python tools/fps.py ADDON MAP VIEWS.txt                  work of GPU and CPU per frame from fixed views (running CS2, window in front)
powershell -NoProfile -ExecutionPolicy Bypass -File tools/to_mp3.ps1 IN.wav OUT.mp3 192   wav to mp3 with the encoder of Windows (CS2 has none)
python tools/borrow.py WORKSHOP_ID ADDON models/a.vmdl ...   models of an installed Workshop map, ONLY to try out: other people's work, never in git, never published
node sim/run.mjs [SCRIPT.js]                            simulated match for jail_electric.js
node sim/arcade.test.mjs                                simulated match for jail_arcade.js
node sim/arcade2.test.mjs                               second match: panels, dodge course, Tapper, disco
node sim/arcade3.test.mjs                               third match: agar.io, Tron, Spelling Bee, surf times, secrets, help cards
node sim/arcade4.test.mjs                               fourth match: button pictures, dropper, low gravity, words, typing, tutorial pages
node sim/arcade5.test.mjs                               fifth match: winner steps, auto bhop, cell games and rewards, secrets
bash projects/jb_miragem/build.sh fast                   Hotel Miragem: checks, script test, gray map, 75 s (CS2 closed). Only the checks: python projects/jb_miragem/gray.py
python projects/jb_miragem/look/check_place.py AREA|all   Hotel Miragem: floating, in a wall, in a door, walk-through, flickering, lamp without light. Must say 0 before João sees a build. check_holes.py = looks through a wall?
python projects/jb_miragem/look/preview.py AREA           Hotel Miragem: pictures of an area with Blender, 30 s (--at "x y z pitch yaw"). game_views.py OUT.txt = the same views for CS2
bash projects/sky_islands/games/chess/build.sh           Board games: generate, simulate, build, check, 1 minute (CS2 closed)
bash projects/sky_islands/games/models/build_models.sh [NAME or GROUP]   Own models: Blender, checks, compile, contact sheet (TEMP/sky_models/sheet.jpg)
python tools/map_size.py ADDON [ADDON ...]                how heavy is a map? Limit for our own map: 2 GB (João)
node projects/sky_islands/games/GAME/GAME.sim.mjs         rope, lasers, dodge, tower, kart: 12 parts side by side, 10 s. Shared fake engine: survive.sim.mjs
python projects/sky_islands/games/pictures/show.py GAME OUT   pictures of a RUNNING new game (map loaded by pictures.sh)
python tools/source2.py ents WORKSHOP_ID [TEXT]           entities of an installed (compiled) map. Study of 16 jail maps: projects/sky_islands/research/RESEARCH.md, commands at its end
node projects/sky_islands/games/view.sim.mjs FOLDER      F + E (own view) and START alone, in every game at once
node projects/sky_islands/games/chess/chess.sim.mjs      Board games: script test, 10 s. Rules alone: engine.sim.mjs, tables.sim.mjs in the same folder
```
Python 3 and Node are needed. On felipe, `C:\Python27` exists for Valve's importer only: do not use it for these tools.

## Next
Both ports are finished (2026-12-26), their lessons are in `docs/9-next-port.md`. Undertale is on the Workshop for friends. João uploads Arcade himself after `buildcubemaps`.

**Newest (João, 2027-01-02): Hotel Miragem, a hotel map from zero, nothing of the old building. All 14 areas are modeled (folder `projects/jb_miragem/look`, guide `look/STYLE.md`): `map_workshop jail_sky_games jb_miragem`. The games are not in it yet, their places are marked. State and commands: `projects/jb_miragem/PLAN.md`, secrets, guns and why: `projects/jb_miragem/JAIL.md` (first what it does in a round, then the look). Do not continue the building of `jb_hotel_cs2` below.**

**New direction (João, 2027-01-01): a new map, `jb_hotel_cs2`, that reuses many of our games.** The gray building (version 2, a grown old hotel, not a ring) can be walked: `map_workshop jail_sky_games jb_hotel_cs2`. Plan, commands and state: `projects/jb_hotel_cs2/PLAN.md`. **The look (rules, tools, finished test room `hotel_look`): `projects/jb_hotel_cs2/design/DESIGN.md`. What has to be modeled: `projects/jb_hotel_cs2/MODELS.md`.** The sky map below waits, its games are the parts.

**Before that: our own jailbreak map.** District 1 and the Deep are built and joined (`map_workshop jail_sky_games under_feathers`), João likes it (2027-01-01), a test with real players is missing. **What comes next: `projects/sky_islands/TODO.md`, work only on what is marked NOW there.** Where every map and game stands: `projects/sky_islands/games/README.md`. New games use `games/core.js` and `games/ui.py`.

**Workspaces in CS2 (2027-01-01, João wants few):** `jail_sky_games` = everything of our own map, `jail_arcade`, `jail_electric_revamp`. `tools/pack_game.py` makes one more for an upload: delete it afterwards, the tool makes it again.

Open, for the next map: make a general script engine and generator out of `undertale.js` and `build_full.py`, try `paint_light.py` on a hand made map, and take the fixed paths and room numbers out of Arcade's light tools (`light_compare.py`, `fit_arcade.py`, `make_light_boxes.py`).
