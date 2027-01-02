# Own models, sounds, animations and screens, all made by scripts

Written 2026-12-26 after the board games (`projects/sky_islands/games/chess/`: chess, checkers, reversi, four in a row). Nothing was drawn by hand or downloaded, so there is no license problem and the whole look can be changed with one number. For a port this helps when a model or sound of the original is missing, may not be used, or never existed.

**State:** marks as in the other docs. **[built]** = compiles, passes the checks and works in the simulator. João has not played these games yet, so how smooth, bright and fast it is in CS2 is still open. Write the answers here after the play test.

## Models without Blender **[built]**
A text `.obj` plus a small `.vmdl` is enough. Copy `write_model` and `vmat` from `assets.py`.
- **`.obj` is read with y up:** write every point and normal as `y z x`.
- One `usemtl NAME` per material. In the `.vmdl` a `DefaultMaterialGroup` maps `NAME.vmat` to the real file.
- One mesh can be made in several colors: write the model again with another material map (`side` in `write_model`).
- Put the origin where the thing turns: the foot of a chess piece, the middle of a coin that flips, the knuckle of a finger. Then the script only needs `angles`.
- Shapes (`shapes.py`): `lathe` turns an outline around an axis (pieces, coins, rings), `net` makes soft shapes from a distance function (hand, horse), `block` and `box` for the rest, `sliced` cuts a model in two halves with a closed cut.
- Check that all faces look outwards before compiling: the normal of the face and the stored normal must agree. A wrong face is a hole in the game.
- The warning `Duplicate Bone ... Renamed` came with every one of these models and was only about names. Read other warnings.
- Models that only the script moves: `prop_dynamic`, `solid 0`, parked below the map, `StartDisabled 1`.

## Materials **[built]**
| Look | Shader and values |
|---|---|
| Stone, porcelain | `csgo_complex`, pictures for `TextureColor` and `TextureRoughness` |
| Gold veins in stone | the same plus `F_METALNESS_TEXTURE 1` and `TextureMetalness` (it ends up in the alpha of the color picture, that is right) |
| Plain metal | `g_flMetalness 1.000`, one color, roughness about 0.22 |
| Shines by itself | `csgo_unlitgeneric` |

- Metal has no color of its own, it shows the reflection. **After a build with light run `buildcubemaps`**, or gold looks wrong.
- Something the players must always see (the board) gets a thin unlit sheet over the polished stone. So it never gets too dark.
- Two sides that must be told apart need different **brightness against the background**, not only different colors. Black discs in front of a dark sky could not be seen, red ones could.

## Sounds from numbers **[built]**
`sounds.py` (numpy, writes `.wav`): stone on stone = a few tones that fade fast plus a very short hiss. Gong = the partials of a bell. Whoosh = filtered noise that swells. `resourcecompiler` takes the `.wav`.

## Animation by script: scenes **[built]**
The pattern of `anim.js`, useful for any machine, cutscene, door or boss:
- **An actor** is a name with place, turn, size and on/off. The code only changes the actor. Once per tick `flush` sends what is different. That keeps the traffic small.
- **`Move` every tick glides, `Teleport` jumps.** A thing that just appeared must be teleported, or it flies in from its parking place.
- **A scene is a generator** (`function*`): `yield` waits for the next tick, `yield* over(.4, t => ...)` runs a movement, `yield* wait(.2)` a pause. Scenes stand in a queue, small effects run beside them.
- **The rules never wait for the picture.** The move counts at once and the scene follows. If the players are faster, the scenes run faster.
- **Every scene can be cut off at any moment** (death, new round, take back). So write down where a thing really is, not only "up or down": the frame of Four in a row once stood still halfway because its variable already said "up". After a cut one function puts everything where the rules say (`setScene`, `setup`).
- Turns: calculate with axes (3 x 3) and make pitch, yaw, roll only at the end (`anglesOf`). Adding angles goes wrong as soon as two turns come together.
- A hand that grips: solve the finger angles in Python for each thickness and let the script blend between the poses. The script needs no heavy math.
- What makes it feel heavy: slow start, small rise before the hit, short shake, sound exactly at the contact, a ring of color on the floor.

## Play with the mouse on something in the world **[built]**
The script never learns where the mouse is. So lay **invisible buttons** over the picture:
1. Fix the camera of the player (`GetCustomCamera`, `CONTROLLED`).
2. In Python, calculate where each field is on the screen from the same camera numbers (`project` in `chess_ui.py`) and write the css from it. At the normal view a screen of 1080 lines has a focal length of 720 px.
3. Camera numbers exist **once** and go to the css and to the script. If they are written twice, they will differ one day.
4. Offer a flat 2D version too: it works in every window shape.
- Dragging is not possible. Click the piece, then the field.
- Keep the camera in front of chairs and pillars, and leave room for the hand or machine above the game. Both were wrong in the first picture.

## Screens: traps
- **Ids are unique in the whole layout**, also against the shared menu (`games/ui.py`). `mi0` was used twice and three pieces were missing. The simulator checks it now.
- Send only what changed (`say`, `css` in `core.js`). Bars and moves in css with `transition`: one message, the game does the rest.
- Texts that name a color or team must follow the game ("You have red").

## A computer that plays
- Rules and search in an own file without engine calls (`engine.js`, `tables.js`). Then Node tests it in seconds.
- The search is a generator too and does a small piece of work every tick, **on a copy** of the board. No long tick, and it can be stopped.
- Weak levels: little search plus a random mistake (`slip`). Test that they still take a win and stop a loss, and that a strong level beats a weak one.
- Test the rules with **known numbers of positions** (perft) for each depth. One wrong rule changes the number.

## Look and test without the game
| Tool | What it finds |
|---|---|
| `GAME.sim.mjs` with `fake.js` | rules, places, screens, every way out, thousands of random clicks. Compares every piece on the board with the rules |
| `python preview.py OUT page.html` | the real script, models and screen in a browser: composition, camera, colors, timing |
| headless Chrome with a list of steps | pictures of each moment side by side, before anybody has to play |

- **Random clicks found what planned tests did not**: scenes cut off in the middle. Run several seeds: `SEED=3 node ...`.
- The preview is not CS2: other light, no physics, no real frame rate. It sometimes shows one orange frame. The values of the script are right in that frame, the cause in the page was not found.
- To find such a thing: is it always at the same **game** time or the same **real** time? Then compare all values of the frame before and after.
- Parts of a test that do not need each other run side by side (`chess.sim.mjs` starts itself once per part): 160 checks in 10 seconds.

## Traps in the code
- Files are put together with `/*INCLUDE x*/` and have long lines. A `//` comment in the middle of a line switches off the rest of it, without an error. Use `/* */` there.
- An effect that starts another effect while the list of effects is being filtered loses it.
- `GAMES_OUT` sends the output to a test folder. Unset it before the real build.
- All games of our own map live in one addon, `jail_sky_games` (since 2027-01-01, fewer workspaces in CS2). An own addon per game (`common.ADDON`) could be built while CS2 is open with another one, but filled the list.

## Copy from here
| Need | Take it from `projects/sky_islands/games/chess/` |
|---|---|
| model and material writer | `assets.py` |
| shapes | `shapes.py` |
| sounds | `sounds.py` |
| actors, scenes, queue, hands | first half of `anim.js` |
| another game on the same table | `tables.js` (rules), `coins.js` (look) |
| world to screen, click areas | `project`, `areas` in `chess_ui.py` |
| stand-in for the engine, browser preview | `fake.js`, `preview.py`, `preview.html` |
| build with all checks, in parallel | `build.sh` |
