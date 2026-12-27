# NEXT: Tekko Yard T4, north row, gas works, drift pad, east side. The last part. About 45 minutes

Written by the owner's map Claude, 27 Dec 2026. Part 3 looks great, and the six openings were a very good catch. All your changes in `BuildTekko.luau` are kept.

## Before anything else
**The owner's phone test of part 3.** Ask him how it went and log it. If something was wrong there, fix that first and tell him. Then `TestSave` off, check it, he saves, no publishing.

## Rules
Only place 101347881120570, **STOP** if `PlaceId == 118121598057756`; branch `map-v2`, pull first; `src/` untouched; don't publish. **Never at the same time as a car task, and don't serve `map-v2` with Rojo** (older `src/`). Backup: `2026-12-27_T4_before.rbxm` (`City`). Never delete `ServerStorage.Tekko_Terrain_before`.

## Steps
1. **`Tekko_ScrapCrane` and `Tekko_Diner`:** if they are on branch `props` now, ask your owner to upload them, put the ids into `ImportTekkoKit.luau` and run that. **If not, go on without them:** their places stay empty and the report lists them.
2. **Renew the data:** `Data/tekko.json` has changed. Put it into `MapV2Data` again (`Tekko1`, `Tekko2` ...), remove any left over.
3. Run `Tools/BuildTekko.luau`; it now has **`PARTS = { 3, 4 }`**. Part 3 is built again because its car stacks moved; the guard rails you opened there stay open.

## What is new
- **Car stacks:** same number, new places. Every gap between two stacks is now either closed (they stand side by side as one pile) or at least 12.5 wide. The three lanes are as before.
- **Second smooth floor:** drift pad, diner, fuel stop and floodlights stand on one slab, 358 x 264, built by your version of the floor code. `DriftPad` now lies flat on the slab's slope.
- **Four lanes** join it to the streets: `tekko_drift_w1`, `w2`, `n`, `s` (24 wide). **Open the guard rails there** as you did at the scrapyard, originals into `Tekko_Removed`: coast highway at x -2600, loop at x -2600, new street at z 3398 and 3531.
- **Pale strips beside the old streets:** terrain `Pavement` looks like snow at night. New section 1a turns it into the worn `Concrete` in the whole Tekko area, parts 1 and 2 too, but not within 180 of dealerships D12 and D13.
  I couldn't see from here whether those strips really are `Pavement`. **Check one first** (for example beside the main street). If it is another material, change the name in 1a, but only if that material's other uses in the area stay right (beach!).

My test on the height data, parts 3 and 4: 113 big pieces, 86 car stacks, 166 trees, 188 lamps, 140 fence pieces, streets `tekko_cross_s` 1.5 % and `tekko_gas_st` 1.1 %, drift floor slope 0.2 % by 0.3 %, steepest ramp 5 %.

## Fix what the report lists
As before; originals into `ServerStorage.Tekko_Removed`, log each. A road or a spawn point: keep it free.

## Checks (only these)
1. **Scrapyard:** weave between the stacks at 30, four routes. None may end in a gap.
2. **Car stacks:** the lowest car touches the floor. In your picture 02 the white one seems to hang in the air at the front.
3. **Drift pad:** drive onto it at 45 through all four lanes, then circles inside and outside the tyre ring. No jolt above 2, also at the edges of `DriftPad` and of the fuel stop's foot.
4. **New street** `tekko_gas_st`: flush at both ends. Drive it at 45.
5. **Gas works, north row, east side:** drive past and between them at 30. Where a car would drive and it jolts, add a lane to `YARD_LANES`.
6. **Pale strips** are gone by day and by night, and the beach, the farmland, both dealerships and the neighbour districts look as before.
7. **Frame rate at night**, Studio in front, level 3 and 21: drift pad, and the main street of part 1 with the whole district built. Below 50: say which models cost most, before changing anything.
8. Lamps go on and off.

## Phone test
The owner saves; `TestSave = true` in the open place only, **check in a playtest that `DataService.TestSave` is true ($10,000,000, 18 cars)**; he publishes **CarGame_MapV2** and closes the old servers; afterwards `TestSave` off, save, don't publish. For him to try: drifting on the pad, the scrapyard again, one lap round the whole district at night.

## Finish
Pictures in `Assets/Previews/2026-12-27_tekko-t4/`: drift pad from above and at night, scrapyard from above, gas works at night, north row, the same street view by night as `04_west-works-night` (for the pale strips), the whole district from high up. Log, one line in `MAP_WORKFLOW.md`, commit, push. Report.
