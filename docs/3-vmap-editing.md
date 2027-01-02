# Editing .vmap files with code

Prefabs written by the importer are DMX `binary 9`, format `vmap 40`. `tools/vmap.py` reads and writes them byte for byte: `save(load(x)) == x`, checked on all prefabs of Electric Revamp and used for every edit there. The top-level `MAP.vmap` is text (keyvalues2) and is best edited in Hammer. If Hammer saves a prefab in another format, `load()` refuses it instead of guessing.

## Pattern
```python
import sys; sys.path.insert(0, "tools")
from vmap import *
f = r"...\maps\prefabs\MAP\MAP_gameplay.vmap"
m = load(f); E = m["E"]; n = 0
for i, e in entities(E):
    if cls(E, e) == "func_button" and max(abs(a - b) for a, b in zip(origin(e), (-484, -1196, 126))) < 2:
        setp(E, e, "use_sound", "Buttons.snd9"); n += 1
assert n == 1, n          # always assert how many things changed
save_checked(m, f)
```

## Structure
- `CMapWorld.children` lists every world mesh and entity. A brush entity is a `CMapEntity` whose `children` are `CMapMesh` nodes.
- Entity keyvalues live in `EditGameClassProps` (`props(E, e)`), all strings.
- Outputs are `DmeConnectionData` elements in `connectionsData`: `outputName, targetName, inputName, overrideParam, delay, timesToFire`.
- Mesh positions are relative to the node's `origin`. Half-edge mesh: use `faces()`, `loops()`, `stream()`.
- `CVisibilityMgr` keeps lists that run in parallel. Remove nodes only with `drop_nodes()` + `compact()`.
- New nodes need a new guid, a unique `nodeID` and a new `referenceID`: `clone()` does this.

## Safe way of working (Arcade)
- Start from a backup or from the step before, never from "what is there now", so the script can run again.
- Take a folder as argument for a trial, look at the result there, then run it for real.
- `clone()` of something that already works beats a new entity: buttons, signs and lamps keep all their keys.
- Find things by **position and size**, names are often empty or used twice.
- Random `referenceID`s change with every run. `tools/fingerprint.py` compares two maps without them.
- The model files of the importer (`.dmx`, `binary_seqids 9`) are another format: `tools/model_pose.py`.
- A mesh may list a material only once in `materials`. A double shifts the pictures to other faces in the compiled map.

## Mesh values that matter
| Attribute | Values |
|---|---|
| `physicsType` | `default`, `none`, `convex_single`, `convex_multi`, `mesh` |
| `visexclude` | `b"\1"`: does not block visibility. Use it on walk-through panels |
| `lightmapstatic` (key of a brush entity) | 1 = throws a baked shadow, also while it is hidden. 0 for everything that can disappear or move |

Texture scale of the imported brick walls: 128 units per repeat (`measure_uv` returns it for any face).

## Making new geometry **[compiles; ramps tested in game]**
`tools/meshgen.py` makes closed meshes, brush entities, lamps, probe volumes and world text from Valve's template. Small example: `projects/undertale/tests/surf_course/build_surf_course.py`. Whole map: `projects/undertale/build_full.py` and `6-hand-conversion.md`. Round or soft shapes are better as models: `10-own-assets-and-games.md`.

## Surf ramps **[confirmed in game, 2026-12-24]**
Use the original pieces as separate `convex_single` meshes inside a `func_brush`. One welded clip mesh (`physicsType` `mesh`) stopped players dead at the joints: 15 of 160 launches, 30 of 160 with a finer curve, against 0 of 160 for separate pieces. All about surf: `7-surf-and-movement.md`.

## Lift and cable car: `func_movelinear` carries people (measured in the game, 2027-01-02)
`movedir` = pitch and yaw of the way (pitch 90 = down), `movedistance`, `speed`, `startposition` 0, `authoredposition` 2 (drawn where it starts). Inputs `Open` and `Close`. A player stood on it for 1008 units straight down and up (speed 260) and for 2927 units diagonally (speed 400) and was exactly on it at both ends. Example: `mover()` in `projects/jb_miragem/build_jb_miragem.py`.

## Thin parts that disappear (2027-01-02)
`slab()` in `district2/stone.py` leaves out every shape under 60 square units without a word (a 4 x 14 key box, 5 x 5 bars). Use `board()` for them, and do not forget `g.b.link(...)` around it: a mesh that is not linked exists in the file but not in the map, no check complains. Text over size 150 loses letters: keep the size at 150 and make the letters bigger with `px`.
