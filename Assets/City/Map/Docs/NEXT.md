# NEXT: two small spiral ramps for the Scramble Ring. About 20 minutes

Written by the owner's map Claude, 26 Dec 2026. Today the ring over the Shinbaya crossing can only be reached from the expressway. The owner wants small round glass ramps, as in his Midtown picture: one up, one down. Plan: `Assets/Previews/2026-12-26_ring-ramps-plan/Ring_ramps_plan.jpg`.

## Rules
Only place 101347881120570, **STOP** if `PlaceId == 118121598057756`; branch `map-v2`, pull first; `src/` untouched; don't publish. **Never at the same time as a car task, and don't serve `map-v2` with Rojo** (its `src/` is older than the cars in the place); this task needs no sync. Ask whether the last work is saved. Backup: `2026-12-26_ringramps_before.rbxm` (`City`).

## Build
Run `Tools/BuildRingRamps.luau` in edit mode. No data to load. A rerun replaces the ramps. If `BuildScrambleRing` is ever run again, run this one after it.

| | Up | Down |
|---|---|---|
| Column | (1769.7, 1260.5) | (1759.6, 971.1) |
| Street end | (1758.2, 1293.5), on `sb_107` | (1722.1, 943.1), on `sb_106` |
| Turns, steepest | 2.4, 13.8 % | 2.4, 13.1 % |

Middle line radius 34, 26 wide, one-way, about 27 between two turns. One small shop goes, `Shin_SlimShops` (1766, 932), and pieces of the ring's outer railing and crash wall at the two mouths; all of it is kept in `ServerStorage.RingRamps_Removed`.
Tested outside Studio with a copy of the ring's edge: about 1,850 parts. Not tested: real surroundings, driving.

## Fix what the report lists
The script prints what is still in the way of the cars. Move or take out small things (lamps, signs, kerb pieces, plants, yard things; originals into `RingRamps_Removed`), log each. **Don't take out a building, a road or the railway: stop and write it down.**

## Checks (only these)
1. **Drive** up the up ramp with Kaze at 30 and 45, half a lap on the ring, down the down ramp. No jolt at the street, at the mouth, or between pieces; no scraping on the arms of the turn above. If 30 is not comfortable, say so with numbers.
2. **Mouths:** the crash wall is open over the ramp's full width and closed right beside it. Push a car at top speed along the ring's outer edge past both mouths, and into the corner between ring and column: it must not fall off or get stuck.
3. **Streets:** `sb_106`, `sb_107`, `sb_112` stay passable beside and under the ramps (at least 14 clear; list lower spots).
4. **Camera** inside the spiral: does it jump against the deck above? Report it, don't change `src/`.
5. **Night:** the warm line under the deck goes on and off with the others. Glass doesn't flicker where ramp and ring meet.
6. The ring's lamps: none left without a post at the mouths.

## Finish
Pictures in `Assets/Previews/2026-12-26_ring-ramps/`: both ramps from outside, one from the driver's view, one by night, one mouth from above. Log, one line in `MAP_WORKFLOW.md`, commit, push. Ask the owner to save. Report.
