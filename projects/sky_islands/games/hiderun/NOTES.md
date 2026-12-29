# Hide and run (test map `hiderun`, addon `jail_sky_games`)
Load: `map_workshop jail_sky_games hiderun`. Build: `bash projects/sky_islands/games/build.sh hiderun` (CS2 closed). Only script and screens: `python projects/sky_islands/games/hiderun/build_hiderun.py --script`, then `mp_restartgame 1`. Test: `node projects/sky_islands/games/hiderun/hiderun.sim.mjs` (about a minute, all parts side by side. `SEED=5` repeats, `PART=3` runs one, `SHOW=1` shows every check).

**State 2026-12-27:** version 3 with the melody, built 2026-12-27 14:16 (simulator 216 checks ok), pictures taken before the melody (182 fps from above, 336 from the start in version 2). At every start the console shows `HIDERUN AWP through cover: hand 0/6 ...` (CS2's own TraceBullet, 0 = nothing gets through). João played version 2 (wings, clockwork, columns, light, falling floor): "overall good", columns too hard because of the angel, gear walls and wings could be shot through, "fix these and build the others". Version 3 does that. João tested the bullets in version 3: "I tested it and it is good", then asked for a real melody. It is in the last build.

## The game
Prisoners run through five zones to the angel, snipers stand on the balcony under it. The lane is 1200 x 3000, made of slabs that hang over the clouds.
**Zones** (600 long, seven kinds, five of them in every round, who was away comes next time):
| Zone | What moves | Hide |
|---|---|---|
| wings | 4 posts with two wings each. Closed 2.6 s, open 2.6 s, the two rows take turns | behind closed wings, run straight on when they open |
| clock | two gears turn against each other, 3 walls on each, always facing the angel | walk along behind a wall (103 units per second) |
| columns | 8 columns in three rows. Six shake 1.4 s (red shade shows where), fall over, lie, sink, come up again. The two in the middle always stand | one person behind a standing one, a group crouching behind a lying one. Under a falling one: 25 damage |
| river | 6 boats with sails of feathers go to and fro on three streams, about 100 units per second | walk along behind a sail |
| halos | 4 big rings with a marble shield roll across the whole lane, up to 163 | run along behind one |
| organ | 18 groups of pipes, every second one is up. The rows play Ode to Joy (Beethoven, free for everybody) in turns, one bar each. With the first note of its bar the other groups of a row come up, .9 s later the old ones (they blink) go down. The group that has the note hops | step one to the side when your row begins to play |
| storm | 11 stones. A circle blinks 1.6 s, then lightning: 25 damage, the stone is gone for 5 to 8 s | behind a stone, leave the circle |

- **Wings of the angel:** right before the finish two wings swing down over the whole width, 2.2 s shut, 4.2 s open. Never on somebody, open for good when the last zone falls.
- **Floor falls** (setting): zone after zone into the clouds, red for 3 s before. Not in "there and back".
- **Light beam** (setting): a cone from the halo looks for runners. Whom it finds shines for 2 s, the angel aims faster at him.
- **Cloud bank**, the angel as sniper, bots, and the guard gets his rifle back: as in version 1.

| Mode | |
|---|---|
| classic | one run |
| there and back | touch the angel, then back to the start, double time |
| red light | snipers can hurt only while the light is red (halo, strip, lamps, screen) |

- **Who shoots (2026-12-28):** in the hub everybody was a prisoner, so the angel always shot. Now the hub knows the real team: guards shoot. SNIPERS "who starts": the one who presses START. Nobody of team CT: the angel. Sniper and runner of the same team: friendly fire is on while the game runs.

## How it works
- All solid boxes stay straight (never turned), so `COVER` is a list of boxes: `sees`, `blocked`, bullets, bots and the simulator use the same list.
- What you see and what is solid are two entities (`NAME`, `solid_NAME`). `solid_NAME` is two func_brushes with one name, player clip and block bullets: both in one gives "solids and clip brush contents ... not well supported". Thin turning pictures (gears) need `physics="none"` in every part, or the build stops. "Away" = 3000 below, nothing is switched.
- `shove`: a wall takes along who stands in its way (speed of the wall + 30). If he is still there, the gear stops before the wall is in him. Wings never close on somebody, columns do not come up under somebody.
- **Bullets, what went wrong:** `toolsblockbullets.vmat` (core) is only like concrete, an AWP goes through 24 units (gear walls 24, wings 18, columns 66 held). `toolsblockbullets_cs.vmat` has the surface `blockbullets` (penetration .01, see `scripts/surfaceproperties_game.txt` in csgo/pak01). The script checks too (`behind`): a hit on cover in the same moment, the line of the aim, the whole body. The old check was wiped by `OnGunFire` if that came after the impacts.
- `runRows` moves boats and halos, `rise` brings pipes and stones up and down. `game.force = [five kinds]` fixes the lane (tests).
- `bots` runs before `lane` in the tick, or the bots would undo the push.
- Every game writes one line `HIDERUN ...` into the console (shots, hits, safe, time, zones), the board shows the last six.
- **A `//` comment in the middle of a long line switched off the rest of it here too:** the gears stood still.

## Balance in the simulator (bots, a hit takes 50)
| | safe |
|---|---|
| 10 runners, 1 sniper who hits 45 % | 83 % |
| 9 runners, 2 snipers, 45 % | 70 % |
| 9 runners, 2 snipers, 70 % | 40 % |
| 10 runners, the angel (aims 1.35 s) | 78 % |
| red light, 2 snipers, 45 % | 85 % |
| there and back, 2 snipers, 45 % | 63 % |

Hits by the angel per minute in a zone: columns 2.8 (version 2: 6.4), wings 4.0 (5.8), storm 2.7 with lightning, clock 2.0, halos 1.9, river .3, organ .2. River and organ may be too easy.

## Only the game can show
- Does the push of a wall feel gentle? Does anybody get stuck? The simulator has only simple collision.
- Is the cone of light pretty or in the way? Is the falling floor smooth, and does it take people with it?
- Do the bots move? Does a guard get the right rifle back?
- Frames: about 30 things move at the same time.
- `core.js` sets `sv_jump_precision_enable`: CS2 refuses it ("DISALLOWED WORKSHOP CONVAR"), harmless, but it does nothing.

## Later
In the hub the lane begins 660 wide at the golden gate and gets 1520 wide: this one is 1200 everywhere, so the robe or the lane must change.
