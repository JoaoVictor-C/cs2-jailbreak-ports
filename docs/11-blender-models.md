# Own models with Blender, made by scripts

Written 2026-12-27 for our own map (`projects/sky_islands/games/models/`). Read before making or changing a model.
Marks: **[measured]** = tried on this PC with Blender 5.3.1 and the CS2 tools. **[read]** = from the web, not tried here. The Valve wiki and docs.blender.org refuse automatic reading, so only search summaries of them were seen. Blender itself lists its exact settings, and `resourceinfo.exe` shows what CS2 made of a file. Both are better than any guide.

## One command
```
bash projects/sky_islands/games/models/build_models.sh            all models: materials, Blender, checks, compile, contact sheet
bash projects/sky_islands/games/models/build_models.sh telescope  one model, or one group
bash projects/sky_islands/games/build.sh showroom                 all models in one map: map_workshop jail_sky_games showroom
```
Needs Blender 5 (`winget install BlenderFoundation.Blender`). A Blender window that is open does not matter.

## The way of a model
`set_*.py` (shapes) > `kit.py` (one mesh, checks) > `.obj` and `.vmdl` > `resourcecompiler` > `check_models.py` (does the compiled file have the same size, direction and collision?) > `g.model("name", (x, y, z), yaw)` in a `build_GAME.py`.

## Scale and direction **[measured]**
A box of 10 x 20 x 40 went through every setting, then its size was read from the compiled file:
| Export | What CS2 has |
|---|---|
| FBX, default | 100 times too big, turned by 90 degrees |
| FBX, forward X up Z, or "raw" units | the same |
| FBX with `FBX_SCALE_UNITS`, or `FBX_SCALE_ALL` and baked transform | right size, still turned by 90 degrees, warnings about materials |
| OBJ, default | right size, turned by 90 degrees |
| **OBJ, `forward_axis="X"`, `up_axis="Y"`** | **exactly the same as in Blender** |

- So: OBJ, 1 Blender unit = 1 CS2 unit, `import_scale = 1.0`. A player is 72 high and 32 wide.
- **+x is the front of every model**, z = 0 is the floor, the origin is where it stands or turns. In the map the front looks to `yaw`.
- FBX would only be needed for bones and animation.

## Rules for the shapes
- **`bmesh`, not `bpy.ops`.** The operators depend on what is selected and active, that breaks in scripts without a window. Free every bmesh. Only the export and the render use operators.
- `--factory-startup` (no add-ons or settings of the user) and `--python-exit-code 7` (otherwise Blender ends with 0 although the script crashed) **[measured]**.
- Every part is one closed body. `finish` stops when a part is open or flat, and turns parts around that are inside out (a hole in the game).
- A mirrored copy turns its faces around. `finish` handles it.
- **Normals:** `Auto Smooth` does not exist any more in Blender 5. Mark sharp edges by angle, all faces smooth, then the modifier Weighted Normal with `keep_sharp`. **Apply the modifiers before the export, and make triangles last**: triangles before that break the normals **[read: Blender bugs 61942, 100334, 64743]**.
- Small bevels (.4 to 1.5) make the difference between "block" and "object": the edge catches the light.
- Soft things (clouds): melt balls with the Remesh modifier, then Smooth and Decimate. Balls stuck into each other have hidden faces and hard creases.

## Materials
- Five for ALL models: marble, gold, paint, glow, glass. Paint and glow share one picture with 64 color fields (`colors.py`), each a soft gradient. One picture for hundreds of things = small download and few draw calls.
- In the `.obj` stands `usemtl m_gold`, the `.vmdl` maps `m_gold.vmat` to the real file. No `.mtl` file is needed.
- Gold is painted, not real metal: metal is black until `buildcubemaps` has run.

## Collision **[measured]**
- `PhysicsHullFile` with `import_mode = "HullPerElement"`: one extra `.obj` with several closed convex bodies, every body becomes one hull. Also possible: `HullPerMesh`, `SingleHull`.
- Collision is made by hand from boxes and simple cylinders (`hull_box`, `hull_cyl`), never from the picture. `PhysicsMeshFile` (exact mesh) only works for things that never move **[read]**.
- Small things near feet get none: players would get stuck. Nothing solid may stand in a way that a simulator has checked.
- A model without collision needs `solid 0` on the entity, `g.model` does that alone.

## Triangles, LODs, light
- Budget 2500 per model, the script stops above it. Valve gives no number that could be found.
- No LODs: an explicit LOD does not merge with other props and takes more lightmap (text in `base.fgd`). Our models are light enough.
- `g.model` uses light probes and `baketoworld` like the plants: no lightmap, still merged. The place needs a probe volume.

## Harmless messages
`Duplicate Bone ... Renamed` (comes with every .obj that has several materials) and `Unable to read mtl file`.

## Traps that cost time
- `resourcecompiler` needs its own path written as `C:/...`. With `/c/...` from Git Bash it says "unable to load gameinfo.gi".
- A collision object that is not hidden covers the model in the preview.
- The shader of the preview is not the one of the game. Colors are only judged in the game.
- **Open Workshop Tools lock new files.** They compile a file in the addon the moment it appears. Writing the same file twice then ends in `PermissionError`. `make.py` exports to a temporary folder and writes once (`put`), and only when something changed.
- **Pictures from the game can lie.** For some seconds after the map starts the game lays a grey filter over the view: gold looked pale and night blue black. Take the pictures again later, before you change a material. The paint has some light of its own (`TextureSelfIllumMask`, .42) so that the shadow side keeps its color.
- **Curves that should meet must share their points.** The first harp had neck, body and strings as three separate guesses, and it looked broken. Now `curve()` makes both lines, and the strings read their ends from them.
- **Spawns must follow the size of the floor.** The first showroom had one model, so a small floor, and fixed spawns: most of them were in the air. `build_showroom.py` now lays them out from the floor and stops when one is outside.
- `| tail` behind a build hides its error code. Use `set -o pipefail`, or read `result`.
- **All pictures the same?** The game does not draw while another window is in front (someone uses the PC), or the player has not joined a team yet.

- **Two parts that end on the same plane flicker** (z-fighting): the gold cuff and the arm of the first angel had their ends at the same place, the game could not decide which to draw. João saw it at once, no preview shows it. `flicker()` in `kit.py` now looks for it in every model and stops the build with the place. Cure: let one part end a little earlier (`k.cuff` is a hollow ring for ends of sleeves).

## Artist-made furniture, metal, real photos (hotel, 2027-01-01)
- Before modeling: Valve's own models (`projects/jb_hotel_cs2/design/valve_models.py WORD`) and Poly Haven (`design/library.py`, CC0) have most furniture. Model only what makes the map ours. All rules: `projects/jb_hotel_cs2/design/DESIGN.md`.
- Metal: `csgo_complex.vfx`. With `csgo_lightmappedgeneric` and metalness the brass was black in the game.
- Real photos, recolored, beat every pattern painted by a formula. Pictures must be a power of 2.

## Things that move
`g.turning(name, model, pos, axis, speed)` in `games/common.py`: a `func_rotating` with an invisible cube, the model hangs on it with `parentname`. It turns smoothly without the script (seen in CS2 with the star sphere). Never solid. A model that turns has its origin in its middle, group `part`. A leaning wheel: build it around the x axis, `axis="x"`, and lean it with pitch and yaw, then it turns around its own middle line (`g.seraph`).

## Feathers and wings
`k.feather` (fine = 0 hidden parts, 1 in wings, 2 for a close look) and `k.wing`. Change them there and every wing of the map gets better.

## Taste (João, 2026-12-28)
- **Do not overload.** Deathrace had an hourglass, notes, stopwatch, metronomes, gramophones, wings and many palms at once: "just too much things". One big showpiece and 2 to 4 small pieces per game, with empty space between them. When something new comes in, something old goes out.
- **Not too many wings and feathers.** Feathers on the serpent were "ugly", it got a cobra hood of skin. Every game has its own language of shapes: crystal, clockwork, masks, water.
- A snake that bites its tail must really bite it: look at the place where two ends meet from close.
- Plants of `scenery.py` are placed by chance: they grew through the gramophone. Keep a free circle around a model.
- Give new clouds and decoration their own `random.Random`, or every old cloud of the map moves.
