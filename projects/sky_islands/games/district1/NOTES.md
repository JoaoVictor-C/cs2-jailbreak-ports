# District 1: the sanctuary (block map to walk through)

Started 2026-12-29. João's problem: the minigames only worked with a teleport and a small waiting room, there was no place for guards and prisoners to walk.
His rules: natural, not symmetrical, inspired by JB Clouds (isles, flying things), **nothing human on this plane** (no houses, no city). Simple marble and gold first.
Plan and drawings: `../../design/district1*` (the pictures there still show houses, they became the shrines and halls).

    bash projects/sky_islands/games/models/build_models.sh sanctuary meridian   # first setup or kit change
    bash projects/sky_islands/games/build.sh district1          map_workshop jail_sky_games district1

| File | What |
|---|---|
| `build_district1.py` | the land: isles from outlines (`slab`, `rock`), bridge of the guards, shrines, halls, chapel, garden, sky |
| `hall.py` | the hall of the sleeping angels, armory |
| `plaza_ground.py` | the plaza with the jails |
| `fields.py` | where the four games are, their desks, where losers stand |
| `fit.py` | takes only the FIELD of a finished game (its own builder runs without terrace, sky and rock) and wraps its script as `d1_GAME.js`. The games are not changed |
| `district1.js` | who falls between the isles comes back, the dead come back after 3 s (test map) |
| `district1.sim.mjs` | all scripts together on a fake server |

## Art direction, 2026-12-30

João's goal for the whole map and its games is to make them feel like a world of their own inside CS2. Judge the view from the street first. At each entrance, leave enough sky and open floor around the thing a player should notice. The well and its suspended angel own the plaza, the seraph owns the stadium, and the empty bed breaks the rhythm of the armory.

- The sanctuary uses limestone underfoot, brighter marble for architecture and gold at points of interest. Keep the game colors legible. District materials and spaced groups of foliage live in `sanctuary.py`.
- Keep the middle of each route open. Use planted edges and shade to frame a view. Avoid placing a copy of the same prop on every empty patch.
- Review from the existing camera positions in `../pictures/district1.txt` and `../pictures/district1_arena.txt`. Images 1 through 10 document earlier builds. Images 11 through 14 show the December 30 build.

## Stairs and walking routes

Use `../pictures/district1_routes.txt` for close views of the stairs, the two ends of the west bridge and the arena approach. The earlier pictures in this folder document previous builds.

- The west court, town, plaza and arena share a single perimeter. On a new connection, join the level surfaces before drawing the wall. Keep explicit openings at the docks, ramps and secret routes.
- With a finished floor at each end, a flight with N vertical rises needs N minus one treads covering the entire run. Guard stairs have stone sides. Check the approach from below and the exit onto the deck.
- Leave room for both the base and the capital of a supporting column. A center point on a safe floor can still leave half the base on a stair. Check game models inside the district too. The old west Colors sign crowded the stair. The Lasers desk now stands in a recess off the through route.
- For a local solo check, wait until the flying jails land and the player can walk, then run `python projects/sky_islands/games/district1/stairs_test.py` with CS2 in front. This moves the tester. Optional route names select individual flights, e.g. `west chapel gallery`. It walks in both directions without jumping and checks the final position and height.

## How a game works here
- The field is part of the street. Without a game everybody walks over it.
- **Who stands on the field when a guard presses START plays.** Prisoners play, guards only if no prisoner stands there. Everybody else stays where he is.
- Who walks into a running game is put beside it. Losers go back to the street beside the field.
- The desk only works for guards, if there is one anywhere on the map. Every game has one on the street, Colors, Lasers and Dodge also one on the guard bridge.
- Walk + E, then R: out of the game.

## Armory of the guards: the hall where the angels sleep
João, 2026-12-29: "a proper armory, a really big one, it is where the angels sleep". `hall.py`, 936 x 1500 and 630 high, on its own rock north west of the guard bridge. Models: `../models/set_sleep.py` (bed, three sleepers, the fallen one's things, sword).
- **Twelve angels sleep here, one for each stone in the hall of names (I to XII).** Halo on the hook above the bed, the weapon on the stone beside it. **The thirteenth bed is empty**: black feathers and a broken halo. The thirteenth stone outside is empty too. A place for a later secret.
- Guards spawn in the middle aisle. The gate goes up for guards only (nobody plays guard: for everybody, for tests). E takes the gun: M4A4, M4A1-S, AK-47, AWP, Scout, AUG, MP9, Deagle below, P90, XM1014, FAMAS, USP-S on the gallery.
- Balcony over Colors through the door in the east wall, stairs to the gallery in the south west.
- **One secret way for prisoners** (rule of `../../PLAN.md`): ring of feathers, two stones, the broken window in the north, onto the gallery. All prisoners together take at most 2 guns per round (`GUNS_FOR_T`).
Guns on the wall need `g.prop(...)`: a plain `prop_dynamic` with a weapon model is deleted by the game ("has propdata").
Rule of `design/DESIGN.md`, not settled here: the first gun for prisoners at least 25 s from the docks. It depends on where the monster jails land.

### The weapons: twelve floating shrines (João, 2026-12-29: "the weapons look kinda ugly, make it really mesmerizing")
- Every gun floats, bigger than real, in front of a window with a rising sun. Two golden wheels turn in the window, a ring of feathers turns around the foot, golden dust falls. All of it are `func_rotating`, no script per frame.
- Somebody comes near (150): the wheels turn faster, the gun slows down so that it can be looked at, a soft sound. Taken with E: a burst of light, the gun grows back in 1.2 s.
- E works from 180 units, aimed at the gun or at the stone below it (130 was too short: a player in front of the stone is about 136 away. Found in CS2, the simulator did not show it).
- Sizes of the guns are measured (`SHAPE` in `hall.py`). The thirteenth shrine is dark and empty.

## The plaza, west of District 1: the heart of the map
`plaza_ground.py`, outline and check of all sizes in `../../design/plaza.py` (`plaza.png`). Made while João was away ("continue building the map"), **not judged by him**.
- **Twelve docks with the real jails** (finished models of `../jails`, only read). Eight on the ground, four big ones 450 higher with their own stairs. Same order as `archive/old_plans/layout.py`, turned so that the wide gap looks to District 1, then moved by hand: nothing is on a circle. Gates carry I to XII, like the hall of names and the beds.
- **The well of the thirteenth:** the monster that was never caught. An eye looks up from the bottom (1000 deep), four golden rings turn over it, five chains, one is broken. Broken bridge over it, the gap is a jump of about 105. Who falls in comes back to the plaza.
- The great angel floats over it with the halo. Round steps to the upper part (+96), a sun in the floor where everybody has to stand, a fountain, lawns, a ruined row of columns.
- **Guards:** terrace with OPEN ALL JAILS and a telescope, own bridge from the armory. The button starts the descent sequence early. Otherwise it starts after 15 seconds (`CELLS_WAIT`).
- Prisoners wake up in the jails (28 places), guards in the hall. From the nearest dock (Whale) it is about 27 s on foot to the first gun (measured on the plan), the rule says at least 25.
- The gate in the north leads to the arena.

## The arena of the angels, north of the plaza (2026-12-29)
João: "I'm not at home to test, build other district". Made alone, **not judged by João yet**. `arena_ground.py`, plan with check of all distances `../../design/arena.py` (`arena.png`), the games in `fields.py` and `fit.py`.
- **Stadium** in a bowl 160 deep: nine marble rows of 16, so everybody can walk up and down everywhere and watch. A stone loggia stands on the north rim, clear of the stairs and the broken northeast edge. Football, volleyball and hockey, unchanged. Who stands on the field when a guard presses START plays. The two gates in the south are open while no game runs.
- **Slither** on the hill in the west (+96), ring with three ways in. Who stands on the ring plays.
- **Longjump** in the east (-96), two banks with doors in their backs, glass closes them during a game. Who falls is brought back.
- **Loop:** forecourt, Longjump, far bank, north crossing, north rim, bowl. Nothing is a dead end except the hill.
- **Guards:** bridge at 192 like everywhere: gallery over the south rows, lookout at Longjump, stair to the hill, pulpit at Slither. Each game has a desk up there and one on the ground.
- On foot from the gate (from the plan): Stadium 3.5 s, Slither 11 s, Longjump 12 s.
- Fitting a game of another addon: `make` in `fields.py` writes its materials, models and sound events into `jail_sky_games`, `common.sound_events` is made for that, `build.sh` compiles the ball. `classic.py` changes the addon when it is imported, `fit.field` puts it back.
- Tests: `pictures/arena_play.py` (real: stands on 21 places, walks 8 ways, falls), `pictures/district_play.py OUT stadium slither longjump volleyball hockey` (real start), views in `pictures/district1_arena.txt` (own file: `pictures.sh` has no time for more than 54 views).

**State of the arena, 2026-12-29:** last build ok, 120 checks of the simulator ok, 0 missing files, 67 small flickering places (mostly thin gold on marble). In CS2 with one player: all nine games of the map start (football, volleyball, hockey, Slither, Longjump and the four of District 1), 21 places stand at the planned height, 8 walks and the fall into the broken part work. The old walk to Longjump ended on a column foot. The December 30 route pass moved the supports away from the steps.
Fps in five arena views, no vis: 66 to 72 on average, graphics card 8 to 11 ms, with the same 550 ms stalls of the unattended PC. **If CS2 is not in front it nearly stands still:** a player does not fall or walk. `tools/fps.py` brings it to the front, then test again.
**Not tested:** more than one player, playing a game to its end here, guards against prisoners, the jump over the broken part, how it feels.

## The desk of the guards and its menu (João, 2026-12-29: "Can you improve the config table? It looks kinda bad")
- **Desk:** an open book held by two wings, with halo, quill and ribbon: `models/set_desk.py`, shape of the book in `models/desk_shape.py`, the painted pages in `heaven.desk_picture`, laid onto the book by `heaven.desk`. Every game that calls `h.desk` gets it with its next build. The middle is still at z + 42 (`MAP.desks`).
- **Menu:** `ui.LOOK`, added by `ui.clean` to every game with a settings menu. Solid, because the bright pages shone through the old one. A line stays 58 high.
- Seen in CS2: the desk in 5 places, E opens the menu at Stadium and Colors, page PLAY. **Not seen yet:** the halo at its new height (54, it covered the board at 64; CS2 keeps an old model until it is started again), the pages ADVANCED, MODIFIERS and COMMANDS in the new style.

## Opening flight and assembly areas, 2026-12-30

The 28 T spawns are still authored on the docks. On round start, `district1.js` moves each jail into the sky, picks up prisoners at its spawn points and lets them look around. Guards stay on the ground. The automatic launch delay is 15 seconds for this test map. The flight takes 22 seconds. The group rotates for 12 seconds, then the jails descend one at a time with overlapping landings. The doors open together. In a guarded round a prisoner must wait another 25 seconds to take a weapon from the armory. The two-weapon limit is shared.

District 1 uses its own flight path. The standalone `jails/dance.js` assumes every dock is at height zero. Here the docks are at 0, 96 and 450. During rotation each jail keeps its horizontal distance from every other jail. During descent the footprints stay fixed above their docks. Recheck the swept volume if adding tall landmarks or moving docks.

See [the layout plan](../../design/REGROUPING.md) for the eight stops. Keep the west court, arena approach and chapel landing clear of props. The sun and the chain hall already have recognizable landmarks.

- `node projects/sky_islands/games/district1/district1.sim.mjs` checks the generated scripts, including seats, late joins, reset, landing and armory access.
- `flight_test.py` restarts a **solo local** round and samples one passenger through landing. Run with the map loaded and CS2 in front.
- `regroup_test.py` moves the local tester through six columns and five rows at each stop after landing. This checks standing height one position at a time. It cannot verify a crowd, visibility or whether players find the routes intuitive.

### Verification on Joao-Victor, 2026-12-30

The lit test build passed 133 simulator checks, the map round trip, 195 referenced files and 19 lighting files. The surface checker flagged 55 possible overlaps, mostly gold trim against marble. In CS2 a prisoner landed at Spider (+96) on the first pass and Whale (+450) on the second. All 150 individual standing checks passed on the second build. Multiplayer headcounts and guard sightlines still need a group.

## Still separate

The in-cell games and individual random flight paths are in the `jails` test map. The larger multi-island secret progression, navigation and final visibility build are still pending.

## State 2026-12-29
Built (3 minutes, `pictures/pictures.sh district1 OUT`), 75 checks of the simulator ok, 0 missing files. In CS2 with one player: all four games start (`pictures/district_play.py OUT`), the gate of the hall opens, an AWP was taken from its stone. No script problem.
Fps on joao-victor in runs without a stall: hall 108, gallery 156, square 143. Stalls of about 550 ms came in Colors just as often ("QueuePresentAndWait ... without a present event"): the screen of the PC nobody sits at, not this map.
**João approved the look and the layout of the streets from pictures (2026-12-29). Not judged by him yet:** the hall of the sleeping angels, both secret ways.
Not tested: real players walking, guards against prisoners, the jumps of both secret ways (only the gaps are measured: 26 to 50).
Secret ways: 1. behind stone I of the hall of names, stones in the clouds below the rope, up to the garden. 2. ring of feathers to the broken window of the hall. Pictures: `pictures/4_secret_ways.jpg`, `pictures/5_hall_of_sleep.jpg`.
**The plaza is the heaviest place:** 9 to 10 ms of the graphics card per view in the last build (13 to 15 in the view from the road before), without vis. Things in the hall and small things in the jails are not drawn from far away. `pictures/plaza_play.py OUT` tests it for real: wake up in a jail, button, fall into the well.

## Route verification 2026-12-30

The test build passed 133 simulator checks and found all 189 referenced files. One player walked up and down all 13 routes in CS2 without jumping (26 passes with `stairs_test.py`). Group movement still needs a multiplayer check. The surface checker flagged 58 possible flicker spots, including thin trim against marble. The test build skips visibility and navigation.

See pictures 15 through 20 for the arena, chapel, gate, west stairs, Dragon and gallery. Images 16a and 18a show the desk and sign before their moves during this pass. The camera list is in `../pictures/district1_routes.txt`.

## Sanctuary masonry, 2026-12-30

The source is `../models/set_sanctuary.py`. Generate the sanctuary group before rebuilding the district on another PC. The normal full model build includes it. `Sanctuary.blend` is an editable snapshot with packed textures, object assets and a hidden collision collection. Changes in that file do not flow back into the generator. To refresh the snapshot from the games directory, run Blender with `-b --factory-startup -P models/sanctuary_library.py -- ADDON_CONTENT district1/Sanctuary.blend`.

* The origin of a gateway is on the ground halfway between its piers. Local +X points toward the jail. Roman numerals are map text on the inward plaque. The dock spring line is 148 above grade and the number sits one half-span higher. Only the two district entrances have the compass above the arch.
* The arch has nine convex collision segments. Each pier has separate foot, shaft and capital hulls. The small reliefs and finials are decorative. Stair caps follow the rise and run from the lower end. The existing stone stringer provides collision. Keep both model dimensions and the corresponding placements in sync when changing flights.
* Use `../pictures/district1_kit.txt` for the new views. In a running solo test after the jails land, use `python stairs_test.py` for stairs and `python stairs_test.py --gates` for archways. Each test walks both ways.

Verified 22 compiled models (0.53 MB), 19 used in the map. Pictures 21 through 26 show this build. The simulator passed 133 checks, the map round trip passed and all 208 references and 19 lighting files checked out. The existing 58 potential surface overlaps remain. The compiler renamed duplicate bones in the static models. After a solo round restart the player walked both directions through 14 gates and along 13 stair routes without jumping. If the player stays at the starting coordinates even on open ground, restart the round and let the jails land before testing.

## Meridian, 2026-12-30

`../models/set_meridian.py` builds 14 objects, independent of the 22 sanctuary pieces. Recreate the packed Blender library using the command above with output `district1/Meridian.blend` and a final `--meridian` argument. The models exported for CS2 are built from Python. Editing a library does not change the game.

`meridian.py` defines the two garden chambers, their clues, the southern clock, sky and waterfalls. The script is included in `district1.js` at generation time. The clock is a round indicator. Its hand waits at the missing hour, sweeps a turn as the jails descend, then advances a quarter turn on release and continues ticking. The rings move independently. The moving scenery is non-solid. Area sounds use short positional CS2 events. The darker foundation courses, limestone and aged stone materials are local to this district.

### Observatory solution for testers

Follow the stepping stones under Rope towards the garden. Their dot groups are repeated on the tablet by the landing. Face east at the garden wall and use the panels with E in order II, I, III. A wrong entry resets the sequence. In the first chamber compare the broken dial on the west wall with the choices opposite it. Select VI. The observatory overlooks the falls. XIII refers to the empty bed in the armory. No guns or team privileges are granted. Progress is shared and both sliding panels remain open until a new round.

For a solo local session run `python flight_test.py` first, then `python observatory_test.py` on closed seals, then the stair, gate and regrouping checks. The new camera positions are in `../pictures/district1_meridian.txt`. Keep the old viewpoints available for comparisons.

The final test build passed 142 simulator checks including the early update before round start. All 224 file references and 19 lighting files passed. There were 58 potential overlapping surfaces after separating the foam and water. The compiler reported missing shared detail_prop_types and no lightmap resolution volumes. This build excludes nav and visibility.

The solo test followed Whale down to the assigned dock, verified both seals before and after solving, and walked 13 stairs both ways. All 150 standing positions were clear. The new `stones_test.py` landed all nine jumps individually with a reset at each starting point. A continuous run, group movement, subjective audio balance and a full multiplayer round still need a playtest. Pictures 27 through 36 show this version.

## Open courts, 2026-12-30

See ../../design/REGROUPING.md and pictures 37 to 40. The new positions of Slither, Longjump and Lasers leave three extra courts clear of game triggers. The arena perimeter originally left a four-unit strip across the stadium stairs. The extra cut removes it.

The compiled test build passed 142 simulator checks, 224 references and 19 lighting files. 59 possible surface overlaps remain, including one at the feather bridge. In solo CS2 the three new courts passed all 117 standing samples, and the three moved stairways passed both ways. All four crossing routes passed both ways, with one sideways deviation on the Bank return before a successful repeat. Verify this with a group.

## Courtyard gardens and north crossing

Hill has two planted edges and a bench. Bank keeps planting on the north edge only. East has a short colonnade, hanging light and bench. Each formation reserves 590 by 406 units, plus a 32-unit buffer to the garden footprints. The Stadium wing walls, giant seraph and loose feathers are gone. A loggia stands behind the scoreboard. The north crossing retains its 110-unit path with two additional basalt margins.

Views 41-45 in pictures/ were captured with ../pictures/district1_gardens.txt. The test build passed 142 simulations, 224 references, 19 lighting checks and VMAP validation. 58 possible surface overlaps remain. Solo CS2 passed 117 standing samples and all 16 directions of stairs_test.py --courts, including the four spans tested individually. The first flight check ended at the plaza recovery point. The next flight reached Whale but the player moved after release, so exact landing remains unverified.

## Dock and walkway repairs

The old gate test ended 35 units short of the dock. The fixed island can continue another 26 units beyond it. EXITS now cuts through the full wall and the gate tests extend 104 units onto the landed gangways. The gallery spans overlap the platform before its rail is generated. The armory and terrace share one guard walk. Keep the broken northeast rim clear of floating curb remnants.

With the jails down, run python district1/stairs_test.py --gates from games. All 20 routes passed both ways in solo CS2, as did west, terrace, gallery and chapel stairs. Serpent spawn through landing passed. The first ten views in ../pictures/district1_rails.txt cover walkways. Repeat the jail views after landing. See pictures 46-53.

## Surface audit

The garden paving now begins at z=0. Its former side face at x=1480 occupied the same plane as the ivory island wall between y=-950 and -868, z=-8 to 0. A gray patch beside Jump Rope changed with viewing angle. See pictures 54 and 55 and the repeatable views in ../pictures/district1_surfaces.txt.

The default scan fell from 58 to 57 face pairs. Of these, 53 face down (32 fountain base, 16 Longjump corner bases, four Stadium gate feet and one Rope edge). Two are inside the Hill stair/deck joint. Two Stadium row trim reports come from nearly parallel, separated faces grouped by rounded normals. No player-visible flicker reproduced for these in the tested views. Recheck if the surrounding geometry changes.
