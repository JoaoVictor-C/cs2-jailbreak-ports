# Problems and fixes

Marks: **[confirmed]** João saw the fix working in game. **[likely]** applied, no complaint afterwards, but not checked by itself. **[unknown]** open.
Both ports were accepted by João on 2026-12-26 (Undertale "all good and perfect", Arcade "map is done"). So "not seen in the game yet" in an older entry now means: no complaint, but nobody confirmed that single point.

## Find it by what you see
| You see | Look at |
|---|---|
| Whole screen pink and black | Light and color: missing `basic_linear_post.vpost` |
| Pink or wrong colored guns, walls are fine | Light and color: hands and guns (light probes), then metal (reflections) |
| Black knife indoors | reflections were not built: `5-lighting-and-builds.md` |
| Burnt white spot, or a room much too bright or dark | Light and color: lamp close to a surface, compare with the original |
| Bright circles on walls | Light and color: circles |
| Hard shadow that nothing can cast | Light and color: diamond-shaped shadow, shadows of hidden parts |
| Surf ramps black, or each piece in another light | Light and color: black ramps, `7-surf-and-movement.md` |
| Rectangle or half-dark door, sign, carpet | Light and color: edge of a light box |
| Button works but its picture never changes | The importer: picture on the wrong side |
| Works in round 1, or never at round start | The importer: `logic_auto` |
| A power stops after the weapon was dropped | `4-scripting.md`: names of weapons |
| Walking or falling through something | Geometry and collision, flat pieces |
| Sign shows all pictures, the wrong side, or nothing | The importer drops or breaks |
| Thing missing in the game although it is in the map | Models: `prop_dynamic_override` |
| Crash after loading | Builds, crashes, tests: `env_beam` |
| Camera or player stuck in one place | Builds, crashes, tests: stuck camera |
| An item can be seen or heard of but not taken | Geometry and collision: item in a brush |
| Wall or room disappears when you turn | Builds, crashes, tests: walls that disappear |
| A winner gets nothing | `6-hand-conversion.md`: overlapping zones, and random rewards |
| Bots do not join | Builds, crashes, tests: navigation mesh |

## The importer drops or breaks
| Original | In CS2 | Fix |
|---|---|---|
| `game_player_equip` armory | does nothing useful | trigger output > script input `give_<weapon>` **[confirmed]** |
| `point_template`, `point_servercommand` | logic lost | do it in the script (ball respawn, round rules) |
| `trigger_hurt` with negative damage (healing) | does not heal | script checks boxes over the beds **[confirmed]** |
| Triggers thinner than about 4 units (build log: "Flat Hull") | nobody touches them, e.g. no teleport below a surf | make them thicker, downward for floors **[likely]** |
| `trigger_hurt` damage from CS:GO | the number is per second, CS:GO dealt half of it per hit | script: use half the number per hit **[likely]** |
| `trigger_teleport` input `SetRemoteDestination` | input does not exist | teleport in the script **[likely]** |
| Animated props turned by 90 or 180 degrees | idle pose and bind pose differ | compare both poses, turn the prop **[likely]** |
| `logic_auto` with `OnMultiNewRound` | removes itself at map load, the output never comes: gates stay closed, cells never open | put its outputs on a `logic_relay` and trigger that from the script at round start (`fix_rounds.py`) **[measured in the engine]** |
| Flat displacement signs and posters | walk-through | solid again (`tools/bsp_disp.py` lists shape and flags). In Arcade the way to a secret ran over the top edges **[confirmed]** |
| Curves of surf ramps | merged into one big mesh, players stop dead at the joints | one convex hull per original piece, `7-surf-and-movement.md` **[confirmed]** |
| `point_worldtext` size | 4 times too small | `font_size` x 4 at 0.25 units per pixel **[likely]** |
| `point_worldtext`: letters missing or in a heap | `font_size` too big: at 200 a W is missing, at 256 most letters | stay at 160 or less, `g.text` uses 144 at most **[measured]** |
| A surface flickers when the camera moves | two materials at the same height (z-fighting) | `tools/check_flicker.py MAP.vmap`, move one by 1 unit **[seen]** |
| Button that only reacts to damage (`spawnflags` 513) | E does nothing | add 1024 (use), and make tiny buttons bigger **[likely]** |
| Button output `OnIn` | changed on all buttons without testing it | `OnPressed` **[confirmed]** |
| Damage filters for "no fall damage" | lost | the script checks boxes and cancels the damage **[confirmed]** |
| `env_spritetrail`, `game_ui`, `player_speedmod`, `point_tesla`, `prop_weapon_upgrade_*` | do not exist | write as script, see `8-minigames.md` |
| `trigger_push` trampolines | wrong strength | script sets the upward speed **[confirmed]** |
| `func_illusionary` | dropped or turned into `func_brush` | world mesh with `physicsType` = `none` **[confirmed]** |
| `func_areaportal` | dropped | not needed |
| `point_spotlight` | dropped | only decoration, 10 were left out |
| `ambient_generic` | dropped, but **button connections to it survive** with input `PlaySound` | add a `point_soundevent` with the same name and change the input to `StartSound` (`StopSound` is the same) |
| `light_spot` | becomes `light_barn` with inputs TurnOn / TurnOff | CS2 lights use **`Enable` / `Disable`** |
| some button connections | lost on armory buttons | compare with the .vmf and add them again **[confirmed]** |
| CS:GO sound names (`DoorSound.DefaultMove`, `Buttons.snd9`) | silent | define the same names in `soundevents_addon.vsndevts` **[confirmed]** |
| decals that CS2 does not have | errors in the log | remove those overlays |
| Signs and posters are missing | the importer drops every face with displacement data, also flat ones | find `dispinfo` in the original .vmf and add thin boxes (`fix_playtest3.py`) **[likely]** |
| `point_worldtext` is upside down | wrong roll | roll +90 with the same yaw; the text grows up from its origin **[likely]** |
| An animated picture shows all frames at once | CS2 has no animated texture like the old one | one skin per frame on a small model, script sends the input `Skin` **[likely]** |
| The map compiler stops with `accessviolation` right after it read the .vmap | one mesh had parts that touch in only one corner point (bars of a frame, 2026-12-27). It built after they were moved apart | move the parts 1 unit apart. `tools/meshgen.py` now refuses such a mesh and prints the corner |

### All lamps equally bright after the import (Arcade, 2026-12-24)
Cause: the importer wrote 1000 lumens (or less for the strongest lamps) instead of the old `_light` value. Fix: match lamps by position with the original `.vmf`, see `projects/arcade/fix_lighting.py`.

### A picture on a brush does not show, or shows on the wrong side (Arcade, 2026-12-24)
Cause: the mesh has the same material twice in its `materials` list. The compiler merges doubles and the face numbers shift. Fix: remove the doubles and renumber `faceData.materialindex` (see the first block of `projects/arcade/fix_playtest5.py`). Seen in the compiled model, not in Hammer.

## Light and color
### Whole screen pink and black, normal with `mat_fullbright 1` (Undertale, 2026-12-25)
- Seen: the map starts okay, then everything turns pink, also hands and radar. With fullbright it looks normal.
- Found: the `post_processing_volume` uses `postprocess/basic_linear_post.vpost`, and the addon did not have that file. It is part of `addon_template`, not of CS2 itself. The map fades to it in 1 second (`fadetime`). Fix: copy it from `addon_template` into the addon and compile it. Confirmed in the game by João.
- Check: `python tools/check_files.py ADDON MAP` lists every missing file. The build itself says "OK" even when one is missing.
- Not the cause, but a real fault found on the way: a probe volume in a narrow passage (112 units wide, `voxel_size` 64) had all its points inside walls and its light became NaN. Fix: finer voxels in narrow volumes. Check after a lit build: `python -I tools/check_light.py ADDON`.

### Bright circles on walls everywhere (Arcade, 2026-12-25) **[confirmed]**
- Seen: white round spots on most walls, although the average light matched the original (0.86). Found: 624 circles. Old lamps hang close to walls, and light of CS2 falls with the square of the distance. My extra fill lamps even stood exactly on walls: rays that look for free space do not hit a wall that the lamp touches.
- Fix: write the light of the original onto the walls after the build (`tools/paint_light.py`, see `5-lighting-and-builds.md`). 289 circles became 2.
- Lesson: measure the worst places (`light_spots.py`, `light_compare.py`) and look at a picture, not only at averages.

### Surf ramps or other unlit parts are black (Arcade, 2026-12-25) **[confirmed]**
- `g_vColorTint` and `TextureColor` in a `.vmat` are **screen colors** (sRGB). A linear value there gets darkened a second time. Undertale's paint had the same fault.

### Shadows of things that are not there (Arcade, 2026-12-25) **[confirmed]**
- The importer sets `lightmapstatic` 1 on every `func_brush`. Hidden ladders, cell games and the ramps of all difficulties shaded the rooms at the same time (60% of the light in Colors). Set it to 0 on everything that can disappear or move. Which entity shades a view: `projects/arcade/shadow_owner.py "x y z;pitch yaw"`.

### Rectangle on a door, dark square on a carpet, half a sign dark (Arcade, 2026-12-25) **[confirmed]**
- Doors, signs and carpets are entities and take light from the light boxes. Two causes: a **gap** between boxes (the importer covers only half of the map), or the **edge** of a small box cuts through the part. A part must lie whole inside one box. Tools: `make_light_boxes.py`, `make_piece_boxes.py`, `box_edges.py` in `projects/arcade`.
- Parts that never change should be world meshes instead: then they use the lightmap.

### Pink guns although the reflections are right (Arcade, 2026-12-25) **[confirmed]**
- Metal shows the colors of its room, and that armory is pink. One `env_cubemap_box` over the whole map with a high level, its picture taken in a grey room. The box counts from its own origin, so the picture may be taken anywhere.

### Light much brighter or darker than the original
- The original .bsp still has its own light. `tools/original_light.py` compares it with the last build at the same places. Undertale: 14 lumens per unit of `_light` was 4.4 times too much, about 3.2 is right for normal lamps (`_quadratic_attn` 1).

### Red rooms are glaring although the baked light is right (Undertale, 2026-12-25)
- The automatic exposure judges by brightness as the eye sees it, and red counts only 21%. So it turns red rooms up to `maxexposure`. Fix: `maxexposure 1.0` in the `post_processing_volume`.

### Hands, guns and models have the light of another room (Undertale, 2026-12-25)
- Seen: dark red hands and guns in a blue armory, while the walls look right. Walls use the lightmap, everything that moves uses the light probes.
- Found: `env_combined_light_probe_volume` has `flood_fill` ("Ignore Unreachable Space"), on by default. In the baked grid every room behind a closed door was marked as not valid, and got the light of the room next to it. `meshgen.py` now writes `flood_fill 0`. Not needed when every room has its own volume.
- Signs that are entities (`func_button`, `func_brush`) also use the probes, and right in front of a wall those are wrong. Fix: a copy as normal world geometry, 0.2 units larger (`flat_sign` in `build_full.py`).

### Metal has the color of another room (Undertale, 2026-12-25)
- Seen: pink guns in a blue armory, normal in other rooms, and `buildcubemaps` changes nothing. Cause: an `env_combined_light_probe_volume` takes one reflection picture at its own position. A big volume over several rooms gives all of them the picture of one room. Fix: one `env_cubemap_box` per room, with its position inside that room (`reflections()` in `tools/rooms.py`). The pictures can be checked: `env_cubemap_array.vtex_c` in the map .vpk is BC6H, 256 x 256, 6 sides per place.

### A bright line on a wall made of pieces (hotel, 2027-01-01)
The sun shines through the joint between two pieces. Put a closed shell of simple blocks behind the walls (`design/room.py`).

### A lamp close to a surface burns a spot
- Old lamps with `_linear_attn` lose light slowly and can hang close to a floor. `light_omni2` loses it with the square of the distance. Hang it higher and make it weaker.

### Hard diamond-shaped shadow on a slope that nothing can cast (Undertale, 2026-12-25)
- Cause: the slope is an entity with a slightly bigger copy in the world for the light. The copy was made bigger per axis, away from its middle, so on slopes some corners moved inwards and the entity stuck out through the copy. Fix: move every face straight out along its normal and leave faces against the next piece (`lifted()` in `tools/rooms.py`).

- **A door or panel made by script is black, blue or in a wrong light:** a brush entity without an own origin takes its light from 0 0 0. Give it the origin where it stands (`g.brush(..., at=...)`), hotel 2027-01-01.

## Geometry and collision
- **Stray copies at the origin (0,0,0):** the import created 34 small duplicate meshes around the origin ("random door in the middle of nowhere"). Delete world meshes that are centred on the origin. **[confirmed]** On Arcade there were 102, and many were NOT centred on the origin (one was a big invisible floor). They sit in one block near the end of the world's child list. Compare each with the original solids, see `projects/arcade/history/stray_all.py`.
- **Buildings visible above walls:** CS:GO sky brushes hid what was behind them. CS2 sky brushes do not. Close the view with a wall (`add_box`) or remove the visible parts. Look at faces with `toolsskybox`: they show where something was being hidden. **[confirmed]**
- **Secret panels with a different color:** `func_brush` is lit by probes, the wall by the lightmap. `lightmapstatic` does not solve it. Turn walk-through panels into world meshes with `physicsType` `none` and `visexclude` on. **[confirmed]** A moving door must stay an entity: give it a small, fine probe volume.
- **Light leaking through a closed secret door:** set `lightmapstatic` = `1` on the door so it blocks light in the bake. **[likely]**

### A wide flat floor has no collision, "ExtrudeReplaceHull failed" (Undertale, 2026-12-25)
If the part is only a picture (a turning gear), give every mesh of it `physics="none"` (2026-12-27).
Cause: a big flat box as `convex_single` in a `func_brush` with **nodraw on its underside** (seen with 576 x 898 x 16; 576 x 128 x 16 was fine). Splitting it or physics type `default` did not help. Fix: a visible material underneath. Search the build log for `Failed to create physics hulls`.

### Bullets go through a wall made of `toolsblockbullets` (Hide and run, 2026-12-27) **[confirmed]**
`materials/tools/toolsblockbullets.vmat` (core) is like concrete: an AWP goes through about 24 units. Use `materials/tools/toolsblockbullets_cs.vmat`, its surface `blockbullets` lets nothing pass. How far bullets go for every surface: `scripts/surfaceproperties_game.txt` in `csgo/pak01`. To ask the game itself: `Instance.TraceBullet` with damage 115, rangeModifier .99, penetration 2.5 (AWP).

### "func_brush with solids and clip brush contents ... not well supported" (Hide and run, 2026-12-27) **[confirmed]**
One func_brush has a clip and a solid brush together. Make two with the same name, the script then moves both.

### Something thin is invisible or flickers in front of a wall
- Check what else is there: a lightmapped copy, decals, a second brush. Paint in Undertale was 0.1 units in front of the canvas, but a copy of the canvas was 0.2 in front.

### An item can not be picked up (Undertale, 2026-12-25)
- It lies inside a solid brush. CS:GO allowed that, CS2 does not. Make the brush not solid, or let the script bring the item when the brush is touched.

### A jump of the original can not be made any more (Arcade, 2026-12-25) **[confirmed]**
- Measured with bots: a perfect crouch jump in CS2 gets about 65 units up. A ledge 64 higher is possible in theory and impossible for people. Make steps of 32, and invisible edges where the player has to walk on something thin. A test must really jump, not start at the top.

### Player moved by the script gets stuck at steps
- After `Teleport({velocity})` on the ground he counts as in the air for a tick and can not climb steps. When he hardly moved, stop pushing for 0.2 s.

## Materials
- **A new material or texture stays missing or old after a map build:** the map build does not compile it when the Workshop Tools are closed. Run `resourcecompiler -nop4 -f -i FILE.vmat` in the same script that writes it. A bare `.tga` needs a `.vtex` or `.vmat` next to it.
- **Sheet with all pictures on one brush** (`.mks` animation): one picture per `func_brush`, or one model with a skin per frame.
- **Mirror-like ceilings and floors:** the importer writes roughness textures of about 12/255 for materials that had no reflections. Replace with a constant, e.g. `"TextureLayer1Roughness" "[0.700000 0.700000 0.700000 1.000000]"` (models: `"TextureRoughness"`). Search all `.vmat` for low roughness before the first lighting build. **[confirmed]**
- **Broken glass or water:** use CS2 materials: `materials/ar_baggage/baggage_glass_clear_01.vmat`, `materials/liquids/nuke_water.vmat`. Entity `func_water_analog` > `func_water`. **[confirmed]**
- Rename an imported sky `.vmat` that breaks, so CS2's own sky is used.

## Models
- **Props turned 90 degrees:** skinned CS:GO models import with the bind pose turned by -90 yaw. Animated props (`prop_door_rotating`, `prop_dynamic`) correct themselves, `prop_static` and `prop_physics` do not: add **+90 yaw** (mattresses, Kirby). Leave doors alone. **[confirmed]**
- **Prop is not solid:** hull names containing `-` or `.` break the physics file. Rename them in the `.dmx` and `.vmdl`. If hulls are lost, build one from the render mesh. **[confirmed]** (fountain, Kirby)
- `prop_ragdoll` toys: remove the joints, use one hull and `prop_physics_override` with a small mass.
- Models that fail to compile were fixed by: adding names to `BodyGroupChoice`, removing missing break pieces, fixing skin lists.
- **Breakable vent shows ERROR pieces:** point the break list to CS2 gibs, e.g. `models/de_cache_s2/newvent/newvent_gib_0N.vmdl`.
- `w_` weapon models have their origin 35 to 45 units away from the gun. Compute the centre from the mesh when placing them as display.
- **Ball too heavy:** mass 55 > 3 plus damping. **[confirmed]**

### Models with a weapon model are missing (Undertale, 2026-12-25)
- `prop_dynamic` with a model that has prop data (all `weapons/models/...`) removes itself when the map loads. The build says nothing. Use `prop_dynamic_override` (its description in `base.fgd` says so). The `!check` command of the map script finds missing pieces.

### Loose part next to a weapon model (Undertale, 2026-12-25, not yet seen in game)
- The revolver has its speed loader as an own bone. A prop without a pose shows it floating. Fix: `use_animgraph 0`, `StartingAnim` and `IdleAnim` = `dropped`.

### Prop turned by 90 or 180 degrees: read it, do not guess
- `tools/model_pose.py` reads the idle pose and the bind pose. CS:GO always played the first animation, CS2 shows the bind pose. Arcade: cabinets and gallery buttons +90 yaw, the car +180.
- Models that do not compile because of unnamed `BodyGroupChoice` entries: name them `part_N`.

### A model or sound is missing or may not be used
- Make it with a script: `.obj` + `.vmdl`, `.wav` from numbers. `10-own-assets-and-games.md`.

### Gold and other metal look flat, black or have the wrong color
- Metal only shows its reflection. Run `buildcubemaps` after the build with light, and check that the pictures are in the map (`python tools/cubemaps.py MAP.vpk`).

## Doors and movement
- **A rolling door traps the player:** `func_door` reverses when it touches someone, forever. The script pushes the player out before contact (`updateGates` in `jail_electric.js`).
- Hinged doors take sounds from `soundmoveoverride`, `soundopenoverride`, `soundcloseoverride`. **There are several door models that look alike:** find the exact one by position before changing "the white door".

### trigger_push feels too weak
- CS:GO adds the push to the player's own speed (running 250 + push 650 = 900). Do not just raise the speed to the push value.

## Builds, crashes, tests
### The radar is empty
- It needs `resource/overviews/MAP.txt` with `"autogenerated_tga" "1"`, `pos_x`, `pos_y` and `scale`, and `panorama/images/overheadmaps/MAP_radar_tga.vtex_c` (1024 x 1024). CS:GO maps often carry both the numbers and the picture in their `resource/overviews`. The compiler takes no bare `.tga`: write a `MAP_radar_tga.vtex` next to it. Example: `projects/arcade/make_radar.py`. No map build needed. No picture in the original, or rooms above each other: `projects/undertale/make_radar.py` of commit 55ab2c4 draws one from the walls, with a second picture for the lower floor (`MAP_lower_radar_tga` and `verticalsections`). First look in the packed files (`pak.zip`) for `resource/overviews`.

### Everything outside the sun is black in a test build
- Normal without baked light, but nobody can judge a map like that. For a play test give João a build with quick light (512, quality 0: about 3 minutes), not `-nolightmaps`.

### Game crashes right after the map loads
Seen on Arcade: an imported `env_beam` made `server.dll` call itself forever. Remove every class that `tools/check_io.py` marks as excluded **before the first load**. The crash file is `CS2\game\bin\win64\cs2_*_crash.mdmp`; read it with `python -I projects/arcade/dump.py FILE`.

### Light build fails at the end: "direct_light_shadows.exr failed", "Light mapper didn't return valid triangles" (Undertale, 2026-12-25)
It happened when CS2 with the tools was opened on the same addon during the build. Probably both used the folder `_vrad3` (not proven). The last good .vpk stays. Build with the tools closed, or only from Hammer.

### bot_add does nothing (Arcade, 2026-12-25)
- The map has no navigation mesh. See "Nav = bots" in `5-lighting-and-builds.md`. Check: `python tools/vpk.py ls MAP.vpk nav`, a file under 1 KB is empty.

### Test a map script in the real engine without the game window (Arcade, 2026-12-25)
- `cs2.exe -dedicated` can load our maps if it is started from a stand-in game folder (`python projects/arcade/vis_game.py srvgame`) and the map is written as `+map maps/NAME` (just `NAME` says "invalid map name").
- `projects/arcade/tests/engine_test.sh TEST.js` adds a test to the end of the map script in an own addon (`arcade_enginetest`) and prints the lines with `ETEST`. With a nav mesh, bots can carry the weapons. It proves positions, damage and speed, not how something looks.

### Vis "hangs" after "Outside detection" (Arcade, 2026-12-24/25) **[confirmed]**
- It needs memory, not time: 37 GB. Recipe that made it 5.5 minutes and 5.6 GB: "Vis for a map with big rooms or tall shafts" in `5-lighting-and-builds.md`.

### Player stuck in a camera (Undertale, 2026-12-26)
- Most likely the script was reloaded while the camera was on, so it forgot the camera. At once: load the map again. For good: `freePawn` in `4-scripting.md`.

### Walls that disappear when you turn (visibility)
- Vis cells too big for walls that do not block well. Undertale with 32 unit cells and its detailed walls hid 0.2 to 0.5% of the sight lines, with the simple shell nearly none. Check before João does: `tools/vis_check.mjs` and `tools/vis_eyes.mjs` (from where players stand).
- Vis stops or the PC gets slow: CS2 is still open. It needs 5 GB for itself.

### The new map file is much smaller than the last one
- Normal: the reflections are missing until `buildcubemaps` (Undertale 38 and 100 MB, the picture alone is 65 MB). Compare the lists of both files with `tools/vpk.py ls` before believing that.

### The nav file is empty, "no walkable seeds present"
- Add `point_nav_walkable` on the floor of every separate area. Building takes about 20 minutes. For test builds copy the old one: `python tools/vpk.py add NEW.vpk OLD.vpk .nav`.

### A console command or test of mine changed João's settings
- Starting CS2 with `-windowed -w 1280 -h 720` wrote those values into his video settings. Never start his game with window options.

### Harmless messages
`scripts/detail_prop_types.vdata_c` not found: CS2 does not ship it.

- **Tests over the console (`cs2_console.py`) that lie (2027-01-01):** `noclip 0` and `god` are switches, they can also switch ON. `setpos_exact` switches noclip ON when the spot is partly inside something solid. A test that is cut off in the middle can leave E pressed: then no E works any more until `-use` is sent once more. Answers come late: read the newest line. `off()` in `projects/jb_hotel_cs2/try_in_game.py` checks by falling and by getting hurt.

## Mistakes made here, do not repeat
- A `//` comment in the middle of a long line of a script switched off the rest of the line. No error, the scene just never started. Use `/* */`, and test that each scene really happens.
- Ignored a warning of my own tool: `check_io.py` had listed `env_beam`, the map was built with it and crashed.
- Tested a secret by putting the bot on the last step, and tested buttons by calling their inputs. Both passed, both were broken for a player.
- Explained buttons that stayed orange with "the round start puts brushes back". The compiled model showed the real cause (material listed twice).
- A chain of scripts went on after an error, because `| cut` hid the exit code. The build started with half of the changes. Now `set -o pipefail`.
- Saved a surf record made by a test bot in João's records. Test scripts must not write save data (`engine_test.sh` removes it now).
- Said a sound never existed in the original. It did: engine defaults do not appear in the map file.
- Explained the black knife as "a reflection from another room". In fact no reflections had been baked. **Check the compiled .vpk before explaining.**
- Fixed the wrong door model because the photo was matched by looks, not by position.
- Used a CS:GO input name (`TurnOn`) on a CS2 light. Read the fgd.
- Chained "move files" and "delete the old folder" in one command. The move failed, the delete ran anyway. Only git saved the files. Delete in an own step, after looking at the result.
- Corrected the lamps twice from the same build, which counts double. `fit_lamps.py` refuses that now.
- Judged light with a grid that was too coarse, and made good lamps wrong. **Check the measuring tool on places you know before you trust it.**
- Installed a new script while João was in the paint camera. It stayed on.
- Drew a minimap and new sign plates without looking for the original first. Both were "too ugly", and the real minimap was packed in the .bsp.
- Gave up on vis after three tests without the shell, although Arcade's notes already had the recipe. Read the notes of the other map first.
- Improved the armory with frames and names. João wanted the old one. Ask before changing the look of something he remembers.
