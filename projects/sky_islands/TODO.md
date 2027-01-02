# Sky islands: TODO

Made 2026-12-26 after João's first walk through the block map. **One thing at a time:** only the step marked NOW is worked on. A step is done when João says so, not when the code is ready. New ideas go to "Ideas" at the end, not into the running step.
Small steps are simply done, big ones (steps 2, 3, 7 and every new game) are talked through first (João, 2026-12-26).

Marks: `[ ]` open, `[x]` done, **(J)** João decides or tests.

## What João said about the first block map
1. Sizes: "kinda". The map is for **up to 30 people**. **Not one island = one minigame.** He wants a big island with many minigames, and decoration, secrets and cool things in between.
2. Hide and run: objects much too dense, space too narrow. Look at other maps first.
3. Sky climb: much too easy and straight, "more like a vertical bhop". Look at the climbs of Undertale, Arcade, Peanut and others.
4. Riding a flying island is buggy (the game even reported a player stuck in the hall). New idea: **freeze the players while the islands move.**

**João, 2026-12-26 (later): start the games now, one after the other**, each in its own small test map (`games/`), and use what is new in CS2: `CS2_FEATURES.md`. They count from their own middle, so they fit wherever step 3 puts them. Steps 1 to 4 stay open for the map itself.
**Colors is done** (João, 2026-12-26, `games/colors/NOTES.md`). Timer deathrace: version 4 with the new look, look approved from pictures, **(J)** play it. Borrowed plants and water are replaced (2026-12-27).
**The hub and the look of its HUD are approved** (João, 2026-12-26, `games/hub_jail/HUB.md`): an angel seen from above. Functions of the HUD come later, João adds more for the prisoners. **Arenas** (`games/arenas/NOTES.md`): version 1, **(J)** play it. Chess is made in another chat (branch `chess`).

**Hub of the minigames (João, 2026-12-27, jailbreak waits):** all games in one map with portals, `games/hub/HUB.md`. **(J)** play the second build. Then: pictures in the portals, fps with everything in one map

## Step 1: freeze while the islands move
- [x] everybody stands still while islands fly, and can move again when they have landed
- [x] take out the old riding code (holding, no jumping). Less code, fewer bugs
- [x] who stands on a flying island goes along on exactly the same spot. Wild roads and falling rocks wait too
- [x] also right after a death, a late join, a round restart in the middle of a flight
- [ ] **(J)** test: script only, no build (the points above are only tested in the simulator)

## Step 2: learn from other maps
Installed in the Workshop folder: Clouds, Peanut, Oasis, Summer, Moti, Tropico, Minecraft, Umbrella, Spy vs Spy, Papa's Kingdom and more. Undertale, Arcade and Electric we know from inside. Ideas and numbers only, no copied parts.
- [ ] **(J)** name 3 to 5 favourites, and what is good in each
- [x] measure: size of yard, cells and games, distance between games, how many players
- [x] how games and secrets share one place, what is in between
- [ ] climbs: which kinds of obstacles, how the difficulty grows
- [ ] games like Hide and run: width, length, distance between covers
- [x] write it down: `research/RESEARCH.md` (2026-12-28: 16 maps measured, 10 with pictures from the game. Glow is missing, needs a link from João)

## Steps 3 and 4: the map itself  <- NOW
The plan with one big island became **districts that are reached on foot** (João, 2026-12-29). Old plans: `archive/`.
- [x] twelve monster jails that fly at the start and land in their docks (`games/jails/NOTES.md`, `games/district1/NOTES.md`)
- [x] District 1, the sanctuary: Colors, Jump rope, Lasers, Dodge course, armory, plaza, arena with Stadium, Slither and Longjump
- [x] District 2, the Deep: layout Under Feathers with Casino, Gartic, Maze, Roulette (`games/district2/NOTES.md`), joined with District 1 as `under_feathers`. João, 2027-01-01: "I like how the map is"
- [ ] **(J)** a test with real players: crowd on the stairs, view of the guards, do people find the ways
- [ ] District 3, Storm Harbor: Dropper, Surf, Wipeout, Bhop. Sketch in `design/harbor/README.md`, **(J)** yes, or what to change
- [ ] the games inside the jails and their single flights into the whole map
- [ ] secrets with weapons: how many, where, what they give
- [ ] the place of the other games: Arenas, Hide and run, Deathrace, Sky climb, Kart, Puzzle tower, board games

## Step 5: the games, one after the other
For each game: 1. look at other maps, 2. short plan and drawing, **(J)** yes, 3. blocks, 4. script and simulator, 5. **(J)** plays it, 6. fix, done. Then the next one.
Order is a suggestion:
- [x] Colors: 30 commands, 4 levels, menu, modifiers. Done, João 2026-12-26
- [ ] Sky climb: version 2 (2026-12-27): the tower, on top of it a second harder climb up to the moon, with a real ladder climb and a real song. Played, then: difficulty up to insane, feathers solid everywhere, more room between the parts, F for the music. Third round: "impossible", shortcuts, springs, three star ways, harder tower, hop and wind, **(J)** play it again (`games/climb/NOTES.md`)
- [ ] Hide and run: version 3 (2026-12-27), seven kinds of moving zones, bullets tested by João. **(J)** a whole round with people (`games/hiderun/NOTES.md`)
- [ ] Timer deathrace (green and blue blocks): Race played, he likes it, **(J)** try the walls and the calm platform. Then the modes Survival and One life
- [ ] Arenas, up to 30 people: version 2 (2026-12-27) with five big arenas and four new modes, **(J)** play it (`games/arenas/NOTES.md`)
- [ ] **For every game (João, 2026-12-27):** a waiting room the guard can lock and start the game from, and a place for the winners. Made as shared code, Arenas has it. **(J)** say if it is right, then the other games one by one
- [ ] Wipeout, race with six parts (frog river too) and last one standing: version 1 played, changed after it, **(J)** play it again (`games/wipeout/NOTES.md`)
- [ ] Sky race with the flying bomb and rings
- [x] Slither. Played and accepted by João 2026-12-27 (`games/slither/NOTES.md`). 30 GIANTS: 350+ fps, so no Plan B. Later: eating sound, music, names that turn with the view
- [ ] Guitar hero. First a small test: timing. Songs come from João and must be allowed
- [ ] Chess, then other board games
- [ ] Arcade machines: frog, pinball (last)

**Before the jailbreak map (João, 2026-12-28): more minigames first.** João, 2026-12-28: start right away, ask only what is really important. More names will come from him.
**Classic games (2026-12-28): all eleven are built** (stadium with football, volleyball and ice hockey, longjump, dropper, bhop, surf, roulette, casino, maze, gartic), list in `games/README.md`. **(J)** play them, surf (easy) and gartic first.
- [x] (made 2026-12-28, waits for the play test) Jump rope, advanced
- [x] (made 2026-12-28, waits for the play test) Dodge course
- [x] (made 2026-12-28, waits for the play test) Puzzle tower (João, 2026-12-28, after he saw the Crystal workshop and did not like it): press buttons that open and move blocks for some time, to reach the top. In co-op also pressure plates where somebody has to stay. More mechanics are free to choose: lever, carry a ball onto a plate, and so on. Teams 1x1 to 4x4 and a difficulty, as before
- [x] (Crystal workshop, **João did not like it**, replaced by the Puzzle tower) Puzzle game: team against team, 1x1 to 4x4, with a difficulty setting. Inspiration: the Overcooked map (João, 2026-12-28): look it up before designing
- [x] (made 2026-12-28, waits for the play test) Kart race: a pure race, no items (João, 2026-12-28). First a small driving test
- [x] (made 2026-12-28, waits for the play test) Laser game, advanced

## Step 6: the normal round
- [x] cells open by button and alone after 60 s, guard doors, guns on the wall, 2 guns per round for prisoners (in the simulator, João has not reported on them)
- [ ] sky table final: roads, cells, stop all games
- [ ] seeds and pots: the secret roads of the prisoners
- [ ] secret ways and the caves under the island
- [ ] falling: ledges, safe time, death
- [ ] last request
- [ ] **(J)** evening with friends. What is boring goes out

## Step 7: the look
- [ ] style: colors, rocks, plants. Which AI and Blender tools, check the licenses
- [ ] one place completely finished, **(J)** loves it
- [ ] all other places, decoration
- [ ] weather that looks good, soft storm shadows, water, sounds
- [ ] models from other maps only as a private demo. All replaced or allowed before publishing

## Step 8: finish
- [ ] vis for a big open sky (it hangs now, recipe of Arcade in `docs/5-lighting-and-builds.md`), frames
- [ ] nav, radar picture, reflections
- [ ] test switches off, commands off
- [ ] second evening with friends, last bugs
- [ ] name, pictures, credits, Workshop

## Already works, keep it
Flying islands (`func_tracktrain`), living roads, wind, mushroom, falling rocks, ledges, 5 kinds of weather, building by code in 12 s and with light in 90 s, simulator.

## Ideas (later)
Surf, soccer, Simon, dodge course on a whale, spleef on clouds, vine race, wind sumo, drawing, treasure island.
