# Models for the hotel: start here

**First read `design/DESIGN.md`** (2027-01-01): the rules for the look, where furniture comes from (Valve's library, Poly Haven, own pieces), and a finished test room to copy from: `map_workshop jail_sky_games hotel_look`.

For the session that makes the look. Everything in the map is a plain gray or colored shape now. The plan stays in `PLAN.md`, how our own models are made in `../../docs/11-blender-models.md` (scale, axes, collision: all measured).

## On another PC
1. `git pull`. Needed: CS2 with Workshop Tools, Python 3 with `numpy scipy shapely pillow matplotlib`, Node, and Blender 5 for own models.
2. `bash projects/jb_hotel_cs2/build.sh good` with CS2 closed writes the whole map (about 5 minutes). Nothing is edited in Hammer: **the next build overwrites every change made there.**
3. In the game: `map_workshop jail_sky_games jb_hotel_cs2`.

## How a shape becomes a model
1. Make the model in `../sky_islands/games/models/set_hotel.py` (new file, like the other `set_*.py`) and run `build_models.sh NAME`.
2. Put it into the map in `build_jb_hotel_cs2.py`: `g.model("name", (x, y, z), yaw)`. +x is its front, z = 0 its foot.
3. Take the gray shape out of `SOLID` in the file where it is made. If people bump into it, the model needs collision, or the shape stays as an invisible one.
4. E still works: the script looks at places (`at` in `PRESS`, `RACK`, `HEAL`, `STASH`), not at models. Move a thing = change its place there.
5. `python projects/jb_hotel_cs2/building.py` says if every room can still be reached.

## What João wants to model
| Thing | Now | Where |
|---|---|---|
| the four hidden objects: skull, clock, bottle, candle | small shapes, 13 to 27 high | `THING` in `labyrinth.py`. Other objects: change the names there, the order on the wall of the speakeasy follows by itself |

## What stands around as plain shapes
| Place | Shapes | File |
|---|---|---|
| Lost and Found | shelves (36 deep, boards at 28, 62 and 96), suitcases | `labyrinth.py` |
| The old inn | 9 rooms with beds and bunks, hinged doors (64 to 70 wide, origin at the hinge), well with a wooden cover, bell, gallery with a rail, tables, fire | `inn.py` |
| Lost luggage | 11 equal suitcases (28 x 10 x 20) | `case(...)` in `hidden.py` |
| Casino prize | pedestal and a glass box (94 x 38 x 36) | `hidden.py` |
| Dumbwaiter | a shaft with an opening (42 x 46 x 34) in the kitchen and above it | `hidden.py` |
| Armory | boards on the walls, table, the vest (a red box). The guns are the real CS2 models already | `staff.py` |
| Infirmary | 4 beds (46 x 102 x 18), curtains, desk, cabinet (18 x 62 x 88), sink | `staff.py` |
| Guest rooms | beds, night tables, baths | `building.py`, `rooms.py` |
| Halls, bars, shops | tables, counters, columns, palms | `building.py` |
| Underground | stalls, barrels, fight pit, workshop | `under.py` |
| Park | trees, cars, fountain, lookouts, pavilion, greenhouse | `grounds.py` |
| Doors | armory door, hatches, panels: simple boards, the script moves or hides them | `board(...)` in `build_jb_hotel_cs2.py` |

Style, from `PLAN.md`: a grand old hotel, warm light, dark green, cream and brass. Not dark, not a ruin.
Do not put models of other people or of Valve's files into git. The repo is public.
