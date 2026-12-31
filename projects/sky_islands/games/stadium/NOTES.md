# Stadium: football, volleyball, ice hockey (2026-12-28)
`map_workshop jail_sky_stadium stadium`. Build: `bash projects/sky_islands/games/stadium/build.sh`. Simulator: `node stadium/stadium.sim.mjs` (12 s, nine parts side by side).
Own addon `jail_sky_stadium`, so it can be built while CS2 shows another addon. Sky models are copied from `jail_sky_games`.

**One field for three sports** (João's yes, 2026-12-28). The ground and the walls stay. Each sport has `floor_NAME` (only to look at) and `set_NAME` (goals, net). The first line of the menu (Sport) changes it.
| File | What |
|---|---|
| `build_stadium.py` | field, walls, goals, terrace, stand, board, screens |
| `ball.py` | our own ball, by numbers. Radius 11.1, mass 3, damping .15 as in Electric Revamp |
| `sport.js` | teams, places, clock, goals, golden goal, podium: for every sport |
| `football.js` | the ball, kicks, goalkeepers, penalties |
| `volley.js` | volleyball, the ball is moved by the script |
| `court.js` | ice hockey, the puck is moved by the script |

## Made for the jailbreak map (João, 2026-12-28: "be sure it has space for guards, terrorists and so on")
The island is 2720 x about 2350. Everybody can walk all around the field.
| Who | Where |
|---|---|
| Guards | **gallery** 840 x 237 over the terrace, floor at 300, above the glass (240): they see field, terrace and stand and can shoot over the glass. One stair, 100 wide, easy to hold. Own desk |
| Prisoners who wait | terrace 2720 x 600 with waiting room and podium |
| Prisoners who watch | stand in the north, 4 rows, 1800 wide. Who does not play is brought there at the start |
| Way in | two gates in the south glass. No game: open, everybody may kick the ball around. Game: closed, a guard goes through with E |

- A guard may stand on the field in a game, a prisoner who does not play may not. The stair is open for all, on purpose: that is a fight, not a wall.
- Close under the gallery the glass stops bullets for about 80 units.
- Not decided: how people arrive in the final map. The round plaza in the middle of the terrace is free for a portal or a bridge.

## Football
- **Kicks have the numbers of Electric Revamp**: run = dribble, crouch = stop, E = up, left = shot, right = long ball, jump = header, A or D while shooting = curve.
- **The ball got help from the script.** Measured in CS2 (`ball_test.py`): no surface bounces, a ball from 200 high stayed on the ground, and a full shot stopped after about 500 units, on a field of 2200. So the script gives the speed back at walls and floor (`SPRING`) and lets a kicked ball roll on (`GLIDE`). Dribbling is not changed.
- **No throw-in:** marble and glass keep the ball in. Above the glass (240) the script is the wall.
- **Goalkeeper:** *auto* = a small seraph for teams up to 3, players for bigger ones. Players catch with E in their own area, 5 s at most.
- **Modes:** match, golden goal, penalties (5 each, then until somebody leads). Draw at the end: next goal wins, 2 minutes at most, then nobody loses.
- **Teams:** mixed, or by the half of the waiting room where somebody stands (the floor shows red and blue).
- Team = glow and colors on the screen, no player model is changed. Players of the match can not hurt each other, a guard keeps his rights.
- Test tab: bots, ball to me, goals, 10 seconds. Alone: you against the seraph.

## Volleyball
Court 1200 x 600. The ball flies in a calculated curve, a ring on the floor shows where it lands. E = pass, left click = over the net, jump + left click = smash. Three touches a side. Alone: against a seraph.
Not made: king of the court, all together keep it up.

## Ice hockey
Everybody slides. Run into the puck = take it, left = shot, right = pass, hit the one who has it = take it away. It bounces off the boards.
**Played by João 2026-12-28:** "volley ball is invisible": a `prop_dynamic` with a physics model removes itself at map load (`base.fgd`), so it has its own `volley.vmdl` without physics. "Too hard to walk on hockey floor": calculated 9 s to full speed. The formula 1 - exp(-2 dt) is wrong, because the engine changes the speed only a little per tick and just 3 % of that was kept. Now a fixed part per tick (`HK.grip`), menu "Ice (hockey)": normal 0.7 s, more grip 0.5 s, slippery 1.4 s.
**Volleyball 2 (2026-12-28, João: "so cool, more effort"; hockey is "perfect", do not touch).** Own file `volley.js`, `court.js` is only hockey now.
- Bug "aim below you and the ball goes really high": a shot that touched the net was raised until it cleared it. Now `lob` / `drive` look for the nearest TARGET that clears, the height is fixed (`loft`). Test part 13: 6804 shots with every aim, highest 380.
- Jump: 400 instead of 301 (feet 100 instead of 57, net 112), only for who plays (`runJumps`). MOON keeps its own jump.
- New: pitch decides height of a pass and distance of a shot, smash from 150 up, block at the net, dive with E at any moment (João; 2.5 s cooldown `VB.rest`, a ball that is about to arrive is still a pass), hard serve after a jump, third E goes over the net by itself, words under the crosshair, rally counter, ACE / SMASH / BLOCK, own ball with 18 fields (`ball.volley()`), it turns in the air. The seraph sets, rises and smashes from "normal" on, and lets some balls fall.

**2026-12-28, later (João):** aim line (`aimline.js`, menu "Aim": line and ring, only the ring (João), line only alone, off): dots show where a LEFT CLICK sends ball or puck, from the same functions as the real shot (`glide`, `attack`, `serveShot`, `shotOf`), football far away only nearly right because CS2 moves that ball. All players see it (no entity for one player only), not in penalties. Invisible wall in the gallery of the guards: the clip over the terrace rail went up to 700 through the gallery at 300, now `terrace(under=...)`, and the build checks it. Letters: grey boxes under big words were the blur of `text-shadow` on animated text; no shadows any more (`ui.clean`), a dark plate instead, all games. The hockey line goes on until the puck is slow or in a goal (João: "goes way more than the line shows"); with one ball it uses the dots of both sets, 32.

**Volleyball, João 2026-12-28:** E up, jump and click at once was too strong: `fresh`, the smash has 55 % right after his own touch, 100 % after a second. Right under the ball (36 units) E sends it straight up (`under`, `straightUp`), a click too when he looks up more than 55 degrees. The third touch always goes over. **Aim of the left click (`target`, his idea for team play):** where the view meets the floor: own half = set to that place (golden dots, 320 high), other half = attack to that place (team color). E stays the pass. Setting "View" for all who play (was the modifier FROM BEHIND). F, then E for himself is in `core.js` now. The server stays between the side lines. No crowd sound any more (`anubis_crowd` is a loop, it never stopped; João: annoying), `setSport` stops an old one. **In the air a click is always a smash** (João: "sometimes it isn't smashing"): it was a set when he looked down at his own floor, straight up when he looked up at the ball, soft under 150 or when he landed just before. A ball that falls on a head pops up, a touch (`heads`). The line shows as soon as the ball flies to his side, alone always at least the end (João: "it appears almost too late"). Setting "Volleyball size" (`SIZES`, `ballSize`): picture and radius of the rules together.

**The same formula is still in the ICE of Arenas and Wipeout** (`arenas.js`, `wipeout.js`, 2.6: about 7 s). Not reported yet, not changed.

Volleyball and hockey have no physics ball, so nothing gets stuck, but nobody has felt them yet.

**The simulator has a simple ball, not the physics of CS2.** Only the game can show: whether the ball feels good, whether the curve looks right, how strong the seraph really is, whether holding the ball over the head looks smooth, whether the team glow is seen by everybody.

**Measured in CS2, no player** (`ball_test.py`, one minute, `seraph` = only the goalkeeper). It puts a test into the script of the addon for that time, so do not run the simulator meanwhile, and after `keep` run `build_stadium.py --script`.
- At 1480, the fastest speed, the ball does not go through glass, marble, corner, post or bar. Goals count.
- A drop from 200 comes back to 48. A shot (950) rolls more than 1400 units.
- The bounce uses where floor and walls are, not only the change of speed: on grass that is mostly friction, the first version took it for a slope and threw flat shots into the air.
- Seraph, flat shots from the middle, 600 away, goal = 144 half width. Easy: 95 and wider goes in. Normal: 115 and wider. Hard: none of them, try closer, with a curve or high.

**Looked at in the game with pictures:** field, goals, gallery and its view, stair, open gates, stand, walkway, board, HUD.
