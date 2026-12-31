# Arenas (addon `jail_sky_games`, map `arenas`, both PCs)

Third game of our own map, chosen by the AI (João, 2026-12-26: "you can choose other"). Look: the golden colosseum of the hub (`../heaven.py`).
**State 2026-12-27:** version 2: waiting room, podium, five big arenas, four new modes. Simulator 586 checks ok, **not played yet**. Version 1 (ladder only) was played by João.

Load: `map_workshop jail_sky_games arenas`

| Do | Command |
|---|---|
| everything | `bash projects/sky_islands/games/build.sh arenas` (CS2 closed) |
| only script and screens | `python projects/sky_islands/games/arenas/build_arenas.py --script`, then `mp_restartgame 1` |
| simulator | `node projects/sky_islands/games/arenas/arenas.sim.mjs` (6 s). `SEED=5` repeats a run, `SHOW=1` shows every check |

## The game
- 10 small arenas (300 x 680), side by side, up to 20 fighters at the same time. More players: who waits takes the place of the losers of the lowest arenas in the next round.
- **Ladder:** arena 1 is the top. Win: one up. Lose: one down. After 3, 5, 7, 10 rounds (or until the guard stops it) the ladder is the result.
- **2 against 2:** four of the walls between two arenas go down into the floor. The first and the fourth play against the second and the third. Who is left over plays 1 against 1.
- **Nobody dies in a fight:** the last hit is a knockout, both go to the wall around and watch. Who is not safe at the end gets the damage from the menu (none, 25, 50, deadly).
- Everybody has the same gun, new every round, or fixed in the menu. Cover (4 kinds, the same in all arenas and fair from both sides) comes out of the floor. When nobody plays it changes every 10 s, only as a show.
- Time over: more health wins. Same health: the higher rank stays.
- Screen: name against name, health bars, time. Two boards show all fights live.
- Desk (guards): Mode, Big arena, Guns, Rounds, Seconds, Who is safe, Damage. Advanced: health, best of, cover, only heads, knife, countdown. Modifiers: moon, one hit, vampire, camera from behind.

- **Aim training (2026-12-28, João: 5 players in a 1 against 1):** who has nobody to fight in a round stands in one of 10 lanes of the range north of the arenas with the gun of the round and shoots at a target that jumps. Also who is out of the cup, and the waiting line of king of the hill. More than 10: the others watch. ADVANCED, "Who has to wait". The script looks along his eyes (`OnGunFire`, `aimOff`), no bullet has to hit a thing, spread does not count. He can not hurt or be hurt.

## How it works
- `Instance.OnModifyPlayerDamage` decides every hit: only the enemy in the same fight counts, armor is ignored, a hit that would kill is stopped and becomes a knockout. The engine does not even ask the script when friendly fire is off, so `mp_friendlyfire` is on **only while a game runs**, the script stops all other hits between prisoners. After it friendly fire is switched off: a server that wants it on has to change `rules()`.
- `mp_autokick` is switched off, otherwise the server could throw out who hits his "own team".
- Guards keep their normal rights: a guard may shoot a prisoner also in a fight, fighters can not hit guards.
- A clear wall over the arenas (player clip) keeps people out and in, shots go through it. The script makes them harmless.
- A gun that is dropped in a fight disappears.

## Only the game can show
Does a knockout feel right (no death, no lag)? Is the arena too small for the AWP? Are 30 seconds right? Do guns, knife and the hit sounds work between prisoners? Are the bars easy to read?

## Version 2 (2026-12-27, João said yes to the proposal)
He wanted: more arenas, really custom ones, some bigger, more options, a room where the players who join stand, and something for the winners.
- **Waiting room** on the terrace in the south, next to the desk. Who stands in it is in the next game, the board over the gate shows the names. LOCK ROOM in the menu closes the gate. With a guard it stays locked. Without one (hub: everybody may use the desk) it opens by itself after 60 s, so nobody can trap people. Who stands in the gate is put inside.
- **Podium** 1, 2, 3 beside it. Who is safe stands there and in front of it, the others in the room, which a guard then has locked.
- Both are shared: `heaven.lobby()` (map, gives `MAP.room`), `lobby...` in `core.js` (script), `ui.layout(..., room=True)` (button). **A game gets it with:** a free place of about 1400 x 400, `room=h.lobby(...)` in `finish()`, `lobbyList()` in its `start`, `toPodium(list, safe)` at its end. Without `MAP.room` nothing changes. **Only Arenas has it so far.**
- **Five big arenas** (`places.py`, 880 x 880, gallery around each for the others): SKY BRIDGE (falling = knockout), MOON TOWERS (low gravity), THE MAZE (made by code, open from above so that the others can watch, so not dark with torches), ICE HALL (slippery by script like the soap in Wipeout), CLOUD VILLAGE (fight on roofs and bridges).
- **Modes:** the two ladders, knockout cup (final in a big arena), king of the hill, team against team, all against all. Best of 1, 3, 5 in Advanced. One fight on a big arena has double time.
- Rounds: king of the hill ends when somebody has so many wins, at the latest after two turns for everybody. The cup ignores it.
- Everybody looks the same (no changed player models), so aiming at somebody of your own team shows FRIEND and the name.
- Fixed: "Even fights: both go down" did nothing in version 1.
- In the hub the island stands 700 closer and its area goes 4300 to the west and 2400 north and south, so the landmarks come along (`world.py`).
- **Landmarks (2026-12-28):** balloon, moon, minotaur, ice castle and windmill (`../models/set_arenas_big.py`) stand outside of the walls of the five big arenas, never solid. The ring over the podium is gone here (`lobby(..., halo=False)`): the cup stands there.

**Only the game can show:** is a big arena too big for 2 or too small for 20? Is the ice fun or annoying? Can you follow a fight from the gallery? Is the room too small for 30?
