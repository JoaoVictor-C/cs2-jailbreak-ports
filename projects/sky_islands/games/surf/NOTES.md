# Surf (made 2026-12-28, not played yet)
`map_workshop jail_sky_classics surf`. Build: `bash projects/sky_islands/games/classics.sh surf` (CS2 may be open with another map). Test: `node projects/sky_islands/games/surf/surf.sim.mjs`.

Three courses with checkpoints. Practice and race like bhop (same file `course.js`).
- The courses are made by `ride.py`: a computer rider goes through, the ramps are put where he flies. Every ramp is **one** piece without joints, the speed stays near 900, 1100, 1300.
- Measured with 100 clumsy riders in the calculation: easy 24 s, everybody arrives; medium 23 s, 12 of 100 without a fall; hard 22 s, 1 of 100.
- A checkpoint gives the speed back.
- **Guards:** only the terrace and its balcony at the start, the courses are too far away to be watched. In the final map surf fits behind a portal for free time.

**Only João can tell:** **surf one ramp of easy first.** The calculation has the movement of CS2 written by hand, only the game shows whether one slides without being stopped.
