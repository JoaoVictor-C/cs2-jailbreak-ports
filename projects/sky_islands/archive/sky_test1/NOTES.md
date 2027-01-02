# Test map 1: `sky_test1` in the addon `jail_sky_islands` (PC felipe)

Only plain debug blocks: João wants no modelling yet (2026-12-26). It only answers the questions T1 to T8 of `../../PLAN.md`. Real distances of the plan.

**State 2026-12-26:** third version played: all islands carry people, jumping is blocked, jump is normal afterwards, table is readable. The fix for people on a roof is in the script (no build), simulator 59 ok, not seen in the game yet.

| Do | Command |
|---|---|
| everything, with light | `bash projects/sky_islands/archive/sky_test1/build.sh good` (CS2 closed, about 1 minute) |
| only the script | `python projects/sky_islands/archive/sky_test1/build_sky_test1.py --script`, then `mp_restartgame 1` |
| simulator | `node projects/sky_islands/archive/sky_test1/sky_test1.sim.mjs` |

Do not save the map in Hammer: the program writes it again.

## Results of the first round (João, 2026-12-26)
| | What he said | What was done, not seen in the game yet |
|---|---|---|
| T1 | walking and shooting on the islands works | |
| T2 | letters: A good, B rotated, C to F gone. Not said yet which island glides best | `point_worldtext` as a child does not follow a moving `func_brush`. Letters are blocks of the island now |
| ride | first half carries him, jumping gives a lot of speed, second half bugs | script sets the speed of every jump (`updateRider`). In the second half the island jumps to another far place: whoever stands on it is taken along (`flyIn`) |
| T3 | roads are fun, need more animation, a crumbling piece can not be walked on | the solid block was shaken. Now two parts: `road_0` invisible and still, `v_road_0` visible, grows, shakes and falls |
| T5 | wind is fun, mushroom works | |
| T8 | only the clouds work | own sky box, brightness, fog color as text, rain, wind streaks, low gravity per player (`sv_gravity` from the script did nothing) |
| text | white text on white blocks is hard to read | black on the table, dark board behind the signs |

## Results of the second round (João, 2026-12-26)
| | What he said | Now |
|---|---|---|
| ride | jumping still strange, the island moves away under him, going up it bugs sometimes. His idea: no jumping while the islands move | done by script: whoever leaves the ground of a moving island is put back on the same spot. **Not seen in the game yet** |
| T3 | can run while the pieces shake, likes the animation | done |
| T8 | all weather works, better looks later. Wind does not push people who stand on the ground: OK for him | done. Fog color must be a text `"84 94 112"`. A tower icon shows on the radar |
| letters | all readable | done |

Third round (João, 2026-12-26):
- **A is the best way for sure: `func_tracktrain`.** The islands moved by the script (`Move` and `Teleport` on a `func_brush`) did not carry him. All six are trains now.
- He could still jump, scroll wheel most of all. The hold ran before the game moved the player, one tick late. Now: `sv_jump_impulse` 0 for everybody while islands fly (not known yet if the game accepts it from a script), hold in `QueueAfterThinks`, `OnPlayerJump`. If CS2 leaves the map in the middle of a flight, `sv_jump_impulse 301.993377` in the console brings the jump back.
- T6: landing on the ledge is pretty easy. Done.

Fourth round (João, 2026-12-26): all of that works, scroll still does a tiny bit. Standing on top of something bugged and went all the way down: the hold put everybody at the height of the island's floor. Now `updateRider` keeps the height, looks for the ground with `TraceBox`, and people can walk off a roof. The measured place of a player can be one tick behind the island (7 units): only the change between two ticks counts, else he slides away with every jump.
The flight directions are random: run the simulator several times after a change here, one run can pass by luck.

Still open: T4 with a friend, T7 a base number of frames.
Later, with the looks: sharp sun shadows in the storm.

## How an island moves
`func_tracktrain` from a far point in the clouds to its dock, the script only sets the speed. The big letter stands on every island (blocks, part of the island). The yellow button is a child.

## What João tests
| Test | Do | Look at |
|---|---|---|
| T1 | `!go a`, `!go c`, `!go e` | walk, shoot, throw a grenade, press the yellow button, go into the hut. Compare the hut with `!go hut` on the island that stands still |
| T2 | `!go cell` or `!go tower`, then `!shuffle`. `!ride a` to `!ride f` | does every island carry you to the end? is jumping blocked? |
| T3 | `!go east`, `!go west`, E on the green seed, run. `!speed calm`, `normal`, `fast` | is it fun? too fast, too slow, too narrow? |
| T4 | the same with a friend | does somebody fall through? |
| T5 | `!go mushroom`, `!go wind` | do you land where you expect? Crouch leaves the wind |
| T6 | jump from the main island in the south west (left of the middle road), land on the rock below | possible 1 of 3 times? The blue plate brings you up |
| T7 | `cl_showfps 1` on `!go tower` | only a base number: blocks are cheap. The real test with plants comes with the looks |
| T8 | `!weather clouds`, `storm`, `moon`, `wind` | does the fog change? do you see the tower icons on the radar? |

Also: the sky table (`!go table`), falling rocks (`!go rocks`), `!all` = all six roads, `!check` = are all parts there, `!where` = place for a report.

## Known
- Metal is black until `buildcubemaps` was run once.
- Two players, feel, smoothness, light, FPS and the radar can only be seen in the game.
