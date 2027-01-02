# jb_hotel_cs2

**State (2027-01-01): version 2 of the gray building stands and can be walked: `map_workshop jail_sky_games jb_hotel_cs2`.** The old inn with its bell, secrets, armory and infirmary exist. No games in it yet, no real player has been in it. **Next: models and look, start with [MODELS.md](MODELS.md).** The sky map stays as it is (`../sky_islands`), its games are our parts box.

**The look (2027-01-01): rules, tools and a finished test room in `design/DESIGN.md`, to walk through: `map_workshop jail_sky_games hotel_look`.**

![floors](floors.png)
| | |
|---|---|
| `python projects/jb_hotel_cs2/building.py` | the building as numbers: walking test (is every place reachable, seconds from the star) and `floors.png` |
| `bash projects/jb_hotel_cs2/build.sh good` | plan check, map, compile, checks: about 5 minutes, CS2 closed |
| `python projects/jb_hotel_cs2/try_in_game.py` | presses E like a player in the running CS2 and says what worked: inn, bell, well, luggage, dumbwaiter, prize, hidden room, armory, infirmary |
| `python projects/jb_hotel_cs2/script.py` | only the script, 2 seconds, CS2 may stay open |
| `python projects/jb_hotel_cs2/walk.py` | the same building as a 3D page for the phone (`walk/index.html` + `walk/building.json`), published privately as "Hotel walk". Write it again after a change of `building.py`, then publish again |
| `views*.txt` | camera places for `tools/cs2_shots.py`, inside and outside |

**Version 1 was a ring of balconies around a big lobby. João: "too symmetric, too artificial, not truly a hotel".** Rule since then: no middle that everything turns around. Every odd corner has a reason in the story of the house.

## The idea in one line
A grand old hotel is the prison. **You can check in, checking out is the problem.** Prisoners are the guests, guards are the staff, and every minigame is an activity of the hotel.

Not dark, not a ruin: warm light, dark green, cream and brass. The joke is that everybody stays polite. A door that is locked says DO NOT DISTURB.

## Why this can work where the sky map did not
| Sky map | Hotel |
|---|---|
| no reason why games stand beside each other, every way had to be invented | a hotel has a casino, a pool, a ballroom and a cinema anyway |
| long ways: Casino 95 s in the spiral plan | from the star, running: Casino 4 s, pool 5, billiard room 8, ballroom 11, garden 11, sports hall 14, theatre 16 (measured in the plan, no doors, no crowd) |
| open sky: everything is seen at once, our vis build hung | walls and doors: the engine can hide what nobody sees |
| guards needed new bridges and stairs for every game | one staff floor at 224, as high as the guard bridges our games already have |
| finished look before real people had played | gray blocks first, people play, then the look |

## Ideas that were thrown away
1. **Normal hotel with a door for every game.** Works, but 20 doors in equal corridors: nobody finds anything.
2. **Ring around a lobby** (version 1). Good overview, but it looked like an arena, not a hotel.
3. **Horror hotel.** Strong mood, but the study of 16 maps says dark maps are tiring, and guards have to see people.
4. **Every floor another world, all through the lift.** Cool once. Every order then waits for a lift, and we are back at teleports.
5. **Chosen: a real building you walk through, with the lift only for the extras.** From 3 comes one strange floor, from 4 the special floors.

## The building: a house that grew
Real hotels are the model: the [Plaza in New York](https://en.wikipedia.org/wiki/Plaza_Hotel) (an L-shaped plan, a corridor around the Palm Court, a foyer with a mezzanine, the ballroom one floor up, a later annex) and [Raffles in Singapore](https://en.wikipedia.org/wiki/Raffles_Hotel) (wing after wing around its yard). Ideas only, nothing copied.
1. **The old house**, an L on the street: entrance with a canopy, foyer with a mezzanine and the reception, a stair hall beside it (not in the middle), bedrooms on the top floor.
2. Its yard got a glass roof: the **Palm Court**, three steps lower. The star is here, off the middle. This is the jail yard: windows of the gallery and of the staff passage look down into it.
3. **Casino and billiard room** were built on at the back. The **ballroom** is upstairs over the kitchen, with its own foyer.
4. **The annex** follows the bent street, so it stands 10 degrees crooked: shops, tea room, reading room and street bar below, staff on the first floor, guest rooms above.
5. The **theatre** at its end, the **pool** in the yard between, garden and sports hall behind.

| Floor | What |
|---|---|
| +448 | rooms 201 to 218 on real corridors with rooms on both sides, beds for 42. Roof terrace |
| +224 | ballroom. Staff: guard office, armory, canteen, infirmary, beds, lockers, camera room, passage with windows to the Palm Court. Guard balconies in casino, billiard room, theatre, over the pool |
| 0 | everything for guests, kitchen, laundry |
| -448 | cellar, vault, Floor 13, garage, the underground |

### Outside (`grounds.py`, 2027-01-01, João: "I would like an outside too, and let some area for other minigames")
A low wall with an iron fence and stone posts around everything (players see the street but can not climb over). In front: the gate NO CHECK-OUT with the **concierge** in the lodge beside it, the drive with a fountain, parked cars. East: the park with a pond, a small hill with a pavilion and the greenhouse. North west: the orchard. West: a service lane. Two wooden lookouts, 224 high, for guards. Doors outside: foyer, theatre foyer, pool yard, garden (both ends), sports hall, old lift shaft.

**Free plots, for NEW games João wants to invent, not for the old ones.** Flat, empty, sky above (the greenhouse has a roof at 330), a sign at each. Seconds = running from the star.
| Plot | Size | Seconds | Where |
|---|---|---|---|
| A | 1300 x 1400 | 22 | middle of the park |
| B | 700 x 800 | 21 | beside the drive, behind the theatre |
| C | 1400 x 440 | 20 | front lawn, long and narrow |
| D | 1750 x 900 | 21 | end of the orchard |
| E | 1250 x 500 | 18 | orchard, long and narrow |
| Greenhouse | 1300 x 800 | 23 | park, indoors |
| Garage (cellar) | 1700 x 1100, 240 high | 16 | empty too |

### The underground (`under.py`, João: "Underground for *illegal activities*")
Speakeasy, fight club with a pit, black market with stalls, card den, a workshop for false keys, a stash, and the smugglers' tunnel. Empty rooms with simple furniture so far, each can get its own small game.
| Way in | For whom |
|---|---|
| behind the counter of the street bar, to the speakeasy, 13 s from the star | prisoners |
| garden shed in the park, through the tunnel | prisoners |
| cellar > wine cellar > speakeasy, garage > card den | everybody, a raid can come from two sides |


The hatch under the street bar and the panel in the shed are closed, they have to be broken.

### Guards come first (João's review after walking through it, 2027-01-01)
"Practically impossible to play as a CT": too many vents, narrow corridors, escape stairs, random wings. Rules since then:
1. **One place to wake up, one button for all doors.** No random wings.
2. **Staff door only at the armory.**
3. **No teleports with E.** The gate at the concierge is only a gate now. NO CHECK-OUT.
4. **No vents. Other ways are loud and have to be broken** with a knife or a gun.
5. **Few guns for prisoners, all weak.** João's yardstick: Electric Revamp, which already is heavily T sided, has one vent with a scout, one jail with a USP, a P2000 in the garage and maybe one AWP that is hard to get before the guards.
6. **The armory never runs out.**

### The old inn (`inn.py`), where the prisoners wake up
The prison block before it (two equal rows of barred cells) was refused the same day: "doesn't look like a hotel anymore, too simple and symmetric, and don't copy the style of Revamp". **Lesson: take from other maps only how strong things are, never their look or their list of secrets.**
A small inn at a bent lane, older than the hotel. The hotel was built against it, its yard got a glass roof. 9 rooms, no two alike (stable for 11, dormitory for 8, honeymoon for 2 ...), 48 places. Every door opens into the yard, **one arch** leads to the foyer. Guards have a gallery in it, reached from the mezzanine of the foyer, 12 s from their office. There hangs the **wake-up bell, the one button for all doors**. Nobody rings it: the doors open after 60 s.
`python inn_plan.py` draws it and measures what a guard sees: from the bell the whole yard and all 9 doors, but only 19 % of room 2 and 33 % of the stable.
The rooms on the second floor are rooms to look at now (201 to 210). The annex up there is closed: 9 rooms less to search. To open it again: last line of `inn.py`.

### Secrets, guns and balance (`hidden.py`, `jb_hotel_cs2.js`)
- **The old well** in the yard: under its wooden cover it goes down to a tunnel to the cellar, one way only. Everybody in the yard sees who breaks it.
- Cover, hatch, panels and the glass have 150 health: 5 slashes, 3 stabs or about 5 bullets. Every hit is heard, breaking 3600 units far. A guard puts a broken one back with E, never on somebody.
- **Three ways underground that have to be broken open:** hatch under the street bar, panel in the garden shed, loose walls of the labyrinth (garage, Floor 13).

- **The labyrinth** (`labyrinth.py`, João: "more tunnels, like a labyrinth", then "reduce a lot of the dead ends, add only bifurcations"): 123 junctions, 6 dead ends (before: 25), many loops, 5 low holes, under the pool yard and the garden (2900 x 1500). Ways in: a loose wall in the garage and on Floor 13, the stairs under the garden shed. Lamps show the true way.
- **Lost and Found and the hidden room** (`labyrinth.py`): a room full of forgotten luggage, north of the labyrinth. Skull, clock, bottle and candle are hidden in it. Pressed in the right order (another one every round, it hangs in the SPEAKEASY) they open a piece of the north wall. Behind it: only a scout.
- **Lost luggage:** the same suitcase stands in 11 rooms, E opens it, one has a P2000 (13 rounds), every round another one. From one to the next: 49 s on average, all of them 101 s.
- **The casino prize:** an AWP with 3 rounds under glass, 16 s from the inn, 14 s for guards. Breaking it starts an alarm of 10 seconds in the whole house.
- **The dumbwaiter:** kitchen to ballroom foyer and back. E with a gun in the hand sends it, 4 seconds, a bell rings at both ends. One gun at a time, never a person.
- **The scout** (10 rounds) in the hidden room, with the order about 54 s.
- No spare ammo, nothing can be taken in the first 20 seconds, a guard who presses E takes the gun away. One small thing (flash, smoke, healthshot) for every 5 prisoners lies somewhere else every round.
- **Guards** start with 150 health, armor, helmet, M4A4 and Deagle. Prisoners start every round with a knife only.

**Balance.** `python balance.py` measures every way on the real shapes and looks for traps, `python rebels.py` plays thousands of rounds with that:
| Prisoners / guards | rebels win (of all rounds) | if guards had 100 health |
|---|---|---|
| 6 / 2 | 9% | 14% |
| 12 / 4 | 10% | 18% |
| 24 / 8 | 12% | 24% |
| 30 / 10 | 11% | 20% |

Without the luggage it would be about 4%. **It is a model:** ways and weapon numbers are real, how well people aim, follow and dare is guessed (`GUESS`). If 60% of the prisoners join a rebellion instead of 30%, they win 25 to 32%. Do not compare with older numbers, the guesses changed with the map. Only rounds with players show the truth.
Run both again when the inn, the armory or doors move. `python script.py` writes only the script (2 seconds, CS2 open).

**Tried in CS2 by script, walking (2027-01-01):** waking up in the inn, doors, bell, cover of the well and the fall, suitcase, dumbwaiter, prize, hidden room with its order, armory, healing beds, medicine, what guards start with. Not tried: several players at once, bullets against the cover, how loud things really are, whether the doors push people.

### Armory and infirmary (`staff.py`, 2027-01-01)
- **Armory** (500 x 300, first floor, beside the guard office where the guards wake up): no window, the only door for guards in the map, bulletproof glass to the office. 6 rifles, 6 smgs and shotguns, 3 pistols, Zeus, grenades, armor, taken with E as often as somebody wants. Also by a prisoner who slips in behind a guard.
- **Infirmary** (624 x 300): four beds heal 5 health a second for everybody who stands on one. The cabinet has 3 healthshots in a round, one for each person. Open for everybody.

### Few guards (João asked 2027-01-01: "Can 2 guards contain 6 T's?")
Calculated with the fight of `rebels.py`, prisoners with knives only, both guards there: 2 prisoners who start 3 s away win 8%, 3 win 44%, 4 win 83%, 6 win 100% (starting 5 s away: 1, 16, 50, 97%). So guards need distance, one group and doors, not more guns.

### Kinds of rooms (`rooms.py`, `KIND` in `building.py`). Since the inn exists nobody wakes up here
201, 203 twin | 202, 204, 207 double | 205 corner | 206 single | 208, 209 with a balcony over the casino roof | 210 triple | 211, 212 twin | 213, 214 family for 4 | 215 suite | 216 honeymoon suite | 217 presidential suite | 218 bunk room for 4. Which room somebody gets is luck, a bad room is part of the joke.

### Stairs
João found flights that ended 16 units before the landing and had nothing below them. The plan check now has two tests for every staircase: no gap from floor to floor, and somebody can really walk it.

Three staircases: the big one, the back stairs beside rooms 207 to 210, the staff stairs from the cellar to the roof terrace. Halls of games keep straight walls, our scripts need that. Colored lines on the floor lead from the star to the halls.

## The games
| Place | Game we have | What changes |
|---|---|---|
| Ballroom | Colors | the dance floor is the game |
| Casino | Casino | nearly nothing |
| Billiard room | Roulette (people stand on the wheel) | nearly nothing |
| Pool | Wipeout | inflatable course on the water |
| Theatre | Gartic | the painting is on the stage |
| Garden, sports hall | Football, volleyball, ice hockey | nearly nothing |
| Old lift shaft | Dropper | 5600 deep, past the doors of floors that do not exist |
| Vault | Lasers | like in a heist movie |
| Floor 13 | Maze | hotel corridors with equal doors, walls that move |
| Reading room | Chess and the other board games | for people who wait or are out |

The rules and scripts stay. New are the surroundings, colors and sounds. Jump rope, Dodge, Slither and Longjump are left out of the first version.

**Special floors, later, through the lift:** Surf (water park), Sky climb (scaffold on the facade), Arenas (conference floor), Bhop (laundry), Hide and run (the endless corridor), Puzzle tower (clock tower), Kart (garage). Their lift buttons are there from the first day with the sign CLOSED FOR RENOVATION. So the map can grow without changing the building.

## A round
1. **Check-in.** Everybody wakes up in the old inn. Guards start armed in the office.
2. **Wake-up call.** A guard rings the bell on the gallery, all doors open. Alone after 60 s.
3. Through the foyer to the star.
4. **The activities board** in the Palm Court (a flap board like in old stations) shows the order and the game. The line to that hall lights up.
5. Game. Winners go to the VIP lounge, losers to the luggage room. **The bell** calls everybody back to the star.
6. **Checkout** = last request.

## What the prisoners have
Three sizes of secrets, as João decided for the sky map: small ones often, strong ones rare, so that no round ends in 10 seconds.
- **Ways:** laundry chute from the rooms down to the kitchen, food lift, air vents, the window ledge outside. Guards can stand at both ends of each.
- **A toy in every room:** telescope, piano tones, find the wrong picture. Some games of the twelve jails fit here.
- **Hiding:** wardrobes, luggage carts somebody else can push.
- **The big one:** five old room keys, new places every round. Together they call the lift to Floor 13 from the inside, and behind the maze is the garage with the car. Who drives out has checked out.

## "Is this CS2?"
- **The lift:** doors close, the needle turns, the doors open on another floor. Two equal cabins and a teleport to the same spot in the other one. Nobody should notice. **Not tested yet, first technical test.**
- The stripe in the carpet that lights up and runs to the game.
- All phones ringing at once.
- Floor 13: the corridor behind you is another one than before.

## Dangers
| Danger | Answer |
|---|---|
| 32 people on one staircase | the big one is 190 wide, the back stairs start beside the west rooms, the staff stairs are a third way. Test with people |
| too many games again | version 1 has five halls. The next one only when those are fun |
| people get lost, a grown house is harder to learn than a ring | every public way meets the Palm Court, colored lines on the floor, a name over every door. João and the real players have to say if it is enough |
| the grounds are big, prisoners can spread and hide | doors to the outside can be closed by guards when doors come, two lookouts. Decide after the first evening if the grounds are open from the start of a round |
| guards see less than from balconies | windows to the Palm Court, balconies in the halls, camera room. Test with people |
| a lift is a trap for guards | no normal order needs the lift |
| copies of Valve's or other hotel maps | own models. Later we look at real hotels and other hotel maps for ideas only |
| our games look like heaven (marble, gold, feathers) | gold and marble fit a grand hotel, feathers and clouds have to go. Work for every hall, not guessed yet |

## Order of work
1. **Gray building** (version 2 stands). João walks around: sizes, view of the guards, ways. Then doors.
2. **Five halls:** Ballroom, Casino, Roulette, Pool, Theatre with the games we have, still gray around them.
3. **An evening with real players.** What is boring goes out. Nothing is decorated before that.
4. Foyer and Palm Court finished as the example for the look. João loves it or we change it.
5. Garden, vault, lift shaft, Floor 13, secrets.
6. Look of all halls, sounds, light, vis, nav, Workshop.

## Open
- The old lift shaft is only a hall with a ring: the 5600 deep hole of the Dropper is not cut yet.
- Name: one web search found no jailbreak map called jb_hotel. Look again in the Workshop before the upload.
- Everything is made for 32 prisoners' places, the map for up to 30 people like before.
- No real player has tried any of it. The times are running on an empty plan, without doors and crowds.
