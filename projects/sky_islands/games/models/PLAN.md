# Models: the list

João, 2026-12-27: no simple models, the map should be **mesmerizing**. Feathers are used a lot, so they have to be really good. His friend's picture was only an example, do not copy its style.
**Status (2026-12-28): every game has its models**, see the table "In the maps" at the end. The big table below was the first idea, the later words of João go first. How it works: `docs/11-blender-models.md`.

João 2026-12-27, after walking through: he likes the samples. Of five angel styles (`set_angels.py`) he **loves the seraph** ("SO fucking cool"), crystal is "not bad too", he **dislikes the soft, cute one** (removed). He said nothing about night. So: strange, grand and mystical, never cute. Eyes, many wings, turning gold wheels, crystal.

João, 2026-12-27: he tested the frame rate in the showroom, it does not matter. Detail is welcome.

João, 2026-12-27: **start with the minigames. The hub is only a demo to test them**, so it gets nothing of its own now.

João, 2026-12-27: **not too many wings**, or the eye gets tired of them. Only the ONE big showpiece of a game has wings. Everything else gets shapes of its own (crystal, clockwork, gold rings, stone, cloth).

João, 2026-12-28: feathers on the **serpent** are ugly. Animals keep their own skin, no feathers on snakes.

João, 2026-12-28: Deathrace had **just too many things, overload**. One big showpiece and 2 to 4 small ones per game, with empty space between them. Before adding something, ask what can go away.

Rules for all: marble, gold, white wings, glowing crystal, night blue. Only look: hitboxes, sizes and ways of the games stay as they are. Nothing solid on a way that a simulator has checked. Every place gets **one** showpiece (up to 20000 triangles), some rich pieces (up to 5000), and small things in groups.

| Place | Showpiece | Rich pieces and small things |
|---|---|---|
| **Hub** | angel (made), star sphere with turning rings (made), a big winged gate for every game with its own emblem turning in it | crystals (made), fountain with birds, flower urns, benches, lanterns (made), telescope (made), harp (made), winged sheep (made), floating feathers (made) |
| **Colors** | giant floating palette with brush, paint runs down as a glowing waterfall | easels, buckets, crayons, color crystals |
| **Deathrace** | giant winged hourglass, the sand glows | metronome, gramophone, notes, stopwatch |
| **Arenas** | winged champion's cup on a column of swords | weapon rack (made), armor stands, war banners, gong, braziers; per arena: ice crystals, market stall, weather vane, moon globe |
| **Wipeout** | golden fish fountain | real cannon, swan float, starting bell, lifeguard chair, life rings, towels |
| **Slither** | golden serpent around a crystal tree | egg nest, apple bowl, serpent columns, crown |
| **Sky climb** | open clockwork with turning wheels and planets | star lanterns, astronomer's desk, tool box, hammock, rocket for the moon |
| **Hide and run** | big organ with wings of pipes | busts with masks, gondola lantern, sniper nest with cloud sandbags, medals |
| **Board games** (dark, night sky) | giant floating chess king made of crystal and gold | chess clock, tea table, shelf with books, candle stands, globe |
| **Everywhere** | | books, scrolls, candles, cushions, vases, chests, trees in pots, banners, doves |

Order: game by game, each one finished (models, placed, simulator, build). The hub is only built again at the end, because it copies the finished games.

## In the maps (2026-12-28, not judged by João yet unless it says so)
| Game | Big piece | Small pieces | File |
|---|---|---|---|
| Colors | rainbow crystal, high over the MOON board | easels, paint pots | `set_colors.py` |
| Deathrace | winged hourglass | metronome, gramophone | `set_deathrace.py` |
| Arenas, terrace | champion's cup | fire bowls, gong, armor, weapon rack | `set_arenas.py` |
| Arenas, the five big ones | one landmark each: balloon, moon, minotaur, ice castle, windmill with turning sails. Outside of the walls | none | `set_arenas_big.py` |
| Wipeout | fish fountain | cannons, swan, bell | `set_wipeout.py` |
| Slither | cobra around the board | ring snake, column snakes, apple tree, eggs | `set_slither.py` |
| Sky climb | star sphere | telescope | `set_show.py`, `set_shared.py` |
| Hide and run | laughing and crying masks | candle trees | `set_hiderun.py` |
| Board games | crystal king, a ring of pawns turns around it | two thrones (instead of blocks), chess clock, book table, candle trees | `set_chess.py` |

Run `build_models.sh` before the first build of a game: all games take their models from `jail_sky_games`.
