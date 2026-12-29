# Design job: "The Deep", the lost human city below my jailbreak map

You are designing one district of my own Counter-Strike 2 jailbreak map. Another AI (Claude Code, on my PC) builds the real map later, from the plan you make. I only need the **design** from you: ideas, plans and simple 3D block models that I can walk through in the browser. You do not need CS2.

Please write to me in simple English. Show me the first layout early, so I can say if the direction is right.

## What jailbreak is
Guards (few) lead prisoners (many) through a big map with small games in it. Prisoners obey, or they try secret ways, find weapons and rebel. So a place needs room for a crowd, a good view for the guards, and hidden routes for the prisoners.

## The world, in three levels
- **Top:** twelve flying monster jails, where the prisoners wake up.
- **Middle:** a sanctuary of the angels, white marble and gold, with nothing human in it. This part is built (see the pictures).
- **Bottom, your job:** the Deep. Humans lived here once, and their city is lost. It lies about 2000 units below the sanctuary, under the clouds. Humans and angels never share one level.

How the city was lost is open. Suggest something that explains what we see there.

## The four games, already made
Sizes are length x width in units, for the game itself. Turn them any way you like, but do not make them smaller.

| Game | Size | What it needs |
|---|---|---|
| Casino | 1640 x 1400 | open hall: slot machines, a roulette table, blackjack, an animal race, a shop. Only chips of the map, never real money or skins. Guards look down from a bridge 224 high |
| Gartic (one draws, the others guess) | 1240 x 1020 | one big canvas, three rows with 36 places, all look the same way. Guards stand behind the rows, 176 high |
| Roulette | round, radius 440 | a wheel of 12 fields that people stand on. People wait around it. Guards need a line of fire to every field |
| Maze | 1408 x 1408 | 11 x 11 fields, its walls rise out of the floor. Without a game it is an open square. Guards look into every way from a bridge 240 high |

The games now have marble and gold around them. In the Deep they may look completely different, as long as the sizes stay.

## Movement
- 1 unit is about 1 inch (2.5 cm). A player is 72 high, his eyes are at 64.
- Running: 250 units per second.
- Normal steps up to 16 high. A jump with crouch reaches about 65 high.
- A normal path is at least 200 wide, a main street 400 or more. Doors at least 110 wide and 130 high.

## Rules
1. **Natural, grown over time.** Not symmetrical, nothing on a perfect circle or grid, and it must not look "AI made".
2. **Everything on foot.** 8 to 15 seconds between neighbouring games.
3. **No dead ends** on the main routes, at least two ways into every game.
4. **Guards** get their own higher paths, with a view over the games and the streets. A few guards must be able to control the crowd, but not see every corner.
5. **Two or three secret places or ways** for prisoners.
6. **One landmark** you can see from almost everywhere, so nobody gets lost.
7. **The way down and up:** suggest at least two connections to the sanctuary, one slow and safe, one risky. Whoever falls from above lands here alive and must find a way back up.
8. Keep the whole district inside about 6000 x 5000 units.
9. Learn from real ruins and old cities. Do not copy other people's maps.

## What I want back
1. **Three clearly different layouts.** For each: a name, the idea in two sentences, a plan from above with a scale, and a cut from the side with the heights.
2. **A 3D block model of each** as one HTML file that opens in my browser: walk with WASD and the mouse at 250 units per second, eyes at 64, collision with floors and walls, a key to fly, and a switch between "prisoner" and "guard" start.
3. **A table for each layout:** seconds on foot between all games, and what the guards can and cannot see.
4. **Good and bad points,** and which one you would choose and why.
5. **For the layout I choose:** a file `deep.json`, so that it can be built exactly:
   - x = east, y = north, z = up, in units, the floor of the main square at z = 0
   - `areas`: name, outline as a list of [x, y] points, floor height z
   - `games`: name, middle [x, y, z], turn in degrees counterclockwise
   - `paths`: name, kind (main, side, guard, secret), points [x, y, z], width
   - `stairs`: start, end, width
   - `landmarks` and `connections` (ways up and down): name, position, size
   - `notes`: everything that numbers cannot say

Check your own work before you show it: no game overlaps another one, every place can be reached, and the walking times are calculated, not guessed.

## The pictures
- `plan_plaza.png`, `plan_arena.png`: plans of the finished parts above
- `look_air.jpg`, `look_plaza.jpg`, `look_arena.jpg`: how the sanctuary looks. The Deep should feel like the opposite, but like the same world
