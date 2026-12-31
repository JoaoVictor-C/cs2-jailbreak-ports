# Maze (made 2026-12-28, not played yet)
`map_workshop jail_sky_classics maze`. Build: `bash projects/sky_islands/games/classics.sh maze` (CS2 may be open with another map). Test: `node projects/sky_islands/games/maze/maze.sim.mjs`.

11 x 11 fields, new every game, walls come out of the floor. Every 30 s some walls move: they blink before, never on a player, the goal can always be reached.
- Modes: to the middle, all together, hunted (one to three Minotaurs, our bull model. They are moved by the script, no bots).
- A guard as Minotaur is not made. Guards may just walk in.
- **Guards:** bridge over the maze, floor at 240, one stair. They look into every way.
- **Prisoners:** terrace in front, walls down when no game runs: then it is an open place.

**Only João can tell:** whether 2 minutes are enough, how fast the Minotaur should be.
