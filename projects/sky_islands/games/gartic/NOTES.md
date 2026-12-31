# Gartic (made 2026-12-28, not played yet)
`map_workshop jail_sky_classics gartic`. Build: `bash projects/sky_islands/games/classics.sh gartic` (CS2 may be open with another map). Test: `node projects/sky_islands/games/gartic/gartic.sim.mjs`.

One draws, the others click letters until the word is right. No chat (it did not work on servers).
- The painter picks 1 of 3 words (10 s) and draws with left click or E. 12 colors, 3 sizes, eraser, undo, clear are on the wall next to the paper: aim and click. Right click = undo.
- Guessers: 14 letters, the right ones and wrong ones. Portuguese or English, each player for himself. R hides the letters. The first letter comes at half time.
- Points: the first 10, then less, 2 more for a fast guess. The painter gets points for everybody who knows it.
- Modes: normal, fast (30 s), teams (only your team guesses), vanishing ink (7 s).
- 166 easy and 97 hard words (`words.js`, from the paint room of Undertale).
- The ink = small pieces made while playing, at most 900, taken away for the next picture. In front of the paper a model must have yaw 270: with 90 it shows its back and nobody sees it (happened 2026-12-28).
- **Guards:** gallery behind the rows, floor at 176, one stair. **Prisoners:** three rows with 36 places, everybody sees over the row in front.

**Only João can tell:** **is clicking letters fun and quick enough?** Whether drawing is smooth online, whether everybody sees the ink.
