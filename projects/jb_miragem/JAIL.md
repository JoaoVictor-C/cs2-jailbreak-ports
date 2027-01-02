# Hotel Miragem as a JAILBREAK map

João, 2027-01-01: "think how we're gonna put secrets and things so this is actually a jailbreak map and not some beautiful thing that's never gonna be played. We have a lot of info from other maps so take it from them."

**Rule for every idea from now on: first what it does in a round, then how it looks.** Numbers: `layout.py` (TILES, GUNS, SMALL, RULES). Seconds on foot: `python gray.py`.

## What other maps taught us, and where it is here
From the study of 16 jail maps (`../sky_islands/research/RESEARCH.md`) and João's own words about balance.

| Lesson | Seen in | In Hotel Miragem |
|---|---|---|
| The first minute is always the same: cells on two floors, an open yard, guards close | nearly all | 12 guest rooms on one wide corridor, ways from it to the lobby and to the empty pool. The police post stands at its end: doors to the corridor, to the gallery of the lobby and to the balcony of the baths |
| Cells open alone after 45 to 60 s | Clouds, Peanut, Umbrella, Quake | 60 s. One button for all |
| Quick games near, long ones far | nearly all | Colors, rope, football 15 to 21 s away, Hide and run, Arenas, Deathrace in the north |
| **Small secrets lead to one big one** (the strongest of all maps) | Clouds: 8 parts, then a helicopter | five animals, then the last boat |
| The theme makes the games | San Palmora | Lasers are in the vault, the maze in the wine cellar, Hide and run at the station |
| Always two ways | Oasis, Overcooked | Palm Court, garden, terrace, salon and cinema make a loop, and so do the two floors of the hotel. The mine has the lift and the old tunnel |
| Only guards press the game buttons | Moti v2, Oasis, Arcade | every big door, the lift at the top, bells |
| Some walls can be broken | Clouds | three, loud: pool drain, brick wall, bars of the boat cave |
| Guards lose people in chains of rooms | Clouds, Quake, VIP in the Mix | three areas are closed until a guard opens them |
| Ts already have the numbers | João about Electric Revamp | 3 weak guns, no spare rounds. Guards: 150 health, armor, M4, Deagle, an armory that never runs out |

## The big secret: JOGO DO BICHO
The old animal lottery of Rio, 25 animals. It fits 1946, and a hotel whose casino was closed yesterday.

1. The map has five areas: hotel, lake, north grounds, casino level, mine. Each has three small boards. **Every round one board per area shows an animal**, the others show "- -".
2. A prisoner presses E on it. The counter hangs in the Midnight Club, guards can read it too.
3. **3 animals:** the drawer under the counter opens (pistol with 13 rounds).
4. **5 animals:** the gate of the boat cave opens. Who starts the engine has to survive 20 loud seconds on the boat. A guard stops it with the same button.
5. Who is on board has checked out: on top of the Sugarloaf, without weapons, above everybody.

**Why this works for a jail:** three areas are closed by guards, so nobody can finish it alone in the first minute. Animals are found **during** the orders, while a game is played at the station or in the vault. Every order becomes interesting, also for people who are out of the game.
**What guards can do:** a guard who finds an animal hangs it up somewhere else in that area (E). They read the counter and know when to watch the boat.

## Guns for prisoners
| Gun | Where | Price |
|---|---|---|
| USP, 12 rounds | tackle box in the boat cave | 29 s away, or through the drain: loud, guards are in the club at the same time |
| P250, 13 rounds | drawer in the club | three animals |
| Scout, 5 rounds | glass case at the end of the vault | guards must open the vault, glass has to be broken, 10 s alarm |

Small things (flash, smoke, healthshot): one for every 5 prisoners, every round at other places, nothing in the first 20 seconds.

## The ways of a rebel
- **The pool drain** (the only vent): 5 slashes, heard far away, then a fall into the boiler room. It leads to cellar, club and boat cave, but the door back up opens only for guards. To get out: break the bars to the lake, loud again.
- **The brick wall** at the end of the wine cellar: an old tunnel down to the mine.
- **The laundry chute:** guest floor to laundry, one way, no noise.
- **The open rooms upstairs** (202, 205, 207, 210, 212, 213, 215, 217): places to hide, no gun inside, every one has one door.

A guard puts drain, bricks and bars back with E.

## How a round can go
1. Wake up in the guest rooms, a guard opens them, everybody into the empty pool or the Palm Court.
2. First order near: football, rope, Colors.
3. With many guards: open ONE more area (north, casino level or mine). Few guards: stay at the hotel and the lake.
4. BIG BELL in the police post: everybody hears it, ALL TO THE PALM COURT.
5. Last request: cable car to the Sugarloaf.

## Parking places for games
`GAMES` in `layout.py`: middle and real size of all 19 games. `world.place()` of the sky map can put a finished game map exactly there. `gray.py` fails if a game does not fit.
**Five halls are free for new big games** (`BIG`, each at least 1900 x 1800, our usual game is 1600 x 1600): cinema, fairground, circus tent, engine shed, gem cathedral. The ice cellar (1800 x 1500) is for a smaller one.
Not solved: Surf (its three courses side by side need about 12000 x 7600, the cave has 6800 x 6100: one course above the other).

## Later, not in the gray version
- WINNERS and LOSERS places for every game (Moti, Electric), signs all of one kind.
- Warday places for guards: vault, station, carnival hall.
- Toys without any advantage: piano in the salon, telescope on the terrace, phones that all ring.
- A small game in the guest rooms while everybody waits (Arcade).
- What the winners of the boat get, if "out of the round" is too little. João decides after the first real round.
