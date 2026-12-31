# Under Feathers

In the three centuries after the jails rose, feathers buried the streets up to the eaves. The last inhabitants dug out the roads and left bridges between the roofs.

## Play

Load `map_workshop jail_sky_games under_feathers` in the local tools session for the full start. Prisoners begin in the original flying jails. [Follow the route from Lasers](../under_feathers/routes.png). From the east court, follow the arrows along the south wall of Lasers. Turn left at the corner and take the bridge on your right.

- **Group route** — Turn right at the first overhead sign. Follow City Stairs down three flights to the south edge of the square. The same route leads back to the sanctuary.
- **Fast drop** — Continue straight across the bridge, take the left fork around the hoist and drop through the round well.
- **Hoist** — Use the shaft on the far side of the bridge or climb the Founder from below.

For quick field tests load `map_workshop jail_sky_games district2`. This version starts prisoners in the square and guards on the drift. Its upper landing ends at the hoist.

[Street plan](plan.png) shows four clear regrouping areas in green. F marks the Founder and W the drop.

| Direction | Game | Setting | Floor |
|---|---|---|---|
| West | Casino | Bath house | 0 |
| North | Gartic | Theatre | +48 |
| East | Maze | Dig | −16 |
| South | Roulette | Grain silo | −64 |

Climb the three wooden flights around the Founder. Press E in the hoist for an 18 second ride up. Step out to the east for the well or go around the shaft to the west for the chapel. The spiral of 38 jumps offers a risky second ascent.

Guards go up from the square by two stairs in its southern corners, southwest and southeast. A barred door closes each one. It slides into the wall for a guard, from both sides, and stays open while somebody stands in it. A prisoner who is quick can slip in behind a guard. With no human guard on the server the doors open for everybody, for tests. The bridge over the alley between the Dig and the Silo is the only one to the outer drift.

The attic stair west of the theatre leads onto the drift. At the first turn on the Founder stairs, a broken plank points toward the guard route. The crypt connects the southwest alley to Bath Street.

## Adaptation

The supplied [plan](deep.json) established the four settings, vertical changes, circulation and story. This version uses a 6920 by 5740 footprint. The existing game scripts expect axis-aligned playing fields. Keeping those axes and widening the yards preserves the original game dimensions and gives players room to gather outside the signup areas. The crypt comes out near Casino instead of the Dig. The drift is accessible to escapees: by the attic, the plank, and the stairs inside Casino, Gartic and Maze.

The joined build sets the square 2000 units below the chapel and offsets it east to clear the sanctuary foundations. It imports the two built maps into a third VMAP. Only District 1 owns round settings, spawn points and the flying start. The standalone maps remain independent. The hoist moves players individually. The well uses the server fall damage setting.

## Rebuild

With CS2 and Hammer closed, use Git Bash from the repo root. The District 1 assets and its current test build must already exist in the same addon. Rebuild either source district after changes before joining.

```sh
cd projects/sky_islands/games
bash build.sh district2 good
bash build.sh under_feathers good
python district2/plan.py
```

The standard test builds omit visibility and navigation. For solo regression tests in an active local tools session with the console port enabled, run these in order on the joined map.

```sh
python district1/flight_test.py
python under_feathers/travel.py
python district2/walk.py --joined
```

Use `python district2/walk.py` without the flag on the standalone city. The walk checks set the player position at each end and use forward movement without jumping. They do not test the spiral challenge or multiplayer balance.

## In-game views

[Chapel sign](pictures/29_chapel.jpg) · [Bridge fork](pictures/22_fork.jpg) · [City Stairs](pictures/26_descent.jpg) · [Turn](pictures/24_turn.jpg) · [Arrival](pictures/25_arrival.jpg)

[Well](pictures/02_well.jpg) · [Founder](pictures/03_square.jpg) · [Rooftops](pictures/04_city.jpg) · [West street](pictures/21_west.jpg)

[Bath house](pictures/10_bath.jpg) · [Theatre](pictures/11_theatre.jpg) · [Dig](pictures/12_dig.jpg) · [Silo](pictures/13_silo.jpg)
