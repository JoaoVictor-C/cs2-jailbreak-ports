# How the hotel gets a hand-made look

Written 2027-01-01 after a study of 25 maps in the game (18 of Valve, five custom maps, San Palmora, Electric) and one finished test room.
**See the result first: `map_workshop jail_sky_games hotel_look`.** It is the foyer corner with the reception. Every room of the hotel is measured by it.

## Why our last map looked made by an AI
| We did | Good maps do |
|---|---|
| one flat color on a big wall | 3 materials on every wall, one above the other, with a real edge between them |
| light from everything (glowing lines, glowing signs) | **one** strong light with a direction, the rest is weak and warm |
| a showpiece at every column | **one** thing per place that you remember, the rest is calm |
| everything repeated, mirrored, straight | the same parts, but moved, turned, one missing, one different |
| everything new and clean | dirt in corners, light edges where hands touch, all with a reason |
| things float: no shadow where they touch the floor | a dark line at every foot, skirting at every wall |
| no trace of people | an open book, a game that was left, bags on the floor |

Counted in the compiled files (`look_numbers.py`, by words in names, so only about right):

| Map | materials | pieces | | Map | materials | pieces |
|---|---|---|---|---|---|---|
| de_cbble | 410 | 3491 | | de_palais | 477 | 3475 |
| de_inferno | 364 | 6291 | | de_palacio | 339 | 5726 |
| cs_italy | 226 | 5775 | | wm_manor | 295 | 5431 |
| cs_office | 184 | 2481 | | jb_san_palmora | 669 | 16637 |
| ar_pool_day | 151 | 3611 | | jb_electric | 317 | 2438 |
| **under_feathers (ours)** | **43** | **734** | | **hotel_look (one room)** | **50** | **255** |

Our whole sky map had fewer materials than this one room. That is the biggest difference, and it is work, not magic.

## The ten rules
1. **A story first, one sentence.** Test room: "Late afternoon. A guest checks in, two others left in the middle of a game of chess." Every object has to fit the sentence, or it goes out.
2. **Three colors and one accent.** Dark green below, cream above, brown wood on the floor. Accent: wine red, **only** on cloth (curtains, carpet). Brass only where a hand or a foot touches it.
3. **One thing to remember per room**, seen from the door. Here: the reception with the key rack. The next best thing is half as strong.
4. **One sun.** It comes through real windows and falls on the thing that matters. Lamps only warm the corners. If a room looks boring with the lamps off, more lamps do not help.
5. **Every wall has an order** (see below). Never one material from floor to ceiling.
6. **Real shapes where light needs an edge, pictures where it is flat.** Skirting, rails, frames and cornice are shapes. The wood panels are a picture with depth.
7. **Every scratch has a reason.** Dust lies in corners, paint is gone at edges. Made from the height of the shape, never by chance.
8. **Few big, some middle, many small.** One desk, a group of seats, then bell, book, keys, letters. Small things stand **on** something, in groups of 2 or 3, turned a little.
9. **Empty floor is good.** Italy and Palacio leave about half of a room free. For us it is also a must: prisoners have to walk and fight here.
10. **Break the order once per room.** A chair stands alone, one picture hangs lower, some keys are missing.

## The wall, from below
| Height | What | File |
|---|---|---|
| 0 - 10 | skirting, 2 deep | shape `SKIRTING`, material `w_trim` |
| 10 - 58 | wood panels, about 56 wide each | picture, strip `panel` of `w_trim` |
| 58 - 64 | chair rail, 3.5 deep | shape `CHAIR` |
| 64 - 212 | wallpaper, cream | `w_wallpaper` |
| 212 | picture rail, green | shape `PICTURERAIL` |
| above | plaster, then a cornice of 13 to the ceiling | `w_plaster`, strip `cream` |
| floor | dust along the wall, two dark strips 17 from the wall | `grime()`, `block()` |

One call makes all of it: `wall(g, place, length, top, holes)` in `dress.py`. `window()` and `frame()` do the rest. Poor places (inn, staff corridor) get the same order with cheaper parts: paint instead of paper, no cornice. Then the old house and the new one still belong together.

## Light that worked
- Sun: brightness 9, color `255 212 160`, 33 degrees high. Skylight 2.4, `skyintensity` 4.
- Chandelier 1700 lm, wall lamps 220 lm, desk lamp 260 lm, all `255 230 200`. Keep a wall lamp's light **20 units away** from the wall, or it burns a white spot.
- **Cream walls and a little yellow lamps, not both yellow.** With lamps of `255 216 168` and a yellow paper the whole room was one yellow soup. Palacio has nearly neutral walls, only the lamps are warm. Cooler light from the sky in the shadows makes the sun look warm.
- The lamp shade itself glows through `F_SELF_ILLUM` with a picture of the glowing part, not through a bright color.
- **A closed shell around the room.** Walls are made of pieces, and the sun shines through the joints as a bright line.
- Brass is black without reflections: run `buildcubemaps` after every build, and the box of the reflection must include the door and window holes.

## Where things come from
In this order. Only go down when the line above has nothing.

| | Source | How |
|---|---|---|
| 1 | **Valve's own library**, thousands of models and materials that every player already has. No download, no size, nothing in git | `valve_models.py WORD` finds them with their size, `valve_textures.py OUT.jpg WORD` makes a sheet. Then `g.prop(...)` |
| 2 | **[Poly Haven](https://polyhaven.com)**, 522 models and 880 textures by artists, CC0 = free for everything | add one line in `library_list.py`, run `library.py NAME` |
| 3 | **Own pieces** that make it *our* hotel: desk, key rack, bell, book, lamps, radiator, planter, door | `hero.py` (shapes) and `hero_build.py NAME` |

Never: models out of other maps (not ours), models made by an AI generator.

### Blender and AI, what is the better way?
- **Blender without a window, run by scripts, is the best way for us.** The AI writes the shape, Blender makes it, the AI looks at a rendered picture and repairs it. It can be repeated, both PCs have the same result, and git keeps every change.
- **Blender MCP** (the AI controls an open Blender): nothing it does is missing in our scripts, and its result is a file that nobody can make again. Good for playing around, not needed here. Not installed.
- **AI 3D generators** (TRELLIS.2, Hunyuan3D): the good ones need more video memory than this PC has (6 GB), and their models have messy triangles and light baked into the color. That is exactly the "AI look".
- What really made the difference: **real photos on the surfaces.** Real wood, real marble, real cloth, then our own colors. The veins that a formula painted looked wrong at once.

## What the best maps teach
| Map | Take this |
|---|---|
| **de_cbble**, castle hall | closest to our hotel: wood to the shoulder, patterned paper, dark frames, one row of chandeliers, one big painting |
| **de_palacio** | calm walls with deep arches, red only as carpet and curtain, warm wall lamps, real signs for visitors |
| **wm_manor** | wood everywhere works when the floor shines and lamps make islands of light. But it is dark: too dark for us, guards have to see |
| **de_palais** | white panels, dark strip along the floor, boxes from somebody who is moving in: story by objects |
| **cs_italy** | nothing is quite straight, big calm floors, things stand where people use them |
| **de_inferno** | the brightest light is where you walk, strong red only for ways and doors |
| **de_poseidon** | white walls and **one** huge picture. You know at once where you are |
| **ar_pool_day** | nearly only boxes. Slightly different tiles, corner strips and shine make it real. Our pool should copy this idea |
| **cs_office** | one color stripe leads you, one calm wall with a real sign |
| **ar_baggage** | yellow only on rails, red only on the floor: color means something. Good for Lost luggage and the staff area |
| **jb_san_palmora, jb_electric** | big and modern, but calm: neutral walls, one color stripe, real sizes, windows in the roof |
| **de_overpass, de_grail** | one colorful showpiece in front of quiet stone |
| **de_mirage, de_dust2** | sand everywhere, so one blue wall or one green roof is enough to know the place |
| **de_nuke, de_vertigo** | clean and new can look real too: then every color has a job (yellow = edges and ways, red = the goal) |
| **de_train, de_cache** | water on the floor, two colors of paint on the lower wall, plants only in corners |
| **de_memento** | a place ready for a party (chairs, flowers on the way) tells a story without people |

## Order of work for a new room
1. One sentence of story, one thing to remember, where the sun comes in.
2. `wall()`, `window()`, `frame()`, floor, ceiling. Build, look. **It must look good empty.**
3. Big furniture, built, walked through: can eight people fight here?
4. Small things, in groups. Then take away a third of them.
5. Pictures with `look.py`, next to a picture of cbble or Palacio. Repair the worst thing first.

## Commands
```
bash   projects/jb_hotel_cs2/design/room.sh good                         the test room: write, build, check (1 minute, CS2 closed)
python projects/jb_hotel_cs2/design/look.py OUT hotel_look projects/jb_hotel_cs2/design/hotel_look_views.txt cubemaps     starts CS2, reflections, pictures
python projects/jb_hotel_cs2/design/surfaces.py [NAME]                   own materials (w_*)
python projects/jb_hotel_cs2/design/hero_build.py [NAME,NAME]            own models (h_*)
python projects/jb_hotel_cs2/design/library.py [NAME]                    Poly Haven models and textures
python projects/jb_hotel_cs2/design/valve_models.py WORD                 find models of Valve ("mat WORD" = materials)
python projects/jb_hotel_cs2/design/look_numbers.py MAP                  count materials, pieces, lamps
python projects/jb_hotel_cs2/design/valve_views.py OUT MAP ...           pictures of Valve's maps
python projects/jb_hotel_cs2/design/study_shoot.py OUT NAME:MAP          pictures of Workshop maps (study_maps.py unpacks them)
```
**On another PC:** run `library.py`, `surfaces.py` and `hero_build.py` once, then `room.sh`. They fetch and make everything, git has only the scripts.

## Traps
- Pictures for materials must be 512, 1024 or 2048 wide. Other sizes fail without a clear message.
- Brass and other metal: shader `csgo_complex.vfx`. With `csgo_lightmappedgeneric` it is black.
- CS2 with `-tools` gives black pictures when the screen is copied: `tools/cs2_shots.py` lets the game save them.
- CS2 finds an addon folder only if it was there when CS2 started. An unpacked Workshop map needs `-tools`, without it CS2 crashed.
- The room's own materials are heavy (about 160 MB, mostly pictures of 2048). Fine for one set that the whole hotel shares. Do not make a new set per room.
