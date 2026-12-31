# The classic games of the jailbreak map (plan of 2026-12-28, João: "yes, start with football and the stadium")

**João, 2026-12-28:** the map also needs football, volleyball, ice hockey, dropper, surf, bhop, longjump, maze, gartic, roulette and casino. They "don't need to be as crazy as the others".
**All eleven are built (2026-12-28), João: "I cant test right now, do the others". Nobody has played them yet.** What was really made stands in `GAME/NOTES.md`, this file is the plan. All sizes, times and chances are first guesses until somebody plays them.

**So for these games:** known rules, clear to read, quick to start. **One** special thing each, no more. Marble and gold of `heaven.py`, simple models. The usual desk, F card, winners and losers places and RECALL.

## Four places instead of eleven
| Place | Games | Why together |
|---|---|---|
| **Stadium** | football, volleyball, ice hockey | one field, one stand, one scoreboard. The floor changes: grass, sand, ice |
| **Sky courses** | surf, bhop, longjump, dropper | same timer, checkpoints, best times and falling back |
| **Fortune hall** | roulette, casino | same wheel, same chips |
| **Own places** | maze, gartic | the maze needs a view from above, gartic a big canvas |

The catch of the stadium: only one of its three games at a time. A guard normally runs one game anyway.

## Stadium
Field about 2400 x 1400, stands on both long sides, about 2 to 12 a side. Teams are made by the desk (half and half, or by the guard). No player models are changed: team = glow and a name color.

| | Football | Volleyball | Ice hockey |
|---|---|---|---|
| Play | run into the ball = dribble, E = up, left = shot, right = long ball, header | the ball flies in a calm curve, a **ring on the floor shows where it lands**. Stand there, E = pass, jump and E = smash | everybody slides, the puck stays flat. Run into it = take it, left = shot, right = pass |
| Special thing | goal: the whole stadium lights up in the team color | smash leaves a trail of light | the walls (boards) bounce, so shots over the corner work |
| Modes | match, penalties, golden goal | 3 touches a side, king of the court, all together keep it up | match, 3 against 3, two pucks |
| We have | the football of Electric Revamp, played by João, with all its numbers (`docs/4-scripting.md`) | `undertale/extras/arena.js`: four squares, never played with people | a slippery floor by script (Wipeout, Arenas), not reported by João |
| New | goals, match clock, walls that keep the ball in (no throw-in), own ball model (the old one is by another author) | ball by script, net, touches | puck by script, goalkeeper area |

- **Football keeps its physics ball.** It is the one thing here João already likes.
- **Volleyball and hockey get a ball calculated by the script** (`ball.js`, shared). Then the landing ring is exact, and no ball gets stuck or flies out.
- Losers: damage from the menu (none, 25, 50, deadly), as in every game.

## Sky courses
One shared file for timer, checkpoints, best times, three difficulties, and back to the last checkpoint after a fall.

| | Idea | Special thing | Risk |
|---|---|---|---|
| **Surf** | 3 courses, 30 to 60 s. Ramps built the proven way: own hulls in a `func_brush` (`docs/7`) | the ramps are ribbons of light between the clouds | João must surf one ramp first, then a whole course |
| **Bhop** | 3 courses, hold jump = auto bhop. Hard: without auto | blocks light up when you touch them, on hard they fall after you | low |
| **Longjump** | a row of lanes side by side, the gap grows every round. Who falls is out, the last one wins | the distance of every jump stands in the air where you land, the best one stays as a gold line | the right gaps: measure with João, not guess |
| **Dropper** | everybody falls at the same time through a shaft full of obstacles, water or a cloud at the end. 3 shafts | the parts move, and the shaft goes through the levels of the map, from Heaven to the Deep | the falling speed must be limited, or nobody can react |

- **Dropper in the big shaft depends on the four levels of `../design/DESIGN.md`**, which are not decided. It works as an own island too.
- Longjump is the quick game for the whole group. Surf and bhop are for free time and races.

## Maze
- About 12 x 12 fields, made new by code every round, always solvable. Walls come out of the floor.
- **Special thing: some walls move every 30 s**, never onto a player. Before that they blink.
- Guards look from a bridge above and see everybody.
- Modes: first to the middle, find the exit together, **hunted** (a guard or a computer Minotaur is inside).
- We have the maze of Arenas: made by code, but it does not change, and João has not reported on it.

## Gartic
- One big canvas, the drawer picks 1 of 3 words, the others guess. Undertale has painting (played by João) and "Draw and guess" (not tested with several players).
- **The guessing must change:** the chat did not work on servers. New: guessers get a screen with the length of the word and about 14 letters to click, like a word game. The right letters are always there, plus wrong ones. Portuguese and English, each player chooses.
- Modes: normal, fast (30 s), teams, vanishing ink.
- **Not now: Gartic Phone** (everybody draws at once). It needs one canvas per player, much too many pieces.
- Test first: is clicking letters quick and fun enough?

## Roulette
In jail maps this is the wheel that decides who dies or wins. (The casino table with red and black is below.)
- **One giant golden wheel on the floor.** Prisoners stand on the fields, up to 30. It turns, a ball of light rolls around and stops on one field.
- The guard chooses what the ball means: dies, 25 or 50 damage, wins a prize, must do a dare. And how many times it rolls.
- Mode **Russian roulette**: in a circle, six chambers, E pulls the trigger. Its logic exists in `undertale/extras/arena.js`.
- **The result is really random and drawn before the ball rolls.** An empty field may be hit: nobody loses.

## Casino
**Only chips of the map. No money, no skins, nothing that can be bought or taken out of the round.** Read the rules of Valve about gambling in maps before the upload.

| Game | Players | How |
|---|---|---|
| Slot machines | 1 each, 6 machines | E, three rolls with our monsters |
| Roulette table | up to 8 | bet on color, dozen or number |
| Blackjack | up to 5 against the bank | cards on the screen, hit or stand |
| **Monster race** | everybody | bet on one of six small monsters, then watch them run. The special thing, because all shout together |

- Everybody starts every round with 100 chips. **Chips are gone at the end of the round**, or the same people are rich for ever.
- The chances stand on every machine. The bank wins a little (about 5 %).
- **Prizes must not end the round in 10 seconds.** Cheap: health, armor, a smoke, a joke. A pistol is expensive and **counts in the budget for guns of the secrets** (`../design/DESIGN.md`: at most 2 per round). No strong gun can be won.
- The guards see on their screen that somebody bought a gun, but not who.

## Where on the map
| Place | Games |
|---|---|
| near the plaza | stadium, roulette, longjump: quick, for everybody |
| further away | maze, gartic, casino |
| through portals | surf, bhop, dropper: long, for a few people |

The exact places wait for step 3 of `../TODO.md`. Every game is built around its own middle, so it fits anywhere.

## Order of work
Each game: own test map, simulator, João plays, fix, done.
1. **Football**, with the stadium. Most of it is known and liked
2. **Volleyball**, then **ice hockey**: `ball.js`, the changing floor
3. **Longjump**, then **bhop**: the shared course file
4. **Dropper**, **surf**
5. **Roulette**, then **casino**: same wheel
6. **Maze**
7. **Gartic**: first the small test with the letters

## Decided (João, 2026-12-28: yes to the proposal)
1. **One stadium** that changes its floor. Football is built first: `stadium/NOTES.md`.
2. **Roulette is the wheel people stand on**, it decides who dies or wins. The red and black table is inside the casino.
3. **The casino may sell a pistol**, expensive, at most 2 guns per round, counted together with the secrets.
