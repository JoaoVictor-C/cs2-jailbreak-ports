# The hub: all minigames in one map (João, 2026-12-27: "make it a hub for all the minigames, forget jailbreak for now")

`map_workshop jail_sky_games hub`. The hub for the jailbreak round (cells, warden, HUD), approved 2026-12-26, is kept in `../hub_jail`.

- Middle: plaza with the angel fountain, eight portals in a ring, stairs to a terrace, open feather wings. A sign over each portal shows how many are playing.
- Every game stands on its own island, in the direction of its portal, 7200 away. The board games are 10300 **over** the hub: their night sky is a ball of radius 6000, their pieces float 3700 out.
- Each game has a portal BACK TO THE HUB, and Walk + E, then R brings back from everywhere. Who dies or falls in a game comes back in that game, who falls from the hub comes back to the hub.
- For the games everybody is a prisoner, so everybody can use the desks and play. Only Hide and run asks for the real team (`p.real`): guards are the snipers, the angel only if there is no guard. The cannon of the guards in Wipeout has nobody.
- Bots of a test follow the first player.

## How it is made (`../world.py`)
- The games are **not changed**. `place()` takes the finished `maps/GAME.vmap`, moves it and puts `GAME_` before every name. `script()` wraps `maps/scripts/GAME.js`: only players on the island exist for it, and it sleeps while nobody is there.
- **Order after a change of a game: build the game, then the hub.** The list `GAMES` has place, portal, arrival and size of each one.
- Every change of a script must fit exactly, otherwise the build stops and says which line.
- Big background clouds of the hub stand 11500 out, behind the islands. At the normal distance they stood in Deathrace.
- Song of the sky climb: a soundscape only stops when another one begins, so the hub and the other islands have a silent one (`hub_quiet_*`).
- Pictures in the portals: `portal_GAME.jpg` (and `portal_hub.jpg`) in this folder, only the material has to be compiled. Without a picture: a color.
- Test mode (`DEBUG`: tab TEST, chat commands, bots) is off in the hub, `script()` does that. The single test maps keep it.

**Upload:** after a build `buildcubemaps` in the game, then `python tools/pack_game.py hub`, then upload the addon `jail_sky_hub`, not `jail_sky_games`. Text: `WORKSHOP.txt`. Pictures: `workshop_pictures/`. Load the packed addon once before uploading: the first pack had no menu styles (fixed in `tools/map_needs.py`).

Build: `bash projects/sky_islands/games/build.sh hub fine` (CS2 closed, 8 minutes). Test: `node projects/sky_islands/games/hub/hub.sim.mjs` (all scripts together, 3 s).
State: played by João once (first build): portals and games run, found chess too close, Deathrace portal in lane 2, clouds, Arenas desks turned wrong, song everywhere. Second build 2026-12-27: all of that changed, on the Workshop since 2026-12-27 as **SKY GAMES**, item 3864728256, friends only. Before public: a test with several players, and João checks that his ElevenLabs plan allows the song. Open: signs that still say "a guard starts it", pictures in the portals, names in Slither upside down when going south.
