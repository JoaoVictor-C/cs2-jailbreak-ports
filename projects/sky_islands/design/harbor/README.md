# Storm Harbor — District 3 layout study

[Overhead plan](plan.png) · [Geometry and checks](plan.py)

A shipyard suspended above a storm. The ship that once filled the dry dock has sailed. Its outline remains in the ribs of the Bhop lanes and a long line of empty mooring posts. A single working crane over the west shaft is the landmark from the entry. Keep the center of every green court empty.

## How a round moves

1. Enter at the southwest gangway and count in at Arrival Quay. A guard can see anyone breaking toward the crane.
2. Follow the outer loop to a game or cross to Market Square. The square has four exits. Give the routes distinct silhouettes so players can call out the crane, sails, dry dock or paddle wheels.
3. Gather at Signal Yard after Surf or Wipeout. From there, the loop returns to the starting quay without crossing another game.
4. Put the guard catwalk along the north edge of Market Square, with stairs at both ends. Keep the lower paths in view. A missing plank beside the west stair can reveal a deliberate prisoner detour through the rope store. Leave weapon rewards out of the first playtest.

## Working dimensions

| Place | Center on plan | Design constraint |
|---|---|---|
| Dropper · west crane | −2550, 0 | Keep its 5600-unit shaft open below the cargo hatch. |
| Surf · sail loft | 0, 1875 | Launch north from the existing 1640-wide balcony. The course origin is 0, 2400. |
| Wipeout · paddle dock | 2650, 0 | Reserve a 1850 × 1880 pool yard. Keep cranes off the obstacle paths. |
| Bhop · dry dock | 0, −3100 | Turn the three return lanes south, with room for the guard pier. |

The local deck is at zero. The plan uses the current Surf generator to project all 50 ramp hulls and the three goal discs. The nearest one is 1127 units beyond the Dropper rim. The highest ramp beneath Wipeout is 1939 units below the deck. No projected ramp or goal overlaps the dry dock. Those checks cover static geometry, not player trajectories.

This is a layout study. The connection to the other districts, world elevation, movement settings and guard visibility still need a playable blockout. Run `python plan.py` here to regenerate the drawing on Windows.
