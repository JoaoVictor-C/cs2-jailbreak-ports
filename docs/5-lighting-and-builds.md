# Lighting, reflections, builds, publishing

## How CS2 light works, in five lines
- **Walls and floors** use the lightmap: exact, baked in the build.
- **Everything that moves** (hands, guns, players, doors, every entity) uses **light probes**: a 3D grid of points in an `env_combined_light_probe_volume`.
- **Metal** shows a **reflection picture**. It is made by `buildcubemaps` or "Build cubemaps on load", again after **every** build.
- **Exposure** then makes the whole picture brighter or darker (`post_processing_volume`).
- So "walls fine, guns wrong" is never the lamp. It is the probes or the reflection picture.

## The short way: paint the light of the original (Arcade, 2026-12-26) **[confirmed]**
The old .bsp still holds its finished light for every wall. Nothing that lamps do comes as close as that light itself.
1. Make **one** build with light, 2048, quality 1. Lamps only have to be roughly right.
2. `python tools/paint_light.py ORIGINAL.bsp ADDON MAP.vpk OUT.vpk` (17 seconds). It changes only the lightmap inside the .vpk.
3. Compare pictures of original, build and painted: `projects/arcade/light_compare.py` is the example (fixed cameras, only light, no textures). Then look at the darkest and the brightest places.
4. Install, `buildcubemaps`, João looks.

Result on Arcade: 83% of the wall pixels got the original light, bright circles from lamps went from 289 to 2.

What to know:
- **It needs the `_vrad3` folder of exactly this build.** Paint before the next light build starts, and again after every new one. A build from Hammer throws it away.
- **It is for walls and floors only.** Players, guns, doors, signs and everything else that is an entity still take light from the light boxes, so lamps and boxes are still needed. Keep lamps at least 76 units from walls.
- **Sun:** CS2 stores the sun apart. The command alone does not know the sun and would count it twice. For a map with sun write a small script like `projects/arcade/paint_arcade.py`: it gives the direction of the sun, and those places (5% on Arcade) keep the light of the build.
- Walls must stand where they stood in the original. New walls keep the light of the build.
- Light above "white" is reduced (`WHITE`), because the old screen cut it off.
- The reflections must be made **after** painting.
- Not tried on a hand made map yet, but it needs nothing from the importer.

The next two sections are for the lamps, which now only light players and parts. They do not need the many rounds they took before.

## Light as in the original (hand conversion, Undertale 2026-12-25)
Light was the part that needed the most rounds. In this order it should take fewer:
1. **Exposure first.** `minexposure` 0.8, `maxexposure` **1.0**. The original had no HDR light and never changed its exposure. Higher values make red rooms glare, because the game hardly counts red. Without the file `basic_linear_post.vpost` in the addon the screen turns pink.
2. **Lumens per unit of the old `_light` brightness**, measured against the original. `light_omni2` falls with the square of the distance:

   | Old lamp | Factor |
   |---|---|
   | normal (`_quadratic_attn` 1) | **3.2** |
   | very weak ones (5 and less) | 2.0 |
   | `_quadratic_attn` 0 (falls slowly) | 28 |
   | `_constant_attn` set (does not fall) | 42 |

   A factor of 14, as after the importer, was 4.4 times too bright here.
3. **Lamps at least 44 units away from walls** (`rooms.off_wall`), or they burn a spot. Lamps that hung low over a floor go higher and get weaker.
4. **Light volumes from the rooms themselves** (`rooms.rooms`: 32 for Undertale), `flood_fill` 0. Distance of the points (`rooms.voxel`): 24 in narrow passages, 48 in rooms with low lamps, 64 to 96 only in big halls. Too coarse = no point between lamp and floor, or all points inside walls (broken numbers).
5. **One reflection box per room** (`rooms.reflections`: 93 for Undertale). 240 were too many.
6. Signs and other thin entities on walls get a lightmapped copy, surf ramps too (`7-surf-and-movement.md`).
7. **Compare with the original instead of guessing.** The .bsp still holds its finished light:
   `python tools/original_light.py ORIGINAL.bsp ADDON MAP` prints how bright each room is (ratio 1 = same). First check a few places you know.
8. **Correct every lamp from that** (`projects/undertale/fit_lamps.py` writes `lamps.json`). Once per build. Limits on the correction are needed, or a wrongly measured lamp explodes. Quick build (`fast`, 1 minute of light) > correct > final build (`fine`, 5.5 minutes).
9. Then João looks. **Same as the original is not always what he wants:** deep surf rooms are 1.4 times brighter on purpose.

Undertale ended at match 0.90, middle ratio 1.05, half of all places between 0.93 and 1.35 (accepted by João).

How his reports translate: "too bright near a lamp" = lamp close to a surface | "everything pink" = missing file | "hands in the wrong color" = probes | "guns pink" = reflections | "a hard dark shape" = something hidden sticks out of the light copy | "black smudges" = fast quality.

## Better: calculate every lamp (Arcade 2026-12-25)
First count how the old lamps fade: `_quadratic_attn` 1 = like CS2, the table above works. `_linear_attn` 1 = slower than any CS2 lamp: one factor makes rooms too bright near lamps and too dark far away.
- `tools/fit_light.py`: rays from 52,000 places to all lamps and to possible fill lamps, light that bounces, then the best strengths against the light in the .bsp. About 45 s to trace, 45 s to solve. Example: `projects/arcade/fit_arcade.py`.
- Measured rule: light on a wall = 5.6 x lumens x cos / distance^2, walls give back 40%.
- `tools/baked_light.py` reads the exact wall light of a build. `original_light.py` goes through the light points and is rougher.
- After that calculation the averages were good (0.87) and João still saw circles everywhere. This is why painting came.
- Fill lamps: check the true distance to the nearest wall. Rays from a lamp that stands on a wall do not see that wall.
- Do not judge light on a 512 build: its pixels were 43 units wide on Arcade, that alone makes smudges. 2048 / quality 1 took 14 minutes of light.

## After Valve's importer: fix these before the first lighting build
1. **Exposure.** The importer wrote `post_processing_volume` with `maxexposure` 3: dark rooms get brightened three times and everything seen through a doorway is pure white. Set `minexposure` 0.7 and `maxexposure` about **1.1** first, then tune lamps. With a high limit, changing lamps hardly shows. **[confirmed]**
2. **Lamp strength.** Imported `light_omni2` had unusable brightness. With exposure at 1.1, start with **lumens = 14 x the old `_light` brightness**. Jail cells ended at about 10 x and 400 to 520 lumens. (Estimate tuned by eye on Electric Revamp. Measured on Undertale: about 3.2, see above.)
3. **Lamps near walls** burn white circles. Keep `lumens / distance^2` below about 0.25: `python tools/light_report.py`. Move the light away from the wall or lower it.
4. **Map-wide probe volume.** The importer placed `env_combined_light_probe_volume` (level -2) with world coordinates in boxes that are **relative to the origin**, so half the map had no light data. Symptoms: black knife, sunlight and player shadows on indoor doors. Subtract the origin from `box_mins` / `box_maxs`.
5. **One volume per room** (`add_probe_volume`, voxel 24 small rooms, 48 large, `indoor_outdoor_level` 1, yards 0). The position is also the reflection camera: keep it in open air. Boxes may reach a few units into the walls so doors are included.
   Look for gaps: the importer copies the `env_cubemap` boxes, and on Arcade 47% of the walls had none. A dark square with straight edges on a carpet = the gap between two boxes. `projects/arcade/make_light_boxes.py` fills them. **[confirmed]**
   **Shadows of hidden things:** the importer sets `lightmapstatic` 1 on every `func_brush`. Anything that can disappear must be 0, or its shadow stays. `projects/arcade/shadow_owner.py` says which entity shades a view. **[confirmed]**
   **Parts that switch or move** get a small box of their own around the whole group, points 24 to 32 apart, level 1 (`make_piece_boxes.py`). `flood_fill` 0 everywhere.

## Lights that switch in game
`light_barn` with `directlight` 3 (dynamic), `castshadows` 0, `bouncelight` 0, `clientSideEntity` 0, `enabled` 0, then inputs `Enable` / `Disable`. The disco drives 42 of them this way. **[confirmed]**

## Build presets (F9)
| Situation | Settings |
|---|---|
| testing logic | **Only Entities** if just entities changed. Keeps baked light and reflections |
| testing light | Generate Lightmaps, Quality Standard, Resolution 2048, Noise Removal, **Build cubemaps on load**, visibility off |
| final | **Final** preset + vis + nav + cubemaps, resolution 2048 or more |

Arcade was built from the command line only, because Hammer's vis does not finish there. Times on joao-victor (RTX 4050 laptop):

| Build | Contains | Time |
|---|---|---|
| `build_all.sh F quick` | no light, for logic | 90 s, with checks about 6 minutes |
| `build_all.sh F light` | light 2048, painted. **For play tests** | 25 minutes |
| `build_all.sh F full` | light 2048, vis, new nav, painted. **Only the final build** | 51 minutes |
| 4096 / quality 2 with vis, nav | was not better to look at, once hung the graphics card | 65 to 90 minutes |

Undertale on felipe (RTX 3060): `build_all.sh N fine` 7 minutes with checks, `build_final.sh N` (light 4096 / quality 1 and vis) 14.5 minutes. Why so much faster than Arcade: a smaller and simpler map, no paint step, no new nav.

- Fast quality at 1024 leaves **black smudges** on dark walls. That is noise, not a map error.
- **Black knife indoors = reflections were not baked.** Check: `python tools/vpk.py ls MAP.vpk cubemap` must list `env_cubemap_array`. Fix: "Build cubemaps on load", or `buildcubemaps` in the console.
- GPU baking needs ray tracing support (the RTX 3060 works).

### Build from the command line (works, 2026-12-24)
Hammer's window can tick **Build vis** and **Build nav** again when Build is clicked, and vis takes very long on Arcade (stuck after "Outside detection"). Claude can build without them. Arcade: 2m39s, 1348 compiled, 0 failed. Same command as Hammer's, minus `-vis -nav`:
```
resourcecompiler.exe -threads 5 -fshallow -maxtextureres 256 -quiet -unbufferedio -i "CS2/content/csgo_addons/ADDON/maps/MAP.vmap" -noassert -world -skipauxfiles -nolightmaps -phys -retail -nop4 -outroot "C:\Joao\arcade_import\build\game"
```
- Then copy `MAP.vpk` from the outroot to `game/csgo_addons/ADDON/maps`. The map must not be loaded in the game during the copy.
- No light, no vis, no nav, no cubemaps: only for testing logic.
- **Light bake from the command line works (2026-12-24):** replace `-nolightmaps` with `-bakelighting -lightmapMaxResolution N -lightmapVRadQuality 0|1|2`. Arcade on the RTX 4050 laptop: 512 / quality 0 = 2.5 minutes, 4096 / quality 2 = 40 minutes. Close CS2 first. Script: `projects/arcade/bake_vis.sh FOLDER RESOLUTION QUALITY THREADS`, with `NOVIS=1` or `NAV=1` before it.
- **Measure before the slow bake:** the raw light is left in `game/csgo_addons/ADDON/_vrad3/*.exr`. `python projects/arcade/bake_report.py FOLDER` prints the brightness per light volume. Arcade: middle room 0.57, a few tunnels under 0.1, brightest 2.3.
- **Vis stuck after "Outside detection" = watch the memory in Task Manager.** On Arcade it was not slow, it needed 37 GB. Test vis alone, without light, and with a memory limit (`projects/arcade/vis_test.py`). `visibility_hint` with a fine type (10, 2) on a big box makes it worse. What solved it: a simple `visblocker` shell instead of the detailed walls, and `BaseVoxelSize 32` in an own copy of gameinfo.gi (`-game`). Recipe below.
- Not tried: `-entities -gridnav`.
- **Nav = bots.** Without a navigation mesh no bot can join, and the game does not say why. `-nav` alone is not enough: the log then says `NAVGEN: Skipped... no walkable seeds present`. Put at least one `point_nav_walkable` on the floor of every separate area (spawns, main rooms).

### Vis for a map with big rooms or tall shafts (Arcade) **[works]**
From "never finishes, 37 GB" to 5.5 minutes and 5.6 GB. Both parts are needed:
1. **A simple shell.** `node tools/bsp_solid_boxes.mjs MAP.bsp OUT.json` finds boxes that lie completely in solid space of the original and keeps only a closed shell. They go into the map as `materials/tools/visblocker.vmat`, and all other world meshes get `visexclude` on (`python tools/vis_shell.py IN.vmap BOXES.json OUT.vmap 32`, only once per map). The grid fits itself to the map.
2. **Bigger cells.** `BaseVoxelSize "32"` instead of 8 in gameinfo.gi. Never change Valve's file: `python tools/vis_game.py FOLDER 32` makes a stand-in game folder with links and an own copy (Arcade has an older one of its own), and the build gets `-game` and an input path inside it. **Remove that folder only with `python tools/vis_game.py remove FOLDER`**, a normal delete can walk through the links into the real game.

Then check: `node tools/vis_check.mjs MAP.bsp MAP.vpk 3000` (Arcade: 0 of 125,000 sight lines wrongly hidden, 7.7% of the map drawn on average). `tools/vis_eyes.mjs` is stricter and looks from where players stand. Made again when walls move. Did not help: `visibility_hint`, ignoring entities, filling all solid space.
Try vis alone and early, with a memory limit (`projects/arcade/vis_test.py`), not on the evening of the final build. Undertale: the same recipe worked at the first try (`tools/vis_shell.py`, `projects/undertale/build_final.sh`). 32 unit cells **without** a shell hid 0.2 to 0.5% of the wide sight lines, with it nearly nothing. CS2 must be closed: vis needs 5 GB.

### Small test maps: `BUILD_MAP.bat` (works, PC felipe, 2026-12-24)
`templates\BUILD_MAP.bat ADDON MAP [good|fine|nolight]`. `fine` = 4096 and quality 1, for shadows without stairs (Undertale 5.5 minutes, `good` 2m40s). `good` = 2048 and quality 1, for fewer black smudges. Any other word, e.g. `fast`, = quick light for measuring. Tested on `jail_ramp_test` (2026-12-24): 9 s without lighting, 18 s with fast lighting. It leaves out visibility, nav and cubemaps. Undertale was built this way until build 18, the published build 19 with `build_final.sh`. "Only Entities" was not tried.
A map that is loaded in the game is locked: build it under a new name or close the map. Other flags seen inside `hammer.dll`: `-vis -nav -gridnav`, `-lightmapVRadQuality 0|1|2`.
A map script is **not** inside the map .vpk: it compiles to its own file `maps/scripts/NAME.vjs_c`.

## Screenshots
`sv_cheats 1; cl_drawhud 0; r_drawviewmodel 0`. The console still opens with the HUD hidden.

## Size and frame rate of a map (2026-12-27)
**The upload packs the whole addon folder**, not the map. Colors was 270 MB on the Workshop because `jail_sky_games` holds all games, the song of the climb and borrowed plants. The map itself needs 21 MB.
- `python tools/pack_game.py MAP` makes a clean addon `jail_sky_MAP` with only the files this map uses. It stops when files of other authors are in it, and says when the reflections are missing. Order: build, `buildcubemaps`, pack, upload **the packed addon**.
- `python tools/map_needs.py ADDON MAP ...` lists what a map uses and what is biggest. It follows the references in the compiled files. Sounds: all events of a group count (`Climb.` ...), because scripts put names together.
- **Songs:** a wav stays a wav (23 MB for 2 minutes), an mp3 stays an mp3 (3 MB). `song_mp3(WAV, "GAME")` in `games/common.py` converts with the encoder of Windows (`tools/to_mp3.ps1`). The `encoding.txt` way of Valve does not work here: it needs `lame_enc.dll`, which CS2 does not have. **An mp3 does not loop**, also not with loop times in `encoding.txt` (six forms tried, `m_nLoopStart` stays -1): the script starts it again. Loops that must fit on the beat stay wav.
- **Models and textures of CS2 cost nothing**, copied ones cost everything. Look in `pak01_dir.vpk` with `tools/vpk.py ls` before taking something from another map.
- **"Too many charts for the lightmap" (Hotel Miragem, 2027-01-02):** the build stops when the lightmap gets more small pieces than it has room for (1.72 million pieces at 2048). Cause: 6.9 million triangles of trees and detailed furniture that asked for baked light. Light from the probes for all plants and for every model with many triangles and less than about 170 units size: 2.2 million. `projects/jb_miragem/look/count_light.py` counts per area and model. Probe volumes must reach that far too, one huge one (768 cells) for the trees on the hills. **[confirmed]**
- **Sharper light where people walk:** boxes with `materials/tools/toolslightmapres.vmat` (world mesh, physics `none`) around the rooms, without them the compiler prints "No lightmap resolution volumes set". Valve's map template has one. **[the warning is confirmed, the difference to the eye not yet measured]**
- **Plants near players:** `g.prop(..., probed=True)` = `bakelighting` 0 and `baketoworld` 1. They stay merged into one piece, but no longer fill the lightmap and `lightmap_query_data.kv3` (one entry per corner of every plant). They need a probe volume around them.
- **Far islands:** flat palms (`palm_tree_card_01`, 4 KB) look the same from there as trees of 150 KB.
- **Measure:** `python tools/fps.py ADDON MAP VIEWS.txt`. The fps are capped by the screen (180 on felipe), so read `gpu` and `cpu`, the work per frame. The game must be in front.
- `cl_ticktiming print summary` gives the time of the server ("sim"). In Colors 100 crates, 14 bots, the script and the floor together were 0.5 ms, an empty map has about 4.3 with the tools open. So look at the numbers before making a script "faster".

## Publishing (own maps, or with the author's permission)
0. Before the build: João says the map is done, the author agreed, `DEBUG` is off in the script (test commands), the tests know that. Music and pictures of others: tell João about the risk, he decides (he kept the songs in Arcade).
1. Back up the installed map. Final build, paint the light, checks, install. Delete old `.vpk` files in `game\csgo_addons\ADDON\maps`, or the wrong one may be uploaded.
   Then João runs `buildcubemaps` with the map loaded in the Workshop Tools, and loads the map again. **Every new or painted build needs it**, or metal is black. Check: `python tools/vpk.py ls MAP.vpk cubemap`; the file grows from about 35 to 170 MB.
2. Asset Browser > Tools > **Counter-Strike 2 Workshop Manager** > **New Submission**.
3. Choose the addon (a game of our own map: the packed one, `jail_sky_MAP`, never `jail_sky_games`), title, description, 16:9 preview image, game mode **Custom** for Jailbreak.
4. The tool has no "Unlisted": for a test with friends upload as Hidden, then set Unlisted on the Steam page of the map. Upload as **Hidden** (or **Friends-only**, João's choice for Undertale), subscribe, test that copy, then make it Public.
   Keep a copy of the `.vpk` after `buildcubemaps`: that is the published map, a new build does not give the same file. Updates: open the same item again.
5. Title, text and credits: write a `WORKSHOP.md` in the project (`projects/arcade/WORKSHOP.md`).

Without the Workshop, friends need the compiled addon files on their own PC. This was planned but **not tried yet**.

## Lessons of Arcade, play test 8
- **Metal has the colour of its room:** guns in a pink armory are pink. One `env_cubemap_box` with a high level and its picture taken at a grey place makes them neutral.
- **Rectangle on a door or sign:** the edge of a small light box cuts it. A part that takes light from a box must be whole inside one (`projects/arcade/box_edges.py`).
- **Surf ramps that switch next to ramps that do not:** two kinds of light, so always steps. An unlit material with one painted light picture for all of them (`projects/arcade/fix_playtest9.py`).
- **Bright shape with a hard curved edge in a place that should be dark:** look for a brush there with a missing (nodraw) face that can be seen from that place. The light builder sees the back of the other faces, throws the spot away and fills it from its neighbours. Give that face a real material. Found by comparing with the light of the original.
  Undertale does the same but keeps the ground texture and takes the light of every ramp from the original, brush entities included (`projects/undertale/ramp_light.py`): each face has its own part of a 4096 picture, 1 texel = 1 unit. The compiler halves it to 2048. DXT1 (its choice for a .png) shows color patches in dark parts: use a `.vtex` with `BC7`. The light is a function of place and direction only, so a joint can not show.
- **"GPU Hang" in the light step** (4096 on the RTX 4050 laptop, block 13 of 16): it starts again from block 1, up to 5 times. Stop it and use 2048.
- **A new material is not compiled by the map build** when the Workshop Tools are closed: run `resourcecompiler` on the `.vmat` first.
