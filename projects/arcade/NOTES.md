# jb_arcade (addon `jail_arcade`)

**Status 2026-12-26: finished.** João: "Map is done". Final build `final2` is installed on PC joao-victor (light 2048 with the original light painted in, vis, new nav, 51 minutes, 0 failed). Thorgot gave permission to publish. Test mode (`DEBUG`) is off.
**Left for João:** `buildcubemaps` on the final map, then the upload. Text and steps: `WORKSHOP.md`. When it is on the Workshop, write that here.

General lessons are in `docs/`, start with `docs/9-next-port.md`. This page is about this map only.

## START HERE: how the map is made
| Step | File |
|---|---|
| map files from the backups, always in the same order | `build_prefabs.sh`: fix_playtest5, fix_lighting, fix_playtest6, 7, fix_surf, fix_rounds, fix_playtest8, fix_light9, fix_playtest9, 10 |
| everything: map files, build, checks | `build_all.sh FOLDER quick, light or full`. `light` for play tests, `full` only for a final build |
| original light onto the walls | `paint_arcade.py FOLDER` (build_all does it) |
| into the game, with the current script | `install.sh FOLDER`, CS2 closed. Then `buildcubemaps` in the Workshop Tools |
| script | `jail_arcade.js`. Only this changed: copy it to `content/.../jail_arcade/maps/scripts/`, `mp_restartgame 1`, no build |
| tests | `bash sim/all.sh`. Bots in the real engine: `tests/engine_test.sh`, switched off by `C:/Joao/arcade_import/no_bots` because João tests himself |

- **Never edit these map files in Hammer:** the next `build_prefabs.sh` overwrites them. Hammer can not build this map anyway (its vis needs 37 GB).
- **Trap:** `fix_playtest6.py` starts from its saved copy in `before_playtest6` (gameplay and environment, 2026-12-25 00:17), not from the step before. A change in `fix_playtest5.py` or `fix_lighting.py` to those two files does **not** reach the map while that copy exists. Put new changes into a new last step instead, like `fix_playtest10.py`. To really change the early steps: rename that folder, make the map files, and compare with the old ones (`tools/fingerprint.py`).
- To test something in the game: `DEBUG = true` in the script gives `!go`, `!open`, `!press`, `!fire`, `!where`, `!check`. Turn it off again before an upload. One simulated check expects it off.
- Outside the repo, needed for a build, all in `C:/Joao/arcade_import`: `before_playtest5` and `before_playtest6` (backups the chain starts from), `before_surf` (made again each time), `visgame`, `srvgame` (stand-in game folders, **remove only with** `python projects/arcade/vis_game.py remove [srvgame]`), `fit_light9.npz`, `solved_light12.npz`, `measured_light12.npy` (lamp calculation). Also `work/arcade/bsp`. The addon's materials and models exist only on this PC.
- **Deleted 2027-01-01 to free space:** the old bakes `bake_vis`, `bake_sky`, `bake_final` and the scratch file `fit.npz`. Before `light_rooms.py` or a new lamp fit run `python projects/arcade/fit_arcade.py prepare`, it makes `fit.npz` again. `arcade_enginetest` moved to `C:/Joao/cs2_old_addons`. `srvgame` and `visgame` only look big, they are links into CS2: remove them only with `vis_game.py remove`.
- Good to keep: `installed_light13` (the map João approved, with reflections), `final2`, `addon_backup` (clean import), `csgo_keep` (files from CS:GO).

## Different from the original
- CSG.ari.O is real agar.io: camera from above, split, feed, viruses, leaderboard (João's wish).
- Colors: all orders on all levels, new order Cross, new level Extreme, faces instead of compass directions.
- Spelling Bee also in Portuguese, maths with easy numbers, typing in the chat. Tutorial cards with inspect (F) and Tutorial buttons in the cells.
- Climb: buttons for low gravity and auto bhop. Surf: auto bhop, clock, speed, best times.
- Way to the Lunge secret: five small steps instead of two ledges. Surf curves are rounder, ramps have one plain color.
- Dropper: no legs and no knife. Armory metal is grey instead of pink. The car drives 380 (350).
- Best times of the surf are saved on the server. No player can be fully frozen any more in Colors.

## Not done, or not proven
- Not ported: the drone gun, lamp settings that change during the game (`@tonemap`), small glow sprites.
- agar.io, Tron and winners with **several real players** were only tested in simulated matches.
- 6 big parts still get light from two boxes (`box_edges.py`). Two bright circles are left. Places in the sun (5%) have the light of the build.
- Typing in Spelling Bee uses the chat, so others can read along.

## Original
- Steam Workshop item 1484815067, version b6 (2020-05-02). The Workshop file is a **zip** with the real 114 MB .bsp inside. VBSP version 21.
- Author: **thorgot** (also jb_undertale and jb_avalanche). "An sG community map".
- No license on the Workshop page. Thorgot gave permission for the port (João, 2026-12-26). It also has commercial music (Daft Punk, The Who, Darude, game music) and Simpsons art: that is not thorgot's to allow, a takedown is possible. João knows this and keeps the songs (2026-12-26).
- Other credits: car by Ronnie's Cars, arcade machines by Spicy Apples, textures by Curre and Koga73, skybox by ph1l-dk, icons by Freepik, Scott de Jonge, icons8 and Ahkam, posters by Dave Perillo

## Files (`work/arcade/`, not in the repo)
| Path | What |
|---|---|
| `bsp/jb_arcade_b6.bsp` | the real map |
| `source/maps/jb_arcade_b6.vmf` | decompiled, with `versioninfo` + `viewsettings` added for the importer. `source/jb_arcade_b6.original.vmf` = untouched |
| `info/entities.txt` | all entities and connections |
| `pak/` | the map's own materials, models, sounds and **all 34 original scripts, readable**: `pak/scripts/vscripts/*.nut` |
| `helpers/` | small one-time analysis scripts |
| `bspsrc/` | BSPSource 1.4.8 |

---
# Diary (how it got there)
Oldest first. **Older entries can be overtaken by later ones**, the state of now is above. Finished scripts are in `history/`.

## Import (prepared 2026-12-24)
- `csgo_legacy` is installed. The addon folders `jail_arcade` were made by hand (addoninfo.txt based on cs_script_demo, with this map's name), not in Workshop Tools.
- Source is in `C:\Joao\arcade_import`, because Valve's old tools may fail on the letters in "Programação" (precaution, not tested).
- 924 of the map's own files were added to `CS2\csgo\`. List: `C:\Joao\arcade_import\files_added_to_csgo.txt`. Nothing was overwritten.
- Run: `C:\Joao\arcade_import\RUN_IMPORT.bat jail_arcade jb_arcade_b6 C:\Joao\arcade_import\source`
- Pass 1 (15:49): map imported (1 ok, 0 failed), then stopped because `jb_arcade_b6_prefab_refs.txt` was missing. Fix: copied `jb_arcade_b6_refs.txt` to that name, moved the pass 1 result to `C:\Joao\arcade_import\first_pass`, ran it again.
- Typo in the original fixed in the .vmf: rendercolor `255 2552 255` > `255 255 255`.
- After it: confirm `vpk.signatures`, copy the clean import somewhere safe, set the Steam beta back to None.

## Size
2718 entities, 2676 solids, 74 displacements, 34 static props, 1039 lights, 187 buttons. About 9200 lines of Squirrel without `bee_original.nut`; about 1400 of those are word lists.
Server settings of the map: `sv_airaccelerate 300`, round time 10, freeze time 3, start money 10000, `mp_solid_teammates 0`, `sv_disable_immunity_alpha 1`.

## Games and where the logic is
| Game | Source | How it works |
|---|---|---|
| Cell games (9) | entities + `cellrewards.nut`, `cell_instructions.nut` | first finishers: teleport to armory (0 to 2) or map (0 to 2), then guns (0 to 2), then decoy + armor (3). Rewards stop when the cells break |
| CSG.ari.O | `blob.nut` | sprite follows each player 512 units below; 256 green (+), 32 red (-5x). Eat what is 5% smaller. Bigger = slower. Boost 1.5x for 2 s costs 10%. Dead 5 s. 30 to 120 s, tick 0.05 s. 15 skins |
| Rocket Tron | `lightduel.nut` | wall board 20x20, 4 booths, step every 0.2 s, rocket moves 2 cells per step, 4 levels. Input through `game_ui` |
| Tap Terrorists | `tapper.nut` | 4 booths, 5 auto upgrades (max 9) + 3 button multipliers x2 x4 x4, 10 to 60 s |
| Colors | `colors.nut` | 11 commands, 4.5 / 4 / 3.5 s, next difficulty after 6 rounds, hard speeds up to 2 s, damage 0 to 100. All checks are plain math on position, view and speed |
| Spelling Bee / Math | `bee.nut` | 16 keyboards, aim read with `logic_measure_movement`, word lists easy / medium / hard |
| Surf | `surf.nut`, `timer.nut` | 3 difficulties, damage 0 to 20, top 3 times, records. Start 1177 3488 -511 |
| Strafe jump | `strafe_jump.nut` | 3 difficulties, recall, damage 0 to 20 |
| Decathlon | `decathlon.nut` + entities | winners 3 to 32, damage |
| Climbs | entities | winners by `math_counter` + `logic_case` |
| Extreme Jumprope | entities only | `rope` (func_rotating), `ropehurt`, `jr_*` relays and cases for the 4 colors |
| Dodge Course | entities only (`by_*`) | tracktrains, rotating balls, barrels from `by_fbarrel_*` templates |
| Disco | entities | 7 songs, moving floor |
| Unlisted | `rogue.nut` | small keyboard game with text on `rogue_text1-7`; not described on the Workshop page |

Secrets: flight, grab, compass, lunge, teleport and concussion decoys, lightning (`secret`/`lightning` fiveseven), poison (tec9), rocket jump (sawed-off), glow, darude code (disco buttons), car, fidget spinner, parachute, exojump, helmet, drone.
Shared: `hurt.nut` (kill icons), `has_weapon_noname.nut` (players without guns become see-through in climb, colors, jumprope and dodge).

## What CS2 does not have
Not in the CS2 fgd: `game_ui`, `player_speedmod`, `env_spritetrail`, `point_tesla`, `prop_weapon_upgrade_*`, `weapon_breachcharge`.
In the fgd but **not proven to work**: `env_texturetoggle` (102 of them: every sign and button picture), `env_sprite_oriented`, `logic_measure_movement`, `logic_script`, `func_tracktrain`, `trigger_gravity`. `game_player_equip` is in the fgd too and did nothing in Electric Revamp.

| Old | Plan in cs_script |
|---|---|
| `game_ui` | `IsInputPressed` / `WasInputJustPressed` while the player stands in the booth |
| `logic_measure_movement` | `GetEyePosition` + `GetEyeAngles` + `TraceLine` |
| `player_speedmod` (CSG.ari.O, flight, car) | the script sets the speed every tick (`POWER.car`), see `docs/7-surf-and-movement.md` |
| player gravity (flight, grab) | set velocity every tick, or `trigger_gravity`. Not tested |
| exojump, parachute | write as own effects, or leave out |
| records between rounds | `SetSaveData` / `GetSaveData` |

## Risks, in order
1. **Surf and bhop feel.** `jb_arcade/surf_ramp` faces have normal z mostly 0.53 to 0.65 (standing limit in Source 1 is 0.7). Test one of these ramps in a small map before porting the rest.
2. Player speed for CSG.ari.O (see table).
3. Signs: 102 texture toggles.
4. 1039 lights: use the lighting steps in `docs/5-lighting-and-builds.md` before the first lit build.

## Order (chosen by the AI on 2026-12-24, João said "you pick")
1. Import, clean backup, `tools/compare.py`
2. Surf: was on hold until Undertale showed the way
3. Cells, doors, portals, armory: the map must work as a jail first
4. Jumprope, dodge course, climbs, strafe jump: mostly entities
5. Colors: its script is plain math, so it should move over easily
6. Cell games and their rewards
7. Tap Terrorists, then Rocket Tron
8. CSG.ari.O (needs an answer for player speed)
9. Spelling Bee and Math
10. Disco, sounds, lighting
11. Secrets and "rogue"

## Import result and repairs (2026-12-24)
- Pass 2: EXIT CODE 0, 7m37s, `vpk.signatures` restored. Clean, unedited copy: `C:\Joao\arcade_import\addon_backup` (content 1262 files, game 599). **The addon is edited now: never run the importer on it again.**
- Compare (`projects/arcade/history/compare_after.txt`): nearly all entities and connections survived. All 17 overlays are there (as `CMapStaticOverlay`).
- Repairs, scripts in `projects/arcade/history/` (one-time, do not run again):
  - 95 materials the importer skipped (blobs, Tron, jukebox, signs, water, sprites) converted with a small gameinfo folder `C:\Joao\arcade_import\mini\csgo`. The folder MUST be called `csgo`, and stdin must be closed.
  - Four textures starting with `{` renamed to `simpsons/arc_*`; the map points to the new names. `toolsskybox2d` replaced by `toolsskybox`.
  - 102 stray meshes removed (56 + 44 + 2). They were NOT all at 0 0 0: one was an invisible floor of 1472 x 1472.
  - Map-wide light probe volume: origin subtracted from its box. Car materials: roughness 0.05 > 0.7.
- Still to do from the import:
  - Sky: `env_sky` points to `materials/skybox/jb_arcade.vmat`, which does not exist. Only the six sides were converted.
  - Lost trigger `lightning_trigger` (1164.5 2705.4 -335, size 1x2x1, starts disabled) > `lightning_item_template` ForceSpawn. Rebuild it.
  - Lost connections: 82 `env_beam` OnTouchedByEntity (41 TurnOff, 41 TurnOn), `discovent_filter` TestActivator, a `func_movelinear` Kill, `logic_script` OnTimer, two `AddOutput` on players (rocket jump), tonemap settings.
  - (fixed) w_rif_m4a1_s, v_pist_cz_75, v_pist_revolver did not compile: unnamed `BodyGroupChoice` entries in the .vmdl, now named `part_N`.

## What was saved from CS:GO (so csgo_legacy is not needed again)
- `C:\Joao\arcade_import\csgo_keep`: 366 files (56 MB) from `csgo\pak01`: all sound scripts, all `sound/buttons` and `sound/doors`, zap1, `tr.*` bells, exojump / parachute / breach charge / drone gun sounds, and models + materials the importer did not convert. Script: `projects/arcade/history/csgo_save.py`.
- Built-in sounds the map uses: Doors.Move14 (doors/doormove2), Buttons.snd14 (buttons/lightswitch2), tr.BellNormal, tr.TimerBell, DoSpark, ambient/machines/zap1.wav. **No sound is in the addon yet**: the importer does not handle sounds. The 27 mp3 of the map are in `work/arcade/pak/sound`.
- Extra models converted with `cs_mdl_import.exe` (dronegun, exojump, parachutepack, dz helmet, v_parachute, breach charge). All 8 compiled, not seen in the game yet.
- The original map was copied to `CS2\csgo\maps\jb_arcade_b6.bsp` so it can be played in CS:GO as a reference while csgo_legacy is installed.

## Port, group 1 (2026-12-24): jail base, Extreme Jumprope, Colors
- Script: `projects/arcade/jail_arcade.js` (copy it to `content/.../jail_arcade/maps/scripts/` after a change). Tests: `node sim/arcade.test.mjs` (jail base, Jumprope, Colors) and `node sim/arcade2.test.mjs` (panels, dodge, Tapper, disco, text game).
- Map edit: `projects/arcade/history/signs.py`. It starts from the backup in `C:\Joao\arcade_import\before_signs`, so **do not run it after someone saved the prefabs in Hammer**: it would undo that work. The entity `jail_script` is in the gameplay prefab.
- `tools/check_io.py PREFAB_FOLDER` lists every connection that CS2 can not run. Run it after each group.
- **Signs:** `env_texturetoggle` is excluded in csgo.fgd. Each picture is now its own `func_brush` named `SIGN__fNUMBER` (63 signs, 389 pictures), and `SetTextureIndex` became the script input `sign_NAME_NUMBER`. Works for all games already, except the Tapper upgrades and the Bee keyboards.
- All button outputs `OnIn` were changed to `OnPressed`.
- Armory: 14 stations + armor and grenade by script, 5 s wait per weapon.
- No fall damage: the original damage filter boxes are checked by the script.
- Jumprope: the script follows the angle of the rope and hurts on contact, checked every 2 degrees (`ropehurt` was removed). Stops when one of two or more terrorists is left. Speed 0.9 passes every 0.67 s, a jump lasts 0.75 s: that is the original value.
- Colors: all 11 commands, 3 levels, same times and limits. The instructions as text on the screen are not ported, only the wall pictures.
- Players without guns are see-through (alpha 25) in Jumprope and Colors.
- Sky: was temporary `sky_csgo_cloudy01`; the original sky is in since the bake of 2026-12-24.
- Only the game can show: do the signs switch, does `SetSpeed` turn the rope, does the freeze in the air hold (`SetMoveType NONE`), is alpha 25 visible, does the ladder work.
- First build: vis did not finish in Hammer, so build with the command in `docs/5-lighting-and-builds.md`. Vis has to be solved before the final build (32,000 unit tall shafts).
- The build warned about 33 flat pieces without collision: part of `celldoors`, `cell_climb`, the gates, `disco_floor`, `bee_door`, `surf_teleport`, `blob_boost`. Check each one when its game is ported.
- **First load crashed (2026-12-24):** stack overflow in `server.dll` on `cell_lasers_laser_8`. `env_beam` is excluded in csgo.fgd and must never be in a CS2 map. All 41 were removed (`projects/arcade/history/beams.py`, backup `C:\Joao\arcade_import\before_beams`); the start and end `info_target`s are still there for the script version. The obsolete `HoldAnimation` key was removed from 59 props. Second build installed, not confirmed in game yet.
- `projects/arcade/dump.py FILE.mdmp` shows what crashed (function, map, entity names). A hidden `-dedicated` server did not accept the addon map (`invalid map name`), so it can't test maps yet.
- **First play test (2026-12-24, João):** the map loads and **Colors works** (script, Start button and signs). Still to be confirmed: cells, armory, Jumprope.
- Colors signs were cut out: the alpha of `colors_commands` is only a grey copy of the picture, so alpha test removed frame, arrows and letters. Fixed with `projects/arcade/history/solid_signs.py` (materials only).
- Server settings of the original cfg are now in the script (`RULES`), except `bot_quota 0`.
- `DEBUG = true` in the script writes every E press and every map input to the console. Turn it off for the final map.
- Buttons of games that are not ported yet do nothing (they call the old scripts): CSG.ari.O (`blob_*`), Bee (`bee_*`), Tapper (`tapper_*`), Tron (`cycle_*`), damage / winners / recall buttons of Strafe jump, Surf and Decathlon, `changecolor`, `darude_button`, `rogue_button`.

## João's play test 2 (2026-12-24): what works and what doesn't
Works: open / close buttons, surf and its buttons, escalators, Jumprope (spin, hits, colours), dodge course obstacles, armory weapons, strafe and climb.
Fixed in build3 (checked in the simulated match only, João still has to see it in the game):
- [x] plus / minus buttons (damage, winners) do nothing
- [x] surf: no teleport when you fall, you stay at the bottom
- [x] clicker minigame (Tapper) broken
- [x] button next to the escalator does nothing
- [x] Jumprope kills in one hit (should not); wish: show which speed is on
- [x] arcade cabinet models rotated wrongly
- [x] dodge course: no music; toxic barrels, green water, black pipes and wrecking balls don't kill
- [x] armory weapon models look wrong; the armory Open button shows all its pictures at once
- [x] vents have no sound; the boost works but fall damage after it is too strong
- [x] purple chess board (missing texture) floating in the main hall
- [x] disco doesn't work, its panel ("hud") is bugged
- [x] climb: Heal > On doesn't turn blue; the water is invisible and hurts 1 per second, not 15
- [x] the blackboard used to have art on it

### How it was fixed
- Map edit: `projects/arcade/history/fix_playtest2.py`. It always starts from `C:\Joao\arcade_import\before_playtest2`, so running it again throws away later Hammer edits.
- CS:GO `trigger_hurt` and "damage 120" mean 60 per hit. River: 15 per second by script, the map's own trigger is set to 0.
- Panels (surf, strafe jump, decathlon): damage 0 to 20, winners 3 to 32, both reset every round. The map teleports to 1st place, the script moves the player to the right step.
- 53 paper-thin triggers were made thicker (CS2 gives them no collision). The script also sends back anybody who lies at the bottom of the surf.
- Tapper: the script reads what the player looks at when E is pressed, the shop pictures are brushes (`tapper_up<booth>_<gun>__f<n>`). The HUD help text was not ported.
- Blackboard: it is a small text game (rogue). E starts and stops, WASD walks, attack waits a turn. The treasure spawns `secret_teleportation_template`.
- Purple board: was a flying Krusty / Sideshow Bob picture that follows a random player, now a brush moved by the script.
- Sounds: `ambient_generic` does nothing in CS2, all 57 became `point_soundevent`. Events are in `soundevents/soundevents_addon.vsndevts` (volume and distance can be changed there without a build).
- Arcade cabinets and gallery buttons needed +90 yaw, the secret car +180: the old models' idle pose is turned against the bind pose.

### Still open
- Climb winners: 24 connections use `SetRemoteDestination`, which CS2 does not have, so every winner lands on the same step.
- Not ported: CSG.ari.O, Bee, Math, Tron, cell games and lasers, rewards, weapons of the secrets, surf records and timer, swimmable water, final sky, lighting.
- Build3 log: no trigger is flat any more. 12 flat hulls are left on brushes: `sj_gate`, `surf_gate`, `decathlon_gate`, `bee_door`, `cell_climb`, disco floor pictures and others. If a gate does not block players, this is why: make it thicker.
- Build3 is in `C:\Joao\arcade_import\build3`. It can only be copied to the game folder while CS2 does not have the map loaded.

## João's play test 3 (2026-12-24, build3)
Works: blackboard game, Tapper (only its texts are wrong), flying picture.
- [x] no names above the minigames (screenshot 1)
- [x] dropper: only the open button works (2)
- [x] agar.io button does nothing (its panel is what João calls the "dropper")
- [x] elevator button (the escalator) works only one way
- [x] texts upside down or in the wrong place: jump rope (3), dropper timer (2), Tapper (5, 6, 7), Spelling Bee (11, 12)
- [x] blackboard: only T, hide the knife while playing, wish: camera that shows the whole board
- [x] bomb from the blackboard: animation bugged (4), its power does not work
- [x] Deagle secret does not work (8)
- [x] deathrace: the last 2 parts do nothing; the last one had much stronger gravity, no jumping
- [x] Colors: some ladders don't disappear, jump order is buggy (10)
- [x] teleport doors don't open (13)
- [x] art missing on a wall (14)
- [x] dodge course: two more spots should kill (15, 16)
- [x] wish: tutorials for the confusing games (Colors, Spelling Bee, agar.io ...)
- [x] surf best times: upside down and never filled

### How it was fixed (build4). Checked in the simulated matches only, João still has to see it in the game
Map edit: `projects/arcade/history/fix_playtest3.py` (backup `C:\Joao\arcade_import\before_playtest3`). Models, dancing pictures, HUD files: `projects/arcade/make_pieces.py`.
- **Texts:** every `point_worldtext` had roll -90 (upside down). Now +90: the text grows UP from its origin, as in the original.
- **Name signs and wall art:** the importer drops every face with displacement data. 74 faces came back as thin boxes with the original texture position.
- **agar.io, Tron, Spelling Bee and maths:** rewritten in `jail_arcade.js` from the .nut files. Circles and tiles are small models spawned from templates (`piece_disc_maker`, `piece_face_maker`, `piece_tile_maker`), because CS2 can not draw debug shapes. agar.io speed = E, Tron rocket = attack.
- **Surf times:** clock on the screen, times on the podium, best time per difficulty saved with `SetSaveData` (stays after a map change).
- **Teleport doors:** the script teleports (T to the game, guards to the buttons). The buttons no longer wait for the broken cell window.
- **Blackboard:** only T, knife away and back, camera in front of the board.
- **Secret bombs:** decoys with a power (teleport from the blackboard, blast from the Deagle). Deagle must lie on the floor at about (4728, 2392).
- **Deathrace:** red squares send you back after 0.1 s of standing, last room pulls you down with 20 times gravity.
- **Colors:** one real jump during the order counts, nobody is frozen any more. Ladders start hidden.
- **Dodge course:** the two green slabs crush like the pipes.
- **Help cards:** `custom_hud_layout` "arcade_hud", texts in the `HELP` list of the script (no build needed to change them).

### Still open after build4
- Screenshot 14: the original had only three small purple ledges at that height; they lead to the Maggie secret. The signs lower on that wall are back.
- Powers of the Maggie and Bart bombs, cell games, lasers, lightning, climb winners land on one step, final light.

## Play test 4 (2026-12-24): build5
Map edit: `projects/arcade/history/fix_playtest4.py` (backup `C:\Joao\arcade_import\before_playtest4`). Pictures: `make_pictures4.py`. Script before: `projects/arcade/history/jail_arcade_before_playtest4.js`. Test: `sim/arcade4.test.mjs`.
- [x] Easy (dropper, surf) and most Close buttons stayed orange. **Cause not proven.** Wiring, textures and brushes were all right. Fixed for both possible causes: the script always writes the picture again (also 1 s and 3 s after a round starts), and blue pictures lie 0.2 in front of the orange ones.
- [x] Dropper: a terrorist in the shafts has no knife and alpha 0 (no legs); both come back at the podium, in a new round or anywhere else. Guards keep theirs.
- [x] "Change Text Color": 9 in the cells are now "Tutorial" (input `tutorial`, panel `page` of the HUD, shows only the game of that cell, `CELLS` in the script, texts and areas from `cell_instructions.nut`), the 2 next to the cells buttons are gone, with their metal posts.
- [x] Help cards stay while you are in the game. Hold E for 3 s = close, again = open. **Replaced in play test 7: inspect.**
- [x] Spelling Bee: maths is 5+12 / 8*12 / 3+2*5 (answers up to about 120); English / Portuguese (`WORDS_PT`, about 40 per level, answers without accents); Change; Typing.
- Typing uses the **chat**: a CS2 script can not read letter keys (`CSInputs` has none). Other players can read the chat.
- [x] Surf: speed next to the time.
- [x] Colors: "look at" and "go to" now use a face per wall (N Homer, E Bart, S Marge, W Lisa) instead of a compass; ladders are 96 / 64 / 40 wide and can be climbed from the floor; guard card next to the buttons; all pictures on the wall left of the sign, looking at one explains it (`WALL_CARDS`, same order as `WALL` in the map edit).
- [x] Climb: Low Gravity button. `trigger_gravity` only takes whole numbers in CS2, so the script pushes players in the air (40% gravity).

## Play test 5 (2026-12-24)
Map: `projects/arcade/fix_playtest5.py`, then `fix_lighting.py` (backups in `C:\Joao\arcade_import\before_playtest5`). Pictures: `make_pictures5.py`. Test: `sim/arcade5.test.mjs`.
- **Real cause of buttons that never turned blue** (Colors Auto, Decathlon Close, damage number, about 100 pictures): the brush listed `toolsnodraw` twice in its material list. The compiler merges the double and the picture lands on the wrong face. All 328 such meshes repaired. The earlier explanation ("round start puts brushes back") was wrong.
- **Winners:** climb outputs were `OnEndTouch` > counter > `SetRemoteDestination` (not in CS2). Now `OnStartTouch` > script `climb_winner_*`, one order for all ways up, 4th and later share the last step. Second way without the map: a player who was at a finish line and now stands on the top step.
- **Auto bhop:** script, always in the surf rooms (`SURF_ROOMS`), climb with the new button `climb_bhop` (off each round). Hold jump.
- **Colors:** the four faces are bigger framed portraits with a name, z -384..-288. Orders stay below at -480..-416.
- **Cells:** lasers = one func_brush `cell_lasers_beams` (36 bars), touch test in the script. João found the hitbox too big (2026-12-25): now a 16 wide body from 6 above the feet to 2 above the eyes, `LASER_BODY`. No Jump = `OnPlayerJump`. Water Race = swimming by script (200 u/s). Rewards = port of cellrewards.nut, same odds; the map triggers `cell_vent_tp` / `cell_vent_trigger` start disabled. `cells_opened` ends lasers and rewards.
- **Secrets:** all by weapon name in `SECRETS` / `POWER`. Changed after the secrets test, see below. Not ported: drone gun.
- **Lighting:** the importer had thrown away the strength of all 1039 lamps (the 400 ones became the weakest). Now 14 x `_light`, held back near walls, 32 lamps moved to 56 units from the wall, exposure 0.7 / 1.1, 13 more light volumes.
- **Light baked** (4096, quality 2, 40 minutes, output `C:\Joao\arcade_import\bake_final`) and installed. Dark rooms of the first test bake (`projects/arcade/data/room_light.json`) got up to 2.5 times stronger lamps. Tried and removed: more light for every large room, it burned the bright ones. A new map build with `-nolightmaps` throws the baked light away: bake again after the last map edit. Cubemaps are not built (`buildcubemaps` in the console).
- **Original sky:** `projects/arcade/make_sky.py` joins the six pictures into `materials/skybox/sky_jb_arcade` (compared face by face with the original).

### Vis: works since 2026-12-25 (5.5 minutes, 5.6 GB of memory)
- Problem: with the detailed world and 8 unit cells it made 1.65 million clusters and needed 37 GB. Memory, not time, is why Hammer "hangs" after "Outside detection".
- **Fix, both parts are needed:** (1) vis ignores the world meshes (`visexclude`) and uses 696 `visblocker` boxes: a closed shell of 32 unit cells around the rooms, all of it solid in the original BSP (now `tools/bsp_solid_boxes.mjs`, put in the map by `fix_lighting.py`). (2) `BaseVoxelSize 32` instead of 8. That setting is in gameinfo.gi, so the build uses an own copy: `vis_game.py` makes a stand-in game folder with links, Valve's file is not touched.
- **Building in Hammer still uses 8 unit cells and hangs: keep Build vis off there.** Use `bash C:/Joao/arcade_import/bake_vis.sh FOLDER 4096 2 8`.
- If walls move or rooms are added: vis blocks must be made again, and new rooms outside the original BSP must be cut out of them.
- Check: `node tools/vis_check.mjs MAP.bsp MAP.vpk 40000` compares random sight lines of the original with the compiled map. It does not know doors, displacements or things we added.
- Did not help: `visibility_hint` (fine types make it worse), ignoring entities, filling all solid space (177 million cells).
- **Remove `C:/Joao/arcade_import/visgame` only with `vis_game.py remove`:** it has links to the real game, a normal delete can go through them.
- **Installed 2026-12-25:** light 4096 / quality 2 + vis + original sky, 46m13s, 1825 compiled, 0 failed. Same geometry (70,170 indices) and same room brightness as the bake without vis. Sight line check: 8 of 1,656,779 wrongly hidden, about 7.5% of the map drawn from an average spot. Spare without vis: `C:/Joao/arcade_import/bake_sky`.
- **Not looked at in the game yet:** walls or rooms that disappear while turning, FPS, sky direction, laser feel, secrets and cell games. `buildcubemaps` must be run once for reflections. If something disappears, note the place with `getpos`.

## Secrets test by João (2026-12-25)
Map: `projects/arcade/fix_playtest6.py`, runs after `fix_playtest5.py` and `fix_lighting.py` (backups in `C:\Joao\arcade_import\before_playtest6`). Models: `make_pieces.py`. Tests: `sim/arcade5.test.mjs`, and in the real engine `projects/arcade/tests/engine_test.sh` with `engine_secrets.js` / `engine_grab.js`. The new script needs the new map (templates `piece_parachute_maker`, `piece_swirl_maker` ...).
- **Weapon names:** CS2 erases the entity name of a weapon when somebody takes it. That broke the rocket jump, and every secret that was dropped and taken again. The script now remembers the weapon object (`weaponNames`).
- **Bots:** they could not join because the map had no navigation mesh. Now 15 `point_nav_walkable`, 3483 areas. Building nav takes about 20 minutes ("Approach areas" alone 18). `NAV=1 bash C:/Joao/arcade_import/bake_vis.sh FOLDER 4096 2 8` does light, vis and nav together.
- **1 Lunge:** Lisa = model with 34 skins, 10 pictures per second. Way in: Terrorists only, touch the purple wall x 1024, y -1601..-1569, z -147..-87, about 300 units above the floor. The bomb falls to the floor there (z -510).
- **5 Rocket jump:** attack button with that gun in hand, 0.7 s between jumps. **6 Tec-9:** CS2 guns point along +x, so angles 0 0 0, 6 units from the wall.
- **8 Glow:** outline + player colour + light disc under the feet (your own outline is not drawn for you). **9 Car:** was `kRenderNone`; measured 337 units per second (normal 250).
- **13, 14, 15:** real models, still words, one player per round. **19 and MAC-10:** turning swirl of 8 bands (`env_spritetrail` does not exist), ends when the weapon is taken.
- Measured with bots: poison 15, lightning 20 for the first target, grab holds the target 64 units in front, parachute disappears when taken. **Not seen by anybody yet:** how Lisa, the swirl, the disc, the models and words look.
- **Installed 2026-12-25 12:45:** `C:/Joao/arcade_import/bake_nav`, light + vis + nav, 65 minutes, 1824 compiled, 0 failed. Light, light probes, vis and collision are byte for byte the same as in `bake_vis` (the edits were entities only). Secrets tested on this build with bots. Spare without nav: `bake_vis`.

## Surf like Undertale, round start, self-testing (2026-12-25). Installed 2026-12-25 with `final1`
Files are now in `projects/arcade/` (`data/`, `tests/`, `history/` = one-time scripts). `work/arcade/` only holds the original.
- **Surf (`fix_surf.py`, `surf.py`):** the importer had merged the curves into big meshes. Now every original piece is an own convex hull. Bots slide over every joint in the real engine (1722 launches that start free): dead stops before 7 / 8 / 11 (easy / medium / hard), now 0 / 0 / 0. Left: hits on 90 degree corners at 1500 speed.
- **Round start (`fix_rounds.py`):** in the test server the `logic_auto` removed itself and `OnMultiNewRound` never came: surf and strafe jump gates stayed closed, the cells button locked, cells never opened after 45 s. Now the relay `round_start`, triggered by `resetRound()`.
- **Test commands** (chat, only with `DEBUG` and one team of humans): `!go NAME`, `!open`, `!press BUTTON`, `!fire`, `!where`, `!check`. `!go` alone lists the names.
- **Real engine tests with bots:** `python projects/arcade/tests/engine_games.py`, then `bash projects/arcade/tests/engine_test.sh projects/arcade/tests/engine_games_now.js 110`. Surf: `python projects/arcade/surf.py test`, then the same with `engine_surf_now.js 85`. `tests/use_map.sh FOLDER` picks the build.
- `quick_build.sh FOLDER`: test build without light, 90 s. `build_all.sh FOLDER quick|full`: prefabs, build, all checks. `install.sh FOLDER`: puts a full build into the game.
- Light of the installed build against the original (`tools/original_light.py`): mean 0.95, original 0.98. Darkest compared to the original: cell games at 706 1360 -626 (0.16) and -26 -32 -539 (0.23).

## Play test 6 (2026-12-25)
João played the map from before the new ramps. Reported: car without speed, "lightning is kinda bugged", Colors without corners / go to / walk / run and too easy, five ramp places that stop. Later: no legs in the dropper of the jail with the surf, and check that surf.
- **Ramp places:** all of them are joints of the old ramps. Bots at the same places (396 launches): old 5 / 6 stops (easy / medium), new 0 / 0. What is left is a slowdown when somebody rides right at the top ridge. `python projects/arcade/surf.py test near`.
- **Surf in the jail** (x -4490..-1536, rock pieces 951-962): same treatment, plus one hull (9640) over the slope before it. `surf.py test jail`.
- **Dropper in the jail:** legs hidden inside the shaft (`CELL_DROPPER`), the knife stays.
- **Car:** the push was only 30% of the missing speed per tick and stopped at every step. Now the whole speed, 380 (original 350). Walking bots: 380 while it pushes. João: "car works".
- **Lightning:** the bolt was lost in the import (`env_beam` crashes CS2). Now `piece_bolt` models for 1.2 s, a message when no enemy is near, and a countdown of 10 s.
- **Colors:** all orders on all levels from a shuffled pack, new order Cross (picture 26), new level Extreme with its own button above Hard. Auto goes up to Extreme. First version of Extreme (3.5 down to 2 s, pictures gone after 1.2 s from order 7, small shapes) was too hard for João: now 5 down to 3.5 s, 2 s from order 11, shapes of medium. Map side: `fix_playtest7.py`, pictures: `make_pictures6.py`.
- **Radar** (João asked for it): the original picture by Thorgot, `make_radar.py`. Files as in the workshop map `jb_quake`. One picture for all floors, so rooms above each other share a place. Not seen in the game yet.
- **Lightning damage** (João: "does no damage"): armor cut 20 to 10. `strike` now ignores armor and the message shows the number. No damage at all was never seen with bots.
- **Installed 2026-12-25 18:07:** `C:/Joao/arcade_import/final1`, 90 minutes, 1855 compiled, 0 failed. Bots: games ok, surf 0 stops in 1785 starts on the ramps, secrets ok. Light: 140 files, 0 bad, mean 0.949 (original 0.983). The map before it: `installed_before_play6`.

## Play test 7 (2026-12-25, full build `final1`)
João: the map and the radar work. Light is wrong in places (Colors, dropper, surf, jail after the cell games are gone, carpet of the hall). Tutorials are in the way: use inspect.
- **Shadows of things that are not there.** The importer set `lightmapstatic` 1 on every `func_brush`, although the original says `vrad_brush_cast_shadows` 0. The three hidden ladders over the Colors squares took about 60% of the light there, `cell_climb` (the cell games) left sun shadows in the jail, and the easy, medium and hard ramps of the surf shaded it at the same time. Fixed in `fix_playtest8.py` (613 entities to 0).
- **Rooms without a light box.** The importer copied the boxes of `env_cubemap`, with gaps: only 53% of the walls had one. The hall had none between y 64 and 240 = the dark square on the carpet (carpets are entities, entities take light from the boxes). Also the reason for black knives. `make_light_boxes.py` found 39 boxes, 94% covered; the rest is an outer floor nobody sees. The box in the Strafe Jump shaft covered only the middle quarter.
- 13 parts that never change (carpets, arrows, signs, rocks) are world meshes now, so they use the lightmap.
- New tool `shadow_owner.py "x y z;pitch yaw"` (numbers of `getpos`): which entity takes the light away in this view. 7 seconds. Checked on copies: the wrong shadows are gone.
- **Tutorial:** opens with inspect (F), closes with E, inspect or leaving. The first time in a minigame a line says so for 3 seconds. The Colors pictures explain themselves only while the card is open. Checked in the simulated matches.
- **Armory:** the Dual Berettas showed one gun and a black box (the holster). They and the Revolver get the pose `dropped`, like in Undertale.
- **Installed 2026-12-25 19:05: `C:/Joao/arcade_import/light8`**, a build with ROUGH light (512, quality 0; `bake_vis.sh light8 512 0 8`), 9 minutes, 1845 compiled, 0 failed, for the play test. The full build comes after João says it looks good. Map files before it: `before_playtest8`.
- Measured on it: 178 light files, 0 bad. 119 of 126 rooms as bright as in `final1` (within 15%); Colors +23% (now 0.94 of the original), Long Jump cell x2, two surf rooms +50%. The low number of the yard is normal: the sun is stored apart. Surf bots: 0 stops on hard. The bot tests for games and secrets were not finished on this build (João: not needed).
- **João on `light8`:** Colors works, jail about right. Wrong: dark door, smudges on walls, CSG.ari.O walls, surf, behind the decathlon, climb, Strafe Climb too bright, Medium Climb blocks and the signs Tap Terrorists, Climb, Rocket Tron too dark.
- **Cause:** 1034 of the 1039 old lamps fade with the distance (`_linear_attn` 1), lamps of CS2 with its square. One factor per lamp can not work. Undertale had mostly the other kind, its factors do not fit here. Smudges: 512 pixels for the whole map = 43 units per pixel.
- **Fix:** `fit_arcade.py prepare | solve [refine]` (with `tools/fit_light.py`) calculates every lamp and adds fill lamps, against the light stored in the .bsp, bounces included > `data/lamps.json` > `fix_light9.py` puts them in. `light_rooms.py` measures a build room by room, from the wall light itself (`tools/baked_light.py`).
- Built `light9` (2048, quality 1): match 0.85, middle 1.05 of the original (on `light8` the calculation gave 0.66). Built against calculated: 0.88 to 1.33. Then one `refine` round.
- **Parts that switch** (surf ramps, climbs, doors) had light points 64 to 96 apart and were split over several boxes. `make_piece_boxes.py`: 79 boxes, points 24 to 32 apart, level 1. `flood_fill` 0 everywhere. Not measured, only the game shows it.
- `rock_dark`, `rock_verydark`, `metal_dark` are dark in the original too. Do not make them brighter.
- **Installed 2026-12-25: `C:/Joao/arcade_import/light10`** (2048, quality 1, vis, nav of `light8`), 41 minutes, 1845 compiled, 0 failed. Wall light: match 0.87, middle 0.92, half of all places 0.76 to 1.05; climb and CSG.ari.O 0.80. If João finds it too dark: `SCALE` in `fix_light9.py` from 1.08 to 1.17. 254 light files, 0 bad, no black light box. No bot tests on this build.

## Play test 8 (2026-12-25, reported on `light10`)
Build `light12`: 2048, 29 minutes, all bot tests pass, wall light match 0.86, middle 0.93. `light11` with 4096 hung on the graphics card at block 13 of 16.
- **Secret by the Rocket Tron sign:** signs and posters are displacements in the original, thin but solid. The importer made them walk-through. Way: top edge of the sign (z 92), down to the top edge of the Simpsons poster (z -176, the original has a "no fall damage" zone there), along it to the secret. All 74 are solid again (`fix_playtest9.py`, list: `tools/bsp_disp.py`).
- **Surf ramps, light:** fixed pieces used the lightmap, pieces per difficulty the light points. Now all share the material `ramp_light` without light, with a soft picture calculated from the original. Pieces that meet differ by 1% (most 6%): `ramp_steps.py`.
- **Surf ramps, bumpy:** the curves bend 5 degrees at every joint. `bends()` in `surf.py` lays 124 layers over 31 joints: 1 degree per step, about 1 unit higher. The last easy ramp also had a seam between two flat pieces (2246, 2245) that took 20% of the speed: one long invisible piece now, the old two are only visible. The losses that stay in the surf test (1014, 1018, 2224, 2228) are 90 degree corners, the bot does not turn.
- **Best surf time 12.50s:** value of a test with bots from 2026-12-24. Records are saved under a new name now.
- **Rectangle on the armory door:** the edge of a small light box. `box_edges.py` finds such parts: 90 before, 6 now (big parts over several rooms).
- **Pink guns:** the armory is pink and red, so the reflection was right but ugly. One `env_cubemap_box` over the whole map with its picture taken at 864 48 -88 (grey bricks). `tools/cubemaps.py` shows the pictures of a build. Black knife = `buildcubemaps` was missing: needed after EVERY build, with the Workshop Tools.
- **CSG.ari.O is agar.io now:** players stand still, camera from above that goes further away with mass, W A S D, Space splits, E gives mass away, viruses, leaderboard, cells join again after 8 to 15 s, back after 3 s. A guard leaves with R.
- **Tutorial of the Dodge Course** also counted the hall above the pit. Limited to the pit.
- `tools/cs2_console.py` sends commands to a running CS2 (`-netconport 29000`). Not while VConsole is open, it takes the only connection.
- **Play test 9 (João on `light12`):** circles of light on walls, black ramps, secret not reachable. Circles: 624 lamps too close to walls (fill lamps even ON walls), the averages did not show it. Now `paint_arcade.py` writes the light stored in the original .bsp into the lightmap of the finished build (17 s, `tools/paint_light.py`): 289 circles > 2. `light_compare.py painted` makes pictures original / build / painted in `C:/Joao/arcade_import/views`. Lamps (`fit_arcade.py`) are only for players, guns and moving parts now, at least 76 from walls. Black ramps: `g_vColorTint` is a screen colour, it was darkened twice. Secret: ledges 64 apart, a perfect crouch jump gets 65; now five steps of 32 and wider invisible edges (`fix_playtest10.py`, bot test `engine_jumps.js`).
- **`light13`** (00:39): test build with painted light and the steps. João: "Map is done". Then `final2` with vis and nav.
- The map with reflections that was installed before `light12`: `C:/Joao/arcade_import/installed_light10`.
