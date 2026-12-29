# The jails (part 2, started 2026-12-28, PC joao-victor)
Plan and prizes: `../../design/JAILS.md`. **State: João played all twelve on 2026-12-28 and gave two lists (below). Everything on them is changed, João has not seen version 2 yet.** After it: the block map of the spiral (`../../design/JAILS.md`, approved).
**`map_workshop jail_sky_games jails`**

## João's review, 2026-12-28, and what was done
| Jail | João | Version 2 |
|---|---|---|
| Dragon | "Cool". Chest stripes flicker. Fire should burn | stripes stand clear of the wood on all sides, a bowl burns 5 health per half second |
| Eye | inside bad, outside cool. Move the telescope too | bigger, bows down over the open roof. Telescope flies with WASD, jump, duck, no time limit |
| Crown | inside bad, outside really cool | roof open in the middle, the king bows down |
| Ram | inside bad, outside cool | bigger, bowed, back half of the roof open |
| Wolf | bad inside and outside | no back wall, no den: both heads push into the cell, the neck stands in a stone well |
| Mask | good model, bad to see. Too easy to find | the Mask is the back wall, only a low fence. 5 small differences instead of one big one, all masks hang a little crooked |
| Moth | cool, but hidden by the orange glass. Lever broken | no glass and no lattice at the back. The lever turned around the floor, now around its own foot |
| Kraken | "make it appear even more". Say that the middle is not free | floor glass 196 instead of 112, a red X in the middle while the game runs, the text says LEAVE THE MIDDLE. The rule is exactly the ring |
| Hand | too strong. Chains overlap. Fingers around the jail | five fingers around the cage, it wins 75 % and blocks 55 % of its chances (was 80 and 80) |
| Serpent | vines bad, chain over the mouth | real ivy that follows the pillar, chain gone |
| Whale | piano, chain at the bottom | grand piano, 13 keys, E on the notes plays the Ode to Joy, chains end on the roof |
| Spider | "My favorite". Chains outside of the legs | rings forged to the real shape of the leg |

## The dance (idea of João, 2026-12-28: "random positions, when the guards open they'll dance in the sky and go to their positions, it's way cooler this way")
- Every round has new random places, heights and directions in the sky (1400 to 3100 high, up to 3900 from the middle). OPEN: 3.5 s all gather to a ring (radius 2800, 2100 high), the ring turns and waves, every jail can spin once, and when a jail comes behind its own dock it dives, turns to the plaza and slides in. They land one after another. Default 22 s for all (menu "The dance").
- `dance.js` = only numbers, no engine. `danceRound` plans a round: one island after another, if it touches one that is already in, only its own numbers are thrown again. Boxes of every jail with its monster (`box` in the map data) are measured by `build_jails.py`. The planner looks every .16 s, that let 1 of 100 rounds touch for a moment, so the chosen round is looked at again every .04 s with 24 units of air (600 rounds clean, 2026-12-29). `node dance.sim.mjs 150` = 150 random rounds.
- What made it possible: every jail lands in its own lane, lined up and turned BEFORE it slides between the others. Landing from the ring straight to the dock never worked with 12.
- Players wake up where the map file has their jail (`born`), the script brings them to where it hangs now. A jail that is brought up alone for a test (chat, menu) hangs over its own dock and only sinks.
- A jail can now stand in any direction: always use `W`, `L` and `j.face`, never `d.s`.
- Not seen in the game yet: does it look smooth, is anybody dizzy, fps while all twelve move.

## Test it
- Every T starts in a jail, its game starts after 3 s. **Write the name of a jail in the chat (`wolf`, `whale`, `eye` ...) and you are in it, up in the sky, and its game starts.** The same: E on the golden words over the door, page TEST. There are also fire breath, charge and OPEN ALL.
- OPEN ALL stands on the plaza, for guards, after 25 s. Without a guard a jail opens by itself after 30 s (only for the test).
- Prizes that hurt come 10 s after landing in the test map, the plan says 60 (menu).

| Jail | People | Game or toy | Alone |
|---|---|---|---|
| Eye | 1 | telescope: fly over everything, you stay in the cell | |
| Moth | 1 | lever: lamp on and off, the moth trembles | |
| Crown | 1 | bet on the throne: 200 or 30 health | |
| Mask | 1 | find the wrong one of 12 masks, one try, 14 s | |
| Wolf | 2 | E when the crystal is in the ring, 0.19 s before or after | the wolf hits 60 % |
| Spider | 2 | jump over the leg, 90 to 430 degrees per second, turns around twice | hold out 14 s |
| Serpent | 2 | give the egg away with E, hatches after 9 to 15 s | throw it into the pool, it comes back |
| Ram | 2 | first on the gong after the red light, two points | the ram needs 0.5 s |
| Dragon | 4 | take coins, stand still when it looks | 15 coins |
| Hand | 4 | three in a row on the table, no prize | the Hand plays |
| Kraken | 4 | leave the burning fields, 10 hits, the red X in the middle is never safe | 7 hits |
| Whale | 4 | repeat 3, 4, 5 tones together | 3 and 4 tones |

All numbers are guesses, only the simulator played them.

## Make it (everything comes from scripts)
1. Models: `bash draw.sh OUT CONTENT_FOLDER none eye moth crown mask wolf spider serpent ram hand kraken whale` (three Blenders side by side, under a minute without pictures). With `- front,inside` instead: only pictures. `drafts.py` makes one sheet. The Dragon: `jail_dragon.py` (own file, older).
2. `bash projects/sky_islands/games/build.sh jails`, then `buildcubemaps` in the game after every map build.
- `kit.py` = lathe, tube, box, arch, materials. `frame.py` = what the jails share: bars in five styles, walls, pillars, platform, bridge, chains, candles, beds; class `Jail`. `small.py`, `pair.py`, `big.py` = the jails for 1, 2 and 4 people.
- **Measures of a jail:** the door looks to +x, floor z 0, the bridge ends at x = `front` and touches the plaza. The map turns the jails on the other side by 180 degrees. `NAME.json` (made with the model) tells the map and the script everything: places, spawns, points to use, checks.
- `move="spin 16"`, `"float"`, `"shiver"` ... in the model file = how the script moves that part all the time (`motion` in `jails.js`). The monsters move only a little: their chains are part of the model and end on the building.

## How the script works (`jails.js`)
- Every jail has its own state (up, fly, down, doors, game). `W(j, place)` and `L(j, place)` change between the measures of the jail and the world, so no game needs to know where its jail is or that it is turned.
- `GAMES.name` = `begin, run, use (E), over, clean, text`. A toy has only `toy, use, idle`.
- `part(j, tag, {at, yaw, pitch, roll})` moves one part inside the jail, `vis` shows it.
- Nobody near a jail: its parts do not move, that costs nothing.
- `node jails.sim.mjs` (7 s): every game with good, bad, spamming and lonely players, prizes, toys, all 28 people flying at once, falling, new round in the flight.
- Pictures: go to CT first (`jointeam 3 1`), with a guard the jails stay up.

## Learned in the game (2026-12-28)
- **Judge a jail from inside the cell, not only from outside.** `draw.sh OUT - see,front NAMES`: `see` = the eyes of a player who looks at the monster. `monster(..., pitch=40)` bows the head, `fence` + `rim(skip=)` make a side open (the collision still goes up to the roof).
- Two faces less than about half a unit apart flicker, also where one lies INSIDE the other's plane (lid of the chest).
- CS2 draws only the front of a face. Thin open pieces (banners, butterflies, claw marks) were invisible from behind: `kit.py` now gives every open piece a back, but not glass, water and honey.
- Without a guard the jails fly down by themselves after 30 seconds. For pictures of the jails in the sky, take them right after `mp_restartgame 1`.
- Who changes the jail in the middle of a game leaves the old game (`leave` in `jails.js`). Before, its text stayed on the screen.
- fps (joao-victor, one player, jails up, 2026-12-28): Eye 140, Dragon inside 122, Kraken 118, plaza 86 with one long stop of 0.56 s. Not known yet what the stop was. Not measured: many players, all jails flying.
