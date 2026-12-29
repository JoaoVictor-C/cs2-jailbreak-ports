# Longjump (made 2026-12-28, not played yet)
`map_workshop jail_sky_classics longjump`. Build: `bash projects/sky_islands/games/classics.sh longjump` (CS2 may be open with another map). Test: `node projects/sky_islands/games/longjump/longjump.sim.mjs`.

Everybody jumps over the same gap, it grows every round. Who falls loses a life, the last one wins.
- Gap 120 to 456 units. At the widest gap the time to jump gets shorter, so MOON does not go on for ever.
- **Guards:** terrace and its balcony, view along the gap. Nobody needs to come near.
- **Prisoners:** waiting room and podium on the terrace. Who is out is brought there.

**Only João can tell:** the right gaps: which one is hard, which one is impossible for good players (`first` and `step` in `build_longjump.py`).
