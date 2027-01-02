# Map scripts (cs_script)

A `point_script` entity named `jail_script` with `cs_script` = `maps/scripts/NAME.vjs`. Source is `content/.../maps/scripts/NAME.js`. Start from `templates/map_script.template.js`. Finished examples: `projects/electric_revamp/jail_electric.js` (small), `projects/arcade/jail_arcade.js` (every game new, best source for single parts), `projects/undertale/undertale.js` (runs the old logic).

Two styles: write each game new (Electric Revamp, Arcade), or run the original entity logic as data (Undertale, `6-hand-conversion.md`). How each game was made: `8-minigames.md`.

**Why a script:** most Jailbreak logic in CS:GO maps leans on entities CS2 no longer has. One tested script was more reliable than rebuilding entity chains.

## Button or trigger to script
Output `OnPressed` / `OnStartTouch` > target `jail_script` > input `RunScriptInput` > parameter `give_ak47`. In the script: `Instance.OnScriptInput("give_ak47", ({ activator }) => ...)`.

## Rules learned
- `SetNextThink` must be the **first line** of the loop, and events (`OnActivate`, `OnRoundStart`, `OnPlayerReset`, `OnPlayerJump`, `OnKnifeAttack`) call `wake()` too. Once, the loop did not start and E, trampoline and goal reset were all dead until the next round.
- Wrap each feature in `safely(...)`. Do the important thing first (reset the ball), extras after (sound, text).
- **Looking for key presses needs every tick** (`SetNextThink(GetGameTime())`). `WasInputJustPressed` is true in one tick only: a loop with 32 looks per second lost half of all E presses in the hotel (2027-01-01). A test must press for exactly one tick too.
- Use **one handler per event**. The docs do not say whether a second registration replaces the first.
- On `OnPlayerReset`, do the work inside `QueueAfterThinks`.
- A script saved while the game runs loads anew and forgets everybody: who was frozen or had an own camera stays so. Free players that no game knows, every tick (`guard` in `slither.js`).
- Turn the view of a player with `SetEyeAngles`. `Teleport` with a pitch in `angles` tilts his whole body, and it stays so (Slither, 2026-12-27).
- Entities created by the script disappear on a round restart: check `IsValid()` and create them again.
- `Teleport({ velocity })` for launches and shots. `Move({ velocity })` for small corrections every tick (ball curve): it keeps the client's smoothing.
- Saving the file reloads the script in the open map. Only things on `globalThis` survive (and what `OnScriptReload` hands over from `before` to `after`). Everything in `const` and `let` starts from zero, but **what the script did to players stays**: camera, no movement, alpha, speed. So `after` must free every player. João was stuck in the paint room most likely because of this.
- Stop music in `OnBeginRoundRestart`, before the round removes its entities.

## What surprised us in CS2 (Arcade)
| Thing | What to do |
|---|---|
| A weapon **loses its entity name** when somebody takes it | keep the weapon object in a `Map` on the first pickup (`weaponNames`) |
| Map outputs at round start never come (`OnMultiNewRound`) | the script does the round start, also a "cells open after 45 s" |
| Show / hide sent at the moment of the round start is sometimes lost | send all again after 1 and 3 s (`refreshSigns`) |
| `trigger_hurt` of CS:GO: half of the number per hit, every 0.5 s | "damage 120" is 60 per hit |
| Armor halves the damage of a script power | `OnModifyPlayerDamage`, or measure the health afterwards and correct it (`strike`) |
| The script can not read letter keys | buttons on the screen (`custom_hud_layout` + `SetInputCaptureEnabled` + `OnCustomHudClicked`), see `clicking` in Colors. **Not the chat:** João found that it does not work on servers (2026-12-26, Arcade and Undertale) |
| You do not see your own outline (`Glow`) | add the player color or a light under the feet |
| No debug shapes, no sprites | small models spawned from a `point_template` with `ForceSpawn`, then `SetModelScale`, `Teleport` and the input `Skin` (`piece`) |
| No beam (`env_beam` crashes) | pieces of 64 units laid from point to point (`updateBolts`), or one brush with all lasers |
| No speed setting for a player | set the whole speed every tick, see `7-surf-and-movement.md` |
| `trigger_gravity` takes only whole numbers | push in the air every tick |
| Water of the port can not be swum in | `swim`: W A S D along the view, 200 units per second |
| Saved records stay for ever, also wrong ones | a name with a version (`arcade surf 2`). Tests must never save |
| Negative size, NaN position | `Math.max(0, ...)` before a square root: one NaN made a model vanish |

**Camera of one player:** `pawn.GetCustomCamera()`, then `Teleport`, `SetMode(CustomCameraMode.CONTROLLED)`, `Move` every tick, and `DISABLED` at the end, also at death, new life, noclip, round start and script reload. Do not trust your own "camera is on" variable for that: ask `GetMode()` and `GetMoveType()` (`freePawn` in `undertale.js`), and repeat it for a few seconds. Used from above for agar.io and in front of the blackboard. `CONTROLLED_POSITION` leaves the aim to the mouse (Undertale's paint). In `CONTROLLED` the script sees no mouse at all, `GetEyeAngles` does not follow the hand (Slither, 2026-12-27): keys only.

**Things a game takes from a player** (knife, legs, view, movement) come back at **every** way out: winning, leaving, death, stop button, new round. Write one function for the way out and call it from all of them (`blobLeave`, `endDropper`).

**Hide the own legs** with alpha 254: other players still see him normally (Undertale). Alpha 0 or 25 for everybody is for "players without guns".

**No messages in the chat** (João, 2026-12-26): text for players goes on their own screen (`notice`). The chat is only for test commands when alone: `OnPlayerChat` did not work on servers (João, 2026-12-26). Arcade and Undertale still have games that need it.

**One `DEBUG` switch** turns all test commands and test messages off. The tests run with it on and once with it off (`NO_DEBUG=1`; a variable named `PUBLIC` already exists in Windows).

## Tell players how a game works (João's wishes, final form)
- Inspect (F) opens the card of the game you stand in. E, inspect or leaving closes it. It never opens by itself: cards that did were in the way.
- The first time in each game one line for 3 seconds: "F (inspect): how to play". A real message replaces it.
- Six short lines. The guard gets another card at the buttons. Texts are in the script, so no build is needed.
- A card belongs to a small area, not to a whole hall: the Dodge Course card showed up in the hall above.

## Numbers that felt right (João tested)
| Thing | Value |
|---|---|
| Trampoline launch speed | 955 (1000 was "a tiny bit" too much, 936 too little) |
| E on the ball: height / wait | 400 / 0.28 s |
| Shot, long ball, header | 950 / 560 + 520 up / 700 |
| Weapon pickup wait per player and weapon | 5 s, and the old weapon of that slot is deleted |
| Round / freeze time | 10 min / 0 s |
| Bed healing | 25 health every 0.5 s |
| Fast car | 380 units per second (walking is 250) |
| Auto bhop | up speed 301.99 |
| Laser hitbox | 16 wide, from 6 above the feet to 2 above the eyes. The full player box was "too big" |
| Hardest Colors level | 5 down to 3.5 s per order, pictures go away after 2 s |

## Sounds
- `soundevents/soundevents_addon.vsndevts`, type `csgo_mega`. Copy the base events from `templates/soundevents_addon.example.vsndevts`.
- Files that ship with CS2: `python tools/vpk.py ls "CS2\game\csgo\pak01_dir.vpk" sounds/doors`. Refer to them as `sounds/doors/x.vsnd` (without `_c`).
- Own files: put `mp3` in `content/.../sounds/FOLDER`, convert, then use a `point_soundevent` with inputs `StartSound` / `StopSound`.
- Level songs to about -14 LUFS with ffmpeg first. Downloads differed by 11 LU.

## Things that move and stop people and bullets (Hide and run, 2026-12-27) **[played]**
Example: `projects/sky_islands/games/hiderun/hiderun.js`.
- Two entities: what you see (not solid, may turn and shake) and `solid_NAME` (straight box, player clip and `toolsblockbullets_cs`). Away = 3000 units below, nothing is switched on or off.
- Keep all solid boxes straight. Then one list of boxes answers everything: who sees whom, bullets, bots, and the simulator uses the same list.
- `shove`: a wall gives who stands in its way its own speed + 30. If he is still there, it stops before it is in him. Nothing comes up or closes on somebody.
- Bots by script: the code that moves the bots must run before the code that pushes players, or it undoes the push.
- One bullet = `OnGunFire`, `OnBulletImpact` (every hit) and `OnModifyPlayerDamage`. Do not count on the order of the first two: keep the impacts with the game time.
- **Melody:** one bell file, `pitch` = 2 ** (half tones / 12) for every note, so it is in tune. Notes in one string per bar (`JOY`). Only songs that are free, for example Beethoven.
- A `//` comment in the middle of a long line switches off the rest of the line. It cost us standing gears.

## Testing without the game
`node sim/run.mjs` runs a simulated match against a small stand-in for the engine. For a new map copy `sim/electric_revamp.test.mjs`. It finds logic errors, not feel.
- `bash sim/all.sh` runs all of them side by side in under a minute. Random parts use a seed: `SEED=5` repeats a failed run.
- The Undertale simulator (`projects/undertale/sim_world.mjs`) has the real walls of the map, so players can walk, fall and shoot in it.
- What the simulator got wrong: zones a player spawns in, items inside solid brushes, bullets through two things, cameras after a reload. Test those in the game.
- A game with chance needs many rounds in the test (200 per level for Colors), or it fails once in a while for no reason.

## Testing in the real engine without a window (PC joao-victor)
`bash projects/arcade/tests/engine_test.sh TEST.js SECONDS` runs the map script plus a test in the hidden server with bots, in an own addon. How it was made possible: `2-problems-and-fixes.md`.
- Bots need a navigation mesh in the map.
- `testKeys` presses keys for a bot. A test must do what a player does: walk, jump, look, press E.
- Bots stand in each other's way. Park the others far away, or a "stop" is only a collision.
- It found: closed gates at round start, erased weapon names, halved damage, dead stops on ramps, the jump that nobody can make.
- **João tests himself now** (2026-12-26). These tests are switched off by the file `C:/Joao/arcade_import/no_bots`. Use them when he asks, or offer them when a cause can not be found otherwise.

## Own screens and menus: `custom_hud_layout`
Example by Valve: addon `cs_script_demo` (`welcome.xml`, `welcome.css`, `setup.js`). Ours: `projects/undertale/paint_ui.py` and the paint part of `undertale.js` (menu and drawing work in the game).
- Files: `panorama/layout/custom_game/NAME.xml` and `panorama/styles/custom_game/NAME.css`. The entity points to `panorama/layout/custom_game/NAME.vxml`. Compile both with `resourcecompiler -i`.
- Only Panel, Label, Image and Button. Text: `text="{s:NAME}"` + `SetDialogVariableStringForPlayer`. Show and hide with a css class. `SetInputCaptureEnabled(slot, true)` gives the player a cursor and stops walking, `OnCustomHudClicked` gives the id of the button. The script never learns the mouse position.
- Ids must be unique in the whole layout, also against a shared menu: a double id shows and hides the wrong panel.
- **Buttons over things in the 3D world only fit at fov 90.** Servers change the fov (115 on João's, 2026-12-27) and a script can not read it: let the player click once on a known edge (`FITS` in the chess game). A panel also cuts off children that move out of it.
- **Allowed attributes** (read from `client.dll`, 2026-12-26): Panel `id class hittest`, Label also `text`, Image also `src languages`, Button only `id class`. One other attribute (`style=`, `hittest` on a Button) and CS2 throws the WHOLE screen away: console `Layout xml did not pass CustomHud validation`, no menu, and a player with a cursor is stuck. The compiler says nothing. `checked` in `projects/sky_islands/games/ui.py` stops the build. Also at most 1024 panel ids, 1024 class names and 1024 text names used by the script.
- **CS2 translates texts by accident** (João, 2026-12-26): a text that is exactly a name in its own language file, in any case, is replaced. With CS2 in Portuguese `checkers` became Xadrez and `green` Verde. Cure: a no-break space at the end (`plain` in `core.js` and `ui.py`). The simulators check it. Arcade and Undertale do not have it.
- To click on things in the world: fixed camera and invisible buttons calculated from the same camera numbers. This, animations by script (scenes) and computer players: `10-own-assets-and-games.md`.
