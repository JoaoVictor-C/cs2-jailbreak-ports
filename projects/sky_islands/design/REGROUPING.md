# District 1 — space between games

João, 2026-12-30. Keep the flying jails at the start. Leave spaces between games where Ts can form up and CTs can count, give orders and choose the next destination. The layout can change. Keep the games themselves playable.

## Current build with eight stops

The red dots on [the overhead map](meridian_overhead.png) show the original five positions and three new courts. Each new court has a clear rectangle 590 units across and 406 deep. The district builder checks those rectangles against all seven game areas. The ring in the floor is a landmark with no collision.

| Stop | Center X, Y, Z | Change |
|---|---|---|
| Hill | -7220, 3470, 96 | Slither and its pulpit moved west by 1216. The existing stadium steps still lead to the hill. |
| Bank | -2150, 2980, -96 | Longjump moved east by 1152. Both banks, its lookout and the feather crossing follow it. |
| East court | 1190, 960, 64 | Lasers and its chapel moved east by 1024. The guard bridge continues along the south side. |

Run `regroup_test.py hill bank east` after the jails land for a six by five formation plus nine clearance samples per stop. Use `stairs_test.py --courts` to walk the three routes and the upper bridge in both directions.

## The first walk

The twelve jails gather above the well, circle it and descend to their docks. Let people see the whole flight from the guards' terrace. Keep trees, arches and the arena skyline outside the flight paths. Use the existing measured jail bounds and landing lanes in `games/jails/dance.js`. Check static buildings as well as jail pairs when moving the dance into District 1.

After release, prisoners follow the steps to the sun in the paving. From there the warden can say “through the arch” for the short games or “toward the wing” for the arena. Both routes need a visible destination before anyone starts walking.

## Where a group can stop

These are proposals to test against the generated map. Current dimensions come from `games/district1/fields.py`, `plaza_ground.py` and `design/arena.py`.

| Callout | Existing condition | Proposed change |
|---|---|---|
| Sun | The plaza already has a 570-unit sun disc centered at plaza offset (770, −330). | Keep it clear for the first count. Check the sightline from the CT terrace and leave both exits clear of the formation. |
| West arch | The west road leads directly under the guard bridge toward Colors. The south and west edges of Colors receive players leaving the game. | Broaden the approach **before** the bridge supports. Use the arch's shadow to frame a pale court. Keep the return points and the desk to its side. |
| Chain hall | Jump Rope occupies the narrow garden crossing. The Dodge stairs descend near the memorial stones. | Give the two games a shared landing beside the chain hall. Keep the memorial and its hidden route on the far edge. Players heading for Dodge should never have to step onto Rope. |
| Chapel | Two ramps connect Lasers to the street and garden. | Widen the upper landing beside the chapel entrance. Keep the formation on level stone, outside the glass and clear of the balcony's view. |
| Wing | The north road starts 320 units wide. Stadium lies ahead, Slither uphill to the left and Longjump downhill to the right. | Flare the road into a forecourt before the split. Pull the bowl back if needed. Keep one uninterrupted view from the gallery to all three exits. Return from the side games along the rim. |

## Size and checks

Start with a 480 × 360 clear floor at each new stop. A six-by-five formation at 56-unit centers spans 280 × 224 between the outer players' centers. With a 32-unit footprint that leaves 84 units on each side and 52 at each end. Keep extra circulation space outside this rectangle wherever the main path passes through. Use changes in stone courses, light and silhouette to mark each stop. Avoid painted queues, extra desks and identical platforms.

1. Check 30 standing positions against solid geometry, drops, stairs, game enrollment zones, teleport destinations and desk interaction areas. Include the footprint at each position.
2. Check the back row from a guard's eye height on the ground and from the raised route. A railing or tree that hides a player needs moving.
3. Walk each connection in both directions. Record travel time separately from the time spent giving orders. Check that another active game cannot capture or eject a passing player.
4. Test with people before calling the spacing finished. A simulator cannot judge how easily the warden can count a moving group.

## Secrets along the way

Use the open sightlines of Electric Revamp, the return loop of Oasis and the connected clues of Clouds as layout references from `research/RESEARCH.md`. Keep discovery off the normal route. The group should notice someone peeling away, while the destination can stay hidden.

One possible thread connects the empty thirteenth stone, the broken window and the empty bed. A missing feather in the stone's relief hints at the first detour. A matching feather near the garden points back toward the window. The broken halo at the bed completes the clue. Let players see the first hint while regrouping. Require a deliberate detour to act on it.

Follow the three tiers in `design/DESIGN.md`. Keep early clues harmless, time the first weapon route from the docks against the proposed 25-second minimum, and give guards a visible or audible response to stronger secrets. Check the existing window shortcut to the armory in particular. Count any weapon it allows a prisoner to reach.
