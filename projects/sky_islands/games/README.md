# Start here: the games of our own map (2026-12-27, everything is on `main`)

**Changing the PC:** on the old one commit and push, on the new one `git switch main`, `git pull`, then the steps below. The branch `chess` is old, do not use it. Work on one PC at a time.

**State (2026-12-28, joao-victor):** every game has its own models (table at the end of `models/PLAN.md`), all games and the hub are built with them, simulator of the hub ok (87). Not played yet with the models. **(J)** look at them, and play Arenas 2.
**Now:** new minigames before the jailbreak map, list in `../TODO.md`. All five are made (Jump rope, Lasers, Dodge course, Crystal workshop, Kart race), none was played by a person yet. They are not in the hub yet: it has eight portals, new ones need a place.
Also open: room and podium for the other games, hub signs that say "a guard starts it", pictures in the portals.

**Only on felipe, not in git:**
- the song of the climb: copy `climb/song.wav` into the same folder (`song.wav.txt` is in git). Without it the climb builds, but has no music
- the built maps: `build_games.sh` makes them again

## Once on a PC after `git pull`
1. Python 3 with `numpy` and `pillow`, and Node.
2. CS2 closed, then `bash projects/sky_islands/games/build_games.sh`. It makes all test maps (`jail_sky_games`, and the board games in `jail_sky_chess`). One alone: `build_games.sh wipeout`. It makes our own models first (needs Blender, `docs/11-blender-models.md`).

## Where every game stands
| Game | Load | State |
|---|---|---|
| Colors | `map_workshop jail_sky_games colors` | done |
| Timer deathrace 4 | `map_workshop jail_sky_games deathrace` | played 2026-12-27, he likes it. New: walls in the sky climb, no surf speed in the last part. **(J)** play these two |
| Arenas 2 | `map_workshop jail_sky_games arenas` | version 2 (2026-12-27): waiting room, podium, five big arenas, cup, king of the hill, teams, all against all (`arenas/NOTES.md`). **(J)** play it. Then the room and podium for the other games |
| **Hub of the minigames** | `map_workshop jail_sky_games hub` | since 2026-12-27: all games in one map, portals both ways (`hub/HUB.md`). Build a changed game first, then the hub |
| Hub for jailbreak | `map_workshop jail_sky_games hub_jail` (build it first) | kept for later: look of map and HUD approved, the HUD shows example texts |
| Wipeout 1 | `map_workshop jail_sky_games wipeout` | played 2026-12-27, "really cool". New: own eyes, balls and fists without chance, three blades, middle closed, marble and gold instead of toys. **(J)** play it again |
| Slither | `map_workshop jail_sky_games slither` | **played and accepted 2026-12-27** (camera `follow`, mouse steers). Open: sounds for eating, music, names stand on their head when going south (`slither/NOTES.md`) |
| Sky climb 1 | `map_workshop jail_sky_games climb` | version 2 (2026-12-27): THE TOWER, then the harder THE MOON on top of it, race and storm, difficulty up to impossible, shortcuts allowed (`climb/NOTES.md`). **(J)** play it again |
| Hide and run 3 | `map_workshop jail_sky_games hiderun` | seven kinds of moving zones, the angel or guards as snipers. Bullets tested by João 2026-12-27, "it is good". New after that: the organ plays Ode to Joy (`hiderun/NOTES.md`). **(J)** try a whole round with people |
| Jump rope | `map_workshop jail_sky_games rope` | new (2026-12-28), simulator ok, looked at in the game with pictures, **(J)** play it (`rope/NOTES.md`) |
| Lasers | `map_workshop jail_sky_games lasers` | new (2026-12-28), simulator ok, looked at in the game with pictures, **(J)** play it (`lasers/NOTES.md`) |
| Dodge course | `map_workshop jail_sky_games dodge` | new (2026-12-28), simulator ok, looked at in the game with pictures, **(J)** play it (`dodge/NOTES.md`) |
| **Puzzle tower** (climb, teams) | `map_workshop jail_sky_games tower` | new (2026-12-28), simulator ok, **(J)** play it (`tower/NOTES.md`) |
| Crystal workshop (**João did not like it**, not built any more) | `map_workshop jail_sky_games puzzle` | new (2026-12-28), simulator ok, looked at in the game with pictures, **(J)** play it (`puzzle/NOTES.md`) |
| Kart race | `map_workshop jail_sky_games kart` | new (2026-12-28), simulator ok, looked at in the game with pictures, **(J)** play it (`kart/NOTES.md`) |
| Chess, checkers, reversi, four in a row | `map_workshop jail_sky_chess chess` | Ready for the Workshop (2026-12-27), upload by João. State: end of `chess/NOTES.md`. After a build once `buildcubemaps` |
| **Stadium: football, volleyball, ice hockey** | `map_workshop jail_sky_stadium stadium` | new (2026-12-28), own addon, places for guards and prisoners, simulator ok, football measured and looked at in the game, **(J)** play it (`stadium/NOTES.md`) |
| Longjump | `map_workshop jail_sky_classics longjump` | new (2026-12-28), simulator ok, looked at in the game with pictures, **(J)** play it (`longjump/NOTES.md`) |
| Dropper | `map_workshop jail_sky_classics dropper` | new (2026-12-28), simulator ok, looked at in the game with pictures, **(J)** play it (`dropper/NOTES.md`) |
| Bhop | `map_workshop jail_sky_classics bhop` | new (2026-12-28), simulator ok, looked at in the game with pictures, **(J)** play it (`bhop/NOTES.md`) |
| Surf | `map_workshop jail_sky_classics surf` | new (2026-12-28), simulator ok, looked at in the game with pictures, **(J)** play it (`surf/NOTES.md`) |
| Roulette, the wheel people stand on | `map_workshop jail_sky_classics roulette` | new (2026-12-28), simulator ok, looked at in the game with pictures, **(J)** play it (`roulette/NOTES.md`) |
| Casino | `map_workshop jail_sky_classics casino` | new (2026-12-28), simulator ok, looked at in the game with pictures, **(J)** play it (`casino/NOTES.md`) |
| Maze | `map_workshop jail_sky_classics maze` | new (2026-12-28), simulator ok, looked at in the game with pictures, **(J)** play it (`maze/NOTES.md`) |
| Gartic | `map_workshop jail_sky_classics gartic` | new (2026-12-28), simulator ok, looked at in the game with pictures, **(J)** play it (`gartic/NOTES.md`) |

**The classic games** (plan `CLASSICS.md`) are all built, in their own addon `jail_sky_classics`: `bash classics.sh GAME`. Shared: `classic.py` (map, terrace, plates behind texts), `course.js` (timer and checkpoints of surf and bhop), `survive.js`. A real start in the running CS2: `python pictures/play.py GAME OUT "" 12 "NAME seconds own"`.

Next: what João says after playing. Without that, do not start a new game on your own, propose one first (`../TODO.md`, `../PLAN.md`).

## Upload one game to the Workshop
**Never upload `jail_sky_games`**: it holds all games, every player would download all of them. Build, load the map, `buildcubemaps`, then `python tools/pack_game.py colors` and upload the addon `jail_sky_colors`. Why and how to keep maps small: "Size and frame rate" in `docs/5-lighting-and-builds.md`.

## Files
Every game: `GAME/NOTES.md` (read it first), `build_GAME.py`, `GAME.js`, `GAME.sim.mjs`. Shared: `core.js` (script), `ui.py` (screens), `common.py` (map), `art.py` and `heaven.py` (look). The guard desk with the settings screen is `heaven.desk(g, x, y, floor, look)`, the same in all heavenly games (`look` = the way the player looks who uses it). `wipeout/foam.py` = soft inflatable shapes. After a change in a shared file run the simulators of all games.

Pictures from the real game: `bash pictures/pictures.sh GAME OUT_FOLDER`, a running Wipeout game: `python pictures/demo.py OUT_FOLDER`, a running new game (rope, lasers, dodge, tower, kart): `python pictures/show.py GAME OUT_FOLDER`.

## In every game (2026-12-28)
- **Hold Walk (Shift) and press E: help card.** Not F any more: players like to look at their weapon (João, server with 13 people, 2026-12-28). On the card: **E** = own view, **R** = leave the game, back to the start (hub: back to the hub), works everywhere, also high up in Sky climb. Code: `helpKey`, `goOut` in `core.js`, `world_.home` in `world.py`.
- **Sitting still:** people were moved to spectator after 30 seconds, most likely by an AFK plugin of the server (not proven, no setting of CS2 does it). `runAwake()` turns the view by 2 degrees every 12 seconds while somebody is held by a game, sits at a board or has a menu open, for 3 minutes without a key. Whoever is really away is still moved.
- **Few orders in one tick:** a start or reset that hides hundreds of things is a lag spike. Send only what changes (`flip` in deathrace), spread the rest (`runSweep` in slither). In the hub the games clean up one after another.
- **Walk + E, then E**: the player changes his own view, from behind or own eyes. His choice counts more than the setting of the game and stays until the script starts again. In the hub it ends when he leaves the island. Code: `camera`, `viewOf`, `flipView` in `core.js` (Colors has its own copy). Kart, Slither and the chess table have their own camera, there it waits.
- A game that uses E must ask `useKey(p)` (pressed) or `holdKey(p)` (held), never `WasInputJustPressed(CSInputs.USE)`: with the help card open E belongs to the view.
- **START with only one player on the server works wherever he stands** (`single()` in `core.js`). Arenas still needs two.
- Test for all games at once: `node view.sim.mjs FOLDER` (FOLDER with `maps/scripts/*.js`).
- The jails (`jails/`) use the same `core.js`, their test passes with it (2026-12-29), they need a new build. They still read E directly.
