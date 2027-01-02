# The jailbreak map: the fallen monsters (PROPOSAL, 2026-12-28, João has not said yes)

**João, 2026-12-28:** many moving and animated things. The cells are the prisons of monsters that the angels took down, for 1, 2 or 4 people, each with its own design. The round starts in the sky above the jail area, when the guards open, the prisons fly to their fixed place. Many crazy secrets (Moonjail and thorgot's maps do it well). More vertical than usual, **not the same formula as other maps**. Mesmerizing just to look at. Blender models fill the gaps, the map is full.
Everything below that is not in these lines is a proposal. The angel (`../games/hub_jail/HUB.md`) stays.

**The newest layout is number 3, the spiral, right below. `side.png` and `above.png` in `../archive/old_plans` show number 2 and are outdated (João, 2026-12-28).**

## Layout 3: the spiral (2026-12-28, João said yes to a drawing, he has not judged it yet)
![side](../archive/old_plans/spiral_side.jpg)
![above](../archive/old_plans/spiral_above.png)
From far below: `../archive/old_plans/spiral_low.jpg`, from the yard at eye height: `../archive/old_plans/spiral_yard.jpg`.
- **One wide road (400) winds up around the jails**, from the plaza to +1750, almost once around. Five islands on it: Maze +350, Gartic +700, Lasers +1050, Slither +1400, Casino +1750.
- **On the height of the plaza:** Stadium, Colors, Roulette, Jump rope, Longjump. **Under it:** Hide and run in the cave (-1000), the Deep at -2000.
- Jails, two rows of docks and halo as in layout 2. The angel floats over the yard and holds the halo (the picture shows only its place).
- Behind portals: Surf, Bhop, Dropper, Kart, Sky climb, Deathrace, Arenas, Wipeout, Dodge course, Puzzle tower, board games.
- **Checked by `spiral.py`:** no overlaps with the measured sizes, height included (jails as boxes of 800 height). Road at most 13 degrees steep.
- **Seconds from the middle, running:** plaza games 15, Maze 25, Gartic 50, Lasers 60, Slither 70, Casino 95. Too long for a group on foot from Gartic on, so every high island needs a lift from the plaza.
- **Not solved:** the dance of the jails needs a free ring of about 2100 to 3500 around the middle, 1200 to 2900 high, and random places up to 3900. The road (radius 3600, up to +1750) and the high islands stand in it: give them to `danceRound` as obstacles, or lift the dance above them. Fps with everything in one view. Whether the guards can control the road.
- Make it again: `python archive/old_plans/spiral.py`, then `archive/old_plans/spiral3d.py` in Blender (command in its first line).

## Layout 2, with the real jails (2026-12-28, OUTDATED, only the jail docks are still used)
The first drawing gave a jail 170 to 310 units. Measured, they are 490 to 1080 wide, all twelve side by side about 10300. So:
- **Two rows of docks.** The eight jails for 1 and 2 stand at the ring (radius 1600), the four big ones behind them, 450 higher, each with its own stairs between two small jails. `layout.py` searches the angles: nothing overlaps, smallest gap 40 (seen from above, as boxes). View of the guards, flight paths and jumps between the jails are not checked.
- The yard stays 1600 across, as in other maps. The ring around it is new.
- The wings start further out: near games 12 s from the middle, tips 20 s at 250 a second (before 8 and 16).
- Hide and run lies 700 lower, so the way to it goes down between two jails.
- **There are 22 games and 9 places** (old choice, see layout 3). On the angel: quick ones for the whole group (Colors, Jump rope, Roulette, Longjump), longer ones at the tips (Slither, Lasers, Maze, GUEST), Hide and run. All others behind portals. Which ones is João's choice.
- Surf is measured about 15000 x 9600 with its scenery, half of the width a CS2 map can have. It needs a place of its own, checked before all games go into one map.
- `python archive/old_plans/layout.py` (search), then `python archive/old_plans/draw.py` (pictures).

**João, 2026-12-28, second answer:** he likes it, but it has to be made really good and carefully. The jails could also be well designed jails, "we can see which works better". If monsters are the jails, **they must be jailed themselves**: a free monster makes no sense. Secrets must be balanced: if the prisoners easily pick up things, rounds end in 10 seconds. So **three tiers** (below, his idea).

## The story in one line
The angels caught twelve monsters and hung them on the halo. The prisoners served them, so they are locked up with them. **The monsters never get free in a normal round.** One monster was never caught. It is still under the island.

## Jail or monster? Three versions of the Dragon
![dragon](concepts/dragon.jpg)
Rough pictures from Blender (`concepts/dragon.py`), orange = people, 72 high.
| | Good | Bad |
|---|---|---|
| A jail of the angels | clean, easy to see into, one jail works for all twelve | the monster is hardly seen |
| B the monster is the jail | strongest shape inside | bones look dead, so nothing to jail. Every monster needs its own room, walls and collision |
| **C both (my choice)** | the monster is the star, and it is clearly a prisoner: clamps, chains, eyes that watch it. The jail is the same kind for all, so sizes, doors and flight are tested only once | the body hides a part of the view, has to be kept away from the door |

With C there are three jails (1, 2, 4 people) and twelve monsters around them. **Only the door for the people opens.** At the same moment the chains of the monster pull tighter and the eyes look at it. It pulls, growls and breathes, but stays. The seraph eyes are the wardens of every prison.

**João chose C (2026-12-28), but not with this model:** "kinda simple and boring, go crazy with the model". He showed a film quality dragon as the level he wants (only the level, our dragon is our own design). The tier numbers are fine for now. Whom a freed monster attacks is open.

## The new Dragon, sculpted
![head](concepts/dragon_head.jpg)
Pictures from Blender, not from the game. `concepts/sculpt.py` + `concepts/dragon_head.py`: soft shapes melt together (distance field), then scales, folds, belly plates and grooves of the horns are pushed into 1.2 million points. 38 s for one picture.
**In the game since 2026-12-28, João approves:** ![game](concepts/dragon_ingame.jpg) Test map and numbers: `../games/dragon/NOTES.md`.
**Way into the game:** the same shape with about 30000 triangles, and the detail baked into textures (normal, color, dark corners) of 4096. Then bones, so that it breathes and pulls on the chains. Bones are not tested yet.

## The first minute
1. Prisoners start **inside** the prisons, 1700 above the plaza. They see the whole map below them: the best view is the first one.
2. Until the guards open, the prisons **stand still**. Around them everything moves: chains, runes, clouds, feathers, parts of the monster. So people can walk and jump in them without bugs.
3. Guards press OPEN on the terrace (alone after 60 s). Horn, the halo turns. **The jails hang at random places in the sky, new in every round, now they gather to a ring, dance around the plaza and leave it one after another to their docks** (João, 2026-12-28), about 22 s for all. Made in `../games/jails/dance.js`.
4. During the flight the people inside are frozen and go along on exactly the same spot. Riding freely was buggy (João, 2026-12-26). This way is written for the islands, but was only tested in the simulator.
5. In the dock only the door for the people opens. The chains pull tighter, the monster stays jailed, as the look of the plaza.

## Twelve prisons, 28 places
For 30 people with 1 guard for 2 to 3 prisoners, about 20 to 23 prisoners.
| For | Monster | How it is jailed |
|---|---|---|
| 1 | **Eye** | a gold band over the lid, it can only look through a slit |
| 1 | **Lantern moth** | wings pinned to the bars like in a collection |
| 1 | **Crown**, a king without a body | three rings hold the crown in the air |
| 1 | **Mask** | nailed to the back wall, the mouth is locked |
| 2 | **Two headed wolf** | one collar for both heads, they pull against each other |
| 2 | **Spider** | sits on the roof, every leg in its own clamp |
| 2 | **Serpent** | a knot around the columns, the jaw in a ring |
| 2 | **Ram** | horns locked together over the roof |
| 4 | **Dragon** | around the jail, clamps and a muzzle (picture C) |
| 4 | **Titan hand** | holds the jail from below, a ring on every finger |
| 4 | **Kraken** | arms chained to the bars, the body in a glass ball under the floor |
| 4 | **Whale** | the jail hangs under it, harpoons and ropes of light |

**All twelve are sculpted and stand in a gallery in the game (2026-12-28), João has to judge them:** `../games/monsters/NOTES.md`
![monsters](concepts/monsters_ingame.jpg)

**The jails around them, part 1 (ideas, reference pictures, toys inside):** `JAILS.md`

## Four levels
| Level | Height | What |
|---|---|---|
| Heaven | +3000 | warday place, and the moon |
| Halo | +1700 | the prisons at the start. Later in the round empty: a high place for who gets up there |
| Angel | 0 to +700 | plaza, docks, guards, games. The wings go **up** to the tips |
| Deep | -1400 | who falls lands here, alive, and has to find a way up. Guards see that somebody fell, not where |

Ways up: wind streams, lifts made of feathers, climbs. Ways down: jump, slides, holes. Orders stay easy, because every normal game is on the Angel level or behind a portal.

## What moves
| Kind | Examples | Rule |
|---|---|---|
| scenery | islands, rocks, broken statues, whales of cloud, chains, rings, feathers in streams | never stops, nobody can reach it, no collision |
| the angel itself | breathing wings, turning halo, eyes and tails of the monsters | slow, players do not stand on it |
| things people use | lifts, steps, bridges | few, small, tested one by one |
| big moments | prisons come down, the thirteenth monster passes under the island once per round | same for all, players are safe or frozen |

One rule for the eye: the plaza floor and the games stay calm, the sky around them is wild. Otherwise nobody sees the orders and games.
**Idea to test:** many rocks in one Blender model with its own animation, instead of hundreds of single moving things. We never made an animated Blender model before: `.obj` can not do it, FBX can (`docs/11-blender-models.md`).

## Secrets: three tiers (idea of João, numbers are a proposal)
**Rules for all, so that no round ends in 10 seconds**
1. **Nothing in the prison and nothing in sight of the plaza gives a weapon**, except the prizes of the jail minigames (João, 2026-12-28, `JAILS.md`), and those come later. The first gun is at least 25 s of way from the docks. So nobody has one the moment the doors open.
2. **Every round only a part is active**, by chance. Nobody can run the same way every round.
3. **One budget for the whole round:** at most 2 guns from tier 1 and 1 strong thing from tier 2. When it is used up, the other places give small things (health, armor, a smoke, a joke).
4. **Leaving the group is the price.** Every secret is off the way of an order, and takes time while guards can count.
5. **The better the reward, the louder it is.** Tier 1 silent, tier 2 leaves a trace, tier 3 is seen by everybody.
6. Numbers are in one list in the script and it counts how many rounds each team wins. Change numbers, not places.

| | Tier 1, simple | Tier 2, a real task | Tier 3, changes the round |
|---|---|---|---|
| Built / active per round | 12 / 5 | 8 / 3 | 3 / 1 |
| Time, people | 25 to 45 s, one | 60 to 120 s, one or two | 4 min and more, three or more |
| Examples | vent, teleport to another place, hidden buttons in the right order, a pistol lying somewhere | small game for the prize, hard climb to a hidden ledge, things that work together over two places, teleport to the armory | offerings to the seraph, waking the monster, a chain over all levels |
| Rewards | pistol with one magazine, scout with 3 shots (at most one per round), knife, smoke, health, a short cut | a power of a monster with few uses, a rifle with one magazine, armor, armory | see below |
| Guards notice | nothing | a sound at the place, a feather falls from the sky there | the sky changes color, a bell. They can stop it |

**Teleport to the armory** is the most dangerous one: only from 2 minutes on, once per round, one person, and the armory glows for 3 s before somebody appears.

**Tier 3, three ideas, one per round**
1. **Salvation.** The seraph wants five offerings. They come from tier 2, are visible on the back of the carrier, and are lost when the carrier dies. All five on the altar: 20 s of prayer in the open. Then dead prisoners come back once, without weapons, and everybody alive gets one shield
2. **The broken seal.** Three people open the three seals of ONE prison at the same time. **This is the only way a monster ever gets free**, that is why the jails matter. It flies over the map for 60 s and is dangerous for both teams (proposal, João is not sure yet)
3. **Eclipse.** A chain over all four levels turns the sun off. Two minutes of night: low gravity, prisoners glow in the dark when they run, the way to the moon is open. Who reaches the moon has escaped

Small jokes without any use go everywhere, they cost no balance.
What the others do is in `../research/RESEARCH.md`: Clouds (eight hidden parts, helicopter), Moonjail (chains of small events, troll buttons, one random cell with a vent, rocket), Arcade and Undertale of thorgot (new powers for strange actions).

## Order of work
1. João chooses A, B or C: **C**. He looks at the new head
2. ~~Test: bring the head into CS2 with baked textures~~ **done**, almost all of the detail is left
3. **Test: one prison.** The jail for 4 flies from the halo to its dock with people in it. If this is not smooth, the first minute is thought through again. It is the only idea here that can fail badly
4. Test: one animated Blender model (the Dragon pulls and breathes), and the fps with many moving things
5. Block map of the four levels with the real sizes, to walk through. With the places of all tier 1 and 2 secrets, to measure the ways in seconds
6. The Dragon really finished, João loves it, then the other eleven one by one. Games to their places, guards, signs, winners and losers, recall
6. Secrets, 7. filling with models, light, sound
