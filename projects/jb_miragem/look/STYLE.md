# Hotel Miragem: how we finish it (read all of it before you write a line)

**Goal: as beautiful as a good official CS2 map.** João: "Model everything now ... Make it as beautiful as you can." The gray map (`../gray.py`) is played and tested: **every wall, step, door, block that people stand on or bump into stays where it is.** You give it its looks. The rules come from `../../jb_hotel_cs2/design/DESIGN.md`, look pictures: `../page/*.jpg` (this mood is the target).

## The story, the colors
Mountains of Brazil, 1 May 1946. The casinos have just been closed by law, the police raided this casino hotel in the night, the rain took the bridge, nobody can leave. Everything is fine, rich and a little abandoned in a hurry: a trunk not yet closed, a champagne glass left on a rail, a tape of the police. Never horror, never dirt everywhere.
- **Above the ground:** ivory walls, white mouldings, sea green, brass, walnut. Accent: coral (only small things: one cushion, a parasol, a flower). Warm day, sun from the west-north-west, high.
- **Under the ground:** dark rock, dark red, walnut, brass, warm lamps with dark places between them, green lamp shades over green felt.
- **To remember:** the beam of light through the glass roof of the Palm Court, onto the glass Eye in the floor, and the casino wheel below it.

## Rules
1. **One sentence of story per room, and ONE thing people remember.** Write the sentence as comment above the room. 3 colors + 1 accent.
2. Spend 40 % of your work on the one thing, 40 % on walls, ceiling, floor pattern and light, 20 % on small things. A room is not beautiful because it is full: **big empty floor is good** (48 prisoners run here, games are played here). Group things: 1 big + 2 or 3 small, at walls and in corners. Not symmetric: break the order once per room.
3. **Three sizes of detail everywhere:** big shapes (arches, columns, niches, beams, coffers), middle (mouldings, panels, frames), small (handles, flowers, books). Flat big walls are the enemy: give them pilasters, panels, arches, pictures, a niche, a change of material.
4. Real sizes. 1 unit = 1 inch. People are 72 high, eyes at 64, doors 112 high. Table 30, seat 18, bar 44, wall lamp 78, picture middle 75 to 85.
5. Things stand ON something and are fixed TO something. A lamp hangs from a rod with a plate at the ceiling, a balcony has brackets, a beam ends in a wall, a pipe has clamps. Nothing floats, nothing sticks through something else, no two surfaces in the same plane (flicker): at least .3 apart.
6. Repeat with small changes (turn by some degrees, another book, one chair pulled out).
7. **Game first.** Nothing new to bump into in doors, corridors and on the ways people run. New solid things only against walls or where a gray block stood. Anything lower than 18 near a way must be walk-through or flat. No hiding places in which a guard can not see a prisoner, other than those which exist. Guards must see: rooms are BRIGHT (under the ground too: warm, readable, dark only in corners that lead nowhere). Places of games (signs "FREE", marks on the floor, `GAMES` in `../layout.py`) stay empty: make the room around them beautiful. Secrets (TILES, LID, GUNS, PRESS in `../layout.py`, `../gray.py`) stay reachable, visible as before and their buttons free.
8. Do not touch: player models, `gray.py`, `kit.py`, `house.py`, `materials.py`, other areas. Missing something in the kit? Build it in your own file. A bug in the kit? Say it in your report (or work around it).

## Your files
| File | What |
|---|---|
| `areas/AREA.py` | everything you build. Yours alone |
| `models/AREA.py` | own models (Blender), for round, carved, soft or repeated things: `python models_build.py AREA [NAME,NAME]`, then `k.prop("mi_NAME", ...)`. Examples of good furniture: `../../jb_hotel_cs2/design/hero.py`. Names must be unique in the map: start them with your area, for example `salon_chandelier` |

```python
BOX = ((x0, y0, z0), (x1, y1, z1))            # the part of the map for your preview
VIEWS = {"name": (x, y, z, pitch, yaw)}       # 4 to 8 views where players stand (eyes = floor + 64) and one from above. Pitch down = positive, yaw 0 = east, 90 = north. Sixth number = field of view
STYLES = {"LOBBY": dict(floor="checker_sea", wall="ivory", dado=("panel_walnut", 64), ...)}     # rooms and houses of yours, keys at the top of house.py
LIT = {"LOBBY"}                                # rooms you light yourself (then the plain lamps vanish there. The list LAMP of gray.py too)
TAKES = {...}                                  # only if your task says so: "fronts", "shut", "roofs", "water"
k.dark.append((shapely box, z0, z1)) in plan(k) = plain lamps of gray.py vanish there (for places outside)
RIDES = {"cage": function(k)}                  # only if your task says so
MATERIALS = {...}                              # own materials (entries like in materials.py) if nothing fits. Name them AREA_something. Write them with: python materials.py area AREA   (again after every change of MATERIALS)
def plan(k): k.hide(...); k.hide_text(...)     # runs first: gray blocks and labels you replace
def build(k): ...                              # everything else. Cut it into one function per room
```
**Replace every gray block** (`block(...)`, `palm(...)`, `bench(...)`, `furnish(...)` in gray.py) in your area with something real. `k.hide(x0, y0, x1, y1, z0, z1)` turns blocks whose middle lies in this box into an invisible wall of the same shape (people still bump into them as tested): then put the model exactly there, `solid=False`. With `clip=False` nothing is left: then your model must be as solid. Rails: hide with clip, then `k.rail`. Steps: leave them (their surface comes from the style key `step`), or `k.stairs_carpet`.

## The kit: see the top of `kit.py` (and read the code of what you use)
`k.walls("LOBBY")` gives every wall of a room as frame `f` with its holes (doors, windows), use it with `k.plate, k.arch, k.box_on, k.on`. The room shell (floor, wall surface, panels, skirting, rails, cornice, frames around doors and windows, window bars) comes by itself from STYLES.

## Materials (names; picture of all: TEMP/miragem_materials.jpg, look at it)
`materials.json` has all names with size and color. Patterns that carry a room: `checker_sea, checker_black, checker_wine, calcada` (waves of Rio), `azulejo, azulejo_sea` (painted tiles), `damask_*`, `stripe_*`, `panel_*`, `coffer`, `tin`, `runner`, `rug_sea`, `rug_coral`, `mosaic*`, `parquet*`. Floors with a border: a big field, a dark line 4 to 8 wide, a border of another stone. `lit*` shine by themselves (lamp bulbs, shades, windows at night). `brass` is for hands and lines, never for big surfaces.

## Models
`python catalogue.py WORD` = our library of 183 (Poly Haven, free) and own ones, picture of all: TEMP/hotel_library/sheet.jpg (names in the order of `catalogue.py` are not the same: search by word). `python catalogue.py --valve palm` = the models of CS2 itself (plants, trees, kitchen, bottles, tools ...: allowed, they stay in the game's files). Nothing from other maps, no downloads. +x of a library model is its front; `yaw` turns it; `k.prop` of a name that is solid in the library is solid. `tint="255 220 200"` colors a model.
Plants: real Valve palms, ferns, flowers in good pots, never made of boxes.

## Light
Every lamp people see needs a light, every light needs a lamp people see (or the sun, or a window). `k.lamp(x, y, z, lumens, reach)`, color warm `255 226 186` inside, a little whiter in staff rooms, sea green or coral only as rare effect. About: wall lamp 250 to 400 lumens and 300 reach (20 in front of the wall), table lamp 250, pendant 900, chandelier 2500 to 4000 and 900 reach, big hall 2 to 4 of 6000. Few strong ones are cheaper and nicer than many weak ones: **about one per 300 x 300 units of room, at most 40 in your whole area.** Pools of light: bright where people should look (the one thing, doors, buttons, stairs).

The numbers of lumens are set once for the whole map at the end (one factor), so what counts is that the lamps fit to each other and to the daylight in the preview.

## Limits (whole area)
At most 900 meshes of your own (many small bars = ONE mesh with `k.many`), 250 props, 700 000 triangles of props. Own models: table 1500, chair 2500, chandelier 6000, a showpiece 20 000.

Ground under the open sky: `GROUNDS` and `grounds()` in house.py. Meshes that the kit refuses (`ValueError: mesh is not closed`, `edge used twice`): a shape touches itself, move it by .1.

## Everything in its place (João, 2027-01-02: "things that don't look correctly placed, or that there is something that doesn't connect to the others, be extra careful with that")
This is as important as beauty. One chair that hangs 3 units above the floor spoils the room.
- **Measure, never guess.** Before you place a model, read its size and its zero point (`catalogue.py NAME`: "from ... to ..."). Write positions as sums of known numbers: `table top = z + 30`, `back of the sofa = wall - depth`, never numbers by feel. Put things that belong together into one function with one origin (table + chairs + cloth + glasses), turned together.
- **Joints:** a part that is fixed to another one goes 0.5 to 2 into it, or ends exactly on it. Chains, rods, pipes, cables, ropes, banners, beams, rails: both ends arrive at something (a plate, a bracket, a wall, a post). Mouldings meet in corners and end at a frame, a column or a wall, never in the middle of a wall. Curtains hang on a rail, pictures on the wall, letters on a board or a wall.
- **Own Blender models:** all parts joined (legs reach the seat, handles the door, the shade the lamp), zero point at the foot (or at the ceiling or wall plate for hanging things), +x = front. Look at every model alone in `models_AREA.jpg` from near before you use it.
- **Facing:** chairs look at their table, sofas into the room, desk drawers to the person, lamps and signs away from the wall.
- **From near it must look made by hand** (João, 2027-01-02: "The furniture and doors look kinda bad ngl"). He was right, and whole rooms in pictures did not show it. The causes were all shared, and are now solved for every model at once in `finer_blender.py`:
  - *Grain* runs along every part by itself (a leg upright, a rail sideways). On walls `k.box` does it for long parts, `k.plate(..., turn=1)` makes it upright.
  - *Cloth*: `linen` is fine cotton, `cloth` is damask for tables. The old one was sack cloth, and a bed made of it looks like a sack.
  - *Round things* get as many sides as their size needs, profiles with soft corners become curves, pipes get round bends.
  - *Baked shadow*: joints, gaps and feet are dark (our models are lit by probes, which know no contact shadow: everything looked like plastic). One picture per model, second UV set, seen in the game to work.
  - Flowers are `k.blossom(at, r, mat, turn)`, never balls.
  - Doors have stiles, rails, sunk panels, knob and keyhole plate: `house.leaf_face` for walls, `mi_rooms_door` standing open. Never a flat board with lines on it.
- After a change in `finer_blender.py`: `bash look/build_models.sh` (all models, 8 minutes), then look at the sheets `TEMP/miragem_look/models_AREA.jpg`.
- **Gray block and model:** the model fills the invisible block it replaces (about the same foot print and height). Nobody bumps into air, nobody runs through a table.
- `python check_place.py AREA` (about 30 s) compares every part with its neighbours and lists FLOATS, IN THE WALL, IN EACH OTHER, IN A DOOR, WALK THROUGH, INVISIBLE, FLICKERS, LIGHT, LETTERS, each with a view for `preview.py AREA --at "..."`. Run it after every round. **You are finished only when it says 0 PLACES TO LOOK AT.** A place that is right as it is (a book leaning on another, a plant growing into a wall) goes into `FINE = ["FLOATS: gull", ...]` with the reason as a comment; look at it in a picture first, never use FINE to get rid of work. `--all 200` shows more lines.
- The check does not see everything. Also look from near (1 to 3 steps away) at every kind of thing you placed, at all corners of the room, and where two parts meet.
- **Wood photos with upright boards** (`planks_old`, `deck`) are in `UPRIGHT` in `finer_blender.py`, all other wood lies. A new photo: look at it first, or a beam looks like a stack of planks. Beams are `timber` (drawn, one solid piece), never a photo of many boards.
- **Hanging cloth has two skins.** When the folds move each skin on its own way they cut through each other: short dark dashes on the front. Keep them further apart than the fold moves them (sheets: 1.6, stage curtain: 3.6 thick). It looked like a shadow mistake and was the shape.
- **Grain follows the part, also its bumps.** `k.box_on` turns wood on upright bars by itself since 2027-01-02 (before, every door stile had sideways grain). In a texture with wood turn color, roughness AND height.
- **The baked shadow reaches only 11 units** (`shade()` in `finer_blender.py`). With 26 it counted walls and things above, which the light of the map knows already, and white bedding became gray.
- **White furniture is gray but the wall behind it is bright? The light grid is too coarse**, not the texture. Models get their light from `g.b.probe(lo, hi, size)` in `build_jb_miragem.py`. Small rooms need 48 to 80 units, 128 is only for big halls (2027-01-02, laundry and restaurant wing). Needs a map build.
- CS2 that runs with `-tools` compiles changed textures by itself: do not change materials while it takes pictures (the picture script stops).
- The lining of a door opening (`rooms.jambs`) may be 3 thick, `check_place.py` allows that.

## Check your work
`python preview.py AREA` (about 30 s, all VIEWS, writes TEMP/miragem_look/AREA.jpg; `TEMP` = `%TEMP%`). **Look at the picture every time**, as a strict art director: does the eye find the one thing? flat walls? floating? too dark? too empty, too full? repeated texture? Then the next round. Work at least 6 rounds of looking and improving, also from unusual places (`--at "x y z pitch yaw"`) and into corners. Big first, small last. The preview renders light a bit softer than CS2.
- `PROBLEM` lines must be gone. Exceptions: none.
- **Never** start CS2, the map compiler, `build.sh` or `resourcecompiler`, never commit, never delete files of others. Only `preview.py`, `models_build.py`, `catalogue.py`, `materials.write`.
- At most one preview of yours at a time (others work too). Files only inside your two files and TEMP/miragem_look/AREA*.
- Public repo: no Valve pictures, no downloads, no names of real brands.
- Code style: like the rest of this folder, compact, comments that say why.

Report at the end (short): what the one thing of each room is, what is not done, bugs of the kit, things that need a look in the game.
