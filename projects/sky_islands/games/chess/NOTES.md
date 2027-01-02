# Chess, checkers, reversi, four in a row

Map `chess`, since 2027-01-01 in `jail_sky_games` like all other games. For the Workshop: `python tools/pack_game.py chess`. Made on branch `chess` while another session worked on the other games, so nothing shared was changed.

    bash projects/sky_islands/games/chess/build.sh            build and check (about 1 minute). CS2 may be open with another addon
    map_workshop jail_sky_games chess                         play
    buildcubemaps                                             once after a build with light: without it the gold and the polish have no real reflections
    node projects/sky_islands/games/chess/chess.sim.mjs       the script with a fake engine, about 10 s. engine.sim.mjs = only the rules, 23 s. tables.sim.mjs = rules and computer of the other three games, 5 s
    python preview.py FOLDER page.html                        the whole game in a browser (first GAMES_OUT=FOLDER python build_chess.py)
    node film.mjs page.html film/out.mp4 1080 1350 9          the movie mode of that page as a video with sound (width, height, mbit), about 80 s

The browser page (`preview.html`) has its own title screen, glow, reflections, echo, a movie mode (`SHOTS` = cameras) and a layout for upright phones. Slow devices get a simpler picture by themselves. `film/` and `page/` are not in git.

## What it is
A board of 8 x 96 units floats in a nebula. Two giant hands (white porcelain, black obsidian, 15 parts each, moved by the script) pick up the pieces. The players look from above through an own camera and play with a screen like chess.com. Everybody else watches from the gallery.

Kills: pawn = tips it over, knight = jumps on it, bishop = cuts it in two, rook = is flicked across the board, queen = lifts and crushes it without touching, king = one finger. Also: castling, en passant, a crowned pawn, a shaking king in check, the fallen king, a handshake for a draw. Loser (guard desk): nothing, 25, 50, or the hand of the winner throws them off the island.

**Three more games on the same table** (João 2026-12-26: "do more board games"). The game is chosen in the lobby, with the same hands, clocks, levels, take back, draw and resign.
- **Checkers**: Brazilian rules (flying kings, men take backwards, the longest jump is a must), English as an option. The hand jumps from field to field, the taken coins fly to the pile. A king gets a second coin on top. End: the fist hits the board and the coins of the loser fly off.
- **Reversi**: discs with two colors. The caught line turns over like a wave. End: the discs sort themselves, white from one side and black from the other, to count.
- **Four in a row**: a blue frame rises out of the board, own camera in front of it (`CAM4`), white against red. The hand drops the disc from above. End: the four pulse, and with the next game the bottom opens and everything falls out.

**Desk before throne** (João, 2026-12-26): when a guard sets game, empty seat, time or board at the desk, the lobby only shows what was chosen, with Play and Leave. `Players choose` in ADVANCED (or DEFAULTS) gives the choice back.

The guard's points: king of the hill, three checks and mixed pieces are only for chess. Computers that play alone show all four games one after the other. Tab TEST has a show of each.

## Aiming in 3D (2026-12-28)
With another resolution or FOV the invisible buttons over the 3D board were beside the squares, and a script can not read the FOV of a player. Now the **middle of the screen** picks the square, which is right with every screen: look at a piece, left click or E. The square is colored. **Right click** = mouse for the buttons, "To the board" goes back. The flat board (2D) is as before.
The computer thinks in steps of 50 positions, at most 2 ms in one tick.

## Files
| file | what |
|---|---|
| `chess.js` | seats, clicks, clocks, screens, cameras, tests |
| `anim.js` | hands and all scenes. A scene is a generator, `scene(...)` puts it in the queue. The rules never wait for it |
| `engine.js` | rules and computer. The computer thinks a little in every tick, on a COPY of the board |
| `tables.js` | rules and computer of checkers, reversi, four in a row, no engine calls |
| `coins.js` | how these three look: coins, discs, frame, endings |
| `shapes.py`, `assets.py`, `sounds.py` | own models, materials, icons, sounds, all calculated |
| `chess_ui.py` | screen. `CAM` is the one camera: the invisible buttons over the 3D board are calculated from it |
| `fake.js` | fake engine for the simulator and the preview |
| `robot.py`, `robot.js` | plays all four games to the end in the REAL game (`robot.py OUT_FOLDER 3`, 2.5 minutes). CS2 with `-netconport 29000`, map loaded, VConsole closed |
| `film_game.py`, `film_game.js`, `film_cut.mjs` | film of the real game: slow motion, one picture every second tick, then cut with the sounds of the map. `STILL` = 24 looks at the cameras first |
| `WORKSHOP.txt` | text for the Workshop page |

## Learned
- A thing that a scene moves needs its real place noted (`frame.z`), not only "up or down": a scene can be stopped halfway, and then the frame stood there forever. The wild clicks of the simulator found it.
- The browser preview sometimes shows one orange frame (all props at once). Places, colors and lights of the script are right in that frame, so it is the drawing of the page. Cause not found, solve it before the page is published again.
- Metal map: `F_METALNESS_TEXTURE` + `TextureMetalness` in csgo_complex ends up in the alpha of the color texture.
- Ids of panels must be unique in the whole layout, also against the shared menu (`mi0` was used twice, three pieces were missing in 2D). The simulator checks it.
- First play test (2026-12-26): no way out of the throne and the desk did nothing. 16 labels had `style=`, so CS2 rejected the whole screen. The simulator and the browser page can not see that, `ui.checked` does now.
- An effect that starts effects while the list is filtered loses them.
- When a scene is cut off, a piece can hang in the air although its field is right: `setScene` looks at the place too.

- `pawn.Reset()` revives a dead player at the place of death. In the void that is a death loop (João, 2026-12-26). `comeBack` puts him on the gallery. Rounds never end here, so the script has to bring the dead back.
- A script can not take pictures with `Console.ServerCommand("jpeg_screenshot ...")`, nothing is saved. The program outside has to send it.
- An interrupted `moveFrame` left the blue frame visible 640 units below the board (found by the wild clicks, seeds 6 and 853413).

**First game on a real server (João, 2026-12-27, Workshop version), fixed in the files, not seen in the game yet:**
- The server gave fov about 115 (measured in his screenshot: the board is 0.64 times as big). The invisible squares over the 3D board are calculated for 90 and lay beside it. No function reads or sets the fov, so everybody clicks once where the board ends (`FITS`, `.Ft`, `p.fit`), button `Fit 3D` does it again.
- 2D: rook and red disc were both `r.png` (the disc is `v` now), and only the first row was visible: a panel cuts off a child that moves out of it, so `.MX` is as high as the board.
- The HUD of CS2 lies UNDER our screen: solid colors, and the hidden player input `SetHUDVisibility` (found in `server.dll`, not in any fgd) while somebody sits. **Test first: does it hide our own screen too?** If so, take `gameHud` out.
- He kept coming back in the void. Likely cause, not seen on the server itself: the server revives the dead at the place of death before our 10 seconds are over, then our own rule kills him again. Now only who stood on the island after coming back (`p.stood`) dies in the void, everybody else goes to the gallery at once.
- Only script, screen and icons changed: no map build, the reflections stay. Before it: `C:/Joao/sky_chess_import/before_fov_fix`.

## State (2026-12-27): ready for the Workshop, upload by João
- `DEBUG = false`, final build with vis (128 s), `buildcubemaps` done. A new map build deletes the reflections: bake them again.
- Robot in the real game: all four games played to the end, 56 checks of all places right, about 165 to 186 fps on felipe. Thrown off twice: back on the gallery after 13 s and alive.
- The fix of the blue frame came after the robot: only the simulator has seen it.
- Nobody has tried yet: two real players against each other, 4:3 screens, a dedicated server.

## Own models (2026-12-28)
Thrones, crystal king, chess clock, book table and candle trees (`../models/set_chess.py`). The thrones are only the look: invisible blocks of the old size are inside, the seats did not change. The king floats east at (1700, 0), outside of both cameras. The south west corner stays empty: the portal of the hub is there. Seen in pictures of the game, not played. The Workshop version does not have them, and a new build needs `buildcubemaps` again.

## The bar with the taken pieces (2026-12-27, João on a server)
He saw checkers coins and pieces of the own team in the bar, and a rook that became a coin at a promotion. Three causes:
- The disc of four in a row had the same picture name as the rook (`r`). Every rook of the Workshop version of 2026-12-27 is a disc, in the bar and in the promotion choice. Now `v`, `assets.py` stops when two names are the same.
- The classes of a player stay on the screen of his slot after he left. The next one in the slot got two pictures in one place. `core.js` now calls `ResetForPlayer` for everybody new (all games).
- `lostOf` guessed from the missing pieces, so a promotion to a rook turned the lost rook into a pawn. Now it counts what was really taken, move by move.
Test: `node chess.sim.mjs bar`. The fix reaches the server only with a new upload.
